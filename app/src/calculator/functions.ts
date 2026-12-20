import { MathFailure } from './errors';
import type { Angle } from './types';

/** Constants of ADR 0004 section 2. They cannot be redefined. */
export const CONSTANTS: ReadonlyMap<string, number> = new Map([['pi', Math.PI], ['e', Math.E]]);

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

/**
 * Calls of ADR 0004 section 2. Judgment calls where the ADR is silent: `log` is base 10 and takes one
 * argument; `min` and `max` take two or more arguments; `floor` rounds toward minus infinity.
 */
export const BUILTINS: ReadonlyMap<string, BuiltinFunction> = new Map<string, BuiltinFunction>([
  ['sqrt', unary(x => {
    if (x < 0) throw new MathFailure('invalidDomain', 'The real square root of a negative number is undefined.');
    return Math.sqrt(x);
  })],
  ['nthroot', { minArgs: 2, maxArgs: 2, usesAngle: false, apply: ([x, n]) => nthRoot(x!, n!) }],
  ['abs', unary(Math.abs)],
  ['exp', unary(Math.exp)],
  ['ln', unary(x => Math.log(positive(x, 'ln')))],
  ['log', unary(x => Math.log10(positive(x, 'log')))],
  ['sin', unary((x, angle) => angle === 'degrees' ? sinDegrees(x) : Math.sin(x), true)],
  ['cos', unary((x, angle) => angle === 'degrees' ? cosDegrees(x) : Math.cos(x), true)],
  ['tan', unary((x, angle) => angle === 'degrees' ? tanDegrees(x) : tanRadians(x), true)],
  ['asin', unary((x, angle) => fromRadians(Math.asin(unitInterval(x, 'asin')), angle), true)],
  ['acos', unary((x, angle) => fromRadians(Math.acos(unitInterval(x, 'acos')), angle), true)],
  ['atan', unary((x, angle) => fromRadians(Math.atan(x), angle), true)],
  ['floor', unary(Math.floor)],
  ['min', { minArgs: 2, maxArgs: Infinity, usesAngle: false, apply: args => Math.min(...args) }],
  ['max', { minArgs: 2, maxArgs: Infinity, usesAngle: false, apply: args => Math.max(...args) }]
]);

/** Names a row may not define: constants and built-in functions. */
export const isReservedName = (name: string): boolean => CONSTANTS.has(name) || BUILTINS.has(name);

function positive(x: number, name: string): number {
  if (x <= 0) throw new MathFailure('invalidDomain', `${name} is only defined for positive numbers.`);
  return x;
}

function unitInterval(x: number, name: string): number {
  if (x < -1 || x > 1) throw new MathFailure('invalidDomain', `${name} is only defined for arguments from -1 to 1.`);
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
  if (rest === 0) throw new MathFailure('invalidDomain', 'tan is undefined at odd multiples of 90 degrees.');
  return -1 / Math.tan(radiansOf(rest)); // tan(rest + 90 degrees) is -cot(rest)
}

// pi/2 as two doubles (fdlibm's pio2_1 and pio2_1t): HALF_PI_HIGH has 33 significant bits, so a whole number
// below 2^20 times it is exact, and the remainder after subtracting both parts is accurate to far below one ulp.
const HALF_PI_HIGH = 1.57079632673412561417e+00;
const HALF_PI_LOW = 6.07710050650619224932e-11;
const TAN_POLE_LIMIT = 2 ** 20;

/**
 * Radian tan. The double nearest pi/2 is not pi/2, so Math.tan answers about 1.6e16 there instead of failing.
 * An argument within two ulps of an odd multiple of pi/2 (the closest a double can get, however the user
 * wrote it, such as `3pi/2`) is a pole. Beyond |x| of about 1.6 million the multiples cannot be told apart
 * from rounding, and the plain value is returned.
 */
function tanRadians(x: number): number {
  const multiple = Math.round(x / (Math.PI / 2));
  if (Math.abs(multiple) % 2 === 1 && Math.abs(multiple) < TAN_POLE_LIMIT) {
    const distance = (x - multiple * HALF_PI_HIGH) - multiple * HALF_PI_LOW;
    if (Math.abs(distance) <= 2 * ulp(x)) throw new MathFailure('invalidDomain', 'tan is undefined at odd multiples of pi/2.');
  }
  return Math.tan(x);
}

/** Spacing of doubles at `x` (x is not zero here). */
const ulp = (x: number): number => 2 ** (Math.floor(Math.log2(Math.abs(x))) - 52);

/** Real n-th root: odd n takes the real root of a negative number, even n needs x >= 0, n must be a non-zero integer. */
function nthRoot(x: number, n: number): number {
  if (!Number.isInteger(n) || n === 0) throw new MathFailure('invalidDomain', 'nthroot needs a non-zero whole-number root index.');
  if (n < 0) return 1 / nthRoot(x, -n);
  if (x < 0) {
    if (n % 2 === 0) throw new MathFailure('invalidDomain', 'An even root of a negative number is not real.');
    return -Math.pow(-x, 1 / n);
  }
  return n === 3 ? Math.cbrt(x) : Math.pow(x, 1 / n);
}

/** `n!` for a whole number n >= 0. 171! no longer fits in a double. */
export function factorial(n: number): number {
  if (!Number.isInteger(n) || n < 0) throw new MathFailure('invalidDomain', 'Factorial needs a whole number that is not negative.');
  if (n > 170) throw new MathFailure('overflow', 'The factorial is too large to represent.');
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
  if (base === 0 && exponent < 0) throw new MathFailure('divisionByZero', 'Zero cannot be raised to a negative power.');
  if (base < 0 && !Number.isInteger(exponent)) {
    if (!rational || rational.denominator % 2 === 0) {
      throw new MathFailure('invalidDomain', 'A negative base needs a whole-number exponent or a literal ratio with an odd denominator.');
    }
    const magnitude = Math.pow(-base, rational.numerator / rational.denominator);
    return Math.abs(rational.numerator) % 2 === 1 ? -magnitude : magnitude;
  }
  return Math.pow(base, exponent);
}

export function reduce(numerator: number, denominator: number): Rational {
  let a = Math.abs(numerator);
  let b = Math.abs(denominator);
  while (b) [a, b] = [b, a % b];
  const sign = denominator < 0 ? -1 : 1;
  return { numerator: sign * numerator / a, denominator: Math.abs(denominator) / a };
}
