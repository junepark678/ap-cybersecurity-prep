import { LIMITS } from '../limits';
import { drive, type Clock, type Scheduler } from '../scheduler';
import type { Failure } from '../types';
import type { CompiledFunction, PlottableFunction } from './compile';
import { sampleFunction, type Curve, type SampleSpec } from './sampler';
import { tableRows, type TableRow, type TableSpec } from './table';

/** The outcome for one function: a curve, or why there is none. */
export interface PlotEntry {
  readonly id: string;
  readonly label: string;
  readonly text: string;
  readonly curve: Curve | null;
  /** Why the function has no curve (its row does not parse, is not a function of x, or ran out of steps). */
  readonly failure: Failure | null;
  readonly reason: 'plotted' | 'blank' | 'notFunction' | 'failure';
}

/**
 * Samples every function in turn. Yields once per evaluation step, so a scheduler can slice and cancel it. A function
 * spends at most `LIMITS.plotFunctionSteps`, and all of them together at most `LIMITS.plotJobSteps` (ADR 0004 section
 * 4, amended). The job's steps are shared out evenly, not in row order: each function is granted an equal share of what
 * is left, and what a function does not spend flows on to the ones after it. A costly row early in the list can no longer
 * leave a plain one at the end with nothing (`x^2-3` after `sin(100x)`). A function that needs more than its grant is drawn
 * as far as it goes and says so; one whose samples alone do not fit is reported as too expensive.
 */
export function* plotJob(functions: readonly CompiledFunction[], spec: SampleSpec): Generator<void, PlotEntry[]> {
  const entries: PlotEntry[] = [];
  let left = LIMITS.plotJobSteps;
  let toDraw = functions.filter(fn => fn.ok).length;
  const failed = (fn: CompiledFunction, failure: Failure): void => {
    entries.push({ id: fn.id, label: fn.label, text: fn.text, curve: null, failure, reason: 'failure' });
  };
  for (const fn of functions) {
    if (!fn.ok) {
      entries.push({ id: fn.id, label: fn.label, text: fn.text, curve: null, failure: fn.failure, reason: fn.reason });
      continue;
    }
    const share = Math.min(LIMITS.plotFunctionSteps, Math.floor(left / toDraw));
    toDraw -= 1;
    const broken = yield* fn.definition();
    if (broken) { failed(fn, broken); continue; }
    const allowance = { remaining: share };
    if (share <= 0) {
      failed(fn, { code: 'budgetExceeded', span: { start: 0, end: fn.text.length }, message: 'The calculation is too long to finish.' });
      continue;
    }
    const curve = yield* sampleFunction(fn, spec, allowance);
    left -= share - allowance.remaining;
    entries.push({ id: fn.id, label: fn.label, text: fn.text, curve: curve.failure ? null : curve, failure: curve.failure, reason: curve.failure ? 'failure' : 'plotted' });
  }
  return entries;
}

/** What a trace reads at one x: the value (or why there is none), and the value one trace step further, which sets how many digits tell neighbours apart. */
export interface TraceResult {
  readonly value: number | Failure;
  readonly next: number | undefined;
}

/**
 * Evaluates one function at the traced x, and one trace step on. A job like the others, so preparing the rows the function
 * names (which can be many, and costly) happens in slices and is dropped when the trace moves on, instead of inside a render.
 */
export function* traceJob(fn: PlottableFunction, x: number, step: number): Generator<void, TraceResult> {
  const broken = yield* fn.definition();
  if (broken) return { value: broken, next: undefined };
  const value = yield* fn.evaluate(x, { remaining: LIMITS.maxSteps });
  if (typeof value !== 'number') return { value, next: undefined };
  const after = yield* fn.evaluate(x + step, { remaining: LIMITS.maxSteps });
  return { value, next: typeof after === 'number' ? after : undefined };
}

export function* tableJob(functions: readonly CompiledFunction[], spec: TableSpec): Generator<void, TableRow[]> {
  return yield* tableRows(functions, spec);
}

/**
 * Runs the newest job and drops every older one: starting a job, or cancelling, makes each running job stale. A stale
 * job stops at its next evaluation step (microseconds, far inside the 50 ms bound of ADR 0004 section 4), is never
 * resumed and never calls `onDone`, so a result for old bounds cannot reach the screen.
 */
export class LatestJob {
  private current = 0;

  constructor(private readonly options: { readonly schedule: Scheduler; readonly now: Clock }) {}

  /** Token of the newest job; it advances on every `start` and `cancel`. */
  get generation(): number { return this.current; }

  start<T>(job: Generator<void, T>, onDone: (result: T, generation: number) => void): number {
    this.current += 1;
    const generation = this.current;
    drive(job, {
      schedule: this.options.schedule,
      now: this.options.now,
      isCurrent: () => generation === this.current,
      onDone: result => onDone(result, generation)
    });
    return generation;
  }

  cancel(): void { this.current += 1; }
}

/** The browser's scheduler: a message turn, which runs as soon as the page has handled input (setTimeout waits 4 ms or more). */
export function browserScheduler(): Scheduler {
  const channel = new MessageChannel();
  const queue: (() => void)[] = [];
  channel.port1.onmessage = () => { queue.shift()?.(); };
  return task => {
    queue.push(task);
    channel.port2.postMessage(0);
  };
}
