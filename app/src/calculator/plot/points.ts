import type { Budget } from '../evaluator';
import { LIMITS } from '../limits';
import type { Failure } from '../types';
import { finish } from '../scheduler';
import type { CompiledRelation, PlottableFunction, PlottablePath } from './compile';
import type { PlotEntry } from './jobs';
import { clamp, formatNumber, tidy } from './numbers';
import type { PathShape } from './paths';
import { sideways, type RelationShape } from './relation';
import { sampleFunction, SAMPLING, type Curve, type SampleSpec } from './sampler';

/**
 * Point discovery over the graph's viewport (#349, ADR 0004 section 4): roots, intersections, local maxima and minima and
 * the ends of each function's domain, every one found numerically and checked before it is shown. No symbolic algebra.
 *
 * - Roots are the sampler's (sampler.ts): it has already bisected each sign change, told poles and jumps from crossings, and
 *   searched touches of zero. Each one is checked again here: f must have a value at it, |f| there must be under the
 *   sampler's own root bar, and the root is polished to where |f| is within the rounding noise of zero. Two roots closer
 *   than a column can look like one, or like none, to the sampler: beside every turn of the curve whose lowest (or highest)
 *   value is on the other side of zero from a sample next to it, a root is looked for, and one the sampler did not list is
 *   found by bisection and checked the same way, or said in words when it cannot be. Where rounding hides a zero, the
 *   nearest values with a sure sign on both sides bracket it: a bracket too narrow to see is a dot, known to that bracket,
 *   and a wider one is said in words (`rootBand`, #720).
 * - Intersections of f and g are the roots of h = f - g, sampled by the same sampler over the same view, so a pole or a jump of
 *   either is a break of h and never an intersection. Both f and g must have a value at the point, as printed and as found,
 *   and y must be known to within a pixel: where f and g both run off to infinity, h can still cross zero. Where f and g are
 *   one curve computed two ways (a fitted line and the row it fits), h is only rounding: where each sample of it is within
 *   the rounding bound of f and g at that sample (`PlottableFunction.rounding`), they are said to be equal there, not to
 *   cross at every unit in the last place (`flatsOf`).
 * - Extrema are bracketed by a sign change of the forward differences of the drawn samples of one piece (never across a
 *   break), refined by golden-section search, and kept only when the value at the result stands clear of the rounding noise
 *   on both sides, and of the bracket's two ends. A neighbour that passes the result moves it there (the search can end a
 *   double away from the best one). A turn that is level for more than a column is said in words instead.
 * - Endpoints are the sampler's breaks where f has a value on one side only, and the edges of the view where the domain
 *   ends exactly there: the edge is bisected to adjacent doubles, and is kept only when f approaches a finite value there
 *   (a pole at the edge of the domain, `ln(x)` at 0, is not an endpoint). An endpoint where f is zero is a root too, and an
 *   end of the domain of f - g where it is zero is an intersection.
 * - A point is listed only where every function it names has a value, at the x found and at the x printed. A hole
 *   (`(x^2 - 1)/(x - 1)` at 1, `sin(x)/x` at 0) or an open end of a domain (`x ln(x)` at 0) is said in words instead.
 * - The ends of a stretch where f is zero, or level at an extreme, are found by bisection to adjacent doubles, never taken
 *   from where the samples happened to fall.
 * - A relation that is not a function of x (#376: `x = 3`, a circle) meets a function f where h(x) = F(x, f(x)) is zero, F
 *   being the relation's left side minus its right; the point is (x, f(x)). Its roots are where it meets the x axis, the zeros
 *   of F(x, 0). A relation `x = g(y)` meets another relation where F(g(y), y) is zero, found along y with the view on its side,
 *   the point (g(y), y). h is sampled and its zeros checked exactly as f - g is, so a pole or a jump of either is never a point.
 * - Two relations neither of which is `x = g(y)` (#720): one whose left side minus its right is linear in y is the function of x
 *   it stands for (`3x + 2y = 16`), one linear in x the function of y, and they are searched as those are. For the rest (two
 *   circles) the drawn border of one is walked, and where the other changes sign along it Newton's method on both finds the
 *   place; a place where they only touch is not found. The top, bottom, left and right of a closed border are found the same
 *   way, and two paths are searched for where their pieces cross, then in their two parameters. A polar curve has a point at
 *   the pole where it goes through it, with every angle at which it does (`poleOf`).
 * - A place where a function has no value and its graph runs up to one height is a hole (`Hole`): looked for at the round
 *   numbers of the view, at the sampler's breaks and where a point was left out for it. A function also has a point where it
 *   crosses the y axis, and a relation where its border does.
 *
 * Every coordinate carries the half-width that the residual and the bracket justify (`xError`, `yError`) and is printed
 * with only the digits that half-width allows (`honestText`). Rounding noise is measured, not assumed: f is evaluated at
 * seven points at each of a few spacings, from a few units in the last place up, and a quadratic is fitted; what the fits
 * leave over, four times, is the noise, and never less than sixteen rounding errors of the values themselves.
 *
 * Like the sampler, this is a generator that yields once per evaluation step, so a scheduler can slice and cancel it.
 */
export const POINTS = {
  /** Extrema listed per function, the nearest to the middle of the view; roots and intersections are limited by the sampler (`SAMPLING.maxRoots`). */
  maxExtrema: 128,
  /** Kept of a task's steps for the checks of the extrema it lists, as a share of what finding them took (measured: a third). */
  checkShare: 0.5,
  /** The steps of a job are `LIMITS.pointsJobSteps`, or with more tasks than this (eight rows and their pairs), as many for each. */
  sharedTasks: 36,
  /** The steps of a row alone, for its own points. What it takes beyond its share is not taken from the others (#720). */
  rowSteps: 400_000,
  /** The steps of one task with a function that takes long in it (`drawn`): not the job's. All such tasks of a job have three times this. */
  longSteps: 1_000_000,
  /** Values taken at most to close in on one sign change of a function that takes long: a handful are enough where the curve is smooth. */
  closeProbes: 40,
  /** Values taken at most to come near one of its turns. */
  topProbes: 12,
  /** An end of its domain is looked for only where one value of the function costs no more steps than this. */
  endSteps: 4000,
  /** A zero in a gap of its drawing is listed where the gap is at most this many columns wide. */
  gapColumns: 8,
  /** A zero that rounding hides in a band is a dot where the band is no wider than a column divided by this; a wider one is only said. */
  dotShare: 1024,
  /** Noise is never taken as less than this many rounding errors (2^-52) of the values near the point. */
  noiseEpsilons: SAMPLING.touchEpsilons,
  /** What a quadratic fit through seven nearby values leaves over, times this, is the rounding noise. */
  noiseFactor: 4,
  /** Samples on each side of a turn it must stand clear of the rounding against, at least one of them. */
  clearSamples: 4,
  /** Golden-section probes for one extremum: far more than adjacent doubles need. */
  goldenProbes: 96,
  /** Times an extremum moves to a neighbour that passes it before it is given up. */
  climbMoves: 16,
  /**
   * A value within this many times the rounding bound of its rows there (`PlottableFunction.rounding`, first order, one unit a
   * operation) is rounding (`flatsOf`): room for second-order terms and for library functions within an ulp.
   */
  roundingFactor: 2,
  /** Samples along a run near zero, where no row gives a bound, asked whether they wander by their own size (`flatsOf`). */
  flatProbes: 9,
  /** Most significant digits printed for any coordinate: the last few of a double are where a noise estimate is least sure. */
  maxDigits: 12
} as const;

export type PointKind = 'root' | 'intersection' | 'maximum' | 'minimum' | 'endpoint' | 'intercept' | 'left' | 'right' | 'pole';

/** One point found and checked. Plain data. */
export interface GraphPoint {
  /** Identity across recomputations: the functions, the kinds and the printed x; and y where a row can have two points at one x. */
  readonly key: string;
  /** What the point is, most telling first: a root and minimum (x^2 at 0), a root and endpoint (sqrt(x) at 0). */
  readonly kinds: readonly PointKind[];
  /** The function, or for an intersection the two functions, in row order. */
  readonly ids: readonly string[];
  readonly x: number;
  readonly y: number;
  /** Half-widths the coordinates are known to: the true point is within them of (x, y). */
  readonly xError: number;
  readonly yError: number;
  /** The coordinates with the digits their half-widths allow and no more. */
  readonly xText: string;
  readonly yText: string;
  /** A root or intersection where the curves meet without crossing (a tangent, `(x - 1)^2` at 1). */
  readonly touch: boolean;
  /**
   * Where two paths cross: the parameter of each there, in the order of `ids`, with the digits it is known to. At the pole,
   * every angle at which the path goes through it, `, ` between them.
   */
  readonly params?: readonly string[];
}

/** A place where a function has no value and its graph runs up to the height `y` (#720): drawn as a ring, read as undefined. */
export interface Hole { readonly id: string; readonly x: number; readonly y: number; readonly xText: string }

/**
 * What could not be listed, or is not a single point, said in words by the panel (`pointNoteText`). `ids` is one function,
 * or two for something about their intersections. The ends of a `zero` or `level` stretch and the place of a `gap` carry
 * their texts, with the digits their search supports. `along: 'y'` marks a place that is a value of y, not x: where two
 * relations were searched along y (#376).
 */
export type PointNote =
  | { readonly kind: 'notDrawn'; readonly ids: readonly string[]; readonly failure: Failure | null }
  | { readonly kind: 'coarse'; readonly ids: readonly string[] }
  | { readonly kind: 'unresolved'; readonly ids: readonly string[]; readonly at: readonly number[]; readonly along?: 'y' }
  | {
    readonly kind: 'zero'; readonly ids: readonly string[]; readonly from: number; readonly to: number; readonly fromText: string; readonly toText: string;
    readonly along?: 'y';
  }
  | {
    readonly kind: 'level'; readonly ids: readonly string[]; readonly extreme: 'maximum' | 'minimum'; readonly y: number;
    readonly from: number; readonly to: number; readonly fromText: string; readonly toText: string;
  }
  | { readonly kind: 'gap'; readonly ids: readonly string[]; readonly at: number; readonly atText: string; readonly along?: 'y' }
  | { readonly kind: 'more'; readonly ids: readonly string[]; readonly what: 'roots' | 'extrema' | 'intersections' }
  | { readonly kind: 'rejected'; readonly ids: readonly string[]; readonly at: number; readonly along?: 'y' }
  | { readonly kind: 'rootBand'; readonly ids: readonly string[]; readonly from: number; readonly to: number; readonly unresolved: boolean }
  | { readonly kind: 'unfinished'; readonly ids: readonly string[] };

export interface PointsResult {
  /** Every point, by x as printed, then kind, then function. */
  readonly points: readonly GraphPoint[];
  readonly notes: readonly PointNote[];
  readonly holes: readonly Hole[];
}

/** What a job may be told besides its rows. */
export interface PointsOptions {
  /** The row whose points are looked for first. */
  readonly chosen?: string | null;
  /** The parametric and polar rows, for where two of them cross. */
  readonly paths?: readonly PlottablePath[];
  /** Hears what is found so far, after every row and every pair. */
  readonly each?: (result: PointsResult) => void;
}

const EPS = Number.EPSILON;
const GOLDEN = (Math.sqrt(5) - 1) / 2;
const KIND_ORDER: readonly PointKind[] = ['root', 'intersection', 'maximum', 'minimum', 'endpoint', 'intercept', 'left', 'right', 'pole'];

/** The spacing of doubles at `x`: 2^-52 of its leading power of two, or the smallest subnormal near zero. */
export function ulp(x: number): number {
  const size = Math.abs(x);
  if (!(size >= 2 ** -1022)) return 2 ** -1074;
  if (!Number.isFinite(size)) return Infinity;
  let exponent = Math.floor(Math.log2(size));
  if (2 ** exponent > size) exponent -= 1;
  else if (2 ** (exponent + 1) <= size) exponent += 1;
  return 2 ** (exponent - 52);
}

/**
 * `value` printed with the digits a half-width of `error` allows: the last digit printed is in the place of the smallest
 * power of ten at or above `error`, so the true value is within one unit of that digit, and never more than
 * `POINTS.maxDigits` digits. Uses the legend's own formatting (`formatNumber`: no trailing zeros, exponent form when plain
 * digits would be unwieldy). A value smaller than that unit is 0. `toward` rounds up (1) or down (-1) at that place instead
 * of to the nearest, still within one unit of the last digit: an end of a domain is printed on the side where it is defined.
 */
export function honestText(value: number, error: number, toward: -1 | 0 | 1 = 0): string {
  if (!Number.isFinite(value)) return formatNumber(value);
  const floor = ulp(value);
  const halfWidth = Number.isFinite(error) && error > floor ? error : floor;
  let place = Math.ceil(Math.log10(halfWidth));
  if (value !== 0) place = Math.max(place, Math.floor(Math.log10(Math.abs(value))) - POINTS.maxDigits + 1);
  const unit = 10 ** place;
  const round = toward > 0 ? Math.ceil : toward < 0 ? Math.floor : Math.round;
  const rounded = round(value / unit) * unit;
  if (rounded === 0) return '0';
  const digits = clamp(Math.floor(Math.log10(Math.abs(rounded))) - place + 1, 1, POINTS.maxDigits);
  return formatNumber(rounded, digits);
}

/** The steps of one task ran out: what it has verified so far stands, and the rest is said to be unfinished. */
class Exhausted extends Error {}

interface Context {
  readonly spec: SampleSpec;
  readonly dx: number;
  /** |f| below which a value is zero at this view: the sampler's root bar, a thousandth of a pixel of height. */
  readonly rootBar: number;
  /** The height of a pixel, in units of y. */
  readonly pixel: number;
}

interface Found {
  readonly points: GraphPoint[];
  readonly notes: PointNote[];
}

/** The scales of a search over `spec`: a column's width, the sampler's root bar and a pixel's height, in the units of the spec. */
function contextOf(spec: SampleSpec): Context {
  const columns = clamp(Math.floor(spec.columns), 1, SAMPLING.maxColumns);
  const dx = (spec.view.xMax - spec.view.xMin) / columns;
  const scale = spec.height / (spec.view.yMax - spec.view.yMin);
  return { spec, dx, rootBar: SAMPLING.rootResidualPx / scale, pixel: 1 / scale };
}

/** h = f - g, as a function the sampler can follow. Undefined wherever either is. */
function difference(f: PlottableFunction, g: PlottableFunction): PlottableFunction {
  function* evaluate(x: number, budget: Budget): Generator<void, number | Failure> {
    const a = yield* f.evaluate(x, budget);
    if (typeof a !== 'number') return a;
    const b = yield* g.evaluate(x, budget);
    if (typeof b !== 'number') return b;
    return a - b;
  }
  function* definition(): Generator<void, Failure | null> {
    return (yield* f.definition()) ?? (yield* g.definition());
  }
  const valueAt = (x: number): number | Failure => {
    const a = f.valueAt(x);
    if (typeof a !== 'number') return a;
    const b = g.valueAt(x);
    return typeof b !== 'number' ? b : a - b;
  };
  return { ok: true, id: `${f.id}−${g.id}`, text: `(${f.text})-(${g.text})`, label: `${f.label}−${g.label}`, evaluate, valueAt, definition };
}

/** A row that is drawn, as the search takes it: a function with its curve, a relation with its shape, or a path. */
interface Drawn {
  readonly id: string;
  readonly fn?: PlottableFunction;
  /** For a function that takes long (`drawn`): the function itself. `fn` is then the one its curve was drawn with. */
  readonly whole?: PlottableFunction;
  readonly curve?: Curve;
  readonly relation?: CompiledRelation;
  readonly shape?: RelationShape;
  readonly path?: PlottablePath;
  readonly track?: PathShape;
  /** How far from a zero of the row its own value last settled again (`driftAt`). */
  calm?: number;
  /** A relation that is linear in y, as the function of x it is; null when it is not. */
  fy?: PlottableFunction | null;
  /** A relation that is linear in x, as the function of y it is. */
  gx?: PlottableFunction | null;
}

/**
 * Finds the points of every drawn row and where every two of them meet: the chosen row first, its own points and then against
 * each other row, then the others from the newest (#720). `functions` are the compiled rows that can be evaluated; `entries`
 * the plot job's outcome for the same view and size (a function without a curve, or with one too coarse to read, has no points,
 * and a note says why). The job's steps are shared out as the plot job shares its own (ADR 0004 section 4, #349 amendment): each
 * pair is granted the smaller of `LIMITS.plotFunctionSteps` and an equal share of what is left of the job's steps
 * (`POINTS.sharedTasks`), a row's own points more (`POINTS.rowSteps`, #720). A task that runs out says so (`unfinished`).
 */
