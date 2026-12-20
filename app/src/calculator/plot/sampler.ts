import type { Failure } from '../types';
import { STEPS_PER_FUNCTION, type PlottableFunction } from './compile';
import { clamp, tidy } from './numbers';
import type { Viewport } from './viewport';

/**
 * Adaptive sampling of one function over the viewport (ADR 0004 section 4).
 *
 * Every pixel column is sampled. Where the curve is not a straight line between neighbours (a second difference
 * of more than a pixel and a half), the interval is halved until the midpoint lies within a fifth of a pixel of the
 * chord, down to `maxDepth` halvings. Where the curve has no value (a failure of the core) the sample is undefined,
 * and where an interval still jumps by more than a pixel and a half after the finest halving, the curve has a pole
 * or a jump. Both end one segment and start another: the segments are never joined, so nothing is drawn across an
 * undefined point. The domain's edge is found by bisection to a sixteen-thousandth of a column.
 *
 * Roots are the sign changes inside one segment, refined by bisection, plus samples that are exactly zero. A sign
 * change across a break is a pole or a jump, not a root, and is never reported.
 *
 * The sampler is a generator: it yields once per evaluation step of the core, so a scheduler can slice it and
 * cancel it between any two steps (scheduler.ts).
 */
export const SAMPLING = {
  /** Largest distance, in pixels, between the curve at an interval's midpoint and the chord, before it is accepted. */
  chordPx: 0.2,
  /** Second difference, in pixels, that makes an interval worth halving (eight times the chord distance it implies). */
  curvaturePx: 1.6,
  /** Halvings of one column, so the finest interval is 2^-28 of a column. */
  maxDepth: 28,
  /** A remaining step between the two ends of the finest interval that counts as a jump or pole, in pixels. */
  jumpPx: 1.5,
  /** Midpoint evaluations allowed for one column interval; past it the interval is settled as it stands. */
  columnWork: 96,
  /** Roots reported per function. */
  maxRoots: 32,
  /** Most pixel columns sampled, however wide the plot. */
  maxColumns: 4000,
  /** A pixel value is never beyond this: an enormous y stays finite, so differences of pixel values stay meaningful. */
  pixelClamp: 1e300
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
  /** Ascending x of the roots inside the view; at most `SAMPLING.maxRoots`. */
  readonly roots: readonly number[];
  readonly rootsLimited: boolean;
  /** Ascending x, inside the view, where the curve ends or starts at an undefined point, a pole or a jump. */
  readonly breaks: readonly number[];
  /** Set when the function could not be drawn at all (its step budget ran out); then `segments` is empty. */
  readonly failure: Failure | null;
}

class Abandon extends Error {
  constructor(readonly failure: Failure) { super(failure.message); }
}

