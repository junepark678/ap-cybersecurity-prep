import { describe, expect, it } from 'vitest';
import { evaluateExpression } from '..';
import { applyKey, field, type EditKey, type Field } from './editing';

/** A field written with `|` for the caret, or `[` and `]` around a selection. */
function parse(marked: string): Field {
  const caret = marked.indexOf('|');
  if (caret >= 0) return field(marked.replace('|', ''), caret, caret);
  const start = marked.indexOf('[');
  const end = marked.indexOf(']') - 1;
  return field(marked.replace('[', '').replace(']', ''), start, end);
}
const show = ({ text, start, end }: Field) => start === end ? `${text.slice(0, start)}|${text.slice(start)}` : `${text.slice(0, start)}[${text.slice(start, end)}]${text.slice(end)}`;
const press = (marked: string, ...keys: EditKey[]) => show(keys.reduce(applyKey, parse(marked)));
const insert = (text: string): EditKey => ({ kind: 'insert', text });
const call = (name: string, args: 1 | 2 = 1): EditKey => ({ kind: 'call', name, arguments: args });

describe('keypad editing at the caret (ADR 0004 section 1)', () => {
  it('inserts at the caret and replaces a selection, leaving a caret after the insert', () => {
    expect(press('1|3', insert('2'))).toBe('12|3');
    expect(press('1[+]3', insert('*'))).toBe('1*|3');
    expect(press('|', insert('('), insert('2'), insert(')'))).toBe('(2)|');
  });

  it('puts the caret inside an empty call, and wraps a selection in one', () => {
    expect(press('2+|', call('sin'))).toBe('2+sin(|)');
    expect(press('[30]+1', call('sin'))).toBe('sin(30)|+1');
    expect(press('|', call('min', 2))).toBe('min(|,)');
    expect(press('[8]', call('nthroot', 2))).toBe('nthroot(8,|)');
  });

  it('keeps names apart so a key never merges into a longer name', () => {
    expect(press('x|', insert('pi'))).toBe('x pi|');
    expect(press('x|', call('sin'))).toBe('x sin(|)');
    expect(press('|2', insert('pi'))).toBe('pi| 2');
    expect(press('pi|', insert('2'))).toBe('pi 2|');
    expect(press('2|', insert('pi'))).toBe('2pi|');
    expect(press('2|', insert('e'), insert('3'))).toBe('2 e 3|');
  });

  it('keeps the constant e apart from a number, so a sign key never turns it into an exponent', () => {
    // The keys 2, e, + and 3 (and with minus): two times e, then the sign, never the number 2e+3 or 2e-3.
    expect(press('|', insert('2'), insert('e'), insert('+'), insert('3'))).toBe('2 e+3|');
    expect(press('|', insert('2'), insert('e'), insert('-'), insert('3'))).toBe('2 e-3|');
    expect(press('2.5|', insert('e'))).toBe('2.5 e|');
    expect(press('2|3', insert('e'))).toBe('2 e| 3');
    expect(press('2|', call('exp'))).toBe('2 exp(|)');
    expect(press('x|', insert('e'))).toBe('x e|');
    // A typed 2e reads as two times e; a sign key after it keeps that reading.
    expect(press('2e|', insert('+'))).toBe('2e +|');
    expect(press('1.5E|', insert('-'))).toBe('1.5E -|');
    expect(press('x2e|', insert('+'))).toBe('x2e+|');
    // A number key in front of an e starts a number of its own; a digit joining a number keeps that number's exponent.
    expect(press('|e+3', insert('2'))).toBe('2| e+3');
    expect(press('(|e-1)', insert('4'))).toBe('(4| e-1)');
    expect(press('1|e5', insert('2'))).toBe('12|e5');
  });

  it('joins digits typed one by one, but keeps the 10^ key apart from a number before it', () => {
    expect(press('1|', insert('2'))).toBe('12|');
    expect(press('2|', insert('10^'), insert('3'))).toBe('2 10^3|');
    expect(press('(|', insert('10^'))).toBe('(10^|');
  });

  it('produces text the evaluator reads as the keys meant', () => {
    const value = (marked: string, ...keys: EditKey[]) => evaluateExpression(keys.reduce(applyKey, parse(marked)).text);
    expect(value('2|', insert('10^'), insert('3'))).toEqual({ value: 2000 });
    expect(value('2|', insert('e'), insert('3'))).toEqual({ value: 2 * Math.E * 3 });
    expect(value('|', call('nthroot', 2), insert('8'), { kind: 'right' }, insert('3'))).toEqual({ value: 2 });
  });

  it('reads the keys 2, e, a sign and 3 as two times e and the sign, while typed scientific notation stays a number', () => {
    const value = (marked: string, ...keys: EditKey[]) => evaluateExpression(keys.reduce(applyKey, parse(marked)).text);
    expect(value('|', insert('2'), insert('e'), insert('+'), insert('3'))).toEqual({ value: 2 * Math.E + 3 });
    expect(value('|', insert('2'), insert('e'), insert('-'), insert('3'))).toEqual({ value: 2 * Math.E - 3 });
    // The evaluator's grammar, for text typed on the keyboard: 2e alone is a product, 2e+3 and 2e-3 are numbers.
    expect(evaluateExpression('2e')).toEqual({ value: 2 * Math.E });
    expect(evaluateExpression('2e+3')).toEqual({ value: 2000 });
    expect(evaluateExpression('2e-3')).toEqual({ value: 0.002 });
    // Typed 2e, then keys: the product shown before the key stays a product.
    expect(value('2e|', insert('+'), insert('3'))).toEqual({ value: 2 * Math.E + 3 });
    expect(value('2e|', insert('-'), insert('3'))).toEqual({ value: 2 * Math.E - 3 });
    expect(value('|e+3', insert('2'))).toEqual({ value: 2 * Math.E + 3 });
    expect(value('1|e3', insert('2'))).toEqual({ value: 12000 });
  });

  it('moves the caret, or collapses a selection to its edge', () => {
    expect(press('ab|c', { kind: 'left' })).toBe('a|bc');
    expect(press('|abc', { kind: 'left' })).toBe('|abc');
    expect(press('ab|c', { kind: 'right' })).toBe('abc|');
    expect(press('abc|', { kind: 'right' })).toBe('abc|');
    expect(press('a[bc]', { kind: 'left' })).toBe('a|bc');
    expect(press('[ab]c', { kind: 'right' })).toBe('ab|c');
  });

  it('deletes back one character, or the selection', () => {
    expect(press('12|3', { kind: 'backspace' })).toBe('1|3');
    expect(press('|123', { kind: 'backspace' })).toBe('|123');
    expect(press('1[23]', { kind: 'backspace' })).toBe('1|');
  });

  it('clamps a stale or missing selection into the text', () => {
    expect(field('abc', null, undefined)).toEqual({ text: 'abc', start: 3, end: 3 });
    expect(field('abc', 9, -2)).toEqual({ text: 'abc', start: 0, end: 3 });
  });
});
