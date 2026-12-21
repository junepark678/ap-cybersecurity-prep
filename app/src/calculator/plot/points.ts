import type { Budget } from '../evaluator';
import { LIMITS } from '../limits';
import type { Failure } from '../types';
import type { PlottableFunction } from './compile';
import type { PlotEntry } from './jobs';
import { clamp, formatNumber } from './numbers';
import { sampleFunction, SAMPLING, type Curve, type SampleSpec } from './sampler';

/**
 * Point discovery over the graph's viewport (#349, ADR 0004 section 4): roots, intersections, local maxima and minima and
 * the ends of each function's domain, every one found numerically and checked before it is shown. No symbolic algebra.
 *
 * - Roots are the sampler's (sampler.ts): it has already bisected each sign change, told poles and jumps from crossings, and
 *   searched touches of zero. Each one is checked again here: f must have a value at it, |f| there must be under the
 *   sampler's own root bar, and the root is polished to where |f| is within the rounding noise of zero.
 * - Intersections of f and g are the roots of h = f - g, sampled by the same sampler over the same view, so a pole or a jump of
 *   either is a break of h and never an intersection.
 * - Extrema are bracketed by a sign change of the forward differences of the drawn samples of one piece (never across a
 *   break), refined by golden-section search, and kept only when the value at the result stands clear of the rounding noise
 *   on both sides, and of the bracket's two ends. A turn that is level for more than a column is said in words instead.
 * - Endpoints are the sampler's breaks where f has a value on one side only, and the edges of the view where the domain
 *   ends exactly there: the edge is bisected to adjacent doubles, and is kept only when f approaches a finite value there
 *   (a pole at the edge of the domain, `ln(x)` at 0, is not an endpoint).
 *
 * Every coordinate carries the half-width that the residual and the bracket justify (`xError`, `yError`) and is printed
 * with only the digits that half-width allows (`honestText`). Rounding noise is measured, not assumed: f is evaluated at
 * seven points at each of a few spacings, from a few units in the last place up, and a quadratic is fitted; what the fits
 * leave over, four times, is the noise, and never less than sixteen rounding errors of the values themselves.
 *
 * Like the sampler, this is a generator that yields once per evaluation step, so a scheduler can slice and cancel it.
 */
export const POINTS = {
  /** Extrema listed per function; roots and intersections are limited by the sampler (`SAMPLING.maxRoots`). */
  maxExtrema: 32,
  /** Intersections are looked for between every pair of the first this many drawn functions (28 pairs). */
  pairFunctions: 8,
  /** Noise is never taken as less than this many rounding errors (2^-52) of the values near the point. */
  noiseEpsilons: SAMPLING.touchEpsilons,
  /** What a quadratic fit through seven nearby values leaves over, times this, is the rounding noise. */
  noiseFactor: 4,
  /** Samples on each side of a turn it must stand clear of the rounding against, at least one of them. */
  clearSamples: 4,
  /** Golden-section probes for one extremum: far more than adjacent doubles need. */
  goldenProbes: 96,
  /** Most significant digits printed for any coordinate: the last few of a double are where a noise estimate is least sure. */
  maxDigits: 12
} as const;

export type PointKind = 'root' | 'intersection' | 'maximum' | 'minimum' | 'endpoint';

/** One point found and checked. Plain data. */
export interface GraphPoint {
  /** Identity across recomputations: the functions, the kinds and the printed x. */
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
}

/**
 * What could not be listed, or is not a single point, said in words by the panel (`pointNoteText`). `ids` is one function,
 * or two for something about their intersections.
 */
export type PointNote =
  | { readonly kind: 'notDrawn'; readonly ids: readonly string[]; readonly failure: Failure | null }
  | { readonly kind: 'coarse'; readonly ids: readonly string[] }
  | { readonly kind: 'unresolved'; readonly ids: readonly string[]; readonly at: readonly number[] }
  | { readonly kind: 'zero'; readonly ids: readonly string[]; readonly from: number; readonly to: number }
  | { readonly kind: 'level'; readonly ids: readonly string[]; readonly extreme: 'maximum' | 'minimum'; readonly y: number; readonly from: number; readonly to: number }
  | { readonly kind: 'more'; readonly ids: readonly string[]; readonly what: 'roots' | 'extrema' | 'intersections' }
  | { readonly kind: 'rejected'; readonly ids: readonly string[]; readonly at: number }
  | { readonly kind: 'unfinished'; readonly ids: readonly string[] }
  | { readonly kind: 'pairsLimited'; readonly count: number };

