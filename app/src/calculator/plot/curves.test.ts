import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { LIMITS } from '../limits';
import { evaluateExpression, evaluateRows } from '../index';
import { parseRow } from '../parser';
import { isFailure } from '../types';
import { expectClose, valueOf } from '../testing';
import { PATHS, sampleSequence, samplePath, type PathPoint, type PathSource } from './paths';
import {
  PARAMETERS, adoptParameters, carryParameters, defaultSpec, numberText, parameterProblem, parameterRows, placesOf, readParameters, rowText,
  withParameters
} from './parameters';
import { compileAll } from './compile';
import { pathTraceJob, plotJob, sequenceTraceJob } from './jobs';

const spec = { view: { xMin: -10, xMax: 10, yMin: -10, yMax: 10 }, columns: 600, height: 380 };
const budget = () => ({ remaining: LIMITS.maxSteps });
const code = (text: string): string => {
  const parsed = parseRow(text);
  return parsed.ok ? (evaluateExpression(text) as { code?: string }).code ?? 'ok' : parsed.failure.code;
};

describe('piecewise rows in the parser and evaluator (#363)', () => {
  it('picks the first piece that applies, and a bare last piece takes the rest', () => {
    const rows = (x: number) => evaluateRows([{ id: 'a', text: 'f(x) = {x < 0: -x, x < 5: x^2, 7}' }, { id: 'b', text: `f(${x})` }]).find(row => row.id === 'b')!.result;
    expect(valueOf(rows(-3))).toBe(3);
    expect(valueOf(rows(2))).toBe(4);
    expect(valueOf(rows(9))).toBe(7);
  });

  it('has no value where no piece applies', () => {
    const result = evaluateRows([{ id: 'a', text: 'f(x) = {x < 5: 1}' }, { id: 'b', text: 'f(9)' }])[1]!.result;
    expect(isFailure(result) && result.code).toBe('invalidDomain');
  });

  it('reuses the comparison grammar: chains, and every comparison sign', () => {
    const at = (x: number, piece: string) => evaluateRows([{ id: 'a', text: `f(x) = {${piece}: 1, 0}` }, { id: 'b', text: `f(${x})` }])[1]!.result;
    expect(valueOf(at(1, '0 < x < 2'))).toBe(1);
    expect(valueOf(at(0, '0 < x < 2'))).toBe(0);
    expect(valueOf(at(2, '0 <= x <= 2'))).toBe(1);
    expect(valueOf(at(2, 'x = 2'))).toBe(1);
    expect(valueOf(at(3, 'x >= 3'))).toBe(1);
  });

  it('refuses a stray condition, too many pieces and a bare piece that is not last', () => {
    expect(code('{x < 0: 1, 2, 3}')).toBe('syntax');
    expect(code('{x < 0}')).toBe('syntax');
    expect(code('{}')).toBe('syntax');
    const shape = (text: string): string => { const outcome = parseRow(text); return outcome.ok ? 'ok' : outcome.failure.code; };
    const pieces = (count: number) => Array.from({ length: count }, (_, i) => `x < ${i}: ${i}`).join(', ');
    expect(shape(`{${pieces(LIMITS.maxPieces)}}`)).toBe('ok');
    expect(shape(`{${pieces(LIMITS.maxPieces - 1)}, 99}`)).toBe('ok');
    expect(shape(`{${pieces(LIMITS.maxPieces + 1)}}`)).toBe('limitExceeded');
    expect(shape(`{${pieces(LIMITS.maxPieces)}, 99}`)).toBe('limitExceeded');
  });
});

