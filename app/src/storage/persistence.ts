import type { AnswersData, AttemptSnapshot, Engine, Result, SnapshotCheck } from '../engine';
import type { AttemptStore, Stamp, WriteOutcome } from './index';
import { parseAttempt, refused, serializeAttempt } from './files';
import { portableRevision, validate } from './snapshot';

export type SaveStatus = 'pending' | 'saved' | 'failed' | 'unavailable' | 'superseded';

export interface Timers {
  schedule(callback: () => void, ms: number): unknown;
  cancel(handle: unknown): void;
}

const hostTimers: Timers = {
  schedule: (callback, ms) => setTimeout(callback, ms),
  cancel: handle => clearTimeout(handle as ReturnType<typeof setTimeout>)
};

interface Pending {
  snapshot: AttemptSnapshot;
  base?: Stamp | null;
  importedRevision?: number | null;
  edited?: boolean;
}

/** Local to this binding. The generation also invalidates consent for
 * memory-only work and legacy records after a reported change. */
export interface RecordIdentity {
  id: string;
  recordId?: string;
  raw: string | null | undefined;
  generation: symbol;
}

function sameVersion(a: RecordIdentity, b: RecordIdentity) {
  return a.id === b.id && a.generation === b.generation && a.raw === b.raw;
}

/** Opening can follow another writer's progress within one record lifetime.
 * Without a lifetime id, only the exact version displayed is safe. */
export function sameRecord(a: RecordIdentity, b: RecordIdentity) {
  return a.recordId ? a.id === b.id && a.recordId === b.recordId : sameVersion(a, b);
}

type Eligible = (snapshot: AttemptSnapshot, identity: RecordIdentity) => boolean;

