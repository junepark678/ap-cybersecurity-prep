import { CalcFailure } from './errors';
import type { Span } from './types';

/**
 * Numerical derivatives and definite integrals (ADR 0004 sections 3 and 4, issue #359). The reliability
 * contract, tolerances and limitations are written down in docs/app/calculator-numerics.md; this file is their
 * implementation. Nothing here is symbolic and nothing depends on the shape of the expression: the expression is a
 * black box that is sampled.
 *
 * Both operations are generators: every sample of the expression is a cooperative evaluator walk (so it
 * yields between steps and can be cancelled), and the arithmetic between two samples is a bounded constant
 * (five rows of a small table, or one Gauss-Kronrod rule and a scan of at most 300 leaves).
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
// Binary64 helpers: exact powers of two, so that scaling never rounds.
// ---------------------------------------------------------------------------------------------------------------

const bits = new DataView(new ArrayBuffer(8));

/** floor(log2(|value|)) of a finite, non-zero number, subnormals included. */
function exponentOf(value: number): number {
  bits.setFloat64(0, Math.abs(value));
  const field = (bits.getUint32(0) >>> 20) & 0x7ff;
  if (field !== 0) return field - 1023;
  // Subnormal: the exponent of value * 2^54 less 54.
  bits.setFloat64(0, Math.abs(value) * 2 ** 54);
  return ((bits.getUint32(0) >>> 20) & 0x7ff) - 1023 - 54;
}

/** 2 ** exponent, exactly, for an exponent in the normal range [-1022, 1023]. */
function pow2(exponent: number): number {
  bits.setUint32(0, (exponent + 1023) << 20);
  bits.setUint32(4, 0);
  return bits.getFloat64(0);
}

/** value * 2 ** exponent for any integer exponent, without an overflowing or underflowing power on the way. */
function scalb(value: number, exponent: number): number {
  if (value === 0 || !Number.isFinite(value)) return value;
  let result = value;
  let rest = exponent;
  while (rest > 1000) {
    result *= pow2(1000);
    rest -= 1000;
    if (!Number.isFinite(result)) return result;
  }
  while (rest < -1000) {
    result *= pow2(-1000);
    rest += 1000;
    if (result === 0) return result;
  }
  return result * pow2(rest);
}

/** The position of a finite double in the ordering of all doubles (+0 and -0 are the same position). */
function ordinal(value: number): bigint {
  bits.setFloat64(0, value);
  const raw = bits.getBigInt64(0);
  return raw >= 0n ? raw : -(raw & 0x7fffffffffffffffn);
}

/** The double at ordering position `position`. */
function fromOrdinal(position: bigint): number {
  bits.setBigInt64(0, position >= 0n ? position : BigInt.asIntN(64, -position | 0x8000000000000000n));
  return bits.getFloat64(0);
}

// ---------------------------------------------------------------------------------------------------------------
// Derivatives: Richardson extrapolation on a dyadic ladder of shrinking steps.
// ---------------------------------------------------------------------------------------------------------------

/** Relative tolerance of a derivative (ADR 0004). */
const DERIVATIVE_TOLERANCE = 1e-8;
/** The same for a curve that is drawn. */
const DRAWN_TOLERANCE = 1e-7;
/** For a slope that an integral asks for: an error that is this part of the steepest slope near by is as good. */
const INSIDE_TOLERANCE = 1e-10;
/** What is still good enough for a curve, once closer steps no longer make it better: the samples have a noise of their own. */
const DRAWN_ENOUGH = 1e-4;
/** Each one-sided estimate must itself converge, and agree with the central one, to this fraction of the local slope scale. */
const SIDE_TOLERANCE = 1e-6;
/** A derivative that is zero is certified when its error is below this (absolute) and no larger than the estimate. */
const ZERO_ERROR = 1e-10;
/** A completely flat stencil is believed only when rounding of the samples could hide no slope above this. */
const FLAT_RESOLUTION = 1e-8;
/** Rows of the ladder: steps S/16, S/32 ... S * 2^-31, S the power of two at or below max(1, |x|). */
const LADDER_ROWS = 28;
const FIRST_SHIFT = 4;
/** Rows needed for a fourth-order estimate (columns 1 to 4 of the extrapolation table). */
const WINDOW = 5;
/** The independent local pair that guards apparent flatness: S * epsilon^(1/3), where truncation and rounding balance. */
const PILOT_FACTOR = EPSILON ** (1 / 3);

/** One row of the three extrapolation tables: entry j has had j extrapolations applied. */
interface Row { readonly central: number[]; readonly right: number[]; readonly left: number[] }

/**
 * The derivative of `fn` at `x`. The steps only shrink, from S/16 by halving, so a step never reaches across a gap
 * in the domain and a value is never carried over from a remote step. The central difference and each one-sided
 * difference are extrapolated separately (exact ratios 4^j centrally, 2^j on each side, four columns); a row
 * counts only when the central estimate meets the tolerance by its own error estimate and both one-sided
 * estimates converge on their own and agree with it. Two adjacent rows must agree, so a cusp, a corner or a jump
 * (whose side slopes differ, or diverge) fails with `notConverged`, as does rounding that hides the derivative.
 *
 * `part` is there for a slope that is a part of something larger (#720), an integral or a curve: the tolerance is also met by
 * an error that is a small part of the `steepest` slope known or seen. Beside a zero of the derivative its own size says nothing,
 * and the integral would have no value, the curve a hole. For a curve `column` is about the width of one: the ladder begins
 * there. The derivative of a derivative or of an integral has samples that are only nearly right: there the best estimate
 * is taken when the next is no better.
 */
