import { describe, expect, it } from 'vitest';
import { parseTex } from '../../../content/math';
import { linear } from '../../../render/math';
import { givens, lastFormula, written } from './given';
import { back, bracket, drawn, put, raise, raising, read, repeat, same, type Line } from './line';

/** A line as its keys, one character each unless parted by spaces in brackets. */
const keys = (text: string): string[] => text.split(' ').filter(Boolean);
/** How a line reads, piece by piece. */
const shown = (line: Line): string => read(line).pieces.map(piece => piece.node ? linear(piece.node) : 'ink').join(' ');
const tex = (source: string): string[] | null => { const parsed = parseTex(source); return parsed.ok ? written(parsed.node) : null; };

describe('a line of the paper', () => {
  it('reads what is typed as it is written by hand', () => {
    expect(shown(keys('x ^ 2 − 6 x + 7 = 0'))).toBe('x^2 - 6 x + 7 = 0');
    expect(shown(keys('( x − 3 ) ^ 2 = 2'))).toBe('(x - 3)^2 = 2');
    expect(shown(keys('x = 3 ± √ 2'))).toBe('x = 3 +- sqrt(2)');
    expect(shown(keys('1 2 . 5 / 4'))).toBe('12.5/4');
  });

  it('sets what stands before a slash over what follows it', () => {
    expect(shown(keys('( x + 1 ) / ( x − 2 )'))).toBe('(x + 1)/(x - 2)');
    expect(shown(keys('2 x / 3 + 1'))).toBe('(2x)/3 + 1');
    expect(shown(keys('1 /'))).toBe('1/□');
    expect(shown(keys('/'))).toBe('□/□');
    expect(shown(keys('y = 1 / 2 x'))).toBe('y = 1/2 x');
  });

  it('raises one thing after a base, and everything up to the next sign after e', () => {
    expect(shown(keys('x ^ 2 y'))).toBe('x^2 y');
    expect(shown(keys('x ^ − 1 + 2'))).toBe('x^(-1) + 2');
    expect(shown(keys('e ^ 2 x + 1'))).toBe('e^(2x) + 1');
    expect(shown(keys('e ^ 2 x › x'))).toBe('e^(2x) x');
    expect(shown(keys('x ^ ( n + 1 )'))).toBe('x^(n + 1)');
    expect(shown(keys('e ^ 2 x d x'))).toBe('e^(2x) d x');
  });

  it('gives an integral, a sum, a limit and a bar their bounds', () => {
    expect(shown(keys('∫ _ 0 › ^ π / 2 › sin x d x'))).toBe('int_0^(pi/2) sin x d x');
    expect(shown(keys('lim _ x → 0 › sin x / x'))).toBe('lim_(x -> 0) (sin x)/x');
    expect(shown(keys('x ^ 2 | _ 0 › ^ 1 ›'))).toBe('x^2 |_0^1');
    expect(shown(keys('∑ _ n = 1 › ^ ∞ › 1 / n ^ 2'))).toBe('sum_(n = 1)^inf 1/(n^2)');
  });

  it('marks a derivative, and keeps a sign with nothing before it close', () => {
    expect(shown(keys('f ′ ( x ) = − 2 x'))).toBe("f' (x) = - 2 x");
    expect(shown(keys('f ′ ′ ( 2 )'))).toBe("f'' (2)");
  });

  it('is never wrong: what is unfinished stays as it stands', () => {
    expect(shown(keys('( x +'))).toBe('(x +');
    expect(shown(keys('x ^'))).toBe('x^□');
    expect(shown(keys('√'))).toBe('sqrt(□)');
    expect(shown(keys(') + ='))).toBe(') + =');
    expect(shown(keys('^ 2'))).toBe('□^2');
    expect(shown([])).toBe('');
  });

  it('says where the end of the line is', () => {
    expect(read(keys('x ^ 2')).inside.map(({ way, empty }) => [way, empty])).toEqual([['raised', false]]);
    expect(read(keys('x ^ 2 +')).inside).toEqual([]);
    expect(read(keys('∫ _')).inside.map(({ way, empty, bound, more }) => [way, empty, bound, more])).toEqual([['lowered', true, true, true]]);
    expect(read(keys('lim _ x ^ 2')).inside.map(({ way }) => way)).toEqual(['raised', 'lowered']);
  });

  it('holds ink between what is typed', () => {
    const ink = { ink: [[0, 0, 4, -8]] };
    expect(shown([...keys('x ='), ink, ...keys('+ 1')])).toBe('x = ink + 1');
    expect(read([...keys('2'), ink, ...keys('/ 3')]).pieces.map(piece => piece.to - piece.from)).toEqual([1, 1, 2]);
  });
});

