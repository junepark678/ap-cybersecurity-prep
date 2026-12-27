import type { Budget } from '../evaluator';
import { LIMITS } from '../limits';
import type { Failure } from '../types';
import { clamp } from './numbers';
import { SAMPLING, type SampleSpec } from './sampler';
import { xToPx, yToPx } from './viewport';

/**
 * Sampling of parametric and polar paths, and of sequences (ADR 0004, #363 amendment).
 *
 * A path is a list of pieces, each a flat `[x0, y0, x1, y1, ...]` like a function's curve, so it is drawn the same way. It is
 * sampled in the parameter, never in x: `PATHS.baseIntervals` equal intervals of the range, then refined breadth first, a whole
 * level at a time, so when the steps or the sample cap run out the intervals left over are the ones at the same depth, never a
 * region refined to the finest while another is untouched. An interval is accepted when its midpoint, and a second probe at the
 * golden section, lie within a fraction of a pixel of the chord, the chord is no longer than `acceptPx`, or all three points
 * are off the view on the same side. Otherwise it is halved. Where the path has no value (a failure of the core) at one end of
 * an interval and a value at the other, the edge is bisected to the finest spacing; where both ends have none, nothing is
 * drawn. An interval the finest spacing still leaves further than `jumpPx` apart is a jump (x(t) or y(t) is discontinuous):
 * its two sides are never joined. An interval the allowance could not settle is withheld, never drawn as a chord; a path that is
 * mostly withheld is `coarse`: nothing is drawn and the canvas and legend say so.
 *
 * Known limit: a stretch of the path shorter than one base interval of the range that has no value, or that leaves a chord and
 * returns to it, can be missed, because the first test looks only at the points of its interval.
 */
export const PATHS = {
  /** Equal intervals of the range, before any refining. */
  baseIntervals: 240,
  /** Halvings of one base interval: the finest spacing is the range divided by `baseIntervals * 2^maxDepth`. */
  maxDepth: 18,
  /** Most points evaluated for one path, the edge searches and the probes included; the rest of the path is withheld. */
  maxSamples: 6000,
  /** An interval is accepted when its midpoint is within this many pixels of its chord. */
  chordPx: 0.25,
  /** ...and its golden-section probe within this many. */
  verifyPx: 0.5,
  /** ...and its chord no longer than this many pixels. */
  acceptPx: 16,
  /** An interval the finest spacing leaves this many pixels apart is a jump. */
  jumpPx: 1.5,
  /** The range of the parameter is within this of 0: a larger bound is `limitExceeded`. */
  maxRange: 1e6,
  /** Places listed for the gaps and for the unresolved intervals of one path. */
  maxListed: 24,
  /** When this share of the range is withheld, the path is `coarse`. */
  coarseShare: 0.5
} as const;

/** The range of a path's parameter, in the parameter's own unit (degrees for a polar path in degree mode). */
export interface PathRange {
  readonly from: number;
  readonly to: number;
  readonly fromClosed: boolean;
  readonly toClosed: boolean;
  /** True when the row wrote its range; false when it is the default. */
  readonly written: boolean;
}

/** One point of a path. `r` is set for a polar path: the radius, which can be negative. */
export interface PathPoint { readonly x: number; readonly y: number; readonly r?: number }

/** What a path's evaluator offers the sampler: its range, and its point at one value of the parameter. */
export interface PathSource {
  readonly range: () => Generator<void, PathRange | Failure>;
  readonly evaluate: (parameter: number, budget: Budget) => Generator<void, PathPoint | Failure>;
}

/** A marker where a path begins or ends, open when the range was written with `<` there. */
export interface PathEnd {
  readonly at: 'start' | 'end';
  readonly parameter: number;
  readonly x: number;
  readonly y: number;
  readonly closed: boolean;
}

