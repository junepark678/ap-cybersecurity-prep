import type { Budget } from '../evaluator';
import { LIMITS } from '../limits';
import type { Failure } from '../types';
import type { PlottableFunction } from './compile';
import { clamp, tidy } from './numbers';
import type { Viewport } from './viewport';

/**
 * Adaptive sampling of one function over the viewport (ADR 0004 section 4).
 *
 * Every pixel column is sampled. Where the curve is not a straight line between neighbours (a second difference
 * of more than 0.4 px, which is also where a jump of that size shows), the column is refined worst-interval-first:
 * the interval whose midpoint is furthest from its chord is halved next, so a pole in one half of a column is
 * chased to the finest halving without ever starving the smooth branch in the other, and what a column's allowance
 * cannot reach is what is already nearly straight. An interval is accepted when its midpoint lies within a fifth
 * of a pixel of the chord. Where the curve has no value (a failure of the core) the sample is undefined; the
 * defined stretches on either side of it are found by bisection (to a sixteen-thousandth of a column) and refined
 * like any other interval, so a column next to an undefined point is never one unchecked chord. Where an interval
 * still steps by more than half a pixel after the finest halving (28 of them), the curve has a pole or a jump. Both
 * end one piece and start another: the pieces are never joined, so nothing is drawn across an undefined point.
 *
 * An interval the allowance could not settle is never declared a break (that is for the finest depth only). If its
 * chord is still more than two pixels off it is listed as `unresolved` and withheld: nothing is drawn across it, so a
 * pole or a jump hiding inside is never bridged. A function that is unresolved in half of its columns is `coarse`: its
 * roots and breaks are not listed and nothing is drawn, because it would be invented.
 *
 * Roots are checked before they are believed. A sign change between neighbouring samples of one piece is bisected, and
 * it is a root only if the bracket closes to under a thousandth of a column while |f| at both of its ends falls below
 * `rootResidualPx` (an absolute size, not a share of what the ends were) and the step between them shrinks: a pole
 * or a jump keeps its step, however narrow the bracket, and is a break (ADR 0004 section 4: do not treat a pole as
 * a crossing). A sign change that cannot be settled within the steps left is withheld like any unresolved interval.
 * A sample that is exactly zero is a root; a run of them is a stretch where the curve is zero (`zeroSpans`), not a
 * root at its first sample. A local minimum of |f| that no sample reaches (x^2, (x - 1)^2) is searched for, and
 * is a touching root when |f| there is zero to within rounding.
 *
 * The sampler is a generator: it yields once per evaluation step of the core, so a scheduler can slice it and
 * cancel it between any two steps (scheduler.ts).
 */
export const SAMPLING = {
  /** Largest distance, in pixels, between the curve at an interval's midpoint and the chord, before it is accepted. */
  chordPx: 0.2,
  /** Second difference, in pixels, that makes a column worth refining. */
  curvaturePx: 0.4,
  /** Halvings of one column, so the finest interval is 2^-28 of a column. */
  maxDepth: 28,
  /** The same for a function that takes long (`grow`): a pole is chased to a 65,536th of a column (#720). */
  longDepth: 16,
  /** A remaining step between the two ends of the finest interval that counts as a jump or pole, in pixels. */
  jumpPx: 0.5,
  /** Most midpoint evaluations for one column; fewer when the function's steps would not last. */
  columnWork: 160,
  /** Further midpoints for what is seen in a column that took all of these. */
  seenWork: 40,
  /** An interval left unrefined that is still this far, in pixels, from its chord is listed as unresolved. */
  unresolvedPx: 2,
  /** A settled interval of an audited column is checked at two off-centre points; one further than this from its chord is unresolved. */
  verifyPx: 1,
  /** Roots reported per function. */
  maxRoots: 128,
  /** The first look at a curve that takes long: every so many columns. */
  firstStride: 8,
  /** Most pixel columns sampled, however wide the plot. */
  maxColumns: 4000,
  /** A pixel value is never beyond this: an enormous y stays finite, so differences of pixel values stay meaningful. */
  pixelClamp: 1e300,
  /** A sign change is a root only when |f| at both ends of the closed bracket is below this many pixels of height. */
  rootResidualPx: 1e-3,
  /**
   * The rounding allowance, in rounding errors (2^-52), of every test that tells a root, a jump and a touch from the noise of
   * evaluating the expression: it is taken of the values the test itself looked at (the converged bracket and the probes
   * beside it), never of a size of one, so multiplying f by a constant changes no decision. Sixteen covers a handful of terms
   * cancelling (x^2 - 2x + 1), each with half a unit of rounding. A touch is judged by `touchLimit`, a jump by `twoLevels`.
   */
  touchEpsilons: 16,
  /** A bracket is closed when it is narrower than this share of a column (a hundred-billionth), or its ends are adjacent doubles. */
  rootBracket: 2 ** -36,
  /** Bisection probes for one sign change (adjacent doubles are reached long before). */
  rootProbes: 64,
  /** Share of the columns still to come that is assumed to need refining, when dividing up what is left of the steps. */
  refiningShare: 0.25,
  /**
   * How much a column that is only audited (it looks straight, but is looked at closely anyway) counts, against a bent one,
   * when dividing up the steps: an audit stops at 40 midpoints and most settle in a few.
   */
  auditWeight: 0.25,
  /** Share of a function's steps the first pass may spend; the rest checks sign changes. */
  samplingShare: 0.7,
  /** Unresolved places listed per function. */
  maxUnresolved: 32,
  /** Most local minima of |f| searched for a touching root, and function evaluations for each. */
  maxTouches: 24,
  touchProbes: 160,
  /** Share of the columns that have values (or of those audited) the sampling cannot follow before the function counts as too coarse. */
  coarseShare: 0.5
} as const;

export interface SampleSpec {
  readonly view: Viewport;
  /** Pixel columns of the plot area. */
  readonly columns: number;
  /** Height of the plot area in pixels. */
  readonly height: number;
}

/** What one function looks like over the viewport. Plain data, safe to keep, compare and draw from. */
export interface Curve {
  readonly id: string;
  readonly label: string;
  /**
   * Connected pieces, each a flat list `[x0, y0, x1, y1, ...]` in math coordinates. No piece spans a break, and none
   * spans a sign change that could not be settled. Empty when the curve is `coarse`: nothing can be vouched for.
   */
  readonly segments: readonly (readonly number[])[];
  /** Ascending x of the roots inside the view (crossings and touches); at most `SAMPLING.maxRoots`. Empty when the curve is `coarse`. */
  readonly roots: readonly number[];
  readonly rootsLimited: boolean;
  /** Ascending x, inside the view, where the curve ends or starts at an undefined point, a pole or a jump. */
  readonly breaks: readonly number[];
  /** Ascending x of places the sampling could not settle (too fine for a column, or not checked): nothing is drawn across them. */
  readonly unresolved: readonly number[];
  readonly illConditioned?: readonly number[];
  /** Stretches `[from, to]`, to the nearest sample, where the curve is exactly zero: a flat run, not one root. Empty when `coarse`. */
  readonly zeroSpans: readonly (readonly [number, number])[];
  /** True when so many columns are unresolved that no root or break is listed: the sampling is too coarse. */
  readonly coarse: boolean;
  /** Set while the rest of the curve is still to come. */
  readonly growing?: true;
  /** Set with `growing` where the steps of a function that takes long ran out: this is as far as it comes (#720). */
  readonly cut?: true;
  /** Set when the function could not be drawn at all (its step budget ran out); then `segments` is empty. */
  readonly failure: Failure | null;
}

/** 0.618...: the golden ratio's smaller part, a fraction no whole number of oscillations lines up with. */
const GOLDEN = (Math.sqrt(5) - 1) / 2;
/** Halvings over which the step between the ends of a closing bracket must stay level to be a jump on a slope. */
const LEVEL_HALVINGS = 6;
/** Bracket widths outside it at which a jump on a slope must still be at its two levels: far enough that rounding noise, which repeats from one double to the next, has changed. */
/** How many spacings of doubles from the minimum the touch test looks at (32, 64, 96). */
const TOUCH_REACH = [32, 64, 96] as const;
const LEVEL_REACH = [1, 2, 4, 16, 256, 4096, 65536] as const;
/** 0.707...: with its complement, two more fractions that are neither dyadic nor the golden ones, for what the others cannot rule out. */
const SQRT_HALF = Math.SQRT1_2;