describe('finite sums (#363)', () => {
  it('adds terms between whole bounds and gives 0 for an empty range', () => {
    expect(valueOf(evaluateExpression('sum(k, k, 1, 100)'))).toBe(5050);
    expect(valueOf(evaluateExpression('sum(k, k, 3, 2)'))).toBe(0);
    expect(valueOf(evaluateExpression('sum(1/2^k, k, 0, 30)'))).toBeCloseTo(2 - 2 ** -30, 14);
  });

  it('adds with compensation: ten tenths are exactly 1, and a large term does not swallow small ones', () => {
    expect(valueOf(evaluateExpression('sum(0.1, k, 1, 10)'))).toBe(1);
    expect(valueOf(evaluateExpression('sum(k, k, 1, 1000)'))).toBe(500500);
  });

  it('stops at the term limit before computing, and refuses fractional or huge bounds', () => {
    expect(valueOf(evaluateExpression(`sum(1, k, 1, ${LIMITS.maxSumTerms})`))).toBe(LIMITS.maxSumTerms);
    expect(code(`sum(1, k, 1, ${LIMITS.maxSumTerms + 1})`)).toBe('limitExceeded');
    expect(code('sum(k, k, 1, 2.5)')).toBe('invalidDomain');
    expect(code(`sum(k, k, 0, ${LIMITS.maxIndex + 1})`)).toBe('limitExceeded');
  });

  it('shadows the index inside the term only, and needs a plain name for it', () => {
    expect(valueOf(evaluateRows([{ id: 'a', text: 'k = 10' }, { id: 'b', text: 'sum(k, k, 1, 3) + k' }])[1]!.result)).toBe(16);
    expect(code('sum(k, 1, 1, 3)')).toBe('syntax');
    expect(code('sum(k, pi, 1, 3)')).toBe('syntax');
    expect(code('sum(k, k, 1)')).toBe('arity');
  });

  it('shares the nesting limit with the calculus calls', () => {
    const nest = (depth: number): string => (depth === 0 ? '1' : `sum(${nest(depth - 1)}, k, 1, 1)`);
    expect(code(nest(LIMITS.maxCalculusDepth))).toBe('ok');
    expect(code(nest(LIMITS.maxCalculusDepth + 1))).toBe('limitExceeded');
  });
});

describe('parametric, polar and sequence rows', () => {
  it('reads a pair as a path, with an optional range through the comparison grammar', () => {
    const plain = parseRow('(cos(t), sin(t))');
    expect(plain.ok && plain.row.kind).toBe('parametric');
    const ranged = parseRow('(t, t^2) : -1 <= t < 2');
    expect(ranged.ok && ranged.row.kind).toBe('parametric');
    const pair = parseRow('(1, 2)');
    expect(pair.ok && pair.row.kind).toBe('parametric');
  });

  it('reads r = f(theta) as polar and leaves other r equations alone', () => {
    const polar = parseRow('r = 2 sin(theta)');
    expect(polar.ok && polar.row.kind).toBe('polar');
    const plain = parseRow('r = 2 x');
    expect(plain.ok && plain.row.kind).not.toBe('polar');
    const constant = parseRow('r = 2');
    expect(constant.ok && constant.row.kind).not.toBe('polar');
    // A constant radius is polar when its range names theta, and only then.
    const circle = parseRow('r = 3 : 0 <= theta <= 2pi');
    expect(circle.ok && circle.row.kind).toBe('polar');
    for (const row of ['r = 3 : 0 <= t <= 2', 'r = 3 : 5', 'r = 3 :']) {
      const refused = parseRow(row);
      expect(refused.ok, row).toBe(false);
    }
  });

  it('allows seq only as a whole row', () => {
    const sequence = parseRow('seq(n^2, n, 1, 5)');
    expect(sequence.ok && sequence.row.kind).toBe('sequence');
    expect(code('1 + seq(n, n, 1, 5)')).toBe('syntax');
    expect(code('seq(n, n, 1, 5)')).not.toBe('ok');
  });

  it('gives no single value for a path or a sequence', () => {
    for (const row of ['(t, t)', 'r = theta', 'seq(n, n, 1, 3)']) {
      const result = evaluateExpression(row);
      expect(isFailure(result) && result.code, row).toBe('syntax');
    }
  });
});

/** A path source from two functions of the parameter. */
const source = (from: number, to: number, f: (t: number) => PathPoint | null): PathSource => ({
  range: function* () { return { from, to, fromClosed: true, toClosed: true, written: true }; },
  evaluate: function* (t) { return f(t) ?? { code: 'invalidDomain', span: { start: 0, end: 0 }, message: 'no value' }; }
});

