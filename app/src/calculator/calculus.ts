import { CalcFailure } from './errors';
import type { Span } from './types';

/**
 * Numerical derivatives and definite integrals (ADR 0004 sections 3 and 4, issue #359). The tolerance and
 * precision rules are written down in docs/calculator-numerics.md; this file is their implementation.
 *
 * Both operations are generators: every sample of the expression is a cooperative evaluator walk (so it
 * yields between steps and can be cancelled), and the arithmetic between two samples is a bounded constant
 * (a table of at most 10 entries per level, or a scan of at most `MAX_LEAVES` intervals).
 */

/** One evaluation of the expression at `x`. It throws a `CalcFailure` when the expression fails there. */
export type Sample = (x: number) => Generator<void, number>;

/** Failure codes that mean "the expression has no value at this point", as opposed to a different problem. */
const UNDEFINED_CODES: ReadonlySet<string> = new Set(['invalidDomain', 'divisionByZero', 'overflow']);

/**
 * Whether `error` says the expression is undefined at the sampled point. Every other failure (a trigonometric
 * argument that is too large, a name with an error, a step budget, a nested calculus failure) keeps its own code.
 */
export const isUndefinedSample = (error: unknown): error is CalcFailure =>
  error instanceof CalcFailure && UNDEFINED_CODES.has(error.code);

const EPSILON = Number.EPSILON;

// ---------------------------------------------------------------------------------------------------------------
// Derivatives: Ridders extrapolation, checked against one-sided estimates.
// ---------------------------------------------------------------------------------------------------------------

/** Relative tolerance of a derivative (ADR 0004). */
const DERIVATIVE_TOLERANCE = 1e-8;
/** Ridders' step ratio, and the number of levels of its table. */
const STEP_RATIO = 1.4;
const TABLE_LEVELS = 10;
/** The table stops when its best estimate gets this many times worse than before: roundoff has taken over. */
const ERROR_GROWTH = 2;
/** Each start step is `base * 8 ** power`: the usual scale and smaller first, then larger ones for large offsets. */
const START_POWERS = [0, -1, -2, -3, -4, -5, -6, 1, 2, 3, 4, 5] as const;
const START_RATIO = 8;
/** Levels of the one-sided check: steps `start / 2 ** level`. */
const ONE_SIDED_LEVELS = 5;
/** Two estimates, or a central and a one-sided one, closer than this (relative) agree. */
const AGREEMENT = 1e-6;

interface Estimate {
  readonly value: number;
  /** The table's own error estimate for `value`: how far it is from its neighbours, plus the rounding it lets in. */
  readonly error: number;
  /** The step of the level that produced `value`. */
  readonly step: number;
  /** The largest slope `|f(x +- h) - f(x)| / h` the samples showed: the size of f's change near x. */
  readonly slope: number;
  /** Rounding noise of one sample: epsilon times the largest |f| sampled. */
  readonly noise: number;
}

/**
 * The derivative of `fn` at `x`. Steps start at the scale of `x` (not at the tiny step that only suits
 * well-scaled functions) and shrink; estimates are chosen by the table's independent error measure, and the
 * table stops when that error grows. A result needs two consecutive start steps to agree, and then central
 * and one-sided estimates to agree, so cusps and jumps are reported rather than averaged away.
 */
export function* derivative(fn: Sample, x: number, span: Span): Generator<void, number> {
  const center = yield* fn(x);
  const base = Math.max(1, Math.abs(x));
  let previous: Estimate | null = null;
  let undefinedFailure: CalcFailure | null = null;
  let completed = 0;
  for (const power of START_POWERS) {
    let estimate: Estimate | null;
    try {
      estimate = yield* rideTable(fn, x, center, base * START_RATIO ** power);
    } catch (error) {
      // A step that reaches outside the function's domain says nothing about the derivative: try a smaller one.
      if (!isUndefinedSample(error)) throw error;
      undefinedFailure ??= error;
      continue;
    }
    completed += 1;
    if (!estimate || !isResolved(estimate) || !(yield* isNotJustFlat(fn, x, center, base, estimate))) continue;
    if (previous && Math.abs(estimate.value - previous.value) <= AGREEMENT * Math.max(reference(estimate), reference(previous))) {
      const best = estimate.error <= previous.error ? estimate : previous;
      return yield* confirmed(fn, x, center, best, span);
    }
    previous = estimate;
  }
  // Every step reached outside the domain: report that failure, as there is no derivative to speak of.
  if (undefinedFailure && completed === 0) throw undefinedFailure;
  throw new CalcFailure('notConverged', span, 'The derivative did not converge: the function may have a cusp, a jump or a singularity here.');
}

/** What an estimate's tolerance is measured against: the derivative itself or, near zero, f's change nearby. */
const reference = (estimate: Estimate): number => Math.max(Math.abs(estimate.value), estimate.slope);

