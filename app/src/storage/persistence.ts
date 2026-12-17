import type { Engine, Snapshot } from '../engine';
import type { AttemptStore, WriteOutcome } from './index';

export type SaveStatus = 'pending' | 'saved' | 'failed' | 'unavailable' | 'superseded';

export interface Timers {
  schedule(callback: () => void, ms: number): unknown;
  cancel(handle: unknown): void;
}

const hostTimers: Timers = {
  schedule: (callback, ms) => setTimeout(callback, ms),
  cancel: handle => clearTimeout(handle as ReturnType<typeof setTimeout>)
};

/** One binding per engine. Coalesce ordinary edits from the first dirty event.
 * Lifecycle flushes also checkpoint elapsed time, without writes on idle ticks.
 */
export function attachStorage(engine: Engine, store: AttemptStore, report?: (status: SaveStatus) => void,
    timers: Timers = hostTimers) {
  const failed = new Map<string, Snapshot>();
  let timer: unknown = null;
  let checkpoint = !!engine.getState().attempt;
  let retry = false;

  function cancel() {
    if (timer !== null) timers.cancel(timer);
    timer = null;
  }

  function flush() {
    cancel();
    const { attempt, readOnly } = engine.getState();
    if (readOnly) return;
    // The detached record survives exit, opening setup and switching attempts.
    // Replace a pending save only with a newer state of that same attempt.
    if (checkpoint && attempt) failed.set(attempt.id, engine.snapshot());
    checkpoint = false;
    if (!failed.size) return;
    let status: SaveStatus = 'saved';
    for (const [id, snapshot] of failed) {
      let outcome: WriteOutcome;
      try { outcome = store.write(snapshot); }
      catch { outcome = { ok: false, error: 'failed' }; }
      if (outcome.ok) failed.delete(id);
      else if (outcome.error === 'unavailable') status = 'unavailable';
      else if (status !== 'unavailable') status = 'failed';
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
    if (event.flush) {
      flush();
    } else if (timer === null) {
      timer = timers.schedule(flush, 250);
      if (!failed.size) report?.('pending');
    }
  });

  return {
    flush,
    /** Prefer unsaved work over a stale persisted copy when resuming at home. */
    read(id: string): unknown {
      const record = failed.get(id);
      return record ? JSON.parse(JSON.stringify(record)) : store.read(id);
    },
    list: () => [...new Set([...store.list(), ...failed.keys()])].sort(),
    visibilityLost() {
      if (!engine.getState().readOnly) engine.dispatch({ type: 'tick' });
      flush();
    },
    dispose() {
      flush();
      off();
    }
  };
}
