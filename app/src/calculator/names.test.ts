import { describe, expect, it } from 'vitest';
import { evaluateRows, RowEngine, namesOf, type RowInput } from './index';
import { nameLength, NO_NAMES, type Names } from './names';
import { parseRow } from './parser';
import { compileAll } from './plot/compile';
import { expectFailure } from './testing';

const rows = (...texts: string[]): RowInput[] => texts.map((text, index) => ({ id: `r${index}`, text }));
/** The result of the last row. */
const last = (...texts: string[]) => evaluateRows(rows(...texts))[texts.length - 1]!.result;

function cut(run: string, names: Names = NO_NAMES): string[] {
  const list: string[] = [];
  for (let rest = run; rest; rest = rest.slice(list[list.length - 1]!.length)) list.push(rest.slice(0, nameLength(rest, names)));
  return list;
}

describe('a run of letters', () => {
  it.each([
    ['xy', 'x y'], ['axb', 'a x b'], ['xe', 'x e'], ['xsin', 'x sin'], ['asin', 'asin'], ['axsin', 'a x sin'], ['xpi', 'x pi'], ['pie', 'pi e'], ['rtheta', 'r theta'], ['sinx', 'sin x'],
    ['a_1', 'a_1'], ['xa_max', 'x a_max'], ['theta_1', 'theta_1'], ['_a', '_a']
  ])('%s is %s', (run, names) => { expect(cut(run).join(' ')).toBe(names); });

  it('takes the names of the rows first and longest', () => {
    const names = namesOf(['rate = 3', 'ab = 1', 'abc(t) = t', 'x1 = 2', 'a_1 = 4', 'sin = 3']);
    expect(cut('ratex', names)).toEqual(['rate', 'x']);
    expect(cut('abcab', names)).toEqual(['abc', 'ab']);
    expect(cut('x1y', names)).toEqual(['x1', 'y']);
    expect(cut('x12', names)[0]).toBe('x');
    expect(cut('a_1b', names)).toEqual(['a_1', 'b']);
    expect(cut('a_12', names)).toEqual(['a_12']);
    expect(names.has('sin')).toBe(false);
  });
});

describe('products without a sign', () => {
  const given = ['u = 3', 'a = 2', 'b = 5', 'c = 7', 'v = 11'];
  it.each([
    ['uv', 33], ['ab', 10], ['ue^u', 3 * Math.exp(3)], ['2usin(u)', 6 * Math.sin(3)], ['aub', 30], ['asin(1)', Math.PI / 2], ['a sin(u)', 2 * Math.sin(3)], ['u2', 6], ['ab^2', 50], ['1/ab', 2.5],
    ['u(u-3)', 0], ['2(u+1)', 8], ['(u+1)(u-2)', 4], ['a(b+c)', 24], ['a(b+c)^2', 288], ['ab(c)', 70], ['2^a(3)', 12], ['pi(2)', 2 * Math.PI], ['e(2)', 2 * Math.E]
  ])('%s', (text, value) => { expect(last(...given, text)).toEqual({ value: expect.closeTo(value, 12) }); });

  it('is one name where a row defines it, before or after', () => {
    expect(last('a = 2', 'b = 5', 'ab = 3', '2ab')).toEqual({ value: 6 });
    expect(evaluateRows(rows('2rate', 'rate = 4'))[0]!.result).toEqual({ value: 8 });
    expect(last('f(up) = 2up', 'f(3)')).toEqual({ value: 6 });
    expect(last('sum(kk, kk, 1, 3)')).toEqual({ value: 6 });
  });

  it('calls what a row defines as a function, and says when f is missing', () => {
    expect(last('p(x) = x^2', 'p(3)')).toEqual({ value: 9 });
    expect(last('f = 4', 'f(3)')).toEqual({ value: 12 });
    expectFailure(last('f(3)'), 'unknownName', { start: 0, end: 1 });
    expect(last('f(3)')).toMatchObject({ message: "Unknown function 'f'." });
    expectFailure(last('q(3)'), 'unknownName', { start: 0, end: 1 });
  });

  it('is an equation where it was no definition', () => {
    expect(parseRow('x(x-3) = 0')).toMatchObject({ ok: true, row: { kind: 'relation' } });
    expect(parseRow('2xy = 1')).toMatchObject({ ok: true, row: { kind: 'relation' } });
    expect(parseRow('f(2) = 4')).toMatchObject({ ok: false, failure: { code: 'syntax' } });
  });

  it('gives x, y and their products no value', () => {
    for (const text of ['xy = 1', 'xy = x + 2', 'yx = 4', 'xxy = 2']) {
      expect(parseRow(text), text).toMatchObject({ ok: true, row: { kind: 'relation' } });
      const [row] = compileAll(rows(text), 'radians');
      expect(!row!.ok && row!.relation?.form, text).toBe('implicit');
    }
    expect(namesOf(['xy = 1', 'yx(t) = t', 'ab = 3', 'x = 2', 'xa = 5'])).toEqual(new Map([['ab', 'value'], ['xa', 'value']]));
    expect(namesOf(['x(t) = cos(t)', 'y(t) = sin(t)'])).toEqual(new Map([['x', 'function'], ['y', 'function']]));
    // `x = 3` is a line, and `x^2` beside it stays the parabola (S9 of #720).
    expect(last('x = 3', 'x^2')).toMatchObject({ code: 'unknownName' });
    const [line, parabola, level, sum] = compileAll(rows('x = 3', 'x^2', 'y = 2', 'x + 1'), 'radians');
    expect(!line!.ok && line!.relation?.form).toBe('x');
    expect([parabola, level, sum].map(fn => fn!.ok && fn!.valueAt(5))).toEqual([25, 2, 6]);
    expect(parseRow('ab = 3')).toMatchObject({ ok: true, row: { kind: 'variable', name: 'ab' } });
  });

  it('is drawn', () => {
    const [curve, region] = compileAll(rows('xe^x', 'xy < 4'), 'radians');
    expect(curve!.ok && curve!.valueAt(1)).toBeCloseTo(Math.E, 12);
    expect(!region!.ok && region!.relation?.form).toBe('implicit');
  });
});

