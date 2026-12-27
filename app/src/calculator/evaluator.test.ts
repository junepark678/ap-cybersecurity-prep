import { describe, expect, it } from 'vitest';
import corpus from './corpus.json';
import { evaluateExpression, evaluateRows, isValue, type Angle } from './index';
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

  it('reads a literal ratio the same way with the sign inside or outside the parentheses', () => {
    expectClose(valueOf(evaluateExpression('(-8)^(-1/3)')), -0.5);
    expectClose(valueOf(evaluateExpression('(-8)^-(1/3)')), -0.5);
    expectClose(valueOf(evaluateExpression('(-8)^(-(1/3))')), -0.5);
    expectClose(valueOf(evaluateExpression('(-8)^+(1/3)')), -2);
    expectClose(valueOf(evaluateExpression('(-8)^-(-(1/3))')), -2);
    expectClose(valueOf(evaluateExpression('(-32)^-(2/5)')), 0.25);
    expectClose(valueOf(evaluateExpression('(-8)^-2')), 0.015625);
  });

  it('still rejects a computed exponent, whatever signs surround it', () => {
    for (const text of ['(-8)^-(1/(1+2))', '(-8)^-(2-1/3)', '(-8)^-(0.5/1.5)', '(-8)^-0.3333333333333333', '(-8)^-(1/3+0)', '(-8)^-(1/2)']) {
      expect(evaluateExpression(text), text).toMatchObject({ code: 'invalidDomain' });
    }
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

  it.each(['tan(pi/2)', 'tan(-pi/2)', 'tan(3pi/2)', 'tan(-3pi/2)', 'tan(5pi/2)', 'tan(101pi/2)', 'tan(3*pi/2)', 'tan((pi+pi)/4)'])(
    'radians: %s is a pole, not 1.6e16', text => {
      expectFailure(evaluateExpression(text, 'radians'), 'invalidDomain', { start: 0, end: text.length });
    });

  it('radians: finite values next to a pole and at the even multiples stay finite', () => {
    expectClose(valueOf(evaluateExpression('tan(pi/2-1e-6)')), 1 / Math.tan(1e-6), 1e-9);
    expectClose(valueOf(evaluateExpression('tan(pi/2+1e-6)')), -1 / Math.tan(1e-6), 1e-9);
    expectClose(valueOf(evaluateExpression('tan(pi/2-1e-9)')), 1e9, 1e-6);
    expectClose(valueOf(evaluateExpression('tan(3pi/2+1e-8)')), -1e8, 1e-6);
    expectClose(valueOf(evaluateExpression('tan(1.5707)')), 10381.327417569786, 1e-9);
    expect(Math.abs(valueOf(evaluateExpression('tan(pi)')))).toBeLessThan(1e-15);
    expect(Math.abs(valueOf(evaluateExpression('tan(2pi)')))).toBeLessThan(1e-15);
    expectClose(valueOf(evaluateExpression('tan(pi/4)')), 1);
    expectClose(valueOf(evaluateExpression('tan(-1)')), -1.5574077246549023);
  });

  describe('the reliable angle range of sin, cos and tan (2^20 quarter turns, ill-conditioned beyond it)', () => {
    const RADIANS = Math.floor(2 ** 20 * 1.57079632673412561417); // 1,647,099: the last whole number inside the range
    const DEGREES = 2 ** 20 * 90; // 94,371,840 degrees, the same angle

    it.each(['sin', 'cos', 'tan'])('radians: %s answers inside the range and is ill-conditioned from its edge on, at the argument', name => {
      for (const argument of [String(RADIANS), `-${RADIANS}`, '1647099.3279']) {
        expect(isValue(evaluateExpression(`${name}(${argument})`, 'radians')), `${name}(${argument})`).toBe(true);
      }
      for (const argument of ['1647100', '-1647100', '1e6*2', '1048577*pi/2', '1e10']) {
        const text = `${name}(${argument})`;
        expectFailure(evaluateExpression(text, 'radians'), 'illConditioned', { start: name.length + 1, end: text.length - 1 });
      }
    });

    it.each(['sin', 'cos', 'tan'])('degrees: %s answers inside the range and is ill-conditioned from its edge on, at the argument', name => {
      for (const argument of [String(DEGREES - 1), `-${DEGREES - 1}`, '1e6']) {
        expect(isValue(evaluateExpression(`${name}(${argument})`, 'degrees')), `${name}(${argument})`).toBe(true);
      }
      for (const argument of [String(DEGREES), `-${DEGREES}`, '1e9', String(DEGREES + 90)]) {
        const text = `${name}(${argument})`;
        expectFailure(evaluateExpression(text, 'degrees'), 'illConditioned', { start: name.length + 1, end: text.length - 1 });
      }
    });

    it.each(['sin', 'cos', 'tan'])('radians: %s boundary is 2^20 quarter turns of pi/2 exactly: answers just below it, rejects at it', name => {
      const boundary = 2 ** 20 * (Math.PI / 2); // exact: 2^19 * Math.PI
      const below = boundary - 2 ** -32; // the double just under it
      expect(boundary - below).toBeGreaterThan(0);
      expect(isValue(evaluateExpression(`${name}(1048576*pi/2-0.00001)`, 'radians')), `${name} at 1048576*pi/2-0.00001`).toBe(true);
      expect(isValue(evaluateExpression(`${name}(${below})`, 'radians')), `${name}(${below})`).toBe(true);
      expect(isValue(evaluateExpression(`${name}(-${below})`, 'radians')), `${name}(-${below})`).toBe(true);
      for (const argument of ['1048576*pi/2', String(boundary), `-${boundary}`]) {
        const text = `${name}(${argument})`;
        expectFailure(evaluateExpression(text, 'radians'), 'illConditioned', { start: name.length + 1, end: text.length - 1 });
      }
    });

    it.each(['sin', 'cos', 'tan'])('degrees: %s boundary is 94,371,840 exactly: answers just below it, rejects at it', name => {
      const below = DEGREES - 2 ** -26; // the double just under it
      expect(isValue(evaluateExpression(`${name}(${below})`, 'degrees')), `${name}(${below})`).toBe(true);
      expect(isValue(evaluateExpression(`${name}(-${below})`, 'degrees')), `${name}(-${below})`).toBe(true);
      expectFailure(evaluateExpression(`${name}(${DEGREES})`, 'degrees'), 'illConditioned', { start: name.length + 1, end: name.length + 1 + String(DEGREES).length });
    });

    it('the ill-conditioned message names fixed limits in both modes, with no locale formatting', () => {
      expect(evaluateExpression('sin(1e10)', 'radians')).toMatchObject({
        code: 'illConditioned',
        message: 'sin of an angle this large is ill-conditioned: use an angle below 1,647,099 radians.',
      });
      expect(evaluateExpression('cos(1e10)', 'degrees')).toMatchObject({
        code: 'illConditioned',
        message: 'cos of an angle this large is ill-conditioned: use an angle below 94,371,840 degrees.',
      });
    });

    it('radians: tan one multiple past the old cutoff is no longer a finite number, and just inside it is a pole or a value', () => {
      expectFailure(evaluateExpression('tan(1048577*pi/2)'), 'illConditioned', { start: 4, end: 16 });
      expectFailure(evaluateExpression('tan(1048575*pi/2)'), 'invalidDomain', { start: 0, end: 17 }); // 2^20 - 1: inside, an odd multiple
      expectFailure(evaluateExpression('tan(1048573*pi/2)'), 'invalidDomain', { start: 0, end: 17 });
      expect(isValue(evaluateExpression('tan(1048574*pi/2)'))).toBe(true); // an even multiple: tan is about 0
    });

    it('reports the argument span inside a larger expression and a user function, and not the whole call', () => {
      expectFailure(evaluateExpression('1+sin( 3e9 )*2'), 'illConditioned', { start: 7, end: 10 });
      const [, use] = evaluateRows([{ id: 'f', text: 'f(x)=cos(x)' }, { id: 'u', text: 'f(2e9)' }]);
      expect(use!.result).toMatchObject({ code: 'illConditioned', span: { start: 0, end: 6 } }); // the failure is reported at the call
    });
  });

  it('degrees: a tiny argument stays tiny instead of rounding to a whole period', () => {
    const tiny = 1e-14 * Math.PI / 180;
    expectClose(valueOf(evaluateExpression('sin(1e-14)', 'degrees')), Math.sin(tiny));
    expectClose(valueOf(evaluateExpression('tan(1e-14)', 'degrees')), Math.tan(tiny));
    expectClose(valueOf(evaluateExpression('tan(-1e-14)', 'degrees')), -Math.tan(tiny));
    expectClose(valueOf(evaluateExpression('sin(-1e-14)', 'degrees')), -Math.sin(tiny));
    expect(valueOf(evaluateExpression('cos(1e-14)', 'degrees'))).toBe(1);
    expectClose(valueOf(evaluateExpression('1/sin(1e-14)', 'degrees')), 1 / Math.sin(tiny));
    expectClose(valueOf(evaluateExpression('1/tan(-1e-14)', 'degrees')), -1 / Math.tan(tiny));
    // The same smallness one quarter turn away: cos near 90 and sin near 180 are small, not zero.
    const belowNinety = 90 - (90 - 1e-13); // exact distances between the quarter turn and the double next to it
    const aboveHalfTurn = 180 + 1e-13 - 180;
    expectClose(valueOf(evaluateExpression('cos(90-1e-13)', 'degrees')), Math.sin(belowNinety * Math.PI / 180), 1e-9);
    expectClose(valueOf(evaluateExpression('sin(180+1e-13)', 'degrees')), -Math.sin(aboveHalfTurn * Math.PI / 180), 1e-9);
  });

  it('degrees: tangent next to a pole is large and finite on the correct side, never the pole itself', () => {
    const gap = (pole: number, near: number): number => Math.abs(pole - near) * Math.PI / 180; // exact distance, in radians
    expectClose(valueOf(evaluateExpression('tan(90-1e-14)', 'degrees')), 1 / Math.tan(gap(90, 90 - 1e-14)), 1e-9);
    expectClose(valueOf(evaluateExpression('tan(90+1e-14)', 'degrees')), -1 / Math.tan(gap(90, 90 + 1e-14)), 1e-9);
    expectClose(valueOf(evaluateExpression('tan(-90+1e-14)', 'degrees')), -1 / Math.tan(gap(90, 90 - 1e-14)), 1e-9);
    expectClose(valueOf(evaluateExpression('tan(270-1e-13)', 'degrees')), 1 / Math.tan(gap(270, 270 - 1e-13)), 1e-9);
    expect(valueOf(evaluateExpression('tan(90-1e-14)', 'degrees'))).toBeGreaterThan(1e15);
    expect(valueOf(evaluateExpression('tan(90+1e-14)', 'degrees'))).toBeLessThan(-1e15);
    expectFailure(evaluateExpression('tan(450)', 'degrees'), 'invalidDomain', { start: 0, end: 8 });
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
    ['f(1)', 'unknownName', 0, 1],
    ['foo(1)', 'unknownName', 0, 1],
    ['1+zz', 'unknownName', 2, 3],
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
    // `=` compares (#376), so it is the second `=` of `==` that is unexpected.
    ['2 == 3', 3, 4, /Unexpected '='/],
    ['|2|', 0, 1, /Unsupported character '\|'/],
    // A comparison parses (#376) but has no single value; the graph draws a relation in x and y.
    ['2 < 3', 2, 3, /comparison has no single value/],
    ['1+', 2, 2, /end of the row/]
  ])('rejects %j with a located explanation', (text, start, end, message) => {
    const result = evaluateExpression(text);
    expectFailure(result, 'syntax', { start, end });
    expect(result).toMatchObject({ message: expect.stringMatching(message) });
  });
});

