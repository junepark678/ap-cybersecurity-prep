import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression, isValue, type Angle } from './index';
import { expectClose, expectFailure, valueOf } from './testing';

interface CorpusRecord {
  id: string;
  op: string;
  input: { expression: string; angle?: Angle };
  expected: { value?: number; error?: { code: string; offset?: number } };
  tolerance: { kind: 'relative' | 'absolute'; value: string } | null;
}

const records = (corpus as unknown as CorpusRecord[]).filter(record => record.op === 'evaluate');

describe('corpus.json evaluate records (independent oracle values)', () => {
  it('finds the records this spec is responsible for', () => {
    expect(records.map(record => record.id)).toEqual(expect.arrayContaining(['elementary-precedence', 'degrees-sine', 'incomplete-expression']));
  });

  it.each(records)('$id', record => {
    const result = evaluateExpression(record.input.expression, record.input.angle ?? 'radians');
    const { value, error } = record.expected;
    if (error) {
      expect(result).toMatchObject({ code: error.code });
      expect(result).not.toHaveProperty('value');
      // The corpus pins the zero-based offset of the problem, which is where the span starts.
      if (error.offset !== undefined) expect(result).toMatchObject({ span: { start: error.offset } });
      return;
    }
    expect(record.tolerance, 'a value record must pin its tolerance').not.toBeNull();
    const tolerance = Number(record.tolerance!.value);
    const allowed = record.tolerance!.kind === 'relative' ? tolerance * Math.abs(value!) : tolerance;
    expect(Math.abs(valueOf(result) - value!)).toBeLessThanOrEqual(allowed);
  });
});

// Expected numbers below are worked out by hand or from well-known constants, not copied from output.
describe('precedence, unary minus, implicit multiplication and fractions', () => {
  it.each([
    ['2+3*4', 14], ['(2+3)*4', 20], ['10-4-3', 3], ['100/10/5', 2],
    ['-2^2', -4], ['(-2)^2', 4], ['2^3^2', 512], ['2^-1', 0.5], ['2^-3*4', 0.5], ['-2*3', -6], ['2*-3', -6], ['--2', 2], ['+2', 2],
    ['2(3+4)', 14], ['(1+2)(3+4)', 21], ['3(2)^2', 12], ['2^2(3)', 12], ['2 3', 6],
    ['1/4', 0.25], ['3/4+1/4', 1], ['1/2(4)', 2], ['(1+2)/(3+9)', 0.25], ['1/2^2', 0.25],
    ['3!', 6], ['-3!', -6], ['2^3!', 64], ['(2+1)!', 6], ['0!', 1], ['5!', 120],
    ['1.5e3', 1500], ['2e-3', 0.002], ['.5+.25', 0.75], ['  7 *  6 ', 42]
  ])('%s = %d', (text, expected) => {
    expectClose(valueOf(evaluateExpression(text)), expected);
  });

  it('multiplies a number by a constant written without an operator', () => {
    expectClose(valueOf(evaluateExpression('2pi')), 6.283185307179586);
    expectClose(valueOf(evaluateExpression('3e')), 8.154845485377136);
  });

  it('pins a representative expression to a hand-derived value', () => {
    // 1/2 + 3*(4-1)^2/9 - sqrt(16) = 0.5 + 3 - 4 = -0.5
    expect(valueOf(evaluateExpression('1/2+3(4-1)^2/9-sqrt(16)'))).toBeCloseTo(-0.5, 14);
  });

  it('returns exactly 0, never -0, for a zero result', () => {
    expect(Object.is(valueOf(evaluateExpression('-0')), 0)).toBe(true);
    expect(Object.is(valueOf(evaluateExpression('0*-1')), 0)).toBe(true);
  });
});