/** What one path looks like over the viewport. Plain data, safe to keep and compare. */
export interface PathShape {
  readonly range: PathRange;
  /** Connected pieces, flat `[x0, y0, x1, y1, ...]`. No piece spans a jump, a place with no value, or a withheld interval. Empty when `coarse`. */
  readonly segments: readonly (readonly number[])[];
  /** The parameter at every point of `segments`, piece by piece (#720): what a traced point and a crossing are read at. */
  readonly params: readonly (readonly number[])[];
  /** Points evaluated, for the text and for the tests of the limit. */
  readonly samples: number;
  /** Ascending parameter values where the path has no value or jumps: a piece ends or starts there. At most `PATHS.maxListed`. */
  readonly gaps: readonly number[];
  /** Ascending parameter values of intervals the sampling could not settle; nothing is drawn across them. At most `PATHS.maxListed`. */
  readonly unresolved: readonly number[];
  readonly coarse: boolean;
  readonly ends: readonly PathEnd[];
  readonly failure: Failure | null;
}

/** A shape for a path that could not be drawn at all. */
export const failedPath = (failure: Failure, range: PathRange | null = null): PathShape => ({
  range: range ?? { from: 0, to: 0, fromClosed: true, toClosed: true, written: false },
  segments: [], params: [], samples: 0, gaps: [], unresolved: [], coarse: false, ends: [], failure
});

type Sample = PathPoint | null;
interface Leaf { readonly lo: number; readonly hi: number; readonly a: PathPoint | null; readonly b: PathPoint | null; readonly tag: 'ok' | 'jump' | 'weak' | 'gap' }

/** The number with the fewest decimals in [low, high]: where a gap is said to be when only the interval around it is known. */
function simplest(low: number, high: number): number {
  const [from, to] = low <= high ? [low, high] : [high, low];
  for (let places = 0; places <= 12; places += 1) {
    const step = 10 ** -places;
    const candidate = Math.ceil(from / step - 1e-9) * step;
    if (candidate <= to) return Number((candidate === 0 ? 0 : candidate).toFixed(places));
  }
  return (from + to) / 2;
}

/** The allowance ran out, or the sample cap was reached: what is left is withheld. */
class Exhausted extends Error {}

const budgetFailure = (): Failure => ({ code: 'budgetExceeded', span: { start: 0, end: 0 }, message: 'The calculation is too long to finish.' });

/**
 * Samples `path` over the view. `allowance` is its step budget; what is left on return is what it did not spend, so a job can
 * share one total among its rows.
 */
