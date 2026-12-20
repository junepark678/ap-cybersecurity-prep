import { describe, expect, it } from 'vitest';
import { compileFunction } from './compile';
import { sampleFunction, SAMPLING, type Curve } from './sampler';
import type { Viewport } from './viewport';

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const COLUMNS = 800;
const HEIGHT = 500;

function curveOf(text: string, view: Viewport = VIEW, columns = COLUMNS, height = HEIGHT): { curve: Curve; steps: number } {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`cannot compile ${text}: ${JSON.stringify(fn.failure)}`);
  const job = sampleFunction(fn, { view, columns, height });
  let steps = 0;
  for (let step = job.next(); ; step = job.next()) {
    if (step.done) return { curve: step.value, steps };
    steps += 1;
  }
}

const points = (curve: Curve): [number, number][] =>
  curve.segments.flatMap(segment => Array.from({ length: segment.length / 2 }, (_, index) => [segment[2 * index]!, segment[2 * index + 1]!] as [number, number]));

/** Largest vertical distance, in pixels, between the drawn polyline and the true function, over a dense set of x. */
function worstPixelError(curve: Curve, truth: (x: number) => number, view: Viewport = VIEW, height = HEIGHT): number {
  const pxPerUnit = height / (view.yMax - view.yMin);
  let worst = 0;
  for (const segment of curve.segments) {
    const first = segment[0]!, last = segment[segment.length - 2]!;
    for (let k = 0; k <= 4000; k += 1) {
      const x = first + (last - first) * k / 4000;
      let low = 0, high = segment.length / 2 - 1; // the polyline's piece around x, by binary search
      while (high - low > 1) {
        const middle = (low + high) >> 1;
        if (segment[2 * middle]! <= x) low = middle; else high = middle;
      }
      const x0 = segment[2 * low]!, y0 = segment[2 * low + 1]!, x1 = segment[2 * high]!, y1 = segment[2 * high + 1]!;
      const drawn = x1 === x0 ? y0 : y0 + (y1 - y0) * (x - x0) / (x1 - x0);
      worst = Math.max(worst, Math.abs(drawn - truth(x)) * pxPerUnit);
    }
  }
  return worst;
}

describe('straight lines and quadratics', () => {
  it('draws a line as one piece with every sample on 2x+1, in a pixel column each', () => {
    const { curve } = curveOf('2x+1');
    expect(curve.segments).toHaveLength(1);
    const drawn = points(curve);
    expect(drawn).toHaveLength(COLUMNS + 1);
    for (const [x, y] of drawn) expect(y).toBeCloseTo(2 * x + 1, 12);
    // One point per pixel column, evenly spaced from the left bound to the right bound.
    expect(drawn[0]![0]).toBe(-10);
    expect(drawn[COLUMNS]![0]).toBe(10);
    drawn.forEach(([x], index) => expect(x).toBeCloseTo(-10 + index * (20 / COLUMNS), 10));
    expect(curve.breaks).toEqual([]);
  });

  it('draws a quadratic within a fifth of a pixel of x^2 - 3', () => {
    const { curve } = curveOf('x^2-3');
    expect(curve.segments).toHaveLength(1);
    expect(worstPixelError(curve, x => x * x - 3)).toBeLessThan(0.2);
    for (const [x, y] of points(curve)) expect(y).toBeCloseTo(x * x - 3, 10);
  });

  it('does not refine a curve that is straight enough: a smooth quadratic costs about one sample per column', () => {
    const { curve } = curveOf('0.5x^2+x-4');
    expect(points(curve).length).toBeLessThan(COLUMNS * 1.05);
  });

  it('works on a view that is not square or centred', () => {
    const view = { xMin: 100, xMax: 101, yMin: 1e4 - 3, yMax: 1e4 + 3 };
    const { curve } = curveOf('x^2', view);
    expect(curve.segments).toHaveLength(1);
    for (const [x, y] of points(curve)) expect(y).toBeCloseTo(x * x, 8);
    expect(curve.roots).toEqual([]);
  });
});

