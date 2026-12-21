// Compiled into a dev-only local script by the qualification runner.
import { evaluateExpression, evaluateRows } from '../../src/calculator';
import type { Angle, RowInput } from '../../src/calculator';
import { fitRows } from '../../src/calculator/fit/fit';
import { compileAll, compileFunction } from '../../src/calculator/plot/compile';
import { overlapJob, plotJob } from '../../src/calculator/plot/jobs';
import { pointsJob } from '../../src/calculator/plot/points';
import { insideDrawn } from '../../src/calculator/plot/relation';
import { sampleFunction, type SampleSpec } from '../../src/calculator/plot/sampler';
import { drive, finish } from '../../src/calculator/scheduler';

export type ScalarCase = {
  id: string;
  op: string;
  input: { expression?: string; at?: number; interval?: number[]; angle?: Angle;
    kind?: 'linear' | 'quadratic'; points?: number[][] };
};
type Sample = { x: number; y: number };
const scheduler = {
  now: () => performance.now(),
  defer: (callback: () => void) => { setTimeout(callback, 0); },
};

async function run<T>(job: Generator<void, T>): Promise<T> {
  return new Promise(resolve => drive(job, { schedule: scheduler.defer, now: scheduler.now, isCurrent: () => true, onDone: resolve }));
}

async function graph(rows: string[], spec: SampleSpec, angle: Angle = 'radians', samples: Sample[] = []) {
  const compiled = compileAll(rows.map((text, i) => ({ text, id: `r${i + 1}` })), angle);
  const start = performance.now();
  const entries = await run(plotJob(compiled, spec));
  const plotMs = performance.now() - start;
  const points = await run(pointsJob(
    compiled.flatMap(fn => fn.ok ? [fn] : []), entries, spec,
    compiled.flatMap(fn => !fn.ok && fn.relation ? [fn.relation] : []),
  ));
  const overlap = await run(overlapJob(compiled, entries, spec));
  return {
    ...points, plotMs, totalMs: performance.now() - start, overlap,
    breaks: entries.map(entry => entry.curve?.breaks ?? []),
    unresolved: entries.map(entry => entry.curve?.unresolved ?? []),
    diagnostics: entries.map(entry => ({
      reason: entry.reason, failure: entry.failure, drawn: Boolean(entry.curve || entry.relation),
    })),
    unsupported: compiled.flatMap((fn, index) => !fn.ok && !fn.relation ? [index] : []),
    inside: samples.map(({ x, y }) => entries.flatMap((entry, index) => {
      const shape = entry.relation;
      return shape?.region && insideDrawn(shape, x, y) ? [index] : [];
    })),
  };
}

async function scalar({ op, input }: ScalarCase, oracleCenter?: number) {
  const { expression, at, interval, angle } = input;
  if (op === 'root') {
    const [xMin, xMax] = interval!;
    const found = await graph([expression!], { view: { xMin, xMax, yMin: -10, yMax: 10 }, columns: 800, height: 400 }, angle);
    const roots = found.points.filter(point => point.kinds.includes('root'));
    if (!roots.length) return { error: { code: 'noRoot' } };
    if (roots.length !== 1) return { error: { code: 'multipleRoots' } };
    return { values: { value: roots[0].x } };
  }
  if (op === 'fit') {
    const fit = fitRows(input.points!.map(([x, y]) => [String(x), String(y)]), input.kind!);
    if (fit.status !== 'fit') return { error: { code: fit.status === 'invalid' ? fit.issues[0].code : 'empty' } };
    if (fit.fit.model === 'linear') return { values: { slope: fit.fit.m, intercept: fit.fit.b, r2: fit.fit.r2 } };
    // The public prediction uses the centred fit. Recover its local slope from symmetric predictions.
    const center = oracleCenter!;
    if (fit.fit.model !== 'quadratic') return { error: { code: 'unexpectedModel' } };
    const { a, predict } = fit.fit;
    return { values: { center, a, b: (predict(center + 1) - predict(center - 1)) / 2, c: predict(center) } };
  }
  const source = op === 'derivative' ? `derivative(${expression},${at})`
    : op === 'integral' ? `integral(${expression},${interval!.join(',')})` : expression!;
  const result = evaluateExpression(source!, angle);
  if ('value' in result) return { values: { value: result.value } };
  if ('code' in result) return { error: { code: result.code, offset: result.span?.start } };
  return { error: { code: 'missingValue' } };
}

function calculus(input: { angle?: Angle; expression?: string; rows?: RowInput[] }) {
  return input.rows ? evaluateRows(input.rows, input.angle)[input.rows.length - 1].result
    : evaluateExpression(input.expression!, input.angle);
}

function rootRecords(text: string, specs: SampleSpec[]) {
  const fn = compileFunction({ id: 'f', text }, 0, 'radians');
  if (!fn.ok) throw new Error(`Cannot compile ${text}`);
  return specs.map(spec => {
    const curve = finish(sampleFunction(fn, spec));
    const { points, notes } = finish(pointsJob([fn], [{
      id: fn.id, label: fn.label, text, curve, relation: null, failure: null, reason: 'plotted',
    }], spec));
    return { roots: points.filter(point => point.kinds.includes('root')), notes, breaks: curve.breaks };
  });
}

export const qualificationEngine = { scalar, graph, calculus, rootRecords };
Object.assign(window, { qualificationEngine });