class Abandon extends Error {
  constructor(readonly failure: Failure) { super(failure.message); }
}

/** The second pass ran out of steps: the rest of the sign changes stay unchecked. */
class Exhausted extends Error {}

/** The first pass ran out of steps after every column was sampled: the rest of the curve is drawn as the chords it has. */
class Starved extends Error {}

interface Point { readonly x: number; readonly y: number }
interface Interval { readonly xa: number; readonly ya: number; readonly xb: number; readonly yb: number }
/** `gap` is the undefined stretch between two defined sides (`xa`..`xb` are its two edges); `weak` is left unresolved. */
type Leaf = Interval & { readonly tag: 'ok' | 'weak' | 'jump' | 'gap'; /** Accepted with its allowance spent: its midpoint is near its chord, but it was never halved. */ readonly loose?: boolean; readonly numerical?: boolean; readonly steep?: readonly Point[] };
interface Open { readonly interval: Interval; readonly depth: number; readonly error: number; readonly middle: number; readonly ym: number; readonly fresh: boolean }

type Crossing =
  | { readonly kind: 'root'; readonly x: number }
  | { readonly kind: 'break' | 'unresolved'; readonly low: Point; readonly high: Point; readonly at: number };

/**
 * Samples `fn` over the view. `allowance` is the function's step budget (default `LIMITS.plotFunctionSteps`); what it
 * has left on return is what the function did not spend, so a job can share one total among its functions. With `grow` the
 * curve is whole or it is not there (#720): every column may be refined to the end, and steps that run out are a failure and
 * never a gap. While it is sampled it is given as far as it has come, first with a few of its columns from one end of the view
 * to the other, and then `ended`, with all of them. With `rough` it stays at those few.
 */
