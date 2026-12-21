import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { Scheduler } from '../scheduler';
import { CalculatorSession } from '../session';
import type { Angle, RowOutput } from '../types';
import type { CalculatorExpression } from './state';

/** One answer of the session: every row's output, by row id. */
export type Outputs = ReadonlyMap<string, RowOutput>;

/** Why a commit never settles: its computation failed, or more commits waited than are kept. */
export type Missed = 'failed' | 'dropped';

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
   * True when the inputs shown now could not be computed: the session refused them, or a slice of their job threw.
   * `outputs` is empty, as while pending, and they are not asked for again until the inputs shown change (an edit,
   * undo, the angle unit); new inputs are always asked for, those that failed before included.
   */
  readonly failed: boolean;
  /**
   * True when `failed` and commits of exactly these inputs were waiting when they failed: each of those says the failure
   * itself, by its row, in its turn (`missed`), at once or once the older commits have settled (#350).
   */
  readonly failedCommitted: boolean;
  /**
   * Commits these inputs (Enter in `row`): their own answer is handed to `settle` once it is computed, even when the
   * inputs change before then. The inputs shown always come first: a commit whose inputs are no longer shown is
   * computed, oldest first, once the inputs shown are answered, so typing never waits for one. Commits settle in the
   * order they were made, whatever order their answers arrive in: one whose inputs are shown is answered with them,
   * and waits for the older commits. A commit whose computation fails (the session refuses its inputs, or a slice of
   * its job throws) is dropped in its turn, unsettled, so it never holds back the ones after it. A repeat of the
   * newest commit still waiting (the same row, the same inputs) is that commit, unless that one failed: the repeat is
   * then a retry, with its own answer. At most `MAX_WAITING_COMMITS` wait at once (see `CommitQueue`). Unmounting
   * drops them. `missed`, when given, hears of a commit that will never settle, in its turn: its computation `failed`,
   * or it was `dropped` past the cap; unmounting tells it nothing.
   */
  readonly commit: (expressions: readonly CalculatorExpression[], angle: Angle, row: string, settle: (outputs: Outputs) => void,
    missed?: (reason: Missed) => void) => void;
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

/** Inputs to compute: the rows and the angle unit, and their `inputsKey`. */
export interface Inputs {
  readonly key: string;
  readonly expressions: readonly CalculatorExpression[];
  readonly angle: Angle;
}

/**
 * The most commits that wait to settle at once. A commit waits only while an older one is computing, and every job
 * ends within the step budget, so in use one or two wait; this bounds what held Enters can pile up. A commit past it
 * drops the oldest one still waiting, unsettled, as a failed one is (and says so to its `missed`, #350): its row keeps its result, but that Enter is not
 * said or recorded. The newest Enter is the one the person is waiting to hear.
 */
export const MAX_WAITING_COMMITS = 16;

/** One computation that commits wait for: shared by every commit of the same inputs. */
interface Computation {
  readonly inputs: Inputs;
  /** The answer once it is known, or `failed` when it cannot be. */
  outcome: Outputs | 'failed' | null;
  /** How many waiting commits it answers; one that answers none is not computed. */
  commits: number;
}

/** One commit, until it is settled. */
interface Ticket {
  readonly computation: Computation;
  readonly row: string;
  readonly settle: (outputs: Outputs) => void;
  readonly missed?: (reason: Missed) => void;
}

/**
 * The commits of one workspace that are not settled yet, and the inputs they still need computed. Every operation is
 * constant time, apart from settling (once per commit): commits of the same inputs share one `Computation`, so an
 * answer reaches all of them at once, without a search of the queue.
 */
export class CommitQueue {
  /** Every commit not settled yet, in the order it was made (Enter order). At most `MAX_WAITING_COMMITS`. */
  private readonly tickets: Ticket[] = [];
  /** Computations whose outcome is not known yet, by inputs key, oldest first. */
  private readonly unknown = new Map<string, Computation>();

  /** How many commits wait to settle. */
  get size(): number { return this.tickets.length; }

  /** The oldest committed inputs still to compute, or null when every waiting commit has its outcome. */
  next(): Inputs | null {
    for (const computation of this.unknown.values()) return computation.inputs;
    return null;
  }

  /**
   * Adds a commit of `inputs` in `row`. `known` is their answer when it is already known: with nothing older waiting
   * the commit settles at once, and otherwise as soon as the older ones have. A repeat of the newest waiting commit
   * (the same row and inputs, so the same words and History entry) adds nothing: Enter held down, or Enter again on
   * the same row, queues no more than one. A commit whose computation failed is the exception: a repeat of it is a
   * retry, never merged into it. That is the only way a new commit can meet one with an outcome: a settled commit has
   * left the queue, and `unknown` holds only computations still to answer.
   */
  add(inputs: Inputs, row: string, known: Outputs | null, settle: (outputs: Outputs) => void, missed?: (reason: Missed) => void): void {
    const newest = this.tickets[this.tickets.length - 1];
    if (newest && newest.row === row && newest.computation.inputs.key === inputs.key && newest.computation.outcome !== 'failed') return;
    if (known && !this.tickets.length) { settleSafely(settle, known); return; }
    let computation = known ? { inputs, outcome: known, commits: 0 } : this.unknown.get(inputs.key);
    if (!computation) {
      computation = { inputs, outcome: null, commits: 0 };
      this.unknown.set(inputs.key, computation);
    }
    computation.commits += 1;
    this.tickets.push({ computation, row, settle, missed });
    while (this.tickets.length > MAX_WAITING_COMMITS) {
      const oldest = this.tickets.shift()!;
      this.drop(oldest);
      missSafely(oldest, 'dropped');
    }
    this.settleReady();
  }

