import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll } from './compile';
import { pageTable, TABLE_ROWS, tableForView, tableProblem, tableRows, tableX } from './table';

const rowsFor = (texts: string[], spec: { start: number; step: number }) =>
  finish(tableRows(compileAll(texts.map((text, index) => ({ id: `r${index}`, text })), 'radians'), spec));

describe('table values', () => {
  it('matches independent closed forms for a line, a quadratic, a cubic and sin, row by row', () => {
    const rows = rowsFor(['2x+1', 'f(x)=x^2-3', 'g(x)=x^3-4x', 'h(x)=sin(x)'], { start: -2, step: 0.5 });
    expect(rows).toHaveLength(TABLE_ROWS);
    rows.forEach((row, index) => {
      const x = -2 + index * 0.5; // exact in binary, so this is the independent x
      expect(row.x).toBe(x);
      expect(row.cells[0]).toBe(2 * x + 1);
      expect(row.cells[1]).toBe(x * x - 3);
      expect(row.cells[2]).toBe(x * x * x - 4 * x);
      expect(row.cells[3]).toBeCloseTo(Math.sin(x), 14);
    });
    // A few rows by hand: x = -2 is row 0, x = 0 is row 4, x = 8 is row 20.
    expect(rows[0]!.cells).toEqual([-3, 1, 0, Math.sin(-2)]);
    expect(rows[4]!.cells).toEqual([1, -3, 0, 0]);
    expect(rows[20]!.cells[1]).toBe(61);
  });

  it('computes x from the start and the row number, not by adding, so 0.1 steps do not drift', () => {
    const rows = rowsFor(['x'], { start: 0, step: 0.1 });
    expect(rows.map(row => row.x)).toEqual(Array.from({ length: TABLE_ROWS }, (_, index) => Number((index / 10).toFixed(1))));
    expect(tableX({ start: 0, step: 0.1 }, 3)).toBe(0.3);
  });

  it('shows undefined cells as failures with the evaluator reason, never a number', () => {
    const rows = rowsFor(['1/x', 'sqrt(x)', 'ln(x)'], { start: -1, step: 0.5 });
    // x = 0 is row 2.
    expect(rows[2]!.cells[0]).toMatchObject({ code: 'divisionByZero' });
    expect(rows[2]!.cells[1]).toBe(0);
    expect(rows[2]!.cells[2]).toMatchObject({ code: 'invalidDomain' });
    // x = -1 is row 0: 1/x defined, sqrt and ln are not.
    expect(rows[0]!.cells[0]).toBe(-1);
    expect(rows[0]!.cells[1]).toMatchObject({ code: 'invalidDomain' });
    expect(rows[3]!.cells[0]).toBe(2);
    expect(rows[3]!.cells[2]).toBe(Math.log(0.5));
  });

  it('uses the angle mode of the calculator', () => {
    const fns = compileAll([{ id: 'a', text: 'sin(x)' }], 'degrees');
    const rows = finish(tableRows(fns, { start: 0, step: 30 }));
    expect(rows[1]!.cells[0]).toBeCloseTo(0.5, 15);
    expect(rows[3]!.cells[0]).toBe(1);
  });
});

describe('table spec', () => {
  it('covers the view in steps of 1, 2 or 5 units from a multiple of the step', () => {
    expect(tableForView({ xMin: -10, xMax: 10, yMin: -1, yMax: 1 })).toEqual({ start: -10, step: 1 });
    expect(tableForView({ xMin: -3.3, xMax: 6.2, yMin: 0, yMax: 1 })).toEqual({ start: -3, step: 0.5 });
    expect(tableForView({ xMin: 0, xMax: 1000, yMin: 0, yMax: 1 })).toEqual({ start: 0, step: 50 });
  });

  it('pages by twenty steps, so the last row of a page is the first of the next', () => {
    const spec = { start: 1, step: 0.25 };
    const next = pageTable(spec, 1);
    expect(next.start).toBe(tableX(spec, TABLE_ROWS - 1));
    expect(pageTable(next, -1)).toEqual(spec);
  });

  it('refuses a step of zero or less, a huge start and non-numbers', () => {
    expect(tableProblem({ start: 0, step: 1 })).toBeNull();
    expect(tableProblem({ start: 0, step: 0 })).toBe('step');
    expect(tableProblem({ start: 0, step: -1 })).toBe('step');
    expect(tableProblem({ start: 2e9, step: 1 })).toBe('start');
    expect(tableProblem({ start: Number.NaN, step: 1 })).toBe('notFinite');
  });
});
