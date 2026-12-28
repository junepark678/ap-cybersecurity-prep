import { MathFailure } from './errors';
import type { Angle } from './types';

/** Constants of ADR 0004 section 2. They cannot be redefined. */
export const CONSTANTS: ReadonlyMap<string, number> = new Map([['pi', Math.PI], ['e', Math.E]]);

/** The name of ∞ and what a hand writes for it (#720). Only a bound of an integral takes it: it is no number. */
export const ENDLESS = 'infinity';
const ENDLESS_NAMES: ReadonlySet<string> = new Set([ENDLESS, 'inf']);
export const isEndless = (name: string): boolean => ENDLESS_NAMES.has(name);

/** The function of `log_2(x)`, with the arguments x and 2. */
export const LOG_BASE = 'log base';

export interface BuiltinFunction {
  readonly minArgs: number;
  readonly maxArgs: number;
  /** True when the result depends on the angle mode. */
  readonly usesAngle: boolean;
  /** Pure numeric work. Throws `MathFailure` for a domain problem; finiteness is checked by the caller. */
  readonly apply: (args: readonly number[], angle: Angle) => number;
}

const unary = (apply: (x: number, angle: Angle) => number, usesAngle = false): BuiltinFunction =>
  ({ minArgs: 1, maxArgs: 1, usesAngle, apply: ([x], angle) => apply(x!, angle) });

const list = (minArgs: number, apply: (values: readonly number[]) => number): BuiltinFunction => ({ minArgs, maxArgs: Infinity, usesAngle: false, apply });

/**
 * Calls of ADR 0004 section 2. Judgment calls where the ADR is silent: `log` is base 10 and takes one
 * argument; `min` and `max` take two or more arguments; `floor` rounds toward minus infinity;
 * `stdev` is the sample's standard deviation and `stdevp` the population's (#720).
 */
export const BUILTINS: ReadonlyMap<string, BuiltinFunction> = new Map<string, BuiltinFunction>([
  ['derivative', { minArgs: 2, maxArgs: 2, usesAngle: true, apply: () => { throw new Error('derivative is evaluated cooperatively'); } }],
  ['integral', { minArgs: 3, maxArgs: 3, usesAngle: true, apply: () => { throw new Error('integral is evaluated cooperatively'); } }],
  // `sum(term, k, from, to)` is evaluated cooperatively like the calculus calls (#363). `seq(...)` is a whole row the graph draws; the
  // parser rejects it anywhere else, so it is listed only to reserve the name and fix its argument count.
  ['sum', { minArgs: 4, maxArgs: 4, usesAngle: true, apply: () => { throw new Error('sum is evaluated cooperatively'); } }],
  ['seq', { minArgs: 4, maxArgs: 4, usesAngle: true, apply: () => { throw new Error('seq is a whole row'); } }],
  ['sqrt', unary(x => {
    if (x < 0) throw new MathFailure('invalidDomain', 'root of a negative number');
    return Math.sqrt(x);
  })],
  ['nthroot', { minArgs: 2, maxArgs: 2, usesAngle: false, apply: ([x, n]) => nthRoot(x!, n!) }],
  ['abs', unary(Math.abs)],
  ['exp', unary(Math.exp)],
  ['ln', unary(x => Math.log(positive(x, 'ln')))],
  ['log', unary(x => Math.log10(positive(x, 'log')))],
  // `log_2(x)`: the parser puts the base second. No row can spell this name.
  [LOG_BASE, { minArgs: 2, maxArgs: 2, usesAngle: false, apply: ([x, base]) => logarithm(x!, base!) }],
  ['sin', unary((x, angle) => (reliableAngle(x, angle, 'sin'), angle === 'degrees' ? sinDegrees(x) : Math.sin(x)), true)],
  ['cos', unary((x, angle) => (reliableAngle(x, angle, 'cos'), angle === 'degrees' ? cosDegrees(x) : Math.cos(x)), true)],
  ['tan', unary((x, angle) => (reliableAngle(x, angle, 'tan'), angle === 'degrees' ? tanDegrees(x) : tanRadians(x)), true)],
  ['sec', unary((x, angle) => (reliableAngle(x, angle, 'sec'), 1 / cosine(x, angle)), true)],
  ['csc', unary((x, angle) => (reliableAngle(x, angle, 'csc'), 1 / sine(x, angle)), true)],
  ['cot', unary((x, angle) => (reliableAngle(x, angle, 'cot'), (angle === 'degrees' ? cosDegrees(x) : Math.cos(x)) / sine(x, angle)), true)],
  ['asin', unary((x, angle) => fromRadians(Math.asin(unitInterval(x, 'asin')), angle), true)],
  ['acos', unary((x, angle) => fromRadians(Math.acos(unitInterval(x, 'acos')), angle), true)],
  ['atan', unary((x, angle) => fromRadians(Math.atan(x), angle), true)],
  ['asec', unary((x, angle) => fromRadians(Math.acos(unitInterval(1 / x, 'asec')), angle), true)],
  ['acsc', unary((x, angle) => fromRadians(Math.asin(unitInterval(1 / x, 'acsc')), angle), true)],
  // Between 0 and pi, as calculus has it: it falls without a jump.
  ['acot', unary((x, angle) => fromRadians(x === 0 ? Math.PI / 2 : Math.atan(1 / x) + (x < 0 ? Math.PI : 0), angle), true)],
  ['floor', unary(Math.floor)],
  ['mean', list(1, values => mean(values))],
  ['median', list(1, values => median(values))],
  ['stdev', list(2, values => Math.sqrt(squares(values) / (values.length - 1)))],
  ['stdevp', list(1, values => Math.sqrt(squares(values) / values.length))],
  ['min', { minArgs: 2, maxArgs: Infinity, usesAngle: false, apply: args => Math.min(...args) }],
  ['max', { minArgs: 2, maxArgs: Infinity, usesAngle: false, apply: args => Math.max(...args) }]
]);

