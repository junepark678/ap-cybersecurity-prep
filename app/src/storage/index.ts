import { routeCheckpoints } from './route-checkpoints';
import type { RouteCheckpointPort } from '../engine/plan-session';
import type { Dependencies, Snapshot } from '../engine';
import { migrate, portableRevision } from './snapshot';

export { attachStorage, sameRecord, type RecordIdentity, type SaveStatus, type Timers } from './persistence';
export { downloadAttempt } from './files';

export type WriteOutcome = { ok: true } |
  { ok: false; error: 'quota' | 'unavailable' | 'failed' | 'superseded' };

// A reset followed by an identical import can reuse the writer and revision.
// recordId identifies one lifetime of the key, independent of storage events.
export interface Stamp { revision: number; writerId: string; recordId?: string; unordered?: true; raw?: string }
type RecordRead = { status: 'ready'; stamp: Stamp; snapshot: Snapshot } |
  { status: 'unreadable'; raw: string } | { status: 'missing' | 'unavailable' };

export interface AttemptStore {
  available: boolean;
  routes: RouteCheckpointPort;
  list(): string[];
  read(id: string): Snapshot | null;
  inspect(id: string): RecordRead;
  base(id: string): Stamp | null;
  revision(id: string): number | null;
  changed(id: string, expected?: Stamp | null, observed?: RecordRead): boolean;
  write(snapshot: Snapshot, expected?: Stamp | null, importedRevision?: number | null): WriteOutcome;
  reset(id: string, expectedRaw: string | null): WriteOutcome;
  usage(): { largeAttempts: string[]; total: number; overBudget: boolean } | null;
  watch?(listener: (id: string | null) => void): () => void;
}

function randomId() {
  return Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, '0')).join('');
}

/** The browser host supplies these to createEngine. The model itself has no globals. */
export function browserDependencies(getQuestions: Dependencies['getQuestions']): Dependencies {
  return { clock: Date, getQuestions, newId: randomId };
}

const indexKey = 'apcy:v1:index';
const prefix = 'apcy:v1:attempt:';
type Local = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem' | 'removeItem'>;

export function probeLocalStorage(): Storage | null;
export function probeLocalStorage<T extends Local>(read: () => T | null | undefined): T | null;
export function probeLocalStorage(read: () => Local | null | undefined = () => globalThis.localStorage) {
  try {
    const storage = read();
    if (!storage) return null;
    const key = 'apcy:v1:probe:' + randomId();
    try {
      storage.setItem(key, '1');
      if (storage.getItem(key) !== '1') return null;
    } finally {
      storage.removeItem(key);
    }
    return storage.getItem(key) === null ? storage : null;
  } catch {
    return null;
  }
}

function failure(error: unknown): WriteOutcome {
  const name = (error as { name?: string } | null)?.name;
  return { ok: false, error: name === 'QuotaExceededError' ? 'quota' :
    name === 'SecurityError' ? 'unavailable' : 'failed' };
}

function decode(id: string, raw: string | null): RecordRead {
  if (raw === null) return { status: 'missing' };
  try {
    const record = JSON.parse(raw);
    // B0.5 stored bare v1 snapshots. Only an actual save upgrades one.
    const legacy = record?.version === 1 && !('snapshot' in record);
    const stamp: Stamp = legacy ? { revision: 0, writerId: '', unordered: true } :
      { revision: record.revision, writerId: record.writerId };
    if (record.unordered === true) stamp.unordered = true;
    if (!legacy && 'recordId' in record) {
      if (typeof record.recordId !== 'string' || !/^[a-f0-9]{32}$/.test(record.recordId)) return { status: 'unreadable', raw };
      stamp.recordId = record.recordId;
    }
    const snapshot = migrate(legacy ? record : record.snapshot);
    if (snapshot?.attempt?.id === id && (legacy || (Object.keys(record).length === Object.keys(stamp).length + 1 &&
        Number.isSafeInteger(stamp.revision) && stamp.revision > 0 &&
        typeof stamp.writerId === 'string' && stamp.writerId.length > 0))) {
      return { status: 'ready', stamp: { ...stamp, raw }, snapshot };
    }
  } catch { /* Keep the original bytes, including unparseable JSON. */ }
  return { status: 'unreadable', raw };
}

function matches(current: RecordRead, expected: Stamp | null) {
  return expected === null ? current.status === 'missing' : current.status === 'ready' &&
    current.stamp.revision === expected.revision && current.stamp.writerId === expected.writerId &&
    current.stamp.recordId === expected.recordId && current.stamp.unordered === expected.unordered &&
    (expected.raw === undefined || current.stamp.raw === expected.raw);
}