export function* pointsJob(
  functions: readonly PlottableFunction[], entries: readonly PlotEntry[], spec: SampleSpec, relations: readonly CompiledRelation[] = [],
  options: PointsOptions = {}
): Generator<void, PointsResult> {
  const context = contextOf(spec);
  const { view } = spec;
  const byId = new Map(functions.map(fn => [fn.id, fn]));
  const relationsById = new Map(relations.map(relation => [relation.id, relation]));
  const notes: PointNote[] = [];
  const points: GraphPoint[] = [];
  const holes: Hole[] = [];
  // What is drawn, in row order.
  const drawn: Drawn[] = [];
  for (const entry of entries) {
    if (entry.reason === 'blank' || entry.reason === 'notFunction') continue;
    const { id } = entry;
    const fn = byId.get(id);
    const relation = relationsById.get(id);
    if (relation && entry.relation && !entry.curve) {
      if (entry.relation.coarse) notes.push({ kind: 'coarse', ids: [id] });
      else drawn.push({ id, relation, shape: entry.relation });
      continue;
    }
    // Of a path only the pole is a point of its own; a sequence has none at all, and its legend says so (#363).
    if ((entry.path || entry.sequence) && !entry.failure) {
      const path = options.paths?.find(candidate => candidate.id === id);
      if (path && entry.path && !entry.path.coarse) drawn.push({ id, path, track: entry.path });
      continue;
    }
    if (!entry.curve || !fn) { notes.push({ kind: 'notDrawn', ids: [id], failure: entry.failure }); continue; }
    if (entry.curve.coarse) { notes.push({ kind: 'coarse', ids: [id] }); continue; }
    // A curve that still grows has no points yet.
    if (entry.curve.growing) continue;
    // A function with an integral, a derivative or a sum in it is searched as it was drawn, piece by piece (#720).
    if (fn.drawn) drawn.push({ id, fn: { ...fn, evaluate: fn.drawn(view.xMax - view.xMin) }, whole: fn, curve: entry.curve });
    else drawn.push({ id, fn, curve: entry.curve });
  }
  // The chosen row first, then from the newest: a row's own points, then where it meets each row that comes after it here.
  const turn = drawn.map((_, index) => index).sort((a, b) => Number(drawn[b]!.id === options.chosen) - Number(drawn[a]!.id === options.chosen) || b - a);
  const jobs: (readonly [Drawn, Drawn | null])[] = [];
  turn.forEach((index, place) => {
    const item = drawn[index]!;
    if (!item.path || item.path.kind === 'polar') jobs.push([item, null]);
    for (const other of turn.slice(place + 1)) {
      const pair = index < other ? [item, drawn[other]!] as const : [drawn[other]!, item] as const;
      // A path is searched against a path only.
      if (!pair[0].path === !pair[1].path) jobs.push(pair);
    }
  });

  let tasks = jobs.length;
  let longLeft = 3 * POINTS.longSteps;
  let left = Math.max(LIMITS.pointsJobSteps, Math.ceil(LIMITS.pointsJobSteps / POINTS.sharedTasks) * tasks);
  const order = new Map(entries.map((entry, index) => [entry.id, index]));
  // By x as printed, so points the check cannot tell apart along x (a minimum at 0 and a root at 0) keep one order at every
  // width; then by kind and row, and last by y (a vertical line meets a circle twice at one x).
  const result = (): PointsResult => ({
    points: [...points].sort((a, b) => Number(a.xText) - Number(b.xText) || KIND_ORDER.indexOf(a.kinds[0]!) - KIND_ORDER.indexOf(b.kinds[0]!)
      || (order.get(a.ids[0]!) ?? 0) - (order.get(b.ids[0]!) ?? 0) || (order.get(a.ids[1] ?? '') ?? 0) - (order.get(b.ids[1] ?? '') ?? 0)
      || Number(a.yText) - Number(b.yText)),
    notes: [...notes], holes: [...holes]
  });

  for (const [a, b] of jobs) {
    // A function that takes long has steps of its own, as its drawing has: the other rows have none the less for it.
    const long = !!(a.whole || b?.whole);
    const light = long && !!a.fn && (!b || !!b.fn);
    const share = Math.min(LIMITS.plotFunctionSteps, Math.floor(left / Math.max(1, tasks)));
    const budget: Budget = { remaining: long ? Math.min(POINTS.longSteps, longLeft) : b ? share : Math.min(POINTS.rowSteps, left) };
    tasks -= 1;
    const granted = budget.remaining;
    const found: Found = { points: [], notes: [] };
    const ids = b ? [a.id, b.id] : [a.id];
    try {
      // A function that takes long is searched on the values it was drawn with, and sets its points right itself (#720).
      if (light) yield* (b ? drawnMeet(a, b, ids, context, budget, found) : drawnOwn(a, context, budget, found, holes));
      else if (b) yield* meet(a, b, ids, context, budget, found);
      else if (a.path) yield* poleOf(a.path, a.track!, context, budget, found);
      else if (a.fn) yield* own(a.fn, a.curve!, budget, found);
      else {
        // A relation: where its border meets the two axes, and the top, bottom, left and right of a closed border.
        yield* meetAlongX(null, a.relation!, ids, context, budget, found);
        if (view.xMin <= 0 && view.xMax >= 0) yield* meetAlongY(null, a.relation!, ids, spec, budget, found);
        yield* extremes(a.relation!, a.shape!, context, budget, found);
      }
      if (!light && (a.whole || b?.whole)) yield* settle(a, b, context, budget, found, true);
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      found.notes.push({ kind: 'unfinished', ids });
    }
    const spent = granted - Math.max(0, budget.remaining);
    if (long) longLeft -= spent; else left -= Math.min(spent, share);
    // A coordinate that is not known at all, not even its size, is no number to read: the point is said to be missing (#720).
    const blind = (value: number, error: number, unit: number): boolean => value !== 0 && error >= Math.abs(value) && error > unit / 1000;
    const known = !long ? found.points : found.points.filter(point => !blind(point.x, point.xError, context.dx) && !blind(point.y, point.yError, context.pixel));
    if (known.length < found.points.length) found.notes.push({ kind: 'more', ids, what: b ? 'intersections' : 'roots' });
    points.push(...known);
    notes.push(...found.notes);
    options.each?.(result());
  }
  return result();

  /** The points of one function; the ones that passed every check go to `points` at once. */
  function* own(fn: PlottableFunction, curve: Curve, budget: Budget, found: Found): Generator<void> {
    const mine: Found = { points: [], notes: found.notes };
    let finished = true;
    try {
      yield* functionPoints(fn, curve, context, budget, mine);
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      finished = false;
    }
    // Last, every point must be on the graph where it is printed: a hole is said, never listed. A point the steps did not
    // reach to check is not listed either.
    try {
      for (const { point: seen, parts } of merge(mine.points)) {
        let point = seen;
        let replaced = yield* noteGap(fn, point.x, point.xText, budget, found);
        if (!replaced && point.kinds.includes('root') && !point.kinds.includes('endpoint')) {
          replaced = found.notes.some(note => note.kind === 'rootBand' && note.ids[0] === fn.id && point.x >= note.from && point.x <= note.to);
          if (!replaced && (yield* withinRootError(fn, point.x, budget))) {
            const band = yield* checkedRootBand(fn, curve, { from: point.x, to: point.x }, context, budget, found, point.touch, 1);
            const reach = band && !band.unresolved ? Math.max(point.x - band.from, band.to - point.x) : Infinity;
            // The zero is somewhere in the band: a dot, known to the band, unless that could be seen (#720).
            if (reach > Math.max(point.xError, context.dx / POINTS.dotShare)) {
              if (band) addRootBand(found, point.ids, band);
              replaced = true;
            } else if (reach > point.xError) point = pointOf(point.kinds, point.ids, point.x, point.y, reach, point.yError, point.touch);
          }
        }
        if (!replaced) found.points.push(point);
        else for (const part of parts) {
          if (part !== seen && !part.kinds.includes('root') && !(yield* noteGap(fn, part.x, part.xText, budget, found))) found.points.push(part);
        }
      }
      // Where it crosses the y axis, unless a point of its own is there already.
      if (view.xMin <= 0 && view.xMax >= 0 && !found.points.some(point => Math.abs(point.x) <= Math.max(point.xError, context.dx / 8))) {
        const y = yield* valueOf(fn, 0, budget);
        if (y !== undefined) found.points.push(pointOf(['intercept'], [fn.id], 0, y, 0, 0, false));
      }
      yield* holesOf(fn, curve, found, context, budget, holes);
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      finished = false;
    }
    if (!finished) {
      const missing = curve.roots.filter(x => !found.points.some(point =>
        point.kinds.includes('root') && Math.abs(point.x - x) <= Math.max(point.xError, context.dx / 8)));
      if (missing.length) found.notes.push({ kind: 'unresolved', ids: [fn.id], at: missing });
      found.notes.push({ kind: 'unfinished', ids: [fn.id] });
    }
  }
}

/** The value of `fn` at x; `unsettled` where it has one that its own sums or limits do not settle on. */
function* ownValue(fn: PlottableFunction, x: number, budget: Budget): Generator<void, number | 'unsettled' | undefined> {
  const result = yield* fn.evaluate(x, budget);
  if (typeof result === 'number') return Number.isFinite(result) ? result : undefined;
  if (result.code === 'budgetExceeded') throw new Exhausted();
  return result.code === 'notConverged' ? 'unsettled' : undefined;
}

/**
 * What the values of a function that takes long are known to at x: what its own value and the drawn one differ by there, or
 * four rounding errors of the largest value on the curve if that is more; `own` is its own value. A derivative does not settle
 * at its own zero, which is where its points are (#720): there the two are compared at the nearest places on both sides where
 * it does, up to 1024 columns away, and four times the most they differ by is taken, since those are not the place itself. Null where the function has no value, or settles nowhere near. `thorough`, for a point that was found on the drawn
 * values alone: three places are compared and four times the most is taken.
 */
function* driftAt(
  row: Drawn, x: number, context: Context, budget: Budget, thorough: boolean
): Generator<void, { readonly off: number; readonly own: number | undefined } | null> {
  const floor = sizeNear(row.curve!, x, 2 * context.dx) * 2 ** -50;
  const differ = function* (at: number): Generator<void, number | 'unsettled' | undefined> {
    const own = yield* ownValue(row.whole!, at, budget);
    if (typeof own !== 'number') return own;
    const drawn = yield* valueOf(row.fn!, at, budget);
    return drawn === undefined ? undefined : Math.abs(own - drawn);
  };
  const own = yield* ownValue(row.whole!, x, budget);
  if (own === undefined) return null;
  if (own !== 'unsettled') {
    const drawn = yield* valueOf(row.fn!, x, budget);
    if (drawn === undefined) return null;
    let apart = Math.abs(own - drawn);
    if (thorough) {
      // The drawn values wander more than one place tells: two more places beside it, and four times the most.
      for (const side of [-1, 1]) {
        const beside = yield* differ(x + side * context.dx / 64);
        if (typeof beside === 'number') apart = Math.max(apart, beside);
      }
      apart *= 4;
    }
    return { off: Math.max(apart, floor), own };
  }
  // How far from its zero a derivative settles again does not go by the view: from a 64th of a column, four times as far
  // each time, up to 1024 columns; the next point of the row begins near where this one found it.
  const beside: number[] = [];
  for (let step = Math.max(context.dx / 64, (row.calm ?? 0) / 4); step <= 1024 * context.dx && beside.length < 2; step *= 4) {
    for (const side of [-1, 1]) {
      const apart = yield* differ(x + side * step);
      if (typeof apart === 'number') beside.push(apart);
    }
    if (beside.length) row.calm = step;
  }
  return beside.length ? { off: Math.max(4 * Math.max(...beside), floor), own: undefined } : null;
}

/**
 * The points of a function that takes long were found along its drawing, whose sums are as good as a drawing needs. Each is
 * set right by the function itself (#720): its y is the function's own value there, and what the two differ by, or four
 * rounding errors of the largest value on the curve if that is more, is added to what the point is known to. Along x that is
 * as far as the curves stay so near each other: by their slope where they cross, by their bend too where they nearly touch,
 * and where they cross flat by where the values on both sides stand clear. A point the steps do not reach is not listed.
 */
function* settle(a: Drawn, b: Drawn | null, context: Context, budget: Budget, found: Found, thorough = false): Generator<void> {
  const points = found.points.splice(0);
  const first = (a.fn ?? b?.fn)!, relation = a.relation ?? b?.relation;
  /** The first function's values where `along` was last asked, for how far its y moves across what x is known to. */
  const firsts: number[] = [];
  const along = function* (x: number): Generator<void, number | undefined> {
    const p = yield* valueOf(first, x, budget);
    if (p === undefined) return undefined;
    firsts.push(p);
    // Against a relation: its left side less its right on the curve, zero where the two meet.
    if (relation) return yield* sideOf(relation, x, p, budget);
    const q = b ? yield* valueOf(b.fn!, x, budget) : 0;
    return q === undefined ? undefined : p - q;
  };
  for (const point of points) {
    let off = 0, y = point.y, known = true;
    for (const row of [a, b]) {
      if (!row?.whole) continue;
      const drift = yield* driftAt(row, point.x, context, budget, thorough);
      if (!drift) { known = false; break; }
      off += drift.off;
      // The y of a meeting point is the first function's.
      if (drift.own !== undefined && row === (a.fn ? a : b) && !point.kinds.includes('root')) y = drift.own;
    }
    if (!known) continue;
    const root = point.kinds.includes('root');
    let shift = 0, rise = 0;
    if (root || point.kinds.includes('intersection')) {
      const h = Math.max(point.xError, context.dx / 64);
      firsts.length = 0;
      const before = yield* along(point.x - h), here = yield* along(point.x), after = yield* along(point.x + h);
      // How steep the first function is there: its y is known no better than x times that.
      if (firsts.length === 3) rise = Math.max(Math.abs(firsts[1]! - firsts[0]!), Math.abs(firsts[2]! - firsts[1]!)) / h;
      // How far off that leaves the relation, which has a scale of its own.
      let apart = off;
      if (relation && firsts.length === 3) {
        const up = yield* sideOf(relation, point.x, firsts[1]! + off, budget), down = yield* sideOf(relation, point.x, firsts[1]! - off, budget);
        apart = up === undefined || down === undefined || here === undefined ? Infinity : Math.max(Math.abs(up - here), Math.abs(down - here));
      }
      shift = context.dx;
      if (before !== undefined && here !== undefined && after !== undefined) {
        const slope = Math.abs(after - before) / (2 * h), bend = Math.abs(after + before - 2 * here) / (h * h);
        const straight = apart / slope;
        // Where the bend counts within that reach, the curves may touch a little further on: as far as that, and what the bend leaves.
        shift = Math.min(shift, 4 * bend * straight <= slope ? 2 * straight : slope / bend + Math.sqrt((slope / bend) ** 2 + 2 * apart / bend));
      }
      // A crossing that is flat (x^5 at 0) has neither slope nor bend to go by: as far as the values on its two sides stand
      // clear of what they are known to, with opposite signs, the zero is between them.
      for (let reach = Math.max(point.xError, context.dx / 1024); shift > context.dx / 16 && reach <= context.dx; reach *= 2) {
        const low = yield* along(point.x - reach), high = yield* along(point.x + reach);
        if (low !== undefined && high !== undefined && Math.abs(low) > 2 * apart && Math.abs(high) > 2 * apart && (low < 0) !== (high < 0)) shift = Math.min(shift, reach);
      }
    }
    found.points.push(pointOf(point.kinds, point.ids, point.x, y, point.xError + shift, root ? point.yError : point.yError + off + rise * shift, point.touch, shift ? undefined : point.xText));
  }
}

/** One piece of a function as it was drawn: x ascending, and the value at each. */
interface Sketch { readonly xs: readonly number[]; readonly ys: readonly number[] }

const sketchOf = (piece: readonly number[]): Sketch => ({ xs: piece.filter((_, at) => at % 2 === 0), ys: piece.filter((_, at) => at % 2 === 1) });

/** The value on a drawn piece at x, on the straight line between its two samples there. */
function between(piece: readonly number[], x: number): number {
  let low = 0, high = piece.length / 2 - 1;
  while (high - low > 1) {
    const half = (low + high) >> 1;
    if (piece[2 * half]! <= x) low = half; else high = half;
  }
  const x0 = piece[2 * low]!, x1 = piece[2 * high]!, y0 = piece[2 * low + 1]!, y1 = piece[2 * high + 1]!;
  return x1 > x0 ? y0 + (y1 - y0) * (x - x0) / (x1 - x0) : y0;
}

/** f - g as the two were drawn: wherever a piece of each lies over the other, at the samples of both. */
function sketchOfDifference(f: Curve, g: Curve): Sketch[] {
  const out: Sketch[] = [];
  for (const a of joinedPieces(f)) {
    for (const b of joinedPieces(g)) {
      const from = Math.max(a[0]!, b[0]!), to = Math.min(a[a.length - 2]!, b[b.length - 2]!);
      if (!(from < to)) continue;
      const xs = [...new Set([...a, ...b].filter((x, at) => at % 2 === 0 && x >= from && x <= to))].sort((p, q) => p - q);
      out.push({ xs, ys: xs.map(x => between(a, x) - between(b, x)) });
    }
  }
  return out;
}

/**
 * Closes in on a sign change of h between `a` and `b`, whose values have opposite signs: the secant through the two ends, an
 * end that stays put counted half each time (the Illinois rule), and every fourth value in the middle, so that the ends always
 * come together. A handful of values where bisection takes fifty. The place nearest zero, and how far apart the ends still are.
 */
function* closeIn(
  h: (x: number) => Generator<void, number | undefined>, a: Sample, b: Sample, context: Context
): Generator<void, { readonly x: number; readonly y: number; readonly reach: number } | null> {
  let low = a, high = b, fl = a.y, fh = b.y, side = 0;
  for (let probe = 0; probe < POINTS.closeProbes && high.x - low.x > Math.max(8 * ulp(low.x), context.dx * 2 ** -34); probe += 1) {
    let x = probe % 4 === 3 ? Number.NaN : (low.x * fh - high.x * fl) / (fh - fl);
    if (!(x > low.x && x < high.x)) x = low.x + (high.x - low.x) / 2;
    const y = yield* h(x);
    if (y === undefined) return null;
    if (y === 0) return { x, y, reach: ulp(x) };
    if ((y < 0) === (low.y < 0)) { low = { x, y }; fl = y; if (side < 0) fh /= 2; side = -1; }
    else { high = { x, y }; fh = y; if (side > 0) fl /= 2; side = 1; }
  }
  const best = Math.abs(low.y) <= Math.abs(high.y) ? low : high;
  return { ...best, reach: high.x - low.x };
}

/**
 * The sign changes of h as it was drawn, each closed in on with h itself. `exact`: the drawn values are h's own; otherwise
 * (a difference read between samples) the two ends are asked first, and a change that h does not have is none. Where three
 * or more samples in a row lie within the root bar of zero and go through it more than once, that is a stretch along zero
 * with its rounding and not crossings (the same curve typed twice, the second derivative of a line): none is listed there.
 * A curve that is flat where it crosses (x^5) goes through once, and has its root.
 */
