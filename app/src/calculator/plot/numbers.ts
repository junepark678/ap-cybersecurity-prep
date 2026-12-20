/** Locale-free number helpers of the graph (ADR 0004 section 5: plain ASCII text keeps the graph usable if a font fails). */

/** Six significant digits, no trailing zeros, no locale, exponent form (`1.5e-7`) when plain digits would be unwieldy. */
export function formatNumber(value: number): string {
  if (!Number.isFinite(value)) return Number.isNaN(value) ? 'undefined' : value > 0 ? 'infinity' : '-infinity';
  const rounded = Number(value.toPrecision(6)) + 0; // `+ 0` turns -0 into 0
  if (rounded === 0) return '0';
  const size = Math.abs(rounded);
  if (size >= 1e9 || size < 1e-5) return rounded.toExponential().replace('e+', 'e');
  return String(rounded);
}

/** Rounds to 12 significant digits, so repeated zooming and stepping never leaves `0.30000000000000004` in saved state. */
export const tidy = (value: number): number => Number(value.toPrecision(12)) + 0;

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