/**
 * Whether an estimate meets the tolerance by its own error measure, which already counts the rounding noise
 * a step of that size lets in. A function that did not change on any sample has the derivative 0 exactly.
 */
function isResolved(estimate: Estimate): boolean {
  return reference(estimate) === 0 || estimate.error <= DERIVATIVE_TOLERANCE * reference(estimate);
}

/**
 * A function that looks constant near `x` is only believed to be constant if it is also unchanged much
 * further away: rounding alone makes `1e15 + sin(x)` look flat at every small step.
 */
function* isNotJustFlat(fn: Sample, x: number, center: number, base: number, estimate: Estimate): Generator<void, boolean> {
  if (reference(estimate) !== 0) return true;
  const far = base * START_RATIO ** START_POWERS[START_POWERS.length - 1]!;
  try {
    return (yield* fn(x + far)) === center && (yield* fn(x - far)) === center;
  } catch (error) {
    if (isUndefinedSample(error)) return false;
    throw error;
  }
}

/** One Ridders table (Numerical Recipes' `dfridr`) starting at step `start`; null when it found no estimate. */
function* rideTable(fn: Sample, x: number, center: number, start: number): Generator<void, Estimate | null> {
  const table: number[][] = [];
  let value = NaN;
  let error = Infinity;
  let bestStep = start;
  let slope = 0;
  let noise = EPSILON * Math.abs(center);
  let step = start;
  for (let level = 0; level < TABLE_LEVELS; level += 1) {
    if (level > 0) step /= STEP_RATIO;
    if (!Number.isFinite(x + step) || !Number.isFinite(x - step)) return null;
    const right = yield* fn(x + step);
    const left = yield* fn(x - step);
    noise = Math.max(noise, EPSILON * Math.abs(right), EPSILON * Math.abs(left));
    slope = Math.max(slope, Math.abs(right - center) / step, Math.abs(center - left) / step);
    // Entry `order` of a row removes the error terms of that order from the central difference of its level.
    const row = [(right - left) / (2 * step)];
    let factor = STEP_RATIO * STEP_RATIO;
    for (let order = 1; order <= level; order += 1) {
      const above = table[level - 1]!;
      const candidate = (row[order - 1]! * factor - above[order - 1]!) / (factor - 1);
      factor *= STEP_RATIO * STEP_RATIO;
      row.push(candidate);
      // The error of a candidate is how far it is from its two neighbours (which does not depend on the answer)
      // plus the rounding noise of samples this close together, which grows as the step shrinks.
      const spread = Math.max(Math.abs(candidate - row[order - 1]!), Math.abs(candidate - above[order - 1]!));
      const uncertainty = spread + 4 * noise / step;
      if (uncertainty <= error) {
        error = uncertainty;
        value = candidate;
        bestStep = step;
      }
    }
    table.push(row);
    if (level > 0 && Math.abs(row[level]! - table[level - 1]![level - 1]!) >= ERROR_GROWTH * error) break;
    yield;
  }
  return Number.isFinite(value) ? { value, error, step: bestStep, slope, noise } : null;
}

/**
 * The central estimate is only trusted when the slope from each side, extrapolated the same way, agrees with
 * it. A cusp or a jump gives two different one-sided slopes whatever the step; the steps here come from the
 * estimate itself, so the check is as coarse as the estimate (it still sees `1e9 + abs(x)`, whose two
 * sides differ by 2 at any step the rounding of 1e9 allows).
 */
function* confirmed(fn: Sample, x: number, center: number, best: Estimate, span: Span): Generator<void, number> {
  const bound = AGREEMENT * reference(best);
  for (const direction of [1, -1] as const) {
    const side = yield* oneSided(fn, x, center, direction, best.step);
    if (Math.abs(side.value - best.value) > bound + 8 * side.error + best.error) {
      throw new CalcFailure('notConverged', span, 'The derivative did not converge: the slopes on the two sides of this point disagree (a cusp or a jump).');
    }
  }
  // A result no larger than its own error is indistinguishable from zero.
  return Math.abs(best.value) <= best.error ? 0 : best.value;
}

/** A Romberg estimate of the one-sided slope at `x` from steps `start / 2 ** level`, and its error. */
function* oneSided(fn: Sample, x: number, center: number, direction: 1 | -1, start: number): Generator<void, { value: number; error: number }> {
  const table: number[][] = [];
  let noise = EPSILON * Math.abs(center);
  let smallest = start;
  for (let level = 0; level < ONE_SIDED_LEVELS; level += 1) {
    smallest = start / 2 ** level;
    const sample = yield* fn(x + direction * smallest);
    noise = Math.max(noise, EPSILON * Math.abs(sample));
    const row = [(sample - center) / (direction * smallest)];
    for (let order = 1; order <= level; order += 1) {
      const weight = 2 ** order;
      row.push((weight * row[order - 1]! - table[level - 1]![order - 1]!) / (weight - 1));
    }
    table.push(row);
    yield;
  }
  const last = ONE_SIDED_LEVELS - 1;
  const value = table[last]![last]!;
  const truncation = Math.abs(value - table[last - 1]![last - 1]!);
  return { value, error: truncation + 16 * noise / smallest };
}