export interface PointsResult {
  /** Every point, by x as printed, then kind, then function. */
  readonly points: readonly GraphPoint[];
  readonly notes: readonly PointNote[];
}

const EPS = Number.EPSILON;
const GOLDEN = (Math.sqrt(5) - 1) / 2;
const KIND_ORDER: readonly PointKind[] = ['root', 'intersection', 'maximum', 'minimum', 'endpoint'];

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
 * power of ten at or above `error`, so the true value is within one unit of that digit. Uses the legend's own formatting
 * (`formatNumber`: no trailing zeros, exponent form when plain digits would be unwieldy). A value smaller than that unit
 * is 0. Never more than `POINTS.maxDigits` digits.
 */
export function honestText(value: number, error: number): string {
  if (!Number.isFinite(value)) return formatNumber(value);
  const floor = ulp(value);
  const halfWidth = Number.isFinite(error) && error > floor ? error : floor;
  const place = Math.ceil(Math.log10(halfWidth));
  const unit = 10 ** place;
  const rounded = Math.round(value / unit) * unit;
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
}

interface Found {
  readonly points: GraphPoint[];
  readonly notes: PointNote[];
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

/**
 * Finds the points of every drawn function, and the intersections of every pair among the first `POINTS.pairFunctions`
 * drawn ones. `functions` are the compiled rows that can be evaluated; `entries` the plot job's outcome for the same view and
 * size (a function without a curve, or with one too coarse to read, has no points, and a note says why). The job's steps
 * are shared out as the plot job shares its own (ADR 0004 section 4, #349 amendment): each function and each pair is granted
 * the smaller of `LIMITS.plotFunctionSteps` and an equal share of what is left of `LIMITS.pointsJobSteps`.
 */
export function* pointsJob(functions: readonly PlottableFunction[], entries: readonly PlotEntry[], spec: SampleSpec): Generator<void, PointsResult> {
  const columns = clamp(Math.floor(spec.columns), 1, SAMPLING.maxColumns);
  const dx = (spec.view.xMax - spec.view.xMin) / columns;
  const scale = spec.height / (spec.view.yMax - spec.view.yMin);
  const context: Context = { spec, dx, rootBar: SAMPLING.rootResidualPx / scale };
  const byId = new Map(functions.map(fn => [fn.id, fn]));
  const notes: PointNote[] = [];
  const points: GraphPoint[] = [];
  const drawn: { fn: PlottableFunction; curve: Curve }[] = [];
  for (const entry of entries) {
    if (entry.reason === 'blank' || entry.reason === 'notFunction') continue;
    const fn = byId.get(entry.id);
    if (!entry.curve || !fn) { notes.push({ kind: 'notDrawn', ids: [entry.id], failure: entry.failure }); continue; }
    if (entry.curve.coarse) { notes.push({ kind: 'coarse', ids: [entry.id] }); continue; }
    drawn.push({ fn, curve: entry.curve });
  }
  const paired = drawn.slice(0, POINTS.pairFunctions);
  const pairs: [PlottableFunction, PlottableFunction][] = [];
  for (let first = 0; first < paired.length; first += 1) {
    for (let second = first + 1; second < paired.length; second += 1) pairs.push([paired[first]!.fn, paired[second]!.fn]);
  }
  if (drawn.length > POINTS.pairFunctions) notes.push({ kind: 'pairsLimited', count: POINTS.pairFunctions });

  let left = LIMITS.pointsJobSteps;
  let tasks = drawn.length + pairs.length;
  const grant = (): Budget => {
    const share = Math.min(LIMITS.plotFunctionSteps, Math.floor(left / Math.max(1, tasks)));
    tasks -= 1;
    return { remaining: share };
  };
  const spend = (budget: Budget, granted: number): void => { left -= granted - Math.max(0, budget.remaining); };

  for (const { fn, curve } of drawn) {
    const budget = grant();
    const granted = budget.remaining;
    const found: Found = { points: [], notes: [] };
    try {
      yield* functionPoints(fn, curve, context, budget, found);
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      found.notes.push({ kind: 'unfinished', ids: [fn.id] });
    }
    spend(budget, granted);
    points.push(...merge(found.points));
    notes.push(...found.notes);
  }
  for (const [f, g] of pairs) {
    const budget = grant();
    const granted = budget.remaining;
    const found: Found = { points: [], notes: [] };
    try {
      yield* intersections(f, g, context, budget, found);
    } catch (error) {
      if (!(error instanceof Exhausted)) throw error;
      found.notes.push({ kind: 'unfinished', ids: [f.id, g.id] });
    }
    spend(budget, granted);
    points.push(...found.points);
    notes.push(...found.notes);
  }
  const order = new Map(entries.map((entry, index) => [entry.id, index]));
  // By x as printed, so points the check cannot tell apart along x (a minimum at 0 and a root at 0) keep one order at every
  // width; then by kind and row.
  points.sort((a, b) => Number(a.xText) - Number(b.xText) || KIND_ORDER.indexOf(a.kinds[0]!) - KIND_ORDER.indexOf(b.kinds[0]!)
    || (order.get(a.ids[0]!) ?? 0) - (order.get(b.ids[0]!) ?? 0) || (order.get(a.ids[1] ?? '') ?? 0) - (order.get(b.ids[1] ?? '') ?? 0));
  return { points, notes };
}

/** A value of `fn` at `x`: the number, or undefined where it has none. Throws `Exhausted` when the task's steps run out. */
function* valueOf(fn: PlottableFunction, x: number, budget: Budget): Generator<void, number | undefined> {
  if (!Number.isFinite(x)) return undefined;
  const result = yield* fn.evaluate(x, budget);
  if (typeof result === 'number') return Number.isFinite(result) ? result : undefined;
  if (result.code === 'budgetExceeded') throw new Exhausted();
  return undefined;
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
}

/**
 * How far either side of `x` the values of `fn` stay within `2 * noise` of `centre`: steps outwards, doubling from the
 * context's smallest step, until each side stands clear or its reach is passed. A side where `fn` has no value is the edge of
 * its domain and stops there. `forbid` (for an extremum) makes a value beyond the noise on the wrong side of `centre` end the
 * search with `null`: something nearby is higher than a maximum, or lower than a minimum.
 */
function* bandAround(
  fn: PlottableFunction, x: number, centre: number, noise: number, reach: readonly [number, number], context: Context, budget: Budget, forbid = 0
): Generator<void, Band | null> {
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
        if (forbid !== 0 && Math.sign(offset) === forbid) return null;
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
  if (!band) return null;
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
  const known = (x: number, error: number): boolean => zeros.some(zero => Math.abs(zero.x - x) <= Math.max(zero.xError, error, context.dx / 2048));
  const { spec, dx } = context;
  for (const root of roots) {
    const zero = yield* checkZero(fn, root, context, budget);
    if (!zero) { found.notes.push({ kind: 'rejected', ids, at: root }); continue; }
    if (!known(zero.x, zero.xError)) zeros.push(zero);
    if (!(yield* crowded(fn, root, context, budget))) continue;
    const close = yield* sampleFunction(fn, {
      view: { xMin: root - dx / 8, xMax: root + dx / 8, yMin: spec.view.yMin, yMax: spec.view.yMax }, columns: CLOSE_COLUMNS, height: spec.height
    }, budget);
    if (close.failure?.code === 'budgetExceeded') throw new Exhausted();
    for (const other of close.roots) {
      if (other < spec.view.xMin || other > spec.view.xMax || known(other, 0)) continue;
      const checked = yield* checkZero(fn, other, context, budget);
      if (checked && !known(checked.x, checked.xError)) zeros.push(checked);
    }
  }
  return zeros.sort((a, b) => a.x - b.x);
}

/** The point record, with its texts and key. */
function pointOf(kinds: readonly PointKind[], ids: readonly string[], x: number, y: number, xError: number, yError: number, touch: boolean): GraphPoint {
  const xText = honestText(x, xError);
  const yText = honestText(y, yError);
  return { key: `${ids.join('|')}:${kinds.join('+')}:${xText}`, kinds, ids, x, y, xError, yError, xText, yText, touch };
}

function* functionPoints(fn: PlottableFunction, curve: Curve, context: Context, budget: Budget, found: Found): Generator<void> {
  if (curve.unresolved.length) found.notes.push({ kind: 'unresolved', ids: [fn.id], at: curve.unresolved });
  for (const [from, to] of curve.zeroSpans) found.notes.push({ kind: 'zero', ids: [fn.id], from, to });
  if (curve.rootsLimited) found.notes.push({ kind: 'more', ids: [fn.id], what: 'roots' });

  // Roots: the sampler's, each checked again, and the ones it joined with a neighbour found again.
  for (const zero of yield* checkedZeros(fn, curve.roots, [fn.id], context, budget, found)) {
    found.points.push(pointOf(['root'], [fn.id], zero.x, 0, zero.xError, 0, zero.touch));
  }

  // Extrema: a turn of the forward differences of the samples of one piece.
  let extrema = 0;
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
          if (extrema >= POINTS.maxExtrema) {
            found.notes.push({ kind: 'more', ids: [fn.id], what: 'extrema' });
            return yield* endpoints(fn, curve, context, budget, found);
          }
          const a = { x: px(previous), y: py(previous) }, b = { x: px(k + 1), y: py(k + 1) }, best = py(k);
          // A turn that only rounding makes (a constant evaluated with noise) is dropped before anything else: the turn must
          // stand clear of the rounding against a sample on each side, among the next few. Not only the nearest: samples
          // either side of a smooth turn can be a rounding error apart (x^2 sampled at -0.0493 and 0.0493).
          const sign = extreme === 'maximum' ? 1 : -1;
          const floor = POINTS.noiseEpsilons * EPS * Math.max(Math.abs(a.y), Math.abs(b.y), Math.abs(best));
          const depth = (from: number, towards: -1 | 1): number => {
            let deepest = 0;
            for (let j = from, seen = 0; j >= 0 && j < n && seen < POINTS.clearSamples; j += towards, seen += 1) deepest = Math.max(deepest, sign * (best - py(j)));
            return deepest;
          };
          if (depth(previous, -1) > floor && depth(k + 1, 1) > floor) {
            // Level when three or more samples are equal across more than a column; two equal samples are a turn between them.
            if (k - previous >= 3 && px(k) - px(previous + 1) > context.dx) {
              found.notes.push({ kind: 'level', ids: [fn.id], extreme, y: best, from: px(previous + 1), to: px(k) });
            } else {
              const point = yield* extremum(fn, extreme, a, b, context, budget);
              if (point) { found.points.push(point); extrema += 1; }
            }
          }
        }
      }
      previous = k;
    }
  }
  yield* endpoints(fn, curve, context, budget, found);
}

