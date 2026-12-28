import { LIMITS } from '../limits';
import { drive, type Clock, type Scheduler } from '../scheduler';
import type { Failure } from '../types';
import type { CompiledFunction, PlottableFunction, PlottablePath, PlottableSequence } from './compile';
import { samplePath, sampleSequence, type PathPoint, type PathShape, type SequenceShape } from './paths';
import type { PieceMarks } from './piecewise';
import { fromCurveY, holdsF, holdsY, overlapOf, sampleImplicit, sampleRelationX, type Overlap, type RelationShape, type Shaded } from './relation';
import { sampleFunction, type Curve, type SampleSpec } from './sampler';
import { tableRows, type TableRow, type TableSpec } from './table';

/** The outcome for one function: a curve, or why there is none. */
export interface PlotEntry {
  readonly id: string;
  readonly label: string;
  readonly text: string;
  /** The curve of a function, or of the boundary of a relation `y op f(x)`; null for the other relations. */
  readonly curve: Curve | null;
  /** A relation's boundary and shaded region (#376); null for a function. */
  readonly relation: RelationShape | null;
  /** Why the function has no curve (its row does not parse, is not a function of x, or ran out of steps). */
  readonly failure: Failure | null;
  /** `unsupported`: a comparison the graph does not draw, and `failure` says why (#376). */
  readonly reason: 'plotted' | 'blank' | 'notFunction' | 'failure' | 'unsupported';
  /** A parametric or polar row's path (#363); null for every other row. */
  readonly path?: PathShape | null;
  /** A sequence row's terms (#363); null for every other row. */
  readonly sequence?: SequenceShape | null;
  /** The open and closed ends of a piecewise function's pieces (#363); null for any other function. */
  readonly marks?: PieceMarks | null;
}

/**
 * Samples every function in turn. Yields once per evaluation step, so a scheduler can slice and cancel it. A function
 * spends at most `LIMITS.plotFunctionSteps`, and all of them together at most `LIMITS.plotJobSteps` (ADR 0004 section
 * 4, amended). The job's steps are shared out evenly, not in row order: each function is granted an equal share of what
 * is left, and what a function does not spend flows on to the ones after it. A costly row early in the list can no longer
 * leave a plain one at the end with nothing (`x^2-3` after `sin(100x)`). A function that needs more than its grant is drawn
 * as far as it goes and says so; one whose samples alone do not fit is reported as too expensive.
 *
 * A function with a derivative, an integral or a sum in it is drawn after the others, with steps of its own (#720).
 * `each` is given its curve while it grows, unless an older one is on the screen: that one stays until the new one has
 * reached the end. `moving`: only a first look at such a curve is taken, since the view will be another one in a moment.
 */
export function* plotJob(functions: readonly CompiledFunction[], spec: SampleSpec, each?: (entry: PlotEntry) => void, moving = false): Generator<void, PlotEntry[]> {
  const entries: PlotEntry[] = [];
  // `each` hears of every row as it is ready (#716), before the job ends.
  const add = (entry: PlotEntry): void => { entries.push(entry); each?.(entry); };
  let left = LIMITS.plotJobSteps;
  const long = functions.filter((fn): fn is PlottableFunction => fn.ok && !!fn.drawn);
  let toDraw = functions.filter(fn => fn.ok || fn.relation || fn.path || fn.sequence).length - long.length;
  const failed = (fn: CompiledFunction, failure: Failure): void => {
    add({ id: fn.id, label: fn.label, text: fn.text, curve: null, relation: null, failure, reason: 'failure' });
  };
  const tooLong = (fn: CompiledFunction): Failure => ({ code: 'budgetExceeded', span: { start: 0, end: fn.text.length }, message: 'too long' });
  for (const fn of functions) {
    if (fn.ok && fn.drawn) continue;
    const relation = fn.ok ? null : fn.relation;
    const path = fn.ok ? null : fn.path;
    const sequence = fn.ok ? null : fn.sequence;
    if (!fn.ok && !relation && !path && !sequence) {
      const reason = fn.reason === 'relation' || fn.reason === 'path' || fn.reason === 'sequence' ? 'failure' : fn.reason;
      add({ id: fn.id, label: fn.label, text: fn.text, curve: null, relation: null, failure: fn.failure, reason });
      continue;
    }
    const share = Math.min(LIMITS.plotFunctionSteps, Math.floor(left / toDraw));
    toDraw -= 1;
    const broken = yield* (fn.ok ? fn.definition() : (relation ?? path ?? sequence)!.definition());
    if (broken) { failed(fn, broken); continue; }
    const allowance = { remaining: share };
    if (share <= 0) { failed(fn, tooLong(fn)); continue; }
    if (path) {
      // A parametric or polar path (#363): sampled in its parameter, from the same shared steps as a function.
      const shape = yield* samplePath(path, spec, allowance);
      left -= share - allowance.remaining;
      add({ id: fn.id, label: fn.label, text: fn.text, curve: null, relation: null, path: shape.failure ? null : shape, failure: shape.failure, reason: shape.failure ? 'failure' : 'plotted' });
      continue;
    }
    if (sequence) {
      const shape = yield* sampleSequence(sequence, allowance);
      left -= share - allowance.remaining;
      add({ id: fn.id, label: fn.label, text: fn.text, curve: null, relation: null, sequence: shape.failure ? null : shape, failure: shape.failure, reason: shape.failure ? 'failure' : 'plotted' });
      continue;
    }
    if (relation) {
      // A relation that is not a function of x (#376): along y (form x), or on a grid (implicit).
      const shape = relation.form === 'x' ? yield* sampleRelationX(relation, spec, spec.height, allowance) : yield* sampleImplicit(relation, spec, allowance);
      left -= share - allowance.remaining;
      add({ id: fn.id, label: fn.label, text: fn.text, curve: null, relation: shape.failure ? null : shape, failure: shape.failure, reason: shape.failure ? 'failure' : 'plotted' });
      continue;
    }
    if (!fn.ok) continue;
    const curve = yield* sampleFunction(fn, spec, allowance);
    left -= share - allowance.remaining;
    // The ends of a piecewise function's pieces are found after the curve, from the steps the curve left (#363).
    const marks = fn.marks && !curve.failure ? yield* fn.marks({ remaining: Math.max(allowance.remaining, 2_000) }) : null;
    add(entryOf(fn, spec, curve, marks));
  }
  for (const fn of long) {
    const broken = yield* fn.definition();
    if (broken) { failed(fn, broken); continue; }
    const key = JSON.stringify([fn.label, fn.source, spec]);
    const older = finished.get(fn.id);
    let curve = older?.key === key ? older.curve : null;
    if (!curve) {
      const known = older !== undefined;
      const allowance = { remaining: LIMITS.plotLongSteps };
      const evaluate = fn.drawn!(spec.view.xMax - spec.view.xMin);
      curve = yield* sampleFunction({ ...fn, evaluate }, spec, allowance, (growing, ended) => { if (each && !moving && (ended || !known)) each(entryOf(fn, spec, growing)); }, moving);
      if (!moving) keep(fn.id, key, curve);
    }
    const marks = fn.marks && !curve.failure ? yield* fn.marks({ remaining: LIMITS.plotFunctionSteps }) : null;
    add(entryOf(fn, spec, curve, marks));
  }
  const order = new Map(functions.map((fn, index) => [fn.id, index]));
  return long.length ? entries.sort((a, b) => order.get(a.id)! - order.get(b.id)!) : entries;
}