describe('powers and roots', () => {
  it.each([
    ['2^10', 1024], ['2^0.5', Math.SQRT2], ['4^(1/2)', 2], ['8^(1/3)', 2], ['0^0', 1],
    ['(-2)^3', -8], ['(-8)^(1/3)', -2], ['(-8)^(2/3)', 4], ['(-8)^(-1/3)', -0.5], ['(-32)^(1/5)', -2], ['(-8)^(2/6)', -2],
    ['sqrt(16)', 4], ['sqrt(2)', Math.SQRT2], ['nthroot(27,3)', 3], ['nthroot(-27,3)', -3], ['nthroot(16,4)', 2], ['nthroot(32,-5)', 0.5]
  ])('%s = %d', (text, expected) => {
    expectClose(valueOf(evaluateExpression(text)), expected);
  });

  it.each([
    ['(-8)^0.5', 'invalidDomain'],
    ['(-1)^(1/2)', 'invalidDomain'],
    ['(-8)^(1/3+0)', 'invalidDomain'],
    ['nthroot(-16,4)', 'invalidDomain'],
    ['nthroot(8,0)', 'invalidDomain'],
    ['nthroot(8,1.5)', 'invalidDomain'],
    ['0^-1', 'divisionByZero']
  ])('%s fails with %s', (text, code) => {
    const result = evaluateExpression(text);
    expect(result).toMatchObject({ code });
    expect(result).not.toHaveProperty('value');
  });

  it('takes a real root only for a literal ratio, not for a computed exponent', () => {
    // 1/3 written out is a ratio of literals; the same value reached through a variable is not.
    expectClose(valueOf(evaluateExpression('(-8)^(1/3)')), -2);
    expect(evaluateExpression('(-8)^0.3333333333333333')).toMatchObject({ code: 'invalidDomain' });
  });
});

describe('logarithms and exponentials', () => {
  it.each([
    ['ln(e)', 1], ['ln(1)', 0], ['ln(exp(2))', 2], ['log(1000)', 3], ['log(0.01)', -2], ['log(1)', 0],
    ['exp(0)', 1], ['exp(1)', Math.E], ['exp(-1)', 1 / Math.E]
  ])('%s = %d', (text, expected) => {
    const value = valueOf(evaluateExpression(text));
    if (expected === 0) expect(value).toBe(0);
    else expectClose(value, expected);
  });

  it.each([['ln(0)'], ['ln(-1)'], ['log(0)'], ['log(-5)']])('%s is an invalid domain', text => {
    expectFailure(evaluateExpression(text), 'invalidDomain', { start: 0, end: text.length });
  });
});

describe('trigonometry and inverse trigonometry', () => {
  it.each<[string, number]>([
    ['sin(0)', 0], ['cos(0)', 1], ['sin(pi/2)', 1], ['cos(pi)', -1], ['tan(pi/4)', 1], ['sin(pi/6)', 0.5], ['cos(pi/3)', 0.5],
    ['asin(1)', Math.PI / 2], ['acos(1)', 0], ['atan(1)', Math.PI / 4], ['asin(0.5)', Math.PI / 6], ['acos(0.5)', Math.PI / 3],
    ['atan(-1)', -Math.PI / 4]
  ])('radians: %s = %d', (text, expected) => {
    const value = valueOf(evaluateExpression(text, 'radians'));
    // Mathematically exact zeros come out as roundoff around 1e-16 in radians; allow that, nothing more.
    if (expected === 0) expect(Math.abs(value)).toBeLessThan(1e-15);
    else expectClose(value, expected);
  });

  it.each<[string, number]>([
    ['sin(30)', 0.5], ['cos(60)', 0.5], ['tan(45)', 1], ['sin(90)', 1], ['sin(-30)', -0.5], ['sin(390)', 0.5], ['cos(360)', 1],
    ['sin(150)', 0.5], ['cos(120)', -0.5], ['tan(135)', -1],
    ['asin(0.5)', 30], ['acos(0.5)', 60], ['atan(1)', 45], ['asin(-1)', -90], ['acos(-1)', 180], ['atan(0)', 0]
  ])('degrees: %s = %d', (text, expected) => {
    const value = valueOf(evaluateExpression(text, 'degrees'));
    if (expected === 0) expect(value).toBe(0);
    else expectClose(value, expected);
  });

  it('is exact at multiples of 90 degrees, where radian-based evaluation leaves roundoff', () => {
    expect(valueOf(evaluateExpression('sin(180)', 'degrees'))).toBe(0);
    expect(valueOf(evaluateExpression('cos(90)', 'degrees'))).toBe(0);
    expect(valueOf(evaluateExpression('cos(270)', 'degrees'))).toBe(0);
    expect(valueOf(evaluateExpression('sin(270)', 'degrees'))).toBe(-1);
    expect(valueOf(evaluateExpression('tan(180)', 'degrees'))).toBe(0);
  });

  it('uses the angle mode only for trigonometric functions', () => {
    for (const angle of ['degrees', 'radians'] as const) {
      expectClose(valueOf(evaluateExpression('sqrt(16)+ln(e)+abs(-2)', angle)), 7);
    }
    // sin(1) is 1 radian but 1 degree: the two modes must disagree.
    expectClose(valueOf(evaluateExpression('sin(1)', 'radians')), 0.8414709848078965);
    expectClose(valueOf(evaluateExpression('sin(1)', 'degrees')), 0.01745240643728351);
  });

  it('defaults to radians', () => {
    expect(evaluateExpression('sin(1)')).toEqual(evaluateExpression('sin(1)', 'radians'));
  });

  it.each([['asin(2)'], ['asin(-1.5)'], ['acos(1.0001)']])('%s is an invalid domain in either mode', text => {
    for (const angle of ['degrees', 'radians'] as const) expectFailure(evaluateExpression(text, angle), 'invalidDomain', { start: 0, end: text.length });
  });

  it('rejects tan at its poles in degree mode', () => {
    expectFailure(evaluateExpression('tan(90)', 'degrees'), 'invalidDomain', { start: 0, end: 7 });
    expectFailure(evaluateExpression('tan(270)', 'degrees'), 'invalidDomain', { start: 0, end: 8 });
    expectFailure(evaluateExpression('tan(-90)', 'degrees'), 'invalidDomain', { start: 0, end: 8 });
  });
});