export function* derivative(fn: Sample, x: number, span: Span, part?: { readonly column: number | undefined; readonly steepest: number }): Generator<void, number> {
  const drawn = part?.column;
  const center = yield* fn(x);
  const whole = 2 ** exponentOf(Math.max(1, Math.abs(x)));
  const base = drawn === undefined ? whole : Math.min(whole, Math.max(32 * drawn, whole / 64));
  let firstMiss: CalcFailure | null = null;
  // The curve of an integral ends where the integral does, and its slope is drawn up to there.
  const missed = (error: unknown): error is CalcFailure => isUndefinedSample(error)
    || (drawn !== undefined && error instanceof CalcFailure && (error.code === 'undefinedInInterval' || error.code === 'notConverged'));

  // The pilot pair: a local pair that is independent of the ladder, so that a function which is flat only because
  // everything near x has rounded alike cannot pass for a constant.
  let pilotFlat = false;
  const pilotStep = base * PILOT_FACTOR;
  try {
    pilotFlat = (yield* fn(x + pilotStep)) === center && (yield* fn(x - pilotStep)) === center;
  } catch (error) {
    if (!missed(error)) throw error;
    firstMiss ??= error;
  }

  // Samples are scaled by a power of two when f is far from 1, so that slopes neither overflow nor underflow.
  const peak = Math.abs(center);
  const scaleExponent = peak > 2 ** 500 || (peak > 0 && peak < 2 ** -500) ? -exponentOf(peak) : 0;
  const scale = scalb(1, scaleExponent);
  const scaled = (value: number): number => scalb(value, scaleExponent);
  const center0 = scaled(center);
  // The absolute spacing of binary64 near zero, in the scaled units: ordinates below ~1e-308 have fewer than 53 bits.
  const spacing = scalb(Number.MIN_VALUE, scaleExponent);
  const isSubnormal = (value: number): boolean => value !== 0 && Math.abs(value) < 2 ** -1022;

  let previous: Row | null = null;
  let run = 0; // rows in the current unbroken run
  let equalRun = 0; // rows in the run whose two samples both equal f(x)
  let subnormalRun = false; // a sample of the run is a subnormal number: its slope is resolved to far fewer bits
  let flatWindows = 0;
  let candidate: { readonly value: number; readonly zero: boolean } | null = null;
  let anyRow = false;
  let sidesDisagree = false;
  let steepest = part?.steepest ?? 0;
  /** For a curve: the last estimate that is good enough, and whether one before it agreed. */
  let enough: { readonly value: number; readonly error: number; readonly sure: boolean } | null = null;
  const tolerance = (value: number): number =>
    (drawn !== undefined ? DRAWN_TOLERANCE * Math.max(Math.abs(value), steepest) : Math.max(DERIVATIVE_TOLERANCE * Math.abs(value), INSIDE_TOLERANCE * steepest));

  for (let index = 0; index < LADDER_ROWS; index += 1) {
    const step = base * 2 ** -(FIRST_SHIFT + index);
    const plus = x + step;
    const minus = x - step;
    // The ladder stops where the point would collapse onto x (or leave the finite doubles).
    if (!(plus > x && minus < x && Number.isFinite(plus) && Number.isFinite(minus))) break;
    let right: number;
    let left: number;
    try {
      right = yield* fn(plus);
      left = yield* fn(minus);
    } catch (error) {
      if (!missed(error)) throw error;
      firstMiss ??= error;
      // A miss discards the row and the history: nothing is bridged across the gap.
      previous = null; run = 0; equalRun = 0; flatWindows = 0; candidate = null; subnormalRun = false;
      continue;
    }
    anyRow = true;
    const stepRight = plus - x; // the steps really taken (x + step is rounded)
    const stepLeft = x - minus;
    const rightScaled = scaled(right);
    const leftScaled = scaled(left);
    const row: Row = {
      central: [(rightScaled - leftScaled) / (stepRight + stepLeft)],
      right: [(rightScaled - center0) / stepRight],
      left: [(center0 - leftScaled) / stepLeft]
    };
    if (part && run === 0) steepest = Math.max(steepest, Math.abs(row.right[0]!), Math.abs(row.left[0]!));
    for (let order = 1; order <= Math.min(run, WINDOW - 1); order += 1) {
      const centralRatio = 4 ** order - 1;
      const sideRatio = 2 ** order - 1;
      const finer = row.central[order - 1]!;
      row.central.push(finer + (finer - previous!.central[order - 1]!) / centralRatio);
      row.right.push(row.right[order - 1]! + (row.right[order - 1]! - previous!.right[order - 1]!) / sideRatio);
      row.left.push(row.left[order - 1]! + (row.left[order - 1]! - previous!.left[order - 1]!) / sideRatio);
    }
    const finite = row.central.every(Number.isFinite) && row.right.every(Number.isFinite) && row.left.every(Number.isFinite);
    if (!finite) {
      previous = null; run = 0; equalRun = 0; flatWindows = 0; candidate = null; subnormalRun = false;
      continue;
    }
    if (isSubnormal(right) || isSubnormal(left) || isSubnormal(center)) subnormalRun = true;
    const equal = right === center && left === center;
    // A flat stencil is believed only if the whole unbroken run was flat: variation seen on a coarser row is not forgotten.
    equalRun = equal && equalRun === run ? equalRun + 1 : 0;
    const window = run >= WINDOW - 1;
    const prior = previous;
    previous = row;
    run += 1;
    if (!window) continue;

    // Rounding of the samples, as slope: the smallest slope that the last bit of f could hide at this step.
    const noise = 4 * Math.max(EPSILON * Math.max(Math.abs(rightScaled), Math.abs(leftScaled), Math.abs(center0)), spacing) / ((stepRight + stepLeft) / 2);

    // A stencil in which every sample, the pilot pair included, equals f(x) is constant only if the rounding
    // of those samples is too fine to hide a slope: that has to hold on two windows in a row.
    if (equalRun >= WINDOW) {
      if (pilotFlat && !subnormalRun && noise <= FLAT_RESOLUTION * scale) {
        flatWindows += 1;
        if (flatWindows >= 2) return 0;
      } else flatWindows = 0;
      candidate = null;
      continue;
    }
    flatWindows = 0;

    const order = WINDOW - 1;
    // The error of an estimate: its distance to the two estimates of the previous column that it was built from.
    const spread = (table: 'central' | 'right' | 'left'): number =>
      Math.max(Math.abs(row[table][order]! - row[table][order - 1]!), Math.abs(row[table][order]! - prior![table][order - 1]!));
    const value = row.central[order]!;
    const size = Math.max(Math.abs(value), steepest);
    const centralError = spread('central') + noise;
    const rightValue = row.right[order]!;
    const leftValue = row.left[order]!;
    const rightError = spread('right') + 4 * noise;
    const leftError = spread('left') + 4 * noise;
    const slopeScale = Math.max(Math.abs(value), Math.abs(row.right[0]!), Math.abs(row.left[0]!));
    const bound = SIDE_TOLERANCE * slopeScale;
    const rightResolved = rightError <= bound && Math.abs(rightValue - value) <= bound;
    const leftResolved = leftError <= bound && Math.abs(leftValue - value) <= bound;
    // The extrapolated sides must also agree with each other, by their own (extrapolated) size and error: strong
    // smooth curvature inflates the raw slopes that `bound` is measured in, and must not hide a corner.
    const sideGap = Math.abs(rightValue - leftValue);
    // Only rounding is allowed here, not the truncation spread: a large spread would let two sides that have both
    // extrapolated to different values (9 and 11) pass as one.
    const sideAllowance = SIDE_TOLERANCE * Math.max(size, Math.abs(rightValue), Math.abs(leftValue)) + 8 * noise;
    const sidesAgree = sideGap <= sideAllowance;
    if (rightError <= bound && leftError <= bound && (sideGap > bound || !sidesAgree)) sidesDisagree = true;

    let current: { readonly value: number; readonly zero: boolean } | null = null;
    if (rightResolved && leftResolved && sidesAgree) {
      // A zero is certified only from ordinates that have their full precision: below ~1e-308 they have not.
      if (Math.abs(value) <= centralError && centralError <= ZERO_ERROR * scale) current = subnormalRun ? null : { value: 0, zero: true };
      else if (centralError <= tolerance(value)) current = { value, zero: false };
    }
    if (current && candidate && (agree(candidate, current) || (part && Math.abs(current.value - candidate.value) <= tolerance(value)))) {
      if (current.zero) return 0;
      const result = scalb(current.value, -scaleExponent);
      // The extrapolation is finite in the scaled units; converting back can still overflow.
      if (!Number.isFinite(result)) throw new CalcFailure('overflow', span, 'too large');
      // ... or underflow: a slope that rounds onto the sparse subnormals has lost more than the tolerance in that
      // conversion alone, however accurate the working-scale estimate was.
      if (Math.abs(scalb(result, scaleExponent) - current.value) > DERIVATIVE_TOLERANCE * Math.abs(current.value)) {
        throw new CalcFailure('notConverged', span, 'too small');
      }
      return result;
    }
    candidate = current;
    if (drawn === undefined) continue;
    const error = Math.max(centralError, rightError / 4, leftError / 4, sideGap / 4);
    if (error <= DRAWN_ENOUGH * size) {
      if (enough?.sure && error >= enough.error) break;
      const sure: boolean = enough !== null && Math.abs(value - enough.value) <= DRAWN_ENOUGH * size;
      enough = { value, error, sure };
    } else if (enough?.sure) break;
    else enough = null;
  }
  if (enough?.sure) return scalb(enough.value, -scaleExponent);
  if (!anyRow && firstMiss) throw firstMiss;
  throw new CalcFailure('notConverged', span, sidesDisagree
    ? 'sides disagree'
    : 'not converged');
}

