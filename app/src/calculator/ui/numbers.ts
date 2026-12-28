/**
 * A number as a person reads it (#717): at most ten digits, no zeros at the end, a real minus sign, a power of ten
 * where plain digits would be too many, and a fraction where the number is a simple one.
 */

/** Digits shown, at most. Ten hide the last bits of binary rounding (`0.1 + 0.2` reads 0.3). */
export const DIGITS = 10;

const MINUS = '−';

/** What is drawn: the digits, and the power of ten they are multiplied by, if any. */
export interface Shown { readonly digits: string; readonly exponent: number | null }

const signed = (text: string): string => (text.startsWith('-') ? MINUS + text.slice(1) : text);

/** Plain digits from a millionth up to ten digits before the point; a mantissa and a power of ten outside that. */
export function showNumber(value: number, digits = DIGITS): Shown {
  if (Number.isNaN(value)) return { digits: '?', exponent: null };
  if (!Number.isFinite(value)) return { digits: value > 0 ? '∞' : `${MINUS}∞`, exponent: null };
  const rounded = Number(value.toPrecision(digits));
  if (rounded === 0) return { digits: '0', exponent: null };
  const size = Math.abs(rounded);
  if (size >= 10 ** digits || size < 1e-6) {
    const [mantissa, exponent] = rounded.toExponential(digits - 1).split('e') as [string, string];
    return { digits: signed(mantissa.includes('.') ? mantissa.replace(/\.?0+$/, '') : mantissa), exponent: Number(exponent) };
  }
  // No exponent form here: below 1e21 and from 1e-6 up, a double prints its digits plainly.
  return { digits: signed(String(rounded)), exponent: null };
}

/** The same on one line, for a table's cell and for a screen reader's text before it is put in words. */
export function numberText(value: number, digits = DIGITS): string {
  const shown = showNumber(value, digits);
  return shown.exponent === null ? shown.digits : `${shown.digits}×10^${signed(String(shown.exponent))}`;
}

/**
 * An edge of the graph's view as it is typed back, with the keyboard's minus: four digits, or the whole number where
 * it is as short as that anyway, so that an edge that was typed reads as it was typed.
 */
export function edgeText(value: number): string {
  const plain = (digits: number): string => {
    const rounded = Number(value.toPrecision(digits)) + 0;
    const size = Math.abs(rounded);
    return size !== 0 && (size >= 1e9 || size < 1e-5) ? rounded.toExponential().replace('e+', 'e') : String(rounded);
  };
  const whole = plain(15);
  return whole.replace(/^-|\.|e.*$/g, '').replace(/^0+/, '').length <= 6 ? whole : plain(4);
}

/** A fraction in lowest terms; `top` carries the sign. */
export interface Fraction { readonly top: number; readonly bottom: number }

/** The largest bottom of a fraction that is offered. */
const LARGEST_BOTTOM = 9999;
const LARGEST_TOP = 9_999_999;

/**
 * The simple fraction a number is, or null: its continued fraction ends, within the rounding of a double, at a bottom
 * of at most four digits. A whole number is not a fraction, and neither is a decimal that only comes near one
 * (0.3333 is not a third; 1/3 as the engine computes it is).
 */
export function fractionOf(value: number): Fraction | null {
  if (!Number.isFinite(value) || Number.isInteger(value) || Math.abs(value) > LARGEST_TOP) return null;
  const size = Math.abs(value);
  let [previousTop, top] = [1, Math.floor(size)];
  let [previousBottom, bottom] = [0, 1];
  let rest = size - top;
  for (let step = 0; step < 24; step += 1) {
    if (Math.abs(top / bottom - size) <= 4 * Number.EPSILON * Math.max(1, size)) {
      return bottom > 1 && top <= LARGEST_TOP ? { top: value < 0 ? -top : top, bottom } : null;
    }
    if (rest === 0) return null;
    const turned = 1 / rest;
    const whole = Math.floor(turned);
    rest = turned - whole;
    [previousTop, top] = [top, whole * top + previousTop];
    [previousBottom, bottom] = [bottom, whole * bottom + previousBottom];
    if (bottom > LARGEST_BOTTOM) return null;
  }
  return null;
}
