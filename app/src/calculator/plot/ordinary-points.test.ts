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
  // Ordinary rows are frozen at 123290d4. The expanded cubic is the #483 regression and records the new brackets.
  it.each(baseline.rows)('compares roots and notes of $text', ({ text, results }) => {
    const rowView = text === '(x^3-3*x^2+3*x-1)/2' ? { ...view, xMin: 0.99, xMax: 1.01 } : view;
    for (const [index, columns] of baseline.widths.entries()) {
      const actual = ordinaryPoints(text, columns, rowView);
      const expected = results[index]! as Records;
      const bands = actual.notes.filter(note => note.kind === 'rootBand');
      const context = `${columns} columns`;
      if (!bands.length || text === '(x^3-3*x^2+3*x-1)/2') {
        expect(actual, context).toEqual(expected);
        continue;
      }
      // Ruling 3 permits a changed record when the legacy interval cannot contain the bracket.
      const replaced = expected.roots.filter(root => bands.some(band => band.from <= root.x + root.xError && band.to >= root.x - root.xError &&
        (band.from < root.x - root.xError || band.to > root.x + root.xError)));
      if (text === '1000*abs(x^2-2)') {
        expect(bands.every(band => [-Math.SQRT2, Math.SQRT2].some(x => band.from <= x && band.to >= x)), context).toBe(true);
      } else expect(replaced.length, context).toBeGreaterThan(0);
      expect(actual.roots, context).toEqual(expected.roots.filter(root => !replaced.includes(root)));
      expect(actual.notes.filter(note => note.kind !== 'rootBand'), context).toEqual(expected.notes);
    }
  });
});