// ---------------------------------------------------------------------------------------------------------------
// Integrals: adaptive Gauss-Kronrod (7, 15).
// ---------------------------------------------------------------------------------------------------------------

/**
 * The 15-point Kronrod nodes on [-1, 1] (QUADPACK's QK15 table, as in the Piessens et al. reference): the
 * node at index 7 is the centre, the others come in pairs +-node. Every second node is also a node of the
 * 7-point Gauss rule.
 */
const NODES = [
  0.991455371120812639206854697526329,
  0.949107912342758524526189684047851,
  0.864864423359769072789712788640926,
  0.741531185599394439863864773280788,
  0.586087235467691130294144838258730,
  0.405845151377397166906606412076961,
  0.207784955007898467600689403773245,
  0.000000000000000000000000000000000
] as const;

/** Kronrod weights of `NODES`. */
const KRONROD_WEIGHTS = [
  0.022935322010529224963732008058970,
  0.063092092629978553290700663189204,
  0.104790010322250183839876322541518,
  0.140653259715525918745189590510238,
  0.169004726639267902826583426598550,
  0.190350578064785409913256402421014,
  0.204432940075298892414161999234649,
  0.209482141084727828012999174891714
] as const;

/** Gauss weights at the nodes of `NODES` that belong to the 7-point rule; 0 where the node is Kronrod-only. */
const GAUSS_WEIGHTS = [
  0,
  0.129484966168869693270611432679082,
  0,
  0.279705391489276667901467771423780,
  0,
  0.381830050505118944950369775488975,
  0,
  0.417959183673469387755102040816327
] as const;

/** An integral is accepted when its estimated error is at most this fraction of the integral of |f|. */
const INTEGRAL_TOLERANCE = 1e-9;
/** The integral of |f| must be resolved to this fraction of itself: the guard against divergent integrals. */
const ABSOLUTE_TOLERANCE = 1e-2;
/** The error of a piece is never taken below this many units of the rounding error of its own estimate. */
const ROUNDOFF_UNITS = 50;
/** An endpoint value this many times the largest interior sample says the piece may be missing something. */
const ENDPOINT_RATIO = 2;
const MAX_LEAVES = 300;
const MAX_DEPTH = 50;

/** One interval of the subdivision, with the Gauss-Kronrod estimates of f and of |f| over it. */
interface Leaf {
  readonly lo: number;
  readonly hi: number;
  readonly depth: number;
  /** f at the endpoints; NaN where the expression is undefined there (an improper integral). */
  readonly fLo: number;
  readonly fHi: number;
  readonly integral: number;
  readonly absolute: number;
  readonly error: number;
  readonly absoluteError: number;
}

/**
 * The integral of `fn` from `a` to `b`. Intervals are bisected, worst first, until the summed error of the
 * integral is within `INTEGRAL_TOLERANCE` of the integral of |f| and the integral of |f| itself is resolved.
 */
export function* integrate(fn: Sample, a: number, b: number, span: Span): Generator<void, number> {
  if (a === b) return 0;
  const sign = a < b ? 1 : -1;
  const lo = Math.min(a, b);
  const hi = Math.max(a, b);
  const first = yield* evaluateLeaf(fn, lo, hi, 0, yield* endpointSample(fn, lo), yield* endpointSample(fn, hi), span);
  const leaves: Leaf[] = [first];
  for (;;) {
    let integral = 0;
    let absolute = 0;
    let error = 0;
    let absoluteError = 0;
    for (const leaf of leaves) {
      integral += leaf.integral;
      absolute += leaf.absolute;
      error += leaf.error;
      absoluteError += leaf.absoluteError;
    }
    if (!Number.isFinite(integral) || !Number.isFinite(absolute)) throw overflow(span);
    if (error <= INTEGRAL_TOLERANCE * absolute && absoluteError <= ABSOLUTE_TOLERANCE * absolute) {
      // A result no larger than the rounding error of the estimate is indistinguishable from zero.
      return sign * (Math.abs(integral) <= ROUNDOFF_UNITS * EPSILON * absolute ? 0 : integral);
    }
    if (leaves.length >= MAX_LEAVES) throw notConverged(span, 'it needed more than ' + MAX_LEAVES + ' intervals');
    const index = worst(leaves);
    const leaf = leaves[index]!;
    const middle = leaf.lo / 2 + leaf.hi / 2;
    if (leaf.depth >= MAX_DEPTH || !(leaf.lo < middle && middle < leaf.hi)) throw notConverged(span, 'the interval around a singular point cannot be made smaller');
    const fMiddle = yield* endpointSample(fn, middle);
    const left = yield* evaluateLeaf(fn, leaf.lo, middle, leaf.depth + 1, leaf.fLo, fMiddle, span);
    const right = yield* evaluateLeaf(fn, middle, leaf.hi, leaf.depth + 1, fMiddle, leaf.fHi, span);
    leaves.splice(index, 1, left, right);
    yield;
  }
}

