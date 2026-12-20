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
   * computed, oldest first, once the inputs shown are answered, so typing never waits for one. Unmounting drops them.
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

interface Live {
  readonly session: CalculatorSession;
  /** The newest request, until it is answered. Every older request was abandoned and never answers. */
  pending: { readonly generation: number; readonly key: string } | null;
  /** The newest answer to the inputs shown at the time: what the rows show. */
  shown: Answer | null;
  /** The newest answer of any request, a commit's included. */
  last: Answer | null;
  /** Committed inputs waiting for their answer, by key, oldest first. */
  readonly commits: Map<string, Committed>;
}

interface Committed {
  readonly expressions: readonly CalculatorExpression[];
  readonly angle: Angle;
  readonly settles: ((outputs: Outputs) => void)[];
}

/**
 * Evaluates the expressions through one `CalculatorSession` for as long as the workspace is mounted (ADR 0004
 * section 1: cooperative slices on the main thread, generation tokens, stale results discarded). Each change of the
 * inputs shown is a new request, which abandons the one before it at once; committed inputs (`commit`) are computed
 * when the inputs shown are answered.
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
    const [committed] = state.commits;
    const next = state.shown?.key !== wanted.key ? wanted : committed ? { key: committed[0], ...committed[1] } : null;
    if (!next) {
      if (state.pending) { state.session.cancel(); state.pending = null; }
      return;
    }
    if (state.pending?.key === next.key) return;
    const generation = state.session.request(next.expressions.map(({ id, text }) => ({ id, text })), next.angle);
    state.pending = { generation, key: next.key };
  }

  useLayoutEffect(() => {
    const scheduler = channelScheduler();
    let open = true;
    const state: Live = {
      session: new CalculatorSession({
        schedule: scheduler.schedule,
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
          const committed = state.commits.get(answer.key);
          state.commits.delete(answer.key);
          for (const settle of committed?.settles ?? []) settle(answer.outputs);
          // The inputs shown if they changed meanwhile, or else the next commit, go now.
          if (open) request(state);
        }
      }),
      pending: null,
      shown: null,
      last: null,
      commits: new Map()
    };
    live.current = state;
    return () => {
      open = false;
      state.session.cancel();
      scheduler.close();
      state.commits.clear();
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
      const known = [state.shown, state.last].find(answer => answer?.key === committed);
      if (known) { settle(known.outputs); return; }
      const waiting = state.commits.get(committed);
      if (waiting) waiting.settles.push(settle);
      else state.commits.set(committed, { expressions: rows, angle: unit, settles: [settle] });
      // Computed now if the inputs shown are answered; otherwise in its turn.
      request(state);
    }
  };
}
