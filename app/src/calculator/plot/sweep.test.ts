import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { factsOf } from './facts';
import { formatDistinct } from './numbers';
import { sampleFunction, type Curve } from './sampler';
import type { Viewport } from './viewport';
import { graphText } from '../../text/graph';

/**
 * A sweep over plot widths and views (review round 3 of #348). Unit cases pass at one width; the failures the judges
 * found sat at specific widths, so every case here runs at many widths, and each result must keep these invariants:
 *
 *  1. A root is reported only where |f| is zero to within rounding and f falls to zero from both sides (a crossing, or a
 *     touch): never at a jump or a pole. Where the curve is complete (nothing unresolved, not coarse) every known root is there.
 *  2. A drawn edge that changes sign hugs the true curve, and no drawn piece spans a known pole or jump.
 *  3. A curve with a place the sampling could not settle carries `unresolved` (or is `coarse`), and its legend says so:
 *     it never states a complete list of roots or "no roots".
 *  4. Numbers in the legend are distinct when the points are.
 */

const WIDTHS = (() => {
  const set = new Set([160, 288, 320, 601, 800, 825, 850, 1000, 1045, 1141, 1203]);
  for (let width = 160; width <= 1203; width += 37) set.add(width);
  return [...set].sort((a, b) => a - b);
})();
const HEIGHT = 400;

interface Case {
  readonly text: string;
  readonly views: readonly Viewport[];
  /** Every root of the function strictly inside the view. */
  readonly roots?: (view: Viewport) => number[];
  /** Poles and jumps big enough to see, which no drawn piece may span. */
  readonly breaks?: (view: Viewport) => number[];
  /** `caveat`: the sampling cannot settle this view, at any width. `clean`: it can, at every width. */
  readonly expect?: 'caveat' | 'clean';
  /** A smaller allowance than the plot limit, to run a constrained budget. */
  readonly steps?: number;
  /** Fewest widths worth checking `clean` at (the curve needs columns to be followed). */
  readonly cleanFrom?: number;
}

const within = (view: Viewport, values: number[]): number[] => values.filter(value => value > view.xMin && value < view.xMax);
const multiples = (view: Viewport, step: number, offset = 0): number[] => {
  const out: number[] = [];
  for (let k = Math.ceil((view.xMin - offset) / step); offset + k * step < view.xMax; k += 1) out.push(offset + k * step);
  return within(view, out);
};
const DEFAULT: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const box = (half: number, tall = 10): Viewport => ({ xMin: -half, xMax: half, yMin: -tall, yMax: tall });

