import { describe, expect, it } from 'vitest';
import { activePaths, expected, graphSearches, limitTable, scalarChecks, tolerance, verticalWindow } from './bc-paths';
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
  return found.value;
};

describe.each(['bc-2', 'bc-3', 'bc-4', 'bc-5'])('%s authored calculator steps', form => {
  const paths = activePaths(form);
  it('covers every step exactly once', () => {
    expect(paths).toHaveLength(form === 'bc-2' ? 17 : form === 'bc-3' ? 19 : form === 'bc-4' ? 23 : 19);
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
      const rows = form === 'bc-5' ? result.value.slice(0, 3) : result.value.slice(1, 3);
      expect(rows.map(row => row.x)).toEqual(form === 'bc-5' ? [20000, 40000, 60000] : [-0.001, 0.001]);
      for (const row of rows) {
        const reference = form === 'bc-5'
          ? (3 * row.x + Math.sin(row.x)) / Math.sqrt(7 * row.x ** 2 + 4) : target;
        if (form === 'bc-5') expect(reference.toFixed(3)).toBe(target.toFixed(3));
        expect(Math.abs(Number(row.cells[0]) - reference)).toBeLessThanOrEqual(form === 'bc-5' ? 1e-12 : error);
      }
    } else if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot' || step.op === 'extremum') {
      const exprs = step.op === 'intersect' ? step.exprs : [step.expr];
      for (const { range, kind, features } of graphSearches(id, step)) {
        const { points, notes } = graphPoints(exprs, range, verticalWindow(id, step));
        for (const { x, y } of features) {
          expect(x).toBeGreaterThanOrEqual(val(range[0]));
          expect(x).toBeLessThanOrEqual(val(range[1]));
          const margin = kind === 'minimum' || kind === 'maximum' ? tolerance('extremum', x) : error;
          // The exponential crossing is returned as a checked root interval.
          if (id === 'bc-5-mcq-b-q02.2') {
            expect(notes.some(note => note.kind === 'rootBand' && !note.unresolved
              && note.from <= x && x <= note.to && note.to - note.from <= margin)).toBe(true);
            continue;
          }
          expect(points.some(p => p.kinds.includes(kind) && Math.abs(p.x - x) <= margin
            && (y === undefined || Math.abs(p.y - y) <= margin)), JSON.stringify({points, notes})).toBe(true);
        }
      }
      if (step.op === 'plot' && id === 'bc-2-mcq-b-q10.1') {
        // The graph choices on B10 distinguish upward and downward crossings.
        const probe = (x: number) => val(step.expr.replace(/\bx\b/g, `(${x})`));
        expect(probe(target - 1e-5)).toBeLessThan(0);
        expect(probe(target + 1e-5)).toBeGreaterThan(0);
      }
    } else {
      for (const { input, reference } of scalarChecks(id, step)) {
        expect(Math.abs(val(input) - reference)).toBeLessThanOrEqual(tolerance(step.op, reference));
      }
    }
  });
});