/** Names a row may not define: constants, ∞ and built-in functions. */
export const isReservedName = (name: string): boolean => CONSTANTS.has(name) || BUILTINS.has(name) || isEndless(name);

/** Functions whose name a row may still give a value: `mean = 86.6` was one before `mean(...)` was there, and `sec = 30` seconds. */
export const ALSO_VALUES: ReadonlySet<string> = new Set(['mean', 'median', 'stdev', 'stdevp', 'sec', 'csc', 'cot']);

/** Added with compensation, so the mean of a list does not depend on its order in the last digit. */
function total(values: readonly number[]): number {
  let sum = 0;
  let lost = 0;
  for (const value of values) {
    const next = sum + value;
    lost += Math.abs(sum) >= Math.abs(value) ? (sum - next) + value : (value - next) + sum;
    sum = next;
  }
  return sum + lost;
}
const mean = (values: readonly number[]): number => total(values) / values.length;
function median(values: readonly number[]): number {
  const sorted = [...values].sort((a, b) => a - b);
  const middle = sorted.length >> 1;
  return sorted.length % 2 ? sorted[middle]! : (sorted[middle - 1]! + sorted[middle]!) / 2;
}
/** The sum of the squared distances from the mean. */
function squares(values: readonly number[]): number {
  const centre = mean(values);
  return total(values.map(value => (value - centre) ** 2));
}

function positive(x: number, name: string): number {
  if (x <= 0) throw new MathFailure('invalidDomain', `${name} needs a positive number`);
  return x;
}

/** Exact where the base has a whole power that is x: log_3(243) is 5. */
function logarithm(x: number, base: number): number {
  positive(x, 'log');
  if (base <= 0 || base === 1) throw new MathFailure('invalidDomain', 'base of a logarithm', 1);
  if (base === 10) return Math.log10(x);
  if (base === 2) return Math.log2(x);
  const value = Math.log(x) / Math.log(base);
  return Math.pow(base, Math.round(value)) === x ? Math.round(value) : value;
}

function unitInterval(x: number, name: string): number {
  if (x < -1 || x > 1) throw new MathFailure('invalidDomain', `${name} needs -1 to 1`);
  return x;
}

const fromRadians = (radians: number, angle: Angle): number => angle === 'degrees' ? radians * 180 / Math.PI : radians;

/**
 * Degree mode reduces the angle to a whole number of quarter turns plus a remainder of at most 45 degrees,
 * so multiples of 90 are answered exactly (sin(180) is 0, not 1.2e-16) and a small argument stays small:
 * the remainder is signed and no period is ever added to it (adding 360 to 1e-14 would round to 360).
 */
function quarterTurns(degrees: number, period: number): { turns: number; rest: number } {
  const signed = degrees % period; // exact for every double
  const turns = Math.round(signed / 90);
  return { turns, rest: signed - 90 * turns }; // exact: either turns is 0, or both terms are within a factor 2
}