describe('other functions', () => {
  it.each([
    ['abs(-3)', 3], ['abs(2.5)', 2.5], ['floor(2.7)', 2], ['floor(-2.5)', -3], ['floor(4)', 4],
    ['min(3,1,2)', 1], ['max(3,1,2)', 3], ['max(-1, -5)', -1], ['20!', 2432902008176640000]
  ])('%s = %d', (text, expected) => {
    expectClose(valueOf(evaluateExpression(text)), expected);
  });
});

describe('failures carry a code and the span of the offending text', () => {
  it.each<[string, string, number, number]>([
    ['sqrt(-1)', 'invalidDomain', 0, 8],
    ['1+sqrt(-1)', 'invalidDomain', 2, 10],
    ['1/0', 'divisionByZero', 0, 3],
    ['0/0', 'divisionByZero', 0, 3],
    ['2+4/(3-3)', 'divisionByZero', 2, 9],
    ['10^400', 'overflow', 0, 6],
    ['exp(1000)', 'overflow', 0, 9],
    ['171!', 'overflow', 0, 4],
    ['1e999', 'overflow', 0, 5],
    ['(-1)!', 'invalidDomain', 0, 5],
    ['2.5!', 'invalidDomain', 0, 4],
    ['sin(1,2)', 'arity', 0, 8],
    ['sqrt()', 'arity', 0, 6],
    ['max(1)', 'arity', 0, 6],
    ['nthroot(8)', 'arity', 0, 10],
    ['foo(1)', 'unknownName', 0, 3],
    ['1+zz', 'unknownName', 2, 4],
    ['x', 'unknownName', 0, 1],
    ['sin+1', 'unknownName', 0, 3]
  ])('%s -> %s at [%d, %d)', (text, code, start, end) => {
    expectFailure(evaluateExpression(text), code, { start, end });
  });

  it('reports a malformed row with a useful diagnostic and no value', () => {
    const result = evaluateExpression('2*(3+');
    expectFailure(result, 'syntax', { start: 5, end: 5 });
    expect(result).toMatchObject({ message: expect.stringMatching(/end of the row/) });
    expect(isValue(result)).toBe(false);
  });

  it.each<[string, number, number, RegExp]>([
    ['2+*3', 2, 3, /'\*'/],
    ['2 $ 3', 2, 3, /Unsupported character '\$'/],
    ['(2', 2, 2, /Expected '\)'/],
    ['2)', 1, 2, /Unexpected '\)'/],
    ['1.2.3', 3, 4, /second '\.'/],
    ['2 3 +', 5, 5, /end of the row/],
    ['f(,1)', 2, 3, /Unexpected ','/],
    ['2 == 3', 2, 3, /Unexpected '='/],
    ['|2|', 0, 1, /Unsupported character '\|'/],
    ['2 < 3', 2, 3, /Unsupported character '<'/],
    ['1+', 2, 2, /end of the row/]
  ])('rejects %j with a located explanation', (text, start, end, message) => {
    const result = evaluateExpression(text);
    expectFailure(result, 'syntax', { start, end });
    expect(result).toMatchObject({ message: expect.stringMatching(message) });
  });
});
