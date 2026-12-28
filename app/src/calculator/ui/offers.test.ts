import { describe, expect, it } from 'vitest';
import { RowEngine } from '../engine';
import { evaluateRows } from '../index';
import { finish } from '../scheduler';
import { isValue, type Failure } from '../types';
import { readRows } from './reading';
import { readSheet } from './sheet';
import { freshState } from './state';
import { problemWords } from './words';

const EMPTY = freshState(['graphing']);
const results = (...texts: string[]) => evaluateRows(texts.map((text, index) => ({ id: `r${index}`, text }))).map(row => row.result);

describe('letters before a parenthesis that are no name (N2)', () => {
  const chips = (text: string, ...rows: string[]) => {
    const { offers } = readRows({ ...EMPTY, expressions: [text, ...rows].map((row, index) => ({ id: `r${index}`, text: row, visible: true })) }, readSheet(EMPTY), 'radians', true);
    return (offers.get('r0') ?? []).map(({ name }) => name);
  };
  it('offers none of them a value', () => {
    for (const text of ['sgn(2)', 'y = ceil(x)', '2round(2.5)', 'f(x) = gcd(x)', 'a + csch(1)', 'coth(1)', 'sig(2)']) expect(chips(text).filter(name => name !== 'a')).toEqual([]);
    expect(chips('a + sgn(2)')).toEqual(['a']);
  });
  it('gives no value, and says the whole name', () => {
    const text = '2sgn(3)';
    const [result] = results(text, 's = 1');
    expect(result).toMatchObject({ code: 'unknownName', span: { start: 1, end: 4 } });
    expect(problemWords(result as Failure, text, 'expression')).toContain('sgn');
  });
  it('leaves a product a product', () => {
    expect(chips('y = ax(x - 1)')).toEqual(['a']);
    expect(chips('a(x + 1)')).toEqual(['a']);
    expect(chips('a b(x + 1)')).toEqual(['a', 'b']);
    expect(chips('rt sin(1)')).toEqual(['r', 't']);
    expect(chips('rtsin(1)')).toEqual(['r', 't']);
    expect(chips('sg(2)')).toEqual([]);
    expect(chips('ag(2)', 'g(x) = x')).toEqual(['a']);
    expect(chips('ab + c(1)')).toEqual(['a', 'b', 'c']);
    expect(chips('integral(rt(1 - t), 0, 1, t)')).toEqual(['r']);
    expect(results('a = 2', 'b = 3', 'ab(1 + 1)').filter(isValue).pop()).toEqual({ value: 12 });
    expect(chips('sgn(2)', 's = 1', 'g = 2')).toEqual(['n']);
  });
  it('is computed again when the letters get their values one by one', () => {
    const engine = new RowEngine();
    const run = (...texts: string[]) => { const job = engine.plan(texts.map((text, index) => ({ id: `r${index}`, text }))); const outputs = finish(job.run()); job.commit(); return outputs[0]!.result; };
    expect(run('sk(2)', '')).toMatchObject({ span: { start: 0, end: 2 } });
    expect(run('sk(2)', 's = 1')).toMatchObject({ span: { start: 1, end: 2 } });
    expect(run('sk(2)', 's = 1', 'k = 3')).toMatchObject({ value: 6 });
  });
  it('has none for infinity', () => {
    expect(chips('integral(1/x^2, 1, infinity) + inf')).toEqual([]);
    expect(problemWords(results('1 + inf')[0] as Failure, '1 + inf', 'expression')).toContain('inf');
  });
});

it('says of a name that two rows define that it is there twice', () => {
  for (const [text, kind] of [["f'(3)", 'expression'], ["y=f'(x)", 'relation']] as const) {
    expect(problemWords(results(text, 'f(x)=x^2', 'f(x)=x^3')[0] as Failure, text, kind)).toBe('f is there twice');
  }
});