/** The index of the interval that is furthest from its share of the tolerance. */
function worst(leaves: readonly Leaf[]): number {
  let result = 0;
  let largest = -1;
  for (let index = 0; index < leaves.length; index += 1) {
    const leaf = leaves[index]!;
    const badness = Math.max(leaf.error / INTEGRAL_TOLERANCE, leaf.absoluteError / ABSOLUTE_TOLERANCE);
    if (badness > largest) {
      largest = badness;
      result = index;
    }
  }
  return result;
}

/**
 * Applies the 7-point Gauss and 15-point Kronrod rules to [lo, hi]. The centre and half-width are computed
 * from the halves of the limits, so that limits near the largest double do not overflow; every weighted
 * term is formed before it is added, so that a sum is not the first thing to overflow.
 */
function* evaluateLeaf(
  fn: Sample, lo: number, hi: number, depth: number, fLo: number, fHi: number, span: Span
): Generator<void, Leaf> {
  const middle = lo / 2 + hi / 2;
  const half = hi / 2 - lo / 2;
  let kronrod = 0;
  let gauss = 0;
  let absoluteKronrod = 0;
  let absoluteGauss = 0;
  let peak = 0;
  for (let index = 0; index < NODES.length; index += 1) {
    const offset = half * NODES[index]!;
    const points = index === NODES.length - 1 ? [middle] : [middle - offset, middle + offset];
    for (const point of points) {
      // A coordinate is always inside the interval: rounding must not push a sample outside the limits.
      const value = yield* interiorSample(fn, Math.min(hi, Math.max(lo, point)), span);
      const kronrodTerm = half * KRONROD_WEIGHTS[index]!;
      const gaussTerm = half * GAUSS_WEIGHTS[index]!;
      kronrod += kronrodTerm * value;
      gauss += gaussTerm * value;
      absoluteKronrod += kronrodTerm * Math.abs(value);
      absoluteGauss += gaussTerm * Math.abs(value);
      peak = Math.max(peak, Math.abs(value));
    }
    yield;
  }
  if (![kronrod, gauss, absoluteKronrod, absoluteGauss].every(Number.isFinite)) throw overflow(span);
  const roundoff = ROUNDOFF_UNITS * EPSILON * absoluteKronrod;
  let error = Math.max(Math.abs(kronrod - gauss), roundoff);
  const absoluteError = Math.max(Math.abs(absoluteKronrod - absoluteGauss), roundoff);
  // The rules never look at the endpoints. An endpoint value far above everything sampled inside means the
  // interval may hold something the samples missed (a spike at its end), so it is not yet trustworthy.
  const endpoint = Math.max(Math.abs(fLo) || 0, Math.abs(fHi) || 0);
  if (endpoint > ENDPOINT_RATIO * peak) error = Math.max(error, (endpoint - peak) * half);
  return { lo, hi, depth, fLo, fHi, integral: kronrod, absolute: absoluteKronrod, error, absoluteError };
}

/** A sample strictly inside the interval: an undefined value there means the integrand is undefined in it. */
function* interiorSample(fn: Sample, x: number, span: Span): Generator<void, number> {
  try {
    const value = yield* fn(x);
    if (Number.isFinite(value)) return value;
  } catch (error) {
    if (!isUndefinedSample(error)) throw error;
  }
  throw new CalcFailure('undefinedInInterval', span, 'The integrand is undefined in this interval.');
}

/**
 * A sample at an interval's end. The integral may be improper there (`ln(x)` from 0), so a point where the
 * expression is undefined gives NaN, which is ignored; other failures still end the calculation.
 */
function* endpointSample(fn: Sample, x: number): Generator<void, number> {
  try {
    const value = yield* fn(x);
    return Number.isFinite(value) ? value : NaN;
  } catch (error) {
    if (isUndefinedSample(error)) return NaN;
    throw error;
  }
}

const overflow = (span: Span): CalcFailure => new CalcFailure('overflow', span, 'The result is too large to represent.');

const notConverged = (span: Span, reason: string): CalcFailure =>
  new CalcFailure('notConverged', span, `The integral did not converge: ${reason}.`);
