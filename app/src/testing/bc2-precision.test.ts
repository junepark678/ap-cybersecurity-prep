import { describe, expect, it } from 'vitest';
import { activePaths, expected, scalarInput, tolerance } from './bc-paths';
import { evaluateExpression, isFailure, isValue } from '../calculator/index';
import { compileAll, type PlottableFunction } from '../calculator/plot/compile';
import { plotJob } from '../calculator/plot/jobs';
import { pointsJob } from '../calculator/plot/points';
import type { Viewport } from '../calculator/plot/viewport';

const val = (expression: string): number => {
  const result = evaluateExpression(expression, 'radians');
  if (!isValue(result) || isFailure(result)) throw new Error(`Calculator failed for ${expression}: ${JSON.stringify(result)}`);
  return result.value;
};
const graphPoints = (expressions: string[], interval: string[]) => {
  const xmin = val(interval[0]!); const xmax = val(interval[1]!);
  const view: Viewport = { xMin: xmin, xMax: xmax, yMin: -10, yMax: 10 };
  const compiled = compileAll(expressions.map((text, i) => ({ id: `f${i + 1}`, text })), 'radians');
  const spec = { view, columns: 900, height: 600 };
  const plot = plotJob(compiled, spec);
  let p = plot.next();
  while (!p.done) p = plot.next();
  const job = pointsJob(compiled.filter((f): f is PlottableFunction => f.ok), p.value, spec);
  let found = job.next();
  while (!found.done) found = job.next();
  return found.value.points;
};

describe('BC-2 authored calculator steps', () => {
  const paths = activePaths('bc-2');
  it('covers every step exactly once', () => {
    expect(paths).toHaveLength(17);
    expect(paths.map(({ id }) => id).sort()).toEqual(Object.keys(expected).sort());
  });

  it.each(paths)('$id reproduces the reference at calculator precision', ({ id, step }) => {
    const target = expected[id]!;
    const error = tolerance(step.op, target);
    if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot') {
      const exprs = step.op === 'intersect' ? step.exprs : [step.expr];
      const range = step.op === 'plot' ? ['-1', '2'] : step.interval;
      const kind = step.op === 'intersect' ? 'intersection' : 'root';
      expect(target).toBeGreaterThanOrEqual(val(range[0]!));
      expect(target).toBeLessThanOrEqual(val(range[1]!));
      const points = graphPoints(exprs, range);
      expect(points.some(p => p.kinds.includes(kind) && Math.abs(p.x - target) <= error)).toBe(true);
      if (step.op === 'plot') {
        // The graph choices on B10 distinguish upward and downward crossings.
        const probe = (x: number) => val(step.expr.replace(/\bx\b/g, `(${x})`));
        expect(probe(target - 1e-5)).toBeLessThan(0);
        expect(probe(target + 1e-5)).toBeGreaterThan(0);
      }
    } else {
      expect(Math.abs(val(scalarInput(step)) - target)).toBeLessThanOrEqual(error);
    }
  });
});
