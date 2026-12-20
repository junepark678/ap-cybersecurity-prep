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
 * of a pixel of the chord. Where the curve has no value (a failure of the core) the sample is undefined, and where an
 * interval still steps by more than half a pixel after the finest halving (28 of them), the curve has a pole or a
 * jump. Both end one piece and start another: the pieces are never joined, so nothing is drawn across an undefined
 * point. The domain's edge is found by bisection to a sixteen-thousandth of a column. An interval the allowance
 * could not settle is never declared a break (that is for the finest depth only): it is drawn as the chord, and
 * listed as unresolved if it is off by more than two pixels. A function that is unresolved in a fifth of its columns
 * is `coarse`: its roots and breaks are not listed at all, because they would be invented.
 *
 * Roots are the sign changes between neighbouring samples of one piece, each checked before it is believed: the
 * bracket is bisected, and the crossing counts only if the smallest |f| seen falls to a millionth of the larger end
 * value. A pole or a jump has no such residual (ADR 0004 section 4: do not treat a pole as a crossing), so the
 * piece is cut there instead. Poles and jumps too small for a column to show are found this way.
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
  /** A remaining step between the two ends of the finest interval that counts as a jump or pole, in pixels. */
  jumpPx: 0.5,
  /** Most midpoint evaluations for one column; fewer when the function's steps would not last. */
  columnWork: 160,
  /** An interval left unrefined that is still this far, in pixels, from its chord is listed as unresolved. */
  unresolvedPx: 2,
  /** Roots reported per function. */
  maxRoots: 32,
  /** Most pixel columns sampled, however wide the plot. */
  maxColumns: 4000,
  /** A pixel value is never beyond this: an enormous y stays finite, so differences of pixel values stay meaningful. */
  pixelClamp: 1e300,
  /** A sign change is a root when bisection brings |f| below this share of the larger end value. */
  rootResidual: 1e-6,
  /** Bisection probes for one sign change (adjacent doubles are reached long before). */
  rootProbes: 64,
  /** Share of the columns still to come that is assumed to need refining, when dividing up what is left of the steps. */
  refiningShare: 0.25,
  auditWeight: 0.25,
  /** Share of a function's steps the first pass may spend; the rest checks sign changes. */
  samplingShare: 0.7,
  /** Unresolved places listed per function. */
  maxUnresolved: 32,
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
  /** Connected pieces, each a flat list `[x0, y0, x1, y1, ...]` in math coordinates. No piece spans a break. */
  readonly segments: readonly (readonly number[])[];
  /** Ascending x of the roots inside the view; at most `SAMPLING.maxRoots`. Empty when the curve is `coarse`. */
  readonly roots: readonly number[];
  readonly rootsLimited: boolean;
  /** Ascending x, inside the view, where the curve ends or starts at an undefined point, a pole or a jump. */
  readonly breaks: readonly number[];
  /** Ascending x of places the sampling could not settle (too fine for a column, or not checked): drawn as chords. */
  readonly unresolved: readonly number[];
  /** True when so many columns are unresolved that no root or break is listed: the sampling is too coarse. */
  readonly coarse: boolean;
  /** Set when the function could not be drawn at all (its step budget ran out); then `segments` is empty. */
  readonly failure: Failure | null;
}

class Abandon extends Error {
  constructor(readonly failure: Failure) { super(failure.message); }
}

/** The second pass ran out of steps: the rest of the sign changes stay unchecked. */
class Exhausted extends Error {}

/** The first pass ran out of steps after every column was sampled: the rest of the curve is drawn as the chords it has. */
class Starved extends Error {}

interface Point { readonly x: number; readonly y: number }
interface Interval { readonly xa: number; readonly ya: number; readonly xb: number; readonly yb: number }
type Leaf = Interval & { readonly tag: 'ok' | 'weak' | 'jump' | 'hole'; readonly hole?: number };

type Crossing =
  | { readonly kind: 'root'; readonly x: number }
  | { readonly kind: 'break'; readonly low: Point; readonly high: Point; readonly at: number };

