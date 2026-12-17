// The in-memory adapter: the fallback when storage is unavailable, and the store tests use.
import type { Snapshot } from '../engine';
import { newestFirst, summarize } from './summary';
import type { AttemptStore, AttemptSummary, StoredRecord } from './types';

export function createMemoryStore(now: () => number): AttemptStore {
  const records = new Map<string, { record: StoredRecord; summary: AttemptSummary }>();
  return {
    kind: 'memory',
    available: true,
    list: () => [...records.values()].map((entry) => ({ ...entry.summary })).sort(newestFirst),
    read(id) {
      const entry = records.get(id);
      return entry ? JSON.parse(JSON.stringify(entry.record)) as StoredRecord : null;
    },
    write(snapshot: Snapshot) {
      const revision = (records.get(snapshot.id)?.record.revision ?? 0) + 1;
      const savedAt = now();
      const record: StoredRecord = { v: 1, revision, savedAt, snapshot: JSON.parse(JSON.stringify(snapshot)) };
      records.set(snapshot.id, { record, summary: summarize(snapshot, revision, savedAt) });
      return { ok: true, revision };
    },
    remove: (id) => records.delete(id)
  };
}