describe('the keys', () => {
  it('raise, give bounds and leave with one key', () => {
    let line: Line = keys('x');
    expect(raising(line)).toBe('raise');
    line = put(raise(line), '2');
    expect(raising(line)).toBe('leave');
    expect(shown(put(raise(line), '3'))).toBe('x^2 3');
    line = keys('∫');
    expect(raising(line)).toBe('bounds');
    line = put(raise(put(raise(line), '0')), '1');
    expect(line).toEqual(keys('∫ _ 0 › ^ 1'));
    expect(shown(put(raise(line), 'x'))).toBe('int_0^1 x');
    // An upper bound that is left empty goes.
    expect(raise(raise(put(raise(keys('∑')), 'n')))).toEqual(keys('∑ _ n ›'));
    // What was opened up there is closed with it.
    expect(raise(keys('x ^ ( n + 1'))).toEqual(keys('x ^ ( n + 1 ) ›'));
    expect(raising(keys('x +'))).toBe('none');
    expect(raising([])).toBe('none');
  });

  it('open and close a parenthesis with one key', () => {
    expect(bracket(keys('2'))).toEqual(keys('2 ('));
    expect(bracket(keys('2 ( x + 1'))).toEqual(keys('2 ( x + 1 )'));
    expect(bracket(keys('2 ( x +'))).toEqual(keys('2 ( x + ('));
  });

  it('open a parenthesis after the name of a function, inside another one too', () => {
    let line: Line = keys('f ′');
    for (const key of ['(', 'g', '(', 'x', '(', '(']) line = key === '(' ? bracket(line) : [...line, key];
    expect(line).toEqual(keys('f ′ ( g ( x ) )'));
    expect(bracket(keys('( g ′'))).toEqual(keys('( g ′ ('));
    expect(bracket(keys('2 ( ln'))).toEqual(keys('2 ( ln ('));
    expect(bracket(keys('( x'))).toEqual(keys('( x )'));
  });

  it('draws parentheses a letter high around what is a letter high, and tall ones around a fraction', () => {
    const drawing = (text: string) => JSON.stringify(drawn(read(keys(text)).pieces[0].node!));
    expect(drawing('( x − 2 )')).toBe(JSON.stringify({ t: 'row', items: [{ t: 'mo', text: '(', role: 'fence' }, { t: 'mi', text: 'x' }, { t: 'mo', text: '−', role: 'bin' }, { t: 'mn', text: '2' }, { t: 'mo', text: ')', role: 'fence' }] }));
    expect(drawing('( x ^ 2 › )')).not.toContain('fenced');
    expect(drawing('( 1 − 3 / 4 )')).toContain('"t":"fenced"');
    expect(drawing('( x')).not.toContain('fenced');
  });

  it('take back one key at a time', () => {
    expect(back(keys('x ^ 2 ›'))).toEqual(keys('x ^'));
    expect(back(keys('e ^'))).toEqual([]);
    expect(back(keys('1 2'))).toEqual(keys('1'));
    expect(back([])).toBeNull();
    expect(back([{ ink: [[0, 0], [1, 1]] }])).toEqual([{ ink: [[0, 0]] }]);
    expect(back([...keys('x'), { ink: [[0, 0]] }])).toEqual(keys('x'));
  });

  it('repeat a piece closed, and apart from a number or a fraction', () => {
    expect(shown(put(repeat(keys('2'), keys('x ^ 2')), '3'))).toBe('2 x^2 3');
    expect(shown(repeat(keys('1 2'), keys('3')))).toBe('12 3');
    expect(shown(repeat(keys('x'), keys('1 / y')))).toBe('x 1/y');
    expect(shown(repeat(keys('x +'), keys('1 / y')))).toBe('x + 1/y');
  });

  it('copy the rest of the line above', () => {
    const above = keys('x ^ 2 › − 6 x = − 7');
    expect(same(above, [])).toEqual(above);
    expect(same(above, keys('( x − 3 ) ^ 2 ›'))).toEqual(keys('( x − 3 ) ^ 2 › = − 7'));
    expect(same(above, keys('x ='))).toEqual(keys('x = − 7'));
    expect(same(keys('3 x'), keys('y'))).toEqual(keys('y'));
  });
});