describe('the path sampler', () => {
  it('follows a circle with one connected piece, inside the sample cap', () => {
    const shape = finish(samplePath(source(0, 2 * Math.PI, t => ({ x: Math.cos(t), y: Math.sin(t) })), spec, budget()));
    expect(shape.segments).toHaveLength(1);
    expect(shape.samples).toBeLessThanOrEqual(PATHS.maxSamples);
    expect(shape.coarse).toBe(false);
    for (let at = 0; at < shape.segments[0]!.length; at += 2) expect(Math.hypot(shape.segments[0]![at]!, shape.segments[0]![at + 1]!)).toBeCloseTo(1, 9);
  });

  it('breaks at a place with no value and lists it once', () => {
    const shape = finish(samplePath(source(-2, 2, t => (t === 0 ? null : { x: t, y: 1 / t })), spec, budget()));
    expect(shape.segments.length).toBe(2);
    expect(shape.gaps).toHaveLength(1);
    expect(Math.abs(shape.gaps[0]!)).toBeLessThan(1e-3);
  });

  it('never joins the two sides of a jump', () => {
    const shape = finish(samplePath(source(-3, 3, t => ({ x: t, y: t < 0.7 ? -4 : 4 })), spec, budget()));
    expect(shape.segments).toHaveLength(2);
    for (const segment of shape.segments) {
      const xs = segment.filter((_, at) => at % 2 === 0);
      expect(xs.some(x => x < 0.7 - 1e-6) && xs.some(x => x > 0.7 + 1e-6)).toBe(false);
    }
  });

  it('withholds what the budget cannot settle instead of drawing a chord, and is coarse when most is withheld', () => {
    const fine = finish(samplePath(source(0, 1, t => ({ x: t, y: 5 * Math.sin(2000 * t) })), spec, { remaining: 100_000 }));
    expect(fine.samples).toBeLessThanOrEqual(PATHS.maxSamples);
    const spending: PathSource = {
      range: function* () { return { from: 0, to: 1, fromClosed: true, toClosed: true, written: true }; },
      evaluate: function* (t, b) {
        b.remaining -= 1;
        return b.remaining < 0 ? { code: 'budgetExceeded', span: { start: 0, end: 0 }, message: 'long' } : { x: t, y: Math.sin(40 * t) };
      }
    };
    const starved = finish(samplePath(spending, spec, { remaining: 300 }));
    expect(starved.samples).toBeLessThanOrEqual(301);
    expect(starved.unresolved.length > 0 || starved.coarse).toBe(true);
    // Nothing is drawn across what was not settled.
    expect(starved.segments.every(segment => segment.length >= 4)).toBe(true);
  });

  it('bounds the work of a path that is wild everywhere', () => {
    let calls = 0;
    const shape = finish(samplePath(source(0, 1, t => { calls += 1; return { x: Math.sin(1e7 * t) * 9, y: Math.cos(3e7 * t) * 9 }; }), spec, budget()));
    expect(calls).toBeLessThanOrEqual(PATHS.maxSamples + 1);
    expect(shape.samples).toBeLessThanOrEqual(PATHS.maxSamples + 1);
  });
});

describe('sequence sampling', () => {
  it('lists terms and the indexes without a value', () => {
    const shape = finish(sampleSequence({
      range: function* () { return { from: 1, to: 4 }; },
      evaluate: function* (n: number) { return n === 2 ? { code: 'divisionByZero', span: { start: 0, end: 0 }, message: 'x' } : n * n; }
    } as never, budget()));
    expect(shape.terms.map(term => term.n)).toEqual([1, 3, 4]);
    expect(shape.undefinedAt).toEqual([2]);
  });
});