describe('high curvature', () => {
  it('adds points where the curve bends so the drawing stays within half a pixel of sin(40x)', () => {
    const { curve } = curveOf('sin(40x)');
    expect(curve.segments).toHaveLength(1);
    expect(points(curve).length).toBeGreaterThan(COLUMNS); // refined past one sample per column
    expect(worstPixelError(curve, x => Math.sin(40 * x))).toBeLessThan(0.5);
  });

  it('follows 1/(1+25x^2), a narrow peak, and x^3-6x with its two turning points', () => {
    expect(worstPixelError(curveOf('1/(1+25x^2)').curve, x => 1 / (1 + 25 * x * x))).toBeLessThan(0.5);
    expect(worstPixelError(curveOf('x^3-6x').curve, x => x ** 3 - 6 * x, VIEW)).toBeLessThan(0.5);
  });

  it('keeps refinement bounded for a function that oscillates faster than any pixel grid', () => {
    const { curve, steps } = curveOf('sin(5000x)');
    expect(curve.failure).toBeNull();
    // At most the column samples plus the per-column work cap of every column.
    expect(steps).toBeLessThan((COLUMNS + 1) * (1 + SAMPLING.columnWork) * 40);
  });

  it('leaves a function that is huge and smooth outside the view alone (x^9)', () => {
    const { curve, steps } = curveOf('x^9');
    expect(curve.segments).toHaveLength(1);
    expect(steps).toBeLessThan(40_000);
  });
});

describe('roots', () => {
  it('finds the simple roots of x^2 - 2 to bisection accuracy (corpus tolerance 1e-8)', () => {
    const { curve } = curveOf('x^2-2');
    expect(curve.roots).toHaveLength(2);
    expect(Math.abs(curve.roots[0]! + Math.SQRT2)).toBeLessThan(1e-12);
    expect(Math.abs(curve.roots[1]! - Math.SQRT2)).toBeLessThan(1e-12);
  });

  it('finds every root of x^3 - 4x (-2, 0, 2) and of sin(x) in the view (-3pi ... 3pi)', () => {
    const cubic = curveOf('x^3-4x').curve.roots;
    expect(cubic).toHaveLength(3);
    [-2, 0, 2].forEach((root, index) => expect(Math.abs(cubic[index]! - root)).toBeLessThan(1e-12));
    const sine = curveOf('sin(x)').curve.roots;
    expect(sine).toHaveLength(7); // -3pi, -2pi, -pi, 0, pi, 2pi, 3pi
    sine.forEach((root, index) => expect(Math.abs(root - (index - 3) * Math.PI)).toBeLessThan(1e-9));
  });

  it('reports a sample that is exactly zero once (abs(x) at x = 0), and none for a curve that stays positive', () => {
    expect(curveOf('abs(x)').curve.roots).toEqual([0]);
    expect(curveOf('x^2+1').curve.roots).toEqual([]);
  });

  it('never reports a pole as a root: 1/x and tan(x) change sign across their breaks', () => {
    expect(curveOf('1/x').curve.roots).toEqual([]);
    const tan = curveOf('tan(x)').curve.roots;
    expect(tan).toHaveLength(7); // only the true zeros k*pi, not the poles at pi/2 + k*pi
    tan.forEach((root, index) => expect(Math.abs(root - (index - 3) * Math.PI)).toBeLessThan(1e-9));
  });

  it('limits the list and says so for a function with very many roots', () => {
    const { curve } = curveOf('sin(40x)');
    expect(curve.roots).toHaveLength(SAMPLING.maxRoots);
    expect(curve.rootsLimited).toBe(true);
  });
});

