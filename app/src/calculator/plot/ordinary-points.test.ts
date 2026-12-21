import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileFunction } from './compile';
import baseline from './ordinary-points-baseline.json';
import { pointsJob } from './points';
import { sampleFunction } from './sampler';

const view = { xMin: -10, xMax: 10, yMin: -10, yMax: 10 };

describe('ordinary graph points compared with 123290d4', () => {
  // Frozen from the original sampler and pointsJob using this exact viewport and row ID.
  it.each(baseline.rows)('preserves the roots and notes of $text', ({ text, results }) => {
    const fn = compileFunction({ id: 'f', text }, 0, 'radians');
    if (!fn.ok) throw new Error(`Cannot compile ${text}`);
    for (const [index, columns] of baseline.widths.entries()) {
      const spec = { view, columns, height: 400 };
      const curve = finish(sampleFunction(fn, spec));
      const { points, notes } = finish(pointsJob([fn], [{
        id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
      }], spec));
      const roots = points.filter(point => point.kinds.includes('root'));
      expect({ roots, notes }, `${columns} columns`).toEqual(results[index]);
    }
  });
});
