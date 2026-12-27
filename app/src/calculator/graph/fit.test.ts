import { describe, expect, it } from 'vitest';
import { compileAll } from '../plot/compile';
import type { Viewport } from '../plot/viewport';
import { fitJob } from './fit';
import type { Place } from './hit';

const HOME = { xMin: -10, xMax: 10, yMin: -7.5, yMax: 7.5 };

function fit(texts: string[], places: Place[] = [], view: Viewport = HOME): Viewport | null {
  const rows = compileAll(texts.map((text, at) => ({ id: `r${at}`, text, visible: true })), 'radians');
  const job = fitJob(rows, { view, columns: 400, height: 300 }, places);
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

  it('has nothing to say without rows', () => {
    expect(fit([])).toBeNull();
    expect(fit([''])).toBeNull();
  });
});