function* sketchZeros(
  sketches: readonly Sketch[], h: (x: number) => Generator<void, number | undefined>, exact: boolean, context: Context
): Generator<void, { readonly x: number; readonly y: number; readonly reach: number }[]> {
  const zeros: { readonly x: number; readonly y: number; readonly reach: number }[] = [];
  for (const { xs, ys } of sketches) {
    const level = (k: number): boolean => k >= 0 && k < ys.length && Math.abs(ys[k]!) <= context.rootBar;
    /** Whether the samples within the root bar around `from` and `to` go through zero more than once: rounding, not a crossing. */
    const wavers = (from: number, to: number): boolean => {
      let low = from, high = to;
      while (level(low - 1)) low -= 1;
      while (level(high + 1)) high += 1;
      let changes = 0, zeros = 0, sign = 0;
      for (let k = low; k <= high; k += 1) {
        if (ys[k] === 0) { zeros += 1; continue; }
        const now = ys[k]! < 0 ? -1 : 1;
        if (sign && now !== sign) changes += 1;
        sign = now;
      }
      return high - low >= 2 && (changes > 1 || zeros > 1);
    };
    let last = -1;
    for (let k = 0; k < xs.length; k += 1) {
      if (ys[k] === 0) continue;
      const from = last;
      last = k;
      if (from < 0 || (ys[from]! < 0) === (ys[k]! < 0) || (level(from) && level(k) && wavers(from, k))) continue;
      let a: Sample = { x: xs[from]!, y: ys[from]! }, b: Sample = { x: xs[k]!, y: ys[k]! };
      if (!exact) {
        const ya = yield* h(a.x), yb = yield* h(b.x);
        if (ya === undefined || yb === undefined || ya === 0 || yb === 0 || (ya < 0) === (yb < 0)) continue;
        a = { x: a.x, y: ya };
        b = { x: b.x, y: yb };
      }
      const zero = yield* closeIn(h, a, b, context);
      if (zero) zeros.push(zero);
    }
  }
  return zeros;
}

/**
 * The largest value on a curve within `reach` of x, in size, on the straight lines it is drawn with: what its rounding there
 * is counted from. Not the largest of the whole curve, which beside a pole has no bound (#720).
 */
function sizeNear(curve: Curve, x: number, reach: number): number {
  let most = 0;
  for (const piece of curve.segments) {
    const from = Math.max(x - reach, piece[0]!), to = Math.min(x + reach, piece[piece.length - 2]!);
    if (!(from <= to)) continue;
    most = Math.max(most, Math.abs(between(piece, from)), Math.abs(between(piece, to)));
    for (let at = 0; at < piece.length; at += 2) if (piece[at]! > from && piece[at]! < to) most = Math.max(most, Math.abs(piece[at + 1]!));
  }
  return most;
}

/** Where the parabola through three places has its top or bottom, and how much it bends there; null where it has none. */
function vertex(p: Sample, q: Sample, r: Sample): { readonly x: number; readonly bend: number } | null {
  const d1 = (q.x - p.x) * (q.y - r.y), d2 = (q.x - r.x) * (q.y - p.y);
  const x = q.x - ((q.x - p.x) * d1 - (q.x - r.x) * d2) / (2 * (d1 - d2));
  const bend = 2 * Math.abs(((r.y - q.y) / (r.x - q.x) - (q.y - p.y) / (q.x - p.x)) / (r.x - p.x));
  return Number.isFinite(x) && bend > 0 ? { x, bend } : null;
}

/**
 * The top of a turn of a function that takes long. First roughly: from the three drawn samples around it, the top of the parabola through
 * the best three places so far, until it moves less than a sixteenth of a column. Then five values a 32nd of a column apart
 * around that place: the top is that of the quartic through them, from the top of the parabola through the middle three. It is known to a
 * sixteenth of what the two differ by, and no better than the noise moves a top between places so far apart: what the drawn
 * values are known to (`driftAt`, asked at the top and the two places beside it). The top must stand clear of the samples around the turn by eight times the noise. Its y
 * is the function's own value there, where it has one. A top within the noise of zero is a root too: the curve touches the axis.
 */
function* drawnTop(item: Drawn, turn: Turn, context: Context, budget: Budget): Generator<void, GraphPoint | null> {
  const fn = item.fn!;
  const sign = turn.extreme === 'maximum' ? 1 : -1;
  let p = turn.a, q: Sample = { x: turn.at, y: turn.best }, r = turn.b;
  if (!(p.x < q.x && q.x < r.x)) return null;
  for (let probe = 0; probe < POINTS.topProbes; probe += 1) {
    const top = vertex(p, q, r);
    if (!top || !(top.x > p.x && top.x < r.x) || Math.abs(top.x - q.x) <= context.dx / 16) break;
    const y = yield* valueOf(fn, top.x, budget);
    if (y === undefined) return null;
    const here = { x: top.x, y };
    if (sign * y > sign * q.y) { if (here.x < q.x) r = q; else p = q; q = here; } else if (here.x < q.x) p = here; else r = here;
  }
  const rough = vertex(p, q, r);
  const middle = rough && rough.x > p.x && rough.x < r.x ? rough.x : q.x, apart = context.dx / 32;
  const five: Sample[] = [];
  for (let k = -2; k <= 2; k += 1) {
    const x = middle + k * apart, y = yield* valueOf(fn, x, budget);
    if (y === undefined) return null;
    five.push({ x, y });
  }
  const near = vertex(five[1]!, five[2]!, five[3]!);
  if (!near || Math.abs(near.x - middle) > 2 * apart) return null;
  const [v0, v1, v2, v3, v4] = five.map(({ y }) => y) as [number, number, number, number, number];
  // The slopes of the quartic in steps from the middle: the first, and how it changes.
  const c1 = (v0 - 8 * v1 + 8 * v3 - v4) / 12, c2 = (16 * (v1 + v3) - v0 - v4 - 30 * v2) / 12;
  const c3 = (2 * v1 - v0 - 2 * v3 + v4) / 2, c4 = v0 + v4 - 4 * (v1 + v3) + 6 * v2;
  let t = (near.x - middle) / apart;
  for (let turns = 0; turns < 4; turns += 1) t -= (c1 + t * (c2 + t * (c3 / 2 + t * c4 / 6))) / (c2 + t * (c3 + t * c4 / 2));
  let x = middle + t * apart;
  if (!(Math.abs(x - near.x) <= apart)) return null;
  const drift = yield* driftAt(item, x, context, budget, true);
  if (!drift) return null;
  const { off } = drift;
  // The slope in the middle from seven values: what it differs by from that of five is what the values are uncertain by.
  const left = yield* valueOf(fn, middle - 3 * apart, budget), right = yield* valueOf(fn, middle + 3 * apart, budget);
  if (left === undefined || right === undefined) return null;
  const doubt = Math.abs((right - left + 9 * (v0 - v4) + 45 * (v3 - v1)) / 60 - c1);
  const lift = five[2]!.y - (five[2]!.x - x) ** 2 * near.bend / 2 * -sign;
  let y = drift.own ?? lift;
  if (sign * (y - turn.a.y) <= 8 * off || sign * (y - turn.b.y) <= 8 * off) return null;
  let xError = Math.abs(near.x - x) / 16 + 4 * (off + doubt) / (near.bend * apart) + ulp(x);
  if (Math.abs(x) <= xError) {
    // The top of cos(x²) is so level that its place is known to a hundredth only: it is 0 when 0 is as high.
    const level = yield* valueOf(fn, 0, budget);
    if (level !== undefined && sign * (level - y) >= -off) { xError += Math.abs(x); x = 0; y = level; }
  }
  if (!(xError <= context.dx)) return null;
  const point = Math.abs(y) <= 4 * off
    ? pointOf(['root', turn.extreme], [item.id], x, 0, xError, Math.max(off, Math.abs(y)), true)
    : pointOf([turn.extreme], [item.id], x, y, xError, off, false);
  // sin(x)/x has a slope on both sides of 0 and none at 0: a hole, and no minimum of its second derivative.
  return (yield* valueOf(fn, Number(point.xText), budget)) === undefined ? null : point;
}

/**
 * The points of a function that takes long (#720): an integral, a derivative, a second derivative, whose one value can cost
 * thousands of steps. It is searched on the values it was drawn with, which are paid for, and steps are spent only on closing
 * in and on setting each point right (`settle`, `drawnTop`). Stretches along zero and level tops are said in words. Then its
 * roots (where the drawn values change sign) and its turns together, the nearest to the middle of the view first, each whole
 * before the next is begun, so that what the steps reach stands; when an eighth of the steps is left, a note says that there
 * are more. A zero in a gap that the drawing leaves around it is known to that gap. Last the ends of its domain, where it
 * crosses the y axis, and its holes.
 */
function* drawnOwn(item: Drawn, context: Context, budget: Budget, found: Found, holes: Hole[]): Generator<void> {
  const fn = item.fn!, curve = item.curve!, { view } = context.spec, ids = [item.id];
  const middle = (view.xMin + view.xMax) / 2;
  const granted = budget.remaining;
  // Stretches of exact zeros with nothing but rounding between them are one stretch.
  const spans: [number, number][] = [];
  for (const [first, last] of [...curve.zeroSpans].sort((p, q) => p[0] - q[0])) {
    const before = spans[spans.length - 1];
    const apart = before && curve.segments.some(piece => piece.some((x, at) => at % 2 === 0 && x > before[1] && x < first && Math.abs(piece[at + 1]!) > context.rootBar));
    if (before && !apart) before[1] = Math.max(before[1], last); else spans.push([first, last]);
  }
  const flat: Span[] = [];
  for (const [first, last] of spans) {
    const stretch = yield* stretchOf(fn, first, last, y => y === 0, context, budget);
    flat.push({ from: Math.min(first, stretch.from), to: Math.max(last, stretch.to) });
    found.notes.push({ kind: 'zero', ids, ...stretch });
  }
  const clear = (from: number, to: number): boolean => !flat.some(span => from <= span.to && to >= span.from);
  const shape = turnsOf(curve, context);
  for (const level of shape.levels) {
    if (!clear(level.first, level.last)) continue;
    found.notes.push({ kind: 'level', ids, extreme: level.extreme, y: level.y, ...yield* stretchOf(fn, level.first, level.last, y => y === level.y, context, budget) });
  }
  const pieces = joinedPieces(curve);
  const zeros = yield* sketchZeros(pieces.map(sketchOf), x => valueOf(fn, x, budget), true, context);
  type Place = { readonly x: number; readonly zero: (typeof zeros)[number] | null; readonly turn: Turn | null; readonly gap: readonly [Sample, Sample] | null };
  const places: Place[] = [
    ...zeros.filter(zero => !inFlat(flat, zero.x, context)).map(zero => ({ x: zero.x, zero, turn: null, gap: null })),
    ...shape.turns.filter(turn => clear(turn.a.x, turn.b.x)).map(turn => ({ x: turn.at, zero: null, turn, gap: null }))
  ];
  // In a narrow view the drawing of a second derivative does not settle around its zero either, and leaves a gap there. Where
  // the curve goes into the gap on one side of zero and comes out on the other, each side in line with the other (a pole runs
  // away from it, a jump does not move), the zero is in the gap.
  for (let k = 1; k < pieces.length; k += 1) {
    const before = pieces[k - 1]!, after = pieces[k]!;
    if (before.length < 4 || after.length < 4) continue;
    const a = { x: before[before.length - 2]!, y: before[before.length - 1]! }, b = { x: after[0]!, y: after[1]! };
    const gap = b.x - a.x, rise = b.y - a.y;
    // A break of the sampler there is a hole, a pole or a jump, and no gap of this kind.
    if (!(gap > 0) || a.y === 0 || b.y === 0 || (a.y < 0) === (b.y < 0) || curve.breaks.some(at => at >= a.x && at <= b.x)) continue;
    const fromLeft = a.y + (a.y - before[before.length - 3]!) / (a.x - before[before.length - 4]!) * gap;
    const fromRight = b.y - (after[3]! - b.y) / (after[2]! - b.x) * gap;
    if (Math.abs(fromLeft - b.y) > Math.abs(rise) / 4 || Math.abs(fromRight - a.y) > Math.abs(rise) / 4) continue;
    places.push({ x: a.x - a.y * gap / rise, zero: null, turn: null, gap: [a, b] });
  }
  places.sort((p, q) => Math.abs(p.x - middle) - Math.abs(q.x - middle));
  const mine: GraphPoint[] = [];
  const more = new Set<'roots' | 'extrema'>();
  let tops = 0;
  try {
    for (const place of places) {
      if (budget.remaining < granted / 8 || (place.turn && tops >= POINTS.maxExtrema)) { more.add(place.turn ? 'extrema' : 'roots'); continue; }
      if (place.turn) {
        const top = yield* drawnTop(item, place.turn, context, budget);
        if (top) { mine.push(top); tops += 1; }
      } else if (place.gap) {
        // Known to the gap: listed where that is a few columns, with as few digits; a wider one is only said.
        const [a, b] = place.gap;
        // A gap where the function has no value is a hole, not a zero.
        if ((yield* ownValue(item.whole!, place.x, budget)) === undefined) continue;
        const low = b.x - a.x <= POINTS.gapColumns * context.dx ? yield* driftAt(item, a.x, context, budget, false) : null;
        const high = low ? yield* driftAt(item, b.x, context, budget, false) : null;
        if (low && high && Math.abs(a.y) > 2 * low.off && Math.abs(b.y) > 2 * high.off) mine.push(pointOf(['root'], ids, place.x, 0, Math.max(place.x - a.x, b.x - place.x), 0, false));
        else more.add('roots');
      } else if (place.zero) {
        const { zero } = place;
        const one: Found = { points: [pointOf(['root'], ids, zero.x, 0, Math.max(zero.reach, ulp(zero.x)), 0, false)], notes: found.notes };
        yield* settle(item, null, context, budget, one, true);
        mine.push(...one.points.filter(point => point.xError <= context.dx));
        // A crossing where the function has a value that settles nowhere near is a root that is not listed: that is said.
        if (!one.points.length && (yield* ownValue(item.whole!, zero.x, budget)) === 'unsettled') more.add('roots');
      }
    }
  } finally {
    // Where the curve only touches zero, rounding makes crossings of it: they are the touch, which is listed.
    const touches = mine.filter(point => point.touch);
    found.points.push(...mine.filter(point => point.touch || !touches.some(top => Math.abs(top.x - point.x) <= top.xError)));
    for (const what of more) found.notes.push({ kind: 'more', ids, what });
  }
  for (const end of yield* drawnEnds(item, context, budget, found)) {
    if (inFlat(flat, end.x, context) || found.points.some(point => point.kinds.includes('root') && Math.abs(point.x - end.x) <= Math.max(point.xError, context.dx / 8))) continue;
    found.points.push(end);
  }
  if (view.xMin <= 0 && view.xMax >= 0 && !found.points.some(point => Math.abs(point.x) <= Math.max(point.xError, context.dx / 8))) {
    const drift = yield* driftAt(item, 0, context, budget, true), drawn = yield* valueOf(fn, 0, budget);
    if (drift && drawn !== undefined) found.points.push(pointOf(['intercept'], ids, 0, drift.own ?? drawn, 0, drift.off, false));
  }
  yield* holesOf(fn, curve, found, context, budget, holes, item.whole);
}

/**
 * The ends of the domain of a function that takes long, at the breaks of its drawing (#720). The drawing stops short of an end
 * or runs a hair past it, so the end is looked for with the function itself, between the last sample and the first place
 * without a value. An integral does not see a sliver of its range that is thinner than its finest step: the end is known to a
 * thousandth of a column and no better, and is printed so. Its y is the function's own value at the place printed; where it
 * has none at the end itself, the end is open and a note says so. A function whose one value is costly is not asked. The values toward the
 * end must come to rest (a pole does not), as for any end (`domainEnds`).
 */
function* drawnEnds(item: Drawn, context: Context, budget: Budget, found: Found): Generator<void, GraphPoint[]> {
  const fn = item.fn!, { dx } = context, { view } = context.spec, ids = [item.id];
  const ends: GraphPoint[] = [];
  const own = function* (x: number): Generator<void, number | undefined> {
    const y = yield* ownValue(item.whole!, x, budget);
    return typeof y === 'number' ? y : undefined;
  };
  for (const at of item.curve!.breaks) {
    const below = yield* valueOf(fn, at - dx / 2, budget), above = yield* valueOf(fn, at + dx / 2, budget);
    if ((below === undefined) === (above === undefined)) continue;
    const direction = below === undefined ? 1 : -1;
    let inside = at + direction * dx / 2, outside = at - direction * dx / 2;
    const before = budget.remaining;
    if ((yield* own(inside)) === undefined || before - budget.remaining > POINTS.endSteps || (yield* ownValue(item.whole!, outside, budget)) !== undefined) continue;
    while (Math.abs(outside - inside) > dx / 8192) {
      const middle = inside + (outside - inside) / 2;
      if ((yield* own(middle)) === undefined) outside = middle; else inside = middle;
    }
    if (!(inside >= view.xMin && inside <= view.xMax)) continue;
    const xError = Math.max(dx / 1024, 2 ** -23 * Math.max(1, Math.abs(inside)));
    let xText = honestText(inside, xError);
    if ((yield* own(Number(xText))) === undefined) {
      // Printed to the nearest, the end is not in the domain: an open end where that is the end itself, else the next place inside.
      if (Math.abs(Number(xText) - inside) <= xError) { found.notes.push({ kind: 'gap', ids, at: Number(xText), atText: xText }); continue; }
      xText = honestText(inside, xError, direction);
    }
    const x = Number(xText), y = yield* own(x);
    if (y === undefined) continue;
    // Toward the end the values come to rest: each step at most half the one four times as far out.
    const rest: number[] = [y];
    for (const power of [8, 6, 4, 2]) {
      const value = yield* own(x + direction * dx * 2 ** -power);
      if (value !== undefined) rest.push(value);
    }
    if (rest.length < 5) continue;
    const noise = POINTS.noiseEpsilons * EPS * Math.max(sizeNear(item.curve!, x, 2 * dx), ...rest.map(Math.abs));
    const steps = rest.slice(1).map((value, index) => Math.abs(value - rest[index]!));
    if (!(steps[0]! <= steps[1]! + 2 * noise && steps[1]! <= 0.5 * steps[2]! + 2 * noise && steps[2]! <= 0.5 * steps[3]! + 2 * noise)) continue;
    const beside = yield* own(x + direction * 2 * xError);
    if (beside === undefined) continue;
    const yError = Math.abs(beside - y) + 2 * noise;
    ends.push(Math.abs(y) <= context.rootBar && Math.abs(y) <= yError
      ? pointOf(['root', 'endpoint'], ids, x, 0, xError + Math.abs(x - inside), Math.max(yError, Math.abs(y)), false, xText)
      : pointOf(['endpoint'], ids, x, y, xError + Math.abs(x - inside), yError, false, xText));
  }
  return ends;
}

