import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { Scheduler } from '../scheduler';
import { CalculatorSession } from '../session';
import type { Angle, RowOutput } from '../types';
import type { CalculatorExpression } from './state';

/** One answer of the session: every row's output, by row id. */
export type Outputs = ReadonlyMap<string, RowOutput>;

/** What the workspace shows of the evaluation, and how it commits a row. */
export interface Evaluation {
  /**
   * The results for the inputs shown now, once they are computed; empty until then, so every row is drawn as pending.
   * A result of older inputs is never shown beside newer text: a changed row can change any row that uses its name,
   * so no older result is safe to show.
   */
  readonly outputs: Outputs;
  /** True when `outputs` answers the inputs shown now. */
  readonly current: boolean;
  /**
   * Commits these inputs (Enter in a row): their own answer is handed to `settle` once it is computed, even when the
   * inputs change before then. The inputs shown always come first: a commit whose inputs are no longer shown is
   * computed, oldest first, once the inputs shown are answered, so typing never waits for one. Commits settle in the
   * order they were made, whatever order their answers arrive in: one whose inputs are shown is answered with them,
   * and waits for the older commits. A commit whose computation fails (the session refuses its inputs, or a slice of
   * its job throws) is dropped in its turn, unsettled, so it never holds back the ones after it. Unmounting drops them.
   */
  readonly commit: (expressions: readonly CalculatorExpression[], angle: Angle, settle: (outputs: Outputs) => void) => void;
}

/**
 * A scheduler that runs each task on its own macrotask through a message channel, which, unlike a zero timeout, is
 * not throttled to 4 ms after a few nested calls. `close` drops whatever is still queued.
 */
export function channelScheduler(): { schedule: Scheduler; close: () => void } {
  if (typeof MessageChannel === 'undefined') {
    let open = true;
    return { schedule: task => { setTimeout(() => { if (open) task(); }, 0); }, close: () => { open = false; } };
  }
  const channel = new MessageChannel();
  const queue: (() => void)[] = [];
  channel.port1.onmessage = () => { queue.shift()?.(); };
  return {
    schedule: task => { queue.push(task); channel.port2.postMessage(null); },
    close: () => { queue.length = 0; channel.port1.onmessage = null; channel.port1.close(); channel.port2.close(); }
  };
}

const EMPTY: Outputs = new Map();

/** The inputs a request depends on: the angle unit and each row's id and text, in order (visibility does not count). */
export const inputsKey = (expressions: readonly CalculatorExpression[], angle: Angle): string =>
  JSON.stringify([angle, expressions.map(({ id, text }) => [id, text])]);

interface Answer {
  readonly key: string;
  readonly outputs: Outputs;
}

interface Inputs {
  readonly expressions: readonly CalculatorExpression[];
  readonly angle: Angle;
}

/** One commit, until it is settled: its inputs, and their answer once it is known (or `failed` when it cannot be). */
interface Ticket {
  readonly key: string;
  readonly settle: (outputs: Outputs) => void;
  outcome: Outputs | 'failed' | null;
}

interface Live {
  readonly session: CalculatorSession;
  /** The newest request, until it is answered. Every older request was abandoned and never answers. */
  pending: { readonly generation: number; readonly key: string } | null;
  /** The newest answer to the inputs shown at the time: what the rows show. */
  shown: Answer | null;
  /** The newest answer of any request, a commit's included. */
  last: Answer | null;
  /** Inputs whose computation failed; while they are the inputs shown, they are not requested again. */
  failedKey: string | null;
  /** Committed inputs still to compute, by key, oldest first. Commits of the same inputs share one computation. */
  readonly waiting: Map<string, Inputs>;
  /** Every commit not settled yet, in the order it was made (Enter order). */
  readonly queue: Ticket[];
}

/**
 * Evaluates the expressions through one `CalculatorSession` for as long as the workspace is mounted (ADR 0004
 * section 1: cooperative slices on the main thread, generation tokens, stale results discarded). Each change of the
 * inputs shown is a new request, which abandons the one before it at once; committed inputs (`commit`) are computed
 * when the inputs shown are answered, and settled in the order they were committed.
 *
 * The session and its requests live in layout effects. Preact runs a layout effect's cleanup while it unmounts the
 * workspace, but defers a passive one until after the next paint, and a queued slice could run in between. So
 * unmounting (closing the workspace, the policy turning off, access lost) cancels the running job and closes its
 * scheduler at once: a hidden calculator does no further work and publishes nothing.
 */