describe('plotting the rows end to end (#363)', () => {
  const plot = (rows: string[], angle: 'radians' | 'degrees' = 'radians') => {
    const compiled = compileAll(rows.map((text, index) => ({ id: `r${index}`, text })), angle);
    return finish(plotJob(compiled, spec));
  };

  it('draws a polar row in the unit of the angle setting, one turn by default in either', () => {
    const radians = plot(['r = 2 + 0 theta'], 'radians')[0]!;
    const degrees = plot(['r = 2 + 0 theta'], 'degrees')[0]!;
    expect(radians.path!.range.to).toBeCloseTo(2 * Math.PI, 12);
    expect(degrees.path!.range.to).toBe(360);
    for (const entry of [radians, degrees]) {
      expect(entry.path!.segments).toHaveLength(1);
      const points = entry.path!.segments[0]!;
      for (let at = 0; at < points.length; at += 2) expect(Math.hypot(points[at]!, points[at + 1]!)).toBeCloseTo(2, 9);
    }
  });

  it('gives a quarter turn exactly in degrees', () => {
    const entry = plot(['r = 3 + 0 theta : 0 <= theta <= 90'], 'degrees')[0]!;
    const last = entry.path!.ends[1]!;
    expect(last.x).toBeCloseTo(0, 12);
    expect(last.y).toBeCloseTo(3, 12);
  });

  it('gives a diagnostic and no curve for what the graph does not draw', () => {
    for (const row of ['{x^2 < 4: 1, 0}', '(cos(t), sin(t)) : 0 <= t', 'seq(n, n, 1, 501)']) {
      const entry = plot([row])[0]!;
      expect(entry.failure, row).toBeTruthy();
      expect(entry.curve ?? entry.path ?? entry.sequence).toBeFalsy();
    }
  });

  it('keeps a bound from another row live', () => {
    const wide = plot(['a = 3', '(t, t) : 0 <= t <= a'])[1]!;
    expect(wide.path!.range.to).toBe(3);
  });

  it('does not slow an ordinary function down: a function row alone is sampled as before', () => {
    const entry = plot(['x^2'])[0]!;
    expect(entry.curve!.segments).toHaveLength(1);
    expectClose(entry.curve!.segments[0]![entry.curve!.segments[0]!.length - 1]!, 100, 1e-9);
  });
});

describe('parameter ranges (#363)', () => {
  it('writes a number exactly, never 0.30000000000000004', () => {
    expect(numberText(0.1 + 0.2, 2)).toBe('0.3');
    expect(rowText('a', 0.1 + 0.2, { min: 0, step: 0.1 })).toBe('a = 0.3');
    expect(rowText('a', -0, { min: -1, step: 1 })).toBe('a = 0');
    expect(placesOf(0.05, 0)).toBe(2);
    expect(placesOf(2, -10)).toBe(0);
  });

  it('refuses a range that cannot be walked', () => {
    expect(parameterProblem({ min: 0, max: 1, step: 0.1 })).toBeNull();
    expect(parameterProblem({ min: 1, max: 1, step: 0.1 })).toBe('order');
    expect(parameterProblem({ min: 0, max: 1, step: 0 })).toBe('step');
    expect(parameterProblem({ min: 0, max: 1, step: 2 })).toBe('step');
    expect(parameterProblem({ min: 0, max: 2e6, step: 1 })).toBe('bound');
    expect(parameterProblem({ min: 0, max: 1, step: 1e-6 * 1.0001 })).toBe('positions');
    expect(parameterProblem({ min: Number.NaN, max: 1, step: 1 })).toBe('bound');
    expect(PARAMETERS.maxPositions).toBeGreaterThan(0);
  });

  it('offers a slider for a literal row that another row uses, and for nothing else', () => {
    const rows = [
      { id: 'a', text: 'a = 2' }, { id: 'b', text: 'y = a x' }, { id: 'c', text: 'c = 3' }, { id: 'd', text: 'd = a + 1' },
      { id: 'e', text: 'e = 1' }, { id: 'f', text: 'e = 2' }, { id: 'g', text: 'y = e' }, { id: 'h', text: 'x = 4' }
    ];
    expect(parameterRows(rows)).toEqual([{ id: 'a', name: 'a', value: 2 }]);
  });

  it('reads saved ranges, leaving out any that cannot be used, and writes them back beside other entries', () => {
    const tables: unknown[] = [{ start: 0 }, { kind: 'other' }, { kind: 'parameters', list: [
      { name: 'a', min: 0, max: 10, step: 0.5 }, { name: 'a', min: 0, max: 1, step: 1 }, { name: 'b', min: 5, max: 1, step: 1 }, { name: 3, min: 0, max: 1, step: 1 }, null
    ] }];
    expect(readParameters(tables)).toEqual([{ name: 'a', min: 0, max: 10, step: 0.5 }]);
    expect(readParameters([null])).toEqual([]);
    expect(readParameters([null, { kind: 'parameters', list: 'x' }])).toEqual([]);
    const written = withParameters([{ start: 0 }, { kind: 'other' }], [{ name: 'a', min: 0, max: 3, step: 1 }]);
    expect(written).toHaveLength(3);
    expect(readParameters(written)).toEqual([{ name: 'a', min: 0, max: 3, step: 1 }]);
    expect(withParameters([null], [])).toEqual([null]);
  });

  it('gives an unsaved value a decade around it, in a hundred steps', () => {
    expect(defaultSpec('a', 2)).toEqual({ name: 'a', min: -10, max: 10, step: 0.1 });
    expect(defaultSpec('a', 10)).toEqual({ name: 'a', min: -10, max: 10, step: 0.1 });
    expect(defaultSpec('a', -10.5)).toEqual({ name: 'a', min: -100, max: 100, step: 1 });
    expect(parameterProblem(defaultSpec('a', 1e9))).toBeNull();
  });

  it('lets the graph own the ranges: adopted from the graph, carried over an undo', () => {
    const own = { kind: 'parameters', list: [{ name: 'a', min: 0, max: 4, step: 1 }] };
    const stored = [{ start: 0 }, { kind: 'paired' }];
    expect(adoptParameters(stored, [null, own])).toEqual([...stored, own]);
    expect(adoptParameters(stored, [null])).toEqual(stored);
    const older = [{ start: 0 }, { kind: 'paired' }, { kind: 'parameters', list: [] }];
    expect(carryParameters(older, [null, own])).toEqual([{ start: 0 }, { kind: 'paired' }, own]);
  });
});

