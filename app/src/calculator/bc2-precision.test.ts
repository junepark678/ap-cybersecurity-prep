import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { describe, expect, it } from 'vitest';
import { parse } from 'yaml';
import { evaluateExpression, isFailure, isValue } from './index';
import { compileAll, type PlottableFunction } from './plot/compile';
import { plotJob } from './plot/jobs';
import { pointsJob } from './plot/points';
import type { Viewport } from './plot/viewport';

type Step = { op: string; expr?: string; exprs?: string[]; at?: string; from?: string; to?: string; interval?: string[] };
type Item = { id: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[]; parts?: { part: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[] }[] };
const root = join(process.cwd(), '..', 'items/calculus-bc/bc-2');
const paths: { id: string; step: Step }[] = [];
for (const file of readdirSync(root).filter(name => name.endsWith('.yaml')).sort()) {
  const item = parse(readFileSync(join(root, file), 'utf8')) as Item;
  if (item.slot?.calculator?.class === 'active') item.calculator_path?.forEach((step, i) => paths.push({ id: `${item.id}.${i + 1}`, step }));
  for (const part of item.parts ?? []) if (part.slot?.calculator?.class === 'active') part.calculator_path?.forEach((step, i) => paths.push({ id: `${item.id}.${part.part}.${i + 1}`, step }));
}

// Constants are computed from closed forms or independent high precision quadrature/root solving.
const expected: Record<string, number> = {
  'bc-2-mcq-b-q01.1': 2.957885715089195, 'bc-2-mcq-b-q03.1': Math.cos(1), 'bc-2-mcq-b-q03.2': Math.acos(2 / Math.PI),
  'bc-2-mcq-b-q04.1': 1.23370055013617, 'bc-2-mcq-b-q05.1': Math.cos(2) + 0.2, 'bc-2-mcq-b-q05.2': 1.772154247585,
  'bc-2-mcq-b-q06.1': 1.819270893798021, 'bc-2-mcq-b-q08.1': Math.log(102 / 240) / Math.log(0.82),
  'bc-2-mcq-b-q10.1': Math.LN2, 'bc-2-mcq-b-q12.1': Math.PI / 3, 'bc-2-mcq-b-q12.2': 14.196919941068604,
  'bc-2-frq-a-q01.b.1': 144.9937620385657, 'bc-2-frq-a-q01.d.1': 2 + 0.75 * Math.cos(0.75),
  'bc-2-frq-a-q02.a.1': Math.PI / 2, 'bc-2-frq-a-q02.a.2': 2.392699081698724,
  'bc-2-frq-a-q02.b.1': 0.665685424949238, 'bc-2-frq-a-q02.c.1': -0.866025403784439,
};

const val = (expression: string): number => {
  const result = evaluateExpression(expression, 'radians');
  if (!isValue(result) || isFailure(result)) throw new Error(`Calculator failed for ${expression}: ${JSON.stringify(result)}`);
  return result.value;
};
const near = (actual: number, target: number, tolerance: number) => expect(Math.abs(actual - target)).toBeLessThanOrEqual(tolerance);
const graphPoints = (expressions: string[], interval: string[]) => {
  const xmin = val(interval[0]!); const xmax = val(interval[1]!);
  const view: Viewport = { xMin: xmin, xMax: xmax, yMin: -10, yMax: 10 };
  const compiled = compileAll(expressions.map((text, i) => ({ id: `f${i + 1}`, text })), 'radians');
  const spec = { view, columns: 900, height: 600 };
  const plot = plotJob(compiled, spec); let p = plot.next(); while (!p.done) p = plot.next();
  const job = pointsJob(compiled.filter((f): f is PlottableFunction => f.ok), p.value, spec);
  let found = job.next(); while (!found.done) found = job.next();
  return found.value.points;
};

describe('BC-2 Form 2 authored calculator paths', () => {
  it('covers all 17 YAML steps and replays their full precision results', () => {
    expect(paths).toHaveLength(17);
    expect(paths.map(({ id }) => id).sort()).toEqual(Object.keys(expected).sort());
    for (const { id, step } of paths) {
      const target = expected[id]!;
      if (step.op === 'evaluate') {
        near(val(step.expr!.replace(/\bx\b/g, `(${step.at})`)), target, Math.abs(target) * 1e-12);
      } else if (step.op === 'derivative') {
        near(val(`derivative(${step.expr},${step.at})`), target, Math.abs(target) * 1e-8);
      } else if (step.op === 'integral') {
        near(val(`integral(${step.expr},${step.from},${step.to})`), target, 1e-9);
      } else if (step.op === 'root' || step.op === 'intersect') {
        const exprs = step.exprs ?? [step.expr!];
        const points = graphPoints(exprs, step.interval!);
        const point = points.find(p => p.kinds.includes(step.op === 'root' ? 'root' : 'intersection') && Math.abs(p.x - target) < 1e-7);
        expect(point, id).toBeDefined();
        near(point!.x, target, 1e-8);
        if (id === 'bc-2-mcq-b-q10.1') {
          const fn = compileAll([{ id: 'f', text: step.expr! }], 'radians')[0]!;
          expect(fn.ok).toBe(true);
          if (fn.ok) { expect(fn.valueAt(target - 1e-5)).toBeLessThan(0); expect(fn.valueAt(target + 1e-5)).toBeGreaterThan(0); }
        }
      } else if (step.op === 'plot') {
        const points = graphPoints([step.expr!], ['-1', '2']);
        const point = points.find(p => p.kinds.includes('root'));
        expect(point, id).toBeDefined();
        near(point!.x, target, 1e-8);
      } else throw new Error(`Unhandled calculator operation ${step.op} at ${id}`);
    }
  });
});