export function* sampleFunction(fn: PlottableFunction, spec: SampleSpec): Generator<void, Curve> {
  const budget = { remaining: STEPS_PER_FUNCTION };
  const { view } = spec;
  const columns = clamp(Math.floor(spec.columns), 1, SAMPLING.maxColumns);
  const dx = (view.xMax - view.xMin) / columns;
  const unit = 10 ** (Math.floor(Math.log10(dx)) - 1);
  const ySpan = view.yMax - view.yMin;
  const scale = spec.height / ySpan;
  const above = view.yMax + ySpan;
  const below = view.yMin - ySpan;
  const pixel = (y: number): number => clamp((view.yMax - y) * scale, -SAMPLING.pixelClamp, SAMPLING.pixelClamp);

  const segments: number[][] = [];
  const breaks: number[] = [];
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

  function* evaluate(x: number): Generator<void, number | undefined> {
    const result = yield* fn.evaluate(x, budget);
    if (typeof result === 'number') return result;
    if (result.code === 'budgetExceeded') throw new Abandon(result);
    return undefined;
  }

  /** The point of the defined side nearest to the undefined point `xu`, found by bisection from the defined point. */
  function* boundary(xd: number, yd: number, xu: number): Generator<void, { x: number; y: number }> {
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

  /** Appends the points after `a` up to `b`, ending the piece instead where the interval holds a break. */
  function* refine(xa: number, ya: number, xb: number, yb: number, depth: number, work: { left: number }): Generator<void> {
    const pa = pixel(ya);
    const pb = pixel(yb);
    const middle = xa + (xb - xa) / 2;
    if (depth >= SAMPLING.maxDepth || work.left <= 0 || !(middle > xa && middle < xb)) {
      // The finest interval, or no work left: a step this big between neighbours is a pole or a jump, not a curve.
      const finest = depth >= SAMPLING.maxDepth;
      // A pole whose two sides run off the same way has no step between its ends (both are clamped), but no
      // continuous curve is still far outside the view after 28 halvings that each failed to flatten it.
      const diverging = finest && ((ya > above && yb > above) || (ya < below && yb < below));
      if (diverging || Math.abs(pb - pa) > (finest ? SAMPLING.jumpPx : spec.height / 2)) breakAt(middle);
      emit(xb, yb);
      return;
    }
    work.left -= 1;
    const ym = yield* evaluate(middle);
    if (ym === undefined) {
      yield* across(xa, ya, xb, yb, middle);
      return;
    }
    // Far outside the view on one side and not turning: nothing here can be seen, so the chord will do.
    // A value that changes by more than a factor of eight across one interval may be heading for a pole, so it is
    // looked at more closely (a polynomial or exponential far outside the view changes slowly from column to column).
    const sizes = [Math.abs(ya), Math.abs(ym), Math.abs(yb)];
    const slow = Math.max(...sizes) <= 8 * Math.min(...sizes);
    const far = slow && ((ya > above && yb > above && ym > above && ym <= Math.max(ya, yb))
      || (ya < below && yb < below && ym < below && ym >= Math.min(ya, yb)));
    if (far || Math.abs(pixel(ym) - (pa + pb) / 2) <= SAMPLING.chordPx) {
      emit(xb, yb);
      return;
    }
    yield* refine(xa, ya, middle, ym, depth + 1, work);
    yield* refine(middle, ym, xb, yb, depth + 1, work);
  }

  /** Finds the root between two samples of opposite sign by bisection. */
  function* bisect(x0: number, y0: number, x1: number): Generator<void, number> {
    let low = x0;
    let high = x1;
    const lowNegative = y0 < 0;
    for (let round = 0; round < 200; round += 1) {
      const middle = low + (high - low) / 2;
      if (middle === low || middle === high) break;
      const y = yield* evaluate(middle);
      if (y === undefined) return middle;
      if (y === 0) return middle;
      if ((y < 0) === lowNegative) low = middle;
      else high = middle;
    }
    return low + (high - low) / 2;
  }

  try {
    const xs: number[] = [];
    const ys: (number | undefined)[] = [];
    for (let column = 0; column <= columns; column += 1) {
      const x = column === columns ? view.xMax : view.xMin + column * dx;
      xs.push(x);
      ys.push(yield* evaluate(x));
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
    if (ys[0] !== undefined) emit(xs[0]!, ys[0]);
    for (let column = 1; column <= columns; column += 1) {
      const xa = xs[column - 1]!, xb = xs[column]!;
      const ya = ys[column - 1], yb = ys[column];
      if (ya !== undefined && yb !== undefined) {
        if (Math.max(bend(column - 2), bend(column - 1), bend(column), bend(column + 1)) > SAMPLING.curvaturePx) {
          yield* refine(xa, ya, xb, yb, 0, { left: SAMPLING.columnWork });
        } else {
          emit(xb, yb);
        }
      } else if (ya !== undefined) {
        const edge = yield* boundary(xa, ya, xb);
        if (edge.x > xa) emit(edge.x, edge.y);
        breakAt(edge.x);
      } else if (yb !== undefined) {
        const edge = yield* boundary(xb, yb, xa);
        breakAt(edge.x);
        if (edge.x < xb) emit(edge.x, edge.y);
        emit(xb, yb);
      }
    }

    // Near a pole several finest intervals each end a piece, leaving slivers a sixty-fourth of a column wide or less
    // between the breaks. They are invisible and only add noise, so they go; the breaks themselves are kept.
    const pieces = segments.filter(segment => segment.length >= 4 && segment[segment.length - 2]! - segment[0]! >= dx / 64);
    const roots: number[] = [];
    let rootsLimited = false;
    const addRoot = (x: number): boolean => {
      if (roots.length >= SAMPLING.maxRoots) { rootsLimited = true; return false; }
      roots.push(x);
      return true;
    };
    search: for (const segment of pieces) {
      for (let at = 0; at < segment.length; at += 2) {
        const x0 = segment[at]!, y0 = segment[at + 1]!;
        if (y0 === 0) {
          if ((at === 0 || segment[at - 1] !== 0) && !addRoot(x0)) break search;
          continue;
        }
        if (at + 3 >= segment.length) continue;
        const y1 = segment[at + 3]!;
        if (y1 !== 0 && (y0 < 0) !== (y1 < 0) && !addRoot(yield* bisect(x0, y0, segment[at + 2]!))) break search;
      }
    }
    roots.sort((a, b) => a - b);
    return { id: fn.id, label: fn.label, segments: pieces, roots, rootsLimited, breaks, failure: null };
  } catch (error) {
    if (error instanceof Abandon) return { id: fn.id, label: fn.label, segments: [], roots: [], rootsLimited: false, breaks: [], failure: error.failure };
    throw error;
  }
}
