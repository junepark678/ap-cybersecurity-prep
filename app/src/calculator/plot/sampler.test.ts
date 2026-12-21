import { describe, expect, it } from 'vitest';
import { LIMITS } from '../limits';
import { compileFunction } from './compile';
import { sampleFunction, SAMPLING, type Curve } from './sampler';
import type { Viewport } from './viewport';

const VIEW: Viewport = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
const COLUMNS = 800;
const HEIGHT = 500;

function curveOf(text: string, view: Viewport = VIEW, columns = COLUMNS, height = HEIGHT, allowed?: number): { curve: Curve; steps: number } {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`cannot compile ${text}: ${JSON.stringify(fn.failure)}`);
  const job = sampleFunction(fn, { view, columns, height }, allowed === undefined ? undefined : { remaining: allowed });
  let steps = 0;
  for (let step = job.next(); ; step = job.next()) {
    if (step.done) return { curve: step.value, steps };
    steps += 1;
  }
}

const points = (curve: Curve): [number, number][] =>
  curve.segments.flatMap(segment => Array.from({ length: segment.length / 2 }, (_, index) => [segment[2 * index]!, segment[2 * index + 1]!] as [number, number]));

/** Largest vertical distance, in pixels, between the drawn polyline and the true function, over a dense set of x. */
function worstPixelError(curve: Curve, truth: (x: number) => number, view: Viewport = VIEW, height = HEIGHT, inViewOnly = false): number {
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
      if (inViewOnly && !(truth(x) >= view.yMin && truth(x) <= view.yMax)) continue; // what is clipped away cannot be seen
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

describe('a root is believed only when it is one (ADR 0004 section 4: do not treat a pole as a crossing)', () => {
  const view = (span: number): Viewport => ({ xMin: -span / 2, xMax: span / 2, yMin: -10, yMax: 10 });

  it('reports no root and one break for 1/x on x, y in [-5000, 5000] with 601 columns, where the pole hides inside one column', () => {
    const { curve } = curveOf('1/x', { xMin: -5000, xMax: 5000, yMin: -5000, yMax: 5000 }, 601, 400);
    expect(curve.roots).toEqual([]);
    expect(curve.breaks).toEqual([0]);
    expect(curve.segments).toHaveLength(2);
  });

  it('reports no root for 1/sin(x) in any wide view, however the columns fall (span 100 to 1000, 590 to 811 columns)', () => {
    for (const span of [100, 200, 333, 500, 777, 1000]) {
      for (const columns of [590, 601, 800, 811]) {
        const { curve } = curveOf('1/sin(x)', view(span), columns, 400);
        expect(curve.roots, `span ${span}, ${columns} columns`).toEqual([]);
      }
    }
  });

  it('reports no root for floor(x) - 0.5 in any wide view: it jumps over zero at every integer and never touches it', () => {
    for (const span of [100, 160, 250, 400, 640, 1000]) {
      for (const columns of [590, 601, 800, 811]) {
        const { curve } = curveOf('floor(x)-0.5', view(span), columns, 400);
        expect(curve.roots, `span ${span}, ${columns} columns`).toEqual([]);
      }
    }
  });

  it('cuts 100000(x - 0.137) + 1e-6/(x - 0.137) at its pole, where |y| never falls below 0.632, and finds no root', () => {
    const text = '100000*(x-0.137)+1e-6/(x-0.137)';
    const fn = compileFunction({ id: 'f', text }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    // The function really has no zero: its smallest |y| near the pole is 2 * sqrt(1e5 * 1e-6) = 0.632.
    let smallest = Infinity;
    for (let k = -2000; k <= 2000; k += 1) {
      const y = fn.valueAt(0.137 + k * 1e-9 + Math.sign(k) * 1e-7);
      if (typeof y === 'number') smallest = Math.min(smallest, Math.abs(y));
    }
    expect(smallest).toBeGreaterThan(0.63);
    const { curve } = curveOf(text, VIEW, 800, 500);
    expect(curve.roots).toEqual([]);
    expect(curve.segments).toHaveLength(2);
    expect(curve.breaks).toHaveLength(1);
    expect(Math.abs(curve.breaks[0]! - 0.137)).toBeLessThan(2e-3);
    for (const segment of curve.segments) {
      const first = segment[0]!, last = segment[segment.length - 2]!;
      expect(first < 0.137 - 1e-3 && last > 0.137 + 1e-3, 'a piece crosses the pole').toBe(false);
    }
  });

  it('still finds a root that is steep, and one that sits between two columns of a very tall curve', () => {
    expect(curveOf('100000*(x-0.137)').curve.roots.map(root => Math.round(root * 1e9) / 1e9)).toEqual([0.137]);
    const tall = curveOf('1e9*(x-0.0123)').curve.roots;
    expect(tall).toHaveLength(1);
    expect(Math.abs(tall[0]! - 0.0123)).toBeLessThan(1e-12);
  });

  it('does not report a root where a jump leaves one end already near zero: floor(x) - 1e-7 on y in [-1000, 1000] jumps from -1e-7 to 1 at x = 1 (A-J1)', () => {
    const view: Viewport = { xMin: -10, xMax: 10, yMin: -1000, yMax: 1000 };
    for (const columns of [160, 288, 601, 800, 850, 1000, 1203]) {
      const { curve } = curveOf('floor(x)-1e-7', view, columns, 400);
      expect(curve.roots, `${columns} columns`).toEqual([]);
      expect(curve.breaks, `${columns} columns`).toEqual([1]);
    }
    // The same jump with the near-zero end on the right: floor(x) + 1e-7 - 1 is 1e-7 - 1 before 1 and 1e-7 from 1 on.
    expect(curveOf('floor(x)+1e-7-1', view, 800, 400).curve.roots).toEqual([]);
  });

  it('cuts a jump that changes sign, however small, instead of reporting a root: floor(x)/1000 - 0.0005 jumps over zero at 1', () => {
    // Its other 18 jumps are a fortieth of a pixel and keep the curve in one piece; the one over zero, at 1, is not a crossing.
    const { curve } = curveOf('floor(x)/1000-0.0005');
    expect(curve.roots).toEqual([]);
    expect(curve.breaks).toEqual([1]);
    expect(curve.segments).toHaveLength(2);
  });

  it('keeps every root of a curve that turns around a pole-free zero: x^3 - 3x^2 + 3x - 1 touches zero once, at 1', () => {
    const roots = curveOf('x^3-3x^2+3x-1').curve.roots;
    expect(roots).toHaveLength(1);
    expect(Math.abs(roots[0]! - 1)).toBeLessThan(1e-4);
  });
});

describe('a column that runs out of work keeps the smooth branch (J2)', () => {
  const near = (x: number, target: number, tolerance: number) => Math.abs(x - target) <= tolerance;

  it('draws both branches of 1/x on x in [-1000, 1003], y in [-1, 1] right up to the edge of the view and down to where they leave it', () => {
    const view: Viewport = { xMin: -1000, xMax: 1003, yMin: -1, yMax: 1 };
    const { curve } = curveOf('1/x', view, 600, 400);
    const dx = 2003 / 600;
    expect(curve.breaks).toHaveLength(1);
    expect(curve.segments).toHaveLength(2);
    const [left, right] = curve.segments;
    // Every column of each branch has a point: no gap wider than a column, from the view's edge to within a column of the pole.
    for (const segment of [left!, right!]) {
      for (let at = 2; at < segment.length; at += 2) expect(segment[at]! - segment[at - 2]!).toBeLessThanOrEqual(dx * 1.0001);
    }
    expect(near(left![0]!, -1000, 1e-9)).toBe(true);
    expect(near(right![right!.length - 2]!, 1003, 1e-9)).toBe(true);
    expect(left![left!.length - 2]).toBeGreaterThan(-dx);
    expect(right![0]).toBeLessThan(dx);
    expect(worstPixelError({ ...curve, segments: [right!] }, x => 1 / x, view, 400, true)).toBeLessThan(0.5);
  });

  it('finds every pole of tan(x) on x in [-50, 50] at 600 columns and runs each branch up to the next, losing none of it', () => {
    const view: Viewport = { xMin: -50, xMax: 50, yMin: -10, yMax: 10 };
    const { curve } = curveOf('tan(x)', view, 600, 400);
    const dx = 100 / 600;
    const poles = Array.from({ length: 32 }, (_, index) => Math.PI / 2 + (index - 16) * Math.PI);
    expect(curve.breaks).toHaveLength(32);
    curve.breaks.forEach((x, index) => expect(Math.abs(x - poles[index]!)).toBeLessThan(dx / 20)); // reported to a twenty-fifth of a column
    expect(curve.segments).toHaveLength(33);
    curve.segments.forEach((segment, index) => {
      const start = segment[0]!, end = segment[segment.length - 2]!;
      // Each branch starts within a column of the pole before it and ends within one of the pole after it: nothing cut short.
      expect(start - (index === 0 ? -50 : poles[index - 1]!), `branch ${index} start`).toBeLessThan(dx);
      expect((index === poles.length ? 50 : poles[index]!) - end, `branch ${index} end`).toBeLessThan(dx);
    });
  });

  it('never declares a break because it ran out of work: a jump needs the finest halving, and an interval left alone is unresolved', () => {
    const { curve } = curveOf('sin(5000x)');
    expect(curve.breaks).toEqual([]);
    expect(curve.coarse).toBe(true);
  });

  it('pins that on a curve that is not coarse: sin(40x) with 40,000 steps runs out in places, lists them, and has no break', () => {
    // Not coarse, so its lists are not emptied: a leftover interval tagged as a jump would show up here as a break.
    const { curve } = curveOf('sin(40x)', VIEW, COLUMNS, HEIGHT, 40_000);
    expect(curve.coarse).toBe(false);
    expect(curve.breaks).toEqual([]);
    expect(curve.unresolved.length).toBeGreaterThan(0);
    expect(curve.segments.length).toBeGreaterThan(1);
  });
});

describe('jumps too small for a column to show, and places too fine to resolve', () => {
  it('breaks floor(x)/20 at every integer, though each jump is only 1.25 pixels', () => {
    const { curve } = curveOf('floor(x)/20');
    expect(curve.breaks).toHaveLength(19);
    expect(curve.segments).toHaveLength(20);
    expect(curve.unresolved).toEqual([]);
  });

  it('breaks sin(1/x) at 0 and lists where it is too fine, instead of drawing across (F-J1, A-J6)', () => {
    // 308 and 800 columns put an x of the grid on 0 itself (undefined), 850 and 1141 put none there: the interval next to the hole is never one chord.
    for (const columns of [160, 308, 800, 850, 1141]) {
      const { curve } = curveOf('sin(1/x)', VIEW, columns);
      expect(curve.breaks, `${columns} columns`).toContain(0);
      expect(curve.unresolved.length, `${columns} columns`).toBeGreaterThan(0);
      expect(curve.segments.length, `${columns} columns`).toBeGreaterThanOrEqual(2);
      for (const segment of curve.segments) expect(segment[0]! <= 0 && segment[segment.length - 2]! >= 0, `${columns} columns`).toBe(false);
      // Nothing drawn next to 0 is a chord over many oscillations: each edge there is withheld, or its middle is on the curve (within 3 px).
      for (const segment of curve.segments) {
        for (let at = 2; at < segment.length; at += 2) {
          const x0 = segment[at - 2]!, x1 = segment[at]!;
          if (Math.abs(x0) < 0.03 && Math.abs(x1) < 0.03) {
            const chordMiddle = (segment[at - 1]! + segment[at + 1]!) / 2;
            expect(Math.abs(Math.sin(2 / (x0 + x1)) - chordMiddle) * (HEIGHT / 20), `${columns} columns, edge ${x0}..${x1}`).toBeLessThan(3);
          }
        }
      }
    }
  });

  it('says the sampling is too coarse, and lists no root or break, for tan(x) on x in [-1e8, 1e8]', () => {
    const { curve } = curveOf('tan(x)', { xMin: -1e8, xMax: 1e8, yMin: -10, yMax: 10 });
    expect(curve.coarse).toBe(true);
    expect(curve.roots).toEqual([]);
    expect(curve.breaks).toEqual([]);
    expect(curve.failure).toBeNull();
  });

  it('never lists tan(x) on x in [-1e8, 1e8] as settled, at any width (M6): it is coarse, or says where it is unresolved', () => {
    for (const columns of [160, 288, 320, 601, 800, 825, 850, 1000, 1045, 1141, 1203]) {
      const { curve } = curveOf('tan(x)', { xMin: -1e8, xMax: 1e8, yMin: -10, yMax: 10 }, columns);
      expect(curve.coarse || curve.unresolved.length > 0, `${columns} columns`).toBe(true);
    }
  });

  it('never lists sin(1/x) on the default view as settled, at any width (M6)', () => {
    for (const columns of [160, 288, 320, 601, 800, 825, 850, 1000, 1045, 1141, 1203]) {
      const { curve } = curveOf('sin(1/x)', VIEW, columns);
      expect(curve.coarse || curve.unresolved.length > 0, `${columns} columns`).toBe(true);
    }
  });

  it('does not call an ordinary curve coarse: sin(40x), 1/x, floor(x) and tan(x) on the default view', () => {
    for (const text of ['sin(40x)', '1/x', 'floor(x)', 'tan(x)', 'x^3-6x', '1/(1+25x^2)']) expect(curveOf(text).curve.coarse, text).toBe(false);
  });

  it('is deterministic: the same view gives the same curve, step for step', () => {
    const first = curveOf('1/sin(x)', { xMin: -100, xMax: 100, yMin: -10, yMax: 10 });
    const second = curveOf('1/sin(x)', { xMin: -100, xMax: 100, yMin: -10, yMax: 10 });
    expect(second.curve).toEqual(first.curve);
    expect(second.steps).toBe(first.steps);
  });
});

describe('an undefined midpoint inside a column (the case an evaluation failure in the middle of refinement takes)', () => {
  it('ends the piece before the hole and starts the next after it, when the only undefined x is the midpoint of a column: 1/(x - 3.5)', () => {
    // Eight columns of width 1 on [0, 8]: every x of a column and of its halvings is exact, and 3.5 is the middle of the column from 3 to 4, whose ends are defined.
    const view: Viewport = { xMin: 0, xMax: 8, yMin: -10, yMax: 10 };
    const { curve } = curveOf('1/(x-3.5)', view, 8, 400);
    expect(curve.segments).toHaveLength(2);
    expect(curve.breaks).toHaveLength(1);
    expect(Math.abs(curve.breaks[0]! - 3.5)).toBeLessThan(0.05);
    const [left, right] = curve.segments;
    expect(left![left!.length - 2]).toBeLessThan(3.5);
    expect(right![0]).toBeGreaterThan(3.5);
    expect(left![left!.length - 1]).toBeLessThan(-100); // heading down at the hole, not joined to the other side
    expect(right![1]).toBeGreaterThan(100);
    expect(curve.roots).toEqual([]);
  });

  it('does the same for a hole that no pole explains: a column whose midpoint alone has no value', () => {
    // 5(x - 3.5), written so that the inner division fails at 3.5 alone: the line crosses zero at the hole, and it is a hole, not a root.
    const view: Viewport = { xMin: 0, xMax: 8, yMin: -10, yMax: 10 };
    const { curve } = curveOf('1/(1/(x-3.5))*5', view, 8, 400);
    expect(curve.segments).toHaveLength(2);
    expect(curve.breaks).toHaveLength(1);
    expect(Math.abs(curve.breaks[0]! - 3.5)).toBeLessThan(0.05);
    expect(curve.roots).toEqual([]);
  });

  it('keeps a hole that is not a pole as a gap: ln(sin(x)) has no value where sin(x) is not positive', () => {
    const { curve } = curveOf('ln(sin(x))');
    expect(curve.breaks.length).toBeGreaterThan(4);
    for (const segment of curve.segments) {
      for (let at = 0; at < segment.length; at += 2) expect(Math.sin(segment[at]!)).toBeGreaterThan(0);
    }
  });
});

describe('the step budget (ADR 0004 section 1, amended for plots)', () => {
  it('ends the function with budgetExceeded, drawing nothing, when even its column samples do not fit its allowance', () => {
    const fn = compileFunction({ id: 'f', text: 'sin(5000x)' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const job = sampleFunction(fn, { view: VIEW, columns: COLUMNS, height: HEIGHT }, { remaining: 500 });
    let step = job.next();
    while (!step.done) step = job.next();
    expect(step.value.failure?.code).toBe('budgetExceeded');
    expect(step.value.segments).toEqual([]);
  });

  it('says it is coarse, and draws nothing it cannot vouch for, when the steps run out after every column was sampled', () => {
    const fn = compileFunction({ id: 'f', text: 'sin(5000x)' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const allowance = { remaining: 6000 }; // the 801 samples cost about 4,800 of the 4,200 the first pass may spend... of the first 70%
    const job = sampleFunction(fn, { view: VIEW, columns: 200, height: HEIGHT }, allowance);
    let step = job.next();
    while (!step.done) step = job.next();
    expect(step.value.failure).toBeNull();
    expect(step.value.segments).toEqual([]);
    expect(step.value.coarse).toBe(true);
    expect(allowance.remaining).toBeGreaterThanOrEqual(0);
  });

  it('never spends more than its allowance, whatever the curve', () => {
    for (const text of ['sin(5000x)', '1/sin(x)', 'tan(x)', 'floor(x)', 'sin(1/x)', 'x^9']) {
      const fn = compileFunction({ id: 'f', text }, 0, 'radians');
      if (!fn.ok) throw new Error('compile');
      const allowance = { remaining: 40_000 };
      const job = sampleFunction(fn, { view: VIEW, columns: COLUMNS, height: HEIGHT }, allowance);
      let step = job.next();
      while (!step.done) step = job.next();
      expect(allowance.remaining, text).toBeGreaterThanOrEqual(0);
    }
  });

  it('allows one function no more than the plot limit, and the job no more than the job limit', () => {
    expect(LIMITS.plotFunctionSteps).toBeLessThanOrEqual(LIMITS.plotJobSteps);
    expect(LIMITS.plotJobSteps).toBeLessThan(LIMITS.maxSteps * 10);
    const fn = compileFunction({ id: 'f', text: 'sin(5000x)' }, 0, 'radians');
    if (!fn.ok) throw new Error('compile');
    const allowance = { remaining: LIMITS.plotFunctionSteps };
    const job = sampleFunction(fn, { view: VIEW, columns: COLUMNS, height: HEIGHT }, allowance);
    let step = job.next();
    while (!step.done) step = job.next();
    expect(LIMITS.plotFunctionSteps - allowance.remaining).toBeLessThanOrEqual(LIMITS.plotFunctionSteps);
  });
});

describe('round 3 of #348: only what was settled is drawn or listed', () => {
  /** Edges whose chord meets the view and which run across x = `at`. */
  const bridges = (curve: Curve, at: number, view: Viewport): string[] => {
    const found: string[] = [];
    for (const segment of curve.segments) {
      for (let index = 2; index < segment.length; index += 2) {
        const x0 = segment[index - 2]!, y0 = segment[index - 1]!, x1 = segment[index]!, y1 = segment[index + 1]!;
        const visible = Math.min(y0, y1) <= view.yMax && Math.max(y0, y1) >= view.yMin;
        if (visible && x0 < at && at < x1) found.push(`${x0}..${x1} (${y0} to ${y1})`);
      }
    }
    return found;
  };

  it('never bridges a pole of 1/sin(x) over x of +-200 at 800 x 400, whatever steps it has (A-J2)', () => {
    const view: Viewport = { xMin: -200, xMax: 200, yMin: -10, yMax: 10 };
    for (const allowed of [100_000, 40_000, 15_000]) {
      const { curve } = curveOf('1/sin(x)', view, 800, 400, allowed);
      for (let k = Math.ceil(-200 / Math.PI) + 1; k * Math.PI < 200 - 1; k += 1) expect(bridges(curve, k * Math.PI, view), `pole ${k} pi, ${allowed} steps`).toEqual([]);
      // What could not be settled is said so, or every pole is a listed break.
      expect(curve.coarse || curve.unresolved.length > 0 || curve.breaks.length >= 126, `${allowed} steps`).toBe(true);
    }
    // With the steps it is given, the branches between the poles are drawn.
    expect(curveOf('1/sin(x)', view, 800, 400).curve.segments.length).toBeGreaterThan(100);
  });

  it('never bridges a pole of 8/sin(x) over x of +-1000 either (A-J2)', () => {
    const view: Viewport = { xMin: -1000, xMax: 1000, yMin: -10, yMax: 10 };
    const { curve } = curveOf('8*1/sin(x)', view, 800, 400);
    for (let k = -318; k <= 318; k += 1) expect(bridges(curve, k * Math.PI, view), `pole ${k} pi`).toEqual([]);
    expect(curve.coarse || curve.unresolved.length > 0).toBe(true);
  });

  it('reports a root of tan(x) at 0, and a floor(x) zero stretch from 0, and not rounding noise (-3e-21, 9e-16)', () => {
    expect(curveOf('tan(x)', VIEW, 601).curve.roots).toContain(0);
    expect(curveOf('tan(x)', VIEW, 601).curve.roots.every(root => root === 0 || Math.abs(root) > 1e-3)).toBe(true);
    const { curve } = curveOf('floor(x)', VIEW, 1203);
    expect(curve.roots).toEqual([]);
    expect(curve.zeroSpans).toHaveLength(1);
    expect(curve.zeroSpans[0]![0]).toBe(0);
    expect(curve.zeroSpans[0]![1]).toBeGreaterThan(0.9);
    expect(curve.zeroSpans[0]![1]).toBeLessThan(1.0000001);
  });

  it('reports a flat run of zeros as a stretch, not as one root at its first sample: floor(x)/100 at 601 columns', () => {
    const { curve } = curveOf('floor(x)/100', VIEW, 601);
    expect(curve.roots).toEqual([]);
    expect(curve.zeroSpans).toHaveLength(1);
    expect(curve.zeroSpans[0]![0]).toBeGreaterThanOrEqual(0);
    expect(curve.zeroSpans[0]![0]).toBeLessThan(0.1);
    expect(curve.zeroSpans[0]![1]).toBeGreaterThan(0.9);
  });

  it('finds the roots a curve touches without crossing: (x-1)^2, x^2-2x+1, x^2 and (x-pi)^2 at every width (F-J3)', () => {
    for (const [text, root] of [['(x-1)^2', 1], ['x^2-2x+1', 1], ['x^2', 0], ['(x-pi)^2', Math.PI], ['1000*(x-2)^2', 2], ['(x+3)^4', -3]] as const) {
      for (const columns of [160, 288, 320, 601, 800, 825, 850, 1000, 1045, 1141, 1203]) {
        const { curve } = curveOf(text, VIEW, columns);
        expect(curve.roots.length, `${text} at ${columns} columns`).toBe(1);
        expect(Math.abs(curve.roots[0]! - root), `${text} at ${columns} columns`).toBeLessThan(1e-4);
      }
    }
  });

  it('does not make a touching root of a curve that only comes close: x^2 + 0.001 and (x-1)^2 + 1e-9', () => {
    for (const text of ['x^2+0.001', '(x-1)^2+1e-9', '1+sin(x)^2']) {
      for (const columns of [288, 800, 1203]) expect(curveOf(text, VIEW, columns).curve.roots, `${text} at ${columns} columns`).toEqual([]);
    }
  });

  it('keeps two touching roots apart when a crossing lies between them: x^2 (x - 2)^2 (x - 1)', () => {
    const { curve } = curveOf('x^2*(x-2)^2*(x-1)', { xMin: -1, xMax: 3, yMin: -2, yMax: 2 }, 800);
    expect(curve.roots.map(root => Math.round(root * 1e6) / 1e6)).toEqual([0, 1, 2]);
  });
});
