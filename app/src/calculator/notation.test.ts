import { describe, expect, it } from 'vitest';
import { print } from './field/print';
import { read } from './field/read';
import { rowNames } from './names';
import { compileFunction } from './plot/compile';
import { finish } from './scheduler';
import { withoutThousands } from './parser';
import { evaluateRows } from './index';
import { letterOf, type Box } from './field/tree';
import { isFailure, isValue } from './types';

/** What a page or a hand writes, as the engine reads it (#720). */
const results = (...texts: string[]) => evaluateRows(texts.map((text, index) => ({ id: `r${index}`, text }))).map(row => row.result);
/** The value of the last row, or the code of its failure. */
function last(...texts: string[]): number | string {
  const result = results(...texts)[texts.length - 1]!;
  return isValue(result) ? result.value : isFailure(result) ? result.code : 'defined';
}

describe('the letter of an integral and of a derivative (M2)', () => {
  it.each<[string[], number]>([
    [['g(x) = integral(cos(t^2), 0, x)', 'g(2)'], 0.4614614624332164], [['integral(e^t, 0, 1)'], Math.E - 1], [['derivative(t^3, 2)'], 12], [['a = 3', 'integral(a t, 0, 1)'], 1.5],
    [['a = 3', 'integral(a t^2, 0, 1, t)'], 1], [['t = 5', 'integral(t^2, 0, 3, t)'], 9], [['integral(theta, 0, 2)'], 2], [['integral(x^2, 0, 3)'], 9], [['integral(integral(s t, 0, 1, s), 0, 2, t)'], 1]
  ])('%j is %d', (rows, value) => { expect(last(...rows)).toBeCloseTo(value, 9); });
  it('takes no letter where it is not clear which', () => {
    for (const text of ['integral(a t, 0, 1)', 'integral(x t, 0, 1)', 'integral(a x, 0, 1)', 'integral(u^2, 0, u)']) expect(last(text)).toBe('unknownName');
  });
  it('is the letter that is drawn', () => {
    const drawn = (text: string) => { const names = rowNames(text); const { row } = read(text, names); return [letterOf(row[0] as Box, names), print(row, names).text.replace(/ /g, '')]; };
    expect(drawn('integral(cos(t^2), 0, x)')).toEqual(['t', 'integral(cos(t^2),0,x,t)']);
    expect(drawn('integral(x^2, 0, 1)')).toEqual(['x', 'integral(x^2,0,1)']);
    expect(drawn('integral(a t, 0, 1)')[0]).toBe('');
    expect(drawn('integral(a t, 0, 1, a)')[0]).toBe('a');
    expect(drawn('integral(3, 0, 1)')[0]).toBe('x');
  });
});

describe('primes (M9)', () => {
  it.each<[string[], number]>([
    [['f(x) = x^3 - 3x', "f'(2)"], 9], [['f(x) = x^3 - 3x', "f''(2)"], 12], [['f(x) = x^3 - 3x', "f'(1)"], 0], [['f(t) = t^2', "1/f'(2)"], 0.25], [['f(x) = x^2', "g(x) = 2f'(x)", 'g(3)'], 12],
    [['f_1(x) = x^2', "f_1'(3)"], 6], [['f(x) = x^2', "f'(1+1)^2"], 16], [['f(x) = x^2', 'g(x) = derivative(f(x))', 'g(3)'], 6]
  ])('%j is %d', (rows, value) => { expect(last(...rows)).toBeCloseTo(value, 8); });
  it('are only for a function of the rows', () => {
    expect(last("f'(2)")).toBe('unknownName');
    expect(last("sin'(0)")).toBe('syntax');
    expect(last('f(x) = x^2', "f'")).toBe('syntax');
    expect(last("x'")).toBe('syntax');
    // A place with no slope has none.
    expect(last('f(x) = abs(x)', "f'(0)")).toBe('notConverged');
  });
});

