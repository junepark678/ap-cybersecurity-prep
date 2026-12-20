import { formatNumber, niceStep, tidy } from './numbers';

export interface Ticks { readonly step: number; readonly values: readonly number[] }

/** Tick positions from `low` to `high`: multiples of a 1, 2 or 5 times a power of ten, about `target` of them. */
export function ticksFor(low: number, high: number, target: number): Ticks {
  const step = niceStep((high - low) / Math.max(1, target));
  const first = Math.ceil(low / step);
  const last = Math.floor(high / step);
  const values: number[] = [];
  // Bounded by the span being at most 2e9 and the step at least a tenth of span / target, so about 10 * target at most.
  for (let index = first; index <= last && values.length <= 10 * Math.max(1, target); index += 1) values.push(tidy(index * step));
  return { step, values };
}

/** The text of a tick: plain digits, or exponent form for very large or small numbers so labels stay short. */
export function tickLabel(value: number): string {
  const size = Math.abs(value);
  if (size >= 1e6 || (size > 0 && size < 1e-3)) return Number(value.toPrecision(3)).toExponential().replace('e+', 'e');
  return formatNumber(value);
}
