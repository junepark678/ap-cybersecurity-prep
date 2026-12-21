import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import { sampleFunction, type Curve } from './sampler';
import type { Viewport } from './viewport';

/**
 * Scale invariance (#348, round 7). Multiplying a function by a constant, with the view's y range multiplied by the same constant,
 * changes nothing about where its roots, breaks and pieces are: a tolerance with an absolute floor (a jump of 2e-15 is under 16
 * rounding errors of 1, and under none of 1e-12) decides differently once the numbers are small or large. Every function of the
 * regression corpus (regression.test.ts) is run at the sizes listed here (a spread of widths and the sizes its group pins) as
 * `f` and as `c f` for c of 1e-12, 1e-6, 1e6 and 1e12; the roots (as x), the breaks and the pieces must be the same.
 *
 * A (case, c) pair is skipped only where the values would leave the range of doubles; `SKIPPED` lists them, and is empty.
 */
const DEFAULT: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const tall = (half: number): Viewport => ({ xMin: -10, xMax: 10, yMin: -half, yMax: half });
const range = (from: number, to: number, step = 1): number[] => { const out: number[] = []; for (let value = from; value <= to; value += step) out.push(value); return out; };
const SPREAD = range(160, 1300, 57);
const FEW = range(160, 1300, 190);
const SCALES = ['1e-12', '1e-6', '1e6', '1e12'] as const;
const SKIPPED: readonly string[] = [];

interface Signature { readonly roots: readonly number[]; readonly breaks: readonly number[]; readonly pieces: number; readonly coarse: boolean }
function sign(text: string, view: Viewport, columns: number, height: number): Signature {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`cannot compile ${text}`);
  const curve: Curve = finish(sampleFunction(fn, { view, columns, height }));
  return { roots: curve.roots, breaks: curve.breaks, pieces: curve.segments.length, coarse: curve.coarse };
}
const scaledView = (view: Viewport, c: number): Viewport => ({ ...view, yMin: view.yMin * c, yMax: view.yMax * c });

/** What differs between two signatures, or null: the same number of roots and breaks, each within a hundredth of a column (a break within a column), the same pieces. */
function differ(a: Signature, b: Signature, dx: number): string | null {
  if (a.coarse !== b.coarse) return `coarse ${a.coarse} then ${b.coarse}`;
  if (a.roots.length !== b.roots.length || a.roots.some((root, index) => Math.abs(root - b.roots[index]!) > dx / 100)) return `roots ${a.roots} then ${b.roots}`;
  if (a.breaks.length !== b.breaks.length || a.breaks.some((at, index) => Math.abs(at - b.breaks[index]!) > dx)) return `breaks ${a.breaks} then ${b.breaks}`;
  if (a.pieces !== b.pieces) return `${a.pieces} pieces then ${b.pieces}`;
  return null;
}

interface Case { readonly text: string; readonly view: Viewport; readonly widths: readonly number[]; readonly height?: number }
const cases: Case[] = [];
const add = (texts: readonly string[], view: Viewport, widths: readonly number[], height = 400): void => { for (const text of texts) cases.push({ text, view, widths, height }); };
const view = (xMin: number, xMax: number, half = 10): Viewport => ({ xMin, xMax, yMin: -half, yMax: half });