/** Two adjacent qualifying rows agree when both are certified zeros, or both are non-zero and within the tolerance. */
const agree = (a: { readonly value: number; readonly zero: boolean }, b: { readonly value: number; readonly zero: boolean }): boolean =>
  a.zero || b.zero ? a.zero && b.zero : Math.abs(a.value - b.value) <= DERIVATIVE_TOLERANCE * Math.max(Math.abs(a.value), Math.abs(b.value));

// ---------------------------------------------------------------------------------------------------------------
// Integrals: adaptive Gauss-Kronrod (7, 15) on a smoothstep change of variables.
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

/** Convergence: the summed error must be at most this fraction of min(A, max(1, |I|)), and the diagnostic's of its own mass. */
const INTEGRAL_TOLERANCE = 1e-9;
/** The error of a leaf is never taken below this many units of the rounding error of its own estimate (QUADPACK). */
const ROUNDOFF_UNITS = 50;
/** The summed error is allowed this many units: twice the floor of the leaves, which adds exactly that. */
const TOTAL_ROUNDOFF_UNITS = 100;
const MAX_LEAVES = 300;
const MAX_DEPTH = 50;
/** A leaf that spans no more than this many adjacent doubles is scanned point by point before it is given up. */
const TERMINAL_SCAN = 128;

const NODE_COUNT = NODES.length;
const CENTRE = NODE_COUNT - 1;

/** The panel between two neighbouring limits (the outer limits and the safe midpoint), with its width as m * 2^e. */
interface Panel {
  readonly lo: number;
  readonly hi: number;
  readonly width: number;
  /** width = mantissa * 2 ** exponent with 1 <= mantissa < 2: lets leaf arithmetic stay in range for any width. */
  readonly mantissa: number;
  readonly exponent: number;
}

/** What one leaf contributes for one integrand, in units of 2 ** leaf.exponent. */
interface Channel {
  readonly integral: number;
  readonly absolute: number;
  readonly error: number;
}

/**
 * One piece of a panel in the parameter s of the smoothstep map x = lo + width * s^2 (3 - 2 s), s in [0, 1].
 * A panel starts as one `whole` leaf, whose nodes are placed symmetrically; its halves are `near-lo` leaves
 * (s counted from lo) and `near-hi` leaves (s counted from hi, so that x = hi - width * S(s)), each holding
 * s in [first, last] within [0, 1/2]. Bisection is always in s, on the same map, and always measured from the
 * nearer end of the panel: nothing is ever computed as a difference of two numbers near 1.
 */
interface Leaf {
  readonly panel: Panel;
  readonly kind: 'whole' | 'near-lo' | 'near-hi';
  readonly first: number;
  readonly last: number;
  readonly depth: number;
  /** Everything below is in units of 2 ** exponent (the sample scale plus the width scale of the panel). */
  readonly exponent: number;
  /** The power of two the ordinates were divided by (exponent less the panel's width exponent). */
  readonly sampleExponent: number;
  /** The Kronrod abscissae in ascending order and the integrand there (raw), kept for the edge guard. */
  readonly xs: readonly number[];
  readonly fs: readonly number[];
  /** The integrand itself, and (the diagnostic) the integrand less its value at the safe midpoint. */
  main: Channel;
  diagnostic: Channel;
  /** Whether the edge guard has looked at this leaf's interior edges (it looks once). */
  guarded: boolean;
}