describe('restricted domains', () => {
  it('starts sqrt(x) at its domain edge with a break there and nothing for x < 0', () => {
    const { curve } = curveOf('sqrt(x)');
    expect(curve.segments).toHaveLength(1);
    const drawn = points(curve);
    expect(drawn[0]![0]).toBeGreaterThanOrEqual(0);
    expect(drawn[0]![0]).toBeLessThan(0.01);
    expect(drawn.every(([x]) => x >= 0)).toBe(true);
    for (const [x, y] of drawn) expect(y).toBeCloseTo(Math.sqrt(x), 12);
    expect(curve.breaks).toEqual([0]);
  });

  it('finds the edge of ln(x) by bisection, well inside one column, and shows y heading down', () => {
    const { curve } = curveOf('ln(x)');
    expect(curve.segments).toHaveLength(1);
    const [x, y] = points(curve)[0]!;
    expect(x).toBeGreaterThan(0);
    expect(x).toBeLessThan(0.025 / 1000); // under a thousandth of a column from the edge
    expect(y).toBeCloseTo(Math.log(x), 12);
    expect(curve.breaks).toEqual([0]);
    expect(curve.roots).toHaveLength(1);
    expect(curve.roots[0]).toBeCloseTo(1, 12);
  });

  it('draws sqrt(9 - x^2) only on [-3, 3] with a break at each edge', () => {
    const { curve } = curveOf('sqrt(9-x^2)');
    expect(curve.segments).toHaveLength(1);
    const drawn = points(curve);
    expect(drawn[0]![0]).toBeGreaterThanOrEqual(-3);
    expect(drawn[drawn.length - 1]![0]).toBeLessThanOrEqual(3);
    expect(drawn[0]![0]).toBeLessThan(-2.99);
    expect(drawn[drawn.length - 1]![0]).toBeGreaterThan(2.99);
    expect(curve.breaks).toEqual([-3, 3]);
    expect(worstPixelError(curve, x => Math.sqrt(9 - x * x))).toBeLessThan(1);
  });

  it('draws nothing, and says so, for a function with no value anywhere in view', () => {
    const { curve } = curveOf('sqrt(-1-x^2)');
    expect(curve.segments).toEqual([]);
    expect(curve.failure).toBeNull();
  });
});

describe('vertical asymptotes', () => {
  it('splits 1/x into two pieces at x = 0, one on each side, and never joins them', () => {
    const { curve } = curveOf('1/x');
    expect(curve.segments).toHaveLength(2);
    const [left, right] = curve.segments;
    expect(left![left!.length - 2]).toBeLessThan(0);
    expect(right![0]).toBeGreaterThan(0);
    expect(curve.breaks).toEqual([0]);
    // The left piece ends at a huge negative value, the right piece starts at a huge positive one.
    expect(left![left!.length - 1]).toBeLessThan(-1e4);
    expect(right![1]).toBeGreaterThan(1e4);
  });

  it('splits tan(x) at pi/2 + k*pi inside the view, at those x and nowhere else', () => {
    const { curve } = curveOf('tan(x)');
    const poles = [-3, -2, -1, 0, 1, 2].map(k => Math.PI / 2 + k * Math.PI); // -7.85 ... 7.85
    expect(curve.breaks).toHaveLength(poles.length);
    curve.breaks.forEach((x, index) => expect(Math.abs(x - poles[index]!)).toBeLessThan(2e-3));
    expect(curve.segments).toHaveLength(poles.length + 1);
  });

  it('finds a pole that no sample lands on and whose two sides run off the same way: 1/(x - 0.003)^2', () => {
    const { curve } = curveOf('1/(x-0.003)^2');
    expect(curve.segments).toHaveLength(2);
    expect(curve.breaks).toHaveLength(1);
    expect(Math.abs(curve.breaks[0]! - 0.003)).toBeLessThan(2e-3);
  });

  it('keeps pieces apart for 1/(x-2) with the pole between samples, too', () => {
    const { curve } = curveOf('1/(x-2)');
    expect(curve.segments).toHaveLength(2);
    expect(Math.abs(curve.breaks[0]! - 2)).toBeLessThan(2e-3);
  });
});