describe('what the question gives', () => {
  it('writes its formulas as the keys would', () => {
    for (const [source, reads] of [
      ['x^{2} - 6x + 7 = 0', 'x^2 - 6 x + 7 = 0'],
      ['\\frac{x + 1}{x - 2}', '(x + 1)/(x - 2)'],
      ['2\\frac{1}{x}', '2 1/x'],
      ['\\int_{0}^{1} x e^{2x} \\, dx', 'int_0^1 x e^(2x) d x'],
      ['\\lim_{x \\to -\\infty} \\frac{9x + 4}{\\sqrt{25x^{2} + 11}}', 'lim_(x -> -inf) (9x + 4)/sqrt(25x^2 + 11)'],
      ["h'(2) = f'(g(2))g'(2)", "h' (2) = f' (g(2)) g' (2)"],
      ['\\sum_{n=1}^{\\infty} \\frac{1}{n^{2}}', 'sum_(n = 1)^inf 1/(n^2)'],
      ['\\left. x^{2} \\right|_{0}^{3}', 'x^2 |_0^3'],
      ['\\sin^{2} \\theta + \\cos^{2} \\theta = 1', 'sin^2 theta + cos^2 theta = 1'],
      ['a_{n+1} = 3a_{n}', 'a_(n + 1) = 3 a_n'],
      ['|x - 2| \\le 5', '|x - 2| <= 5'],
    ] as const) {
      const line = tex(source);
      expect(line, source).not.toBeNull();
      expect(shown(line!), source).toBe(reads);
    }
  });

  it('leaves what the keys cannot write', () => {
    expect(tex('\\begin{cases} 1 & x < 2 \\\\ 0 & x \\ge 2 \\end{cases}')).toBeNull();
    expect(tex('\\sqrt[3]{x}')).toBeNull();
  });

  it('is the formulas of the question, each once, then its letters that no key writes, or its words with their numbers', () => {
    const formulas = givens([{ type: 'paragraph', text: 'If \\(h(x) = f(g(x))\\), what is \\(h\'(2)\\)? Here \\(h(x) = f(g(x))\\).' }, { type: 'math-display', tex: 'y = 2' }]);
    expect(formulas.map(part => part.kind === 'formula' && part.line ? shown(part.line) : '')).toEqual(['h (x) = f (g(x))', "h' (2)", 'y = 2', 'h', 'f', 'g', "'", 'y']);
    expect(lastFormula(formulas)).toEqual(keys('y = 2'));
    // A letter that is a formula of the question already is there once, and x is on its key.
    expect(givens([{ type: 'paragraph', text: 'If \\(6t + 1 = 19\\), what is \\(t\\)? And \\(x\\)?' }]).map(part => part.kind === 'formula' && part.line ? shown(part.line) : '')).toEqual(['6 t + 1 = 19', 't', 'x']);
    const words = givens([{ type: 'paragraph', text: 'A mover charges $45 plus $0.30 a mile. Mia paid $1,072.' }]);
    expect(words.map(part => part.kind === 'number' ? `[${part.line.join('')}]` : part.kind === 'words' ? part.text : '')).toEqual(['A mover charges $', '[45]', ' plus $', '[0.30]', ' a mile. Mia paid $', '[1072]', '.']);
  });
});
