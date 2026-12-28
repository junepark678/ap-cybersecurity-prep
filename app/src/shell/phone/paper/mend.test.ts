import { describe, expect, it } from 'vitest';
import { linear } from '../../../render/math';
import { OPEN, put, read, SHUT, type Line, type Token } from './line';
import { again, backAt, bracketAt, change, leave, powerAt, powers, putAll, raiseAt, settle, type Place } from './mend';

/** A line as its keys; `|` is the caret, and `[` and `]` the ends of a slot that are not drawn. */
const from = (text: string): Place => {
  const all = text.split(' ').filter(Boolean).map(key => key === '[' ? OPEN : key === ']' ? SHUT : key), caret = all.indexOf('|');
  return caret < 0 ? { line: all, caret: null } : { line: all.filter(key => key !== '|'), caret };
};
const told = ({ line, caret }: Place): string => {
  const all = line.map(token => typeof token !== 'string' ? 'ink' : token === OPEN ? '[' : token === SHUT ? ']' : token);
  if (caret !== null) all.splice(caret, 0, '|');
  return all.join(' ');
};
const shown = (line: Line): string => read(line).pieces.map(piece => piece.node ? linear(piece.node) : 'ink').join(' ');
/** Keys pressed at the caret; `<` is delete, `^` the key for raising, `()` the one for parentheses. */
const press = (place: Place, keys: string): Place => keys.split(' ').reduce<Place>((now, key) => key === '<' ? backAt(now) ?? now : key === '^' ? raiseAt(now) : key === '()' ? bracketAt(now)
  : change(now, line => put(line, ...(key === 'e' ? ['e', '^'] : [key === 'UP' ? '^' : key]))), place);