function records(storage: Local | null): AttemptStore {
  const writerId = randomId();
  // A listing or another read must never rebase a pending write.
  const bases = new Map<string, Stamp | null>();
  function scan() {
    const ids: string[] = [];
    if (storage) {
      for (let i = 0; i < storage.length; i++) {
        const key = storage.key(i);
        if (key?.startsWith(prefix)) ids.push(key.slice(prefix.length));
      }
    }
    return ids.sort();
  }
  function rebuild() {
    if (!storage) return;
    try {
      const index = JSON.stringify(scan());
      if (storage.getItem(indexKey) !== index) storage.setItem(indexKey, index);
    } catch {
      // The record remains authoritative if the derived index cannot be written.
    }
  }
  function inspect(id: string): RecordRead {
    try { if (storage) return decode(id, storage.getItem(prefix + id)); }
    catch { /* A read error cannot authorize overwriting a record. */ }
    return { status: 'unavailable' };
  }
  rebuild();
  return {
    available: !!storage,
    routes: routeCheckpoints(storage),
    list() {
      try { return scan(); } catch { return []; }
    },
    inspect,
    base: id => bases.get(id) ?? null,
    revision(id) { return portableRevision(bases.get(id)); },
    read(id) {
      const entry = inspect(id);
      if (entry.status !== 'ready') return null;
      if (!bases.has(id)) bases.set(id, entry.stamp);
      return entry.snapshot;
    },
    changed(id, expected = bases.get(id) ?? null, entry = inspect(id)) {
      return entry.status !== 'unavailable' && !matches(entry, expected);
    },
    write(snapshot, expected, importedRevision) {
      if (!storage) return { ok: false, error: 'unavailable' };
      if (!snapshot.attempt) return { ok: false, error: 'failed' };
      const id = snapshot.attempt.id;
      const key = prefix + id;
      const base = expected === undefined ? bases.get(id) ?? null : expected;
      if (!bases.has(id)) bases.set(id, base);
      const previousRevision = base?.revision ?? 0;
      const revision = importedRevision ?? previousRevision + 1;
      if (!Number.isSafeInteger(revision) || revision <= previousRevision) return { ok: false, error: 'failed' };
      // A local write counter cannot establish portable order for a
      // revisionless import or a legacy snapshot.
      const stamp: Stamp = { revision, writerId, recordId: base?.recordId ?? randomId() };
      if (importedRevision === null || base?.unordered) stamp.unordered = true;
      try {
        const raw = JSON.stringify({ ...stamp, snapshot });
        const previous = storage.getItem(key);
        const current = decode(id, previous);
        if (!matches(current, base) || (current.status === 'ready' &&
            current.snapshot.phase.kind === 'finished' && snapshot.phase.kind !== 'finished') ||
            storage.getItem(key) !== previous) return { ok: false, error: 'superseded' };
        storage.setItem(key, raw);
        // A read can become unavailable after storage accepted the write.
        // Keep its stamp so recovery cannot mistake our own write for a rival.
        let stored: string | null;
        try { stored = storage.getItem(key); } catch { stored = raw; }
        if (stored !== raw) {
          if (stored !== previous) return { ok: false, error: 'superseded' };
          return { ok: false, error: 'failed' };
        }
        bases.set(id, stamp);
      } catch (error) { return failure(error); }
      rebuild();
      return { ok: true };
    },
    reset(id, expectedRaw) {
      if (!storage) return { ok: false, error: 'unavailable' };
      try {
        // Consent is for these exact bytes, including unreadable records.
        // A memory-only attempt must never remove a new occupant of its key.
        const key = prefix + id;
        if (storage.getItem(key) !== expectedRaw) return { ok: false, error: 'superseded' };
        if (expectedRaw !== null) storage.removeItem(key);
        bases.delete(id);
      } catch (error) { return failure(error); }
      rebuild();
      return { ok: true };
    },
    usage() {
      if (!storage) return null;
      try {
        let total = indexKey.length + (storage.getItem(indexKey)?.length ?? 0);
        const largeAttempts = scan().filter(id => {
          const key = prefix + id;
          const size = key.length + (storage.getItem(key)?.length ?? 0);
          total += size;
          return size > 400_000;
        });
        return { largeAttempts, total, overBudget: total > 2_500_000 };
      } catch { return null; }
    }
  };
}

export function createLocalStorage(source?: Local | null): AttemptStore {
  const storage = source === undefined ? probeLocalStorage() : probeLocalStorage(() => source);
  const store = records(storage);
  if (storage && typeof window !== 'undefined') {
    store.watch = listener => {
      const changed = (event: StorageEvent) => {
        if (event.storageArea !== storage) return;
        if (event.key === null) listener(null);
        else if (event.key.startsWith(prefix)) listener(event.key.slice(prefix.length));
      };
      window.addEventListener('storage', changed);
      return () => window.removeEventListener('storage', changed);
    };
  }
  return store;
}

export function createMemoryStorage(): AttemptStore {
  const data = new Map<string, string>();
  return records({
    get length() { return data.size; },
    key: i => Array.from(data.keys())[i] ?? null,
    getItem: key => data.get(key) ?? null,
    setItem: (key, value) => { data.set(key, value); },
    removeItem: key => { data.delete(key); }
  });
}
