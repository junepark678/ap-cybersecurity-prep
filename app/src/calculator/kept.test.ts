import { describe, expect, it } from 'vitest';
import { evaluateRows } from './index';
import { keptShown, keptText, keptValue, plainDigits } from './kept';
import { parseRow } from './parser';

const value = (text: string): unknown => evaluateRows([{ id: 'r', text }])[0]!.result;

describe('the result of another row', () => {
  it('is that number with every digit it has', () => {
    expect(value(`${keptText(1 / 3)}*3`)).toEqual({ value: 1 });
    expect(value(`${keptText(Math.SQRT2)}^2`)).toEqual({ value: expect.closeTo(2, 14) });
    expect(value(keptText(1.5e20))).toEqual({ value: 1.5e20 });
    expect(value(`${keptText(2.5e-9)}/2`)).toEqual({ value: 1.25e-9 });
    // Its sign is its own.
    expect(value(`${keptText(-Math.SQRT2)}^2`)).toEqual({ value: expect.closeTo(2, 14) });
    expect(value(`-${keptText(-3)}`)).toEqual({ value: 3 });
  });
  it('multiplies what stands beside it, and is no name and no call', () => {
    expect(value(`2${keptText(0.25)}`)).toEqual({ value: 0.5 });
    expect(value(`${keptText(0.25)}(1+1)`)).toEqual({ value: 0.5 });
    expect(evaluateRows([{ id: 'a', text: 'x_1 = 4' }, { id: 'b', text: `x_1 ${keptText(0.25)}` }])[1]!.result).toEqual({ value: 1 });
    expect(parseRow('ans(x)')).toMatchObject({ ok: true });
    expect(evaluateRows([{ id: 'a', text: 'ans = 4' }, { id: 'b', text: 'ans + 1' }])[1]!.result).toEqual({ value: 5 });
  });
  it('is read back, and is nothing else', () => {
    expect(keptValue(keptText(1 / 3))).toBe(1 / 3);
    expect(keptValue(keptText(-1e-7))).toBe(-1e-7);
    expect([keptValue('ans(x)'), keptValue('ans(1)+1'), keptValue('sin')]).toEqual([null, null, null]);
  });
  it('is written in plain digits where they say all of it', () => {
    expect([0.1 + 0.2, 12.5, -3, 0, 1099511627776, 1 / 3, Math.SQRT2, 1.5e20, 1e-9].map(plainDigits)).toEqual(['0.3', '12.5', '-3', '0', '1099511627776', null, null, null, null]);
  });
  it('is drawn with its own first digits, never rounded, and says when there are more', () => {
    expect([1 / 3, 2 / 3, -Math.SQRT2, 1234567.891234, 0.9999999999999978, 0.001234567890123].map(keptShown).map(({ digits }) => digits))
      .toEqual(['0.333333…', '0.666666…', '−1.41421…', '1234567…', '0.999999…', '0.00123456…']);
    expect(keptShown(0)).toEqual({ digits: '0', exponent: null });
    expect(keptShown(1.5e20)).toEqual({ digits: '1.5', exponent: 20 });
    expect(keptShown(1e20 / 3)).toEqual({ digits: '3.33333…', exponent: 19 });
  });
});
