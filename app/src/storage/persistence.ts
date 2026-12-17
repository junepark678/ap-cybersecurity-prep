// Connects the engine to a store: ordinary durable changes are written at most once per 250 ms,
// and a phase change, an exit or a restore is written at once (ADR 0002 section 4). The shell
// calls flush() on visibility loss. A failed write keeps the latest state in memory (the engine
// still holds it) and is retried on the next change or flush.
import type { Engine, Snapshot } from '../engine';
import type { AttemptStore, SaveStatus } from './types';

export const COALESCE_MS = 250;

export interface Timers {
  schedule(fn: () => void, ms: number): unknown;
  cancel(handle: unknown): void;
}

export interface Persistence {
  status(): SaveStatus;
  /** Write any pending change now. */
  flush(): SaveStatus;
  onStatus(listener: (status: SaveStatus) => void): () => void;
  detach(): void;
}

export function attachPersistence(engine: Engine, store: AttemptStore, timers: Timers, windowMs = COALESCE_MS): Persistence {
  let status: SaveStatus = store.available ? 'saved' : 'unavailable';
  let dirty = false;
  let handle: unknown = null;
  const listeners = new Set<(status: SaveStatus) => void>();

  function set(next: SaveStatus) {
    if (next === status) return;
    status = next;
    for (const listener of [...listeners]) listener(next);
  }

  function write(snapshot: Snapshot | null): SaveStatus {
    if (handle !== null) { timers.cancel(handle); handle = null; }
    if (!snapshot || engine.getState().readOnly) { dirty = false; return status; }
    const outcome = store.write(snapshot);
    dirty = !outcome.ok;
    set(outcome.ok ? 'saved' : outcome.error === 'unavailable' ? 'unavailable' : 'failed');
    return status;
  }

  // A dispatch emits flushRequired before changed; the flush already wrote that change.
  let flushedThisDispatch = false;
  const offChanged = engine.on('changed', (event) => {
    const flushed = flushedThisDispatch;
    flushedThisDispatch = false;
    if (flushed && status === 'saved') return;
    if (!event.durable || engine.getState().readOnly) return;
    dirty = true;
    if (status !== 'failed' && status !== 'unavailable') set('pending');
    if (handle === null) handle = timers.schedule(() => { handle = null; if (dirty) write(engine.snapshot()); }, windowMs);
  });
  const offFlush = engine.on('flushRequired', (event) => { write(event.snapshot); flushedThisDispatch = true; });

  return {
    status: () => status,
    flush: () => (dirty ? write(engine.snapshot()) : status),
    onStatus(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    detach() {
      offChanged();
      offFlush();
      if (handle !== null) timers.cancel(handle);
      handle = null;
    }
  };
}
