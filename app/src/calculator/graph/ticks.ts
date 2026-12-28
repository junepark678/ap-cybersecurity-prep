import { formatNumber, niceStep, tidyFine } from '../plot/numbers';
import { tickLabel } from '../plot/ticks';

/**
 * Where the grid lines of one axis are and what stands at them (#716): steps of 1, 2 or 5 times a power of ten, or
 * of pi when the rows are trigonometric, with lighter lines between.
 */
export interface Tick { readonly value: number; readonly label: string }
export interface AxisTicks { readonly step: number; readonly ticks: readonly Tick[]; readonly minor: readonly number[] }

const SUPERSCRIPT = '⁰¹²³⁴⁵⁶⁷⁸⁹';

/** A number as it is written by hand: a real minus sign, and 2×10⁶ for 2e6. */
export function written(text: string): string {
  const [mantissa, exponent] = text.split('e');
  const minus = (part: string): string => part.replace(/-/g, '−');
  if (exponent === undefined) return minus(text);
  const power = `10${exponent.startsWith('-') ? '⁻' : ''}${[...exponent.replace('-', '')].map(digit => SUPERSCRIPT[Number(digit)]).join('')}`;
  return mantissa === '1' ? power : mantissa === '-1' ? `−${power}` : `${minus(mantissa!)}×${power}`;
}

/** Lighter lines between two grid lines: four for a step of 2 (halves of a unit), five otherwise. */
function parts(step: number): number {
  const lead = Math.round(step / 10 ** Math.floor(Math.log10(step) + 1e-9));
  return lead === 2 ? 4 : 5;
}

function lines(low: number, high: number, step: number, label: (index: number) => string, divide: number): AxisTicks {
  const ticks: Tick[] = [];
  const minor: number[] = [];
  const first = Math.ceil(low / step - 1e-9), last = Math.floor(high / step + 1e-9);
  // The span is at most 2e9 and the step a fair share of it, so this is a few dozen at most.
  for (let index = first; index <= last && ticks.length < 200; index += 1) ticks.push({ value: tidyFine(index * step), label: label(index) });
  const small = step / divide;
  for (let index = Math.ceil(low / small); index <= Math.floor(high / small) && minor.length < 1000; index += 1) if (index % divide !== 0) minor.push(index * small);
  return { step, ticks, minor };
}

/** Steps of pi that are offered, as [numerator, denominator]; outside them the axis is decimal. */
const PI_STEPS: readonly (readonly [number, number])[] = [[1, 12], [1, 6], [1, 4], [1, 2], [1, 1], [2, 1], [5, 1], [10, 1], [20, 1], [50, 1], [100, 1]];

/** Steps of degrees that are offered; outside them the axis is decimal. */
const DEGREE_STEPS: readonly number[] = [15, 30, 45, 90, 180, 360, 720, 1800, 3600];

const gcd = (a: number, b: number): number => (b === 0 ? Math.abs(a) : gcd(b, a % b));

/** 3π/4, −π, 2π. */
function piLabel(numerator: number, denominator: number): string {
  if (numerator === 0) return '0';
  const common = gcd(numerator, denominator);
  const n = numerator / common, d = denominator / common;
  const head = n === 1 ? '' : n === -1 ? '−' : String(n).replace('-', '−');
  return d === 1 ? `${head}π` : `${head}π/${d}`;
}

/**
 * The lines of an axis from `low` to `high` that is `pixels` long, about `spacing` pixels apart. With `angles`, multiples of
 * pi or of 90 degrees where one of the offered steps fits.
 */
export function axisTicks(low: number, high: number, pixels: number, spacing: number, angles: 'pi' | 'degrees' | null = null): AxisTicks {
  const wanted = (high - low) / Math.max(1, pixels) * spacing;
  if (angles === 'degrees') {
    const step = DEGREE_STEPS.find(candidate => candidate >= wanted);
    if (step && step <= wanted * 3) return lines(low, high, step, index => written(String(index * step)), step === 15 || step === 45 ? 3 : 2);
  }
  if (angles === 'pi') {
    const fit = PI_STEPS.find(([n, d]) => n / d * Math.PI >= wanted);
    if (fit && fit[0] / fit[1] * Math.PI <= wanted * 3) {
      const [n, d] = fit;
      return lines(low, high, n / d * Math.PI, index => piLabel(index * n, d), n === 5 || n === 50 ? 5 : 2);
    }
  }
  const step = niceStep(wanted);
  return lines(low, high, step, index => written(tickLabel(tidyFine(index * step), step)), parts(step));
}

/**
 * A coordinate as people read it (#720): five significant digits and never fewer than three decimals, where they are known.
 * `text` is the engine's, which has only the digits that are known; one that is no longer than that stays as it is, and so
 * does a whole number. A number written with a power of ten has five digits before it at most. `unit` is what a pixel is
 * along the coordinate's axis: a coordinate below a thousandth of that is 0 (the rounding of sin(2 pi) at the pole).
 */
export function short(value: number, text = formatNumber(value, 15), unit = 0): string {
  if (Math.abs(value) < unit / 1000) return '0';
  const [mantissa, exponent] = text.split('e');
  const known = mantissa!.includes('.') ? mantissa!.length - mantissa!.indexOf('.') - 1 : 0;
  if (exponent !== undefined) return written(known > 4 ? value.toExponential(4).replace('e+', 'e') : text);
  const places = Math.max(3, 4 - Math.floor(Math.log10(Math.abs(value))));
  return written(!(known > places) ? text : value.toFixed(places));
}
