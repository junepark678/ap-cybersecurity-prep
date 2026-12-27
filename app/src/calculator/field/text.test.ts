import { describe, expect, it } from 'vitest';
import type { Comparison, Node, ParsedRow } from '../ast';
import contract from '../calculus-contract-corpus.json';
import corpus from '../corpus.json';
import { parseRow } from '../parser';
import curves from '../plot/curves-corpus.json';
import points from '../plot/points-corpus.json';
import { print } from './print';
import { read } from './read';
import { box, char, chars, word, type Row } from './tree';

const again = (text: string) => print(read(text).row).text;

/** What the engine computes for a row, without where it stands in the text and how a product was written. */
function meaning(text: string): unknown {
  const outcome = parseRow(text);
  if (!outcome.ok) return outcome.failure.code;
  const clean = (value: unknown): unknown => {
    if (Array.isArray(value)) return value.map(clean);
    if (typeof value !== 'object' || value === null) return value;
    return Object.fromEntries(Object.entries(value as Node | ParsedRow | Comparison)
      .filter(([key]) => !/span|implicit|literal/i.test(key)).map(([key, inner]) => [key, clean(inner)]));
  };
  return clean(outcome.row);
}

const texts = [...new Set([
  ...corpus.flatMap(({ input }) => ('expression' in input && input.expression ? [input.expression] : [])),
  ...contract.flatMap(({ expression }) => expression ?? []),
  ...curves.records.flatMap(({ rows, rejects }) => [...(rows ?? []), ...(rejects ?? []).map(({ row }) => row)]),
  ...points.records.flatMap(({ rows }) => rows)
])];

describe('a line of text and its tree', () => {
  it('has the corpora', () => { expect(texts.length).toBeGreaterThan(150); });
  it.each(texts)('keeps what %s means', text => { expect(meaning(again(text))).toEqual(meaning(text)); });
  it.each(texts)('reads its own line of %s the same way', text => { expect(read(again(text)).row).toEqual(read(again(again(text))).row); });

  it.each([
    'a = 1', 'y = a x^2 + b x + c', 'f(x) = x^2', 'x2', 'ab', 'x_1 + x_max', 'log_2(x)', 'a_1 x', '2 e+3', '2e+3', '2e-3x', '1/2 x', '-x/2', 'a/b/c', 'a*b/c',
    '2^3!', '(2^3)!', '3!^2', '(1/2)^3', '(x^2)^3', '-2^2', '2^-1', 'x^-y^2', 'e^(2x)(3)', '2(1/3)', 'sqrt(x)^2/3', 'nthroot(8,3)', '(x+1)(x-1)/(2(x+3))',
    'integral(x^2, 0, 1)/2', 'derivative(x^3, 2) + 1', 'sum(k^2, k, 1, 10)', 'seq(2n + 1, n, 1, 10)', 'max(1, 2, 3)', 'min(sqrt(4), 3)', '{x < 0 : -x, 0 <= x < 2 : x^2, 4}',
    '(cos(t), sin(t)) : 0 <= t <= 2pi', 'r = 1 + cos(theta)', 'theta_1 = 3', 'x pi', '1 < x <= 3', '2 3', 'x 3', '((x))/((2))', 'x^((2))'
  ])('keeps what %s means, by hand', text => { expect(meaning(again(text))).toEqual(meaning(text)); });

  it.each(['1/', '/2', 'x^', '^2', 'sqrt(', '(1+2', '1+2)', '{x<0', '{x<0:1,', 'nthroot(8)', 'integral(x,0)', '1.2.3', '3 $ 4', 'x == 2', 'sin', 'sin x', '1/()', 'x^()', '{', '}', ',', 'é + 1', '2 +', 'f(x, y) = 3'])(
    'drops nothing of %s', text => {
      const kept = again(text);
      const bare = (line: string) => line.replace(/[\s()}]/g, '');
      expect(bare(kept)).toBe(bare(text));
      expect(again(kept)).toBe(kept);
    });

  it('writes what is drawn', () => {
    const line = (row: Row) => print(row).text;
    const half = box('frac', [chars('1'), chars('2')]);
    expect(line([half, box('pow', [chars('3')])])).toBe('(1/2)^3');
    expect(line([char('x'), box('pow', [chars('2')]), char('3')])).toBe('x^2 3');
    expect(line([char('x'), half])).toBe('x*1/2');
    expect(line([word('pi'), box('paren', [chars('x+1')])])).toBe('pi*(x+1)');
    expect(line([char('x'), char(' '), box('paren', [chars('x+1')])])).toBe('x*(x+1)');
    expect(line([char('x'), word('pi'), char('y')])).toBe('x pi y');
    expect(line([word('sin'), box('pow', [chars('2')]), box('paren', [chars('x')])])).toBe('sin(x)^2');
    expect(line([word('sin'), box('pow', [chars('-1')]), box('paren', [chars('x')])])).toBe('asin(x)');
    expect(line([box('frac', [chars('x+1'), chars('2x')])])).toBe('(x+1)/(2x)');
    expect(line([char('≤'), char('2')])).toBe('<=2');
  });

  it('says where everything is', () => {
    const text = '1 + x/(2 y)';
    const { row, spans } = read(text);
    const fraction = row[2]!;
    expect(spans.get(fraction)).toEqual({ start: 4, end: 11 });
    const printed = print(row);
    expect(printed.text).toBe('1+x/(2y)');
    expect(printed.spans.get(fraction)).toEqual({ start: 2, end: 8 });
  });
});
