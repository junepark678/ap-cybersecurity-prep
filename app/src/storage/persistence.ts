import type { AttemptSnapshot, Engine, Result, Snapshot, SnapshotCheck } from '../engine';
import type { AttemptStore, Stamp, WriteOutcome } from './index';
import { parseAttempt, refused, serializeAttempt } from './files';
import { validate } from './snapshot';

export type SaveStatus = 'pending' | 'saved' | 'failed' | 'unavailable' | 'superseded';

export interface Timers {
  schedule(callback: () => void, ms: number): unknown;
  cancel(handle: unknown): void;
}

const hostTimers: Timers = {
  schedule: (callback, ms) => setTimeout(callback, ms),
  cancel: handle => clearTimeout(handle as ReturnType<typeof setTimeout>)
};

interface Pending { snapshot: Snapshot; base?: Stamp | null }

/** One binding per engine. Idle ticks update the clock without writing. */
export function attachStorage(engine: Engine, store: AttemptStore, report?: (status: SaveStatus) => void,
    timers: Timers = hostTimers) {
  const failed = new Map<string, Pending>();
  let timer: unknown = null;
  let checkpoint = !!engine.getState().attempt;
  let retry = false;
  let opening: Stamp | null | undefined;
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
    failed.delete(id);
    if (id === active() && !engine.getState().readOnly) {
      engine.dispatch({ type: 'setReadOnly', readOnly: true });
    }
  }

  // Events are hints. Read the current record even when a delayed event
  // describes an earlier writer, and compare again on every write.
  function checkOwner(changed: string | null) {
    const id = active();
    if (id && (changed === null || changed === id) && !engine.getState().readOnly &&
        store.changed(id, failed.get(id)?.base)) {
      supersede(id);
    }
  }

  function save(id: string, pending: Pending): SaveStatus {
    let outcome: WriteOutcome;
    try { outcome = store.write(pending.snapshot, pending.base); }
    catch { outcome = { ok: false, error: 'failed' }; }
    if (outcome.ok) {
      failed.delete(id);
      return 'saved';
    }
    if (outcome.error === 'superseded') {
      supersede(id);
      return 'superseded';
    }
    failed.set(id, pending);
    return outcome.error === 'unavailable' ? 'unavailable' : 'failed';
  }

  function flush() {
    cancel();
    const { attempt, readOnly } = engine.getState();
    if (readOnly) return;
    if (checkpoint && attempt) {
      const base = opening === undefined ? failed.get(attempt.id)?.base : opening;
      failed.set(attempt.id, { snapshot: engine.snapshot(), base });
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
  const unwatch = store.watch?.(checkOwner);
  if (typeof window !== 'undefined') {
    window.addEventListener('pageshow', observe);
    window.addEventListener('pagehide', visibilityLost);
    window.addEventListener('blur', flush);
    document.addEventListener('visibilitychange', visibility);
  }

  function inspect(id: string): SnapshotCheck {
    const pending = failed.get(id);
    if (pending && !store.changed(id, pending.base)) return validate(engine, JSON.parse(JSON.stringify(pending.snapshot)));
    const current = store.inspect(id);
    return current.status === 'ready' ? validate(engine, current.snapshot) : { status: 'unreadable' };
  }

  function open(id: string, takeover: boolean): Result {
    const pending = failed.get(id);
    if (!takeover && pending && !store.changed(id, pending.base)) return engine.restore(pending.snapshot);
    const current = store.inspect(id);
    if (current.status !== 'ready') return { ok: false, reason: 'invalidPayload' };
    const checked = validate(engine, current.snapshot);
    if (checked.status !== 'ready') return { ok: false, reason: 'invalidPayload' };
    // The synchronous restore event forces a write against exactly this read.
    opening = current.stamp;
    try {
      const result = takeover ? engine.dispatch({ type: 'continueHere', snapshot: checked.snapshot }) :
        engine.restore(checked.snapshot);
      if (result.ok && takeover && failed.has(id)) supersede(id);
      return result.ok && engine.getState().readOnly ? { ok: false, reason: 'readOnly' } : result;
    } finally { opening = undefined; }
  }

  function importAttempt(json: string) {
    const parsed = parseAttempt(engine, json);
    if (!parsed.ok) return parsed;
    const { snapshot } = parsed;
    const { id } = snapshot.attempt;
    const pending = failed.get(id);
    const current = store.inspect(id);
    if (current.status === 'unreadable' || (current.status === 'unavailable' && store.available)) {
      return refused('attemptConflict');
    }
    const base = current.status === 'ready' ? current.stamp : null;
    function commit() {
      if (engine.getState().phase.kind !== 'home') return refused('attemptInUse');
      if (pending !== failed.get(id)) return refused('attemptConflict');
      // A reset removes the record but the live engine still remembers locks.
      if (!engine.canReplace(null, snapshot)) return refused('attemptLocked');
      const status = save(id, { snapshot, base });
      report?.(status);
      if (status === 'superseded') return refused('attemptConflict');
      return { ok: true, id, status } as const;
    }
    if (engine.getState().phase.kind !== 'home') return refused('attemptInUse');
    if (!pending && current.status !== 'ready') return commit();
    for (const old of [pending?.snapshot, current.status === 'ready' ? current.snapshot : undefined]) {
      if (!old) continue;
      const checked = validate(engine, old);
      if (checked.status !== 'ready') return refused('attemptConflict');
      if (!engine.canReplace(checked.snapshot, snapshot)) return refused('attemptLocked');
    }
    return { ...refused('attemptConfirm'), id, replace: commit };
  }

  const list = () => [...new Set([...store.list(), ...failed.keys()])].sort();
  return {
    flush, visibilityLost, importAttempt, usage: store.usage,
    read(id: string) {
      if (failed.has(id)) {
        const checked = inspect(id);
        return checked.status === 'ready' ? checked.snapshot : null;
      }
      const checked = validate(engine, store.read(id));
      return checked.status === 'ready' ? checked.snapshot : null;
    },
    list,
    entries: () => list().map(id => ({ id, status: inspect(id).status })),
    resume: (id: string) => open(id, false),
    continueHere(): Result {
      const id = active();
      if (!id || !engine.getState().readOnly) return { ok: false, reason: 'wrongPhase' };
      return open(id, true);
    },
    exportAttempt(id: string) {
      if (id === active() && !engine.getState().readOnly) {
        const snapshot = engine.snapshot() as AttemptSnapshot;
        return serializeAttempt(snapshot, engine.getState().attempt!.results);
      }
      const checked = inspect(id);
      return checked.status === 'ready' ? serializeAttempt(checked.snapshot, null) : null;
    },
    reset(id: string): WriteOutcome {
      if (active() === id) return { ok: false, error: 'failed' };
      const result = !store.available && failed.has(id) ? { ok: true } as const : store.reset(id);
      if (result.ok) failed.delete(id);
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