const radiansOf = (degrees: number): number => degrees * Math.PI / 180;

function sinDegrees(degrees: number): number {
  const { turns, rest } = quarterTurns(degrees, 360);
  const r = radiansOf(rest);
  switch (((turns % 4) + 4) % 4) {
    case 0: return Math.sin(r) + 0;
    case 1: return Math.cos(r) + 0;
    case 2: return -Math.sin(r) + 0;
    default: return -Math.cos(r) + 0;
  }
}

function cosDegrees(degrees: number): number {
  const { turns, rest } = quarterTurns(degrees, 360);
  const r = radiansOf(rest);
  switch (((turns % 4) + 4) % 4) {
    case 0: return Math.cos(r) + 0;
    case 1: return -Math.sin(r) + 0;
    case 2: return -Math.cos(r) + 0;
    default: return Math.sin(r) + 0;
  }
}

function tanDegrees(degrees: number): number {
  const { turns, rest } = quarterTurns(degrees, 180);
  if (turns % 2 === 0) return Math.tan(radiansOf(rest)) + 0;
  if (rest === 0) throw new MathFailure('invalidDomain', 'tan is undefined');
  return -1 / Math.tan(radiansOf(rest)); // tan(rest + 90 degrees) is -cot(rest)
}

// pi/2 as two doubles (fdlibm's pio2_1 and pio2_1t): HALF_PI_HIGH has 33 significant bits, so a whole number
// up to 2^20 times it is exact, and the remainder after subtracting both parts is accurate to far below one ulp.
const HALF_PI_HIGH = 1.57079632673412561417e+00;
const HALF_PI_LOW = 6.07710050650619224932e-11;
const RELIABLE_QUARTER_TURNS = 2 ** 20;
const RELIABLE_RADIANS = RELIABLE_QUARTER_TURNS * (Math.PI / 2); // 2^19 * Math.PI, exact: about 1,647,099.33
const RELIABLE_DEGREES = RELIABLE_QUARTER_TURNS * 90; // the same angle, 94,371,840 degrees
// Fixed display strings for the two limits above: no Intl or toLocaleString on an evaluation path (its cold start is slow).
const RELIABLE_RADIANS_TEXT = '1,647,099';
const RELIABLE_DEGREES_TEXT = '94,371,840';

/**
 * Where the angle of sin, cos and tan stops being trustworthy, the same angle in both modes: 2^20 quarter
 * turns, that is |x| < about 1.647 million radians or 94,371,840 degrees. Past it, one ulp of the argument
 * is above 2e-10 radians, the two-part pi/2 above can no longer separate an odd multiple (a pole of tan) from
 * its neighbours, and a returned number, such as a finite tan at 1048577*pi/2, could not be trusted. The
 * argument is then reported as `illConditioned`, at the argument's own span, not answered with a number.
 *
 * This is fix (b) of review round 2 (R10), chosen over (a), a three-part pi/2 with a capped range: (a) would
 * still need a cap, a third constant to verify, and a reduction to maintain, and no exam problem needs an
 * angle this large; (b) is one shared guard, and failing loudly is what ADR 0004 asks of a result that cannot
 * be established. The limit applies to sin and cos too so the three functions agree on what is supported.
 */
function reliableAngle(x: number, angle: Angle, name: string): void {
  if (Math.abs(x) < (angle === 'degrees' ? RELIABLE_DEGREES : RELIABLE_RADIANS)) return;
  const unit = angle === 'degrees' ? 'degrees' : 'radians';
  const limit = angle === 'degrees' ? RELIABLE_DEGREES_TEXT : RELIABLE_RADIANS_TEXT;
  throw new MathFailure('illConditioned', `${name} needs an angle below ${limit} ${unit}`, 0);
}

/**
 * Radian tan. The double nearest pi/2 is not pi/2, so Math.tan answers about 1.6e16 there instead of failing.
 * An argument within two ulps of an odd multiple of pi/2 (the closest a double can get, however the user
 * wrote it, such as `3pi/2`) is a pole. `reliableAngle` has already limited |x| to where the split constant
 * is exact, so the multiple of pi/2 below is never too large for it.
 */