/** The smoothstep S(s) = s^2 (3 - 2 s). */
const smoothstep = (s: number): number => s * s * (3 - 2 * s);

/**
 * The integral of `fn` from `a` to `b` (an ordinary integral, or an improper one whose limits at an end are
 * convergent). The interval is split at a safe midpoint, each half is mapped by the smoothstep and bisected, worst
 * leaf first, until the summed error estimates of both the integrand and the same integrand less its value at the
 * midpoint (a diagnostic that a constant offset cannot mask) are within tolerance. The outer limits are never
 * sampled: an isolated value at a limit has no measure, and a limit where the integrand is undefined needs no
 * special case. Nothing returns a partial sum.
 */
export function* integrate(fn: Sample, a: number, b: number, span: Span): Generator<void, number> {
  if (a === b) return 0;
  const sign = a < b ? 1 : -1;
  const lo = Math.min(a, b);
  const hi = Math.max(a, b);
  const middle = (lo < 0) !== (hi < 0) ? lo / 2 + hi / 2 : lo + (hi - lo) / 2;
  if (!(lo < middle && middle < hi)) throw illConditioned(span, 'the interval has no resolvable interior');
  const centre = yield* interiorSample(fn, middle, span);
  const context: Context = { fn, lo, hi, centre, span };
  const leaves: Leaf[] = [];
  for (const panel of [makePanel(lo, middle), makePanel(middle, hi)]) {
    leaves.push(yield* evaluateLeaf(context, panel, 'whole', 0, 1, 0));
  }
  for (;;) {
    const total = totals(leaves);
    const mainTarget = Math.max(
      TOTAL_ROUNDOFF_UNITS * EPSILON * total.absolute,
      INTEGRAL_TOLERANCE * Math.min(total.absolute, Math.max(scalb(1, -total.exponent), Math.abs(total.integral)))
    );
    // What rounding leaves of the ordinates is left in their differences too: cos(x^2) from 0 to 0.01 is 1 to within 5e-9 (#720).
    const diagnosticTarget = Math.max(TOTAL_ROUNDOFF_UNITS * EPSILON * total.absolute, INTEGRAL_TOLERANCE * total.diagnosticAbsolute);
    const mainExcess = excess(total.error, mainTarget);
    const diagnosticExcess = excess(total.diagnosticError, diagnosticTarget);
    if (mainExcess <= 1 && diagnosticExcess <= 1) {
      // The nodes of a leaf stop short of its ends, so a jump in that gap is invisible to both rules. Before the
      // result is accepted, every leaf is checked once at its interior edges; a suspicious difference there adds
      // the area it could hide to the leaf's error, and the ordinary worst-first refinement resumes.
      let raised = false;
      for (const leaf of leaves) if (!leaf.guarded && (yield* guardEdges(context, leaf))) raised = true;
      if (raised) continue;
      // A result no larger than the rounding error of the estimate is indistinguishable from zero.
      const snapped = Math.abs(total.integral) <= ROUNDOFF_UNITS * EPSILON * total.absolute ? 0 : total.integral;
      const result = scalb(snapped, total.exponent);
      if (!Number.isFinite(result)) throw new CalcFailure('overflow', span, 'too large');
      // Converting back from the working scale must not itself cost accuracy: a result that rounds onto the sparse
      // subnormal numbers (or onto zero) has lost more than the tolerance in that conversion alone.
      if (snapped !== 0 && Math.abs(scalb(result, -total.exponent) - snapped) > INTEGRAL_TOLERANCE * Math.abs(snapped)) {
        throw illConditioned(span, 'the result is too small to be represented to the required accuracy');
      }
      return sign * result;
    }
    const channel = diagnosticExcess > mainExcess ? 'diagnostic' : 'main';
    const index = worst(leaves, channel, total.exponent);
    const leaf = leaves[index]!;
    // A leaf that has run out of representable numbers is scanned point by point: a pole that sits exactly on a
    // double is then found and reported as undefined, not as a failure to converge.
    const [low, high] = leafRange(leaf);
    if (ordinal(high) - ordinal(low) <= BigInt(TERMINAL_SCAN)) yield* terminalScan(context, low, high);
    if (leaves.length >= MAX_LEAVES) throw notConverged(span, `too many intervals`);
    if (leaf.depth >= MAX_DEPTH) throw notConverged(span, `near ${low}`);
    const children = leaf.kind === 'whole'
      ? [bisectWhole(context, leaf, 'near-lo'), bisectWhole(context, leaf, 'near-hi')]
      : [bisectPart(context, leaf, false), bisectPart(context, leaf, true)];
    const [first, second] = [yield* children[0]!, yield* children[1]!];
    leaves.splice(index, 1, first, second);
    yield;
  }
}

/** The two ways agree in every digit that is shown, and one more. */
const SAME_INTEGRAL = 1e-11;

/** What is left of an integrand where numbers end, as a part of the integral, is this small: beyond, it counts as 0. */
const LEFT_OVER = 1e-20;
/** As far from the finite bound as this, differences are lost to rounding. */
const BESIDE = 1e-12;

/**
 * The integral of `fn` with one bound or both at ∞ (#720): from the finite one on, with x = a + ((1 - t) / t)^p for t from 0 to 1,
 * once with p = 1 and once with p = 3. What the first way does not see of a tail or a peak the second sees elsewhere, so a
 * value is given only where both have one and it is the same. A tail that goes down as slowly as 1/x never has one.
 * `e^x` in `x / e^x` is too large far out, and `cos(x)` has no digits: such an integrand is 0 from there on if it is next to
 * nothing before.
 */
