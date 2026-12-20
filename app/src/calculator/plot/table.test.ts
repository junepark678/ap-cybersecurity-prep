import { describe, expect, it } from 'vitest';
import { finish } from '../scheduler';
import { compileAll } from './compile';
import { formatAt } from './numbers';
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

  it('accepts a step of a viewport that is a billionth wide, and fits the table to that viewport: x in [0, 1e-9]', () => {
    const fit = tableForView({ xMin: 0, xMax: 1e-9, yMin: 0, yMax: 1 });
    expect(fit.step).toBe(5e-11);
    expect(tableProblem(fit)).toBeNull();
    expect(Array.from({ length: TABLE_ROWS }, (_, index) => tableX(fit, index))[TABLE_ROWS - 1]).toBeCloseTo(1e-9, 20);
  });

  it('refuses a step the doubles at its start cannot tell apart, instead of repeating one x down the table', () => {
    expect(tableProblem({ start: 1e9, step: 1e-9 })).toBe('step');
    expect(tableProblem({ start: 1e8, step: 1e-5 })).toBeNull();
  });
});

describe('a table deep in a view', () => {
  it('keeps every x different and exact for start 1000 and step 0.0001, and prints each of them in full', () => {
    const spec = { start: 1000, step: 0.0001 };
    const xs = Array.from({ length: TABLE_ROWS }, (_, index) => tableX(spec, index));
    expect(new Set(xs).size).toBe(TABLE_ROWS);
    expect(xs[1]).toBe(1000.0001);
    expect(xs[20]).toBe(1000.002);
    const texts = xs.map(x => formatAt(x, spec.step));
    expect(new Set(texts).size).toBe(TABLE_ROWS);
    expect(texts[1]).toBe('1000.0001');
    expect(texts[20]).toBe('1000.002');
  });

  it('keeps every x different for start 1e8 and step 1e-5 (the table that once collapsed), with values that follow them', () => {
    const spec = { start: 1e8, step: 1e-5 };
    const rows = rowsFor(['x'], spec);
    expect(new Set(rows.map(row => row.x)).size).toBe(TABLE_ROWS);
    expect(rows[3]!.x).toBe(100000000.00003);
    expect(rows.map(row => row.cells[0])).toEqual(rows.map(row => row.x));
    expect(new Set(rows.map(row => formatAt(row.x, spec.step))).size).toBe(TABLE_ROWS);
  });

  it('shares one budget of 100,000 steps across the table (ADR 0004 section 2): later cells run out, earlier ones keep their values', () => {
    const chain = (name: string, inner: string, times = 10) => ({ id: name, text: `${name}(x)=${Array(times).fill(`${inner}(`).join('')}x${')'.repeat(times)}`, visible: false });
    // a adds 1, b applies a ten times, c applies b ten times, d applies c twenty times: two thousand calls of a per cell.
    const fns = compileAll([{ id: 'a', text: 'a(x)=x+1', visible: false }, chain('b', 'a'), chain('c', 'b'), chain('d', 'c', 20), { id: 'e', text: 'd(x)' }], 'radians');
    const rows = finish(tableRows(fns, { start: 0, step: 1 }));
    expect(rows[0]!.cells[0]).toBe(2000);
    expect(rows[1]!.cells[0]).toBe(2001);
    const last = rows[TABLE_ROWS - 1]!.cells[0];
    expect(typeof last === 'number' ? 'value' : last.code).toBe('budgetExceeded');
    // Once the steps are gone every later cell fails the same way, and no cell is a wrong number.
    const codes = rows.map(row => (typeof row.cells[0] === 'number' ? 'value' : row.cells[0]!.code));
    expect(codes.indexOf('budgetExceeded')).toBeGreaterThan(5);
    expect(codes.slice(codes.indexOf('budgetExceeded')).every(code => code === 'budgetExceeded')).toBe(true);
    rows.forEach((row, index) => { if (typeof row.cells[0] === 'number') expect(row.cells[0]).toBe(2000 + index); });
  });

});