/**
 * Samples `fn` over the view. `allowance` is the function's step budget (default `LIMITS.plotFunctionSteps`); what it
 * has left on return is what the function did not spend, so a job can share one total among its functions.
 */
export function* sampleFunction(
  fn: PlottableFunction, spec: SampleSpec, allowance: Budget = { remaining: LIMITS.plotFunctionSteps }
): Generator<void, Curve> {
  const total = allowance.remaining;
  const sampling: Budget = { remaining: Math.floor(total * SAMPLING.samplingShare) };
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

  let segments: number[][] = [];
  const breaks: number[] = [];
  const unresolved: number[] = [];
  const weak = new Set<number>();
  let roughColumns = 0;
  let definedColumns = 0;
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
  const unsure = (x: number): void => {
    if (!(x >= view.xMin && x <= view.xMax) || unresolved.length >= SAMPLING.maxUnresolved) return;
    const last = unresolved[unresolved.length - 1];
    if (last === undefined || Math.abs(x - last) > 2 * dx) unresolved.push(tidy(x));
  };

  function* evaluate(x: number): Generator<void, number | undefined> {
    const result = yield* fn.evaluate(x, budget);
    if (typeof result === 'number') return result;
    if (result.code === 'budgetExceeded') throw second ? new Exhausted() : sampled ? new Starved() : new Abandon(result);
    return undefined;
  }

  /** The point of the defined side nearest to the undefined point `xu`, found by bisection from the defined point. */
  function* boundary(xd: number, yd: number, xu: number): Generator<void, Point> {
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
    return { x: low, y: lowY };
  }

  /** Ends the current piece at the last defined point before `xHole` and starts the next at the first one after it. */
  function* across(xa: number, ya: number, xb: number, yb: number, xHole: number): Generator<void> {
    const left = yield* boundary(xa, ya, xHole);
    if (left.x > xa) emit(left.x, left.y);
    breakAt(left.x);
    const right = yield* boundary(xb, yb, xHole);
    breakAt(right.x);
    if (right.x < xb) emit(right.x, right.y);
    emit(xb, yb);
  }

  /**
   * How far, in pixels, the midpoint value `ym` is from the chord of the interval: what is lost by drawing the interval
   * straight. Zero for a curve far outside the view on one side and not turning: nothing there can be seen.
   */
  const errorOf = ({ ya, yb }: Interval, ym: number): number => {
    // A value that changes by more than a factor of eight across one interval may be heading for a pole, so it is
    // looked at more closely (a polynomial or exponential far outside the view changes slowly from column to column).
    const sizes = [Math.abs(ya), Math.abs(ym), Math.abs(yb)];
    const slow = Math.max(...sizes) <= 8 * Math.min(...sizes);
    const far = slow && ((ya > above && yb > above && ym > above && ym <= Math.max(ya, yb))
      || (ya < below && yb < below && ym < below && ym >= Math.min(ya, yb)));
    return far ? 0 : Math.abs(pixel(ym) - (pixel(ya) + pixel(yb)) / 2);
  };

  /** The finest interval: a step this big between its ends is a pole or a jump, not a curve. */
  const finest = (interval: Interval): Leaf => {
    const { ya, yb } = interval;
    // A pole whose two sides run off the same way has no step between its ends (both are clamped), but no
    // continuous curve is still far outside the view after 28 halvings that each failed to flatten it.
    const diverging = (ya > above && yb > above) || (ya < below && yb < below);
    return { ...interval, tag: diverging || Math.abs(pixel(yb) - pixel(ya)) > SAMPLING.jumpPx ? 'jump' : 'ok' };
  };

  /**
   * Refines one column with at most `allow` midpoint evaluations, worst interval first, then appends its points in
   * order. An interval the allowance did not reach is drawn as its chord; it is listed as unresolved only if that chord
   * is far off, and never declared a break.
   */
  function* refine(whole: Interval, allow: number): Generator<void, boolean> {
    const leaves: Leaf[] = [];
    // A binary heap on error, the largest on top: `open` holds the intervals whose midpoint is known and too far from the chord.
    const open: { interval: Interval; depth: number; error: number; middle: number; ym: number }[] = [];
    const sift = (at: number): void => {
      for (let child = at; child > 0;) {
        const parent = (child - 1) >> 1;
        if (open[parent]!.error >= open[child]!.error) break;
        [open[parent], open[child]] = [open[child]!, open[parent]!];
        child = parent;
      }
    };
    const take = (): (typeof open)[number] => {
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
    /** Looks at the midpoint of `interval`: a leaf at once if it is settled, undefined or cannot be halved, else waiting in the heap. */
    function* look(interval: Interval, depth: number): Generator<void> {
      const middle = interval.xa + (interval.xb - interval.xa) / 2;
      if (depth >= SAMPLING.maxDepth || !(middle > interval.xa && middle < interval.xb)) {
        leaves.push(finest(interval));
        return;
      }
      used += 1;
      const ym = yield* evaluate(middle);
      if (ym === undefined) { leaves.push({ ...interval, tag: 'hole', hole: middle }); return; }
      const error = errorOf(interval, ym);
      if (error <= SAMPLING.chordPx) { leaves.push({ ...interval, tag: 'ok' }); return; }
      // The midpoint value is kept with the interval: halving it needs no second evaluation of the same x.
      open.push({ interval, depth, error, middle, ym });
      sift(open.length - 1);
    }
    yield* look(whole, 0);
    while (open.length > 0 && used + 2 <= allow) {
      const { interval, depth, middle, ym } = take();
      yield* look({ xa: interval.xa, ya: interval.ya, xb: middle, yb: ym }, depth + 1);
      yield* look({ xa: middle, ya: ym, xb: interval.xb, yb: interval.yb }, depth + 1);
    }
    for (const { interval, error } of open) leaves.push({ ...interval, tag: error > SAMPLING.unresolvedPx ? 'weak' : 'ok' });
    leaves.sort((a, b) => a.xa - b.xa);
    for (const leaf of leaves) {
      if (leaf.tag === 'hole') {
        yield* across(leaf.xa, leaf.ya, leaf.xb, leaf.yb, leaf.hole!);
        continue;
      }
      if (leaf.tag === 'jump') breakAt(leaf.xa + (leaf.xb - leaf.xa) / 2);
      if (leaf.tag === 'weak') {
        weak.add(leaf.xb);
        unsure(leaf.xa + (leaf.xb - leaf.xa) / 2);
      }
      emit(leaf.xb, leaf.yb);
    }
    // A column that ends in a jump, or in a place it could not settle, is one the sampling cannot follow.
    return leaves.some(leaf => leaf.tag === 'jump' || leaf.tag === 'weak');
  }

  /**
   * Bisects a sign change. A crossing is a root only if the smallest |f| seen is within `SAMPLING.rootResidual` of the
   * larger end value; a pole, whose |f| grows as the bracket shrinks, or a jump, whose |f| never drops below half its
   * height, is a break. A probe with no value is a break too.
   */
  function* crossing(a: Point, b: Point, precise: boolean): Generator<void, Crossing> {
    let low = a;
    let high = b;
    let best = Math.abs(a.y) <= Math.abs(b.y) ? a : b;
    const bar = SAMPLING.rootResidual * Math.max(Math.abs(a.y), Math.abs(b.y));
    for (let probe = 0; probe < SAMPLING.rootProbes; probe += 1) {
      if (!precise && Math.abs(best.y) <= bar) break;
      // Thirty halvings of a smooth bracket leave under a billionth of the end value; a residual still above a
      // thousandth is not on its way down.
      if (probe >= 30 && Math.abs(best.y) > 1e-3 * Math.max(Math.abs(a.y), Math.abs(b.y))) break;
      const x = low.x + (high.x - low.x) / 2;
      if (x === low.x || x === high.x) break;
      const y = yield* evaluate(x);
      if (y === undefined) return { kind: 'break', low, high, at: x };
      if (y === 0) return { kind: 'root', x };
      const here = { x, y };
      if (Math.abs(y) < Math.abs(best.y)) best = here;
      if ((y < 0) === (low.y < 0)) low = here;
      else high = here;
    }
    if (Math.abs(best.y) <= bar) return { kind: 'root', x: best.x };
    return { kind: 'break', low, high, at: low.x + (high.x - low.x) / 2 };
  }

  try {
    const xs: number[] = [];
    const ys: (number | undefined)[] = [];
    let perEval = 1;
    for (let column = 0; column <= columns; column += 1) {
      const x = column === columns ? view.xMax : view.xMin + column * dx;
      const before = budget.remaining;
      const y = yield* evaluate(x);
      perEval = Math.max(perEval, before - budget.remaining);
      xs.push(x);
      ys.push(y);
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
    // A few evenly spaced columns are looked at closely even where the samples look smooth: a function that changes
    // faster than a column can pass every sample at the same phase (tan at x = 250000 k), and the audit is what shows it.
    const auditStride = Math.max(1, Math.floor(columns / 24));
    // Which columns will be refined is known from the samples alone, so the allowance of each is paced against the
    // columns that really are still to come, not a guess at their number: a lone pole gets all of `columnWork`.
    const isBent = new Array<boolean>(columns + 1).fill(false);
    const toCome = new Array<number>(columns + 2).fill(0);
    for (let column = 1; column <= columns; column += 1) {
      isBent[column] = ys[column - 1] !== undefined && ys[column] !== undefined
        && Math.max(bend(column - 2), bend(column - 1), bend(column), bend(column + 1)) > SAMPLING.curvaturePx && !offscreen(column);
    }
    for (let column = columns; column >= 1; column -= 1) {
      toCome[column] = toCome[column + 1]! + (isBent[column] ? 1 : column % auditStride === 0 ? SAMPLING.auditWeight : 0);
    }
    if (ys[0] !== undefined) emit(xs[0]!, ys[0]);
    for (let column = 1; column <= columns; column += 1) {
      const xa = xs[column - 1]!, xb = xs[column]!;
      const ya = ys[column - 1], yb = ys[column];
      try {
        if (ya !== undefined && yb !== undefined) {
          definedColumns += 1;
          const bent = isBent[column]!;
          const audited = column % auditStride === 0;
          if (bent || audited) {
            // What the first pass has left, spread over a quarter of the columns still to refine (most settle in a few
            // samples and hand their share on), at what a sample has cost so far.
            const share = Math.floor(budget.remaining / (Math.max(2, toCome[column]! * SAMPLING.refiningShare) * perEval * 1.25));
            if (starved || share < 1) throw new Starved();
            const rough = yield* refine({ xa, ya, xb, yb }, clamp(bent ? share : Math.min(share, 40), 0, SAMPLING.columnWork));
            if (rough) roughColumns += 1;
            if (audited) { audits += 1; if (rough) roughAudits += 1; }
          } else {
            emit(xb, yb);
          }
        } else if (ya !== undefined) {
          if (starved) throw new Starved();
          const edge = yield* boundary(xa, ya, xb);
          if (edge.x > xa) emit(edge.x, edge.y);
          breakAt(edge.x);
        } else if (yb !== undefined) {
          if (starved) throw new Starved();
          const edge = yield* boundary(xb, yb, xa);
          breakAt(edge.x);
          if (edge.x < xb) emit(edge.x, edge.y);
          emit(xb, yb);
        }
      } catch (error) {
        if (!(error instanceof Starved)) throw error;
        // The steps are gone: the rest of the curve is the chords between its samples, and says so.
        starved = true;
        if (ya !== undefined && yb !== undefined) {
          roughColumns += 1;
          weak.add(xb);
          unsure(xa + (xb - xa) / 2);
          emit(xb, yb);
        } else if (yb !== undefined) {
          breakAt(xb);
          emit(xb, yb);
        } else if (ya !== undefined) {
          breakAt(xa);
        }
      }
    }

    // Second pass: every sign change is checked before it is believed. What the first pass left over, and the share
    // it was not allowed to touch, pays for it; if that runs out the remaining sign changes are listed as unchecked.
    second = true;
    budget = checking;
    checking.remaining = total - (Math.floor(total * SAMPLING.samplingShare) - sampling.remaining);
    current = null;
    // Near a pole several finest intervals each end a piece, leaving slivers a sixty-fourth of a column wide or less
    // between the breaks. They are invisible and only add noise, so they go; the breaks themselves are kept.
    const pieces = segments.filter(segment => segment.length >= 4 && segment[segment.length - 2]! - segment[0]! >= dx / 64);
    segments = [];
    const roots: number[] = [];
    let rootsLimited = false;
    let checked = true;
    const addRoot = (x: number): void => {
      if (roots.length >= SAMPLING.maxRoots) rootsLimited = true;
      else roots.push(x);
    };
    for (const piece of pieces) {
      let out: number[] = [piece[0]!, piece[1]!];
      if (piece[1] === 0) addRoot(piece[0]!);
      for (let at = 2; at < piece.length; at += 2) {
        const x0 = piece[at - 2]!, y0 = piece[at - 1]!, x1 = piece[at]!, y1 = piece[at + 1]!;
        if (y1 === 0) {
          if (y0 !== 0) addRoot(x1);
        } else if (y0 !== 0 && (y0 < 0) !== (y1 < 0)) {
          if (weak.has(x1)) {
            // An interval the first pass could not settle has no sign change worth believing.
          } else if (!checked) {
            unsure(x0 + (x1 - x0) / 2);
          } else {
            let outcome: Crossing | null = null;
            try {
              outcome = yield* crossing({ x: x0, y: y0 }, { x: x1, y: y1 }, roots.length < SAMPLING.maxRoots);
            } catch (error) {
              if (!(error instanceof Exhausted)) throw error;
              checked = false;
              unsure(x0 + (x1 - x0) / 2);
            }
            if (outcome?.kind === 'root') addRoot(outcome.x);
            else if (outcome?.kind === 'break') {
              // A pole or a jump inside what looked like a straight edge: end the piece before it, start the next after.
              const { low, high } = outcome;
              if (low.x > out[out.length - 2]!) out.push(low.x, low.y);
              segments.push(out);
              breakAt(outcome.at);
              out = [high.x, high.y];
              if (high.x < x1) out.push(x1, y1);
              continue;
            }
          }
        }
        out.push(x1, y1);
      }
      segments.push(out);
    }
    segments = segments.filter(segment => segment.length >= 4 && segment[segment.length - 2]! - segment[0]! >= dx / 64);
    roots.sort((a, b) => a - b);
    breaks.sort((a, b) => a - b);
    const distinctBreaks = breaks.filter((x, index) => index === 0 || x - breaks[index - 1]! > 2 * dx);
    allowance.remaining = checking.remaining;
    // Too coarse to say anything about roots or breaks: nothing is listed rather than something invented.
    const coarse = roughColumns >= Math.max(4, definedColumns * SAMPLING.coarseShare) || (audits >= 4 && roughAudits >= audits * SAMPLING.coarseShare);
    return {
      id: fn.id, label: fn.label, segments, roots: coarse ? [] : roots, rootsLimited: coarse ? false : rootsLimited,
      breaks: coarse ? [] : distinctBreaks, unresolved, coarse, failure: null
    };
  } catch (error) {
    allowance.remaining = 0;
    if (error instanceof Abandon) {
      return { id: fn.id, label: fn.label, segments: [], roots: [], rootsLimited: false, breaks: [], unresolved: [], coarse: false, failure: error.failure };
    }
    throw error;
  }
}