export function* sampleFunction(
  fn: PlottableFunction, spec: SampleSpec, allowance: Budget = { remaining: LIMITS.plotFunctionSteps }, grow?: (curve: Curve, ended: boolean) => void, rough = false
): Generator<void, Curve> {
  const total = allowance.remaining;
  const firstPass = grow ? total : Math.floor(total * SAMPLING.samplingShare);
  const sampling: Budget = { remaining: firstPass };
  const checking: Budget = { remaining: 0 };
  let budget = sampling;
  let second = false;
  const { view } = spec;
  const columns = clamp(Math.floor(spec.columns), 1, SAMPLING.maxColumns);
  const dx = (view.xMax - view.xMin) / columns;
  const unit = 10 ** (Math.floor(Math.log10(dx)) - 1);
  const ySpan = view.yMax - view.yMin;
  const scale = spec.height / ySpan;
  const above = view.yMax + ySpan;
  const below = view.yMin - ySpan;
  const pixel = (y: number): number => clamp((view.yMax - y) * scale, -SAMPLING.pixelClamp, SAMPLING.pixelClamp);
  /** |f| below which an end of a closed bracket is zero: an absolute size, a thousandth of a pixel of height. */
  const rootBar = SAMPLING.rootResidualPx / scale;

  let segments: number[][] = [];
  const breaks: number[] = [];
  const unresolved: number[] = [];
  let roughColumns = 0;
  let consideredColumns = 0;
  let audits = 0;
  let roughAudits = 0;
  let starved = false;
  let sampled = false;
  let current: number[] | null = null;
  const emit = (x: number, y: number): void => {
    if (!current) {
      current = [];
      segments.push(current);
    }
    current.push(x, y);
  };
  const breakAt = (x: number): void => {
    current = null;
    // Reported to a twenty-fifth of a column or so, so a pole at 0 reads 0 and not -1.4e-6.
    const reported = tidy(Math.round(x / unit) * unit);
    if (!(reported > view.xMin && reported < view.xMax)) return;
    const last = breaks[breaks.length - 1];
    if (last === undefined || Math.abs(reported - last) > 2 * dx) breaks.push(reported);
  };
  /**
   * Places where the function exists but cannot be trusted (`illConditioned`: a trig argument too large to reduce, say), as opposed
   * to a true domain edge. They are kept apart, because the audit trial forgets what it listed, and joined to `unresolved` at the end.
   */
  const illPlaces: number[] = [];
  const numericalFailures = new Set<number>();
  const trustworthy: number[] = [];
  const unsure = (x: number): void => {
    if (!(x >= view.xMin && x <= view.xMax) || unresolved.length >= SAMPLING.maxUnresolved) return;
    const last = unresolved[unresolved.length - 1];
    if (last === undefined || Math.abs(x - last) > 2 * dx) unresolved.push(tidy(x));
  };

  function* evaluate(x: number): Generator<void, number | undefined> {
    const result = yield* fn.evaluate(x, budget);
    if (typeof result === 'number') {
      if (illPlaces.length) trustworthy.push(x);
      return result;
    }
    if (result.code === 'budgetExceeded') throw grow ? new Abandon(result) : second ? new Exhausted() : sampled ? new Starved() : new Abandon(result);
    if (result.code === 'illConditioned' || result.code === 'notConverged') numericalFailures.add(x);
    if (result.code === 'illConditioned' && x >= view.xMin && x <= view.xMax) illPlaces.push(x);
    return undefined;
  }

  /** The point of the defined side nearest to the undefined point `xu`, found by bisection from the defined point. */
  function* boundary(xd: number, yd: number, xu: number): Generator<void, Point & { numerical: boolean }> {
    let low = xd;
    let lowY = yd;
    let high = xu;
    const tolerance = Math.abs(xu - xd) * 2 ** -14;
    while (Math.abs(high - low) > tolerance) {
      const middle = low + (high - low) / 2;
      if (middle === low || middle === high) break;
      const y = yield* evaluate(middle);
      if (y === undefined) high = middle;
      else { low = middle; lowY = y; }
    }
    return { x: low, y: lowY, numerical: numericalFailures.has(xu) && numericalFailures.has(high) };
  }

  /**
   * How far, in pixels, the value `y` at the fraction `t` of the interval is from its chord: what is lost by drawing the
   * interval straight. Zero for a curve far outside the view on one side and not turning: nothing there can be seen.
   */
  const errorAt = ({ ya, yb }: Interval, y: number, t: number): number => {
    // A value that changes by more than a factor of eight across one interval may be heading for a pole, so it is
    // looked at more closely (a polynomial or exponential far outside the view changes slowly from column to column).
    const sizes = [Math.abs(ya), Math.abs(y), Math.abs(yb)];
    const slow = Math.max(...sizes) <= 8 * Math.min(...sizes);
    const far = slow && ((ya > above && yb > above && y > above && y <= Math.max(ya, yb))
      || (ya < below && yb < below && y < below && y >= Math.min(ya, yb)));
    return far ? 0 : Math.abs(pixel(y) - (pixel(ya) * (1 - t) + pixel(yb) * t));
  };

  /** The finest interval: a step this big between its ends is a pole or a jump, not a curve. */
  function* finest(interval: Interval): Generator<void, Leaf> {
    const { ya, yb } = interval;
    // A pole whose two sides run off the same way has no step between its ends (both are clamped), but no
    // continuous curve is still far outside the view after 28 halvings that each failed to flatten it.
    const diverging = (ya > above && yb > above) || (ya < below && yb < below);
    if (!diverging && Math.abs(pixel(yb) - pixel(ya)) <= SAMPLING.jumpPx) return { ...interval, tag: 'ok' };
    const step = yb - ya;
    const visible = Math.max(ya, yb) >= view.yMin && Math.min(ya, yb) <= view.yMax;
    if (fn.rounding && visible && !diverging && Number.isFinite(step) && step !== 0) {
      const width = interval.xb - interval.xa;
      const a = interval.xa + width / 4;
      const b = interval.xb - width / 4;
      if (interval.xa < a && a < b && b < interval.xb) {
        const left = yield* evaluate(a);
        const right = yield* evaluate(b);
        const part = left === undefined ? NaN : (left - ya) / step;
        const rest = right === undefined ? NaN : (right - ya) / step;
        // An odd root can still be steep at the depth limit. A real step cannot account for
        // a significant part of the change in each of three disjoint subintervals.
        if (left !== undefined && right !== undefined && Math.min(part, rest - part, 1 - rest) > 1 / 256) {
          return { ...interval, tag: 'ok', steep: [{ x: a, y: left }, { x: b, y: right }] };
        }
      }
    }
    return { ...interval, tag: 'jump' };
  }

  /**
   * Refines one interval with at most `allow` midpoint evaluations, worst sub-interval first, then appends its points in
   * order (the first point of `whole` is already there). A sub-interval the allowance did not reach is never declared a
   * break; if its chord is far off it is listed as unresolved and nothing is drawn across it. A midpoint with no value
   * splits the interval into its two defined sides, found by bisection, and each side is refined in turn.
   */
  function* refine(whole: Interval, allow: number, verify = false, edge = false, retry = true): Generator<void, boolean> {
    let leaves: Leaf[] = [];
    // A binary heap on error, the largest on top: `open` holds the intervals whose midpoint is known and too far from the
    // chord, and the defined sides of an undefined stretch, whose midpoint is not looked at yet (error Infinity, so first).
    const open: Open[] = [];
    const retryCrossings = new Set<number>();
    const retried = new Set<number>();
    const sift = (at: number): void => {
      for (let child = at; child > 0;) {
        const parent = (child - 1) >> 1;
        if (open[parent]!.error >= open[child]!.error) break;
        [open[parent], open[child]] = [open[child]!, open[parent]!];
        child = parent;
      }
    };
    const push = (entry: Open): void => {
      open.push(entry);
      sift(open.length - 1);
    };
    const take = (): Open => {
      const top = open[0]!;
      const last = open.pop()!;
      if (open.length > 0) {
        open[0] = last;
        for (let at = 0;;) {
          const left = 2 * at + 1, right = left + 1;
          let largest = at;
          if (left < open.length && open[left]!.error > open[largest]!.error) largest = left;
          if (right < open.length && open[right]!.error > open[largest]!.error) largest = right;
          if (largest === at) break;
          [open[at], open[largest]] = [open[largest]!, open[at]!];
          at = largest;
        }
      }
      return top;
    };
    let used = 0;
    /** An undefined point was found inside: every defined stretch next to it is looked at off-centre before it is believed. */
    let holed = false;
    /**
     * An undefined point inside `interval`: the two defined sides are found by bisection and refined in turn, and the
     * undefined stretch between them is a gap.
     */
    function* gap(interval: Interval, depth: number, hole: number): Generator<void> {
      holed = true;
      const left = yield* boundary(interval.xa, interval.ya, hole);
      const right = yield* boundary(interval.xb, interval.yb, hole);
      let numerical = left.numerical || right.numerical;
      if (numerical) {
        // Values that fail here and there are many small gaps, so what finding them costs is part of the column's work (#720).
        used += 28;
        const near = tidy(Math.round(hole / unit) * unit);
        if (near !== hole && left.x < near && near < right.x) {
          const value = yield* evaluate(near);
          if (value === undefined && !numericalFailures.has(near)) numerical = false;
        }
      }
      leaves.push({ xa: left.x, ya: left.y, xb: right.x, yb: right.y, tag: 'gap', numerical });
      if (left.x > interval.xa) push({ interval: { xa: interval.xa, ya: interval.ya, xb: left.x, yb: left.y }, depth: depth + 1, error: Infinity, middle: NaN, ym: NaN, fresh: true });
      if (right.x < interval.xb) push({ interval: { xa: right.x, ya: right.y, xb: interval.xb, yb: interval.yb }, depth: depth + 1, error: Infinity, middle: NaN, ym: NaN, fresh: true });
    }
    /**
     * Looks at the midpoint of `interval`: a leaf at once if it is settled or cannot be halved, else waiting in the heap.
     * The first look at a whole column also tries two points off the middle (at the golden ratio): a function that
     * oscillates a whole number of times (plus a little) across a column can match its chord at the midpoint alone.
     */
    function* look(interval: Interval, depth: number, probing = false): Generator<void> {
      const width = interval.xb - interval.xa;
      const middle = interval.xa + width / 2;
      if (depth >= (grow ? SAMPLING.longDepth : SAMPLING.maxDepth) || !(middle > interval.xa && middle < interval.xb)) {
        leaves.push(yield* finest(interval));
        return;
      }
      used += 1;
      const ym = yield* evaluate(middle);
      if (ym === undefined) { yield* gap(interval, depth, middle); return; }
      let error = errorAt(interval, ym, 0.5);
      if (probing) {
        for (const t of [1 - GOLDEN, GOLDEN]) {
          const x = interval.xa + width * t;
          if (!(x > interval.xa && x < interval.xb)) continue;
          used += 1;
          const y = yield* evaluate(x);
          if (y === undefined) { yield* gap(interval, depth, x); return; }
          error = Math.max(error, errorAt(interval, y, t));
        }
      }
      if (error <= SAMPLING.chordPx) { leaves.push({ ...interval, tag: 'ok' }); return; }
      // The midpoint value is kept with the interval: halving it needs no second evaluation of the same x.
      push({ interval, depth, error, middle, ym, fresh: false });
    }
    yield* look(whole, 0, true);
    const halve = function* ({ interval, depth, middle, ym }: Open): Generator<void> {
      yield* look({ xa: interval.xa, ya: interval.ya, xb: middle, yb: ym }, depth + 1);
      yield* look({ xa: middle, ya: ym, xb: interval.xb, yb: interval.yb }, depth + 1);
    };
    while (open.length > 0 && used + 2 <= allow) {
      const next = take();
      const { interval, depth, fresh } = next;
      if (fresh) {
        yield* look(interval, depth, true);
        continue;
      }
      yield* halve(next);
    }
    const hidden = ({ interval: { ya, yb } }: Open): boolean => Math.max(ya, yb) < view.yMin || Math.min(ya, yb) > view.yMax;
    if (allow === SAMPLING.columnWork && open.some(hidden)) {
      // A logarithm is as bent in every halving on the way to its pole, so what is far below the view has taken a part of the
      // work (#720): what is seen of the curve gets some more.
      const rest: Open[] = [];
      for (let more = SAMPLING.seenWork; open.length > 0;) {
        const next = take();
        if (next.fresh || more < 2 || hidden(next)) { rest.push(next); continue; }
        yield* halve(next);
        more -= 2;
      }
      open.push(...rest);
    }
    for (const { interval, error } of open) leaves.push({ ...interval, tag: error > SAMPLING.unresolvedPx ? 'weak' : 'ok', loose: true });
    {
      // An audited column is checked once more where it claims to be settled, and so is any interval accepted without being
      // halved: a curve that oscillates a whole number of times across an interval matches its chord at every point halving
      // finds, and only an off-centre point shows it.
      const checked: Leaf[] = [];
      for (const leaf of leaves) {
        let tag = leaf.tag;
        const steep = leaf.steep?.slice();
        if (tag === 'ok' && (verify || holed || leaf.loose)) {
          // Next to an undefined or ill-conditioned point (a column that ends in one, or an interval that held one) a leaf is
          // also looked at where neither the halving nor the first look went: a fast oscillation can match its chord at those.
          const offsets = edge || holed ? [1 - SQRT_HALF, SQRT_HALF, 1 - GOLDEN, GOLDEN] : [1 - GOLDEN, GOLDEN];
          for (const t of offsets) {
            const x = leaf.xa + (leaf.xb - leaf.xa) * t;
            if (!(x > leaf.xa && x < leaf.xb)) continue;
            const y = yield* evaluate(x);
            let error = y === undefined ? Infinity : errorAt(leaf, y, t);
            if (y !== undefined && steep) {
              // Audit the split chord, then keep each additional sample as a vertex. Accept
              // only a small deviation inside its two enclosing ordinates.
              const next = steep.findIndex(point => point.x >= x);
              const index = next === -1 ? steep.length : next;
              const lo = steep[index - 1] ?? { x: leaf.xa, y: leaf.ya };
              const hi = steep[index] ?? { x: leaf.xb, y: leaf.yb };
              if (y >= Math.min(lo.y, hi.y) && y <= Math.max(lo.y, hi.y)) {
                error = errorAt({ xa: lo.x, ya: lo.y, xb: hi.x, yb: hi.y }, y, (x - lo.x) / (hi.x - lo.x));
                if (x !== hi.x && error <= 2 * SAMPLING.unresolvedPx) steep.splice(index, 0, { x, y });
              } else {
                error = Infinity;
              }
            }
            if (error > (steep ? 2 * SAMPLING.unresolvedPx : SAMPLING.verifyPx)) {
              if (retry && fn.rounding && y !== undefined && (leaf.ya < 0) !== (leaf.yb < 0) && leaf.ya !== 0 && leaf.yb !== 0) {
                retryCrossings.add(leaf.xa);
              }
              tag = 'weak';
              break;
            }
          }
        }
        checked.push({ ...leaf, tag, steep });
      }
      leaves = checked;
    }
    leaves.sort((a, b) => a.xa - b.xa || a.xb - b.xb);
    let retriedRough = false;
    for (const leaf of leaves) {
      if (leaf.tag === 'gap') {
        // The undefined stretch: the defined side before it ended at `xa`, the one after it starts at `xb`.
        if (leaf.numerical) {
          current = null;
          unsure((leaf.xa + leaf.xb) / 2);
        } else {
          breakAt(leaf.xa);
          breakAt(leaf.xb);
        }
        emit(leaf.xb, leaf.yb);
        continue;
      }
      if (leaf.tag === 'jump') breakAt(leaf.xa + (leaf.xb - leaf.xa) / 2);
      if (leaf.tag === 'weak') {
        if (retryCrossings.has(leaf.xa) && allow - used >= 8) {
          // The midpoint can agree with a chord that straddles a vertical tangent. Recheck its two halves.
          const remainder = allow - used;
          const middle = leaf.xa + (leaf.xb - leaf.xa) / 2;
          const y = yield* evaluate(middle);
          if (y !== undefined) {
            const left = yield* refine({ xa: leaf.xa, ya: leaf.ya, xb: middle, yb: y }, Math.floor(remainder / 2), true, edge, false);
            const right = yield* refine({ xa: middle, ya: y, xb: leaf.xb, yb: leaf.yb }, Math.floor(remainder / 2), true, edge, false);
            used = allow;
            retried.add(leaf.xa);
            retriedRough ||= left || right;
            continue;
          }
        }
        // Not settled and far from its chord: nothing is drawn across it, and the place is listed.
        current = null;
        unsure(leaf.xa + (leaf.xb - leaf.xa) / 2);
      }
      if (leaf.tag === 'ok' && leaf.steep) for (const point of leaf.steep) emit(point.x, point.y);
      emit(leaf.xb, leaf.yb);
    }
    // A column that ends in a jump, or in a place it could not settle, is one the sampling cannot follow.
    return retriedRough || leaves.some(leaf => leaf.tag === 'jump' || (leaf.tag === 'weak' && !retried.has(leaf.xa)));
  }

  /**
   * Bisects a sign change. It is a root only when the bracket closes (under `SAMPLING.rootBracket` of a column, or the
   * ends are adjacent doubles), |f| at both of its ends is under `rootBar` (an absolute size: a value at one end that is
   * already small proves nothing) and the step between the ends has shrunk with the bracket. A pole or a jump keeps the
   * step between its ends however narrow the bracket gets, small as it may be (a jump of 1 on a view a million tall is
   * under a pixel): it is a break, and is rejected before any root is returned. A probe with no value is a break too.
   * What is neither (the steps ran out of floating-point resolution, or noise) is unresolved. The root is the end of the
   * final bracket with the smaller |f|, so it always lies inside the bracket.
   */
  /** Find a simple exact zero in a crossing whose last bits are dominated by rounding. */
  function* roundedZero(x: number, left: number, right: number): Generator<void, { kind: 'root' | 'break'; x: number } | null> {
    for (const step of [100 * unit, 10 * unit, unit]) {
      const candidate = tidy(Math.round(x / step) * step);
      if (!(left < candidate && candidate < right) || candidate === x) continue;
      const value = yield* evaluate(candidate);
      if (value === 0) return { kind: 'root', x: candidate };
      if (value === undefined && !numericalFailures.has(candidate)) return { kind: 'break', x: candidate };
    }
    return null;
  }

  function* crossing(a: Point, b: Point, precise: boolean): Generator<void, Crossing> {
    let low = a;
    let high = b;
    const target = dx * (precise ? SAMPLING.rootBracket : 2 ** -14);
    const start = Math.abs(b.y - a.y);
    let settled = start;
    const startWidth = b.x - a.x;
    /** The step is still about what it was when the search started, taking the bracket's narrowing into account: a pole or a jump. */
    const persists = (): boolean => Math.abs(high.y - low.y) > start * ((high.x - low.x) / startWidth) ** 0.2;
    /** Both ends are under the root bar: the step alone cannot tell a small jump from the rounding noise of a root. */
    const tiny = (): boolean => Math.max(Math.abs(low.y), Math.abs(high.y)) <= rootBar;
    let adjacent = false;
    /** The step between the ends after each halving: a jump leaves it level, a root on a slope halves it each time. */
    const steps: number[] = [];
    for (let probe = 0; probe < SAMPLING.rootProbes; probe += 1) {
      const width = high.x - low.x;
      // The bracket is closed once it is narrow enough and |f| at both ends is small: a steep root closes only at the ends' residual.
      if (width <= target && Math.max(Math.abs(low.y), Math.abs(high.y)) <= rootBar) break;
      // After 14 halvings a continuous curve's step has shrunk with the bracket; one that is still as big six halvings
      // later is a jump or a pole, and need not be bisected to the end.
      if (probe === 14) settled = Math.abs(high.y - low.y);
      if (probe === 20 && Math.abs(high.y - low.y) > 0.5 * settled && persists() && !tiny()) {
        if (!fn.rounding || Math.abs(high.y - low.y) >= settled || (yield* growsInward(low, high))) break;
      }
      const x = low.x + width / 2;
      if (x === low.x || x === high.x) { adjacent = true; break; }
      const y = yield* evaluate(x);
      if (y === undefined) return { kind: numericalFailures.has(x) ? 'unresolved' : 'break', low, high, at: x };
      const here = { x, y };
      if ((y < 0) === (low.y < 0)) low = here;
      else high = here;
      steps.push(Math.abs(high.y - low.y));
    }
    const at = low.x + (high.x - low.x) / 2;
    const closed = (high.x - low.x <= target && Math.max(Math.abs(low.y), Math.abs(high.y)) <= rootBar) || adjacent;
    function* jumpVerdict(): Generator<void, Crossing> {
      if (tiny() && fn.rounding) {
        const rounding = yield* fn.rounding(at, budget);
        if (typeof rounding === 'number' && Math.max(Math.abs(low.y), Math.abs(high.y)) <= 2 * rounding) {
          const candidate = yield* roundedZero(at, a.x, b.x);
          if (candidate?.kind === 'root') return { kind: 'root', x: candidate.x };
          if (candidate?.kind === 'break') return { kind: 'break', low, high, at: candidate.x };
          return { kind: 'unresolved', low, high, at };
        }
      }
      return { kind: 'break', low, high, at };
    }
    // A step that did not shrink while the bracket did is a jump or a pole, never a root. A continuous curve's step falls at
    // least as the fifth root of the bracket (a vertical tangent falls as the cube root).
    // The test is against the step the search started with: a bracket that closed in a few probes (adjacent doubles, in a deep
    // zoom) has no earlier step of its own to be compared with.
    if (persists() && ((!tiny() && (!fn.rounding || Math.abs(high.y - low.y) >= start ||
      (yield* growsInward(low, high)))) || (yield* twoLevels(low, high, LEVEL_REACH)))) {
      return yield* jumpVerdict();
    }
    // A step that fell from the start (a slope) and then stopped falling is a jump on a slope (x - 0.3 + 0.002 floor(x - 0.3)
    // + 0.001: the slope gives the start step, the jump is what stays): a break, though it is smaller than the start-referenced
    // test allows for. It must stay level (within a factor of two) over the last six halvings, and the values just outside the
    // bracket must stay at its two levels (`twoLevels`): the rounding noise of a root (x^3 - 9x^2 + 27x - 27 near 3, whose terms
    // are 81) can stay level for a few halvings, but wanders.
    if (steps.length >= LEVEL_HALVINGS) {
      const last = steps.slice(-LEVEL_HALVINGS);
      if (Math.max(...last) <= 2 * Math.min(...last) && (yield* twoLevels(low, high, LEVEL_REACH))) return yield* jumpVerdict();
    }
    // At an odd root with a vertical tangent, adjacent doubles can still have large ordinates.
    if (closed && (tiny() || (adjacent && (low.y === 0 || high.y === 0)))) return { kind: 'root', x: Math.abs(low.y) <= Math.abs(high.y) ? low.x : high.x };
    return { kind: 'unresolved', low, high, at };
  }

  /**
   * Whether a closed bracket holds a jump: the values on each side of it, looked at well outside the bracket, stay at the level
   * of the end beside them (within a quarter of the step, however large or small the step is), where the rounding noise of a
   * root wanders by as much as the step does. Nothing in it has a size of its own: the step is measured against the variation
   * seen on each side, and against what rounding leaves of the largest value looked at (`touchEpsilons` of them).
   */
  function* twoLevels(low: Point, high: Point, multiples: readonly number[]): Generator<void, boolean> {
    const width = high.x - low.x;
    const step = Math.abs(high.y - low.y);
    const samples: { distance: number; left: number; right: number }[] = [];
    let largest = Math.max(Math.abs(low.y), Math.abs(high.y));
    for (const k of multiples) {
      const a = low.x - k * width;
      const b = high.x + k * width;
      const left = yield* evaluate(a);
      const right = yield* evaluate(b);
      if (left === undefined || right === undefined) return !numericalFailures.has(a) && !numericalFailures.has(b);
      samples.push({ distance: k, left, right });
      largest = Math.max(largest, Math.abs(left), Math.abs(right));
    }
    if (step <= SAMPLING.touchEpsilons * Number.EPSILON * largest) return false;
    const wander = (a: number, b: number): number => Math.max(...samples.map(sample =>
      Math.max(Math.abs(sample.left - a), Math.abs(sample.right - b))));
    if (step > 4 * wander(low.y, high.y)) return true;
    if (!fn.rounding) return false;
    // Extrapolate each side separately: a small jump can sit on top of a much larger smooth slope.
    const far = samples[samples.length - 1]!;
    const near = samples[samples.length - 2]!;
    const slope = (a: number, b: number) => (a - b) / (far.distance - near.distance);
    const leftSlope = slope(far.left, near.left);
    const rightSlope = slope(far.right, near.right);
    const left = near.left - leftSlope * near.distance;
    const right = near.right - rightSlope * near.distance;
    const jump = Math.abs(right - left);
    const residual = Math.max(...samples.map(sample => Math.max(
      Math.abs(sample.left - (left + leftSlope * sample.distance)),
      Math.abs(sample.right - (right + rightSlope * sample.distance)))));
    return jump > 4 * Math.max(residual, Math.abs(left - low.y), Math.abs(right - high.y), Math.abs(leftSlope), Math.abs(rightSlope))
      && jump > SAMPLING.touchEpsilons * Number.EPSILON * largest;
  }

  /** A pole's values grow towards the bracket instead of falling towards zero. */
  function* growsInward(low: Point, high: Point): Generator<void, boolean> {
    const width = high.x - low.x;
    const left = yield* evaluate(low.x - 2 * width);
    const right = yield* evaluate(high.x + 2 * width);
    return left !== undefined && right !== undefined &&
      (left < 0) === (low.y < 0) && (right < 0) === (high.y < 0) &&
      Math.abs(left) < Math.abs(low.y) && Math.abs(right) < Math.abs(high.y);
  }

  /** Whether a lone zero sample between values of opposite sign is a crossing: the values beside it must fall away to it. */
  function* crossesAt(x: number, before: Point, after: Point): Generator<void, number | 'break' | 'unresolved'> {
    const e = Math.min(x - before.x, after.x - x) * 2 ** -20;
    const left = yield* evaluate(x - e);
    const right = yield* evaluate(x + e);
    if (left === undefined || right === undefined) {
      return numericalFailures.has(x - e) || numericalFailures.has(x + e) ? 'unresolved' : 'break';
    }
    const bound = (fn.rounding ? 0.2 : 0.1) * Math.min(Math.abs(before.y), Math.abs(after.y));
    if (Math.abs(left) <= bound && Math.abs(right) <= bound) return x;
    // Pair differences have a separate flat/rounding analysis in point discovery.
    if (!fn.rounding) return 'break';
    const rounding = yield* fn.rounding(x, budget);
    if (typeof rounding === 'number' && Math.max(Math.abs(left), Math.abs(right)) <= 2 * rounding) {
      const candidate = yield* roundedZero(x, before.x, after.x);
      return candidate?.kind === 'root' ? candidate.x : candidate?.kind ?? 'unresolved';
    }
    return (yield* twoLevels({ x: x - e, y: left }, { x: x + e, y: right }, [1, 2, 4, 16]))
      ? 'break' : 'unresolved';
  }

  /**
   * Whether the lowest |f| that was found (`found`) is a touch of zero: the bar f must meet to be taken for a root, or null.
   * Where f is exactly zero it is one. Otherwise |f| has to reach zero to within what evaluating it leaves over, and that is
   * read off f itself, not off a size of one. |f| is looked at on each side at 32, 64 and 96 spacings of doubles from the
   * minimum, far enough that a corner (3 |x - 9|) or a vertex (a (x - r)^2) is what it looks like and the rounding noise of an
   * expanded polynomial is not. The line through the nearest two samples of a side is carried back to the minimum; a corner
   * lying between two doubles puts its two lines off by as much each way (|x + 1| at -1 + 1e-16: 1e-16 above zero from one
   * side and the same below it from the other), so their mean is where |f| is at the corner, and it must be zero to within
   * three times how far the third sample of each side is from its line (the noise, or the curvature) and `touchEpsilons`
   * rounding errors of the largest sample. So `3 |x - 9| + 1e-14` is not a touch whatever the size of the numbers (the lines
   * meet at 1e-14 and nothing wanders), `|x^2 - 2|` at its irrational corner is (they meet at zero, to within noise), and
   * multiplying f by a constant changes neither.
   */
  function* touchLimit(found: Point): Generator<void, number | null> {
    if (found.y === 0) return 0;
    const spacing = Math.max(Math.abs(found.x) * 2 ** -52, dx * 2 ** -52);
    let apex = 0;
    let room = 0;
    let largest = Math.abs(found.y);
    for (const side of [-1, 1]) {
      const levels: number[] = [];
      for (const k of TOUCH_REACH) {
        const y = yield* evaluate(found.x + side * k * spacing);
        if (y === undefined) return null;
        levels.push(Math.abs(y));
      }
      const [near, middle, far] = levels as [number, number, number];
      apex += (2 * near - middle) / 2;
      room += 3 * Math.abs(far - 2 * middle + near);
      largest = Math.max(largest, near, middle, far);
    }
    room += SAMPLING.touchEpsilons * Number.EPSILON * largest;
    return apex <= room ? Math.max(Math.abs(found.y), room) : null;
  }

  /** The smallest |f| on `[lo, hi]` by golden-section search, or undefined where the curve has no value. */
  function* lowest(lo: number, hi: number): Generator<void, Point | undefined> {
    const ratio = (Math.sqrt(5) - 1) / 2;
    let a = lo;
    let b = hi;
    let c = b - ratio * (b - a);
    let d = a + ratio * (b - a);
    const fc = yield* evaluate(c);
    const fd = yield* evaluate(d);
    if (fc === undefined || fd === undefined) return undefined;
    const seen: Point[] = [{ x: c, y: fc }, { x: d, y: fd }];
    let valueC = Math.abs(fc);
    let valueD = Math.abs(fd);
    let best: Point = valueC <= valueD ? { x: c, y: fc } : { x: d, y: fd };
    for (let probe = 0; probe < SAMPLING.touchProbes; probe += 1) {
      // The bracket has narrowed to adjacent doubles: nothing is left to search.
      if (!(a < c && c < d && d < b)) break;
      if (valueC < valueD) {
        b = d; d = c; valueD = valueC;
        c = b - ratio * (b - a);
        const y = yield* evaluate(c);
        if (y === undefined) return undefined;
        seen.push({ x: c, y });
        valueC = Math.abs(y);
        if (valueC < Math.abs(best.y)) best = { x: c, y };
      } else {
        a = c; c = d; valueC = valueD;
        d = a + ratio * (b - a);
        const y = yield* evaluate(d);
        if (y === undefined) return undefined;
        seen.push({ x: d, y });
        valueD = Math.abs(y);
        if (valueD < Math.abs(best.y)) best = { x: d, y };
      }
      if (Math.abs(best.y) <= 0) break;
    }
    // The minimum can sit exactly between the last two doubles the search reached (3 |x - 9| at 9, abs(exp(x) - 3) at ln 3, whose two
    // best samples are 4e-16 and 9e-16 from it): the double between the two best samples is looked at, and kept if it is lower.
    if (best.y !== 0) {
      let second: Point | undefined;
      for (const point of seen) if (point.x !== best.x && (second === undefined || Math.abs(point.y) < Math.abs(second.y))) second = point;
      if (second !== undefined) {
        const middle = best.x + (second.x - best.x) / 2;
        if (middle !== best.x && middle !== second.x) {
          const y = yield* evaluate(middle);
          if (y !== undefined && Math.abs(y) < Math.abs(best.y)) best = { x: middle, y };
        }
      }
    }
    return best;
  }

  const xs: number[] = [];
  const ys: (number | undefined)[] = [];
  /** The samples so far, joined where the curve does not leap past the whole view. */
  const chords = (xs: readonly number[], ys: readonly (number | undefined)[]): Curve => {
    const pieces: number[][] = [];
    let last: number | undefined;
    for (let column = 0; column <= columns; column += 1) {
      if (!(column in xs)) continue;
      const y = ys[column];
      if (y !== undefined) {
        if (last === undefined || Math.abs(pixel(y) - pixel(last)) > spec.height) pieces.push([]);
        pieces[pieces.length - 1]!.push(xs[column]!, y);
      }
      last = y;
    }
    return { id: fn.id, label: fn.label, segments: pieces, roots: [], rootsLimited: false, breaks: [], unresolved: [], zeroSpans: [], coarse: false, growing: true, failure: null };
  };

  try {
    let perEval = 1;
    let shownAt = budget.remaining;
    for (const stride of grow ? [SAMPLING.firstStride, 1] : [1]) {
      for (let next = 0; next <= columns; next = next < columns ? Math.min(columns, next + stride) : next + 1) {
        if (next in xs) continue;
        const x = next === columns ? view.xMax : view.xMin + next * dx;
        const before = budget.remaining;
        ys[next] = yield* evaluate(x);
        xs[next] = x;
        perEval = Math.max(perEval, before - budget.remaining);
        if (grow && stride > 1 && shownAt - budget.remaining >= LIMITS.plotPieceSteps) {
          shownAt = budget.remaining;
          grow(chords(xs, ys), false);
        }
      }
      if (!grow || stride === 1) continue;
      const first = chords(xs, ys);
      if (rough) {
        allowance.remaining = budget.remaining;
        return first;
      }
      grow(first, true);
    }
    const pixels = ys.map(y => (y === undefined ? undefined : pixel(y)));
    // Second difference at a column, in pixels: how far the curve bends there. Undefined neighbours count as straight.
    const bendAt = (column: number): number => {
      const before = pixels[column - 1];
      const here = pixels[column];
      const after = pixels[column + 1];
      return before === undefined || here === undefined || after === undefined ? 0 : Math.abs(before - 2 * here + after);
    };
    // The bend of an interval is the largest at its ends and their outer neighbours: the bend at the ends alone is
    // zero at an inflection, which can sit at both ends of an interval that still curves between them. The first
    // and last columns have no outer neighbour on one side, so they borrow the nearest bend inside.
    const bend = (column: number): number => bendAt(clamp(column, 1, columns - 1));
    /** The neighbourhood of the interval is smooth and far off one side of the view: nothing in it can show, so it costs nothing. */
    const offscreen = (column: number): boolean => {
      const near: number[] = [];
      for (let at = column - 2; at <= column + 1; at += 1) {
        const y = ys[clamp(at, 0, columns)];
        if (y === undefined) return false;
        near.push(y);
      }
      if (!(near.every(y => y > above) || near.every(y => y < below))) return false;
      const sizes = near.map(Math.abs);
      return Math.max(...sizes) <= 8 * Math.min(...sizes);
    };

    sampled = true;
    // Which columns are refined is known from the samples alone, so the allowance of each is paced against the columns
    // that really are still to come, not a guess at their number: a lone pole gets all of `columnWork`.
    const whole: number[] = []; // columns with a value at both ends
    for (let column = 1; column <= columns; column += 1) {
      if (ys[column - 1] !== undefined && ys[column] !== undefined) whole.push(column);
      if (ys[column - 1] !== undefined || ys[column] !== undefined) consideredColumns += 1;
    }
    // A few evenly spaced columns are looked at closely even where the samples look smooth: a function that changes
    // faster than a column can pass every sample at the same phase (tan at x = 250000 k), and the audit is what shows it.
    // They are spread over the columns that have values, so a function defined on a few columns is audited there.
    const auditStride = Math.max(1, Math.floor(whole.length / 24));
    const isAudited = new Array<boolean>(columns + 1).fill(false);
    whole.forEach((column, index) => { if ((index + 1) % auditStride === 0) isAudited[column] = true; });
    const isBent = new Array<boolean>(columns + 1).fill(false);
    const toCome = new Array<number>(columns + 2).fill(0);
    for (const column of whole) {
      isBent[column] = Math.max(bend(column - 2), bend(column - 1), bend(column), bend(column + 1)) > SAMPLING.curvaturePx && !offscreen(column);
    }
    for (let column = columns; column >= 1; column -= 1) {
      const edge = (ys[column - 1] === undefined) !== (ys[column] === undefined);
      toCome[column] = toCome[column + 1]! + (isBent[column] || edge ? 1 : isAudited[column] ? SAMPLING.auditWeight : 0);
    }
    /** What the first pass has left, spread over a quarter of the columns still to refine (most settle in a few samples and hand their share on), at what a sample has cost so far. */
    const shareAt = (column: number): number => grow ? SAMPLING.columnWork :
      Math.floor(budget.remaining / (Math.max(2, toCome[column]! * SAMPLING.refiningShare) * perEval * 1.25));
    // Roughness that is already past what `coarse` needs cannot be undone by the columns to come: the rest is not refined.
    const hopeless = Math.max(8, Math.ceil(consideredColumns * SAMPLING.coarseShare));
    // The audited columns come first, and only to be judged: if half of them or more cannot be followed, the curve is too
    // coarse to say anything about, and nothing else is worked out (no root or break is listed, and nothing is drawn).
    const audited = whole.filter(column => isAudited[column]);
    const needed = Math.min(4, consideredColumns);
    if (audited.length >= needed && audited.length > 0) {
      let rough = 0;
      let looked = 0;
      try {
        for (const column of audited) {
          const share = shareAt(column);
          if (share < 1) break;
          const result = yield* refine({ xa: xs[column - 1]!, ya: ys[column - 1]!, xb: xs[column]!, yb: ys[column]! }, clamp(Math.min(share, 24), 0, SAMPLING.columnWork), true);
          looked += 1;
          if (result) rough += 1;
        }
      } catch (error) {
        if (!(error instanceof Starved)) throw error;
      }
      // What the trial drew or listed is not kept: the columns are refined again, in order, below.
      segments = [];
      breaks.length = 0;
      unresolved.length = 0;
      current = null;
      if (looked >= needed && rough >= looked * SAMPLING.coarseShare) {
        allowance.remaining = total - (firstPass - sampling.remaining);
        return { id: fn.id, label: fn.label, segments: [], roots: [], rootsLimited: false, breaks: [], unresolved: [], zeroSpans: [], coarse: true, failure: null };
      }
    }
    if (ys[0] !== undefined) emit(xs[0]!, ys[0]);
    for (let column = 1; column <= columns; column += 1) {
      const xa = xs[column - 1]!, xb = xs[column]!;
      const ya = ys[column - 1], yb = ys[column];
      if (roughColumns >= hopeless) starved = true;
      try {
        if (ya !== undefined && yb !== undefined) {
          const bent = isBent[column]!;
          const isAudit = isAudited[column]!;
          if (bent || isAudit) {
            const share = shareAt(column);
            if (starved || share < 1) throw new Starved();
            const rough = yield* refine({ xa, ya, xb, yb }, clamp(bent ? share : Math.min(share, 40), 0, SAMPLING.columnWork), isAudit);
            if (rough) roughColumns += 1;
            if (isAudit) { audits += 1; if (rough) roughAudits += 1; }
          } else {
            emit(xb, yb);
          }
        } else if (ya !== undefined) {
          // The defined part of a column that ends at an undefined x is refined like any other interval.
          const share = shareAt(column);
          if (starved || share < 1) throw new Starved();
          const edge = yield* boundary(xa, ya, xb);
          if (edge.x > xa && (yield* refine({ xa, ya, xb: edge.x, yb: edge.y }, clamp(share, 0, SAMPLING.columnWork), true, true))) roughColumns += 1;
          if (edge.numerical) { current = null; unsure(edge.x); }
          else breakAt(edge.x);
        } else if (yb !== undefined) {
          const share = shareAt(column);
          if (starved || share < 1) throw new Starved();
          const edge = yield* boundary(xb, yb, xa);
          if (edge.numerical) { current = null; unsure(edge.x); }
          else breakAt(edge.x);
          emit(edge.x, edge.y);
          if (edge.x < xb && (yield* refine({ xa: edge.x, ya: edge.y, xb, yb }, clamp(share, 0, SAMPLING.columnWork), true, true))) roughColumns += 1;
        }
      } catch (error) {
        if (!(error instanceof Starved)) throw error;
        // The steps are gone: the rest of the curve is the chords between its samples, and says so. Its sign changes are
        // still checked in the second pass, so a chord across a root stays whole and one across a pole does not.
        starved = true;
        if (ya !== undefined || yb !== undefined) roughColumns += 1;
        if (ya !== undefined && yb !== undefined) {
          if ((ya < 0) !== (yb < 0) && ya !== 0 && yb !== 0) {
            // A sign change is checked in the second pass, which bisects it and either finds the root, cuts at a pole or
            // jump, or withholds the edge and lists the place there.
            emit(xb, yb);
          } else {
            // The interval was not refined: the curve may do anything inside it. It is listed, and the piece ends at xa and
            // starts again at xb, so nothing is drawn across it.
            unsure(xa + (xb - xa) / 2);
            current = null;
            emit(xb, yb);
          }
        } else if (yb !== undefined) {
          unsure(xa + (xb - xa) / 2);
          current = null;
          emit(xb, yb);
        } else if (ya !== undefined) {
          unsure(xa + (xb - xa) / 2);
          current = null;
        }
      }
    }

    // Second pass: every sign change is checked before it is believed. What the first pass left over, and the share
    // it was not allowed to touch, pays for it; if that runs out the remaining sign changes are listed as unchecked,
    // and nothing is drawn across them.
    second = true;
    budget = checking;
    checking.remaining = total - (firstPass - sampling.remaining);
    current = null;
    // Near a pole several finest intervals each end a piece, leaving slivers a sixty-fourth of a column wide or less
    // between the breaks. They are invisible and only add noise, so they go; the breaks themselves are kept.
    const sliver = (segment: readonly number[]): boolean => segment.length < 4 || segment[segment.length - 2]! - segment[0]! < dx / 64;
    const pieces = segments.filter(segment => !sliver(segment));
    segments = [];
    // Coarse is certain already: no root is listed, so no sign change is bisected.
    const hopelessNow = roughColumns >= hopeless;
    const roots: number[] = [];
    const zeroSpans: [number, number][] = [];
    let rootsLimited = false;
    let checked = !hopelessNow;
    let touches = 0;
    /**
     * Snaps `raw` to the nearest column unit (a tenth of a column or less, 0 included) when f at that value passes the same
     * acceptance rule (|f| within `bar`): tan(x) crosses at -3e-21 and reads 0, 1 - cos(x) touches at 1.8e-9 and reads 0, and
     * 1e8 (x - 1e-11) keeps its root, because f(0) is far from zero. The snap is never further than one column unit.
     */
    function* snap(raw: number, bar: number): Generator<void, number> {
      // The coordinate that is returned is the one that is checked: after the rounding of `tidy`, f there meets the rule, and
      // it is no further than a column unit from the root that was found.
      const near = tidy(Math.round(raw / unit) * unit || 0);
      if (near === raw || Math.abs(near - raw) > unit) return raw;
      try {
        const y = yield* evaluate(near);
        return y !== undefined && Math.abs(y) <= bar ? near : raw;
      } catch (error) {
        if (!(error instanceof Exhausted)) throw error;
        return raw;
      }
    }
    /** The column unit nearest `raw`, when it lies within `[lo, hi]` and f there is exactly zero; otherwise null. */
    function* zeroNear(raw: number, lo: number, hi: number): Generator<void, number | null> {
      const at = tidy(Math.round(raw / unit) * unit || 0);
      if (at < lo || at > hi || Math.abs(at - raw) > unit) return null;
      const y = yield* evaluate(at);
      return y === 0 ? at : null;
    }
    function* addRoot(found: number, bar: number): Generator<void> {
      const x = yield* snap(found, bar);
      if (roots.some(root => Math.abs(root - x) <= dx / 8)) return;
      if (roots.length >= SAMPLING.maxRoots) rootsLimited = true;
      else roots.push(x);
    }
    /** Runs a step-consuming check, or says the steps ran out: what it would have decided stays unchecked. */
    function* guarded<T>(job: Generator<void, T>, at: number): Generator<void, T | null> {
      try {
        return yield* job;
      } catch (error) {
        if (!(error instanceof Exhausted)) throw error;
        checked = false;
        unsure(at);
        return null;
      }
    }
    for (const piece of pieces) {
      const n = piece.length / 2;
      const px = (k: number): number => piece[2 * k]!;
      const py = (k: number): number => piece[2 * k + 1]!;
      let out: number[] = [px(0), py(0)];
      const withhold = (k: number): void => {
        // End the drawn piece before point k and start the next at it: nothing is drawn across the interval before k.
        segments.push(out);
        out = [px(k), py(k)];
      };
      for (let k = 0; k < n; k += 1) {
        const yk = py(k);
        if (yk === 0) {
          let last = k;
          while (last + 1 < n && py(last + 1) === 0) last += 1;
          if (last > k) {
            // A stretch of exact zeros is a stretch, not a root at its first sample.
            zeroSpans.push([yield* snap(px(k), rootBar), yield* snap(px(last), rootBar)]);
            for (let m = k + 1; m <= last; m += 1) out.push(px(m), py(m));
            k = last;
          } else {
            const before = k > 0 ? py(k - 1) : 0;
            const after = k + 1 < n ? py(k + 1) : 0;
            if (before !== 0 && after !== 0 && (before < 0) !== (after < 0)) {
              // A zero between values of opposite sign is a crossing only if the curve falls away to it on both sides.
              const verdict = !checked ? null : yield* guarded(crossesAt(px(k), { x: px(k - 1), y: before }, { x: px(k + 1), y: after }), px(k));
              if (typeof verdict === 'number') yield* addRoot(verdict, rootBar);
              else if (verdict === 'break') breakAt(px(k)); // a jump through zero: the curve is cut there
              else unsure(px(k));
              if (typeof verdict !== 'number' && k + 1 < n) {
                // Cut at the zero: the left piece ends on it, the right starts on it.
                segments.push(out);
                out = [px(k), yk];
              }
            } else if (before !== 0 && after !== 0) {
              // An isolated zero sample between two values of one sign: the curve touches zero there. It is judged by the touch
              // allowance, not the crossing tolerance, so it moves (to 0, say) only where f is zero to within rounding there.
              const limit = SAMPLING.touchEpsilons * Number.EPSILON * Math.max(Math.abs(before), Math.abs(after));
              yield* addRoot(px(k), limit);
            } else {
              yield* addRoot(px(k), rootBar);
            }
          }
        } else if (k > 0 && k + 1 < n && touches < SAMPLING.maxTouches && checked) {
          // A local minimum of |f| between two same-signed neighbours may touch zero between the samples.
          const a0 = Math.abs(py(k - 1)), a1 = Math.abs(yk), a2 = Math.abs(py(k + 1));
          if ((py(k - 1) < 0) === (yk < 0) && (py(k + 1) < 0) === (yk < 0) && a1 <= a0 && a1 <= a2 && py(k - 1) !== 0 && py(k + 1) !== 0) {
            const x0 = px(k - 1), x1 = px(k), x2 = px(k + 1);
            const f01 = (a1 - a0) / (x1 - x0), f12 = (a2 - a1) / (x2 - x1);
            const c = (f12 - f01) / (x2 - x0);
            const slope = f01 + c * (x1 - x0);
            const vertex = c > 0 ? a1 - slope * slope / (4 * c) : a1;
            const near = a1 * scale <= 1.5 || (c > 0 && vertex <= 0.25 * a1 && Math.abs(slope / (2 * c)) <= x2 - x0);
            // A steep corner can look like two straight sides whose extrapolated intersection
            // is near zero even when a quadratic through the samples has a high minimum.
            const corner = Math.min(-f01, f12) * Math.min(x1 - x0, x2 - x1) >= 0.25 * a1;
            if ((near || corner) && !roots.some(root => Math.abs(root - x1) <= 2 * dx)) {
              touches += 1;
              const found = yield* guarded(lowest(x0, x2), x1);
              const limit = found ? yield* guarded(touchLimit(found), found.x) : null;
              if (found && limit !== null && limit !== undefined) yield* addRoot(found.x, limit);
              else if (found) {
                // Cancellation can leave the same small residual at every double beside the minimum (x^2 - 6x + 9 at 3, exp(x) - 1 - x at 0),
                // which reads as an offset: the column unit nearest the minimum is a touch if f there is exactly zero.
                const exact = yield* guarded(zeroNear(found.x, x0, x2), found.x);
                if (exact !== null && exact !== undefined) yield* addRoot(exact, 0);
              }
            }
          }
        }
        if (k + 1 >= n) break;
        // The edge from point k to point k + 1.
        const x0 = px(k), y0 = py(k), x1 = px(k + 1), y1 = py(k + 1);
        if (y0 !== 0 && y1 !== 0 && (y0 < 0) !== (y1 < 0)) {
          let outcome: Crossing | null = null;
          if (checked) outcome = yield* guarded(crossing({ x: x0, y: y0 }, { x: x1, y: y1 }, roots.length < SAMPLING.maxRoots), x0 + (x1 - x0) / 2);
          else unsure(x0 + (x1 - x0) / 2);
          if (outcome?.kind === 'root') {
            yield* addRoot(outcome.x, rootBar);
          } else if (outcome?.kind === 'break') {
            // A pole or a jump inside what looked like a straight edge: end the piece before it, start the next after it.
            const { low, high } = outcome;
            if (low.x > out[out.length - 2]!) out.push(low.x, low.y);
            segments.push(out);
            breakAt(outcome.at);
            out = [high.x, high.y];
            if (high.x < x1) out.push(x1, y1);
            continue;
          } else {
            // A sign change that could not be settled: it may hide a pole, so nothing is drawn across it.
            if (outcome) unsure(x0 + (x1 - x0) / 2);
            withhold(k + 1);
            continue;
          }
        }
        out.push(x1, y1);
      }
      segments.push(out);
    }
    segments = segments.filter(segment => !sliver(segment));
    roots.sort((a, b) => a - b);
    unresolved.sort((a, b) => a - b);
    // Use the end of each ill-conditioned run next to trustworthy samples. Refine its boundary
    // when a column spans it, without borrowing another function's budget.
    const illConditioned: number[] = [];
    const illRuns: { first: number; last: number }[] = [];
    for (const place of illPlaces.sort((a, b) => a - b)) {
      const run = illRuns[illRuns.length - 1];
      if (run && place - run.last <= 2 * dx) run.last = place;
      else illRuns.push({ first: place, last: place });
    }
    const known = [...trustworthy, ...xs.filter((_, index) => ys[index] !== undefined)].sort((a, b) => a - b);
    let at = 0;
    for (const run of illRuns) {
      while (at < known.length && known[at]! < run.first) at += 1;
      const left = known[at - 1];
      while (at < known.length && known[at]! <= run.last) at += 1;
      const right = known[at];
      const useLeft = left !== undefined && (right === undefined || run.first - left <= right - run.last);
      let bad = useLeft ? run.first : run.last;
      let good = useLeft ? left : right;
      if (good !== undefined) {
        try {
          for (let probe = 0; probe < 16; probe += 1) {
            const mid: number = (bad + good) / 2;
            if (mid === bad || mid === good) break;
            const value = yield* evaluate(mid);
            if (value === undefined) bad = mid;
            else good = mid;
          }
        } catch (error) {
          if (!(error instanceof Exhausted)) throw error;
        }
      }
      // A hole surrounded by inaccurate values still breaks the curve if the rounded
      // coordinate is in the unreliable run and evaluation confirms a domain failure there.
      const centre = tidy(Math.round(((run.first + run.last) / 2) / unit) * unit);
      if (run.first - unit < centre && centre < run.last + unit &&
        view.xMin < centre && centre < view.xMax && !numericalFailures.has(centre)) {
        try {
          const value = yield* evaluate(centre);
          if (value === undefined && !numericalFailures.has(centre)) breakAt(centre);
        } catch (error) {
          if (!(error instanceof Exhausted)) throw error;
        }
      }
      if (illConditioned.length < SAMPLING.maxUnresolved) {
        illConditioned.push(tidy(bad));
        unsure(bad);
      }
    }
    unresolved.sort((a, b) => a - b);
    const distinctUnresolved = unresolved.filter((x, index) => index === 0 || x - unresolved[index - 1]! > 2 * dx);
    breaks.sort((a, b) => a - b);
    const distinctBreaks = breaks.filter((x, index) => index === 0 || x - breaks[index - 1]! > 2 * dx);
    allowance.remaining = checking.remaining;
    // Too coarse to say anything about roots or breaks: nothing is listed rather than something invented.
    const coarse = consideredColumns > 0
      && (roughColumns >= Math.max(needed, consideredColumns * SAMPLING.coarseShare) || (audits >= needed && roughAudits >= audits * SAMPLING.coarseShare));
    return {
      id: fn.id, label: fn.label, segments: coarse ? [] : segments, roots: coarse ? [] : roots, rootsLimited: coarse ? false : rootsLimited,
      breaks: coarse ? [] : distinctBreaks, unresolved: distinctUnresolved, ...(illConditioned.length ? { illConditioned } : {}), zeroSpans: coarse ? [] : zeroSpans, coarse, failure: null
    };
  } catch (error) {
    allowance.remaining = 0;
    if (error instanceof Abandon) {
      const drawn = chords(xs, ys);
      if (grow && drawn.segments.length) return { ...drawn, cut: true };
      return { id: fn.id, label: fn.label, segments: [], roots: [], rootsLimited: false, breaks: [], unresolved: [], zeroSpans: [], coarse: false, failure: error.failure };
    }
    throw error;
  }
}
