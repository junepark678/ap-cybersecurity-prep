/** Locale-free number helpers of the graph (ADR 0004 section 5: plain ASCII text keeps the graph usable if a font fails). */

/** Decimal exponent of a number's leading digit: 3 for 1234, -4 for 0.00012. */
const exponentOf = (value: number): number => Math.floor(Math.log10(Math.abs(value)));

/**
 * Significant digits that keep two numbers `resolution` apart different when printed near `value`: near 1000, a
 * resolution of 0.0005 takes 8 digits (1000.0005). At least `least` (a reading is never rougher than that), at most 15
 * (a double has no more to give).
 */
export function digitsFor(value: number, resolution: number, least = 6): number {
  if (!(resolution > 0) || value === 0 || !Number.isFinite(value) || !Number.isFinite(resolution)) return least;
  return clamp(exponentOf(value) - exponentOf(resolution) + 1, least, 15);
}

/** `digits` significant digits (six by default), no trailing zeros, no locale, exponent form (`1.5e-7`) when plain digits would be unwieldy. */
export function formatNumber(value: number, digits = 6): string {
  if (!Number.isFinite(value)) return Number.isNaN(value) ? 'undefined' : value > 0 ? 'infinity' : '-infinity';
  const rounded = Number(value.toPrecision(digits)) + 0; // `+ 0` turns -0 into 0
  if (rounded === 0) return '0';
  const size = Math.abs(rounded);
  if (size >= 1e9 || size < 1e-5) return rounded.toExponential().replace('e+', 'e');
  return String(rounded);
}

/** `value` as printed where numbers `resolution` apart must still differ: an x of a table or a trace, a tick. */
export const formatAt = (value: number, resolution: number): string => formatNumber(value, digitsFor(value, resolution));

/**
 * A list of x as text with the digits the view's resolution calls for, and more where neighbours would still read alike:
 * poles at 100000.00005 and 100000.00015 never both read 100000.
 */
export function formatDistinct(values: readonly number[], resolution: number): string[] {
  const base = values.map(value => digitsFor(value, resolution));
  let strings: string[] = [];
  for (let extra = 0; extra <= 9; extra += 1) {
    strings = values.map((value, index) => formatNumber(value, Math.min(15, base[index]! + extra)));
    if (values.every((value, index) => index === 0 || value === values[index - 1] || strings[index] !== strings[index - 1])) break;
  }
  return strings;
}

/**
 * One column of values as text with the fewest digits (at least six) at which neighbours that differ still read
 * differently, so a table never shows 1000000 twice for 1000000.2 and 1000000.4.
 */
export function formatColumn(values: readonly (number | undefined)[]): string[] {
  let strings: string[] = [];
  for (let digits = 6; digits <= 15; digits += 1) {
    strings = values.map(value => (value === undefined ? '' : formatNumber(value, digits)));
    if (values.every((value, index) => index === 0 || value === values[index - 1] || strings[index] !== strings[index - 1])) break;
  }
  return strings;
}

/** Rounds to 12 significant digits, so repeated zooming and stepping never leaves `0.30000000000000004` in saved state. */
export const tidy = (value: number): number => Number(value.toPrecision(12)) + 0;

/** Rounds to 15 significant digits, the most a double keeps: removes the noise of `0.1 * 3` and nothing a step could add. */
export const tidyFine = (value: number): number => Number(value.toPrecision(15)) + 0;

/**
 * A 1, 2 or 5 times a power of ten near `target`: the smallest such step that is at least `target` (`'up'`), or the
 * largest that is at most `target` (`'down'`).
 */
export function niceStep(target: number, direction: 'up' | 'down' = 'up'): number {
  const exponent = Math.floor(Math.log10(target));
  let best = Number.NaN;
  for (const power of [exponent - 1, exponent, exponent + 1]) {
    for (const multiple of [1, 2, 5]) {
      const step = tidy(multiple * 10 ** power);
      if (direction === 'up' ? step >= target && !(step >= best) : step <= target && !(step <= best)) best = step;
    }
  }
  return best;
}

/** `value` moved to the nearest multiple of `step` (tidy, so 0.1 * 3 is 0.3). */
export const snapToStep = (value: number, step: number): number => tidy(Math.round(value / step) * step);

export const clamp = (value: number, low: number, high: number): number => Math.min(high, Math.max(low, value));