/** One binding per engine. Idle ticks update the clock without writing. */
export function attachStorage(engine: Engine, store: AttemptStore, report?: (status: SaveStatus) => void,
    timers: Timers = hostTimers) {
  const failed = new Map<string, Pending>();
  // Conflict copies are export-only. Keeping them out of the retry queue
  // prevents a later flush, resume or disposal from replaying them.
  const conflicts = new Map<string, string[]>();
  const unresolvedConflicts = new Set<string>();
  const confirmations = new Map<string, symbol>();
  let lost: Stamp | null = null;
  let timer: unknown = null;
  let checkpoint = !!engine.getState().attempt;
  let retry = false;
  let opening: { id: string; stamp: Stamp; takeover: boolean } | undefined;
  if (!store.available) report?.('unavailable');

  function cancel() {
    if (timer !== null) timers.cancel(timer);
    timer = null;
  }

  function active() {
    const { phase, attempt } = engine.getState();
    return phase.kind === 'home' ? undefined : attempt?.id;
  }

  function supersede(id: string) {
    const pending = failed.get(id);
    const live = id === active() && !engine.getState().readOnly;
    if (live) lost = opening?.stamp ?? pending?.base ?? store.base(id);
    confirmations.delete(id);
    if (id !== opening?.id && (pending || (live && timer !== null))) {
      const snapshot = live ? engine.snapshot() as AttemptSnapshot : pending!.snapshot;
      const copies = conflicts.get(id) ?? [];
      copies.push(serializeAttempt(snapshot, null));
      conflicts.set(id, copies);
      unresolvedConflicts.add(id);
    }
    failed.delete(id);
    if (live) engine.dispatch({ type: 'setReadOnly', readOnly: true });
  }

  // Events are hints. Read the current record even when a delayed event
  // describes an earlier writer, and compare again on every write.
  function checkOwner(changed: string | null) {
    const id = active();
    if (id && (changed === null || changed === id) && !engine.getState().readOnly &&
        store.changed(id, failed.get(id)?.base)) {
      supersede(id);
    }
    for (const [other, pending] of failed) {
      if (other !== id && (changed === null || changed === other) && store.changed(other, pending.base)) {
        supersede(other);
        report?.('superseded');
      }
    }
  }

  function save(id: string, pending: Pending): SaveStatus {
    let outcome: WriteOutcome;
    // A failed import retains its revision floor. A later edit needs one
    // successor on acceptance, however many retries precede that write.
    const revision = pending.importedRevision == null ? pending.importedRevision :
      pending.importedRevision + (pending.edited ? 1 : 0);
    try { outcome = store.write(pending.snapshot, pending.base, revision); }
    catch { outcome = { ok: false, error: 'failed' }; }
    if (outcome.ok) {
      confirmations.delete(id);
      engine.recordSaved(pending.snapshot);
      failed.delete(id);
      unresolvedConflicts.delete(id);
      return 'saved';
    }
    // Revoke a failed claim before the restore notification returns.
    if (outcome.error === 'superseded' || (opening?.id === id && opening.takeover)) {
      supersede(id);
      return 'superseded';
    }
    if (failed.get(id) !== pending) confirmations.delete(id);
    failed.set(id, pending);
    return outcome.error === 'unavailable' ? 'unavailable' : 'failed';
  }

  function flush() {
    cancel();
    const { attempt, readOnly } = engine.getState();
    if (readOnly) return;
    if (checkpoint && attempt) {
      const pending = failed.get(attempt.id);
      const base = opening?.id === attempt.id ? opening.stamp : pending?.base;
      confirmations.delete(attempt.id);
      failed.set(attempt.id, {
        snapshot: engine.snapshot() as AttemptSnapshot, base, importedRevision: pending?.importedRevision, edited: true
      });
    }
    checkpoint = false;
    if (!failed.size) return;
    let status: SaveStatus = 'saved';
    for (const [id, pending] of failed) {
      const result = save(id, pending);
      if (result === 'superseded') {
        if (engine.getState().readOnly) return;
        if (!active()) status = result;
        continue;
      }
      if (result === 'unavailable' || status === 'saved') status = result;
    }
    report?.(status);
  }

  const off = engine.on('changed', event => {
    const { attempt, readOnly } = engine.getState();
    if (readOnly || !attempt) {
      cancel();
      checkpoint = retry = false;
      if (readOnly) report?.('superseded');
      else if (event.flush) flush();
      return;
    }
    checkpoint = true;
    // One automatic retry on the next observation. Further failures wait
    // for an edit or an explicit flush instead of polling blocked storage.
    if (!event.durable && !(retry && failed.size)) return;
    retry = event.durable;
    if (event.flush) flush();
    else if (timer === null) {
      timer = timers.schedule(flush, 250);
      if (!failed.size) report?.('pending');
    }
  });

  function observe() {
    checkOwner(null);
    if (active() && !engine.getState().readOnly) engine.dispatch({ type: 'tick' });
  }
  function visibilityLost() {
    observe();
    flush();
  }
  const visibility = () => document.hidden ? visibilityLost() : observe();
  const unwatch = store.watch?.(id => {
    // Invalidate consent for a reported change even on legacy records.
    if (id === null) confirmations.clear();
    else confirmations.delete(id);
    checkOwner(id);
  });
  if (typeof window !== 'undefined') {
    window.addEventListener('pageshow', observe);
    window.addEventListener('pagehide', visibilityLost);
    window.addEventListener('blur', flush);
    document.addEventListener('visibilitychange', visibility);
  }

  function generation(id: string) {
    const token = confirmations.get(id) ?? Symbol();
    confirmations.set(id, token);
    return token;
  }

  /** Validate, identify and prepare the export from the same read. A copy
   * preserved after a conflict is never a substitute for the listed file. */
  function record(id: string) {
    const current = store.inspect(id);
    const stamp = current.status === 'ready' ? current.stamp : undefined;
    const pending = failed.get(id);
    const memory = pending && !store.changed(id, pending.base, current) ? pending : undefined;
    const identity: RecordIdentity = {
      id, generation: generation(id), recordId: memory ? undefined : stamp?.recordId,
      raw: current.status === 'missing' ? null : current.status === 'unreadable' ? current.raw : stamp?.raw
    };
    const checked: SnapshotCheck = memory ? validate(engine, JSON.parse(JSON.stringify(memory.snapshot)))
      : current.status === 'ready' ? validate(engine, current.snapshot) : { status: 'unreadable' };
    const revision = memory ? (memory.edited ? null : memory.importedRevision ?? null) : portableRevision(stamp);
    const file = checked.status === 'unreadable' ? undefined : () => serializeAttempt(checked.snapshot, revision);
    return { identity, checked, stamp, memory: !!memory, file };
  }

  function open(id: string, takeover: boolean, eligible?: Eligible, answers?: AnswersData): Result {
    const pending = failed.get(id);
    if (pending && (takeover || store.changed(id, pending.base))) supersede(id);
    const { checked, identity, memory, stamp } = record(id);
    if (checked.status !== 'ready') return { ok: false, reason: 'invalidPayload' };
    if (eligible && !eligible(checked.snapshot, identity)) return { ok: false, reason: 'wrongPhase' };
    if (memory) return engine.restore(checked.snapshot);
    if (!stamp || failed.has(id)) return { ok: false, reason: 'invalidPayload' };
    if (takeover && (!lost || (lost.recordId ? lost.recordId !== stamp.recordId : lost.raw !== stamp.raw))) {
      return { ok: false, reason: 'sectionLocked' };
    }
    // The synchronous restore event forces a write against exactly this read.
    opening = { id, stamp, takeover };
    try {
      const result = takeover ? engine.dispatch({ type: 'continueHere', snapshot: checked.snapshot, answers }) :
        engine.restore(checked.snapshot, unresolvedConflicts.has(id) ? 'owner' : 'stored');
      return result.ok && engine.getState().readOnly ? { ok: false, reason: 'readOnly' } : result;
    } finally { opening = undefined; }
  }

  function importAttempt(json: string) {
    const parsed = parseAttempt(engine, json);
    if (!parsed.ok) return parsed;
    const { snapshot, revision } = parsed;
    const { id } = snapshot.attempt;
    const pending = failed.get(id);
    const current = store.inspect(id);
    const base = current.status === 'ready' ? current.stamp : null;

    function check(record: ReturnType<AttemptStore['inspect']>) {
      if (engine.getState().phase.kind !== 'home') return refused('attemptInUse');
      if (record.status === 'unreadable' || (record.status === 'unavailable' && store.available) ||
          pending !== failed.get(id)) return refused('attemptConflict');
      // A reset removes the record but the live engine still remembers locks.
      if (!engine.canReplace(null, snapshot)) return refused('attemptLocked');
      if (record.status === 'ready') {
        const old = validate(engine, record.snapshot);
        if (old.status !== 'ready') return refused('attemptConflict');
        if (!engine.canReplace(old.snapshot, snapshot)) return refused('attemptLocked');
        const previous = portableRevision(record.stamp);
        if (!revision || !previous || revision <= previous) return refused('attemptRevision');
      }
      if (pending) {
        if (store.changed(id, pending.base)) return refused('attemptConflict');
        if (!engine.canReplace(pending.snapshot, snapshot)) return refused('attemptLocked');
        if (pending.edited || !revision || !pending.importedRevision || revision <= pending.importedRevision) {
          return refused('attemptRevision');
        }
      }
    }

    function commit() {
      const status = save(id, { snapshot, base, importedRevision: revision });
      report?.(status);
      if (status === 'superseded') return refused('attemptConflict');
      return { ok: true, id, status } as const;
    }
    const refusal = check(current);
    if (refusal) return refusal;
    if (!pending && !base) return commit();
    const consent = generation(id);
    function replace() {
      // Confirmation may arrive after a package change, reset, or another
      // import by this same writer. Pin the original bytes through write().
      const fresh = store.inspect(id);
      if (confirmations.get(id) !== consent || fresh.status !== current.status ||
          (fresh.status === 'ready' && (fresh.stamp.recordId !== base?.recordId || fresh.stamp.raw !== base?.raw))) {
        return refused('attemptConflict');
      }
      const rechecked = parseAttempt(engine, json);
      if (!rechecked.ok) return rechecked;
      return check(fresh) ?? commit();
    }
    return { ...refused('attemptConfirm'), id, replace };
  }

  function exportAttempt(id: string) {
    const pending = failed.get(id);
    const pendingRevision = pending?.edited ? null : pending?.importedRevision ?? null;
    if (id === active() && !engine.getState().readOnly) {
      const snapshot = engine.snapshot() as AttemptSnapshot;
      // Never borrow the revision of another writer by inspecting storage.
      return serializeAttempt(snapshot, pending ? pendingRevision : store.revision(id));
    }
    if (pending) return serializeAttempt(pending.snapshot, pendingRevision);
    if (unresolvedConflicts.has(id)) {
      const copies = conflicts.get(id)!;
      return copies[copies.length - 1];
    }
    const current = store.inspect(id);
    if (current.status !== 'ready') return null;
    const checked = validate(engine, current.snapshot);
    return checked.status === 'unreadable' ? null : serializeAttempt(checked.snapshot, portableRevision(current.stamp));
  }

  const list = () => [...new Set([...store.list(), ...failed.keys(), ...conflicts.keys()])].sort();
  return {
    flush, visibilityLost, importAttempt, usage: store.usage,
    // Recheck ownership before leaving a finished attempt, while a lost write can still put it in read-only mode.
    checkOwnership: () => checkOwner(null),
    record,
    hasFailures: (id?: string) => id === undefined ? failed.size > 0 : failed.has(id),
    hasConflictCopies: () => conflicts.size > 0,
    ownsSavedRecord(id: string) {
      const base = store.base(id);
      const current = store.inspect(id);
      return !!base && current.status === 'ready' && !store.changed(id, base, current);
    },
    read(id: string) {
      if (failed.has(id)) {
        const { checked } = record(id);
        return checked.status === 'ready' ? checked.snapshot : null;
      }
      const checked = validate(engine, store.read(id));
      return checked.status === 'ready' ? checked.snapshot : null;
    },
    list,
    entries: () => list().map(id => ({
      id, status: record(id).checked.status, ...(conflicts.has(id) && { conflicts: conflicts.get(id)!.length })
    })),
    resume: (id: string, eligible?: Eligible) => open(id, false, eligible),
    continueHere(answers?: AnswersData): Result {
      const id = active();
      if (!id || !engine.getState().readOnly) return { ok: false, reason: 'wrongPhase' };
      return open(id, true, undefined, answers);
    },
    exportAttempt,
    exportConflicts: (id: string) => [...(conflicts.get(id) ?? [])],
    // A failed takeover can leave this window permanently off Home. Keep
    // every local copy exportable without consulting a replacement record.
    exportUnsaved() {
      return [...new Set([...conflicts.keys(), ...failed.keys()])].flatMap(id => {
        const files = [...(conflicts.get(id) ?? [])];
        const pending = failed.get(id);
        if (pending) files.push(serializeAttempt(pending.snapshot, pending.edited ? null : pending.importedRevision ?? null));
        return files.map((json, index) => ({ json, copy: index + 1 }));
      });
    },
    reset(id: string, expected = record(id).identity): WriteOutcome {
      if (active() === id) return { ok: false, error: 'failed' };
      const { identity, memory } = record(id);
      if (!sameVersion(expected, identity) || (failed.has(id) && !memory)) return { ok: false, error: 'superseded' };
      const result: WriteOutcome = !store.available && memory ? { ok: true }
        : expected.raw === undefined ? { ok: false, error: 'unavailable' } : store.reset(id, expected.raw);
      if (result.ok) {
        confirmations.delete(id);
        failed.delete(id);
        conflicts.delete(id);
        unresolvedConflicts.delete(id);
      }
      return result;
    },
    dispose() {
      flush();
      off();
      unwatch?.();
      if (typeof window !== 'undefined') {
        window.removeEventListener('pageshow', observe);
        window.removeEventListener('pagehide', visibilityLost);
        window.removeEventListener('blur', flush);
        document.removeEventListener('visibilitychange', visibility);
      }
    }
  };
}