/**
 * Where two functions meet, one of them a function that takes long (#720): where the difference of their drawn values changes sign, closed in on
 * with the two functions themselves and set right as any point of a function that takes long is. The y is the first function's;
 * it must be known to within a pixel, as for any intersection. Where the difference turns at zero the two touch: rounding makes
 * crossings of a touch, which are left out.
 */
function* drawnMeet(a: Drawn, b: Drawn, ids: readonly string[], context: Context, budget: Budget, found: Found): Generator<void> {
  const f = a.fn!, g = b.fn!;
  const h = function* (x: number): Generator<void, number | undefined> {
    const p = yield* valueOf(f, x, budget), q = yield* valueOf(g, x, budget);
    return p === undefined || q === undefined ? undefined : p - q;
  };
  const sketches = sketchOfDifference(a.curve!, b.curve!), touches: GraphPoint[] = [];
  const both: Drawn = {
    id: ids.join('−'), fn: difference(f, g), whole: difference(a.whole ?? f, b.whole ?? g),
    curve: { ...a.curve!, segments: sketches.map(({ xs, ys }) => xs.flatMap((x, at) => [x, ys[at]!])) }
  };
  for (const turn of turnsOf(both.curve!, context).turns) {
    if (!mayCross(turn) || Math.abs(turn.best) > context.pixel) continue;
    const top = yield* drawnTop(both, turn, context, budget);
    if (!top?.touch) continue;
    const drift = yield* driftAt(a.whole ? a : b, top.x, context, budget, true), y = yield* valueOf(f, top.x, budget);
    const beside = yield* valueOf(f, top.x + context.dx / 32, budget);
    if (!drift || y === undefined || beside === undefined) continue;
    // What is not known of x moves y along the slope.
    const slide = Math.abs(beside - y) / (context.dx / 32) * top.xError;
    touches.push(pointOf(['intersection'], ids, top.x, (a.whole ? drift.own : undefined) ?? y, top.xError, drift.off + top.yError + slide, true));
  }
  found.points.push(...touches);
  for (const zero of yield* sketchZeros(sketches, h, false, context)) {
    if (touches.some(touch => Math.abs(touch.x - zero.x) <= context.dx)) continue;
    const y = yield* valueOf(f, zero.x, budget);
    if (y === undefined) continue;
    const one: Found = { points: [pointOf(['intersection'], ids, zero.x, y, Math.max(zero.reach, ulp(zero.x)), Math.abs(zero.y), false)], notes: found.notes };
    yield* settle(a, b, context, budget, one, true);
    found.points.push(...one.points.filter(point => point.xError <= context.dx && point.yError <= context.pixel));
  }
}

/** Where two drawn rows meet, by what they are. */
function* meet(a: Drawn, b: Drawn, ids: readonly string[], context: Context, budget: Budget, found: Found): Generator<void> {
  const { spec } = context;
  if (a.path && b.path) return yield* crossings(a.path, a.track!, b.path, b.track!, ids, context, budget, found);
  if (a.fn && b.fn) return yield* intersections(a.fn, b.fn, context, budget, found);
  const ra = a.relation, rb = b.relation;
  if (!ra || !rb) return yield* meetAlongX((a.fn ?? b.fn)!, (ra ?? rb)!, ids, context, budget, found);
  if (ra.boundary || rb.boundary) return yield* meetAlongY((ra.boundary ?? rb.boundary)!, ra.boundary ? rb : ra, ids, spec, budget, found);
  // Two relations neither of which is x = g(y) (#720): each as the function it is where it is linear in y or in x.
  for (const item of [a, b]) {
    if (item.fy === undefined) item.fy = yield* solved(item.relation!, true, spec, budget);
  }
  const { view } = spec;
  const tall = view.yMax - view.yMin, wide = view.xMax - view.xMin;
  if (a.fy && b.fy) yield* intersections(a.fy, b.fy, context, budget, found);
  else if (a.fy || b.fy) yield* meetAlongX((a.fy ?? b.fy)!, a.fy ? rb : ra, ids, context, budget, found);
  else {
    for (const item of [a, b]) {
      if (item.gx === undefined) item.gx = yield* solved(item.relation!, false, spec, budget);
    }
    if (a.gx || b.gx) yield* meetAlongY((a.gx ?? b.gx)!, a.gx ? rb : ra, ids, spec, budget, found);
    else return yield* meetBorders(ra, a.shape!, rb, ids, context, budget, found);
  }
  // Only where the relation was asked whether it is linear: further out the function may not be the relation.
  for (let at = found.points.length - 1; at >= 0; at -= 1) {
    const { x, y } = found.points[at]!;
    if (y < view.yMin - tall || y > view.yMax + tall || x < view.xMin - wide || x > view.xMax + wide) found.points.splice(at, 1);
  }
}

/** A value of `fn` at `x`: the number, or undefined where it has none. Throws `Exhausted` when the task's steps run out. */
function* valueOf(fn: PlottableFunction, x: number, budget: Budget): Generator<void, number | undefined> {
  if (!Number.isFinite(x)) return undefined;
  const result = yield* fn.evaluate(x, budget);
  if (typeof result === 'number') return Number.isFinite(result) ? result : undefined;
  if (result.code === 'budgetExceeded') throw new Exhausted();
  return undefined;
}

/** The bound on the rounding in the value of each of `rows` at `x`, summed (`PlottableFunction.rounding`); null if one gives none. */
function* roundingBound(rows: readonly PlottableFunction[], x: number, budget: Budget, certified = false, checkOutside = false): Generator<void, number | null> {
  let sum = 0;
  for (const row of rows) {
    const rounding = certified ? row.rootRounding : row.rounding;
    if (!rounding) return null;
    const bound = yield* rounding(x, budget, checkOutside);
    if (bound === null) return null;
    if (typeof bound !== 'number') {
      if (bound.code === 'budgetExceeded') throw new Exhausted();
      return null;
    }
    sum += bound;
  }
  return sum;
}

/**
 * The rounding noise of `fn` near `x`. At each of a few spacings, from four units in the last place up by factors of 64 to
 * 2^-20 of a column, a quadratic is fitted through seven values; the most any fit leaves over, times `POINTS.noiseFactor`, is the
 * noise, and it is never less than `POINTS.noiseEpsilons` rounding errors of the values themselves. A quadratic takes out the
 * curve (a slope, a bend) at those scales; what is left is how much the evaluation wanders. Several spacings are needed because
 * rounding is grainy: an expanded quintic gives exactly 0 at every double within a few units of 1, and its noise only shows
 * a little further out.
 */
function* noiseAt(fn: PlottableFunction, x: number, context: Context, budget: Budget): Generator<void, number> {
  const widest = context.dx * 2 ** -20;
  let size = 0;
  let residual = 0;
  let fitted = false;
  for (let spacing = 4 * smallestStep(x, context); ; spacing *= 64) {
    const ts: number[] = [];
    const ys: number[] = [];
    for (let j = -3; j <= 3; j += 1) {
      const y = yield* valueOf(fn, x + j * spacing, budget);
      if (y !== undefined) { ts.push(j); ys.push(y); }
    }
    for (const y of ys) size = Math.max(size, Math.abs(y));
    if (ys.length >= 5) { residual = Math.max(residual, quadraticResidual(ts, ys)); fitted = true; }
    if (spacing * 64 > widest) break;
  }
  const floor = POINTS.noiseEpsilons * EPS * size;
  return fitted ? Math.max(floor, POINTS.noiseFactor * residual) : Math.max(floor, POINTS.noiseEpsilons * EPS);
}

/** Largest distance of the values from their least-squares quadratic in t (small integers, so the system is well conditioned). */
export function quadraticResidual(ts: readonly number[], ys: readonly number[]): number {
  const n = ts.length;
  const mean = ys.reduce((sum, y) => sum + y, 0) / n;
  const centred = ys.map(y => y - mean);
  let s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, b0 = 0, b1 = 0, b2 = 0;
  for (let index = 0; index < n; index += 1) {
    const t = ts[index]!, y = centred[index]!;
    s0 += 1; s1 += t; s2 += t * t; s3 += t * t * t; s4 += t * t * t * t;
    b0 += y; b1 += t * y; b2 += t * t * y;
  }
  // Solve [[s0 s1 s2][s1 s2 s3][s2 s3 s4]] c = b by Cramer's rule (3 by 3, exact integers on the left).
  const det = (a: number, b: number, c: number, d: number, e: number, f: number, g: number, h: number, i: number): number =>
    a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g);
  const d = det(s0, s1, s2, s1, s2, s3, s2, s3, s4);
  if (d === 0) return 0;
  const c0 = det(b0, s1, s2, b1, s2, s3, b2, s3, s4) / d;
  const c1 = det(s0, b0, s2, s1, b1, s3, s2, b2, s4) / d;
  const c2 = det(s0, s1, b0, s1, s2, b1, s2, s3, b2) / d;
  let worst = 0;
  for (let index = 0; index < n; index += 1) {
    const t = ts[index]!;
    worst = Math.max(worst, Math.abs(centred[index]! - (c0 + c1 * t + c2 * t * t)));
  }
  return worst;
}

interface Band {
  /** Distance from the point to the first double, on each side, where the value stands clear of the noise; undefined if never. */
  readonly left: number | undefined;
  readonly right: number | undefined;
  /** The sign of the value there (0 where the function has no value: the edge of its domain). */
  readonly leftSign: number;
  readonly rightSign: number;
  /** For an extremum: a value nearby that passes it, beyond the noise. */
  readonly better?: { readonly x: number; readonly y: number };
}

/**
 * How far either side of `x` the values of `fn` stay within `2 * noise` of `centre`: steps outwards, doubling from the
 * context's smallest step, until each side stands clear or its reach is passed. A side where `fn` has no value is the edge of
 * its domain and stops there. `forbid` (for an extremum) makes a value beyond the noise on the wrong side of `centre` end the
 * search with that value as `better`: something nearby is higher than a maximum, or lower than a minimum.
 */
function* bandAround(
  fn: PlottableFunction, x: number, centre: number, noise: number, reach: readonly [number, number], context: Context, budget: Budget, forbid = 0
): Generator<void, Band> {
  let left: number | undefined, right: number | undefined;
  let leftSign = 0, rightSign = 0;
  for (let d = smallestStep(x, context); d <= Math.max(reach[0], reach[1]); d *= 2) {
    for (const side of [-1, 1] as const) {
      if ((side < 0 ? left : right) !== undefined || d > reach[side < 0 ? 0 : 1]) continue;
      const y = yield* valueOf(fn, x + side * d, budget);
      let sign = 0;
      if (y !== undefined) {
        const offset = y - centre;
        if (Math.abs(offset) <= 2 * noise) continue;
        if (forbid !== 0 && Math.sign(offset) === forbid) return { left, right, leftSign, rightSign, better: { x: x + side * d, y } };
        sign = Math.sign(y);
      }
      if (side < 0) { left = d; leftSign = sign; } else { right = d; rightSign = sign; }
    }
    if (left !== undefined && right !== undefined) break;
  }
  return { left, right, leftSign, rightSign };
}

/**
 * The smallest step looked at beside `x`: a unit in its last place, and never less than 2^-20 of one at the column width (a
 * root at exactly 0 would otherwise be stepped away from one subnormal at a time).
 */
const smallestStep = (x: number, context: Context): number => Math.max(ulp(x), ulp(context.dx) * 2 ** -20);

/** Bisects a sign change of `fn` between `a` and `b` until a value is within `2 * noise` of zero or the ends are adjacent doubles. */
function* bisectToNoise(
  fn: PlottableFunction, a: { x: number; y: number }, b: { x: number; y: number }, noise: number, budget: Budget
): Generator<void, { x: number; y: number } | null> {
  let low = a, high = b;
  for (let probe = 0; probe < 2100; probe += 1) {
    const x = low.x + (high.x - low.x) / 2;
    if (x === low.x || x === high.x) break;
    const y = yield* valueOf(fn, x, budget);
    if (y === undefined) return null;
    if (Math.abs(y) <= 2 * noise) return { x, y };
    if ((y < 0) === (low.y < 0)) low = { x, y }; else high = { x, y };
  }
  return Math.abs(low.y) <= Math.abs(high.y) ? low : high;
}

interface CheckedZero { readonly x: number; readonly xError: number; readonly touch: boolean }

/**
 * Checks a root the sampler listed and finds how well it is known. The residual is checked first: `fn` must have a value at
 * `seed` within the sampler's root bar. Where that value is above the noise, the sign change beside it is bisected until a
 * value is within the noise; where there is none (a touch), the sampler's touch rule must hold. The half-width is how far the
 * values stay within the noise on either side; beyond it they have opposite signs (a crossing) or the same (a touch).
 */
function* checkZero(fn: PlottableFunction, seed: number, context: Context, budget: Budget): Generator<void, CheckedZero | null> {
  const value = yield* valueOf(fn, seed, budget);
  if (value === undefined || Math.abs(value) > context.rootBar) return null;
  let noise = yield* noiseAt(fn, seed, context, budget);
  let x = seed;
  if (Math.abs(value) > 2 * noise) {
    // The sampler's root is an end of a closed bracket (2^-36 of a column), or the nearest round number that passed its bar
    // (a tenth of a column at most): the sign change is within that.
    let polished: { x: number; y: number } | null = null;
    for (let d = smallestStep(seed, context); d <= context.dx / 8 && !polished; d *= 2) {
      for (const side of [-1, 1] as const) {
        const y = yield* valueOf(fn, seed + side * d, budget);
        if (y === undefined) continue;
        if (Math.abs(y) <= 2 * noise) { polished = { x: seed + side * d, y }; break; }
        if ((y < 0) !== (value < 0)) {
          const a = { x: seed, y: value }, b = { x: seed + side * d, y };
          polished = yield* bisectToNoise(fn, side < 0 ? b : a, side < 0 ? a : b, noise, budget);
          break;
        }
      }
    }
    if (polished) {
      x = polished.x;
      if (Math.abs(polished.y) > 2 * noise) noise = Math.abs(polished.y);
    } else {
      // No sign change nearby: a touch above the measured noise must still meet the sampler's touch rule.
      const near = [yield* valueOf(fn, seed - context.dx / 2, budget), yield* valueOf(fn, seed + context.dx / 2, budget)];
      const allowance = SAMPLING.touchEpsilons * EPS * Math.max(1, ...near.map(y => (y === undefined ? 0 : Math.abs(y))));
      if (Math.abs(value) > allowance) return null;
      noise = Math.abs(value);
    }
  }
  const band = yield* bandAround(fn, x, 0, noise, [context.dx / 2, context.dx / 2], context, budget);
  const xError = Math.max(band.left ?? context.dx / 2, band.right ?? context.dx / 2, ulp(x));
  const touch = band.leftSign !== 0 && band.rightSign !== 0 && band.leftSign === band.rightSign;
  return { x, xError, touch };
}

/** Columns of the close look around a root, over a quarter of a column: a 256th of a column each. */
const CLOSE_COLUMNS = 64;
/** Values looked at on each side of a root to decide whether it needs the close look. */
const CROWD_PROBES = 8;

/**
 * Whether another root may sit within an eighth of a column of `root`, where the sampler lists only one: values at eight
 * evenly spaced points on each side either change sign between themselves or have a smallest |f| away from the root (a dip
 * towards zero that may touch it).
 */
function* crowded(fn: PlottableFunction, root: number, context: Context, budget: Budget): Generator<void, boolean> {
  for (const side of [-1, 1] as const) {
    let previous: number | undefined;
    const sizes: number[] = [];
    for (let k = 1; k <= CROWD_PROBES; k += 1) {
      const y = yield* valueOf(fn, root + side * k * context.dx / (8 * CROWD_PROBES), budget);
      if (y === undefined) break;
      if (previous !== undefined && (y < 0) !== (previous < 0)) return true;
      previous = y;
      sizes.push(Math.abs(y));
    }
    for (let k = 1; k + 1 < sizes.length; k += 1) if (sizes[k]! < sizes[k - 1]! && sizes[k]! <= sizes[k + 1]!) return true;
  }
  return false;
}

/** Whether a root within its half-width of `x` (or a 2048th of a column) is already in `zeros`. */
const knownIn = (zeros: readonly CheckedZero[], x: number, error: number, context: Context): boolean =>
  zeros.some(zero => Math.abs(zero.x - x) <= Math.max(zero.xError, error, context.dx / 2048));

/**
 * The sampler's roots of `fn`, each checked (`checkZero`), and those it did not list because they were within an eighth of a
 * column of one it did (`(x - 1)(x - 1.001)` at the default view): where a root is `crowded`, the sampler itself is run again
 * over a quarter of a column around it at the same height, so a root it finds there has passed every test a root of the view
 * passes (a pole or a jump is still a break). A root that fails its check is said, never shown. In ascending order, each once.
 */
