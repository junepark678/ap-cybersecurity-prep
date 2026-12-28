import { describe, expect, it } from 'vitest';
import { LIMITS } from '../limits';
import { finish } from '../scheduler';
import type { Failure } from '../types';
import { compileAll, type PlottableFunction } from './compile';

const rowsOf = (texts: readonly string[]): PlottableFunction[] =>
  compileAll(texts.map((text, index) => ({ id: `r${index + 1}`, text })), 'radians').filter((fn): fn is PlottableFunction => fn.ok);

function boundOf(fn: PlottableFunction, x: number, certified = false): number | Failure | null {
  const job = (certified ? fn.rootRounding! : fn.rounding!)(x, { remaining: 10_000 });
  let step = job.next();
  while (!step.done) step = job.next();
  return step.value;
}

const value = (fn: PlottableFunction, x: number): number => finish(fn.evaluate(x, { remaining: LIMITS.maxSteps })) as number;
const xs = Array.from({ length: 2001 }, (_, index) => -10 + index / 100);

describe('the rounding bound of a row (review round 5 of #460)', () => {
  it.each([
    ['cos(x)', 'sin(pi/2-x)'], ['sin(x)', 'sin(x-2pi)'], ['sin(2x)', '2sin(x)cos(x)'], ['x', '(x+0.1)-0.1'],
    ['sin(x)^2+cos(x)^2', '1'], ['e^(x)*e^(-x)', '1'], ['(x+1)^2', 'x^2+2x+1'], ['ln(e^x)', 'x'], ['(x-1)^3', 'x^3-3x^2+3x-1']
  ])('covers every difference of %s and %s, which are one curve, at 2001 x across the view', (f, g) => {
    const [first, second] = rowsOf([f, g]);
    for (const x of xs) {
      const bound = (boundOf(first!, x) as number) + (boundOf(second!, x) as number);
      expect(Math.abs(value(first!, x) - value(second!, x)), `x = ${x}`).toBeLessThanOrEqual(bound);
      expect(bound, `x = ${x}`).toBeLessThan(1e-12 * Math.max(1, Math.abs(value(first!, x))));
    }
  });

  it('covers the rounding of an internal argument that is far larger than the value: sin(pi/2 - x) near a zero of cos', () => {
    const [row] = rowsOf(['sin(pi/2-x)']);
    const x = -7.8193146417445485; // 0.035 from -5pi/2, where the review found a difference of 8.33e-16 against a bound of 4.93e-16
    expect(boundOf(row!, x) as number).toBeGreaterThan(1e-15);
  });

  it('stays relative to the value where the arguments are exact: e^(-2x^2) far out, and sin(x) next to its roots', () => {
    const [bell, sine] = rowsOf(['e^(-2x^2)', 'sin(x)']);
    expect(boundOf(bell!, 5) as number).toBeLessThan(1e-34 * 1e3);
    expect(boundOf(bell!, 5) as number).toBeLessThan(value(bell!, 5) * 1e-12);
    for (const x of [Math.PI, 3 * Math.PI, 1e-3]) expect(boundOf(sine!, x) as number).toBeLessThanOrEqual(2 * Number.EPSILON * Math.abs(value(sine!, x)) + 1e-300);
  });

  it('carries the rounding of a value another row defines, and of a function another row defines', () => {
    const [scaled, divided, called, written] = rowsOf(['a=0.1', 'a*x', 'x/10', 'f(t)=t^2-1', 'f(x)', '(x-1)(x+1)']);
    for (const x of xs) {
      expect(Math.abs(value(scaled!, x) - value(divided!, x))).toBeLessThanOrEqual((boundOf(scaled!, x) as number) + (boundOf(divided!, x) as number));
      expect(Math.abs(value(called!, x) - value(written!, x))).toBeLessThanOrEqual((boundOf(called!, x) as number) + (boundOf(written!, x) as number));
    }
  });

  it('adds no rounding where an operation returns an argument unchanged: min and max select, abs and floor are exact', () => {
    const [step, low, near, magnitude] = rowsOf(['floor(max(1,x))', 'min(x,1)', 'max(x,(x+0.1)-0.1)', 'floor(abs(x))']);
    // Below 1, max(1, x) is the exact 1, so floor of it is exact: the line 1 + 1e-6(x - 0.5), 2.5e-6 off at x = -2, is not rounding.
    for (const x of [-10, -2, 0, 0.5, 0.999]) expect(boundOf(step!, x), `x = ${x}`).toBe(0);
    expect(boundOf(low!, 3)).toBe(0);
    expect(boundOf(low!, -2.5)).toBe(0);
    // Where the arguments are within each other's rounding, either may be the exact pick, so the larger bound is kept.
    const [written] = rowsOf(['(x+0.1)-0.1']);
    for (const x of [-3.7, 0.2, 6.1]) expect(boundOf(near!, x)).toBe(boundOf(written!, x));
    expect(boundOf(magnitude!, -2)).toBe(0);
  });

  it('bounds a floor by every step within its argument\'s error, not by one: the tenths digit of x/0.07 at x = 7', () => {
    const [digit, step] = rowsOf(['floor(10*(x/0.07-floor(x/0.07)))', 'floor(x)']);
    // Exactly, 7/0.07 = 100, so its fractional part is 0 and so is the digit. Computed, 7/0.07 is just under 100, so the digit is 9.
    expect(value(digit!, 7)).toBe(9);
    expect(boundOf(digit!, 7) as number).toBeGreaterThanOrEqual(9);
    // A step of a well-placed argument is still exact, and one within e < 1 of a whole number is off by at most one.
    expect(boundOf(step!, 2.5)).toBe(0);
    const [near] = rowsOf(['floor((x+0.1)-0.1)']);
    expect(boundOf(near!, 3)).toBe(1);
    expect(boundOf(near!, 3.5)).toBe(0);
  });

  it('gives no bound for a row with a derivative or an integral in it, or where the row has no value', () => {
    const [slope, area, root] = rowsOf(['derivative(x^2,x)', 'integral(x^2,0,1)+x', 'sqrt(x)']);
    expect(boundOf(slope!, 1)).toBeNull();
    expect(boundOf(area!, 1)).toBeNull();
    expect(boundOf(root!, -1)).toBeNull();
    expect(boundOf(root!, 2)).toBeGreaterThan(0);
  });

  it('spends one step a node from the budget it is given, and says when that runs out', () => {
    const [row] = rowsOf(['sin(pi/2-x)']);
    const budget = { remaining: 3 };
    const job = row!.rounding!(1, budget);
    let step = job.next();
    while (!step.done) step = job.next();
    expect(step.value).toMatchObject({ code: 'budgetExceeded' });
  });
});