export function* integrateToInfinity(fn: Sample, a: number, b: number, span: Span): Generator<void, number> {
  if (a === b) throw notConverged(span, 'no interval');
  if (a > b) return -(yield* integrateToInfinity(fn, b, a, span));
  if (!Number.isFinite(a) && !Number.isFinite(b)) return (yield* integrateToInfinity(fn, a, 0, span)) + (yield* integrateToInfinity(fn, 0, b, span));
  const [from, side] = Number.isFinite(a) ? [a, 1] : [b, -1];
  let reach = Infinity;
  let left = 0;
  /** The integrand `far` from the finite bound, or null where numbers have ended. */
  const height = function* (far: number): Generator<void, number | null> {
    try {
      return yield* fn(from + side * far);
    } catch (error) {
      if (error instanceof CalcFailure && (error.code === 'overflow' || error.code === 'illConditioned')) return null;
      // `e^x - 1` is 0 right beside 0. One place there weighs nothing: whether the integrand has an end, those around it say.
      if (error instanceof CalcFailure && error.code === 'divisionByZero' && far < BESIDE) return 0;
      throw error;
    }
  };
  /** Finds how far the integrand goes, once it has no value at `far`: to within a hundredth. */
  const findReach = function* (far: number): Generator<void> {
    let [near, step] = [far / 2, far / 4];
    while (near > 1e-3 && (yield* height(near)) === null) [near, step] = [near / 2, near / 4];
    for (; step > near / 100; step /= 2) if ((yield* height(near + step)) !== null) near += step;
    reach = near;
    for (const part of [1, 0.99, 0.97]) left = Math.max(left, Math.abs((yield* height(near * part)) ?? Infinity) * near);
  };
  const along = (p: number): Sample => function* (t) {
    const s = (1 - t) / t;
    const far = s ** p;
    if (far > reach) return 0;
    const value = yield* height(far);
    if (value !== null) {
      const weighed = value * p * s ** (p - 1) / t / t;
      if (Number.isFinite(weighed)) return weighed;
    } else if (reach === Infinity) {
      yield* findReach(far);
      return 0;
    }
    throw notConverged(span, 'too far out');
  };
  const first = yield* integrate(along(1), 0, 1, span);
  const second = yield* integrate(along(3), 0, 1, span);
  // Nothing at all is what a peak far out looks like to both.
  if (!(Math.abs(first - second) <= SAME_INTEGRAL * Math.abs(first)) || first === 0) throw notConverged(span, 'two ways differ');
  if (!(left <= LEFT_OVER * Math.abs(first))) throw notConverged(span, 'too far out');
  return first;
}

interface Context {
  readonly fn: Sample;
  readonly lo: number;
  readonly hi: number;
  /** The integrand at the safe midpoint, the reference of the diagnostic. */
  readonly centre: number;
  readonly span: Span;
}

function makePanel(lo: number, hi: number): Panel {
  const width = hi - lo;
  const exponent = width === 0 ? 0 : exponentOf(width);
  return { lo, hi, width, mantissa: scalb(width, -exponent), exponent };
}

/** How far over its target an error is, as a ratio (infinite when the target is zero and the error is not). */
const excess = (error: number, target: number): number => (target > 0 ? error / target : error > 0 ? Infinity : 0);

function* bisectWhole(context: Context, leaf: Leaf, kind: 'near-lo' | 'near-hi'): Generator<void, Leaf> {
  return yield* evaluateLeaf(context, leaf.panel, kind, 0, 0.5, 1);
}

function* bisectPart(context: Context, leaf: Leaf, upper: boolean): Generator<void, Leaf> {
  const middle = (leaf.first + leaf.last) / 2;
  if (!(leaf.first < middle && middle < leaf.last)) throw notConverged(context.span, 'no finer');
  return yield* evaluateLeaf(context, leaf.panel, leaf.kind, upper ? middle : leaf.first, upper ? leaf.last : middle, leaf.depth + 1);
}

/** The x range a leaf covers, ascending. */
function leafRange(leaf: Leaf): [number, number] {
  const { panel } = leaf;
  if (leaf.kind === 'whole') return [panel.lo, panel.hi];
  const a = nodeCoordinate(panel, leaf.kind === 'near-hi', leaf.first);
  const b = nodeCoordinate(panel, leaf.kind === 'near-hi', leaf.last);
  return a < b ? [a, b] : [b, a];
}

/** The abscissa of parameter `s` (counted from the near end), measured from `hi` when `fromHigh`. */
function nodeCoordinate(panel: Panel, fromHigh: boolean, s: number): number {
  const offset = panel.width * smoothstep(s);
  return fromHigh ? panel.hi - offset : panel.lo + offset;
}

/** Sums the leaves in the units of the largest of them; the result's `exponent` says what the unit is. */
function totals(leaves: readonly Leaf[]): {
  exponent: number; integral: number; absolute: number; error: number; diagnosticAbsolute: number; diagnosticError: number;
} {
  let exponent = -Infinity;
  for (const leaf of leaves) {
    const size = Math.max(leaf.main.absolute, leaf.main.error, leaf.diagnostic.absolute, leaf.diagnostic.error);
    if (size > 0) exponent = Math.max(exponent, leaf.exponent + exponentOf(size));
  }
  if (exponent === -Infinity) exponent = 0;
  const sums = { integral: new Sum(), absolute: new Sum(), error: new Sum(), diagnosticAbsolute: new Sum(), diagnosticError: new Sum() };
  for (const leaf of leaves) {
    const shift = leaf.exponent - exponent;
    sums.integral.add(scalb(leaf.main.integral, shift));
    sums.absolute.add(scalb(leaf.main.absolute, shift));
    sums.error.add(scalb(leaf.main.error, shift));
    sums.diagnosticAbsolute.add(scalb(leaf.diagnostic.absolute, shift));
    sums.diagnosticError.add(scalb(leaf.diagnostic.error, shift));
  }
  return {
    exponent,
    integral: sums.integral.value,
    absolute: sums.absolute.value,
    error: sums.error.value,
    diagnosticAbsolute: sums.diagnosticAbsolute.value,
    diagnosticError: sums.diagnosticError.value
  };
}

/** Neumaier's compensated sum. */
class Sum {
  private sum = 0;
  private compensation = 0;
  add(term: number): void {
    const next = this.sum + term;
    this.compensation += Math.abs(this.sum) >= Math.abs(term) ? this.sum - next + term : term - next + this.sum;
    this.sum = next;
  }
  get value(): number {
    return this.sum + this.compensation;
  }
}

