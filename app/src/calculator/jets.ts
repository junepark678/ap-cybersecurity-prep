import { BUILTINS, LOG_BASE, power, type Rational } from './functions';
import type { Angle } from './types';

/**
 * A function near one place as the numbers f, f', f''/2, f'''/6, ... there, each with a bound on its rounding error (#720).
 * Sums, products and the built-in functions make such numbers from such numbers by the rules every derivative follows, so
 * a slope is known to nearly the last digit, and how well it is known is known too. Only numbers are made: no expression is
 * rewritten. Where the rules do not hold (a corner, a jump, an edge of the domain) or could not tell, `UNSURE` is thrown.
 */

/** A number, and how far it can be from the one it stands for. */
export interface Near { readonly v: number; readonly e: number }

/** One number alone is a constant. */
export type Jet = readonly Near[];

/** Thrown where a jet cannot say. One object: it is thrown often, and nobody reads where from. */
export const UNSURE = new Error('unsure');

const HALF_ULP = Number.EPSILON / 2;
/** Closer to 0 than this, numbers begin to lose digits: they count as 0, with this for an error. */
export const SMALLEST = 1e-290;
/** Whole powers up to this one are products: they have a slope where the base is 0. */
const MOST_FACTORS = 64;

/** Whole numbers and short binary fractions of a middling size are exact, and so is what they add up and multiply to. */
const isShort = (v: number): boolean => Math.abs(v) < 2 ** 32 && Number.isInteger(v * 1024);

function near(v: number, e: number): Near {
  if (!Number.isFinite(v) || !Number.isFinite(e)) throw UNSURE;
  if (v !== 0 && Math.abs(v) < SMALLEST) return { v: 0, e: e + SMALLEST };
  return { v, e: e === 0 && isShort(v) ? 0 : e + HALF_ULP * Math.abs(v) };
}

/** A number as it was written or worked out: rounded once. */
export const written = (v: number): Near => near(v, 0);
export const ZERO: Near = written(0);
const ONE: Near = written(1);

const isZero = (a: Near): boolean => a.v === 0 && a.e === 0;
const isOne = (a: Near): boolean => a.v === 1 && a.e === 0;

function plus(a: Near, b: Near): Near {
  if (isZero(a)) return b;
  return isZero(b) ? a : near(a.v + b.v, a.e + b.e);
}

export function times(a: Near, b: Near): Near {
  if (isZero(a) || isOne(b)) return a;
  if (isZero(b) || isOne(a)) return b;
  const v = a.v * b.v;
  const lost = v === 0 && a.v !== 0 && b.v !== 0 ? SMALLEST : 0;
  return near(v, Math.abs(a.v) * b.e + Math.abs(b.v) * a.e + a.e * b.e + lost);
}

function over(a: Near, b: Near): Near {
  if (!(Math.abs(b.v) > 1000 * b.e)) throw UNSURE;
  if (isZero(a) || isOne(b)) return a;
  const v = a.v / b.v;
  return near(v, 1.01 * (a.e + Math.abs(v) * b.e) / Math.abs(b.v) + (v === 0 && a.v !== 0 ? SMALLEST : 0));
}

const at = (jet: Jet, index: number): Near => jet[index] ?? ZERO;
const longer = (a: Jet, b: Jet): Jet => (a.length > b.length ? a : b);
export const varies = (jet: Jet): boolean => jet.length > 1;

export const add = (a: Jet, b: Jet): Jet => longer(a, b).map((_, k) => plus(at(a, k), at(b, k)));
export const scale = (jet: Jet, by: Near): Jet => jet.map(entry => times(entry, by));
export const negative = (jet: Jet): Jet => jet.map(({ v, e }) => ({ v: 0 - v, e }));

export const multiply = (a: Jet, b: Jet): Jet => longer(a, b).map((_, k) => {
  let sum = ZERO;
  for (let i = Math.max(0, k - b.length + 1); i <= Math.min(k, a.length - 1); i += 1) sum = plus(sum, times(a[i]!, b[k - i]!));
  return sum;
});

