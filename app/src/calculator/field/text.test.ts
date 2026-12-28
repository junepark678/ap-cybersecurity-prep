import { describe, expect, it } from 'vitest';
import type { Comparison, Node, ParsedRow } from '../ast';
import contract from '../calculus-contract-corpus.json';
import corpus from '../corpus.json';
import { namesOf, NO_NAMES, rowNames } from '../names';
import { parseRow } from '../parser';
import curves from '../plot/curves-corpus.json';
import points from '../plot/points-corpus.json';
import { print } from './print';
import { read } from './read';
import { typeChar } from './edit';
import { box, char, chars, isBox, letterOf, tokens, word, type Row } from './tree';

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

  it.each(['ans(0.3333333333333333)*3', '2ans(1.5e+20)', 'x ans(-1.5)^2', 'ans(0.1)/ans(0.2)', 'x^ans(-2)', 'log_ans(2)(8)'])('keeps the result of another row in %s', text => {
    expect(meaning(again(text))).toEqual(meaning(text));
    expect(read(again(text)).row).toEqual(read(text).row);
  });
  it.each([
    'a = 1', 'y = a x^2 + b x + c', 'f(x) = x^2', 'x2', 'ab', 'x_1 + x_max', 'log_2(x)', 'a_1 x', '2 e+3', '2e+3', '2e-3x', '1/2 x', '-x/2', 'a/b/c', 'a*b/c',
    '2^3!', '(2^3)!', '3!^2', '(1/2)^3', '(x^2)^3', '-2^2', '2^-1', 'x^-y^2', 'e^(2x)(3)', '2(1/3)', 'sqrt(x)^2/3', 'nthroot(8,3)', '(x+1)(x-1)/(2(x+3))',
    'integral(x^2, 0, 1)/2', 'derivative(x^3, 2) + 1', 'sum(k^2, k, 1, 10)', 'sum(kk^2, kk, 1, 10)', 'seq(2n + 1, n, 1, 10)', 'xy', 'xe^x', '2xsin(x)', 'axsin(x)', 'x(x-3)', 'a(b+c)', '1/a(2)', '1/f(2)', 'x^a(2)', 'x^ab', 'h (2)', 'log_b(x)', 'log_(a+1)(8)^2', 'log_2.5(x)/2', 'x1y', 'max(1, 2, 3)', 'min(sqrt(4), 3)', '{x < 0 : -x, 0 <= x < 2 : x^2, 4}',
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
    expect(line([char('x'), half])).toBe('x (1/2)');
    expect(line([word('pi'), box('paren', [chars('x+1')])])).toBe('pi(x+1)');
    expect(line([char('x'), char(' '), box('paren', [chars('x+1')])])).toBe('x(x+1)');
    expect(line([char('x'), word('pi'), char('y')])).toBe('x pi y');
    expect(line([word('sin'), box('pow', [chars('2')]), box('paren', [chars('x')])])).toBe('sin(x)^2');
    expect(line([word('sin'), box('pow', [chars('-1')]), box('paren', [chars('x')])])).toBe('asin(x)');
    expect(line([box('frac', [chars('x+1'), chars('2x')])])).toBe('(x+1)/(2x)');
    expect(line([char('≤'), char('2')])).toBe('<=2');
  });

  it('keeps a fraction after an operand as it looks', () => {
    const half = box('frac', [chars('1'), chars('2')]);
    const rows: Row[] = [
      [char('x'), half], [char('2'), half, char('y')], [box('paren', [chars('x+1')]), half], [half, half], [char('x'), box('pow', [chars('2')]), half], [word('pi'), half],
      [char('h'), half], [char('x'), box('frac', [[half], chars('3')])], [char('x'), box('paren', [[half]])], [char('x'), char('*'), half], [char('3'), char('!'), half]
    ];
    for (const row of rows) expect(read(print(row).text).row, print(row).text).toEqual(row);
    // After the name of a function the parentheses would be its call.
    expect(print([char('f'), half], namesOf(['f(x) = x'])).text).toBe('f*1/2');
    expect(print([char('x'), box('pow', [chars('f')]), half], namesOf(['f(x) = x'])).text).toBe('x^f*1/2');
  });

  it('takes the names of the rows', () => {
    const names = namesOf(['rate = 3', 'ab = 2', 'g(x) = x^2']);
    const kinds = (text: string, known = names) => tokens(read(text, known).row, known).map(({ from, to }) => to - from);
    expect(kinds('2ratex')).toEqual([1, 4, 1]);
    expect(kinds('ratex', NO_NAMES)).toEqual([1, 1, 1, 1, 1]);
    expect(kinds('ab_1ab')).toEqual([3]);
    expect(print(read('x^rate', names).row, names).text).toBe('x^(rate)');
    expect(print(read('x^rate').row).text).toBe('x^r ate');
    expect(read('1/g(2)', names).row).toHaveLength(1);
    expect(read('1/a(2)', names).row).toHaveLength(2);
    // x and y are never one name, not even at the start of a row.
    expect(kinds('xy = 1', namesOf(['xy = 1']))).toEqual([1, 1, 1, 1]);
    // A row's own name is known to it.
    expect(tokens(read('cd = cd').row, rowNames('cd = cd'))).toHaveLength(3);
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

describe('the letter of an integral or a derivative is the one the engine takes, beside functions called x, y, r and t (#720)', () => {
  const names = namesOf(['x(t) = t^2', 'y(t) = t^3 - 3t', 'r(t) = 1 + t', 't(s) = 2s', 'f(x) = x^2']);
  const without = (name: string) => new Map([...names].filter(([other]) => other !== name));
  const drawn = (row: Row, known: typeof names): string | null => row.flatMap(atom => (isBox(atom) ? [letterOf(atom, known)] : [])).find(letter => letter !== null) ?? null;
  const taken = (text: string, known: typeof names): string => {
    const outcome = parseRow(text, known);
    if (!outcome.ok || outcome.row.kind !== 'expression' || outcome.row.expression.type !== 'call') throw new Error(text);
    return outcome.row.expression.variable ?? 'x';
  };
  it.each([
    ["sqrt(x'(t)^2+y'(t)^2)", 't'], ["x'(t)", 't'], ["y'(t)", 't'], ['x(t)', 't'], ["x''(t)", 't'], ["r'(t)", 't'], ['x(t)y(t)', 't'], ["f(x(t))x'(t)", 't'], ["y(t)x'(t)", 't'],
    ["x'(s)", 's'], ["r(theta)^2/2", 'theta'], ["x'(x)", 'x'], ["f(x)", 'x'], ["f(x)x'(2)", 'x'], ['x(2)', 'x'], ['x(t)+x', 'x'], ["t'(s)", 's'], ["t'(x)", 'x'], ["x(t(s))", 's']
  ])('%s: d%s', (inside, letter) => {
    // `t` is a function in the last ones only: beside it, a t alone has no meaning.
    const known = /t\(s|t'/.test(inside) ? names : without('t');
    for (const text of [`integral(${inside}, 0, 2)`, `derivative(${inside})`]) {
      expect(taken(text, known)).toBe(letter);
      const pasted = read(text, known).row;
      const typed = [...text].reduce((state, c) => typeChar(state, c, known), { row: [], anchor: { path: [], at: 0 }, head: { path: [], at: 0 } } as Parameters<typeof typeChar>[0]).row;
      for (const row of [pasted, typed]) {
        expect(drawn(row, known)).toBe(letter);
        expect(taken(print(row, known).text, known)).toBe(letter);
      }
    }
  });
});