/** The index of the leaf with the largest error in `channel`, compared in common units. */
function worst(leaves: readonly Leaf[], channel: 'main' | 'diagnostic', exponent: number): number {
  let result = 0;
  let largest = -1;
  for (let index = 0; index < leaves.length; index += 1) {
    const leaf = leaves[index]!;
    const error = scalb(leaf[channel].error, leaf.exponent - exponent);
    if (error > largest) {
      largest = error;
      result = index;
    }
  }
  return result;
}

/**
 * Applies the 7-point Gauss and 15-point Kronrod rules to one leaf, in the leaf's parameter s. Every sample is a
 * strict interior point of the original interval. All ordinates are first divided by a common power of two and the
 * panel width is carried as a mantissa and an exponent, so that nothing overflows or underflows on the way to a
 * representable result (a huge ordinate over a subnormal width, limits near the largest double).
 */
function* evaluateLeaf(
  context: Context, panel: Panel, kind: Leaf['kind'], first: number, last: number, depth: number
): Generator<void, Leaf> {
  const half = (last - first) / 2;
  const mid = (first + last) / 2;
  // Parameters and sides of the nodes: `minus` nodes come first along the parameter, `plus` nodes after the centre.
  const parameterMinus: number[] = [];
  const parameterPlus: number[] = [];
  const xMinus: number[] = [];
  const xPlus: number[] = [];
  const outsideCentre = kind === 'near-hi';
  for (let index = 0; index < NODE_COUNT; index += 1) {
    const xi = NODES[index]!;
    if (kind === 'whole') {
      const s = (1 - xi) / 2;
      parameterMinus.push(s);
      parameterPlus.push(s);
      xMinus.push(nodeCoordinate(panel, false, s));
      xPlus.push(nodeCoordinate(panel, true, s));
    } else {
      parameterMinus.push(mid - half * xi);
      parameterPlus.push(mid + half * xi);
      xMinus.push(nodeCoordinate(panel, outsideCentre, mid - half * xi));
      xPlus.push(nodeCoordinate(panel, outsideCentre, mid + half * xi));
    }
  }
  const root = depth === 0 && kind === 'whole';
  // Nodes must be strictly inside the panel (and, if rounding has put one on an outer limit, the integral cannot
  // be resolved at the precision of the abscissa).
  for (let index = 0; index < NODE_COUNT; index += 1) {
    for (const x of [xMinus[index]!, xPlus[index]!]) {
      if (x <= context.lo || x >= context.hi) {
        throw root
          ? illConditioned(context.span, 'the interval is too narrow for its position to be sampled')
          : notConverged(context.span, 'at a limit');
      }
    }
  }
  if (root) {
    const ascending = [...xMinus.slice(0, CENTRE), xMinus[CENTRE]!, ...xPlus.slice(0, CENTRE).reverse()];
    for (let index = 0; index < ascending.length; index += 1) {
      const lower = index === 0 ? panel.lo : ascending[index - 1]!;
      if (!(ascending[index]! > lower) || !(ascending[index]! < panel.hi)) {
        throw illConditioned(context.span, 'the interval is too narrow for its position to be sampled');
      }
    }
  }
  const valuesMinus: number[] = [];
  const valuesPlus: number[] = [];
  for (let index = 0; index < NODE_COUNT; index += 1) {
    valuesMinus.push(yield* interiorSample(context.fn, xMinus[index]!, context.span));
    valuesPlus.push(index === CENTRE ? valuesMinus[index]! : yield* interiorSample(context.fn, xPlus[index]!, context.span));
  }
  let peak = Math.abs(context.centre);
  for (const value of [...valuesMinus, ...valuesPlus]) peak = Math.max(peak, Math.abs(value));
  const sampleExponent = peak === 0 ? 0 : exponentOf(peak);
  const centre = scalb(context.centre, -sampleExponent);
  const jacobian = (s: number): number => panel.mantissa * 6 * s * (1 - s);
  const main: number[][] = [[], []];
  const diagnostic: number[][] = [[], []];
  for (let index = 0; index < NODE_COUNT; index += 1) {
    for (const [side, values, parameters] of [[0, valuesMinus, parameterMinus], [1, valuesPlus, parameterPlus]] as const) {
      const j = jacobian(parameters[index]!);
      const f = scalb(values[index]!, -sampleExponent);
      main[side]!.push(f * j);
      diagnostic[side]!.push((f - centre) * j);
    }
  }
  const exponent = sampleExponent + panel.exponent;
  const ordered = [...xMinus.map((x, index) => [x, valuesMinus[index]!] as const), ...xPlus.slice(0, CENTRE).map((x, index) => [x, valuesPlus[index]!] as const)]
    .sort((a, b) => a[0] - b[0]);
  return {
    panel, kind, first, last, depth, exponent, sampleExponent,
    xs: ordered.map(entry => entry[0]), fs: ordered.map(entry => entry[1]),
    main: channel(main[0]!, main[1]!, half),
    diagnostic: channel(diagnostic[0]!, diagnostic[1]!, half),
    guarded: false
  };
}

/**
 * The value at `probe` that the seven nodes of the leaf nearest to its edge extrapolate to, by Neville's scheme, and
 * the one the six nearest give; `size` is the largest ordinate used (the rounding scale). Null when two nodes
 * coincide in the scaled differences.
 */
function extrapolate(
  leaf: Leaf, upper: boolean, probe: number, scale: (value: number) => number
): { seven: number; six: number; size: number } | null {
  const count = 7;
  const last = leaf.xs.length - 1;
  const offsets: number[] = [];
  const table: number[] = [];
  let size = 0;
  for (let index = 0; index < count; index += 1) {
    const x = leaf.xs[upper ? last - index : index]!;
    offsets.push(scalb(x - probe, -leaf.panel.exponent));
    const value = scale(leaf.fs[upper ? last - index : index]!);
    table.push(value);
    size = Math.max(size, Math.abs(value));
  }
  let six = NaN;
  for (let order = 1; order < count; order += 1) {
    for (let index = 0; index + order < count; index += 1) {
      const span = offsets[index]! - offsets[index + order]!;
      if (span === 0) return null;
      table[index] = (offsets[index]! * table[index + 1]! - offsets[index + order]! * table[index]!) / span;
    }
    if (order === count - 2) six = table[0]!;
  }
  // The six-node estimate above is the first of the two tableau entries at order 5.
  return Number.isFinite(table[0]!) && Number.isFinite(six) ? { seven: table[0]!, six, size } : null;
}

