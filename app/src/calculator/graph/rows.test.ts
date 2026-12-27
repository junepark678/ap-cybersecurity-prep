import { describe, expect, it } from 'vitest';
import { compileRows, drawnRows } from './rows';
import type { GraphRow } from './types';

const row = (id: string, text: string, visible = true): GraphRow => ({ kind: 'expression', id, text, colour: 0, visible });

describe('the rows that the graph draws', () => {
  it('are functions of x, relations, pieces, polar and parametric rows and sequences', () => {
    const rows = [
      row('a', 'x^2-3'), row('b', 'x^2+y^2=36'), row('c', 'y<2x+1'), row('d', '{x < 1: x, x >= 1: 3}'),
      row('e', 'r = 4 + 3cos(3theta)'), row('f', '(6cos(t), 3sin(t))'), row('g', 'seq(8/n, n, 1, 10)'), row('h', 'a x + b'), row('i', 'a = 1'), row('j', 'b = -2')
    ];
    expect([...drawnRows(rows, 'radians')]).toEqual(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']);
  });

  it('are not empty rows or rows with a mistake; a plain number is the line at its height', () => {
    expect([...drawnRows([row('a', ''), row('b', '3+'), row('c', '2+3'), row('d', 'x^2 +')], 'radians')]).toEqual(['c']);
    expect(drawnRows([], 'degrees').size).toBe(0);
  });

  it('keep the order of the rows', () => {
    const compiled = compileRows([row('z', 'x'), row('m', '3+'), row('a', 'sin(x)')], 'radians');
    expect(compiled.map(fn => fn.id)).toEqual(['z', 'm', 'a']);
    expect(compiled.map(fn => fn.ok)).toEqual([true, false, true]);
  });
});
