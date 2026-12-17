import type { Engine, Snapshot } from '../engine';

export interface AttemptStore {
  list(): string[];
  read(id: string): unknown;
  write(snapshot: Snapshot): void;
}

export function createMemoryStorage(): AttemptStore {
  const records = new Map<string, string>();
  return {
    list: () => [...records.keys()].sort(),
    read: id => JSON.parse(records.get(id) ?? 'null'),
    write(snapshot) {
      if (snapshot.attempt) records.set(snapshot.attempt.id, JSON.stringify(snapshot));
    }
  };
}

const indexKey = 'apcy:v1:index';
const prefix = 'apcy:v1:attempt:';
type Local = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem'>;

/** Inject storage after probing access in the host. Never erase unreadable records. */
export function createLocalStorage(storage: Local): AttemptStore {
  function list() {
    const ids: string[] = [];
    for (let i = 0; i < storage.length; i++) {
      const key = storage.key(i);
      if (key?.startsWith(prefix)) ids.push(key.slice(prefix.length));
    }
    return ids.sort();
  }
  function rebuild() {
    const index = JSON.stringify(list());
    if (storage.getItem(indexKey) !== index) storage.setItem(indexKey, index);
  }
  rebuild();
  return {
    list,
    read(id) {
      const record = JSON.parse(storage.getItem(prefix + id) ?? 'null');
      if (record && record.attempt?.id !== id) throw new Error('attemptIdMismatch');
      return record;
    },
    write(snapshot) {
      if (!snapshot.attempt) return;
      storage.setItem(prefix + snapshot.attempt.id, JSON.stringify(snapshot));
      rebuild();
    }
  };
}

export type SaveStatus = 'pending' | 'saved' | 'failed';

/** Subscribe once per sitting. The shell forwards lifecycle signals here.
 * The coalescing window bounds scheduled work. Disk commit is asynchronous.
 */
export function attachStorage(engine: Engine, store: AttemptStore, report?: (status: SaveStatus) => void) {
  let timer: ReturnType<typeof setTimeout> | undefined;
  let immediate = false;
  let dirty = false;

  function cancel() {
    clearTimeout(timer);
    timer = undefined;
  }
  function flush() {
    cancel();
    if (!dirty || engine.getState().readOnly) return;
    try {
      store.write(engine.snapshot());
    } catch {
      report?.('failed');
      return;
    }
    dirty = false;
    report?.('saved');
  }
  function force() { immediate = true; }
  const off = [
    engine.on('phaseChanged', force),
    engine.on('positionChanged', force),
    engine.subscribe(() => {
      const { attempt, readOnly } = engine.getState();
      if (!attempt || readOnly) {
        cancel();
        dirty = immediate = false;
        return;
      }
      dirty = true;
      if (immediate) {
        immediate = false;
        flush();
      } else if (timer === undefined) {
        timer = setTimeout(flush, 250);
        report?.('pending');
      }
    })
  ];
  return {
    flush,
    visibilityLost() {
      engine.dispatch({ type: 'tick' });
      flush();
    },
    dispose() {
      flush();
      off.forEach(unsubscribe => unsubscribe());
    }
  };
}