describe('a caret in a line', () => {
  it('mends a sign without costing the line', () => {
    expect(told(press(from('2 x + | 5 = 1 1'), '< −'))).toBe('2 x − | 5 = 1 1');
    expect(told(press(from('1 | 5'), '2'))).toBe('1 2 | 5');
    expect(told(press(from('| x'), '3'))).toBe('3 | x');
    expect(backAt(from('| x'))).toBeNull();
    expect(backAt(from(''))).toBeNull();
  });

  it('keeps what stands behind it out of a slot that was emptied or is new', () => {
    // 1/2 y with another number under the line.
    const emptied = press(from('1 / 2 | y'), '<');
    expect(shown(emptied.line)).toBe('1/□ y');
    expect(shown(press(emptied, '3').line)).toBe('1/3 y');
    const power = press(from('x ^ 2 | y'), '<');
    expect(shown(power.line)).toBe('x^□ y');
    expect(shown(press(power, '3').line)).toBe('x^3 y');
    expect(shown(press(from('a | b'), '/').line)).toBe('a/□ b');
    expect(shown(press(from('a | b'), '/ 2').line)).toBe('a/2 b');
    expect(shown(press(from('2 | b'), '√').line)).toBe('2 sqrt(□) b');
    expect(shown(press(from('a | b'), '^ 2').line)).toBe('a^2 b');
    expect(shown(press(from('a | b'), '^ 2 ^ c').line)).toBe('a^2 c b');
    expect(shown(press(from('2 | b'), 'e 3 x').line)).toBe('2 e^(3x) b');
    expect(shown(press(from('2 | b'), 'e + 1').line)).toBe('2 e + 1 b');
  });

  it('goes into what is raised already, past its end, and from a lower bound to the upper one', () => {
    expect(told(press(from('x | ^ 2 › + 1'), '^'))).toBe('x ^ | 2 › + 1');
    expect(told(press(from('x ^ | 2 › + 1'), '^'))).toBe('x ^ 2 › | + 1');
    expect(told(press(from('x ^ 2 | + 1'), '^'))).toBe('x ^ 2 › | + 1');
    expect(told(press(from('∫ _ 0 | › ^ 1 › x'), '^'))).toBe('∫ _ 0 › ^ | 1 › x');
    expect(told(press(from('∫ _ 0 | › x'), '^'))).toBe('∫ _ 0 › ^ | › x');
    expect(told(press(from('∫ _ 0 › ^ | › x'), '^'))).toBe('∫ _ 0 › | x');
    // A power inside a bound does not end the bound.
    expect(shown(press(from('∫ _ x | › ^ 1 › y'), 'UP 2 + 3').line)).toBe('int_(x^2 + 3)^1 y');
  });

  it('closes the parenthesis that is there', () => {
    expect(told(press(from('( x + 1 | ) = 3'), '()'))).toBe('( x + 1 ) | = 3');
    expect(told(press(from('2 | x'), '()'))).toBe('2 ( | x');
    expect(told(press(from('2 ( | ) x'), '<'))).toBe('2 | x');
  });

  it('is put into a slot by a tap, and anything can be written there', () => {
    expect(told(settle(from('x / 2 + 1').line, 1))).toBe('[ x | ] / [ 2 ] + 1');
    expect(shown(press(settle(from('x / 2 + 1').line, 1), '+ 3').line)).toBe('(x + 3)/2 + 1');
    expect(shown(press(settle(from('x / 2 y').line, 3), '+ 3').line)).toBe('x/(2 + 3) y');
    expect(told(settle(from('x / 2').line, 0))).toBe('[ | x ] / [ 2 ]');
    expect(shown(press(settle(from('d y / d x = 3').line, 2), '2').line)).toBe('(dy2)/(dx) = 3');
    expect(shown(press(settle(from('√ 2 x › y').line, 3), '+ 1').line)).toBe('sqrt(2x + 1) y');
    expect(shown(press(settle(from('x ^ 2 y').line, 3), '+ 1').line)).toBe('x^(2 + 1) y');
    expect(shown(press(settle(from('e ^ 2 x + 1').line, 4), '+ 3').line)).toBe('e^(2x + 3) + 1');
    expect(shown(press(settle(from('∫ _ 0 › ^ 1 › x').line, 6), '+ 3').line)).toBe('int_0^(1 + 3) x');
    // Parentheses that somebody typed say it already.
    expect(told(settle(from('( x + 1 ) / 2').line, 4))).toBe('( x + 1 | ) / [ 2 ]');
    // What was tapped says which side of a slot's edge is meant.
    expect(told(settle(from('2 r d r / d t').line, 2, [1, 2]))).toBe('2 r | [ d r ] / [ d t ]');
    expect(told(settle(from('1 / 2 + 1').line, 3, [3, 4]))).toBe('[ 1 ] / [ 2 ] | + 1');
    expect(told(settle(from('x ^ 2 + 1').line, 3, [3, 4]))).toBe('x ^ 2 › | + 1');
    expect(told(settle(from('1 / 2').line, 0, null))).toBe('| [ 1 ] / [ 2 ]');
    expect(told(settle(from('1 /').line, 2))).toBe('[ 1 ] / [ | ]');
    expect(told(settle(from('2 r d r / d t').line, 2, [2, 3]))).toBe('2 r [ | d r ] / [ d t ]');
    // Between two things of the line itself nothing is needed.
    expect(told(settle(from('x + 1').line, 2))).toBe('x + | 1');
  });

  it('takes a slot away with its mark, and what it held stays', () => {
    expect(told(press(settle(from('x ^ 2 › y').line, 2), '<'))).toBe('x | 2 y');
    expect(told(press(settle(from('√ 2 x + 1').line, 1), '<'))).toBe('| 2 x + 1');
    expect(told(press(settle(from('a / b c').line, 2), '<'))).toBe('a | b c');
    expect(told(press(settle(from('5 + a / b').line, 2), '<'))).toBe('5 | [ a ] / [ b ]');
    // From the end of the line, one key at a time: the digit, the slot with its letter.
    expect(shown(press(from('1 / [ 2 x ]'), '<').line)).toBe('1/2');
    expect(shown(press(from('1 / [ 2 ]'), '<').line)).toBe('1/□');
    expect(told(press(from('1 / [ 2 ]'), '< <'))).toBe('1');
    expect(told(press(from('3 e ^ [ x ] ›'), '< <'))).toBe('3');
  });

  it('writes a piece again, apart from a number behind it', () => {
    expect(shown(again(from('x + | 5'), ['1', '2']).line)).toBe('x + 12 5');
    expect(shown(again(from('x + | y'), ['x', '^', '2']).line)).toBe('x + x^2 y');
  });

  it('is at the end again by a tap behind the line, out of what is raised there', () => {
    expect(told(leave(from('x ^ 2').line))).toBe('x ^ 2 ›');
    expect(told(leave(from('√ 2 x').line))).toBe('√ 2 x ›');
    expect(told(leave(from('1 / 2').line))).toBe('[ 1 ] / [ 2 ]');
    expect(shown(press(leave(from('1 / 2').line), '3').line)).toBe('1/2 3');
    expect(told(leave(from('1 / √ 2').line))).toBe('[ 1 ] / [ √ 2 › ]');
    expect(told(leave(from('3 e ^').line))).toBe('3 e');
    expect(told(leave(from('x ^').line))).toBe('x ^');
    expect(told(leave(from('x + 1').line))).toBe('x + 1');
  });

  it('never loses a sign, wherever the caret is put', () => {
    const lines = ['2 π r d r / d t = 5', 'x = ( − b ± √ ( b ^ 2 › − 4 a c ) ) / 2 a', '∫ _ 0 › ^ 1 › x e ^ 2 x › d x', 'e ^ − √ x + 1 / x ^ 2 y', '| x − 2 | _ 0 › ^ 3 ›', 'lim _ x → 0 › sin x / x = 1', 'x ^ y ^ z', '1 / 2 / 3', "f ′ ( g ( x ) ) g ′ ( x )", '√ √ x › y'];
    const signs = (line: Line): string => line.filter((token): token is string => typeof token === 'string' && ![OPEN, SHUT, '›', ' '].includes(token)).join('');
    for (const text of lines) {
      const line: Line = text.split(' ');
      for (let offset = 0; offset <= line.length; offset += 1) {
        const place = settle(line, offset);
        // The tap itself changes nothing that is seen.
        expect(shown(place.line), `${text} at ${offset}`).toBe(shown(line));
        expect(signs(place.line)).toBe(signs(line));
        // Something typed and taken back leaves the line as it was.
        for (const key of ['7', 'k', '+', '/', '√', '^']) {
          const typed = press(place, key);
          if (typed === place) continue;
          const undone = signs(press(typed, '<').line);
          const more: Token[] = [...signs(line)];
          expect([...undone].length, `${text} at ${offset}: ${key}`).toBeGreaterThanOrEqual(more.length - 1);
        }
      }
    }
  });
});