/**
 * One maximum or minimum inside the bracket `a`..`b` (two samples of the same piece around a turn), by golden-section search.
 * Kept only when it is a true local extremum: the value there must stand clear of the noise against the bracket's ends and
 * against its nearest neighbours on both sides, and nothing nearby may pass it.
 */
function* extremum(
  fn: PlottableFunction, extreme: 'maximum' | 'minimum', a: { x: number; y: number }, b: { x: number; y: number }, context: Context, budget: Budget
): Generator<void, GraphPoint | null> {
  const sign = extreme === 'maximum' ? 1 : -1;
  let lo = a.x, hi = b.x;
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
  const noise = yield* noiseAt(fn, top.x, context, budget);
  // Against the bracket's ends: a turn of the samples must be a turn of the function.
  if (sign * (top.y - a.y) <= 2 * noise || sign * (top.y - b.y) <= 2 * noise) return null;
  // Against its neighbours, nearest first: both sides must fall clear of the noise inside the bracket, and nothing may pass it.
  const band = yield* bandAround(fn, top.x, top.y, noise, [top.x - a.x, b.x - top.x], context, budget, sign);
  if (!band || (band.left !== undefined && band.leftSign === 0) || (band.right !== undefined && band.rightSign === 0)) return null;
  // A side that has not cleared before the bracket's end is cleared by that end (checked above): the half-width is then that far.
  const xError = Math.max(band.left ?? top.x - a.x, band.right ?? b.x - top.x, ulp(top.x));
  return pointOf([extreme], [fn.id], top.x, top.y, xError, 2 * noise, false);
}

