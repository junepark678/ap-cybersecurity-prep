import { describe, expect, it } from 'vitest';
import { print } from './field/print';
import { read } from './field/read';
import { rowNames } from './names';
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
