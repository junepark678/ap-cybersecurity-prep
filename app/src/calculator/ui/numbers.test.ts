import { describe, expect, it } from 'vitest';
import { edgeText, fractionOf, numberText, showNumber } from './numbers';

describe('a number as it is read (#717)', () => {
  it('shows at most ten digits and no zeros at the end', () => {
    expect(showNumber(2 / 3 + 1 / 6)).toEqual({ digits: '0.8333333333', exponent: null });
    expect(showNumber(0.1 + 0.2)).toEqual({ digits: '0.3', exponent: null });
    expect(showNumber(2.5)).toEqual({ digits: '2.5', exponent: null });
    expect(showNumber(1234567890)).toEqual({ digits: '1234567890', exponent: null });
    expect(showNumber(-7)).toEqual({ digits: '−7', exponent: null });
    expect(showNumber(-0)).toEqual({ digits: '0', exponent: null });
  });

  it('writes a power of ten where plain digits would be too many', () => {
    expect(showNumber(6.02e23 * 4)).toEqual({ digits: '2.408', exponent: 24 });
    expect(showNumber(1 / 3000000)).toEqual({ digits: '3.333333333', exponent: -7 });
    expect(showNumber(12345678 * 87654321)).toEqual({ digits: '1.082152022', exponent: 15 });
    expect(showNumber(1e10)).toEqual({ digits: '1', exponent: 10 });
    expect(showNumber(0.000001)).toEqual({ digits: '0.000001', exponent: null });
    expect(numberText(-2.5e-9)).toBe('−2.5×10^−9');
  });

  it('names what is no number', () => {
    expect(showNumber(Infinity).digits).toBe('∞');
    expect(showNumber(-Infinity).digits).toBe('−∞');
    expect(showNumber(NaN).digits).toBe('?');
  });

  it('finds the simple fraction a number is', () => {
    expect(fractionOf(2 / 3 + 1 / 6)).toEqual({ top: 5, bottom: 6 });
    expect(fractionOf(-0.75)).toEqual({ top: -3, bottom: 4 });
    expect(fractionOf(22 / 7)).toEqual({ top: 22, bottom: 7 });
    expect(fractionOf(1 / 9999)).toEqual({ top: 1, bottom: 9999 });
  });

  it('offers no fraction for a whole number, a root, or a decimal that only comes near one', () => {
    expect(fractionOf(3)).toBeNull();
    expect(fractionOf(Math.SQRT2)).toBeNull();
    expect(fractionOf(Math.PI)).toBeNull();
    expect(fractionOf(0.3333)).toBeNull();
    expect(fractionOf(1 / 10001)).toBeNull();
    expect(fractionOf(Infinity)).toBeNull();
  });

  it('writes an edge of the view with four digits at most, and a number that is short as it is whole', () => {
    expect(edgeText(-9.924812030075188)).toBe('-9.925');
    expect(edgeText(10)).toBe('10');
    expect(edgeText(-0.5)).toBe('-0.5');
    expect(edgeText(12.3456789)).toBe('12.35');
    // What was typed is read back as it was typed.
    expect(edgeText(1000.5)).toBe('1000.5');
    expect(edgeText(0.12345)).toBe('0.12345');
    expect(edgeText(123456.789)).toBe('123500');
    expect(edgeText(0)).toBe('0');
  });
});