/**
 * The ends of the domain inside the view: each break with a value on one side only, and each edge of the view where the
 * domain ends exactly there. The edge is bisected to adjacent doubles; it is an endpoint only if f approaches a finite value
 * there, which the values at a column's 2^-8, 2^-16, 2^-24 and 2^-32 from it show by settling (each step at most half the
 * one before). A pole at the edge (`ln(x)` at 0) keeps stepping and is not an endpoint.
 */
function* endpoints(fn: PlottableFunction, curve: Curve, context: Context, budget: Budget, found: Found): Generator<void> {
  const { view } = context.spec;
  const { dx } = context;
  const seen: number[] = [];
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
    const direction = Math.sign(defined - undefinedAt);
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
    found.points.push(pointOf(['endpoint'], [fn.id], inside, y, xError, yError, false));
  }
}

/** The intersections of f and g: the roots of f - g, sampled over the same view and checked like any root. */
function* intersections(f: PlottableFunction, g: PlottableFunction, context: Context, budget: Budget, found: Found): Generator<void> {
  const h = difference(f, g);
  const ids = [f.id, g.id];
  const curve = yield* sampleFunction(h, context.spec, budget);
  if (curve.failure) { found.notes.push({ kind: 'unfinished', ids }); return; }
  if (curve.coarse) { found.notes.push({ kind: 'coarse', ids }); return; }
  if (curve.unresolved.length) found.notes.push({ kind: 'unresolved', ids, at: curve.unresolved });
  for (const [from, to] of curve.zeroSpans) found.notes.push({ kind: 'zero', ids, from, to });
  if (curve.rootsLimited) found.notes.push({ kind: 'more', ids, what: 'intersections' });
  for (const zero of yield* checkedZeros(h, curve.roots, ids, context, budget, found)) {
    const y = yield* valueOf(f, zero.x, budget);
    const other = yield* valueOf(g, zero.x, budget);
    if (y === undefined || other === undefined) { found.notes.push({ kind: 'rejected', ids, at: zero.x }); continue; }
    // y is f there; how far f moves across the half-width of x, and how far f and g are apart, bound what it is known to.
    const sides = [yield* valueOf(f, zero.x - zero.xError, budget), yield* valueOf(f, zero.x + zero.xError, budget)];
    const spread = Math.max(0, ...sides.map(value => (value === undefined ? 0 : Math.abs(value - y))));
    const noise = yield* noiseAt(f, zero.x, context, budget);
    found.points.push(pointOf(['intersection'], ids, zero.x, y, zero.xError, spread + Math.abs(y - other) + 2 * noise, zero.touch));
  }
}

