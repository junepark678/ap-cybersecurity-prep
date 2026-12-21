import type { OpenVersionedExam } from '../engine/plan';
import type { fitsPlanSnapshot, inspectPlanSnapshot, PlanSnapshot } from '../engine/plan-snapshot';
import type { PlanState } from '../engine/plan-session';
import { fields } from './files';
import { probeLocalStorage } from './index';

const prefix = 'apcy:v2:attempt:';
const clockKey = (id: string, owner: string) => `apcy:v2:clock:${id}:${owner}`;
const format = 'apcy-attempt';

type Local = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem' | 'removeItem'>;
type Header = Pick<PlanSnapshot, 'id' | 'examId' | 'examHash'>;
type Stored = { owner: string; snapshot: PlanSnapshot; order?: number };
type Lock = <T>(operation: () => T) => T | Promise<T>;

const lockName = 'apcy:v2:attempts';
const immediate: Lock = operation => operation();

function browserLock(): Lock | undefined {
  const locks = navigator.locks;
  if (locks) return operation => locks.request(lockName, operation);
  if (!globalThis.indexedDB) return undefined;

  // A read/write transaction serializes callbacks across windows when Web Locks
  // is unavailable. All persistent writers must enter the same transaction.
  let database: Promise<IDBDatabase> | undefined;
  return async operation => {
    database ??= new Promise<IDBDatabase>((resolve, reject) => {
      const request = indexedDB.open(lockName);
      request.onupgradeneeded = () => { request.result.createObjectStore('mutex'); };
      request.onerror = () => reject(request.error);
      request.onsuccess = () => {
        const db = request.result;
        db.onclose = () => { database = undefined; };
        db.onversionchange = () => {
          db.close();
          database = undefined;
        };
        resolve(db);
      };
    }).catch(error => {
      database = undefined;
      throw error;
    });
    const db = await database;
    return new Promise((resolve, reject) => {
      const transaction = db.transaction('mutex', 'readwrite');
      const request = transaction.objectStore('mutex').get(lockName);
      let result: ReturnType<typeof operation>;
      request.onsuccess = () => {
        try { result = operation(); }
        catch (error) { reject(error); }
      };
      transaction.oncomplete = () => resolve(result);
      transaction.onabort = () => reject(transaction.error);
    });
  };
}

export const maxPlanFileBytes = 2 * 1024 * 1024;
export async function readPlanFile(file: Pick<File, 'size' | 'text'>) {
  if (file.size > maxPlanFileBytes) throw new Error('Attempt file is too large');
  return parsePlanFile(await file.text());
}

export function newPlanId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), byte => byte.toString(16).padStart(2, '0')).join('');
}

export function serializePlanAttempt(snapshot: PlanSnapshot) {
  return JSON.stringify({ format, version: 2, examId: snapshot.examId, examHash: snapshot.examHash, snapshot });
}

const byteLength = (json: string) => new TextEncoder().encode(json).length;
export function parsePlanFile(json: string): PlanSnapshot {
  if (byteLength(json) > maxPlanFileBytes) throw new Error('Attempt file is too large');
  const file = JSON.parse(json);
  if (!fields(file, ['format', 'version', 'examId', 'examHash', 'snapshot']) || file.format !== format || file.version !== 2 ||
      file.snapshot?.version !== 2 || file.examId !== file.snapshot.examId || file.examHash !== file.snapshot.examHash)
    throw new Error('Invalid attempt file');
  return file.snapshot;
}