describe('percent and thousands (S3)', () => {
  it.each([['50%', 0.5], ['20% * 80', 16], ['(5 + 5)%', 0.1], ['80 - 20%', 79.8], ['2^50%', Math.SQRT2], ['1,000/2', 500], ['12,345,678.5', 12345678.5], ['sqrt((1,600))', 40], ['max(1,200)', 200], ['max(1, 1,200)', 200], ['3(1,000 + 1)', 3003]])(
    '%s is %d', (text, value) => { expect(last(text)).toBeCloseTo(value, 9); });
  it.each(['x%', '5%%', '%', '1,00', '1,0000', '1, 000', '1,000,00', '1000,000', '(1,200)'])('%s is no number', text => { expect(last(text)).toBe('syntax'); });
  it('takes the commas out of a text and leaves the others', () => {
    expect(withoutThousands('1,000 + max(1,200) + 2,500')).toBe('1000 + max(1,200) + 2500');
    expect(withoutThousands('(1,200)')).toBe('(1,200)');
  });
});

describe('a list of numbers (S4)', () => {
  it.each([['mean(82, 91, 77, 88, 95)', 86.6], ['median(3, 1, 2)', 2], ['median(4, 1, 3, 2)', 2.5], ['stdev(2, 4, 4, 4, 5, 5, 7, 9)', Math.sqrt(32 / 7)], ['stdevp(2, 4, 4, 4, 5, 5, 7, 9)', 2], ['mean(0.1, 0.2, 0.3)', 0.2], ['stdevp(3)', 0], ['mean(7)', 7],
    ['stdev(1e9 + 1, 1e9 + 2, 1e9 + 3)', 1]])('%s is %d', (text, value) => { expect(last(text)).toBeCloseTo(value, 12); });
  it('has a mean of something, and a spread of two', () => { expect(['mean()', 'median()', 'stdev(3)', 'stdev()'].map(text => last(text))).toEqual(['arity', 'arity', 'arity', 'arity']); });
  it('leaves the names to a row that wants them', () => { expect(last('mean = 86.6', 'mean + 1')).toBeCloseTo(87.6, 12); });
});

describe('sec, csc and cot (N2)', () => {
  it.each<[string, number]>([
    ['sec(pi/3)', 2], ['csc(1)', 1.1883951057781212], ['cot(pi/4)', 1], ['sec(0)', 1], ['csc(-pi/2)', -1], ['sec(1)^2 - tan(1)^2', 1], ['derivative(sec(x), 1)', Math.tan(1) / Math.cos(1)],
    ['integral(sec(x)^2, 0, pi/4)', 1], ['2sec(1)cot(1)', 2 / Math.sin(1)], ['asec(2)', Math.PI / 3], ['acsc(-2)', -Math.PI / 6], ['acot(1)', Math.PI / 4], ['acot(-1)', 3 * Math.PI / 4], ['acot(0)', Math.PI / 2]
  ])('%s is %d', (text, value) => { expect(last(text)).toBeCloseTo(value, 9); });
  it('is 0 where a whole quarter turn makes it so, and nowhere beside it', () => {
    expect(['sin(pi)', 'sin(100pi)', 'cos(pi/2)', 'cos(-3pi/2)', 'tan(pi)', 'cot(pi/2)', 'cot(3pi/2)'].map(text => last(text))).toEqual(Array(7).fill(0));
    expect(['sin(1e-20)', 'sin(3.14159265358979)', 'cos(1.5707963)', 'cot(1.5707963)'].map(text => last(text) === 0)).toEqual([false, false, false, false]);
  });
  it('is exact in degrees, and has no value at a pole in either unit', () => {
    const degrees = (text: string) => { const { result } = evaluateRows([{ id: 'a', text }], 'degrees')[0]!; return isValue(result) ? result.value : (result as { code: string }).code; };
    expect(degrees('sec(60)')).toBeCloseTo(2, 14);
    expect([degrees('csc(90)'), degrees('cot(90)'), degrees('sec(180)')]).toEqual([1, 0, -1]);
    for (const text of ['sec(90)', 'sec(270)', 'csc(0)', 'csc(180)', 'cot(-360)']) expect(degrees(text)).toBe('invalidDomain');
    for (const text of ['sec(pi/2)', 'sec(-3pi/2)', 'csc(0)', 'csc(pi)', 'csc(2pi)', 'cot(0)', 'cot(-pi)', 'asec(0.5)', 'acsc(0)']) expect(last(text)).toBe('invalidDomain');
    expect(last('csc(1e-9)')).toBeCloseTo(1e9, 0);
  });
  it('still lets a row give one of the names a value', () => { expect(last('sec = 30', '2 sec')).toBe(60); });
  it('has a bound on its rounding, so that the graph finds its points', () => {
    for (const text of ['sec(x)-2', 'csc(x)', 'cot(x)', 'asec(x+2)', 'acsc(x+2)']) {
      const fn = compileFunction({ id: 'a', text }, 0, 'radians');
      const bound = fn.ok ? finish(fn.rounding!(0.7, { remaining: 1000 })) : null;
      expect(bound).toBeGreaterThan(0);
      expect(bound).toBeLessThan(1e-13);
    }
  });
});