export function useEvaluation(expressions: readonly CalculatorExpression[], angle: Angle): Evaluation {
  const key = inputsKey(expressions, angle);
  const [published, setPublished] = useState<Answer | null>(null);
  const live = useRef<Live | null>(null);
  const shown = useRef({ expressions, angle, key });
  shown.current = { expressions, angle, key };

  /**
   * Requests the inputs shown now until they are answered, and after that the oldest committed inputs still waiting.
   * The newest request abandons the one before it, so the rows never wait behind a commit.
   */
  function request(state: Live) {
    const wanted = shown.current;
    if (state.shown?.key !== wanted.key && state.last?.key === wanted.key) {
      // Already answered (a commit of exactly these inputs, or an undo back to them): nothing to compute.
      state.shown = state.last;
      setPublished(state.last);
    }
    for (;;) {
      const [committed] = state.waiting;
      const next = state.shown?.key !== wanted.key && state.failedKey !== wanted.key ? wanted
        : committed ? { key: committed[0], ...committed[1] } : null;
      if (!next) {
        if (state.pending) { state.session.cancel(); state.pending = null; }
        return;
      }
      if (state.pending?.key === next.key) return;
      try {
        const generation = state.session.request(next.expressions.map(({ id, text }) => ({ id, text })), next.angle);
        state.pending = { generation, key: next.key };
        return;
      } catch (error) {
        // The session refused these inputs (and abandoned the request before them): go on to the next.
        state.pending = null;
        fail(state, next.key);
        reportError(error);
      }
    }
  }

  /** Inputs whose computation failed: their commits are dropped in their turn, and the rows do not ask for them again. */
  function fail(state: Live, key: string) {
    if (key === shown.current.key) state.failedKey = key;
    resolve(state, key, 'failed');
  }

  /** Gives every commit of these inputs its outcome, then settles commits in Enter order, from the oldest, while they have one. */
  function resolve(state: Live, key: string, outcome: Outputs | 'failed') {
    state.waiting.delete(key);
    for (const ticket of state.queue) if (ticket.key === key && ticket.outcome === null) ticket.outcome = outcome;
    while (state.queue[0]?.outcome) {
      const ticket = state.queue.shift()!;
      if (ticket.outcome === 'failed') continue;
      // One settle that throws must not keep the commits after it waiting.
      try { ticket.settle(ticket.outcome!); } catch (error) { reportError(error); }
    }
  }

  useLayoutEffect(() => {
    const scheduler = channelScheduler();
    let open = true;
    const state: Live = {
      session: new CalculatorSession({
        // A slice that throws ends its job, which will never answer: its inputs fail, and the next request goes.
        schedule: task => scheduler.schedule(() => {
          try { task(); } catch (error) {
            const dead = state.pending;
            state.pending = null;
            if (dead) fail(state, dead.key);
            if (open) request(state);
            reportError(error);
          }
        }),
        now: () => performance.now(),
        onResult: update => {
          const answered = state.pending;
          if (!open || !answered || answered.generation !== update.generation) return;
          state.pending = null;
          const answer: Answer = { key: answered.key, outputs: new Map(update.rows.map(row => [row.id, row])) };
          state.last = answer;
          if (answer.key === shown.current.key) {
            state.shown = answer;
            setPublished(answer);
          }
          resolve(state, answer.key, answer.outputs);
          // The inputs shown if they changed meanwhile, or else the next commit, go now.
          if (open) request(state);
        }
      }),
      pending: null,
      shown: null,
      last: null,
      failedKey: null,
      waiting: new Map(),
      queue: []
    };
    live.current = state;
    return () => {
      open = false;
      state.session.cancel();
      scheduler.close();
      state.waiting.clear();
      state.queue.length = 0;
      live.current = null;
    };
  }, []);

  useLayoutEffect(() => {
    if (live.current) request(live.current);
    // `key` captures exactly the inputs `request` reads.
  }, [key]);

  const current = published?.key === key;
  return {
    outputs: current ? published.outputs : EMPTY,
    current,
    commit(rows, unit, settle) {
      const state = live.current;
      if (!state) return;
      const committed = inputsKey(rows, unit);
      state.queue.push({ key: committed, settle, outcome: null });
      const known = [state.shown, state.last].find(answer => answer?.key === committed);
      // Already answered: settled now, or as soon as the commits before it are.
      if (known) { resolve(state, committed, known.outputs); return; }
      if (!state.waiting.has(committed)) state.waiting.set(committed, { expressions: rows, angle: unit });
      // Computed now if the inputs shown are answered; otherwise in its turn.
      request(state);
    }
  };
}