/**
 * Joins points of one function that are the same point found twice: a root that is also a minimum (x^2 at 0, abs(x - 1) at
 * 1) or an endpoint (sqrt(x) at 0). They are one point when each lies within the other's half-width (or a millionth of a
 * column, for two exact answers). The joined point keeps the larger half-width: both claims must hold.
 */
function merge(points: readonly GraphPoint[]): GraphPoint[] {
  const sorted = [...points].sort((a, b) => a.x - b.x);
  const out: GraphPoint[] = [];
  for (const point of sorted) {
    const last = out[out.length - 1];
    if (last && Math.abs(point.x - last.x) <= Math.max(point.xError, last.xError)
      && !point.kinds.some(kind => last.kinds.includes(kind))) {
      const kinds = [...last.kinds, ...point.kinds].sort((a, b) => KIND_ORDER.indexOf(a) - KIND_ORDER.indexOf(b));
      const exact = kinds[0] === last.kinds[0] ? last : point;
      out[out.length - 1] = pointOf(kinds, exact.ids, exact.x, exact.kinds.includes('root') ? 0 : exact.y,
        Math.max(point.xError, last.xError), Math.max(point.yError, last.yError, exact.kinds.includes('root') ? Math.abs(point.y - last.y) : 0),
        last.touch || point.touch);
      continue;
    }
    out.push(point);
  }
  return out;
}