export function divide(a: Jet, b: Jet): Jet {
  const quotient: Near[] = [];
  longer(a, b).forEach((_, k) => {
    let rest = at(a, k);
    for (let i = 1; i <= Math.min(k, b.length - 1); i += 1) rest = plus(rest, times(times(b[i]!, quotient[k - i]!), written(-1)));
    quotient.push(over(rest, b[0]!));
  });
  return quotient;
}

/** The slope of a jet, as a jet one shorter. */
export const slopes = (jet: Jet): Jet => (varies(jet) ? jet.slice(1).map((entry, k) => times(entry, written(k + 1))) : [ZERO]);

/** The jet that starts with `first` and has the slope `slope`, as long as `like`. */
export const from = (first: Near, slope: Jet, like: Jet): Jet => like.map((_, k) => (k === 0 ? first : over(at(slope, k - 1), written(k))));

/** `outer`, a jet about the first number of `inner`, at `inner`. */
export function compose(outer: Jet, inner: Jet): Jet {
  if (!varies(outer) || !varies(inner)) return [outer[0]!];
  const away = [ZERO, ...inner.slice(1)];
  let result: Jet = [at(outer, inner.length - 1)];
  for (let k = inner.length - 2; k >= 0; k -= 1) result = add(multiply(result, away), [at(outer, k)]);
  return result;
}

/** The slope of y = f(u) in u, from y and u; `turn` is one unit of the angle in radians. */
type Slope = (y: Jet, u: Jet, turn: Near, angle: Angle) => Jet;

const one: Jet = [ONE];
const square = (jet: Jet): Jet => multiply(jet, jet);
const above = (jet: Jet, by: number): Jet => add(jet, [written(by)]);
/** u² - 1 without the loss where u is near 1. */
const pastOne = (u: Jet): Jet => multiply(above(u, 1), above(u, -1));
const turned = (jet: Jet, turn: Near, sign = 1): Jet => scale(scale(jet, turn), written(sign));
const arc = (below: (u: Jet, angle: Angle) => Jet, sign: number): Slope => (_, u, turn, angle) => divide([written(sign)], turned(below(u, angle), turn));
const besideOne = (u: Jet, angle: Angle): Jet => lift('sqrt', negative(pastOne(u)), angle);
const beyondOne = (u: Jet, angle: Angle): Jet => multiply(size(u), lift('sqrt', pastOne(u), angle));
const overOne = (u: Jet): Jet => above(square(u), 1);

const SLOPES: ReadonlyMap<string, Slope> = new Map<string, Slope>([
  ['sqrt', y => divide(one, scale(y, written(2)))],
  ['exp', y => y],
  ['ln', (_, u) => divide(one, u)],
  ['log', (_, u) => divide(one, scale(u, written(Math.LN10)))],
  ['sin', (_, u, turn, angle) => turned(lift('cos', u, angle), turn)],
  ['cos', (_, u, turn, angle) => turned(lift('sin', u, angle), turn, -1)],
  ['tan', (y, _, turn) => turned(overOne(y), turn)],
  ['cot', (y, _, turn) => turned(overOne(y), turn, -1)],
  ['sec', (y, u, turn, angle) => turned(multiply(square(y), lift('sin', u, angle)), turn)],
  ['csc', (y, u, turn, angle) => turned(multiply(square(y), lift('cos', u, angle)), turn, -1)],
  ['asin', arc(besideOne, 1)],
  ['acos', arc(besideOne, -1)],
  ['atan', arc(overOne, 1)],
  ['acot', arc(overOne, -1)],
  ['asec', arc(beyondOne, 1)],
  ['acsc', arc(beyondOne, -1)]
]);

/** y = f(u) for the value `v` of f at the first number of u: each further number follows from the slope at those before it. */
function grow(v: number, u: Jet, slope: (y: Jet, u: Jet) => Jet): Jet {
  const place = u[0]!;
  const reach = place.e === 0 ? 0 : Math.abs(slope([near(v, 0)], [{ v: place.v, e: 0 }])[0]!.v) * place.e;
  // What the machine's own functions give can be a whole last digit off.
  const y: Near[] = [near(v, reach === 0 && isShort(v) ? 0 : 1.01 * reach + HALF_ULP * Math.abs(v))];
  for (let k = 1; k < u.length; k += 1) {
    const rise = multiply(slope(y, u.slice(0, k)), slopes(u));
    y.push(over(at(rise, k - 1), written(k)));
  }
  return y;
}

