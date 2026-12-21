import { describe, expect, it } from 'vitest';
import { activePaths, expected, limitTable, scalarInput, tolerance, verticalWindow } from './bc-paths';
import { evaluateExpression, isFailure, isValue } from '../calculator/index';
import { compileAll, type PlottableFunction } from '../calculator/plot/compile';
import { plotJob, tableJob } from '../calculator/plot/jobs';
import { pointsJob } from '../calculator/plot/points';
import type { Viewport } from '../calculator/plot/viewport';

const val = (expression: string): number => {
  const result = evaluateExpression(expression, 'radians');
  if (!isValue(result) || isFailure(result)) throw new Error(`Calculator failed for ${expression}: ${JSON.stringify(result)}`);
  return result.value;
};
const graphPoints = (expressions: string[], interval: string[], [yMin, yMax]: [number, number]) => {
  const xmin = val(interval[0]!); const xmax = val(interval[1]!);
  const view: Viewport = { xMin: xmin, xMax: xmax, yMin, yMax };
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

describe.each(['bc-2', 'bc-3', 'bc-4'])('%s authored calculator steps', form => {
  const paths = activePaths(form);
  it('covers every step exactly once', () => {
    expect(paths).toHaveLength(form === 'bc-2' ? 17 : form === 'bc-3' ? 19 : 23);
    expect(paths.map(({ id }) => id).sort()).toEqual(Object.keys(expected).filter(id => id.startsWith(`${form}-`)).sort());
  });

  it.each(paths)('$id reproduces the reference at calculator precision', ({ id, step }) => {
    const target = expected[id]!;
    const error = tolerance(step.op, target);
    if (step.op === 'table') {
      const columns = compileAll([{ id: 'f1', text: step.expr }], 'radians');
      const job = tableJob(columns, limitTable(step.reads));
      let result = job.next();
      while (!result.done) result = job.next();
      const rows = result.value.slice(1, 3);
      expect(rows.map(row => row.x)).toEqual([-0.001, 0.001]);
      for (const row of rows) expect(Math.abs(Number(row.cells[0]) - target)).toBeLessThanOrEqual(error);
    } else if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot' || step.op === 'extremum') {
      const exprs = step.op === 'intersect' ? step.exprs : [step.expr];
      const range = step.op === 'plot' ? ['-1', '2'] : step.interval;
      const kind = step.op === 'intersect' ? 'intersection' : step.op === 'extremum' ? 'minimum' : step.op === 'plot' ? 'minimum' : 'root';
      expect(target).toBeGreaterThanOrEqual(val(range[0]!));
      expect(target).toBeLessThanOrEqual(val(range[1]!));
      const points = graphPoints(exprs, range, verticalWindow(id, step));
      expect(points.some(p => p.kinds.includes(kind) && Math.abs(p.x - target) <= error), JSON.stringify(points)).toBe(true);
      if (step.op === 'extremum') {
        const value = val(step.expr.replace(/\bx\b/g, `(${target})`));
        const reported = /approximately ([−-]?[\d.]+)/.exec(step.reads)?.[1]?.replace('−', '-');
        expect(reported, id).toBeDefined();
        expect(Math.abs(value - Number(reported))).toBeLessThanOrEqual(1e-6);
      }
      if (step.op === 'plot') {
        expect(points.some(p => p.kinds.includes('minimum') && p.x < 0), JSON.stringify(points)).toBe(true);
        expect(points.some(p => p.kinds.includes('minimum') && p.x > 0), JSON.stringify(points)).toBe(true);
      }
    } else {
      expect(Math.abs(val(scalarInput(step)) - target)).toBeLessThanOrEqual(error);
    }
  });
});
