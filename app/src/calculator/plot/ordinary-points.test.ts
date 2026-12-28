import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import baseline from './ordinary-points-baseline.json';
import { pointsJob } from './points';
import { sampleFunction } from './sampler';
import type { GraphPoint, PointNote } from './points';

const view = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };
type Records = { readonly roots: readonly GraphPoint[]; readonly notes: readonly PointNote[] };

function ordinaryPoints(text: string, columns: number, viewport = view): Records {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`Cannot compile ${text}`);
  const spec = { view: viewport, columns, height: 400 };
  const curve = finish(sampleFunction(fn, spec));
  const { points, notes } = finish(pointsJob([fn], [{
    id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
  }], spec));
  return { roots: points.filter(point => point.kinds.includes('root')), notes };
}

describe('ordinary graph points compared with 123290d4', () => {
  // Ordinary rows are frozen at 123290d4. A zero that rounding hides in a band too narrow to see is still a dot, known to that
  // band (#720). The expanded cubic is the #483 regression and records the brackets.
  it.each(baseline.rows)('compares roots and notes of $text', ({ text, results }) => {
    const rowView = text === '(x^3-3*x^2+3*x-1)/2' ? { ...view, xMin: 0.99, xMax: 1.01 } : view;
    for (const [index, columns] of baseline.widths.entries()) {
      const actual = ordinaryPoints(text, columns, rowView);
      const expected = results[index]! as Records;
      const context = `${columns} columns`;
      expect(actual.notes, context).toEqual(expected.notes);
      // At one width the steep corner on the x axis was missed then; both zeros are found now.
      if (text === '1000*abs(x^2-2)' && !expected.roots.length) { expect(actual.roots.map(root => root.xText), context).toEqual(['-1.414214', '1.414214']); continue; }
      const narrow = (rowView.xMax - rowView.xMin) / columns / 1024;
      expect(actual.roots.map(({ kinds, touch }) => ({ kinds, touch })), context).toEqual(expected.roots.map(({ kinds, touch }) => ({ kinds, touch })));
      for (const [at, root] of actual.roots.entries()) {
        const before = expected.roots[at]!;
        if (root.xError === before.xError) { expect(root, context).toEqual(before); continue; }
        expect(root.xError, context).toBeGreaterThan(before.xError);
        expect(root.xError, context).toBeLessThanOrEqual(narrow);
        expect(Math.abs(root.x - before.x), context).toBeLessThanOrEqual(root.xError);
      }
    }
  });
});