interface Fraction { readonly n: bigint; readonly d: bigint }

const whole = (n: number): Fraction => ({ n: BigInt(n), d: 1n });
const add = (a: Fraction, b: Fraction): Fraction => ({ n: a.n * b.d + b.n * a.d, d: a.d * b.d });
const multiply = (a: Fraction, b: Fraction): Fraction => ({ n: a.n * b.n, d: a.d * b.d });
const divide = (a: Fraction, b: Fraction): Fraction => b.n < 0n
  ? { n: -a.n * b.d, d: -a.d * b.n }
  : { n: a.n * b.d, d: a.d * b.n };
const pow = (a: Fraction, n: number): Fraction => ({ n: a.n ** BigInt(n), d: a.d ** BigInt(n) });

function binaryFraction(value: number): Fraction {
  const bits = new DataView(new ArrayBuffer(8));
  bits.setFloat64(0, value);
  const word = bits.getBigUint64(0);
  const exponent = Number(word >> 52n & 2047n);
  const mantissa = (word & (2n ** 52n - 1n)) + (exponent === 0 ? 0n : 2n ** 52n);
  const signed = value < 0 ? -mantissa : mantissa;
  const shift = Math.max(1, exponent) - 1075;
  return shift >= 0 ? { n: signed << BigInt(shift), d: 1n } : { n: signed, d: 1n << BigInt(-shift) };
}