function entryOf(fn: PlottableFunction, spec: SampleSpec, curve: Curve, marks: PieceMarks | null = null): PlotEntry {
  const relation = fn.region && !curve.failure ? fromCurveY(curve, fn.region, spec.view) : null;
  return { id: fn.id, label: fn.label, text: fn.text, curve: curve.failure ? null : curve, relation, marks, failure: curve.failure, reason: curve.failure ? 'failure' : 'plotted' };
}

/** The last whole curve of each row that takes long, with what it was drawn from: another row that changes does not draw it again. */
const finished = new Map<string, { readonly key: string; readonly curve: Curve }>();
function keep(id: string, key: string, curve: Curve): void {
  finished.delete(id);
  finished.set(id, { key, curve });
  if (finished.size > 2 * LIMITS.maxRows) finished.delete(finished.keys().next().value!);
}

/**
 * Where the shaded regions of the drawn inequalities overlap (#376), for two or more of them; null for fewer. A job of its own,
 * started once the drawing for the same view is in: it reads what was drawn, and checks the point it shows by evaluation.
 */
export function* overlapJob(functions: readonly CompiledFunction[], entries: readonly PlotEntry[], spec: SampleSpec): Generator<void, Overlap | null> {
  const shaded: Shaded[] = [];
  for (const entry of entries) {
    if (!entry.relation?.region || entry.relation.coarse) continue;
    const fn = functions.find(candidate => candidate.id === entry.id);
    if (!fn) continue;
    if (fn.ok && fn.region) shaded.push({ id: fn.id, shape: entry.relation, holdsAt: holdsY(fn, fn.region) });
    else if (!fn.ok && fn.relation) shaded.push({ id: fn.id, shape: entry.relation, holdsAt: holdsF(fn.relation) });
  }
  if (shaded.length < 2) return null;
  return yield* overlapOf(shaded, spec, { remaining: LIMITS.maxSteps });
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

/** What a path's trace reads at one value of the parameter: the point, or why there is none. */
export type PathTraceResult = PathPoint | Failure;

/** Evaluates a path at the traced value of its parameter, in a job like the other traces (#363). */
export function* pathTraceJob(path: PlottablePath, parameter: number): Generator<void, PathTraceResult> {
  const broken = yield* path.definition();
  if (broken) return broken;
  const range = yield* path.range();
  if ('code' in range) return range;
  const outside = parameter < range.from || parameter > range.to || (parameter === range.from && !range.fromClosed) || (parameter === range.to && !range.toClosed);
  if (outside) {
    const written = (value: number, closed: boolean): string => `${value} (${closed ? 'included' : 'not included'})`;
    return { code: 'invalidDomain', span: { start: 0, end: 0 }, message: `${parameter} is outside the range, ${written(range.from, range.fromClosed)} to ${written(range.to, range.toClosed)}.` };
  }
  return yield* path.evaluate(parameter, { remaining: LIMITS.maxSteps });
}

/** The term of a sequence at the traced index. */
export function* sequenceTraceJob(sequence: PlottableSequence, n: number): Generator<void, number | Failure> {
  const broken = yield* sequence.definition();
  if (broken) return broken;
  const range = yield* sequence.range();
  if ('code' in range) return range;
  if (n < range.from || n > range.to || !Number.isInteger(n)) {
    return { code: 'invalidDomain', span: { start: 0, end: 0 }, message: `${n} is not an index of this sequence, which runs from ${range.from} to ${range.to}.` };
  }
  return yield* sequence.evaluate(n, { remaining: LIMITS.maxSteps });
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