export function createPlanAttempts({ inspect, fits }: {
  inspect: typeof inspectPlanSnapshot; fits: typeof fitsPlanSnapshot;
}, source?: Local | null, lock?: Lock) {
  const fileBytesLeft = (snapshot: PlanSnapshot) => maxPlanFileBytes - byteLength(serializePlanAttempt(snapshot));
  if (source === undefined) {
    lock ??= browserLock();
    source = lock ? probeLocalStorage() : null;
  }
  const transact = source ? lock ?? immediate : immediate;
  const memory = new Map<string, string>();
  const read = (id: string) => source ? source.getItem(prefix + id) : memory.get(id) ?? null;

  function write(id: string, value: Stored, expected: string | null) {
    if (read(id) !== expected) throw new Error('Attempt ownership changed');
    if (expected !== null) {
      const previous = decode(expected, id).snapshot.state;
      const next = value.snapshot.state;
      // The grader an attempt was created under is part of its routes and results (ADR 0003, #372).
      if (previous.numericGrader !== next.numericGrader) throw new Error('Attempt grader cannot change');
      // A module's recorded time is final once it locks (#373); an attempt that records none never starts to.
      if ((previous.times === undefined) !== (next.times === undefined) ||
          Object.entries(previous.times ?? {}).some(([module, time]) =>
            next.times?.[module]?.used !== time.used || next.times[module].endedBy !== time.endedBy))
        throw new Error('Recorded time cannot change');
      for (const [module, decision] of Object.entries(previous.routes)) {
        const candidate = next.routes[module];
        if (!candidate || candidate.branch !== decision.branch || candidate.rule.kind !== decision.rule.kind ||
            candidate.rule.v !== decision.rule.v || candidate.rule.threshold !== decision.rule.threshold ||
            candidate.counts?.correct !== decision.counts?.correct || candidate.counts?.scorable !== decision.counts?.scorable)
          throw new Error('Committed route cannot change');
      }
    }
    const raw = JSON.stringify(value);
    if (source) source.setItem(prefix + id, raw);
    else memory.set(id, raw);
    if (read(id) !== raw) throw new Error('Attempt was not saved');
    return raw;
  }

  function decode(raw: string | null, id: string): Stored {
    const value = JSON.parse(raw ?? 'null');
    if (!(fields(value, ['owner', 'snapshot']) || fields(value, ['owner', 'snapshot', 'order'])) || typeof value.owner !== 'string' || value.snapshot?.id !== id ||
        (value.order !== undefined && (!Number.isSafeInteger(value.order) || value.order < 1)))
      throw new Error('Invalid saved attempt');
    return value;
  }

  function savedIds() {
    return source ? Array.from({ length: source.length }, (_, i) => source.key(i))
      .filter(key => key?.startsWith(prefix)).map(key => key!.slice(prefix.length)) : [...memory.keys()];
  }

  function nextOrder() {
    return savedIds().reduce((max, id) => {
      try { return Math.max(max, decode(read(id), id).order ?? 0); } catch { return max; }
    }, 0) + 1;
  }

  function bind(exam: OpenVersionedExam, header: Header & Pick<PlanSnapshot, 'options'>, expected: string | null,
      initial?: PlanState) {
    const { id, examId, examHash, options } = header;
    const owner = newPlanId();
    let order = expected === null ? undefined : decode(expected, id).order;
    const clock = clockKey(id, owner);
    const owns = () => {
      try { return read(id) === expected; } catch { return false; }
    };
    const snapshot = ({ saveFailed: _saveFailed, ...state }: PlanState): PlanSnapshot =>
      ({ version: 2, id, examId, examHash, options, state: { ...state, error: false } });
    return {
      initial, transact, snapshot,
      fitsEdit(state: PlanState) {
        const next = snapshot(state);
        return fits(next, fileBytesLeft(next), exam);
      },
      owns,
      flushClock(now: number) {
        // Unload can interrupt an asynchronous lock request. Use an
        // owner-specific scalar so this write cannot roll back the snapshot.
        if (source && expected !== null && owns()) source.setItem(clock, String(now));
      },
      save(state: PlanState) {
        const next = snapshot(state);
        if (!fits(next, Infinity)) throw new Error('Attempt exceeds the snapshot budget');
        if (expected === null) order = nextOrder();
        expected = write(id, { owner, order, snapshot: next }, expected);
      }
    };
  }

  return {
    memoryOnly: !source,
    list(): Header[] {
      return savedIds().flatMap(id => {
        try {
          const { snapshot: { examId, examHash }, order = 0 } = decode(read(id), id);
          return typeof examId === 'string' && typeof examHash === 'string' ? [{ id, examId, examHash, order }] : [];
        } catch { return []; }
      }).sort((a, b) => a.order - b.order || a.id.localeCompare(b.id));
    },
    start(exam: OpenVersionedExam, header: Header & Pick<PlanSnapshot, 'options'>) {
      return bind(exam, header, null);
    },
    async open(exam: OpenVersionedExam, id: string) {
      return transact(() => {
        const raw = read(id);
        const previous = decode(raw, id);
        const { snapshot, calculatorReset, annotationsReset } = inspect(exam, previous.snapshot);
        const key = clockKey(id, previous.owner);
        const lastObserved = Number(source?.getItem(key) ?? 0);
        const initial = !snapshot.state.left && Number.isSafeInteger(lastObserved) && lastObserved <= 8_640_000_000_000_000 &&
            lastObserved > snapshot.state.now ? { ...snapshot.state, now: lastObserved } : snapshot.state;
        const binding = bind(exam, snapshot, raw, initial);
        binding.save(initial);
        try { source?.removeItem(key); } catch { /* The previous owner is no longer used. */ }
        return { ...binding, calculatorReset, annotationsReset, options: snapshot.options, initial };
      });
    },
    async import(exam: OpenVersionedExam, value: unknown) {
      const { snapshot } = inspect(exam, value, { importing: true });
      // A portable file carries no revision, so an ID collision is a conflict.
      const portable = value as PlanSnapshot;
      const normalized = { ...snapshot, state: { ...snapshot.state, error: false } };
      if (fileBytesLeft(portable) < 0 || !fits(normalized, fileBytesLeft(normalized), exam)) throw new Error('Invalid attempt file');
      await transact(() => write(snapshot.id, { owner: newPlanId(), order: nextOrder(), snapshot: portable }, null));
    },
    export(exam: OpenVersionedExam, id: string) {
      const { snapshot } = decode(read(id), id);
      inspect(exam, snapshot);
      return serializePlanAttempt(snapshot);
    }
  };
}