describe('jumps', () => {
  /** No drawn piece may run across a break: every break lies outside every piece's x range (within the 0.001 a break is reported to). */
  const noPieceCrosses = (curve: Curve): void => {
    for (const b of curve.breaks) {
      for (const segment of curve.segments) {
        const first = segment[0]!, last = segment[segment.length - 2]!;
        expect(first < b - 0.002 && last > b + 0.002, `a piece [${first}, ${last}] crosses the break at ${b}`).toBe(false);
      }
    }
  };

  it('breaks floor(x) at every integer inside the view and draws each step flat at its own height', () => {
    const { curve } = curveOf('floor(x)');
    expect(curve.breaks).toHaveLength(19);
    curve.breaks.forEach((x, index) => expect(Math.abs(x - (index - 9))).toBeLessThan(1e-3));
    expect(curve.segments).toHaveLength(20);
    for (const segment of curve.segments) {
      const heights = new Set<number>();
      for (let at = 1; at < segment.length; at += 2) heights.add(segment[at]!);
      expect(heights.size).toBe(1); // flat, so nothing slants across the jump
      const [height] = heights;
      expect(Number.isInteger(height)).toBe(true);
      expect(Math.floor(segment[0]!)).toBe(height);
    }
    noPieceCrosses(curve);
  });

  it('breaks abs(x)/x at 0, where it jumps from -1 to 1 and has no value', () => {
    const { curve } = curveOf('abs(x)/x');
    expect(curve.segments).toHaveLength(2);
    expect(curve.breaks).toEqual([0]);
    expect(new Set(curve.segments[0]!.filter((_, at) => at % 2 === 1))).toEqual(new Set([-1]));
    expect(new Set(curve.segments[1]!.filter((_, at) => at % 2 === 1))).toEqual(new Set([1]));
    noPieceCrosses(curve);
  });

  it('breaks a sawtooth x - floor(x) at each integer, with the ramp between drawn straight', () => {
    const { curve } = curveOf('x-floor(x)');
    expect(curve.breaks).toHaveLength(19);
    noPieceCrosses(curve);
    for (const segment of curve.segments) {
      for (let at = 0; at < segment.length; at += 2) expect(segment[at + 1]!).toBeCloseTo(segment[at]! - Math.floor(segment[at]!), 12);
    }
    // The drop from the top of one tooth to the bottom of the next is never drawn: inside every piece, y only rises.
    for (const segment of curve.segments) {
      for (let at = 3; at < segment.length; at += 2) expect(segment[at]! - segment[at - 2]!).toBeGreaterThanOrEqual(0);
    }
  });

  it('leaves every curve with a break free of pieces that cross one', () => {
    for (const text of ['1/x', 'tan(x)', '1/(x-2)^2', 'floor(x)', 'sqrt(9-x^2)', 'ln(x)']) noPieceCrosses(curveOf(text).curve);
  });

  it('does not break a steep but continuous curve (y = 1000x crosses the whole view in a few columns)', () => {
    const { curve } = curveOf('1000x');
    expect(curve.segments).toHaveLength(1);
    expect(curve.breaks).toEqual([]);
  });

  it('does not break the cube root through its vertical tangent at 0, with its real negative side', () => {
    const { curve } = curveOf('nthroot(x,3)');
    expect(curve.segments).toHaveLength(1);
    expect(curve.breaks).toEqual([]);
  });
});

describe('failures and budget', () => {
  it('ends the function with budgetExceeded, drawing nothing, when it needs more steps than its allowance', () => {
    const fn = compileFunction({ id: 'f', text: 'sin(5000x)' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const wide = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
    const job = sampleFunction({ ...fn, evaluate: (x, budget) => { budget.remaining = Math.min(budget.remaining, 5000); return fn.evaluate(x, budget); } }, { view: wide, columns: 800, height: 500 });
    let step = job.next();
    while (!step.done) step = job.next();
    expect(step.value.failure?.code).toBe('budgetExceeded');
    expect(step.value.segments).toEqual([]);
  });
});