function tanRadians(x: number): number {
  if (atQuarterTurn(x, 1)) throw new MathFailure('invalidDomain', 'tan is undefined');
  return Math.tan(x);
}
/** Whether a function is 0 at the angle that x is written for: the double nearest pi is not pi either, and its sine is 1.2e-16. */
const ZERO_TURNS: ReadonlyMap<string, 0 | 1> = new Map([['sin', 0], ['tan', 0], ['cos', 1], ['cot', 1]]);
export function isZeroThere(name: string, x: number): boolean {
  const parity = ZERO_TURNS.get(name);
  return parity !== undefined && atQuarterTurn(x, parity);
}

/** Whether x is a whole number of quarter turns, an odd one (`parity` 1) or an even one (0), as near as a double can be. */
function atQuarterTurn(x: number, parity: 0 | 1): boolean {
  const multiple = Math.round(x / (Math.PI / 2));
  const distance = (x - multiple * HALF_PI_HIGH) - multiple * HALF_PI_LOW;
  return Math.abs(multiple) % 2 === parity && Math.abs(distance) <= (x === 0 ? 0 : 2 * ulp(x));
}

/** What sec, csc and cot divide by: a cosine or a sine that is not 0. */
function cosine(x: number, angle: Angle): number {
  if (angle === 'radians' && atQuarterTurn(x, 1)) throw new MathFailure('invalidDomain', 'undefined there');
  return nonzero(angle === 'degrees' ? cosDegrees(x) : Math.cos(x));
}
function sine(x: number, angle: Angle): number {
  if (angle === 'radians' && atQuarterTurn(x, 0)) throw new MathFailure('invalidDomain', 'undefined there');
  return nonzero(angle === 'degrees' ? sinDegrees(x) : Math.sin(x));
}
function nonzero(value: number): number {
  if (value === 0) throw new MathFailure('invalidDomain', 'undefined there');
  return value;
}

/** Spacing of doubles at `x` (x is not zero here). */
const ulp = (x: number): number => 2 ** (Math.floor(Math.log2(Math.abs(x))) - 52);

/** Real n-th root: odd n takes the real root of a negative number, even n needs x >= 0, n must be a non-zero integer. */
function nthRoot(x: number, n: number): number {
  if (!Number.isInteger(n) || n === 0) throw new MathFailure('invalidDomain', 'root index');
  if (n < 0) return 1 / nthRoot(x, -n);
  if (x < 0) {
    if (n % 2 === 0) throw new MathFailure('invalidDomain', 'even root of a negative number');
    return -Math.pow(-x, 1 / n);
  }
  return n === 3 ? Math.cbrt(x) : Math.pow(x, 1 / n);
}

/**
 * `n!` for a whole number n >= 0. 171! no longer fits in a double. The loop runs at most 169 times, a fixed
 * bound, so a factorial is one evaluator step without yielding per iteration (see `evaluateNode`).
 */
export function factorial(n: number): number {
  if (!Number.isInteger(n) || n < 0) throw new MathFailure('invalidDomain', 'factorial needs a whole number');
  if (n > 170) throw new MathFailure('overflow', 'too large');
  let product = 1;
  for (let k = 2; k <= n; k += 1) product *= k;
  return product;
}

/** An exponent written as a ratio of integer literals, reduced to lowest terms with a positive denominator. */
export interface Rational { readonly numerator: number; readonly denominator: number }

/**
 * `base ^ exponent`. A negative base with a non-integer exponent has a real value only when the exponent was
 * written as a literal ratio p/q with q odd (ADR 0004 section 2): the real q-th root is taken, negative when p
 * is odd. `rational` is that literal ratio, or null when the exponent is not one.
 */
export function power(base: number, exponent: number, rational: Rational | null): number {
  if (base === 0 && exponent < 0) throw new MathFailure('divisionByZero', 'zero to a negative power');
  if (base < 0 && !Number.isInteger(exponent)) {
    if (!rational || rational.denominator % 2 === 0) {
      throw new MathFailure('invalidDomain', 'power of a negative base');
    }
    const magnitude = Math.pow(-base, rational.numerator / rational.denominator);
    return Math.abs(rational.numerator) % 2 === 1 ? -magnitude : magnitude;
  }
  return Math.pow(base, exponent);
}

/** Lowest terms by Euclid's algorithm: at most about 1,500 rounds for any double, so a fixed bound, one step. */
export function reduce(numerator: number, denominator: number): Rational {
  let a = Math.abs(numerator);
  let b = Math.abs(denominator);
  while (b) [a, b] = [b, a % b];
  const sign = denominator < 0 ? -1 : 1;
  return { numerator: sign * numerator / a, denominator: Math.abs(denominator) / a };
}