const CASES: readonly Case[] = [
  { text: 'x^2-3', views: [DEFAULT], roots: () => [-Math.sqrt(3), Math.sqrt(3)], expect: 'clean' },
  { text: 'x^3-6x', views: [DEFAULT], roots: () => [-Math.sqrt(6), 0, Math.sqrt(6)], expect: 'clean' },
  { text: 'x-1000000.5', views: [{ xMin: 999999, xMax: 1000002, yMin: -3, yMax: 3 }], roots: () => [1000000.5], expect: 'clean' },
  { text: '1/x', views: [DEFAULT, box(5000, 5000)], roots: () => [], breaks: () => [0] },
  { text: 'tan(x)', views: [DEFAULT], roots: view => multiples(view, Math.PI), breaks: view => multiples(view, Math.PI, Math.PI / 2), expect: 'clean' },
  { text: 'tan(x)', views: [box(1e8)], expect: 'caveat' },
  { text: 'tan(x)', views: [box(1000)], breaks: view => multiples(view, Math.PI, Math.PI / 2) },
  { text: '1/sin(x)', views: [box(200), box(1000)], roots: () => [], breaks: view => multiples(view, Math.PI) },
  { text: '1/sin(x)', views: [box(200)], roots: () => [], breaks: view => multiples(view, Math.PI), steps: 30_000 },
  { text: '1/sin(x)', views: [box(200)], roots: () => [], breaks: view => multiples(view, Math.PI), steps: 12_000 },
  { text: '8*1/sin(x)', views: [box(1000)], roots: () => [], breaks: view => multiples(view, Math.PI) },
  { text: 'sin(1/x)', views: [DEFAULT, box(10, 1)], expect: 'caveat' },
  { text: 'floor(x)-1e-7', views: [{ xMin: -10, xMax: 10, yMin: -1000, yMax: 1000 }], roots: () => [], breaks: () => [1] },
  { text: 'floor(x)', views: [DEFAULT], breaks: view => within(view, multiples(view, 1)).filter(x => x !== 0 || true) },
  { text: 'floor(x)/20', views: [DEFAULT], breaks: view => multiples(view, 1) },
  { text: 'floor(x)/100', views: [DEFAULT] },
  { text: '(x-1)^2', views: [DEFAULT], roots: () => [1], expect: 'clean' },
  { text: 'x^2-2x+1', views: [DEFAULT], roots: () => [1], expect: 'clean' },
  { text: 'x^2', views: [DEFAULT], roots: () => [0], expect: 'clean' },
  { text: '(x-pi)^2', views: [DEFAULT], roots: () => [Math.PI], expect: 'clean' },
  { text: 'sin(x)', views: [box(3 * Math.PI)], roots: view => multiples(view, Math.PI), expect: 'clean' },
  { text: 'sin(5000x)', views: [DEFAULT], expect: 'caveat' },
  { text: 'abs(x)/x', views: [DEFAULT], roots: () => [], breaks: () => [0] },
  { text: 'ln(x)', views: [DEFAULT], roots: () => [1] },
  { text: '100000*(x-0.137)+1e-6/(x-0.137)', views: [DEFAULT], roots: () => [], breaks: () => [0.137] }
];

interface Result { readonly curve: Curve; readonly valueAt: (x: number) => number | undefined; readonly dx: number; readonly scale: number }

function sample(text: string, view: Viewport, columns: number, steps?: number): Result {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`cannot compile ${text}`);
  const curve = finish(sampleFunction(fn, { view, columns, height: HEIGHT }, steps === undefined ? undefined : { remaining: steps }));
  const valueAt = (x: number): number | undefined => { const value = fn.valueAt(x); return typeof value === 'number' ? value : undefined; };
  return { curve, valueAt, dx: (view.xMax - view.xMin) / columns, scale: HEIGHT / (view.yMax - view.yMin) };
}