  /**
   * Gives the commits of these inputs their outcome, then settles commits in Enter order, from the oldest, while they
   * have one. True when any commit was waiting for these inputs: each hears its outcome in its turn, now or later.
   */
  resolve(key: string, outcome: Outputs | 'failed'): boolean {
    const computation = this.unknown.get(key);
    // Counted before they settle: settling takes them off the queue.
    const waiting = !!computation && computation.commits > 0;
    if (computation) {
      this.unknown.delete(key);
      computation.outcome = outcome;
    }
    this.settleReady();
    return waiting;
  }

  /** Drops every commit, unsettled. */
  clear(): void {
    this.tickets.length = 0;
    this.unknown.clear();
  }

  private settleReady(): void {
    while (this.tickets[0]?.computation.outcome) {
      const ticket = this.tickets.shift()!;
      this.drop(ticket);
      const { outcome } = ticket.computation;
      if (outcome === 'failed') missSafely(ticket, 'failed');
      else settleSafely(ticket.settle, outcome!);
    }
  }

  /** A commit leaves the queue: a computation no waiting commit needs is not computed. */
  private drop(ticket: Ticket): void {
    const { computation } = ticket;
    computation.commits -= 1;
    if (computation.commits === 0 && computation.outcome === null) this.unknown.delete(computation.inputs.key);
  }
}

/** One settle that throws must not keep the commits after it waiting. */
function settleSafely(settle: (outputs: Outputs) => void, outputs: Outputs): void {
  try { settle(outputs); } catch (error) { reportError(error); }
}

/** Nor one that hears of a commit that will never settle. */
function missSafely(ticket: Ticket, reason: Missed): void {
  try { ticket.missed?.(reason); } catch (error) { reportError(error); }
}

interface Live {
  readonly session: CalculatorSession;
  /** The newest request, until it is answered. Every older request was abandoned and never answers. */
  pending: { readonly generation: number; readonly key: string } | null;
  /** The newest answer to the inputs shown at the time: what the rows show. */
  shown: Answer | null;
  /** The newest answer of any request, a commit's included. */
  last: Answer | null;
  /** The inputs shown, when their computation failed; not requested again until the inputs shown change. */
  failedKey: string | null;
  readonly commits: CommitQueue;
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
  // The inputs shown, when their computation failed, and whether commits of them were waiting then (`failedCommitted`).
  const [failure, setFailure] = useState<{ readonly key: string; readonly committed: boolean } | null>(null);
  const live = useRef<Live | null>(null);
  const shown = useRef<Inputs>({ key, expressions, angle });
  shown.current = { key, expressions, angle };

  function markFailed(state: Live, failed: string | null, committed = false) {
    state.failedKey = failed;
    setFailure(failed === null ? null : { key: failed, committed });
  }

  /**
   * Requests the inputs shown now until they are answered, and after that the oldest committed inputs still waiting.
   * The newest request abandons the one before it, so the rows never wait behind a commit.
   */
  function request(state: Live) {
    const wanted = shown.current;
    // Inputs that failed are asked for again once others have been shown: an edit away and back tries them again.
    if (state.failedKey !== null && state.failedKey !== wanted.key) markFailed(state, null);
    if (state.shown?.key !== wanted.key && state.last?.key === wanted.key) {
      // Already answered (a commit of exactly these inputs, or an undo back to them): nothing to compute.
      state.shown = state.last;
      setPublished(state.last);
    }
    for (;;) {
      const next = state.shown?.key !== wanted.key && state.failedKey !== wanted.key ? wanted : state.commits.next();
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

  /**
   * Inputs whose computation failed: their commits are dropped in their turn, each saying so to its `missed`, and the
   * rows do not ask for them again.
   */
  function fail(state: Live, failed: string) {
    const committed = state.commits.resolve(failed, 'failed');
    if (failed === shown.current.key) markFailed(state, failed, committed);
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
            if (state.failedKey === answer.key) markFailed(state, null);
          }
          state.commits.resolve(answer.key, answer.outputs);
          // The inputs shown if they changed meanwhile, or else the next commit, go now.
          if (open) request(state);
        }
      }),
      pending: null,
      shown: null,
      last: null,
      failedKey: null,
      commits: new CommitQueue()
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
    failed: !current && failure?.key === key,
    failedCommitted: !current && failure?.key === key && failure.committed,
    commit(rows, unit, row, settle, missed) {
      const state = live.current;
      if (!state) return;
      const inputs: Inputs = { key: inputsKey(rows, unit), expressions: rows, angle: unit };
      const known = [state.shown, state.last].find(answer => answer?.key === inputs.key)?.outputs ?? null;
      state.commits.add(inputs, row, known, settle, missed);
      // Computed now if the inputs shown are answered; otherwise in its turn. A commit dropped past the cap may leave
      // the computation in flight with nothing to answer: `request` abandons it.
      request(state);
    }
  };
}