describe('a logarithm with a base', () => {
  it.each([['log_2(8)', 3], ['log_3(243)', 5], ['log_10(1000)', 3], ['log_(1/2)(8)', -3], ['log_2.5(6.25)', 2], ['log_e(e^2)', 2], ['log_2(8)^2', 9], ['2log_2(8)', 6], ['log(100)', 2], ['ln(e)', 1]])('%s', (text, value) => {
    expect(last(text)).toEqual({ value: expect.closeTo(value, 12) });
  });
  it('takes a name, and gives way to a row of that name', () => {
    expect(last('b = 2', 'log_b(32)')).toEqual({ value: 5 });
    expect(last('log_2(x) = 7x', 'log_2(8)')).toEqual({ value: 56 });
  });
  it('fails where it has no value', () => {
    expect(last('log_1(8)')).toMatchObject({ code: 'invalidDomain' });
    expect(last('log_2(0)')).toMatchObject({ code: 'invalidDomain' });
    expect(last('log_2')).toMatchObject({ code: 'syntax' });
    expect(last('log_(2)')).toMatchObject({ code: 'syntax' });
  });
  it('has a bound on its rounding, so its roots are found', () => {
    const [fn] = compileAll(rows('log_2(x) - 1'), 'radians');
    const steps = fn!.ok ? fn!.rootRounding!(2, { remaining: 1000 }, false) : null;
    let step = steps!.next();
    while (!step.done) step = steps!.next();
    expect(step.value).toBeTypeOf('number');
  });
});

it('reads the rows again when a name comes or goes, and gives what a fresh engine gives', () => {
  const engine = new RowEngine();
  const run = (list: readonly RowInput[]) => {
    const job = engine.plan(list);
    const steps = job.run();
    let step = steps.next();
    while (!step.done) step = steps.next();
    job.commit();
    return { recomputed: job.recomputed, outputs: step.value };
  };
  const list = (row: string) => rows('a = 2', 'b = 5', 'ab + 1', 'a(3)', '1 + 1', row);
  for (const row of ['', 'ab = 7', '', 'a(x) = x', 'ab(x) = x', 'c = 1', 'ab = 7']) expect(run(list(row)).outputs, row).toEqual(evaluateRows(list(row)));
  expect(run(list('')).recomputed).toEqual(expect.arrayContaining(['r2', 'r5']));
  expect(run(list('ab = 9')).recomputed).not.toContain('r4');
});