export function* samplePath(path: PathSource, spec: SampleSpec, allowance: Budget): Generator<void, PathShape> {
  const range = yield* path.range();
  if ('code' in range) return failedPath(range);
  const { view } = spec;
  const rect = { width: spec.columns, height: spec.height };
  const N = PATHS.baseIntervals;
  const total = N * 2 ** PATHS.maxDepth;
  const parameterAt = (position: number): number =>
    position <= 0 ? range.from : position >= total ? range.to : range.from + (range.to - range.from) * (position / total);
  const cache = new Map<number, Sample>();
  let samples = 0;
  const pixel = (p: PathPoint): { x: number; y: number } =>
    ({ x: clamp(xToPx(view, rect, p.x), -SAMPLING.pixelClamp, SAMPLING.pixelClamp), y: clamp(yToPx(view, rect, p.y), -SAMPLING.pixelClamp, SAMPLING.pixelClamp) });
  const valueAt = function* (position: number): Generator<void, Sample> {
    if (cache.has(position)) return cache.get(position)!;
    if (samples >= PATHS.maxSamples) throw new Exhausted();
    samples += 1;
    const result = yield* path.evaluate(parameterAt(position), allowance);
    if ('code' in result) {
      if (result.code === 'budgetExceeded') throw new Exhausted();
      cache.set(position, null);
      return null;
    }
    cache.set(position, result);
    return result;
  };
  const offView = (...points: PathPoint[]): boolean =>
    points.every(p => p.x < view.xMin) || points.every(p => p.x > view.xMax) || points.every(p => p.y < view.yMin) || points.every(p => p.y > view.yMax);
  /** Distance in pixels of `m` from the segment `a`-`b`, and the length of the segment. */
  const deviation = (a: PathPoint, m: PathPoint, b: PathPoint): { off: number; length: number; along: number } => {
    const pa = pixel(a), pm = pixel(m), pb = pixel(b);
    const dx = pb.x - pa.x, dy = pb.y - pa.y;
    const length = Math.hypot(dx, dy);
    if (length === 0) return { off: Math.hypot(pm.x - pa.x, pm.y - pa.y), length, along: 0.5 };
    const along = clamp(((pm.x - pa.x) * dx + (pm.y - pa.y) * dy) / (length * length), 0, 1);
    return { off: Math.hypot(pm.x - (pa.x + along * dx), pm.y - (pa.y + along * dy)), length, along };
  };

  const leaves: Leaf[] = [];
  let pending: [number, number][] = [];
  for (let index = 0; index < N; index += 1) pending.push([index * 2 ** PATHS.maxDepth, (index + 1) * 2 ** PATHS.maxDepth]);
  try {
    // Every base node first, so the ends of the range are known even when the allowance runs out soon after.
    for (let index = 0; index <= N; index += 1) yield* valueAt(index * 2 ** PATHS.maxDepth);
    while (pending.length) {
      const next: [number, number][] = [];
      for (let at = 0; at < pending.length; at += 1) {
        const [lo, hi] = pending[at]!;
        try {
          yield* settle(lo, hi, next);
        } catch (error) {
          if (!(error instanceof Exhausted)) throw error;
          // What is left of this level, and everything already queued for the next, is withheld.
          for (const [from, to] of [[lo, hi] as [number, number], ...pending.slice(at + 1), ...next]) leaves.push({ lo: from, hi: to, a: cache.get(from) ?? null, b: cache.get(to) ?? null, tag: 'weak' });
          pending = [];
          next.length = 0;
          break;
        }
      }
      pending = next;
    }
  } catch (error) {
    if (!(error instanceof Exhausted)) throw error;
    // The first nodes could not all be read: nothing can be vouched for.
    return { ...failedPath(budgetFailure(), range), samples };
  }

  function* settle(lo: number, hi: number, next: [number, number][]): Generator<void> {
    const a = yield* valueAt(lo);
    const b = yield* valueAt(hi);
    if (!a && !b) { leaves.push({ lo, hi, a, b, tag: 'gap' }); return; }
    if (!a || !b) {
      // One end has a value and the other has none: find the edge to the finest spacing, then refine what is left on the defined side.
      let defined = a ? lo : hi, none = a ? hi : lo;
      while (Math.abs(none - defined) > 1) {
        const middle = Math.floor((defined + none) / 2);
        if (yield* valueAt(middle)) defined = middle; else none = middle;
      }
      leaves.push({ lo: Math.min(defined, none), hi: Math.max(defined, none), a: cache.get(Math.min(defined, none)) ?? null, b: cache.get(Math.max(defined, none)) ?? null, tag: 'gap' });
      const [from, to] = a ? [lo, defined] : [defined, hi];
      if (to - from >= 1) next.push([from, to]);
      return;
    }
    if (hi - lo <= 1) {
      const { length } = deviation(a, a, b);
      leaves.push({ lo, hi, a, b, tag: length > PATHS.jumpPx && !offView(a, b) ? 'jump' : 'ok' });
      return;
    }
    const middle = Math.floor((lo + hi) / 2);
    const m = yield* valueAt(middle);
    if (!m) { next.push([lo, middle], [middle, hi]); return; }
    if (offView(a, m, b)) { leaves.push({ lo, hi, a, b, tag: 'ok' }); return; }
    const { off, length, along } = deviation(a, m, b);
    // A long chord whose midpoint sits at one end of it is a step, not a curve: a jump can lie between two samples that are on its chord.
    const stepLike = length > PATHS.jumpPx && (along < 0.15 || along > 0.85);
    if (off <= PATHS.chordPx && length <= PATHS.acceptPx && !stepLike) {
      const probe = lo + Math.max(1, Math.round((hi - lo) * 0.381966));
      const p = probe > lo && probe < hi ? yield* valueAt(probe) : m;
      if (p && deviation(a, p, b).off <= PATHS.verifyPx) { leaves.push({ lo, hi, a, b, tag: 'ok' }); return; }
    }
    next.push([lo, middle], [middle, hi]);
  }

  leaves.sort((x, y) => x.lo - y.lo || x.hi - y.hi);
  const segments: number[][] = [];
  const params: number[][] = [];
  let current: number[] | null = null;
  let end = -1;
  const gaps: number[] = [];
  const unresolved: number[] = [];
  let withheld = 0;
  for (const leaf of leaves) {
    if (leaf.tag === 'ok') {
      if (current && end === leaf.lo) current.push(leaf.b!.x, leaf.b!.y);
      else {
        current = [leaf.a!.x, leaf.a!.y, leaf.b!.x, leaf.b!.y];
        segments.push(current);
        params.push([parameterAt(leaf.lo)]);
      }
      params[params.length - 1]!.push(parameterAt(leaf.hi));
      end = leaf.hi;
      continue;
    }
    current = null;
    if (leaf.tag === 'weak') {
      withheld += leaf.hi - leaf.lo;
      if (unresolved.length < PATHS.maxListed) unresolved.push(parameterAt(leaf.lo));
    } else if (leaf.tag === 'jump' || (leaf.tag === 'gap' && (leaf.a || leaf.b))) {
      // A piece ends or starts here; the edge of the defined side is where.
      const at = simplest(parameterAt(leaf.lo), parameterAt(leaf.hi));
      // The two edges of one hole bisect to nearly the same parameter; list the place once.
      const before = gaps[gaps.length - 1];
      const same = before !== undefined && Math.abs(at - before) <= 1e-6 * Math.max(1, Math.abs(range.to - range.from));
      if (!same && gaps.length < PATHS.maxListed) gaps.push(at);
    }
  }
  const coarse = withheld >= total * PATHS.coarseShare;
  // An end the range excludes is drawn where the path approaches it. At a jump that is the interior side's last sample, not the
  // value at the excluded parameter: `(t, floor(t)) : 0 <= t < 3` runs level at 2 up to t = 3, though floor(3) is 3.
  const first = cache.get(0) ?? null, last = cache.get(total) ?? null;
  const firstLeaf = leaves.find(leaf => leaf.lo === 0), lastLeaf = leaves.find(leaf => leaf.hi === total);
  const startAt = !range.fromClosed && firstLeaf?.tag === 'jump' ? firstLeaf.b : first;
  const endAt = !range.toClosed && lastLeaf?.tag === 'jump' ? lastLeaf.a : last;
  const ends: PathEnd[] = [];
  if (first && startAt) ends.push({ at: 'start', parameter: range.from, x: startAt.x, y: startAt.y, closed: range.fromClosed });
  if (last && endAt) ends.push({ at: 'end', parameter: range.to, x: endAt.x, y: endAt.y, closed: range.toClosed });
  return {
    range, segments: coarse ? [] : segments, params: coarse ? [] : params, samples, gaps: coarse ? [] : gaps, unresolved: coarse ? [] : unresolved, coarse,
    ends: coarse ? [] : ends, failure: null
  };
}

