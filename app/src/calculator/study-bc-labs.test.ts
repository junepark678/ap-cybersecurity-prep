import { describe, expect, it } from 'vitest';
import { evaluateExpression, finish, isValue } from './index';
import { compileAll, plotJob, pointsJob, type PlottableFunction } from './plot';

// Student inputs and view from study-bc/practice/unit-9.md. Expectations come
// from the closed forms in the separate answer key, not from calculator output.
const spec = { view: { xMin: -4, xMax: 4, yMin: -4, yMax: 4 }, columns: 800, height: 800 };

describe('BC study calculator labs', () => {
  it('draws the garden and circle, finds the angle roots, and checks the area', () => {
    const polar = compileAll([
      { id: 'garden', text: 'r = 2 + cos(theta)' },
      { id: 'circle', text: 'r = 2 + 0*theta' }
    ], 'radians');
    const paths = finish(plotJob(polar, spec));
    for (const path of paths) {
      expect(path.reason).toBe('plotted');
      expect(path.path?.failure).toBeNull();
      expect(path.path?.coarse).toBe(false);
      expect(path.path?.unresolved).toEqual([]);
      expect(path.path?.segments.length).toBeGreaterThan(0);
    }
    const garden = polar[0];
    expect(garden && !garden.ok && garden.path).toBeTruthy();
    if (!garden || garden.ok || !garden.path) throw new Error('Garden path did not compile');
    const point = finish(garden.path.evaluate(Math.PI / 2, { remaining: 100000 }));
    if ('code' in point) throw new Error(point.message);
    expect(point.r).toBeCloseTo(2, 10);
    expect(point.x).toBeCloseTo(0, 10);
    expect(point.y).toBeCloseTo(2, 10);

    const rootRows = compileAll([{ id: 'angle', text: 'cos(x)' }], 'radians');
    const plotted = finish(plotJob(rootRows, spec));
    const functions = rootRows.filter((row): row is PlottableFunction => row.ok);
    const roots = finish(pointsJob(functions, plotted, spec)).points
      .filter(point => point.kinds.includes('root')).map(point => point.x).sort((a, b) => a - b);
    expect(roots).toHaveLength(2);
    expect(roots[0]).toBeCloseTo(-Math.PI / 2, 6);
    expect(roots[1]).toBeCloseTo(Math.PI / 2, 6);

    const area = evaluateExpression('integral(((2+cos(x))^2-4)/2,-pi/2,pi/2)', 'radians');
    expect(isValue(area)).toBe(true);
    if (!isValue(area)) throw new Error('Area did not evaluate');
    expect(area.value).toBeCloseTo(4 + Math.PI / 4, 8);
  });
});
