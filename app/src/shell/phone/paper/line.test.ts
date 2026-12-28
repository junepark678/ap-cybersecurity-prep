import { describe, expect, it } from 'vitest';
import { parseTex } from '../../../content/math';
import { linear } from '../../../render/math';
import { givens, lastFormula, written } from './given';
import { letters, ON_KEYS, paperKeys } from './keys';
import { back, bracket, drawn, ended, put, raise, raising, read, repeat, same, DOWN, OUT, UP, type Line } from './line';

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

  it('shows ink wherever it was written: behind an open parenthesis, in a bound, in an exponent', () => {
    const ink = { ink: [[0, 0, 5, 5]] };
    expect(shown(['f', '(', ink, ')', '+', '1'])).toBe('f ( ink ) + 1');
    expect(shown(['(', 'x', ink, ')', UP, '2'])).toBe('(x ink )^2');
    expect(read(['∫', DOWN, ink, OUT, 'x']).pieces.filter(piece => piece.ink)).toHaveLength(1);
    expect(read(['e', UP, '(', ink]).pieces.filter(piece => piece.ink)).toHaveLength(1);
  });

  it('sets what stands before a slash over what follows it', () => {
    expect(shown(keys('( x + 1 ) / ( x − 2 )'))).toBe('(x + 1)/(x - 2)');
    expect(shown(keys('2 x / 3 + 1'))).toBe('(2x)/3 + 1');
    expect(shown(keys('1 /'))).toBe('1/□');
    expect(shown(keys('/'))).toBe('□/□');
    expect(shown(keys('y = 1 / 2 x'))).toBe('y = 1/2 x');
  });

  it('takes d and the letter after it for one piece, over a slash and under it', () => {
    expect(shown(keys('d y / d x'))).toBe('(dy)/(dx)');
    expect(shown(keys('2 π r d r / d t'))).toBe('2 pi r (dr)/(dt)');
    expect(shown(keys('d A / d t = 2 π r d r / d t'))).toBe('(dA)/(dt) = 2 pi r (dr)/(dt)');
    expect(shown(keys('d ^ 2 y / d x ^ 2'))).toBe('(d^2 y)/(dx^2)');
    expect(shown(keys('d ^ 2 › y / d x ^ 2 › = 3'))).toBe('(d^2 y)/(dx^2) = 3');
    expect(shown(keys('d / d x ( x ^ 2 › )'))).toBe('d/(dx) (x^2)');
    expect(shown(keys('5 d / d t'))).toBe('5 d/(dt)');
    // While the bottom is empty and while it begins.
    expect(shown(keys('2 r d r /'))).toBe('2 r (dr)/□');
    expect(shown(keys('2 r d r / d'))).toBe('2 r (dr)/d');
    // Over anything else all of it is the top, and a d that is a letter of its own is one.
    expect(shown(keys('x d x / 2'))).toBe('(xdx)/2');
    expect(shown(keys('r / d t'))).toBe('r/d t');
    expect(shown(keys('d / t'))).toBe('d/t');
    expect(shown(keys('d y / d x / 2'))).toBe('((dy)/(dx))/2');
    // One over the other, as for a curve given by t.
    expect(shown(keys('( d y / d t ) / ( d x / d t )'))).toBe('((dy)/(dt))/((dx)/(dt))');
  });

  it('raises one thing after a base, and everything up to the next sign after e', () => {
    expect(shown(keys('x ^ 2 y'))).toBe('x^2 y');
    expect(shown(keys('x ^ − 1 + 2'))).toBe('x^(-1) + 2');
    expect(shown(keys('e ^ 2 x + 1'))).toBe('e^(2x) + 1');
    expect(shown(keys('e ^ 2 x › x'))).toBe('e^(2x) x');
    expect(shown(keys('x ^ ( n + 1 )'))).toBe('x^(n + 1)');
    expect(shown(keys('e ^ 2 x d x'))).toBe('e^(2x) d x');
    // A function that comes first up there belongs there; one after something is beside the power.
    expect(shown(keys('e ^ sin x'))).toBe('e^(sin x)');
    expect(shown(keys('e ^ − ln x + 1'))).toBe('e^(-ln x) + 1');
    expect(shown(keys('e ^ 2 x sin x'))).toBe('e^(2x) sin x');
  });

  it('takes everything up to the next sign under a root, and one thing where that is in parentheses', () => {
    expect(shown(keys('√ 2 x + 1'))).toBe('sqrt(2x) + 1');
    expect(shown(keys('√ 2 g ( h + 1 ) = 3'))).toBe('sqrt(2g(h + 1)) = 3');
    expect(shown(keys('√ 3 · x'))).toBe('sqrt(3) · x');
    expect(shown(keys('√ ( x + 1 ) x'))).toBe('sqrt(x + 1) x');
    expect(shown(keys('√ 2 / 2'))).toBe('sqrt(2)/2');
    expect(shown(keys('1 / √ 2 x'))).toBe('1/sqrt(2x)');
    expect(shown(keys('√ x d x'))).toBe('sqrt(x) d x');
    expect(shown(keys('√ x e ^ x'))).toBe('sqrt(x) e^x');
    expect(shown(keys('√ x ln x'))).toBe('sqrt(x) ln x');
    expect(shown(keys('√ x ^ 2 y ^ 3'))).toBe('sqrt(x^2 y^3)');
    expect(shown(keys('√ √ x'))).toBe('sqrt(sqrt(x))');
    // Closed by what repeats it or leaves what is around it.
    expect(shown(keys('√ 2 › x'))).toBe('sqrt(2) x');
    expect(shown(put(repeat(keys('3 +'), keys('√ 2 x')), 'y'))).toBe('3 + sqrt(2x) y');
    expect(shown(put(raise(keys('e ^ √ x')), 'y'))).toBe('e^sqrt(x) y');
    expect(shown(put(raise(raise(keys('∫ _ 0 › ^ √ x ^ 2'))), 'y'))).toBe('int_0^sqrt(x^2) y');
    expect(shown(put(raise(keys('e ^ √ 2 ( x')), 'y'))).toBe('e^sqrt(2(x)) y');
    // It is raised as before: under the root.
    expect(raising(keys('√ x'))).toBe('raise');
    expect(raising(keys('√ x ^ 2'))).toBe('leave');
    expect(raising(keys('√'))).toBe('none');
    expect(shown(tex('\\sqrt{2} x')!)).toBe('sqrt(2) x');
    expect(shown(tex('\\frac{1}{\\sqrt{x}} y')!)).toBe('1/sqrt(x) y');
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
    // A minus after ink is a sign with no room after it; a plus is still between two things.
    expect(read([...keys('n'), ink, ...keys('− 6')]).pieces.map(piece => piece.operator)).toEqual([false, false, false, false]);
    expect(read([...keys('n'), ink, ...keys('+ 6')]).pieces.map(piece => piece.operator)).toEqual([false, false, true, false]);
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

  it('leave e plain where the next key cannot begin its exponent, and as quick as before where it can', () => {
    const typed = (text: string): Line => keys(text).reduce<Line>((line, key) => key === 'e' ? put(line, 'e', '^') : key === '^' ? raise(line) : key === '()' ? bracket(line) : put(line, key), []);
    for (const [pressed, reads] of [
      ['e + 1', 'e + 1'], ['x = e = 3', 'x = e = 3'], ['( 2 + e )', '(2 + e)'], ['e / 2', 'e/2'], ['e · x', 'e · x'], ['e → 0', 'e -> 0'],
      ['e , 1', 'e , 1'], ['e ^ − 1', 'e - 1'], ['e e − 1', 'e - 1'], ['e e x', 'e x'], ['e ^ x', 'e x'],
      ['e − x', 'e^(-x)'], ['e − x + 1', 'e^(-x) + 1'], ['e 2', 'e^2'], ['e 2 ^ x', 'e^2 x'], ['e () x + 1 ()', 'e^(x + 1)'], ['e ^ ^ 2', 'e^2'], ['e − ^ 1', 'e - 1'], ['e − e 2', 'e - e^2'],
    ] as const) expect(shown(typed(pressed)), pressed).toBe(reads);
    expect(raising(keys('e ^'))).toBe('leave');
    // The key takes back what it wrote: the letter alone, then nothing.
    expect(back(typed('e e'))).toEqual([]);
    expect(ended(keys('x = e ^'))).toEqual(keys('x = e'));
    expect(ended(keys('x ^ 2'))).toEqual(keys('x ^ 2'));
  });

  it('open and close a parenthesis with one key', () => {
    expect(bracket(keys('2'))).toEqual(keys('2 ('));
    expect(bracket(keys('2 ( x + 1'))).toEqual(keys('2 ( x + 1 )'));
    expect(bracket(keys('2 ( x +'))).toEqual(keys('2 ( x + ('));
    // After a root, a fraction's line and a raised place too: they wait for what stands there.
    expect(bracket(keys('( 4 ± √'))).toEqual(keys('( 4 ± √ ('));
    expect(bracket(keys('( 1 /'))).toEqual(keys('( 1 / ('));
    expect(bracket(keys('( x ^'))).toEqual(keys('( x ^ ('));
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
    // A fraction under a slash or a root, or raised, stays whole.
    expect(shown(repeat(keys('d y / d t /'), keys('d x / d t')))).toBe('((dy)/(dt))/((dx)/(dt))');
    expect(shown(repeat(keys('√'), keys('1 / y')))).toBe('sqrt(1/y)');
    expect(shown(repeat(keys('x ^'), keys('1 / 2')))).toBe('x^(1/2)');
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

  it('begins with the letters that have no key, then the numbers of two digits and more, then the formulas, each once; without a formula, the numbers and then the words with their numbers', () => {
    const line = (parts: ReturnType<typeof givens>): string[] => parts.map(part => part.kind === 'number' ? `[${part.line.join('')}]` : part.kind === 'formula' && part.line ? shown(part.line) : part.kind === 'words' ? part.text : '');
    const stem = [{ type: 'paragraph', text: 'If \\(h(x) = f(g(x))\\), what is \\(h\'(2)\\)? Here \\(h(x) = f(g(x))\\).' }, { type: 'math-display', tex: 'y = 25' }];
    // Neither program has a key for h, f or g; both write y themselves.
    expect(line(givens(stem, ON_KEYS.bc))).toEqual(['h', 'f', 'g', "'", '[25]', 'h (x) = f (g(x))', "h' (2)", 'y = 25']);
    expect(line(givens(stem, ON_KEYS['sat-math']))).toEqual(line(givens(stem, ON_KEYS.bc)));
    expect(lastFormula(givens(stem, ON_KEYS.bc))).toEqual(keys('y = 2 5'));
    // A letter that is a formula of the question is there once, at the beginning; x is on its key; one digit is a key away.
    expect(line(givens([{ type: 'paragraph', text: 'If \\(6t + 1 = 19\\), what is \\(t\\)? And \\(x\\)? There are 450 of them, and 7.' }], ON_KEYS['sat-math']))).toEqual(['t', '[19]', '[450]', '6 t + 1 = 19']);
    // Calculus writes e itself; SAT Math is given it.
    const growth = [{ type: 'math-display', tex: 'P = 3e^{2t}' }];
    expect(line(givens(growth, ON_KEYS.bc)).slice(0, -1)).toEqual(['P', 't']);
    expect(line(givens(growth, ON_KEYS['sat-math'])).slice(0, -1)).toEqual(['P', 'e', 't']);
    expect(line(givens([{ type: 'paragraph', text: 'A mover charges $45 plus $0.30 a mile. Mia paid $1,072.' }], ON_KEYS['sat-math']))).toEqual(['[45]', '[0.30]', '[1072]', 'A mover charges $', '[45]', ' plus $', '[0.30]', ' a mile. Mia paid $', '[1072]', '.']);
    // One digit is a key away, and a number that is there twice stands first once.
    expect(line(givens([{ type: 'paragraph', text: 'A stack of 3 cups is 14 centimeters tall, and one of 14 more is taller.' }], ON_KEYS['sat-math']))).toEqual(['[14]', 'A stack of ', '[3]', ' cups is ', '[14]', ' centimeters tall, and one of ', '[14]', ' more is taller.']);
  });

  it('gives each program its own three keys and every other key the same place', () => {
    const calculus = paperKeys('bc'), sat = paperKeys('sat-math');
    expect(calculus.map(key => key.id)).toEqual(['x', '7', '8', '9', 'bracket', 'back', 'e', '4', '5', '6', 'minus', 'raise', 'integral', '1', '2', '3', 'plus', 'same', 'ink', '0', 'point', 'over', 'equals', 'enter']);
    expect(sat.map(key => key.id).filter((id, at) => id !== calculus[at].id)).toEqual(['y', 'less']);
    // The point has the prime beside it in Calculus.
    const plain = ({ right, ...key }: (typeof sat)[number]) => key.id === 'point' ? key : { ...key, right };
    expect(sat.filter((_, at) => at % 6 !== 0).map(plain)).toEqual(calculus.filter((_, at) => at % 6 !== 0).map(plain));
    expect([sat, calculus].map(keys => keys.find(key => key.id === 'point')?.right?.act)).toEqual([undefined, { put: ['′'] }]);
    expect(sat.find(key => key.id === 'over')?.down?.face).toBe('%');
    // No letter of a strip is one a key writes, and none is there twice.
    for (const program of ['bc', 'sat-math'] as const) for (const capitals of [false, true]) {
      const strip = letters(program, capitals);
      expect(new Set(strip).size).toBe(strip.length);
      if (!capitals) expect(strip.filter(letter => ON_KEYS[program].has(letter))).toEqual([]);
    }
    expect(letters('bc', false).slice(0, 6)).toEqual(['C', 't', 'v', 'a', 'b', 'c']);
    expect(letters('sat-math', false).slice(0, 12)).toEqual(['a', 'b', 'c', 'd', 'h', 'k', 'm', 'n', 'p', 'r', 't', 'θ']);
  });
});