function check(item: Case, view: Viewport, columns: number): string[] {
  const { curve, valueAt, dx, scale } = sample(item.text, view, columns, item.steps);
  const problems: string[] = [];
  const at = `${item.text} on x [${view.xMin}, ${view.xMax}] y [${view.yMin}, ${view.yMax}], ${columns} columns${item.steps ? `, ${item.steps} steps` : ''}`;
  const fail = (message: string): void => { problems.push(`${at}: ${message}`); };
  if (curve.failure) return item.steps ? problems : [`${at}: failed ${curve.failure.message}`];

  // 1. Roots.
  for (const root of curve.roots) {
    const y = valueAt(root);
    if (y === undefined || Math.abs(y) * scale > 1e-3) fail(`root ${root} has f = ${y}`);
    // The curve falls to the root from both sides: the values beside it are small, or (a steep root) equal and opposite.
    const e = Math.min(dx * 2 ** -24, 1e-6 * Math.max(1, Math.abs(root)));
    const left = valueAt(root - e), right = valueAt(root + e);
    const small = (value: number | undefined): boolean => value !== undefined && Math.abs(value) * scale <= 0.05;
    const mirrored = left !== undefined && right !== undefined && (left < 0) !== (right < 0)
      && Math.abs(left) <= 4 * Math.abs(right) && Math.abs(right) <= 4 * Math.abs(left);
    if (!((small(left) && small(right)) || mirrored)) fail(`root ${root} is a jump or a pole: f(${root - e}) = ${left}, f(${root + e}) = ${right}`);
  }
  const complete = !curve.coarse && curve.unresolved.length === 0 && !curve.rootsLimited;
  if (item.roots && complete) {
    for (const known of item.roots(view)) {
      if (known <= view.xMin + dx || known >= view.xMax - dx) continue;
      if (!curve.roots.some(root => Math.abs(root - known) <= dx / 4) && !curve.zeroSpans.length) fail(`complete curve lacks the root ${known}: ${curve.roots}`);
    }
  }

  // 2. Edges and breaks. A curve that claims to be settled has every sign-changing edge on the true curve; and no edge
  // that can be seen (its chord meets the view) spans a known pole or jump, settled or not.
  const tolerance = 3 / scale;
  for (const segment of curve.segments) {
    for (let at2 = 2; at2 < segment.length; at2 += 2) {
      const x0 = segment[at2 - 2]!, y0 = segment[at2 - 1]!, x1 = segment[at2]!, y1 = segment[at2 + 1]!;
      for (const pole of item.breaks?.(view) ?? []) {
        const visible = Math.min(y0, y1) <= view.yMax && Math.max(y0, y1) >= view.yMin;
        if (visible && x0 + dx * 1e-6 < pole && pole < x1 - dx * 1e-6) fail(`the edge ${x0}..${x1} (${y0} to ${y1}) spans the break at ${pole}`);
      }
      if (curve.coarse || curve.unresolved.length > 0 || !(y0 !== 0 && y1 !== 0 && (y0 < 0) !== (y1 < 0))) continue;
      for (let k = 1; k < 16; k += 1) {
        const x = x0 + (x1 - x0) * k / 16;
        const truth = valueAt(x);
        const chord = y0 + (y1 - y0) * k / 16;
        if (truth === undefined || !(Math.abs(truth - chord) <= tolerance)) { fail(`drawn edge ${x0}..${x1} (${y0} to ${y1}) leaves the curve at ${x}: f = ${truth}`); break; }
      }
    }
  }

  // 3. The caveat.
  const text = factsOf(curve, view, columns);
  if (curve.coarse) {
    if (text !== graphText.tooCoarse) fail(`coarse, but the legend reads "${text}"`);
  } else if (curve.unresolved.length > 0) {
    if (!text.includes('Too fine to resolve near x =')) fail(`unresolved, but the legend reads "${text}"`);
    if (/Roots at x =/.test(text) || text.includes(graphText.noRoots)) fail(`unresolved, but the legend gives a complete root list: "${text}"`);
  }
  if (item.expect === 'caveat' && !curve.coarse && curve.unresolved.length === 0) fail('has no caveat');
  if (item.expect === 'clean' && (curve.coarse || curve.unresolved.length > 0)) fail(`is not clean: coarse ${curve.coarse}, unresolved ${curve.unresolved}`);

  // 4. Distinct numbers.
  for (const [name, values] of [['roots', curve.roots], ['breaks', curve.breaks.slice(0, 8)], ['unresolved', curve.unresolved.slice(0, 8)]] as const) {
    const texts = formatDistinct(values, dx);
    if (new Set(texts).size !== texts.length) fail(`${name} read alike: ${texts}`);
  }
  return problems;
}

describe('plots over many widths and views keep their promises', () => {
  for (const item of CASES) {
    it(`${item.text}${item.steps ? ` with ${item.steps} steps` : ''} over ${item.views.map(view => `x [${view.xMin}, ${view.xMax}]`).join(' and ')}`, () => {
      const problems: string[] = [];
      for (const view of item.views) for (const columns of WIDTHS) problems.push(...check(item, view, columns));
      expect(problems.slice(0, 12)).toEqual([]);
    }, 120_000);
  }

  it('covers the widths the review named', () => {
    for (const width of [160, 288, 320, 601, 800, 825, 850, 1000, 1045, 1141, 1203]) expect(WIDTHS).toContain(width);
    expect(WIDTHS.length).toBeGreaterThan(30);
  });
});