/** An edge difference is suspicious when it exceeds this multiple of the variation between the two nearest nodes. */
const GUARD_VARIATION_FACTOR = 16;
/** An outer gap that is not a plateau is probed only if the six- and seven-node extrapolations agree to this fraction. */
const OUTER_RELIABILITY = 1e-6;
/** The Neville check flags a residual above this many times its own error scale. */
const GUARD_NEVILLE_FACTOR = 16;
/** The guard sample sits this fraction of the edge-to-node gap inside the edge. */
const GUARD_DISPLACEMENT = 2 ** -30;
/** Rounding allowance of the guard's comparison, in units of epsilon times the largest ordinate compared. */
const GUARD_ROUNDOFF_UNITS = 8;

/**
 * The interior edges of a leaf: the ends that are not an outer limit. The Kronrod nodes stop short of each end (the
 * outermost is a fraction of a percent of the width inside it), so a jump or a steep step in that gap is seen by
 * neither rule. A sample just inside the edge is compared with the nearest node: a difference far beyond the
 * variation between the two nearest nodes (plus rounding) is taken to hide a step, and the area it could hide
 * (that difference times the gap) is added to both error channels. The check is made once per leaf and its
 * samples are strict interior points like all the others. Returns whether any error was raised.
 */
function* guardEdges(context: Context, leaf: Leaf): Generator<void, boolean> {
  leaf.guarded = true;
  const [low, high] = leafRange(leaf);
  const last = leaf.xs.length - 1;
  let hidden = 0;
  for (const upper of [false, true]) {
    const edge = upper ? high : low;
    const outer = upper ? edge >= context.hi : edge <= context.lo; // an outer limit: itself never sampled
    const near = upper ? leaf.xs[last]! : leaf.xs[0]!;
    // Not positive only if rounding has put the nearest node on or past the edge: nothing to check.
    const edgeToNode = upper ? edge - near : near - edge;
    if (!(edgeToNode > 0)) continue;
    const ordinates = (index: number): number => leaf.fs[upper ? last - index : index]!;
    // An outer gap is probed where the integrand shows a plateau (the three nearest ordinates agree exactly, as of
    // floor, a constant or a step function), and where the seven nearest nodes extrapolate consistently (a smooth
    // function, whose step in the gap the extrapolation can then see). Anywhere else the integrand may be singular
    // at the limit, and a probe near it would be compared with an extrapolation of a function that diverges.
    const plateau = ordinates(0) === ordinates(1) && ordinates(1) === ordinates(2);
    // The probe is as close to the edge as a double allows (2^-30 of the gap; the neighbouring double if rounding
    // would put it on the edge), outer limits included: a limit is never itself sampled, but a jump between it and
    // a coarser probe would be missed.
    let probe = upper ? edge - edgeToNode * GUARD_DISPLACEMENT : edge + edgeToNode * GUARD_DISPLACEMENT;
    if (upper ? probe >= edge : probe <= edge) probe = fromOrdinal(ordinal(edge) + (upper ? -1n : 1n)); // the representable neighbour
    if (!(probe > context.lo && probe < context.hi) || (upper ? probe <= near : probe >= near)) continue;
    const scale = (v: number): number => scalb(v, -leaf.sampleExponent);
    if (outer && !plateau) {
      const reliable = extrapolate(leaf, upper, probe, scale);
      // Reliability is measured against the variation of the ordinates, not their size: a constant offset
      // (1e8 + 1/sqrt(1-x)) must not make a singular end look consistent or inconsistent.
      let spread = 0;
      for (let index = 1; index < 7; index += 1) spread = Math.max(spread, Math.abs(scale(ordinates(index)) - scale(ordinates(0))));
      const threshold = OUTER_RELIABILITY * spread + 64 * EPSILON * (reliable?.size ?? 0);
      if (!reliable || Math.abs(reliable.six - reliable.seven) > threshold) continue;
    }
    const value = yield* interiorSample(context.fn, probe, context.span);
    const nearest = scale(upper ? leaf.fs[last]! : leaf.fs[0]!);
    const second = scale(upper ? leaf.fs[last - 1]! : leaf.fs[1]!);
    const probed = scale(value);
    const difference = Math.abs(probed - nearest);
    const variation = Math.abs(nearest - second);
    const allowance = GUARD_ROUNDOFF_UNITS * EPSILON * Math.max(Math.abs(probed), Math.abs(nearest), Math.abs(second));
    let step = 0;
    if (difference > GUARD_VARIATION_FACTOR * variation + allowance) step = difference;
    if (outer && plateau) {
      if (step > 0) hidden += step * scalb(edgeToNode, -leaf.panel.exponent);
      continue;
    }
    if (outer) step = 0; // a smooth outer gap is judged by the extrapolation below alone
    // Smooth variation can hide a step from that comparison (a jump of 1 on a slope of 8 differs from the nearest
    // node by about the same as the slope alone does). Against the line through the two nearest nodes, with the
    // curvature that the third node shows as the allowance, only a step is left.
    const at = (index: number): readonly [number, number] => upper
      ? [leaf.xs[last - index]!, scale(leaf.fs[last - index]!)] as const
      : [leaf.xs[index]!, scale(leaf.fs[index]!)] as const;
    const [x1, f1] = at(0);
    const [x2, f2] = at(1);
    const [x3, f3] = at(2);
    const unit = (a: number, b: number): number => scalb(a - b, -leaf.panel.exponent); // a difference of nearby abscissae, scaled
    const d12 = unit(x1, x2);
    const d23 = unit(x2, x3);
    const d13 = unit(x1, x3);
    // Smooth variation of higher order can still hide a step from a line with one curvature allowance (a quadratic
    // or an exponential term of size 1e3 to 1e4 beside a jump of 1). The seven nearest nodes extrapolate to the
    // probe by Neville's scheme; the difference between the six-node and the seven-node estimate is the error
    // scale, and a residual far beyond it (plus the rounding allowance, for which the line check's allowance
    // is the unit) can only be a step.
    const neville = extrapolate(leaf, upper, probe, scale);
    if (neville) {
      const noiseSeven = GUARD_NEVILLE_FACTOR * GUARD_ROUNDOFF_UNITS * EPSILON * neville.size * (1 + 2 * Math.abs(unit(probe, x1) / (d12 || Infinity)));
      const residual = Math.abs(probed - neville.seven);
      if (residual > GUARD_NEVILLE_FACTOR * Math.abs(neville.six - neville.seven) + noiseSeven) step = Math.max(step, residual);
    }
    if (!outer && d12 !== 0 && d23 !== 0 && d13 !== 0) {
      const t = unit(probe, x1) / d12; // the probe's distance from the nearest node, in node spacings
      const slope1 = (f1 - f2) / d12;
      const slope2 = (f2 - f3) / d23;
      const curvature = Math.abs((slope1 - slope2) / d13) * Math.abs(unit(probe, x1) * unit(probe, x2));
      const predicted = f1 + (f1 - f2) * t;
      const residual = Math.abs(probed - predicted);
      const noise = GUARD_ROUNDOFF_UNITS * EPSILON * Math.max(Math.abs(probed), Math.abs(f1), Math.abs(f2), Math.abs(f3)) * (1 + 2 * Math.abs(t));
      if (Number.isFinite(residual) && residual > GUARD_VARIATION_FACTOR * curvature + noise) step = Math.max(step, residual);
    }
    if (step > 0) hidden += step * scalb(edgeToNode, -leaf.panel.exponent);
  }
  if (!(hidden > 0)) return false;
  const area = Math.min(hidden, 2 ** 1000);
  leaf.main = { ...leaf.main, error: leaf.main.error + area };
  leaf.diagnostic = { ...leaf.diagnostic, error: leaf.diagnostic.error + area };
  return true;
}