describe('the deepest legal function nesting', () => {
  /** f0(x)=x, then f1..f30 each calling the one before followed by 127 "+0" terms: 256 nodes per body, the most allowed. */
  const deepest = (): { id: string; text: string }[] => [
    { id: 'f0', text: 'f0(x)=x' },
    ...Array.from({ length: 30 }, (_, index) => ({ id: `f${index + 1}`, text: `f${index + 1}(x)=f${index}(x)${'+0'.repeat(127)}` })),
    { id: 'out', text: 'out=f30(1)' }
  ];

  it('stays within every declared limit and evaluates to a typed value, with no native RangeError', () => {
    const rows = deepest();
    expect(rows).toHaveLength(32);
    const outputs = evaluateRows(rows);
    for (const output of outputs.slice(0, -1)) expect(output.result, output.id).toMatchObject({ defined: { kind: 'function' } });
    expect(outputs[outputs.length - 1]!.result).toEqual({ value: 1 });
  });

  it('reports a failure at the bottom of the nesting as a typed failure at the outermost call, once per level', () => {
    const rows = deepest();
    rows[0] = { id: 'f0', text: 'f0(x)=1/(x-1)' };
    const result = evaluateRows(rows)[31]!.result;
    expectFailure(result, 'divisionByZero', { start: 4, end: 10 });
    expect((result as { message: string }).message.match(/In f\d+:/g)).toHaveLength(31); // out calls f30, f30 calls f29, ... f1 calls f0
  });
});
