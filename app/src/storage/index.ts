import type { Dependencies, Snapshot } from '../engine';

export { attachStorage, type SaveStatus, type Timers } from './persistence';

export type WriteOutcome = { ok: true } | { ok: false; error: 'quota' | 'unavailable' | 'failed' };

export interface AttemptStore {
  list(): string[];
  read(id: string): unknown;
  write(snapshot: Snapshot): WriteOutcome;
}

/** The browser host supplies these to createEngine. The model itself has no globals. */
export function browserDependencies(getQuestions: Dependencies['getQuestions']): Dependencies {
  return {
    clock: Date, getQuestions,
    newId: () => Array.from(crypto.getRandomValues(new Uint8Array(16)), b => b.toString(16).padStart(2, '0')).join('')
  };
}

export function createMemoryStorage(): AttemptStore {
  const records = new Map<string, string>();
  return {
    list: () => [...records.keys()].sort(),
    read: id => JSON.parse(records.get(id) ?? 'null'),
    write(snapshot) {
      if (!snapshot.attempt) return { ok: false, error: 'failed' };
      records.set(snapshot.attempt.id, JSON.stringify(snapshot));
      return { ok: true };
    }
  };
}

const indexKey = 'apcy:v1:index';
const prefix = 'apcy:v1:attempt:';
type Local = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem'>;

export function probeLocalStorage(read: () => Storage | null | undefined = () => globalThis.localStorage): Storage | null {
  try {
    const storage = read();
    if (!storage) return null;
    const key = 'apcy:v1:probe';
    storage.setItem(key, '1');
    storage.removeItem(key);
    return storage;
  } catch {
    return null;
  }
}

export function createLocalStorage(storage: Local | null = probeLocalStorage()): AttemptStore {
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
  // Even a well-formed index can be stale after a crash between the two writes.
  rebuild();
  return {
    list() {
      try { return scan(); } catch { return []; }
    },
    read(id) {
      try {
        const record = JSON.parse(storage?.getItem(prefix + id) ?? 'null');
        return record?.attempt?.id === id ? record : null;
      } catch {
        return null;
      }
    },
    write(snapshot) {
      if (!storage) return { ok: false, error: 'unavailable' };
      if (!snapshot.attempt) return { ok: false, error: 'failed' };
      try {
        storage.setItem(prefix + snapshot.attempt.id, JSON.stringify(snapshot));
      } catch (error) {
        const name = (error as { name?: string } | null)?.name;
        return { ok: false, error: name === 'QuotaExceededError' ? 'quota' :
          name === 'SecurityError' ? 'unavailable' : 'failed' };
      }
      rebuild();
      return { ok: true };
    }
  };
}
