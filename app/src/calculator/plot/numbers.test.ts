import { describe, expect, it } from 'vitest';
import { digitsFor, formatAt, formatColumn, formatNumber, tidyFine } from './numbers';
import { ticksFor, tickLabel } from './ticks';

describe('digits that follow the zoom (deep views)', () => {
  it('keeps at least six digits and at most fifteen', () => {
    expect(digitsFor(1.5, 0.01)).toBe(6);
    expect(digitsFor(0, 1e-9)).toBe(6);
    expect(digitsFor(1e12, 1e-12)).toBe(15);
    expect(digitsFor(Number.NaN, 1)).toBe(6);
    expect(digitsFor(5, 0)).toBe(6);
  });

  it('prints x from 1000 to 1000.001 with every tick different and exact', () => {
    const { step, values } = ticksFor(1000, 1000.001, 8);
    expect(step).toBe(0.0002);
    const labels = values.map(value => tickLabel(value, step));
    expect(labels).toEqual(['1000', '1000.0002', '1000.0004', '1000.0006', '1000.0008', '1000.001']);
    expect(new Set(labels).size).toBe(labels.length);
    for (const [index, label] of labels.entries()) expect(Number(label)).toBeCloseTo(1000 + index * 0.0002, 9);
  });

  it('prints ticks of an ordinary view as before, without extra digits', () => {
    const { step, values } = ticksFor(-10, 10, 8);
    expect(values.map(value => tickLabel(value, step))).toEqual(['-10', '-5', '0', '5', '10']);
    const fine = ticksFor(0, 1, 5);
    expect(fine.values.map(value => tickLabel(value, fine.step))).toEqual(['0', '0.2', '0.4', '0.6', '0.8', '1']);
    expect(tickLabel(0.1 + 0.2, 0.1)).toBe('0.3');
  });

  it('keeps ticks of a view far from zero apart in exponent form too: 1e6 + 0.0005', () => {
    const { step, values } = ticksFor(1_000_000, 1_000_000.002, 4);
    const labels = values.map(value => tickLabel(value, step));
    expect(new Set(labels).size).toBe(labels.length);
    expect(labels.every(label => Number(label) >= 1_000_000 && Number(label) <= 1_000_000.002)).toBe(true);
  });

  it('prints an x with the digits its step calls for, never fewer', () => {
    expect(formatAt(1000.0001, 0.0001)).toBe('1000.0001');
    expect(formatAt(1000.0001, 1)).toBe('1000'); // six digits are the least
    expect(formatAt(1e8 + 1e-5, 1e-5)).toBe('100000000.00001');
    expect(formatAt(0.1 + 0.2, 0.1)).toBe('0.3');
    expect(formatNumber(1000.0005, 8)).toBe('1000.0005');
  });

  it('prints a column of values with the fewest digits that keep neighbours that differ different', () => {
    const squares = Array.from({ length: 5 }, (_, index) => (1000 + index * 0.0001) ** 2);
    expect(formatColumn(squares).map(Number)).toEqual(squares.map(value => Number(value.toPrecision(10))).map(value => value));
    expect(new Set(formatColumn(squares)).size).toBe(5);
    expect(formatColumn([1, 2, 3])).toEqual(['1', '2', '3']);
    expect(formatColumn([4, 4, 4])).toEqual(['4', '4', '4']); // equal stays equal: no digits are invented
    expect(formatColumn([undefined, 1.25])).toEqual(['', '1.25']);
  });

  it('rounds to fifteen digits and not twelve, so a table at 1e8 keeps its steps', () => {
    expect(tidyFine(1e8 + 1e-5)).toBe(1e8 + 1e-5);
    expect(tidyFine(0.1 * 3)).toBe(0.3);
  });
});