/** One term of a sequence plot: the index n and the term's value. */
export interface SequenceTerm { readonly n: number; readonly y: number }

/** A sequence's index range, whole numbers from `from` to `to`, and its term at one index. */
export interface SequenceSource {
  readonly range: () => Generator<void, { readonly from: number; readonly to: number } | Failure>;
  readonly evaluate: (n: number, budget: Budget) => Generator<void, number | Failure>;
}

/** What a sequence looks like: the terms that have a value, and the indexes that have none. Never more than `LIMITS.maxSequenceTerms`. */
export interface SequenceShape {
  readonly from: number;
  readonly to: number;
  readonly terms: readonly SequenceTerm[];
  readonly undefinedAt: readonly number[];
  readonly failure: Failure | null;
}

/**
 * Evaluates the terms of a sequence for every index of its range (at most `LIMITS.maxSequenceTerms` of them: a longer range is
 * `limitExceeded`, never a shorter plot). A term with no value is listed and left out. If the allowance runs out, there is no
 * sequence: the terms already read are not shown as if they were the whole.
 */
export function* sampleSequence(source: SequenceSource, allowance: Budget): Generator<void, SequenceShape> {
  const empty = { from: 0, to: 0, terms: [], undefinedAt: [] };
  const range = yield* source.range();
  if ('code' in range) return { ...empty, failure: range };
  const terms: SequenceTerm[] = [];
  const undefinedAt: number[] = [];
  for (let n = range.from; n <= range.to; n += 1) {
    const value = yield* source.evaluate(n, allowance);
    if (typeof value === 'number') terms.push({ n, y: value });
    else if (value.code === 'budgetExceeded') return { ...empty, from: range.from, to: range.to, failure: value };
    else undefinedAt.push(n);
  }
  return { from: range.from, to: range.to, terms, undefinedAt, failure: null };
}