function* checkedZeros(
  fn: PlottableFunction, roots: readonly number[], ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void, CheckedZero[]> {
  const zeros: CheckedZero[] = [];
  const { spec, dx } = context;
  for (const root of roots) {
    const zero = yield* checkZero(fn, root, context, budget);
    if (!zero) { found.notes.push({ kind: 'rejected', ids, at: root }); continue; }
    if (!knownIn(zeros, zero.x, zero.xError, context)) zeros.push(zero);
    if (!(yield* crowded(fn, root, context, budget))) continue;
    const close = yield* sampleFunction(fn, {
      view: { xMin: root - dx / 8, xMax: root + dx / 8, yMin: spec.view.yMin, yMax: spec.view.yMax }, columns: CLOSE_COLUMNS, height: spec.height
    }, budget);
    if (close.failure?.code === 'budgetExceeded') throw new Exhausted();
    for (const other of close.roots) {
      if (other < spec.view.xMin || other > spec.view.xMax || knownIn(zeros, other, 0, context)) continue;
      const checked = yield* checkZero(fn, other, context, budget);
      if (checked && !knownIn(zeros, checked.x, checked.xError, context)) zeros.push(checked);
    }
  }
  return zeros.sort((a, b) => a.x - b.x);
}

/** The point record, with its texts and key (`both`: with y in it). `xText` is given where x is printed other than to the nearest. */
function pointOf(
  kinds: readonly PointKind[], ids: readonly string[], x: number, y: number, xError: number, yError: number, touch: boolean, xText = honestText(x, xError),
  both = false
): GraphPoint {
  const yText = honestText(y, yError);
  return { key: `${ids.join('|')}:${kinds.join('+')}:${xText}${both ? `,${yText}` : ''}`, kinds, ids, x, y, xError, yError, xText, yText, touch };
}

type Sample = { readonly x: number; readonly y: number };

/** A turn of the samples of one piece: they rose (or fell) to `best`, then fell (or rose); `a` and `b` are the samples around it. */
interface Turn { readonly extreme: 'maximum' | 'minimum'; readonly a: Sample; readonly b: Sample; readonly best: number; /** Where the sample `best` is. */ readonly at: number }

/** A run of three or more equal samples at a turn, across more than a column: `first` and `last` of the run, and the samples outside it. */
interface Level { readonly extreme: 'maximum' | 'minimum'; readonly y: number; readonly first: number; readonly last: number }

/**
 * The turns of the forward differences of the samples of each piece, never across a break. A turn that only rounding makes
 * (a constant evaluated with noise) is left out: the turn must stand clear of the rounding against a sample on each side,
 * among the next few. Not only the nearest: samples either side of a smooth turn can be a rounding error apart (x^2 sampled
 * at -0.0493 and 0.0493). Three or more equal samples across more than a column are a level stretch, not a turn.
 */
function turnsOf(curve: Curve, context: Context): { turns: Turn[]; levels: Level[] } {
  const turns: Turn[] = [];
  const levels: Level[] = [];
  for (const piece of curve.segments) {
    const n = piece.length / 2;
    const px = (k: number): number => piece[2 * k]!;
    const py = (k: number): number => piece[2 * k + 1]!;
    let previous = -1; // index k of the last non-zero difference y[k + 1] - y[k]
    for (let k = 0; k + 1 < n; k += 1) {
      const step = py(k + 1) - py(k);
      if (step === 0) continue;
      if (previous >= 0) {
        const before = py(previous + 1) - py(previous);
        if ((before > 0) !== (step > 0)) {
          // The turn: y rose (or fell) to point previous + 1, stayed level to point k, then fell (or rose).
          const extreme: 'maximum' | 'minimum' = before > 0 ? 'maximum' : 'minimum';
          const best = py(k);
          const sign = extreme === 'maximum' ? 1 : -1;
          const a = { x: px(previous), y: py(previous) }, b = { x: px(k + 1), y: py(k + 1) };
          const floor = POINTS.noiseEpsilons * EPS * Math.max(Math.abs(a.y), Math.abs(b.y), Math.abs(best));
          const depth = (from: number, towards: -1 | 1): number => {
            let deepest = 0;
            for (let j = from, seen = 0; j >= 0 && j < n && seen < POINTS.clearSamples; j += towards, seen += 1) deepest = Math.max(deepest, sign * (best - py(j)));
            return deepest;
          };
          if (depth(previous, -1) > floor && depth(k + 1, 1) > floor) {
            if (k - previous >= 3 && px(k) - px(previous + 1) > context.dx) levels.push({ extreme, y: best, first: px(previous + 1), last: px(k) });
            else turns.push({ extreme, a, b, best, at: px(k) });
          }
        }
      }
      previous = k;
    }
  }
  return { turns, levels };
}

/** The top of a turn by golden-section search on f between its samples: the highest value seen for a maximum, the lowest for a minimum. */
function* goldenTop(fn: PlottableFunction, turn: Turn, budget: Budget): Generator<void, Sample | null> {
  const sign = turn.extreme === 'maximum' ? 1 : -1;
  let lo = turn.a.x, hi = turn.b.x;
  let c = hi - GOLDEN * (hi - lo), d = lo + GOLDEN * (hi - lo);
  let fc = yield* valueOf(fn, c, budget);
  let fd = yield* valueOf(fn, d, budget);
  if (fc === undefined || fd === undefined) return null;
  let top = sign * fc >= sign * fd ? { x: c, y: fc } : { x: d, y: fd };
  for (let probe = 0; probe < POINTS.goldenProbes && lo < c && c < d && d < hi; probe += 1) {
    if (sign * fc >= sign * fd) {
      hi = d; d = c; fd = fc;
      c = hi - GOLDEN * (hi - lo);
      const y = yield* valueOf(fn, c, budget);
      if (y === undefined) return null;
      fc = y;
      if (sign * y > sign * top.y) top = { x: c, y };
    } else {
      lo = c; c = d; fc = fd;
      d = lo + GOLDEN * (hi - lo);
      const y = yield* valueOf(fn, d, budget);
      if (y === undefined) return null;
      fd = y;
      if (sign * y > sign * top.y) top = { x: d, y };
    }
  }
  return top;
}

/**
 * The maximum or minimum of a turn, from the top of its search. Kept only when it is a true local extremum: the value there
 * must stand clear of the noise against the turn's samples and against its nearest neighbours on both sides. A neighbour
 * beyond the noise that passes it is where the extremum is (the search can stop a double short of it: `(x - 5)^2` at
 * 4.999999999999999), so the check moves there and starts again, `POINTS.climbMoves` times at most.
 */
function* extremumAt(fn: PlottableFunction, turn: Turn, start: Sample, context: Context, budget: Budget): Generator<void, GraphPoint | null> {
  const { extreme, a, b } = turn;
  const sign = extreme === 'maximum' ? 1 : -1;
  let top = start;
  for (let move = 0; move <= POINTS.climbMoves; move += 1) {
    const noise = yield* noiseAt(fn, top.x, context, budget);
    // Against the turn's samples: a turn of the samples must be a turn of the function.
    if (sign * (top.y - a.y) <= 2 * noise || sign * (top.y - b.y) <= 2 * noise) return null;
    // Against its neighbours, nearest first: both sides must fall clear of the noise inside the turn, and nothing may pass it.
    const band = yield* bandAround(fn, top.x, top.y, noise, [top.x - a.x, b.x - top.x], context, budget, sign);
    if (band.better) { top = band.better; continue; }
    if ((band.left !== undefined && band.leftSign === 0) || (band.right !== undefined && band.rightSign === 0)) return null;
    // A side that has not cleared before the turn's sample is cleared by that sample (checked above): the half-width is then that far.
    const xError = Math.max(band.left ?? top.x - a.x, band.right ?? b.x - top.x, ulp(top.x));
    return pointOf([extreme], [fn.id], top.x, top.y, xError, 2 * noise, false);
  }
  return null;
}

/**
 * Whether a turn not searched for its extremum may still cross zero between its samples: a sample beside it is on the other
 * side of zero, or the turn heads towards zero and is nearer to it than four times what it moved from its samples.
 */
function mayCross(turn: Turn): boolean {
  const sign = turn.extreme === 'maximum' ? 1 : -1;
  if (Math.sign(turn.best) !== Math.sign(turn.a.y) || Math.sign(turn.best) !== Math.sign(turn.b.y)) return true;
  const moved = Math.max(Math.abs(turn.a.y - turn.best), Math.abs(turn.b.y - turn.best));
  return Math.sign(turn.best) === -sign && Math.abs(turn.best) <= 4 * moved;
}

/**
 * The roots beside each turn (`tops`: the turn and the top its search found): where the top is clear of zero on one side and
 * a sample of the turn on the other, f crosses zero between them, and a root must be listed there. One the sampler did not
 * list (two roots within a column, `x^2 - 0.0001` at the default view) is found by bisection and checked like any other;
 * where that fails, the place is said to be unresolved. Adds to `zeros`, which stays in order.
 */
function* rootsBesideTurns(
  fn: PlottableFunction, tops: readonly { turn: Turn; top: Sample }[], zeros: CheckedZero[], ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void> {
  for (const { turn, top } of tops) {
    const across = [turn.a, turn.b].filter(end => end.y !== 0 && top.y !== 0 && Math.sign(end.y) !== Math.sign(top.y));
    if (!across.length) continue;
    const noise = yield* noiseAt(fn, top.x, context, budget);
    if (Math.abs(top.y) <= 2 * noise) continue; // within the noise of zero: a touch, which the sampler's search and checkZero own
    for (const end of across) {
      const left = end.x < top.x ? end : top, right = end.x < top.x ? top : end;
      if (zeros.some(zero => zero.x >= left.x - zero.xError && zero.x <= right.x + zero.xError)) continue;
      const root = yield* bisectToNoise(fn, left, right, noise, budget);
      const checked = root ? yield* checkZero(fn, root.x, context, budget) : null;
      if (checked && !knownIn(zeros, checked.x, checked.xError, context)) zeros.push(checked);
      else if (!checked) found.notes.push({ kind: 'unresolved', ids, at: [left.x + (right.x - left.x) / 2] });
    }
  }
  zeros.sort((a, b) => a.x - b.x);
}

/**
 * The turns of `fn` searched for their tops. Those that `list` asks for (the extrema of a function) go to `found`, the
 * nearest to the middle of the view first and at most `POINTS.maxExtrema` of them; fewer when the steps get short, because
 * every one that is listed is checked afterwards, and a point the steps do not reach to check is not listed at all. Where
 * some are left out, the dots stand around what is looked at and not at one edge, and a note says that there are more. The
 * turns not listed, and those of f - g, are searched only where they `mayCross` zero. Every top is returned.
 */
function* topsOf(
  fn: PlottableFunction, turns: readonly Turn[], list: boolean, context: Context, budget: Budget, found: Found
): Generator<void, { turn: Turn; top: Sample }[]> {
  const tops: { turn: Turn; top: Sample }[] = [];
  const middle = (context.spec.view.xMin + context.spec.view.xMax) / 2;
  const off = (turn: Turn): number => Math.abs((turn.a.x + turn.b.x) / 2 - middle);
  const order = list ? [...turns].sort((a, b) => off(a) - off(b)) : turns;
  const granted = budget.remaining;
  let listed = 0, listing = list;
  for (const turn of order) {
    if (listing && (listed >= POINTS.maxExtrema || budget.remaining < (granted - budget.remaining) * POINTS.checkShare)) {
      listing = false;
      found.notes.push({ kind: 'more', ids: [fn.id], what: 'extrema' });
    }
    if (!listing && !mayCross(turn)) continue;
    const top = yield* goldenTop(fn, turn, budget);
    if (!top) continue;
    tops.push({ turn, top });
    if (!listing) continue;
    const point = yield* extremumAt(fn, turn, top, context, budget);
    if (!point) continue;
    found.points.push(point);
    listed += 1;
  }
  return tops;
}

/**
 * One end of a stretch of values that `holds`, from `inside` (a sample in it) towards `direction`: values are looked at
 * further out, doubling from a 1024th of a column, until one does not hold (or there is none), and the change is bisected to
 * adjacent doubles. The end is the last x that holds, known to the width of the final bracket; a stretch that reaches the edge
 * of the view ends there, exactly.
 */
function* stretchEnd(
  fn: PlottableFunction, inside: number, direction: -1 | 1, holds: (y: number) => boolean, context: Context, budget: Budget
): Generator<void, { x: number; error: number }> {
  const edge = direction < 0 ? context.spec.view.xMin : context.spec.view.xMax;
  let held = inside;
  let failed = edge;
  for (let d = context.dx / 1024; ; d *= 2) {
    const x = inside + direction * d;
    if (direction < 0 ? x <= edge : x >= edge) {
      const y = yield* valueOf(fn, edge, budget);
      if (y !== undefined && holds(y)) return { x: edge, error: 0 };
      break;
    }
    const y = yield* valueOf(fn, x, budget);
    if (y === undefined || !holds(y)) { failed = x; break; }
    held = x;
  }
  for (let probe = 0; probe < 2100; probe += 1) {
    const middle = held + (failed - held) / 2;
    if (middle === held || middle === failed) break;
    const y = yield* valueOf(fn, middle, budget);
    if (y !== undefined && holds(y)) held = middle; else failed = middle;
  }
  return { x: held, error: Math.abs(failed - held) };
}

/** A stretch from `first` to `last` (samples where `holds`), with both its ends found (`stretchEnd`) and printed with the digits they support. */
function* stretchOf(
  fn: PlottableFunction, first: number, last: number, holds: (y: number) => boolean, context: Context, budget: Budget
): Generator<void, { from: number; to: number; fromText: string; toText: string }> {
  const from = yield* stretchEnd(fn, first, -1, holds, context, budget);
  const to = yield* stretchEnd(fn, last, 1, holds, context, budget);
  // An end nearer zero than a thousandth of a column is at zero (the square of a number too small to have one).
  const text = (end: { x: number; error: number }): string => Math.abs(end.x) < context.dx / 1000 ? '0' : honestText(end.x, end.error);
  return { from: from.x, to: to.x, fromText: text(from), toText: text(to) };
}

/** A stretch where a function, or f - g, is zero to within the rounding of what it is made of (`flatsOf`). */
interface Flat { readonly from: number; readonly to: number; readonly fromText: string; readonly toText: string }

/** A stretch of x, ends included. */
interface Span { readonly from: number; readonly to: number }

/** What `flatsOf` finds: the stretches to say in words, each crossing in a band of rounding, and every x they cover. */
interface Flats { readonly flats: readonly Flat[]; readonly crossings: readonly CheckedZero[]; readonly covered: readonly Span[] }

/** Whether `x` lies in one of `spans` (or within a 2048th of a column of one). */
const inFlat = (spans: readonly Span[], x: number, context: Context): boolean =>
  spans.some(span => x >= span.from - context.dx / 2048 && x <= span.to + context.dx / 2048);

const SEVEN = [-3, -2, -1, 0, 1, 2, 3] as const;

/**
 * Whether `fn` is only rounding at `x`, where its value `y` is not zero: at one of the spacings `noiseAt` uses (four units in
 * the last place up by factors of 64 to 2^-20 of a column), seven values around x wander from a quadratic through them by
 * enough that twice the noise (`POINTS.noiseFactor` times that) reaches |y|. A curve that is small but smooth there
 * (`e^(-2x^2)` far out, 1e-22 at x = 5 with noise of 1e-37) is not. A spacing where `fn` lacks a value says nothing.
 */
function* roundingAt(fn: PlottableFunction, x: number, y: number, context: Context, budget: Budget): Generator<void, boolean> {
  const widest = context.dx * 2 ** -20;
  for (let spacing = 4 * smallestStep(x, context); ; spacing *= 64) {
    const ys: number[] = [];
    for (const j of SEVEN) {
      const value = j === 0 ? y : yield* valueOf(fn, x + j * spacing, budget);
      if (value === undefined) break;
      ys.push(value);
    }
    if (ys.length === SEVEN.length && 2 * POINTS.noiseFactor * quadraticResidual(SEVEN, ys) >= Math.abs(y)) return true;
    if (spacing * 64 > widest) return false;
  }
}

/**
 * The pieces of `curve`, with each two the sampler cut at a shared sample put back together. In a scatter of rounding the
 * sampler can take a sign change it cannot bisect for a break, and ends one piece and starts the next at the same sample,
 * with the same value. A real break (a pole, a jump, a hole) is bracketed: the pieces end and start at different x.
 */
function joinedPieces(curve: Curve): number[][] {
  const pieces: number[][] = [];
  for (const piece of curve.segments) {
    const last = pieces[pieces.length - 1];
    if (last && piece.length >= 2 && last[last.length - 2] === piece[0] && last[last.length - 1] === piece[1]) last.push(...piece.slice(2));
    else pieces.push([...piece]);
  }
  return pieces;
}

/**
 * The stretches where `fn` is zero only to within rounding: the same curve twice, computed two ways (`x` and `(x + 0.1) - 0.1`,
 * `sin(x)^2 + cos(x)^2` and `1`, a fitted line and the row it fits exactly), where f - g is a scatter of zeros and units in
 * the last place, or one function that is zero that way. Each sign change and each turn of that scatter is rounding, not a
 * crossing or an extremum, so the stretch is said in words as a whole, as an exact stretch of zeros is.
 *
 * Every sample is judged on its own, against the rounding where it is, never against noise measured elsewhere. Only a run of
 * three or more samples of one piece (`joinedPieces`), across more than a column, all within the root bar of zero and not all
 * exactly zero, is looked at (a run of exact zeros is the sampler's `zeroSpans`, whose ends are exact). A sample there is rounding
 * when it is exactly zero, or when its value is within `POINTS.roundingFactor` times the rounding bound of `rows` there (`fn`
 * itself, or f and g for f - g), summed: how far each row's evaluation at that x can be from its exact value, through the
 * rounding of its output and of every argument inside it (`PlottableFunction.rounding`). Where f and g are one curve, f - g is
 * within that bound everywhere; a real difference, however small, is not, once it is above what the rows' own rounding can make.
 *
 * A row with a derivative or an integral in it gives no bound. There a sample is rounding when `fn` wanders there by as much as
 * its value (`roundingAt`), which a sample at the end of a piece cut by a break is not asked (next to a jump, values wander by
 * the jump), and only in a run where one of up to `POINTS.flatProbes` such samples does.
 *
 * Three or more rounding samples in a row, across more than a column, are a band. Where the samples either side of it are not
 * rounding and are of opposite signs, the curves cross in it, once as far as rounding lets anyone tell: that is a crossing,
 * anywhere between those samples (`sin(x)` and `x - x^3/6 + x^5/120` near 0, zoomed in). Otherwise the band is a stretch where
 * the two are equal, said in words, ending between its last rounding sample and the next (or exactly at the edge of the view).
 */
function* flatsOf(fn: PlottableFunction, rows: readonly PlottableFunction[], curve: Curve, context: Context, budget: Budget): Generator<void, Flats> {
  const { view } = context.spec;
  const found: { flat: Flat; piece: number; fromBreak: boolean; toBreak: boolean }[] = [];
  const crossings: CheckedZero[] = [];
  const covered: Span[] = [];
  for (const [index, piece] of joinedPieces(curve).entries()) {
    const n = piece.length / 2;
    const px = (k: number): number => piece[2 * k]!;
    const py = (k: number): number => piece[2 * k + 1]!;
    // The end samples of a piece that a break cuts: next to a discontinuity, where values nearby wander by the jump.
    const atBreak = (k: number): boolean => (k === 0 && px(0) > view.xMin) || (k === n - 1 && px(n - 1) < view.xMax);
    const bounds = new Map<number, number | null>();
    const boundAt = function* (k: number): Generator<void, number | null> {
      if (!bounds.has(k)) bounds.set(k, yield* roundingBound(rows, px(k), budget));
      return bounds.get(k)!;
    };
    // A sample above the root bar beside one within it is in the run too when the rows' rounding there covers its value: next
    // to a hole of a rational row ((x^2 - 0.01)/(x - 0.1) within an ulp of 0.1) the value can be off by far more than the bar.
    const near = Array.from({ length: n }, (_, k) => Math.abs(py(k)) <= context.rootBar);
    const inRun = near.slice();
    for (let k = 0; k < n; k += 1) {
      if (near[k] || !(near[k - 1] || near[k + 1]) || !Number.isFinite(py(k))) continue;
      const bound = yield* boundAt(k);
      inRun[k] = bound !== null && Math.abs(py(k)) <= POINTS.roundingFactor * bound;
    }
    for (let start = 0; start < n;) {
      if (!inRun[start]) { start += 1; continue; }
      let end = start;
      while (end + 1 < n && inRun[end + 1]) end += 1;
      const s = start, e = end;
      start = end + 1;
      if (e - s < 2 || px(e) - px(s) <= context.dx) continue;
      const indexes = Array.from({ length: e - s + 1 }, (_, i) => s + i);
      if (indexes.every(k => py(k) === 0)) continue;

      for (const k of indexes) if (py(k) !== 0) yield* boundAt(k);
      // Where no row gives a bound, the wander is asked, and only in a run where a few samples spread along it show some.
      const unbounded = indexes.filter(k => bounds.get(k) === null && !atBreak(k));
      let wanders = false;
      const probes = Math.min(POINTS.flatProbes, unbounded.length);
      for (let j = 0; j < probes && !wanders; j += 1) {
        const k = unbounded[probes === 1 ? 0 : Math.round(j * (unbounded.length - 1) / (probes - 1))]!;
        wanders = yield* roundingAt(fn, px(k), py(k), context, budget);
      }

      const within = new Set<number>();
      for (const k of indexes) {
        const bound = bounds.get(k);
        if (py(k) === 0 || (typeof bound === 'number' && Math.abs(py(k)) <= POINTS.roundingFactor * bound) ||
          (bound === null && wanders && !atBreak(k) && (yield* roundingAt(fn, px(k), py(k), context, budget)))) within.add(k);
      }
      for (let a = s; a <= e;) {
        if (!within.has(a)) { a += 1; continue; }
        let b = a;
        while (b + 1 <= e && within.has(b + 1)) b += 1;
        const first = a, last = b;
        a = b + 1;
        if (last - first < 2 || px(last) - px(first) <= context.dx) continue;
        let exact = true;
        for (let k = first; k <= last; k += 1) if (py(k) !== 0) exact = false;
        if (exact) continue;
        const left = first > 0 ? py(first - 1) : 0;
        const right = last < n - 1 ? py(last + 1) : 0;
        if (left !== 0 && right !== 0 && (left > 0) !== (right > 0)) {
          const lo = px(first - 1), hi = px(last + 1);
          crossings.push({ x: lo + (hi - lo) / 2, xError: (hi - lo) / 2, touch: false });
          covered.push({ from: lo, to: hi });
          continue;
        }
        // An end is between the last sample that is not rounding and the first that is; at the edge of the view, exactly there;
        // at a break, within a column of the sample beside it.
        const from = first > 0 ? { x: px(first - 1) + (px(first) - px(first - 1)) / 2, error: (px(first) - px(first - 1)) / 2 }
          : px(0) <= view.xMin ? { x: view.xMin, error: 0 } : { x: px(0), error: context.dx };
        const to = last < n - 1 ? { x: px(last) + (px(last + 1) - px(last)) / 2, error: (px(last + 1) - px(last)) / 2 }
          : px(n - 1) >= view.xMax ? { x: view.xMax, error: 0 } : { x: px(n - 1), error: context.dx };
        found.push({
          flat: { from: from.x, to: to.x, fromText: honestText(from.x, from.error), toText: honestText(to.x, to.error) },
          piece: index, fromBreak: first === 0 && px(0) > view.xMin, toBreak: last === n - 1 && px(n - 1) < view.xMax
        });
        covered.push({ from: from.x, to: to.x });
      }
    }
  }
  // Equal right up to a break from both sides, where the break is a single x (a hole or a pole of both, closer than a column on
  // either side: (x^2 - 1)/(x - 1) and x + 1 at 1, tan(x) and sin(x)/cos(x) at 90 degrees): one stretch, as when no sample
  // falls on that x. A stretch of x where neither has a value is wider, and keeps the two stretches apart.
  const flats: Flat[] = [];
  let previous: (typeof found)[number] | undefined;
  for (const item of found) {
    const last = flats[flats.length - 1];
    if (last && previous && previous.toBreak && item.fromBreak && item.piece === previous.piece + 1 && item.flat.from - last.to <= context.dx) {
      covered.push({ from: last.to, to: item.flat.from });
      flats[flats.length - 1] = { from: last.from, fromText: last.fromText, to: item.flat.to, toText: item.flat.toText };
    } else {
      flats.push(item.flat);
    }
    previous = item;
  }
  return { flats, crossings, covered };
}

/**
 * Where `fn` has no value, of the x a point was found at and the x it is printed with (the printed one first: a hole is
 * usually at a round number), or null when it has one at both.
 */
function* offGraph(fn: PlottableFunction, x: number, xText: string, budget: Budget): Generator<void, number | null> {
  const printed = Number(xText);
  if ((yield* valueOf(fn, printed, budget)) === undefined) return printed;
  return printed !== x && (yield* valueOf(fn, x, budget)) === undefined ? x : null;
}

function* noteGap(fn: PlottableFunction, x: number, xText: string, budget: Budget, found: Found): Generator<void, boolean> {
  const gap = yield* offGraph(fn, x, xText, budget);
  if (gap === null) return false;
  if (!found.notes.some(note => note.kind === 'gap' && note.ids[0] === fn.id && note.at === gap)) {
    found.notes.push({ kind: 'gap', ids: [fn.id], at: gap, atText: gap === x ? honestText(gap, 0) : xText });
  }
  return true;
}

/**
 * The stretches where `fn` is zero, each said once (`zero`): the exact ones the sampler found, and those zero to within
 * rounding (`flatsOf`), which take in any exact one inside them. Returns what `flatsOf` found, with every stretch said covered.
 */
function* zeroStretches(
  fn: PlottableFunction, rows: readonly PlottableFunction[], curve: Curve, ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void, Flats> {
  const flats = yield* flatsOf(fn, rows, curve, context, budget);
  const stretches: Flat[] = [...flats.flats];
  for (const [first, last] of curve.zeroSpans) {
    if (inFlat(flats.covered, first, context) && inFlat(flats.covered, last, context)) continue;
    stretches.push(yield* stretchOf(fn, first, last, y => y === 0, context, budget));
  }
  // A stretch is said once: the sampler can find one stretch of exact zeros on each side of a hole, and each runs across it.
  const said: Flat[] = [];
  for (const stretch of stretches.sort((a, b) => a.from - b.from)) {
    const last = said[said.length - 1];
    if (last && stretch.from <= last.to + context.dx / 2048) {
      if (stretch.to > last.to) said[said.length - 1] = { ...last, to: stretch.to, toText: stretch.toText };
    } else {
      said.push(stretch);
    }
  }
  for (const stretch of said) found.notes.push({ kind: 'zero', ids, ...stretch });
  // Every x of a stretch said in words is covered, exact ones too: an end of a domain there is no point of its own.
  return { ...flats, covered: [...flats.covered, ...said.map(({ from, to }) => ({ from, to }))] };
}

/**
 * Whether the sampler listed fewer roots than there are: it lists them in order along x and stops at its limit, so the ones
 * it left out lie past its last. Rounding inside a stretch zero to within rounding is no root: when one stretch runs from
 * before the last listed root to the right edge of the view, nothing was left out.
 */
function moreThanListed(curve: Curve, flats: Flats, context: Context): boolean {
  if (!curve.rootsLimited) return false;
  const last = curve.roots[curve.roots.length - 1];
  return last === undefined || !flats.flats.some(flat => flat.from <= last && flat.to >= context.spec.view.xMax);
}

/** Turns and levels with no part in a band of rounding: there they are rounding, not the shape of the curve. */
function outsideFlats(shape: { turns: Turn[]; levels: Level[] }, flats: Flats): { turns: Turn[]; levels: Level[] } {
  const clear = (from: number, to: number): boolean => !flats.covered.some(span => from <= span.to && to >= span.from);
  return { turns: shape.turns.filter(turn => clear(turn.a.x, turn.b.x)), levels: shape.levels.filter(level => clear(level.first, level.last)) };
}

/** The roots outside every band of rounding, checked (`checkedZeros`), with the crossing found in each band. */
function* zerosBeside(
  fn: PlottableFunction, curve: Curve, flats: Flats, ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void, CheckedZero[]> {
  const zeros = yield* checkedZeros(fn, curve.roots.filter(root => !inFlat(flats.covered, root, context)), ids, context, budget, found);
  return [...zeros, ...flats.crossings].sort((a, b) => a.x - b.x);
}

function* withinRootError(fn: PlottableFunction, x: number, budget: Budget): Generator<void, boolean> {
  const bound = yield* roundingBound([fn], x, budget, true);
  if (!(bound !== null && bound > 0)) return false;
  const value = yield* valueOf(fn, x, budget);
  return value !== undefined && Math.abs(value) <= bound;
}

/** Bracket a candidate within the nearest breaks. Broad bands use extra clearance from the scattered numerical zeros. */
function* rootBand(
  fn: PlottableFunction, curve: Curve, seed: Span, context: Context, budget: Budget, mayTouch = true, clearance = 4
): Generator<void, Span & { unresolved: boolean }> {
  let lower = context.spec.view.xMin, upper = context.spec.view.xMax;
  for (const x of curve.breaks) {
    if (x < seed.from) lower = Math.max(lower, x);
    if (x > seed.to) upper = Math.min(upper, x);
  }
  const ends: number[] = [];
  const signs: number[] = [];
  let exhausted = false;
  let uncertainDomain = false;
  for (const [edge, limit, side] of [[seed.from, lower, -1], [seed.to, upper, 1]] as const) {
    let inner = edge;
    let outer: number | undefined, sign = 0;
    const resolution = Math.max(context.dx * 2 ** -55, ulp(edge));
    let step = Math.max(resolution, context.dx * 2 ** -16);
    let probe = 0;
    for (; probe < 116; probe += 1) {
      const x = outer === undefined ? clamp(edge + side * step, lower, upper) : inner + (outer - inner) / 2;
      if (x === inner || x === outer) break;
      try {
        const value = yield* valueOf(fn, x, budget);
        if (value === undefined) break;
        const bound = yield* roundingBound([fn], x, budget, true);
        uncertainDomain ||= bound === Infinity;
        if (bound !== null && Math.abs(value) > clearance * bound) {
          outer = x;
          sign = Math.sign(value);
        } else inner = x;
      } catch (error) {
        if (!(error instanceof Exhausted)) throw error;
        exhausted = true;
        break;
      }
      if (outer !== undefined && Math.abs(outer - inner) <= resolution) break;
      if (x === limit && outer === undefined) break;
      step *= 2;
    }
    exhausted ||= probe === 116;
    ends.push(outer ?? inner);
    signs.push(sign);
  }
  let unresolved = exhausted || uncertainDomain || signs.includes(0) || (!mayTouch && signs[0] === signs[1]);
  if (!unresolved) {
    // Reliable signs outside the seed cannot establish continuity through an uncertain power domain inside it.
    try {
      const x = seed.from + (seed.to - seed.from) / 2;
      unresolved = (yield* roundingBound([fn], x, budget, true)) === Infinity;
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      unresolved = true;
    }
  }
  return { from: ends[0]!, to: ends[1]!, unresolved };
}

/** A simple interior coordinate can expose a hole that the search's probes stepped over. */
function* checkedRootBand(
  fn: PlottableFunction, curve: Curve, seed: Span, context: Context, budget: Budget, found: Found, mayTouch = true, clearance = 4
): Generator<void, (Span & { unresolved: boolean }) | null> {
  const band = yield* rootBand(fn, curve, seed, context, budget, mayTouch, clearance);
  if (band.unresolved) return band;
  const width = band.to - band.from;
  const text = honestText(band.from + width / 2, width / 2);
  const x = Number(text);
  try {
    return x > band.from && x < band.to && (yield* noteGap(fn, x, text, budget, found)) ? null : band;
  } catch (error) {
    if (!(error instanceof Exhausted)) throw error;
    return { ...band, unresolved: true };
  }
}

/** The dot of a zero at `x` that rounding hides in a band too narrow to be seen; null where the band has to be said (#720). */
function dotIn(band: Span & { unresolved: boolean }, x: number, context: Context): CheckedZero | null {
  const xError = Math.max(x - band.from, band.to - x);
  return !band.unresolved && xError <= context.dx / POINTS.dotShare ? { x, xError, touch: true } : null;
}

function addRootBand(found: Found, ids: readonly string[], band: Span & { unresolved: boolean }): void {
  for (let index = found.notes.length - 1; index >= 0; index -= 1) {
    const note = found.notes[index]!;
    if (note.kind !== 'rootBand' || note.ids[0] !== ids[0] || band.from > note.to || band.to < note.from) continue;
    band = { from: Math.min(note.from, band.from), to: Math.max(note.to, band.to), unresolved: note.unresolved || band.unresolved };
    found.notes.splice(index, 1);
  }
  found.notes.push({ kind: 'rootBand', ids, ...band });
}

/**
 * Whether the curve goes up and down in a column that the sampling could not settle: then it has points there that are not
 * listed (sin(1/x) at 0). A pole (e^(1/x) at 0) goes one way on each side (#720).
 */
function* waves(fn: PlottableFunction, places: readonly number[], context: Context, budget: Budget): Generator<void, boolean> {
  for (const at of places) {
    let last: number | undefined, way = 0, turns = 0;
    for (let k = -16; k <= 16; k += 1) {
      const y = yield* valueOf(fn, at + k * context.dx / 32, budget);
      const next = y === undefined || last === undefined ? 0 : Math.sign(y - last);
      if (next && next === -way) turns += 1;
      if (next) way = next;
      last = y;
    }
    if (turns > 2) return true;
  }
  return false;
}

function* functionPoints(fn: PlottableFunction, curve: Curve, context: Context, budget: Budget, found: Found): Generator<void> {
  const ids = [fn.id];
  // Stretches zero to within rounding, with every root, turn and level of the rounding inside them left out.
  const broad: (Span & { unresolved: boolean })[] = [];
  const dots: CheckedZero[] = [];
  for (const x of [...curve.roots, ...curve.unresolved]) {
    if (broad.some(span => x >= span.from && x <= span.to)) continue;
    const offset = context.dx / 16;
    if (!(yield* withinRootError(fn, x, budget)) && (yield* valueOf(fn, x, budget)) !== 0) continue;
    if (!curve.unresolved.includes(x) && (!(yield* withinRootError(fn, x - offset, budget)) ||
      !(yield* withinRootError(fn, x + offset, budget)))) continue;
    if (yield* noteGap(fn, x, honestText(x, 0), budget, found)) continue;
    const band = yield* checkedRootBand(fn, curve, { from: x, to: x }, context, budget, found);
    if (!band || band.from === band.to) continue;
    const dot = dotIn(band, x, context);
    if (dot && curve.roots.includes(x)) continue;
    broad.push(band);
    if (dot) dots.push(dot); else addRootBand(found, ids, band);
  }
  const firstNote = found.notes.length;
  const flats = yield* zeroStretches(fn, [fn], curve, ids, context, budget, found);
  for (const note of found.notes.splice(firstNote)) {
    if (note.kind !== 'zero') { found.notes.push(note); continue; }
    let uncertain = false;
    for (const fraction of [0.25, 0.5, 0.75]) {
      const bound = yield* roundingBound([fn], note.from + fraction * (note.to - note.from), budget, true);
      if (bound !== null && bound > 0) { uncertain = true; break; }
    }
    if (uncertain) {
      const band = yield* checkedRootBand(fn, curve, note, context, budget, found);
      if (band) addRootBand(found, ids, band);
    } else found.notes.push(note);
  }
  const covered = { ...flats, covered: [...flats.covered, ...broad] };
  const unresolved = curve.unresolved.filter(x => !inFlat(flats.flats, x, context) && !broad.some(band => x >= band.from && x <= band.to));
  if (unresolved.length) found.notes.push({ kind: 'unresolved', ids, at: unresolved });
  if (moreThanListed(curve, flats, context) || (yield* waves(fn, unresolved, context, budget))) found.notes.push({ kind: 'more', ids, what: 'roots' });

  // Roots: the sampler's, each checked again, and the ones it joined with a neighbour found again.
  const zeros = [...yield* zerosBeside(fn, curve, covered, ids, context, budget, found), ...dots].sort((a, b) => a.x - b.x);
  // Extrema: a turn of the forward differences of the samples of one piece; and beside each turn, any root still missing.
  const { turns, levels } = outsideFlats(turnsOf(curve, context), flats);
  for (const level of levels) {
    found.notes.push({ kind: 'level', ids, extreme: level.extreme, y: level.y, ...yield* stretchOf(fn, level.first, level.last, y => y === level.y, context, budget) });
  }
  const tops = yield* topsOf(fn, turns, true, context, budget, found);
  yield* rootsBesideTurns(fn, tops, zeros, ids, context, budget, found);
  for (const { top } of tops) {
    if (Math.abs(top.y) > context.rootBar || inFlat(covered.covered, top.x, context) ||
      zeros.some(zero => Math.abs(top.x - zero.x) <= context.dx / 2)) continue;
    if (yield* noteGap(fn, top.x, honestText(top.x, 0), budget, found)) continue;
    if (yield* withinRootError(fn, top.x, budget)) {
      const band = yield* checkedRootBand(fn, curve, { from: top.x, to: top.x }, context, budget, found);
      const dot = band && dotIn(band, top.x, context);
      if (dot) zeros.push(dot); else if (band) addRootBand(found, ids, band);
    } else {
      // The top of sin(10x)² beside 0 is a number too small to matter, and its value is one too: 0 itself is the zero.
      const at = Math.abs(top.x) <= context.dx / POINTS.dotShare ? 0 : top.x;
      const zero = (yield* valueOf(fn, at, budget)) === 0 ? yield* checkZero(fn, at, context, budget) : null;
      if (zero) zeros.push(zero);
    }
  }
  for (const zero of zeros) {
    found.points.push(pointOf(['root'], ids, zero.x, 0, zero.xError, 0, zero.touch));
  }

  // Endpoints; one where f is zero is a root too.
  for (const end of yield* domainEnds(fn, curve, context, budget)) {
    if (end.zero && inFlat(flats.covered, end.x, context)) continue;
    if (end.open) { found.notes.push({ kind: 'gap', ids, at: Number(end.xText), atText: end.xText }); continue; }
    const root = end.zero && !knownIn(zeros, end.x, end.xError, context);
    if (root && (yield* roundingBound([fn], end.x, budget, true)) === Infinity && !(yield* bracketsPowerDomain(fn, end, budget))) {
      if (!broad.some(band => band.from <= end.x && end.x <= band.to)) found.notes.push({ kind: 'unresolved', ids, at: [end.x] });
      continue;
    }
    found.points.push(root
      ? pointOf(['root', 'endpoint'], ids, end.x, 0, end.xError, Math.max(end.yError, Math.abs(end.y)), false, end.xText)
      : pointOf(['endpoint'], ids, end.x, end.y, end.xError, end.yError, false, end.xText));
  }
}

/** An end of a domain inside the view (`domainEnds`). */
interface DomainEnd {
  readonly x: number; readonly y: number; readonly xError: number; readonly yError: number; readonly xText: string;
  readonly direction: -1 | 1;
  /** The end as printed is not in the domain: the graph runs up to a point it never reaches (`x ln(x)` at 0). */
  readonly open: boolean;
  /** f there is zero, to within what it is known to and the root bar. */
  readonly zero: boolean;
}

/** A power domain may be uncertain at the sampled endpoint even when its edge is inside the reported x tolerance. */
function* bracketsPowerDomain(fn: PlottableFunction, end: DomainEnd, budget: Budget): Generator<void, boolean> {
  const offset = end.direction * end.xError;
  const inside = yield* roundingBound([fn], end.x + offset, budget, true);
  return inside !== null && Number.isFinite(inside) &&
    (yield* roundingBound([fn], end.x - offset, budget, true, true)) === -Infinity;
}

/**
 * The ends of the domain inside the view: each break with a value on one side only, and each edge of the view where the
 * domain ends exactly there. The edge is bisected to adjacent doubles; it is an end only if f approaches a finite value
 * there, which the values at a column's 2^-8, 2^-16, 2^-24 and 2^-32 from it show by settling (each step at most half the
 * one before). A pole at the edge (`ln(x)` at 0) keeps stepping and is not an end. The end is printed on the side where f
 * has a value; where even that x has none, the end is open.
 */
function* domainEnds(fn: PlottableFunction, curve: Curve, context: Context, budget: Budget): Generator<void, DomainEnd[]> {
  const { view } = context.spec;
  const { dx } = context;
  const seen: number[] = [];
  const ends: DomainEnd[] = [];
  const candidates: { defined: number; undefinedAt: number }[] = [];
  for (const at of curve.breaks) {
    const below = yield* valueOf(fn, at - dx / 2, budget);
    const above = yield* valueOf(fn, at + dx / 2, budget);
    if ((below === undefined) === (above === undefined)) continue; // a pole, a jump or a hole: defined on both sides, or neither
    candidates.push(below === undefined ? { defined: at + dx / 2, undefinedAt: at - dx / 2 } : { defined: at - dx / 2, undefinedAt: at + dx / 2 });
  }
  for (const [edge, outside] of [[view.xMin, view.xMin - dx / 2], [view.xMax, view.xMax + dx / 2]] as const) {
    if ((yield* valueOf(fn, edge, budget)) !== undefined && (yield* valueOf(fn, outside, budget)) === undefined) {
      candidates.push({ defined: edge, undefinedAt: outside });
    }
  }
  for (const { defined, undefinedAt } of candidates) {
    let inside = defined, outside = undefinedAt;
    for (let probe = 0; probe < 2100; probe += 1) {
      const middle = inside + (outside - inside) / 2;
      if (middle === inside || middle === outside) break;
      if ((yield* valueOf(fn, middle, budget)) === undefined) outside = middle; else inside = middle;
    }
    if (!(inside >= view.xMin && inside <= view.xMax) || seen.some(x => Math.abs(x - inside) <= 2 * dx)) continue;
    const y = yield* valueOf(fn, inside, budget);
    if (y === undefined) continue;
    const direction = defined > undefinedAt ? 1 : -1;
    const settling: number[] = [y];
    for (const power of [32, 24, 16, 8]) {
      const value = yield* valueOf(fn, inside + direction * dx * 2 ** -power, budget);
      if (value === undefined) break;
      settling.push(value);
    }
    if (settling.length < 5) continue;
    // The noise is the floor alone: at the edge of a domain the function is not smooth on the scale of a few doubles.
    const noise = POINTS.noiseEpsilons * EPS * Math.max(...settling.map(Math.abs));
    const steps = settling.slice(1).map((value, index) => Math.abs(value - settling[index]!));
    // steps[0]: edge to 2^-32 column; then 2^-32 to 2^-24, 2^-24 to 2^-16, 2^-16 to 2^-8.
    const settles = steps[1]! <= 0.5 * steps[2]! + 2 * noise && steps[2]! <= 0.5 * steps[3]! + 2 * noise && steps[0]! <= steps[1]! + 2 * noise;
    if (!settles) continue;
    seen.push(inside);
    // The edge is a double, within a few rounding errors of where the domain really ends: y is known as well as that allows.
    const xError = 8 * ulp(inside);
    const nearby = yield* valueOf(fn, inside + direction * xError, budget);
    const yError = (nearby === undefined ? 0 : Math.abs(nearby - y)) + 2 * noise;
    // Printed to the nearest, the end can fall just outside the domain (sqrt(3 - x^2) at 1.73205080757): it is printed on the
    // side the domain is then. When the end itself is outside (x ln(x): every x above 0 and none at 0), it is open.
    let xText = honestText(inside, xError);
    let open = (yield* valueOf(fn, Number(xText), budget)) === undefined;
    if (open && Number(xText) !== outside && Math.sign(Number(xText) - inside) === -direction) {
      xText = honestText(inside, xError, direction);
      open = (yield* valueOf(fn, Number(xText), budget)) === undefined;
    }
    const zero = Math.abs(y) <= context.rootBar && Math.abs(y) <= Math.max(yError, 2 * noise);
    ends.push({ x: inside, y, xError, yError, xText, direction, open, zero });
  }
  return ends;
}

/**
 * Lists an intersection of f and g at `x` (a root of f - g, or an end of its domain where it is zero), after its last checks:
 * f and g must both have a value there, as found and as printed (a hole of either is not a meeting point), and y must be known
 * to within a pixel. Where f and g both run off to infinity (`1/(x - 1)` and `1/(x - 1) + x - 1`), f - g crosses zero but y
 * there is unknowable, so the place is said instead.
 */
function* intersectionAt(
  f: PlottableFunction, g: PlottableFunction, x: number, xError: number, xText: string, touch: boolean, context: Context, budget: Budget, found: Found
): Generator<void> {
  const ids = [f.id, g.id];
  const gap = (yield* offGraph(f, x, xText, budget)) ?? (yield* offGraph(g, x, xText, budget));
  if (gap !== null) {
    found.notes.push({ kind: 'gap', ids, at: gap, atText: gap === x ? honestText(x, 0) : xText });
    return;
  }
  const y = (yield* valueOf(f, x, budget))!;
  const other = (yield* valueOf(g, x, budget))!;
  // y is f there; how far f moves across the half-width of x, and how far f and g are apart, bound what it is known to.
  const sides = [yield* valueOf(f, x - xError, budget), yield* valueOf(f, x + xError, budget)];
  const spread = Math.max(0, ...sides.map(value => (value === undefined ? 0 : Math.abs(value - y))));
  const noise = yield* noiseAt(f, x, context, budget);
  const yError = spread + Math.abs(y - other) + 2 * noise;
  if (!(yError <= context.pixel)) { found.notes.push({ kind: 'rejected', ids, at: x }); return; }
  found.points.push(pointOf(['intersection'], ids, x, y, xError, yError, touch, xText));
}

/** The intersections of f and g: the roots of f - g, sampled over the same view and checked like any root. */
function intersections(f: PlottableFunction, g: PlottableFunction, context: Context, budget: Budget, found: Found): Generator<void> {
  // The search itself, not a generator around it: every step of the search passes through one frame fewer.
  return meetings(difference(f, g), [f, g], [f.id, g.id], context, budget, found,
    (x, xError, xText, touch) => intersectionAt(f, g, x, xError, xText, touch, context, budget, found));
}

/**
 * The zeros of h over the view of `context`, each checked like a root and handed to `at` with its half-width and text: the
 * sampler's roots, those beside its turns, crossings inside a band of rounding, and ends of the domain of h where h is zero.
 * Where h is zero to within the rounding of `rows` for a stretch, the stretch is said instead. One search for f - g, and for a
 * relation met along x or y (#376).
 */
function* meetings(
  h: PlottableFunction, rows: readonly PlottableFunction[], ids: readonly string[], context: Context, budget: Budget, found: Found,
  at: (x: number, xError: number, xText: string, touch: boolean) => Generator<void>
): Generator<void> {
  const curve = yield* sampleFunction(h, context.spec, budget);
  if (curve.failure) { found.notes.push({ kind: 'unfinished', ids }); return; }
  if (curve.coarse) { found.notes.push({ kind: 'coarse', ids }); return; }
  if (curve.unresolved.length) found.notes.push({ kind: 'unresolved', ids, at: curve.unresolved });
  // Where f and g are the same curve to within their rounding, they are equal there, not crossing at every unit in the last place.
  const flats = yield* zeroStretches(h, rows, curve, ids, context, budget, found);
  if (moreThanListed(curve, flats, context)) found.notes.push({ kind: 'more', ids, what: ids.length > 1 ? 'intersections' : 'roots' });
  const zeros = yield* zerosBeside(h, curve, flats, ids, context, budget, found);
  const tops = yield* topsOf(h, outsideFlats(turnsOf(curve, context), flats).turns, false, context, budget, found);
  yield* rootsBesideTurns(h, tops, zeros, ids, context, budget, found);
  for (const zero of zeros) yield* at(zero.x, zero.xError, honestText(zero.x, zero.xError), zero.touch);
  // Where the domain of h ends inside the view with h zero there: f and g meet at the end (sqrt(x - 1) and x - 1 at 1).
  for (const end of yield* domainEnds(h, curve, context, budget)) {
    if (!end.zero || knownIn(zeros, end.x, end.xError, context) || inFlat(flats.covered, end.x, context)) continue;
    if (end.open) { found.notes.push({ kind: 'gap', ids, at: Number(end.xText), atText: end.xText }); continue; }
    yield* at(end.x, end.xError, end.xText, false);
  }
}

/** A function of one parameter for `meetings`, from a step-wise evaluation; it gives no rounding bound. */
function searchable(id: string, evaluate: PlottableFunction['evaluate'], definition: PlottableFunction['definition']): PlottableFunction {
  const valueAt = (t: number): number | Failure => finish(evaluate(t, { remaining: LIMITS.maxSteps }));
  return { ok: true, id, text: '', label: '', evaluate, valueAt, definition };
}

/**
 * Where the relation r meets the function f (#376): the zeros of h(x) = F(x, f(x)), each at (x, f(x)), its y known to within a
 * pixel as for any intersection. With no f, where r meets the x axis: its roots, at (x, 0).
 */
function* meetAlongX(
  f: PlottableFunction | null, r: CompiledRelation, ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void> {
  const h = searchable(ids.join('−'), function* (x, steps) {
    let y = 0;
    if (f) {
      const value = yield* f.evaluate(x, steps);
      if (typeof value !== 'number') return value;
      y = value;
    }
    return yield* r.evaluate(x, y, steps);
  }, function* () {
    return (f ? yield* f.definition() : null) ?? (yield* r.definition());
  });
  yield* meetings(h, [h], ids, context, budget, found, function* (x, xError, xText, touch) {
    const gap = (f ? yield* offGraph(f, x, xText, budget) : null) ?? (yield* offGraph(h, x, xText, budget));
    if (gap !== null) {
      found.notes.push({ kind: 'gap', ids, at: gap, atText: gap === x ? honestText(x, 0) : xText });
      return;
    }
    if (!f) {
      found.points.push(pointOf(['root'], ids, x, 0, xError, 0, touch, xText));
      return;
    }
    const y = (yield* valueOf(f, x, budget))!;
    const sides = [yield* valueOf(f, x - xError, budget), yield* valueOf(f, x + xError, budget)];
    const spread = Math.max(0, ...sides.map(value => (value === undefined ? 0 : Math.abs(value - y))));
    const yError = spread + 2 * (yield* noiseAt(f, x, context, budget));
    if (!(yError <= context.pixel)) { found.notes.push({ kind: 'rejected', ids, at: x }); return; }
    found.points.push(pointOf(['intersection'], ids, x, y, xError, yError, touch, xText));
  });
}

/**
 * Where the curve x = g(y) meets the relation r (#376): the zeros of F(g(y), y), found along y with the view on its side,
 * each at (g(y), y), its x known to within a pixel. A point whose x is outside the view is not listed: no search along x
 * would find it there either. Notes about places carry `along: 'y'`. With no g, where r meets the y axis, at (0, y).
 */
function* meetAlongY(
  g: PlottableFunction | null, r: CompiledRelation, ids: readonly string[], spec: SampleSpec, budget: Budget, found: Found
): Generator<void> {
  const context = contextOf(sideways(spec, spec.height));
  const h = searchable(ids.join('−'), function* (y, steps) {
    const x = g ? yield* g.evaluate(y, steps) : 0;
    if (typeof x !== 'number') return x;
    return yield* r.evaluate(x, y, steps);
  }, function* () {
    return (g ? yield* g.definition() : null) ?? (yield* r.definition());
  });
  const own: Found = { points: [], notes: [] };
  yield* meetings(h, [h], ids, context, budget, own, function* (y, yError, yText, touch) {
    const gap = (g ? yield* offGraph(g, y, yText, budget) : null) ?? (yield* offGraph(h, y, yText, budget));
    if (gap !== null) {
      own.notes.push({ kind: 'gap', ids, at: gap, atText: gap === y ? honestText(y, 0) : yText });
      return;
    }
    let x = 0, xError = 0;
    if (g) {
      x = (yield* valueOf(g, y, budget))!;
      const sides = [yield* valueOf(g, y - yError, budget), yield* valueOf(g, y + yError, budget)];
      const spread = Math.max(0, ...sides.map(value => (value === undefined ? 0 : Math.abs(value - x))));
      xError = spread + 2 * (yield* noiseAt(g, y, context, budget));
      if (!(xError <= context.pixel)) { own.notes.push({ kind: 'rejected', ids, at: y }); return; }
      if (x < spec.view.xMin || x > spec.view.xMax) return;
    }
    const xText = honestText(x, xError);
    const kinds: PointKind[] = [g ? 'intersection' : 'intercept'];
    own.points.push({ key: `${ids.join('|')}:${kinds[0]}:${xText},${yText}`, kinds, ids, x, y, xError, yError, xText, yText, touch });
  });
  // A point that is there already is not listed again: a circle about the origin crosses the y axis at its top.
  for (const point of own.points) if (!near(found.points, point.x, point.y, contextOf(spec))) found.points.push(point);
  for (const note of own.notes) {
    found.notes.push(note.kind === 'unresolved' || note.kind === 'zero' || note.kind === 'gap' || note.kind === 'rejected' ? { ...note, along: 'y' } : note);
  }
}

/** Whether one of `points` is within a quarter of a pixel of (x, y). */
const near = (points: readonly GraphPoint[], x: number, y: number, context: Context): boolean =>
  points.some(point => Math.abs(point.x - x) <= context.dx / 4 && Math.abs(point.y - y) <= context.pixel / 4);

/** F of a relation at a place: the number, or undefined where it has none. Throws `Exhausted` when the steps run out. */
function* sideOf(r: CompiledRelation, x: number, y: number, budget: Budget): Generator<void, number | undefined> {
  const value = yield* r.evaluate(x, y, budget);
  if (typeof value === 'number') return Number.isFinite(value) ? value : undefined;
  if (value.code === 'budgetExceeded') throw new Exhausted();
  return undefined;
}

/**
 * A relation whose F is linear in y, as the function of x it is (`forY`), or one linear in x as the function of y (#720):
 * F = a v + b gives v = -b / a. Null when F is not linear in it: asked at three places across the view, each at three values
 * of v from one view below it to one above. The function is the relation only as far out as that.
 */
function* solved(r: CompiledRelation, forY: boolean, spec: SampleSpec, budget: Budget): Generator<void, PlottableFunction | null> {
  const { view } = spec;
  const [low, high, from, to] = forY ? [view.yMin, view.yMax, view.xMin, view.xMax] : [view.xMin, view.xMax, view.yMin, view.yMax];
  const at = (u: number, v: number, steps: Budget): Generator<void, number | Failure> => (forY ? r.evaluate(u, v, steps) : r.evaluate(v, u, steps));
  const span = high - low;
  for (const share of [0.137, 0.613, 0.891]) {
    const u = from + share * (to - from);
    const vs = [low - span, low + 0.31 * span, high + span];
    const fs: number[] = [];
    for (const v of vs) {
      const value = yield* at(u, v, budget);
      if (typeof value !== 'number') {
        if (value.code === 'budgetExceeded') throw new Exhausted();
        return null;
      }
      fs.push(value);
    }
    const first = (fs[1]! - fs[0]!) / (vs[1]! - vs[0]!), second = (fs[2]! - fs[1]!) / (vs[2]! - vs[1]!);
    if (!first || !(Math.abs(first - second) <= 1e-9 * (Math.abs(first) + Math.abs(second)))) return null;
  }
  return searchable(r.id, function* (u, steps) {
    const b = yield* at(u, 0, steps);
    if (typeof b !== 'number') return b;
    const a = yield* at(u, 1, steps);
    return typeof a === 'number' ? -b / (a - b) : a;
  }, r.definition);
}

type Two = readonly [number, number];

/**
 * Newton's method for two equations in two unknowns, their slopes taken from values `hu` and `hv` apart. It ends where its
 * steps stop shrinking, which is where rounding takes over; the size of the step not taken, doubled, is the half-width each
 * unknown is known to. Null when a value is missing or the steps never became small.
 */
function* newton(
  g: (u: number, v: number) => Generator<void, Two | undefined>, u: number, v: number, hu: number, hv: number
): Generator<void, { u: number; v: number; eu: number; ev: number } | null> {
  let last = Infinity;
  for (let turn = 0; turn < 64; turn += 1) {
    const r = yield* g(u, v), a = yield* g(u + hu, v), b = yield* g(u, v + hv);
    if (!r || !a || !b) return null;
    const ux = (a[0] - r[0]) / hu, uy = (a[1] - r[1]) / hu, vx = (b[0] - r[0]) / hv, vy = (b[1] - r[1]) / hv;
    const det = ux * vy - vx * uy;
    const du = (r[0] * vy - r[1] * vx) / det, dv = (r[1] * ux - r[0] * uy) / det;
    const size = Math.abs(du) / hu + Math.abs(dv) / hv;
    if (!Number.isFinite(size)) return null;
    if (last < 1 && size >= last * 0.75) return { u, v, eu: 2 * Math.abs(du) + 4 * ulp(u), ev: 2 * Math.abs(dv) + 4 * ulp(v) };
    u -= du;
    v -= dv;
    last = size;
  }
  return null;
}

/**
 * Where the borders of two relations cross (#720), neither a function of x or of y: along the drawn border of `a`, each
 * change of sign of `b`, then Newton's method on both from there. A place where they only touch is not found.
 */
function* meetBorders(
  a: CompiledRelation, shape: RelationShape, b: CompiledRelation, ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void> {
  const { view } = context.spec;
  const both = function* (x: number, y: number): Generator<void, Two | undefined> {
    const p = yield* sideOf(a, x, y, budget), q = yield* sideOf(b, x, y, budget);
    return p === undefined || q === undefined ? undefined : [p, q];
  };
  for (const piece of shape.boundary) {
    let before: number | undefined;
    for (let at = 0; at < piece.length; at += 2) {
      const x = piece[at]!, y = piece[at + 1]!;
      const now = yield* sideOf(b, x, y, budget);
      if (before !== undefined && now !== undefined && (before < 0) !== (now < 0)) {
        const share = before / (before - now);
        const hit = yield* newton(both, piece[at - 2]! + share * (x - piece[at - 2]!), piece[at - 1]! + share * (y - piece[at - 1]!), context.dx / 4096, context.pixel / 4096);
        if (hit && hit.u >= view.xMin && hit.u <= view.xMax && hit.v >= view.yMin && hit.v <= view.yMax && !near(found.points, hit.u, hit.v, context)) {
          found.points.push(pointOf(['intersection'], ids, hit.u, hit.v, hit.eu, hit.ev, false, undefined, true));
        }
      }
      before = now;
    }
  }
}

/**
 * The top, bottom, left and right of each piece of a relation's border (#720), where the piece does not end there (a closed
 * curve has all four; one that leaves the view has those in sight): from the highest (lowest, ...) place of the drawn
 * piece, Newton's method on F and its slope along x (along y for left and right), the slope from values a 4096th of a
 * column apart. x at a top is known to that spacing, y to what rounding leaves.
 */
function* extremes(r: CompiledRelation, shape: RelationShape, context: Context, budget: Budget, found: Found): Generator<void> {
  const kx = context.dx / 4096, ky = context.pixel / 4096;
  for (const piece of shape.boundary) {
    const n = piece.length;
    const closed = piece[0] === piece[n - 2] && piece[1] === piece[n - 1];
    for (const [axis, sign, kind] of [[1, 1, 'maximum'], [1, -1, 'minimum'], [0, -1, 'left'], [0, 1, 'right']] as const) {
      let best = axis;
      for (let at = axis; at < n; at += 2) if (sign * piece[at]! > sign * piece[best]!) best = at;
      if (n < 8 || (!closed && (best < 2 || best >= n - 2))) continue;
      const x0 = piece[best - axis]!, y0 = piece[best - axis + 1]!;
      const dx = axis ? kx : 0, dy = axis ? 0 : ky;
      const hit = yield* newton(function* (x, y) {
        const f = yield* sideOf(r, x, y, budget), up = yield* sideOf(r, x + dx, y + dy, budget), down = yield* sideOf(r, x - dx, y - dy, budget);
        return f === undefined || up === undefined || down === undefined ? undefined : [f, (up - down) / (dx + dy)];
      }, x0, y0, kx, ky);
      if (hit && Math.abs(hit.u - x0) <= 16 * context.dx && Math.abs(hit.v - y0) <= 16 * context.pixel && !near(found.points, hit.u, hit.v, context)) {
        found.points.push(pointOf([kind], [r.id], hit.u, hit.v, hit.eu + dx, hit.ev + dy, false, undefined, true));
      }
    }
  }
}

/**
 * Where two paths cross (#720): each place where a piece of one drawn path cuts a piece of the other, then Newton's method
 * in the two parameters. The point is the first path's there; `params` are both parameters. One point for one place: a rose
 * passes the pole many times. Where one path runs along the other they do not cross (`alongside`).
 */
function* crossings(
  a: PlottablePath, track: PathShape, b: PlottablePath, other: PathShape, ids: readonly string[], context: Context, budget: Budget, found: Found
): Generator<void> {
  const { view } = context.spec;
  const at = function* (path: PlottablePath, t: number): Generator<void, { readonly x: number; readonly y: number } | undefined> {
    const point = yield* path.evaluate(t, budget);
    if (!('code' in point)) return point;
    if (point.code === 'budgetExceeded') throw new Exhausted();
    return undefined;
  };
  const apart = function* (t: number, s: number): Generator<void, Two | undefined> {
    const p = yield* at(a, t), q = yield* at(b, s);
    return p && q ? [p.x - q.x, p.y - q.y] : undefined;
  };
  const inside = (range: PathShape['range'], t: number): boolean => t >= range.from && t <= range.to;
  /**
   * Whether the second path runs along the first from where they meet (the same curve typed twice): one step of its
   * parameter on, the first is still on the second, to a millionth of how far it went. Two curves that only touch are a
   * thousand times further apart by then.
   */
  const alongside = function* (u: number, v: number, h: number, g: number): Generator<void, boolean> {
    const p0 = yield* at(a, u), p1 = yield* at(a, u + h);
    if (!p0 || !p1) return false;
    const reach = Math.hypot(p1.x - p0.x, p1.y - p0.y);
    let s = v;
    for (let turn = 0; reach > 0 && turn < 8; turn += 1) {
      const q0 = yield* at(b, s), q1 = yield* at(b, s + g);
      if (!q0 || !q1) return false;
      const dx = q1.x - q0.x, dy = q1.y - q0.y, ex = p1.x - q0.x, ey = p1.y - q0.y;
      const size = dx * dx + dy * dy;
      if (!(size > 0)) return false;
      // How far along the second path the place of the first is, and how far off it.
      const share = (ex * dx + ey * dy) / size;
      if (Math.abs(share) < 1e-5) return Math.abs(ex * dy - ey * dx) / Math.sqrt(size) <= reach * 1e-6;
      s += g * share;
    }
    return false;
  };
  let count = 0;
  for (const [i, one] of track.segments.entries()) {
    for (let k = 2; k < one.length; k += 2) {
      const x1 = one[k - 2]!, y1 = one[k - 1]!, ax = one[k]! - x1, ay = one[k + 1]! - y1;
      for (const [j, two] of other.segments.entries()) {
        for (let m = 2; m < two.length; m += 2) {
          // The arithmetic of many pieces costs no steps: let the scheduler in now and then.
          if ((count += 1) % 4096 === 0) yield;
          const x3 = two[m - 2]!, y3 = two[m - 1]!, bx = two[m]! - x3, by = two[m + 1]! - y3;
          const det = ax * by - ay * bx;
          const u = ((x3 - x1) * by - (y3 - y1) * bx) / det, w = ((x3 - x1) * ay - (y3 - y1) * ax) / det;
          if (!(u >= 0 && u <= 1 && w >= 0 && w <= 1)) continue;
          const ts = track.params[i]!, ss = other.params[j]!;
          const t0 = ts[k / 2 - 1]!, s0 = ss[m / 2 - 1]!;
          const hit = yield* newton(apart, t0 + u * (ts[k / 2]! - t0), s0 + w * (ss[m / 2]! - s0),
            (track.range.to - track.range.from) * 2 ** -24, (other.range.to - other.range.from) * 2 ** -24);
          if (!hit || !inside(track.range, hit.u) || !inside(other.range, hit.v)) continue;
          if (yield* alongside(hit.u, hit.v, ts[k / 2]! - t0, ss[m / 2]! - s0)) continue;
          const point = yield* at(a, hit.u), beside = yield* at(a, hit.u + hit.eu);
          if (!point || !beside || point.x < view.xMin || point.x > view.xMax || point.y < view.yMin || point.y > view.yMax || near(found.points, point.x, point.y, context)) continue;
          found.points.push({
            ...pointOf(['intersection'], ids, point.x, point.y, Math.abs(beside.x - point.x) + 4 * ulp(point.x), Math.abs(beside.y - point.y) + 4 * ulp(point.y), false, undefined, true),
            params: [honestText(hit.u, hit.eu), honestText(hit.v, hit.ev)]
          });
        }
      }
    }
  }
}

/**
 * The pole as a point of a polar path that goes through it (#720), with every angle where r is zero there: r as a function
 * of the angle, sampled over the path's range as any function is, and its zeros checked as roots are. The end of a range of
 * whole turns is its beginning again.
 */
function* poleOf(path: PlottablePath, track: PathShape, context: Context, budget: Budget, found: Found): Generator<void> {
  const { view, height } = context.spec, { from, to, fromClosed, toClosed } = track.range;
  if (view.xMin > 0 || view.xMax < 0 || view.yMin > 0 || view.yMax < 0) return;
  const r = searchable(path.id, function* (angle, steps) {
    const point = yield* path.evaluate(angle, steps);
    return 'code' in point ? point : point.r!;
  }, path.definition);
  const spec: SampleSpec = { view: { xMin: from, xMax: to, yMin: view.yMin, yMax: view.yMax }, columns: 720, height };
  const curve = yield* sampleFunction(r, spec, budget);
  if (curve.failure) throw new Exhausted();
  const around = contextOf(spec);
  const zeros = yield* checkedZeros(r, curve.roots, [path.id], around, budget, { points: [], notes: [] });
  // An end that is zero but for rounding (sin at pi) has no change of sign for the sampler to find.
  const least = POINTS.noiseEpsilons * EPS * sizeNear(curve, from, to - from);
  for (const end of [from, to]) {
    const y = yield* valueOf(r, end, budget);
    if (y !== undefined && Math.abs(y) <= least && !zeros.some(zero => Math.abs(zero.x - end) <= around.dx / 8)) zeros.push({ x: end, xError: 0, touch: false });
  }
  // Where r has a value no further, it may end at zero (sqrt(cos(2 theta))).
  for (const end of yield* domainEnds(r, curve, around, budget)) {
    if (end.zero && !end.open && !knownIn(zeros, end.x, end.xError, around)) zeros.push({ x: end.x, xError: end.xError, touch: false });
  }
  const beside = (x: number, end: number): boolean => Math.abs(x - end) <= around.dx / 1024;
  const turns = (to - from) / (path.angle === 'degrees' ? 360 : 2 * Math.PI);
  const again = Math.abs(turns - Math.round(turns)) < 1e-9 && zeros.some(zero => beside(zero.x, from));
  const angles = zeros.filter(({ x }) => (fromClosed || !beside(x, from)) && !(beside(x, to) && (again || !toClosed))).sort((p, q) => p.x - q.x);
  if (angles.length) found.points.push({ ...pointOf(['pole'], [path.id], 0, 0, 0, 0, false), params: [angles.map(({ x, xError }) => honestText(x, xError)).join(', ')] });
}

/**
 * The holes of a function (#720): where it has no value and its graph runs up to one height from both sides, or from the
 * one side it has. Looked for at the round numbers of the view (a tenth to an eightieth of it apart), at the sampler's breaks
 * and where a point was left out because the function has no value there (`gap`). Each side must have settled a 4096th of a
 * column away (a pole has not), and the two must agree to half a pixel. Where a derivative only does not settle the function
 * has a value, and that is no hole; a function that takes long (`whole`) must have none itself either.
 */
function* holesOf(
  fn: PlottableFunction, curve: Curve, found: Found, context: Context, budget: Budget, holes: Hole[], whole?: PlottableFunction
): Generator<void> {
  const { notes } = found;
  // The sampler's break at an end of the domain is a hair outside it: the end is a point there, and no hole.
  const ends = found.points.filter(point => point.kinds.includes('endpoint') && point.ids[0] === fn.id);
  const { view } = context.spec;
  const step = 10 ** Math.floor(Math.log10((view.xMax - view.xMin) / 8));
  const places = new Set<number>();
  for (let k = Math.ceil(view.xMin / step); k * step <= view.xMax; k += 1) places.add(tidy(k * step));
  for (const at of curve.breaks) places.add(at).add(Number(honestText(at, context.dx / 2)));
  for (const note of notes) if (note.kind === 'gap' && !note.along && note.ids.length === 1 && note.ids[0] === fn.id) places.add(note.at);
  const h = context.dx / 4096;
  for (const x of places) {
    if (!(x >= view.xMin && x <= view.xMax) || ends.some(end => Math.abs(end.x - x) <= Math.max(end.xError, context.dx / 1024))) continue;
    if ((yield* ownValue(fn, x, budget)) !== undefined) continue;
    if (whole && (yield* ownValue(whole, x, budget)) !== undefined) continue;
    const sides: number[] = [];
    let settled = true;
    for (const side of [-1, 1]) {
      const close = yield* valueOf(fn, x + side * h, budget), further = yield* valueOf(fn, x + 2 * side * h, budget);
      if (close === undefined && further === undefined) continue;
      if (close === undefined || further === undefined || Math.abs(close - further) > context.pixel / 2) settled = false;
      else sides.push(close);
    }
    const first = sides[0], last = sides[sides.length - 1];
    if (settled && first !== undefined && last !== undefined && Math.abs(first - last) <= context.pixel / 2) {
      holes.push({ id: fn.id, x, y: (first + last) / 2, xText: formatNumber(x, POINTS.maxDigits) });
    }
  }
}

/**
 * Joins points of one function that are the same point found twice: a root that is also a minimum (x^2 at 0, abs(x - 1) at
 * 1) or an endpoint (sqrt(x) at 0). They are one point when each lies within the other's half-width (or a millionth of a
 * column, for two exact answers). The joined point keeps the larger half-width: both claims must hold.
 */
function merge(points: readonly GraphPoint[]): { point: GraphPoint; parts: GraphPoint[] }[] {
  const sorted = [...points].sort((a, b) => a.x - b.x);
  const out: { point: GraphPoint; parts: GraphPoint[] }[] = [];
  for (const point of sorted) {
    const group = out[out.length - 1];
    const last = group?.point;
    if (last && Math.abs(point.x - last.x) <= Math.max(point.xError, last.xError)
      && !point.kinds.some(kind => last.kinds.includes(kind))) {
      const kinds = [...last.kinds, ...point.kinds].sort((a, b) => KIND_ORDER.indexOf(a) - KIND_ORDER.indexOf(b));
      const exact = kinds[0] === last.kinds[0] ? last : point;
      group.point = pointOf(kinds, exact.ids, exact.x, exact.kinds.includes('root') ? 0 : exact.y,
        Math.max(point.xError, last.xError), Math.max(point.yError, last.yError, exact.kinds.includes('root') ? Math.abs(point.y - last.y) : 0),
        last.touch || point.touch);
      group.parts.push(point);
      continue;
    }
    out.push({ point, parts: [point] });
  }
  return out;
}
