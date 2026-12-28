import type { CallNode } from './ast';
import { isUndefinedSample, shortPiece, type Sample } from './calculus';
import { CalcFailure } from './errors';

/** How to compute one piece: the integral between two places as it is always computed, or from the integrand itself. */
export interface Integrand {
  readonly whole: (from: number, to: number) => Generator<void, number>;
  readonly sample: Sample;
}

/** What is known on one side of a bound that stands still: places away from it, in order, with the integral up to each. */
interface Side {
  readonly at: number[];
  readonly value: number[];
  /** The nearest place that the integral does not reach. It reaches none beyond it either. */
  end: { readonly at: number; readonly failure: CalcFailure } | null;
}
interface Known { lower: number; upper: number; readonly sides: Map<string, Side> }

/** Pieces the way to a place far off is cut into. */
const CUTS = 64;
const MOST_SIDES = 16;
/** A place is kept unless one is known nearer than this share of a piece: about a third of a column. */
const APART = 1 / 40;
/** Below this share of its position a piece is too narrow for the quadrature: it is the integrand's value times its width. */
const NARROW = 1e-6;
const UNEVEN = 0.38;

/**
 * Integrals with a bound that moves, for the drawing of a curve (#720): the next place needs only the piece from the last one
 * known. Where a piece has no value the integral has none beyond it, so that is found once, not at every place. The sums
 * are as good as a drawing needs; a value that is shown is always computed whole.
 */
export class Pieces {
  /** The width of a piece: a share of the view. */
  private step: number;
  private readonly known = new Map<CallNode, Known>();

  constructor(width = CUTS) { this.step = width / CUTS; }
  view(width: number): void { this.step = width / CUTS; }
  /** About the width of a column of pixels. */
  get column(): number { return this.step / 16; }

  *integral(node: CallNode, lower: number, upper: number, integrand: Integrand): Generator<void, number> {
    let known = this.known.get(node);
    const still = !known || known.lower === lower ? lower : known.upper === upper ? upper : null;
    if (!known) this.known.set(node, known = { lower, upper, sides: new Map() });
    [known.lower, known.upper] = [lower, upper];
    if (lower === upper) return 0;
    if (still === null) return yield* integrand.whole(lower, upper);
    const to = still === lower ? upper : lower;
    const key = `${still}${to < still ? '-' : '+'}`;
    let side = known.sides.get(key);
    if (!side) {
      if (known.sides.size >= MOST_SIDES) known.sides.clear();
      known.sides.set(key, side = { at: [still], value: [0], end: null });
    }
    const value = yield* this.reach(side, to, integrand);
    return still === lower ? value : -value;
  }

  private *reach(side: Side, to: number, integrand: Integrand): Generator<void, number> {
    const still = side.at[0]!;
    const direction = to < still ? -1 : 1;
    const beyond = (a: number, b: number): boolean => (a - b) * direction >= 0;
    if (side.end && beyond(to, side.end.at)) throw side.end.failure;
    let low = 0;
    for (let high = side.at.length; high - low > 1;) {
      const middle = (low + high) >> 1;
      if (beyond(to, side.at[middle]!)) low = middle; else high = middle;
    }
    const next = side.at[low + 1];
    // From the nearer of the two places around it: a derivative looks closely around one.
    if (next !== undefined && Math.abs(next - to) < Math.abs(to - side.at[low]!)) low += 1;
    let from = side.at[low]!;
    let value = side.value[low]!;
    if (from !== to && beyond(from, to)) return value + (yield* this.piece(from, to, integrand));
    const step = Math.max(this.step, Math.abs(to - from) / CUTS);
    const piece = (function* (this: Pieces, next: number): Generator<void, number> {
      try {
        return yield* this.piece(from, next, integrand);
      } catch (error) {
        if (error instanceof CalcFailure && error.code !== 'budgetExceeded' && !beyond(side.at[side.at.length - 1]!, next)) side.end = { at: next, failure: error };
        throw error;
      }
    }).bind(this);
    while (from !== to) {
      const left = Math.abs(to - from);
      const next = left > 1.5 * step ? from + direction * step : to;
      value += yield* piece(next);
      from = next;
      low += 1;
      if (left <= this.step * APART) break;
      side.at.splice(low, 0, from);
      side.value.splice(low, 0, value);
    }
    return value;
  }

  private *piece(from: number, to: number, { sample, whole }: Integrand): Generator<void, number> {
    const width = to - from;
    if (Math.abs(width) <= NARROW * Math.max(Math.abs(to), Math.abs(from))) return width * (yield* sample(from + width / 2));
    if (Math.abs(width) <= this.step) {
      try {
        const short = yield* shortPiece(sample, from, to);
        if (short !== null) return short;
      } catch (error) {
        if (!isUndefinedSample(error)) throw error;
      }
    }
    try {
      return yield* whole(from, to);
    } catch (error) {
      if (!isUndefinedSample(error)) throw error;
      // One place alone may have no value, as 0 in sin(t)/t, and the sums looked right at it: two uneven parts do not.
      const between = from + width * UNEVEN;
      return (yield* whole(from, between)) + (yield* whole(between, to));
    }
  }
}