// C1
add(['x^3-3x^2+3x-1', 'x^3-6x^2+12x-8', 'x^3+3x^2+3x+1', '8x^3-12x^2+6x-1', 'x^3-9x^2+27x-27', 'x^5-5x^4+10x^3-10x^2+5x-1', 'exp(x)-1-x-x^2/2', 'nthroot(x-0.3,3)', '(x-1)^(1/3)'], DEFAULT, SPREAD);
// C2
add(['abs(x-3)', 'abs(x+1)', 'abs(2x-5)', '2*abs(x-3)', 'abs(3x+1)', 'abs(x^2-4)', 'abs(x^2-2)', 'abs(sin(x))', 'abs(ln(x))', 'max(x-1,1-x)'], DEFAULT, SPREAD);
add(['abs(x-3)'], tall(1000), SPREAD);
// C3
for (const base of ['(x-1)^2', 'abs(x-3)', 'abs(3x+1)']) for (const c of ['1e-4', '1e-8', '1e-12', '1e-14']) for (const half of [10, 1e3, 1e9]) add([`${base}+${c}`], tall(half), FEW);
// C4
add(['(x-1)^2', 'x^2-2x+1', 'x^2', '(x-pi)^2', '(x-0.3)^2', '-(x-2)^2', '(x-1)^4', 'cos(x)+1', 'sin(x)^2'], DEFAULT, SPREAD);
// C5
const SIZES = [160, 320, 601, 800, 1203];
add(['floor(x)-1e-7'], tall(1e3), SIZES); add(['floor(x)-1e-7'], tall(1e6), SIZES); add(['floor(x)-1e-7'], tall(1e9), SIZES);
add(['floor(x)/1000-0.0005'], tall(1e3), SIZES); add(['floor(x)-0.5'], tall(1e5), SIZES); add(['x-0.3+0.002*floor(x-0.3)+0.001'], tall(1e3), SIZES);
add(['abs(x-0.3)/(x-0.3)*1e-6', 'abs(x-0.3)/(x-0.3)*1e-7'], DEFAULT, SIZES);
add(['floor(x)-1e-7'], view(0.9999999992, 1.0000000008, 1e6), [800, 1000, 1203], 472);
add(['floor(x)/1000-0.0005'], view(0.9999999992, 1.0000000008, 1e3), [800, 1000, 1203], 472);
// C6
add(['1-cos(x)'], DEFAULT, SPREAD, 240); add(['1-cos(x)'], DEFAULT, SPREAD, 452); add(['1e8*(x-1e-11)'], DEFAULT, SPREAD);
add(['10*(x-100000000.000491)'], { xMin: 99999999.9, xMax: 100000000.1, yMin: -10, yMax: 10 }, [800]);
add(['(x-0.0625)^2'], DEFAULT, [320, 321]); add(['tan(x)'], DEFAULT, [601]); add(['floor(x)'], DEFAULT, [800]);
// C7
add(['sin(1/x)'], tall(60), [408]); add(['sin(1/x)'], tall(40), [471]);
for (const text of ['tan(x)', 'cos(x)', 'tan(2x)']) for (const [xMin, xMax] of [[0, 1e9], [-1e9, 0]] as const) for (const half of [10, 100]) add([text], view(xMin, xMax, half), FEW);
// C8
add(['ln(x)', 'sqrt(x)', '1/x', 'sqrt(4-x^2)', 'sin(x)/x', 'asin(x)', 'x^x', '1/(x^2-2)', 'x^2', 'sin(x)', 'x', 'exp(x)'], DEFAULT, SPREAD);
// C9
const QUINTIC = 'x^5-5x^4+10x^3-10x^2+5x-1';
for (const v of [view(-1, 3), view(-2, 3), view(-2, 4), view(-3, 3, 2)]) add([QUINTIC], v, SPREAD);
add([QUINTIC], view(-1, 3), [1203], 472); add(['x^3-9x^2+27x-27'], view(2.9, 3.1), SPREAD);
// C10
const wide = (half: number): Viewport => ({ xMin: -half, xMax: half, yMin: -1000, yMax: 1000 });
add(['x-0.3+0.002*floor(x-0.3)+0.001'], wide(200), [800]); add(['x-0.3+0.002*floor(x-0.3)+0.001'], wide(250), [160, 320, 601, 800, 1203, 1300]);
add(['x-0.3+0.00001*floor(x-0.3)+0.000005'], DEFAULT, [160, 320, 601, 800, 1203, 1300]);
// C11
add(['3*abs(x-9)', '3*abs(x-9)+1e-14'], DEFAULT, SPREAD);
// C12 (round 7, G1 and G2): a corner whose minimum is a small positive value, and a small jump.
add(['100*abs(x-9)+1e-14'], tall(1000), [601, 776, ...SPREAD]); add(['10000*abs(x-9)+1e-12'], tall(1e5), [601, 776, ...SPREAD]);
add(['x-0.3+0.002*floor(x-0.3)+0.001'], DEFAULT, SPREAD);

describe('metamorphic: c*f has the roots, breaks and pieces of f (round 7)', () => {
  it('holds for every corpus function at c of 1e-12, 1e-6, 1e6 and 1e12', () => {
    const failing: string[] = [];
    let pairs = 0;
    for (const { text, view: base, widths, height = 400 } of cases) {
      const reference = new Map<number, Signature>();
      for (const columns of widths) reference.set(columns, sign(text, base, columns, height));
      for (const c of SCALES) {
        const key = `${c}*(${text}) on x [${base.xMin}, ${base.xMax}] y +-${base.yMax}`;
        if (SKIPPED.includes(key)) continue;
        pairs += 1;
        const messages: string[] = [];
        for (const columns of widths) {
          const scaled = sign(`${c}*(${text})`, scaledView(base, Number(c)), columns, height);
          const message = differ(reference.get(columns)!, scaled, (base.xMax - base.xMin) / columns);
          if (message) messages.push(`${columns}x${height}: ${message}`);
        }
        if (messages.length) failing.push(`${key}: ${messages.length} of ${widths.length} sizes, first ${messages[0]}`);
      }
    }
    console.log(`metamorphic: ${failing.length} of ${pairs} (case, c) pairs fail`);
    expect(failing).toEqual([]);
  }, 1_800_000);
});