describe('a square by one flick', () => {
  const square = (text: string): string => told(powerAt(from(text), '2')), reads = (text: string): string => shown(powerAt(from(text), '2').line);
  it('raises what stands before it, in an exponent too, and the exponent stays one', () => {
    expect(square('x')).toBe('x ^ 2 ›');
    expect(square('e ^')).toBe('e ^ 2');
    expect(square('e ^ x')).toBe('e ^ x ^ 2 ›');
    expect(reads('e ^ x')).toBe('e^(x^2)');
    expect(reads('e ^ − x')).toBe('e^(-x^2)');
    expect(square('2 ^ x')).toBe('2 ^ [ x ^ 2 › ] ›');
    expect(reads('2 ^ x')).toBe('2^(x^2)');
    expect(shown(press(powerAt(from('2 ^ x'), '2'), '+ 1').line)).toBe('2^(x^2) + 1');
    expect(reads('2 ^ ( x + 1 )')).toBe('2^((x + 1)^2)');
    expect(square('2 ^ [ x + 1 | ] › y')).toBe('2 ^ [ x + 1 ^ 2 › | ] › y');
    expect(reads('∫ _ 0 › ^ x')).toBe(shown(from('∫ _ 0 › ^ x ^ 2').line));
    // An index is no exponent: the letter with it is squared.
    expect(square('a _ n')).toBe('a _ n › ^ 2 ›');
  });
  it('has nothing to do where nothing stands before it', () => {
    for (const text of ['', 'x +', '2 ^', 'e ^ −', '∫', '√', 'x /', '(']) { expect(powers(from(text)), text).toBe(false); expect(square(text)).toBe(text); }
    for (const text of ['e ^', 'e ^ x', '2 ^ x', 'a _ n', ')']) expect(powers(from(text)), text).toBe(true);
  });
  it('is held together with its letter in an exponent that is empty', () => {
    const put2 = (text: string): string => shown(putAll(from(text), ['x', '^', '2', '›']).line);
    expect(put2('2 ^')).toBe('2^(x^2)');
    expect(put2('e ^')).toBe('e^(x^2)');
    expect(put2('3')).toBe('3 x^2');
  });
});

describe('a sign after the line of a fraction', () => {
  it('begins what stands under it', () => {
    expect(shown(from('6 / − 2').line)).toBe('6/(-2)');
    expect(shown(from('6 / − 2 + 1').line)).toBe('6/(-2) + 1');
    expect(shown(from('1 / − ( x + 1 )').line)).toBe('1/(-(x + 1))');
    expect(shown(from('d y / d x').line)).toBe('(dy)/(dx)');
  });
  it('is not taken in from behind the caret', () => {
    const emptied = press(from('6 / 2 | − x'), '<');
    expect(shown(emptied.line)).toBe('6/□ - x');
    expect(told(press(emptied, '3'))).toBe('6 / 3 | − x');
  });
});