describe('tracing a path or sequence (#363)', () => {
  const compiled = (rows: string[], angle: 'radians' | 'degrees' = 'radians') => compileAll(rows.map((text, index) => ({ id: `r${index}`, text })), angle);
  const pathOf = (row: string) => {
    const fn = compiled([row])[0]!;
    if (fn.ok || !fn.path) throw new Error('not a path');
    return fn.path;
  };
  it('reads inside the range and refuses the parameter where the range ends and does not include it', () => {
    const path = pathOf('(t, 2t) : 0 <= t < 3');
    expect(finish(pathTraceJob(path, 0))).toMatchObject({ x: 0, y: 0 });
    expect(finish(pathTraceJob(path, 2.5))).toMatchObject({ x: 2.5, y: 5 });
    for (const t of [3, 4, -0.5]) expect(finish(pathTraceJob(path, t)), `t = ${t}`).toMatchObject({ code: 'invalidDomain' });
    const open = pathOf('(t, 2t) : 0 < t <= 3');
    expect(finish(pathTraceJob(open, 0))).toMatchObject({ code: 'invalidDomain' });
    expect(finish(pathTraceJob(open, 3))).toMatchObject({ x: 3, y: 6 });
  });
  it('reads a sequence only at its indexes', () => {
    const fn = compiled(['seq(n^2, n, 1, 4)'])[0]!;
    if (fn.ok || !fn.sequence) throw new Error('not a sequence');
    expect(finish(sequenceTraceJob(fn.sequence, 3))).toBe(9);
    for (const n of [0, 5, 2.5]) expect(finish(sequenceTraceJob(fn.sequence, n)), `n = ${n}`).toMatchObject({ code: 'invalidDomain' });
  });
  it('takes a sequence in the angle unit of the calculator', () => {
    const entry = finish(plotJob(compiled(['seq(sin(90n), n, 1, 4)'], 'degrees'), spec))[0]!;
    expect(entry.sequence!.terms.map(term => Math.round(term.y * 1e9) / 1e9)).toEqual([1, 0, -1, 0]);
  });
});

describe('a path that steps is never joined across the step (#363)', () => {
  it('breaks the stroke at every jump of (t, 0.5 floor(t)), however short the step', () => {
    const entry = finish(plotJob(compileAll([{ id: 'a', text: '(t, 0.5floor(t)) : -2 <= t <= 2' }], 'radians'), spec))[0]!;
    expect(entry.path!.segments).toHaveLength(4);
    for (const segment of entry.path!.segments) {
      const ys = segment.filter((_, at) => at % 2 === 1);
      expect(Math.max(...ys) - Math.min(...ys), 'a level piece').toBeLessThan(1e-9);
    }
  });
});