/** Kronrod and Gauss sums, QUADPACK's error estimate, and the antisymmetric null rule, for one channel of one leaf. */
function channel(minus: readonly number[], plus: readonly number[], half: number): Channel {
  let kronrod = 0;
  let gauss = 0;
  let absolute = 0;
  let antisymmetric = 0;
  for (let index = 0; index < NODE_COUNT; index += 1) {
    const isCentre = index === CENTRE;
    const m = minus[index]!;
    const p = isCentre ? 0 : plus[index]!;
    const sum = isCentre ? m : m + p;
    kronrod += KRONROD_WEIGHTS[index]! * sum;
    gauss += GAUSS_WEIGHTS[index]! * sum;
    absolute += KRONROD_WEIGHTS[index]! * (isCentre ? Math.abs(m) : Math.abs(m) + Math.abs(p));
    // The symmetric null rule cannot see an integrand that is odd about the centre of the leaf; this one only does.
    if (!isCentre) antisymmetric += (KRONROD_WEIGHTS[index]! - GAUSS_WEIGHTS[index]!) * NODES[index]! * (p - m);
  }
  const mean = kronrod / 2;
  let deviation = 0;
  for (let index = 0; index < NODE_COUNT; index += 1) {
    const isCentre = index === CENTRE;
    deviation += KRONROD_WEIGHTS[index]! * (isCentre ? Math.abs(minus[index]! - mean) : Math.abs(minus[index]! - mean) + Math.abs(plus[index]! - mean));
  }
  // The two null rules (symmetric: K15 - G7; antisymmetric) measure the same discrepancy from different symmetry
  // classes, so the larger of them goes through QUADPACK's rescaling.
  let error = Math.max(Math.abs(kronrod - gauss), Math.abs(antisymmetric)) * half;
  deviation *= half;
  if (deviation !== 0 && error !== 0) error = deviation * Math.min(1, (200 * error / deviation) ** 1.5);
  const integral = kronrod * half;
  const mass = absolute * half;
  error = Math.max(ROUNDOFF_UNITS * EPSILON * mass, error);
  return { integral, absolute: mass, error };
}

/**
 * One Kronrod rule over a short piece that is drawn, or null where its two sums do not agree and the piece has to be taken
 * whole (#720).
 */
export function* shortPiece(fn: Sample, from: number, to: number): Generator<void, number | null> {
  const half = (to - from) / 2;
  const middle = from + half;
  let kronrod = 0;
  let gauss = 0;
  let mass = 0;
  for (let index = 0; index < NODE_COUNT; index += 1) {
    for (const side of index === CENTRE ? [0] : [-1, 1]) {
      const value = yield* fn(middle + side * half * NODES[index]!);
      kronrod += KRONROD_WEIGHTS[index]! * value;
      gauss += GAUSS_WEIGHTS[index]! * value;
      mass += KRONROD_WEIGHTS[index]! * Math.abs(value);
    }
  }
  return Math.abs(kronrod - gauss) <= INTEGRAL_TOLERANCE * mass ? kronrod * half : null;
}

/** A sample strictly inside the interval: an undefined value there means the integrand is undefined in it. */
function* interiorSample(fn: Sample, x: number, span: Span): Generator<void, number> {
  try {
    const value = yield* fn(x);
    if (Number.isFinite(value)) return value;
  } catch (error) {
    if (!isUndefinedSample(error)) throw error;
  }
  throw new CalcFailure('undefinedInInterval', span, `undefined at ${x}`);
}

/**
 * The last resort for a leaf that has shrunk to a handful of doubles: samples every double in it that is strictly
 * inside the limits, in order. An undefined one is a pole the quadrature could not land on, and is reported as such;
 * if all are finite the integral is simply unresolved there.
 */
function* terminalScan(context: Context, low: number, high: number): Generator<void, never> {
  for (let position = ordinal(low); position <= ordinal(high); position += 1n) {
    const x = fromOrdinal(position);
    if (x <= context.lo || x >= context.hi) continue;
    yield* interiorSample(context.fn, x, context.span);
    yield;
  }
  throw notConverged(context.span, `near ${low}`);
}

const notConverged = (span: Span, reason: string): CalcFailure =>
  new CalcFailure('notConverged', span, `not converged: ${reason}`);

const illConditioned = (span: Span, reason: string): CalcFailure =>
  new CalcFailure('illConditioned', span, `ill-conditioned: ${reason}`);