function coversExact(row: PlottableFunction, x: number, exact: Fraction): void {
  const bound = boundOf(row, x, true);
  if (typeof bound !== 'number') throw new Error(`No bound for ${row.text} at ${x}`);
  const computed = binaryFraction(value(row, x));
  const difference = computed.n * exact.d - exact.n * computed.d;
  const allowance = binaryFraction(bound);
  expect((difference < 0n ? -difference : difference) * allowance.d <= allowance.n * computed.d * exact.d,
    `${row.text} at ${x}, bound ${bound}`).toBe(true);
}

it('covers the reciprocal exponent and inversion in nthroot', () => {
  const [root, inverse] = rowsOf(['nthroot(-1000000,3)+100', 'nthroot(-1000000,-3)']);
  coversExact(root!, 0, whole(0));
  coversExact(inverse!, 0, divide(whole(-1), whole(100)));
});

it.each([1, 2, 4, 5])('covers the power %s/3 of a base that can round through zero', numerator => {
  const [row] = rowsOf([`(x^3-3*x^2+3*x-1)^(${numerator}/3)`]);
  for (const offset of [-1024, -7, -1, 0, 1, 7, 1024]) {
    const x = 1 + offset / 2 ** 24;
    coversExact(row!, x, pow(add(binaryFraction(x), whole(-1)), numerator));
  }
});

it('does not use rounded integers to certify an odd-denominator power', () => {
  const [real, uncertain] = rowsOf(['x^(4/3)', 'x^(4/3.00000000000000001)']);
  expect(boundOf(real!, -1, true)).toBeLessThan(1e-15);
  expect(boundOf(uncertain!, -1, true)).toBe(Infinity);
});

it('carries distinct decimal errors through a subtraction even when the stored values are equal', () => {
  const [row] = rowsOf(['max(x,0.1)-0.10000000000000001']);
  coversExact(row!, -1, { n: -1n, d: 10n ** 17n });
});

it('bounds polynomial and rational rounding against exact fractions', () => {
  let seed = 0x3f970d9a;
  const random = (): number => {
    seed = (Math.imul(1664525, seed) + 1013904223) >>> 0;
    return seed;
  };
  const expanded = [
    'x^2-2*x+1', 'x^3-3*x^2+3*x-1',
    'x^4-4*x^3+6*x^2-4*x+1', 'x^5-5*x^4+10*x^3-10*x^2+5*x-1',
  ];
  const rows = rowsOf(expanded);
  for (let i = 0; i < 300; i += 1) {
    const x = 1 + ((random() % 2048) - 1024) / 2 ** (18 + i % 35);
    const exact = binaryFraction(x);
    for (const [index, row] of rows.entries()) coversExact(row, x, pow(add(exact, whole(-1)), index + 2));

    const a = (random() % 2001) - 1000, b = (random() % 2001) - 1000, c = random() % 700 + 1;
    const polynomial = add(add(multiply(whole(a), pow(exact, 4)), multiply(whole(b), exact)), whole(-a - b));
    const divisor = add(pow(add(exact, whole(-1)), 2), divide(whole(c), whole(1000)));
    const [poly, ratio] = rowsOf([
      `${a}*x^4+(${b})*x+(${-a - b})`, `(${a}*x^4+(${b})*x+(${-a - b}))/((x-1)^2+${c}/1000)`,
    ]);
    coversExact(poly!, x, polynomial);
    coversExact(ratio!, x, divide(polynomial, divisor));
  }
  const cancellation = { n: 1n, d: 10n ** 16n };
  const [cancelled, squared, product, quotient, underflow] = rowsOf([
    '(1+1e-16)-1', '((1+1e-16)-1)^2', '((1+1e-16)-1)*((1+1e-16)-1)',
    '((1+1e-16)-1)/(2+1e-16)', '1e-200*1e-200',
  ]);
  coversExact(cancelled!, 0, cancellation);
  coversExact(squared!, 0, pow(cancellation, 2));
  coversExact(product!, 0, pow(cancellation, 2));
  coversExact(quotient!, 0, divide(cancellation, add(whole(2), cancellation)));
  coversExact(underflow!, 0, { n: 1n, d: 10n ** 400n });
});