/** The built-in function `name` of one number. */
function lift(name: string, u: Jet, angle: Angle): Jet {
  const slope = SLOPES.get(name);
  if (!slope) throw UNSURE;
  const turn = angle === 'degrees' ? near(Math.PI / 180, 0) : ONE;
  return grow(BUILTINS.get(name)!.apply([u[0]!.v], angle), u, (y, x) => slope(y, x, turn, angle));
}

/** Whether a is above b (1), below (-1), or the same number (0). Unsure where one of them moves and they are too close to tell. */
export function compare(a: Jet, b: Jet): number {
  const gap = a[0]!.v - b[0]!.v;
  if ((varies(a) || varies(b)) && Math.abs(gap) <= a[0]!.e + b[0]!.e) throw UNSURE;
  return Math.sign(gap);
}

const size = (u: Jet): Jet => (compare(u, [ZERO]) < 0 ? negative(u) : u);

/** The larger of two (`side` 1) or the smaller (-1). */
const pick = (a: Jet, b: Jet, side: number): Jet => (compare(a, b) * side >= 0 ? a : b);

function wholePower(base: Jet, exponent: number): Jet {
  let result: Jet = one;
  for (let square = base, rest = exponent; rest > 0; rest = Math.floor(rest / 2)) {
    if (rest % 2 === 1) result = multiply(result, square);
    if (rest > 1) square = multiply(square, square);
  }
  return result;
}

/** u^p for a number p, where `v` is its value; `everywhere` says that a negative u has one too. */
function fixedPower(v: number, u: Jet, p: Near, everywhere: boolean): Jet {
  if (Number.isInteger(p.v) && Math.abs(p.v) <= MOST_FACTORS) return p.v < 0 ? divide(one, wholePower(u, -p.v)) : wholePower(u, p.v);
  // 0 to a power above the last slope asked for: all of them are 0.
  if (everywhere && isZero(u[0]!) && p.v > u.length - 1) return u.map(() => ZERO);
  const [first, ...rest] = grow(v, u, (y, x) => multiply([p], divide(y, x)));
  const exponent = p.e === 0 || v === 0 ? 0 : Math.abs(v * Math.log(Math.abs(u[0]!.v))) * p.e;
  return [{ v, e: first!.e + exponent }, ...rest];
}

export function raise(base: Jet, exponent: Jet, ratio: Rational | null): Jet {
  if (!varies(exponent)) {
    const p = ratio ? over(written(ratio.numerator), written(ratio.denominator)) : exponent[0]!;
    return fixedPower(power(base[0]!.v, exponent[0]!.v, ratio), base, p, Number.isInteger(p.v) || (ratio?.denominator ?? 0) % 2 === 1);
  }
  return lift('exp', multiply(exponent, lift('ln', base, 'radians')), 'radians');
}

const total = (list: readonly Jet[]): Jet => list.reduce(add);

/** A call of the built-in function `name`. */
export function call(name: string, args: readonly Jet[], angle: Angle): Jet {
  const [u, by] = args as [Jet, Jet | undefined];
  if (name === 'abs') return size(u);
  if (name === 'max' || name === 'min') return args.reduce((a, b) => pick(a, b, name === 'max' ? 1 : -1));
  if (name === 'mean') return divide(total(args), [written(args.length)]);
  if (name === LOG_BASE) return divide(lift('ln', u, angle), lift('ln', by!, angle));
  if (SLOPES.has(name)) return lift(name, u, angle);
  const v = BUILTINS.get(name)!.apply(args.map(arg => arg[0]!.v), angle);
  if (args.every(arg => !varies(arg))) return [near(v, args.reduce((e, arg) => e + arg[0]!.e, HALF_ULP * Math.abs(v)))];
  if (name === 'nthroot' && !varies(by!)) return fixedPower(v, u, over(ONE, by![0]!), false);
  if (name === 'floor' && Math.abs(u[0]!.v - Math.round(u[0]!.v)) > u[0]!.e) return [written(v)];
  throw UNSURE;
}
