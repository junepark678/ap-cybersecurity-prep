// A basic localStorage adapter (ADR 0001 section 5, ADR 0002 section 4). Keys carry the app
// prefix and nothing else is touched: no clear(), no foreign keys. The record is written first and
// the derived index second, and a missing or corrupt index is rebuilt from the prefixed keys.
import type { Snapshot } from '../engine';
import { newestFirst, summarize } from './summary';
import type { AttemptStore, AttemptSummary, StoredRecord, WriteOutcome } from './types';

export const KEY_PREFIX = 'apcy:v1:';
export const INDEX_KEY = `${KEY_PREFIX}index`;
export const ATTEMPT_PREFIX = `${KEY_PREFIX}attempt:`;
const PROBE_KEY = `${KEY_PREFIX}probe`;

/**
 * Reads `localStorage` behind every way it can fail: the property access can throw, the value can
 * be null, and a write can throw. Returns null when it cannot be used.
 */
export function probeLocalStorage(read: () => Storage | null | undefined = () => globalThis.localStorage): Storage | null {
  try {
    const storage = read();
    if (!storage) return null;
    storage.setItem(PROBE_KEY, '1');
    storage.removeItem(PROBE_KEY);
    return storage;
  } catch {
    return null;
  }
}

function parse(text: string | null): unknown {
  if (text === null) return null;
  try { return JSON.parse(text); } catch { return null; }
}

function isRecord(value: unknown): value is StoredRecord {
  const r = value as StoredRecord;
  return typeof r === 'object' && r !== null && r.v === 1 && Number.isSafeInteger(r.revision) && typeof r.savedAt === 'number' &&
    typeof r.snapshot === 'object' && r.snapshot !== null;
}

function summaryOf(record: StoredRecord): AttemptSummary | null {
  const s = record.snapshot as Snapshot;
  if (typeof s.id !== 'string' || typeof s.examId !== 'string' || typeof s.phase?.kind !== 'string') return null;
  return summarize(s, record.revision, record.savedAt);
}

export function createLocalStore(now: () => number, storage: Storage | null = probeLocalStorage()): AttemptStore {
  function rebuild(): AttemptSummary[] {
    const found: AttemptSummary[] = [];
    if (!storage) return found;
    for (let i = 0; i < storage.length; i++) {
      const key = storage.key(i);
      if (!key?.startsWith(ATTEMPT_PREFIX)) continue;
      const record = parse(storage.getItem(key));
      const summary = isRecord(record) ? summaryOf(record) : null;
      if (summary && key === ATTEMPT_PREFIX + summary.id) found.push(summary);
    }
    return found.sort(newestFirst);
  }

  function index(): AttemptSummary[] {
    if (!storage) return [];
    const stored = parse(storage.getItem(INDEX_KEY)) as { v?: number; attempts?: AttemptSummary[] } | null;
    if (stored?.v === 1 && Array.isArray(stored.attempts)) return stored.attempts;
    return rebuild();
  }

  return {
    kind: 'local',
    available: storage !== null,
    list: () => index().slice().sort(newestFirst),
    read(id) {
      if (!storage) return null;
      try {
        const record = parse(storage.getItem(ATTEMPT_PREFIX + id));
        return isRecord(record) ? record : null;
      } catch {
        return null;
      }
    },
    write(snapshot: Snapshot): WriteOutcome {
      if (!storage) return { ok: false, error: 'unavailable' };
      try {
        const previous = parse(storage.getItem(ATTEMPT_PREFIX + snapshot.id));
        const revision = (isRecord(previous) ? previous.revision : 0) + 1;
        const savedAt = now();
        const record: StoredRecord = { v: 1, revision, savedAt, snapshot };
        storage.setItem(ATTEMPT_PREFIX + snapshot.id, JSON.stringify(record));
        const attempts = index().filter((entry) => entry.id !== snapshot.id);
        attempts.push(summarize(snapshot, revision, savedAt));
        // The index is derived; if this write fails the record still stands and list() rebuilds.
        try { storage.setItem(INDEX_KEY, JSON.stringify({ v: 1, attempts: attempts.sort(newestFirst) })); } catch { storage.removeItem(INDEX_KEY); }
        return { ok: true, revision };
      } catch (error) {
        return { ok: false, error: (error as { name?: string })?.name === 'QuotaExceededError' ? 'quota' : 'failed' };
      }
    },
    remove(id) {
      if (!storage || storage.getItem(ATTEMPT_PREFIX + id) === null) return false;
      try {
        storage.removeItem(ATTEMPT_PREFIX + id);
        storage.setItem(INDEX_KEY, JSON.stringify({ v: 1, attempts: index().filter((entry) => entry.id !== id) }));
        return true;
      } catch {
        return false;
      }
    }
  };
}
