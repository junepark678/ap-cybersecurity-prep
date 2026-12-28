import { describe, expect, it } from 'vitest';
import { compileAll } from '../plot/compile';
import type { Viewport } from '../plot/viewport';
import { fitJob } from './fit';
import type { Place } from './hit';
import { CORNER } from './corner';

const HOME = { xMin: -10, xMax: 10, yMin: -7.5, yMax: 7.5 };

function fit(texts: string[], places: Place[] = [], view: Viewport = HOME, columns = 400, height = 300): Viewport | null {
  const rows = compileAll(texts.map((text, at) => ({ id: `r${at}`, text, visible: true })), 'radians');
  const job = fitJob(rows, { view, columns, height }, places);
  for (;;) {
    const step = job.next();
    if (step.done) return step.value;
  }
}

const holds = (view: Viewport, x: number, y: number): boolean => x > view.xMin && x < view.xMax && y > view.yMin && y < view.yMax;

describe('the view that shows what the rows have (#720)', () => {
  it('goes to where two curves meet far above the home view', () => {
    const view = fit(['1200*1.05^x', '3000'])!;
    expect(holds(view, 18.7802, 3000)).toBe(true);
    expect(holds(view, 0, 1200)).toBe(true);
  });

  it('shows the roots and the turning point of a parabola that the home view cuts', () => {
    const view = fit(['x^2-40'])!;
    expect(holds(view, Math.sqrt(40), 0)).toBe(true);
    expect(holds(view, -Math.sqrt(40), 0)).toBe(true);
    expect(holds(view, 0, -40)).toBe(true);
  });

  it('shows a stretch of a curve that has no point', () => {
    const view = fit(['2^x+500'])!;
    expect(holds(view, 0, 501)).toBe(true);
    expect(view.yMax - view.yMin).toBeLessThan(4000);
  });

  it('takes the points of a table with it', () => {
    const view = fit(['x'], [{ x: 40, y: 90 }])!;
    expect(holds(view, 40, 90)).toBe(true);
    expect(holds(view, 0, 0)).toBe(true);
  });

  it('shows a circle away from the middle', () => {
    const view = fit(['(x-30)^2+(y-20)^2=25'])!;
    expect(holds(view, 30, 25)).toBe(true);
    expect(holds(view, 25, 20)).toBe(true);
  });

  it('does not search a function that takes long beyond the view: the points it has there are given', () => {
    expect(fit(['integral(t, 0, x)'])).toBeNull();
    const view = fit(['integral(t, 0, x)'], [{ x: 0, y: 0 }, { x: 12, y: 72 }])!;
    expect(holds(view, 12, 72)).toBe(true);
  });

  it('counts a ring as a point: the hole of a quotient is in the view', () => {
    // The graph gives the rings it shows; the search, five times as wide, looks for holes at rounder numbers than 2.
    const view = fit(['(x^2-4)/(x-2)'], [{ x: 2, y: 4 }])!;
    expect(holds(view, 2, 4)).toBe(true);
    expect(holds(view, -2, 0)).toBe(true);
    expect(holds(view, 0, 2)).toBe(true);
  });

  it('counts the ends of pieces, open and closed', () => {
    const view = fit(['{x < 1: x, x >= 1: 30}'])!;
    expect(holds(view, 1, 1)).toBe(true);
    expect(holds(view, 1, 30)).toBe(true);
  });

  it('puts no point under the Home button, in the low picture of the exam and on the phone', () => {
    for (const [columns, height] of [[400, 157], [412, 300], [343, 350]] as const) {
      const view = fit(['(x^2-4)/(x-2)'], [{ x: 2, y: 4 }], { xMin: -10, xMax: 10, yMin: -10 * height / columns, yMax: 10 * height / columns }, columns, height)!;
      for (const [x, y] of [[2, 4], [-2, 0], [0, 2]] as const) {
        const px = (x - view.xMin) / (view.xMax - view.xMin) * columns, py = (view.yMax - y) / (view.yMax - view.yMin) * height;
        expect(px > columns - CORNER && py < CORNER, `${columns}: ${x}, ${y}`).toBe(false);
      }
    }
  });

  it('keeps equal scales where a closed curve is drawn: a circle is a circle', () => {
    const equal = (view: Viewport, columns: number, height: number): number => (view.xMax - view.xMin) / columns / ((view.yMax - view.yMin) / height);
    for (const [columns, height] of [[400, 157], [412, 300], [343, 350]] as const) {
      const home = { xMin: -10, xMax: 10, yMin: -10 * height / columns, yMax: 10 * height / columns };
      for (const texts of [['x^2+y^2=25', 'x+1'], ['(x-30)^2+(y-20)^2<=25']]) {
        expect(equal(fit(texts, [], home, columns, height)!, columns, height), `${texts.join()} at ${columns}`).toBeCloseTo(1, 9);
      }
      // A path comes with the places it is drawn through, as the graph gives them.
      const turn = Array.from({ length: 64 }, (_, k) => k * Math.PI / 32);
      const heart = turn.map(a => ({ x: (2 + 2 * Math.cos(a)) * Math.cos(a), y: (2 + 2 * Math.cos(a)) * Math.sin(a) }));
      expect(equal(fit(['r = 2 + 2cos(theta)'], heart, home, columns, height)!, columns, height)).toBeCloseTo(1, 9);
      const oval = turn.map(a => ({ x: 3 * Math.cos(a), y: 2 * Math.sin(a) }));
      expect(equal(fit(['(3cos(t), 2sin(t)) : 0 <= t <= 2pi'], oval, home, columns, height)!, columns, height)).toBeCloseTo(1, 9);
      // A path that does not close is fitted like a function.
      const arc = turn.map(a => ({ x: a, y: 40 * a }));
      expect(equal(fit(['(t, 40t) : 0 <= t <= 6'], arc, home, columns, height)!, columns, height)).not.toBeCloseTo(1, 1);
      // A function alone is fitted to its points, each axis by itself.
      expect(equal(fit(['x^2-40'], [], home, columns, height)!, columns, height)).not.toBeCloseTo(1, 1);
    }
  });

  it('has nothing to say without rows', () => {
    expect(fit([])).toBeNull();
    expect(fit([''])).toBeNull();
  });
});