describe('infinity (K3)', () => {
  it.each<[string, number]>([
    ['integral(1/x^2, 1, infinity)', 1], ['integral(x e^(-x), 0, inf)', 1], ['integral(e^(-x^2), -infinity, infinity)', Math.sqrt(Math.PI)], ['integral(1/(1 + x^2), -infinity, 0)', Math.PI / 2],
    ['integral(1/(1 + x^2), -infinity, infinity)', Math.PI], ['integral(e^(-t), infinity, 0)', -1], ['integral(1/(x^2 - 1), 2, infinity)', Math.log(3) / 2], ['integral(1/(sqrt(x)(1 + x)), 0, infinity)', Math.PI],
    ['integral(e^(-(x - 100)^2/450)/(15sqrt(2pi)), -infinity, infinity)', 1], ['integral(ln(x)/x^2, 1, infinity)', 1],
    // Where a part of it is too large, or has no digits, the whole is next to nothing.
    ['integral(x/e^x, 0, infinity)', 1], ['integral(1/(1 + e^x), 0, infinity)', Math.LN2], ['integral(x^3/(e^x - 1), 0, infinity)', Math.PI ** 4 / 15], ['integral(cos(x) e^(-x), 0, infinity)', 0.5], ['integral(1/(e^x + e^(-x)), -infinity, infinity)', Math.PI / 2]
  ])('%s is %d', (text, value) => { expect(Math.abs(last(text) as number / value - 1)).toBeLessThan(1e-11); });
  it('gives a function of its lower bound', () => { expect(last('g(x) = integral(e^(-t), x, infinity)', 'g(2)')).toBeCloseTo(Math.exp(-2), 11); });
  it.each([
    'integral(1/x, 1, infinity)', 'integral(1/sqrt(x), 1, infinity)', 'integral(sin(x), 0, infinity)', 'integral(cos(x), -infinity, infinity)', 'integral(x, -infinity, infinity)', 'integral(x/(1 + x^2), -infinity, infinity)',
    'integral(1/x^2, 0, infinity)', 'integral(1/x^2, -1, infinity)', 'integral(1/x, 0, infinity)', 'integral(1/x^3, -infinity, infinity)', 'integral(1, 0, infinity)', 'integral(e^x, 0, infinity)', 'integral(1/(x ln(x)), 2, infinity)',
    'integral(1/x^0.999, 1, infinity)', 'integral(ln(x)/x, 1, infinity)', 'integral(sqrt(x^2 + 1) - x, 0, infinity)', 'integral(ln(1 + 1/x), 1, infinity)', 'integral(pi/2 - atan(x), 0, infinity)', 'integral(1/x + 1/x^2, 1, infinity)',
    'integral(e^(-x) + 10^(-9)/(1 + x), 0, infinity)', 'integral(1/(x - 2)^2, 0, infinity)', 'integral(sec(x)^2, 0, infinity)', 'integral(tan(x), 0, infinity)', 'integral(sin(1/x), 1, infinity)', 'integral(e^(-(x - 2000)^2), 0, infinity)',
    'integral(1/x^2, infinity, infinity)', 'infinity', '1/infinity', 'e^(-infinity)', 'atan(infinity)', 'infinity - infinity', 'integral(1/x^2, 1, 2infinity)', 'derivative(x, infinity)', 'sum(1/k^2, k, 1, infinity)', '-inf', 'abs(-infinity)'
  ])('%s has no value', text => { expect(typeof last(text)).toBe('string'); });
  it('does not take a tail for nothing where the numbers end', () => {
    expect(['e^x/e^(x + 1/x^2)', 'e^x e^(-x)', 'sin(x)/x', 'cos(x)/x^2', '1/(x ln(x)^2)'].map(f => last(`integral(${f}, 3, infinity)`))).toEqual(Array(5).fill('notConverged'));
    expect(last('integral(1/(e^x - 1), 0, infinity)')).toBe('notConverged');
  });
  it('is no name for a row', () => { expect([last('inf = 3'), last('a = infinity')]).toEqual(['syntax', 'unknownName']); });
});
