import type { Node, NumberNode } from '../ast';
import { MathFailure } from '../errors';
import { literalRatio, type Binding, type Budget } from '../evaluator';
import { BUILTINS, CONSTANTS, factorial, LOG_BASE, power } from '../functions';
import type { Angle } from '../types';

/**
 * How far one evaluation of a row can be from the row's exact value, through rounding alone: running error analysis, to first
 * order (#460 review, round 5). Each value the evaluation works with carries a bound on its own error. A literal or a constant
 * starts with half a unit of its own rounding; x starts exact; a value another row defines starts with that row's bound. Each
 * operation then carries its operands' errors through its partial derivatives (a sum adds them, a product weights each by the
 * other operand, sin weights its argument's by |cos|, exp by its result, ln divides by its argument) and adds one unit of
 * rounding of its own result: `U`, twice what a correctly rounded operation can lose, so a library function within an ulp is
 * covered too. An operation that cannot round (a sign, abs, floor, min, max) adds none. The bound covers the rounding of every
 * internal argument, not only the output: `sin(pi/2 - x)` near a zero of cos carries the rounding of pi/2 and of the
 * subtraction, which is far larger than its value there.
 *
 * Where a root's slope is infinite (sqrt or nthroot of an inexact 0), the root of the error bounds it instead: sqrt(0 + e) is at
 * most sqrt(e). The root search uses the certified mode, which keeps higher-order terms or bounds the slope on the
 * whole operand interval. Both modes allow for library rounding. The certified walk returns Infinity when rounding may
 * place a power outside its real domain. Null means no bound is available, for example with a derivative or an integral,
 * the factorial of an inexact number, asin or acos of an inexact +/-1, or a failure.
 */

/** One unit of rounding: 2^-52. */
const U = Number.EPSILON;

/** Most syntax nodes one bound may visit, user-function bodies included, before it gives up (null): a few rows' worth. */
const MAX_VISITS = 1024;

/** A value and a bound on its error. */
export interface Bounded { readonly value: number; readonly error: number; readonly source?: number }

/** What the rows a function names stand for: their bindings, and for a value, the bound on its own rounding (null: none). */
export interface Names {
  readonly binding: (name: string) => Binding | undefined;
  readonly error: (name: string) => number | null | undefined;
}

const ONE: Bounded = { value: 1, error: 0 };

interface Frame { readonly name: string; readonly bound: Bounded; readonly parent: Frame | null }

class Stop {
  constructor(readonly budget: boolean, readonly domain?: 'uncertain' | 'outside') {}
}

/**
 * The bound on the rounding in `body` evaluated with `parameter` = x (null for a bare value), the way the evaluator computes it:
 * 'budget' when `budget` runs out first (one step a node visited, as for an evaluation), null where there is none.
 * With `checkOutside`, -Infinity certifies that x is outside the real domain of a row that is itself a positive power.
 */
export function roundingOf(
  body: Node, parameter: string | null, x: number, names: Names, angle: Angle, budget: Budget, certified = false, checkOutside = false
): number | null | 'budget' {
  let visits = 0;
  // Intern the origin of inexact values so subtracting the same real value cancels its common error.
  // Exact operands are identified by value, including a floor that has already settled on an integer.
  const sources = certified ? new Map<string, number>() : null;
  const track = (result: Bounded, operation: string, operands: readonly Bounded[] = []): Bounded => {
    if (!sources || result.error === 0 || result.source !== undefined) return result;
    const key = operation + ':' + operands.map(arg => arg.source === undefined ? String(arg.value) : '#' + arg.source).join(',');
    let source = sources.get(key);
    if (source === undefined) {
      source = sources.size;
      sources.set(key, source);
    }
    return { ...result, source };
  };
  const visit = (node: Node, scope: Frame | null): Bounded => {
    if (budget.remaining <= 0) throw new Stop(true);
    if ((visits += 1) > MAX_VISITS) throw new Stop(false);
    budget.remaining -= 1;
    switch (node.type) {
      case 'number': {
        if (!certified) return exactly(node.value, Number.isInteger(node.value) ? 0 : U / 2 * Math.abs(node.value));
        const { key, error } = decimalLiteral(node);
        return track(exactly(node.value, error), 'literal ' + key);
      }
      case 'name': {
        for (let frame = scope; frame; frame = frame.parent) if (frame.name === node.name) return frame.bound;
        const constant = CONSTANTS.get(node.name);
        if (constant !== undefined) return track(exactly(constant, U / 2 * Math.abs(constant)), 'constant ' + node.name);
        const binding = names.binding(node.name);
        const error = names.error(node.name);
        if (binding?.kind !== 'value' || error === null || (certified && error === undefined)) throw new Stop(false);
        if (error === Infinity) throw new Stop(false, 'uncertain');
        return track(exactly(binding.value, error ?? U * Math.abs(binding.value)), 'name ' + node.name);
      }
      case 'unary': {
        const operand = visit(node.operand, scope);
        return node.op === '-' ? track(exactly(-operand.value, operand.error), 'negate', [operand]) : operand;
      }
      case 'factorial': {
        const operand = visit(node.operand, scope);
        if (operand.error > 0) throw new Stop(false);
        const value = factorial(operand.value);
        return track(exactly(value, Math.max(1, operand.value - 1) * U * Math.abs(value)), 'factorial', [operand]);
      }
      case 'binary': {
        const left = visit(node.left, scope), right = visit(node.right, scope);
        const exponent = node.op === '^' ? node.right : null;
        // A power in a larger expression can end where the expression's limit is nonzero.
        if (checkOutside && node === body && exponent && left.value < -left.error &&
            right.value > 0 && Math.abs(right.value - Math.round(right.value)) > right.error) {
          const ratio = literalRatio(exponent);
          if (!ratio || ratio.denominator % 2 === 0) throw new Stop(false, 'outside');
        }
        return certified ? track(binary(node.op, left, right, exponent), node.op, [left, right]) :
          estimatedBinary(node.op, left, right, exponent);
      }
      // A piecewise function picks a piece by comparing, and a sum adds terms it evaluates itself: no bound is given for either (#363).
      case 'piecewise': throw new Stop(false);
      case 'call': {
        if (node.name === 'derivative' || node.name === 'integral' || node.name === 'sum') throw new Stop(false);
        const args = node.args.map(arg => visit(arg, scope));
        if (BUILTINS.has(node.name)) {
          const call = (name: string, of = args): Bounded => (certified ? builtin : estimatedBuiltin)(name, of, angle);
          const over = (above: Bounded, below: Bounded): Bounded => (certified ? binary : estimatedBinary)('/', above, below, null);
          // sec, csc, cot and their inverses are worked out from the others.
          const made = node.name === 'sec' ? over(ONE, call('cos')) : node.name === 'csc' ? over(ONE, call('sin')) : node.name === 'cot' ? over(call('cos'), call('sin'))
            : node.name === 'asec' ? call('acos', [over(ONE, args[0]!)]) : node.name === 'acsc' ? call('asin', [over(ONE, args[0]!)]) : call(node.name);
          return track(made, node.name, args);
        }
        const binding = names.binding(node.name);
        if (binding?.kind !== 'function' || args.length !== 1) throw new Stop(false);
        return visit(binding.body, { name: binding.parameter, bound: args[0]!, parent: null });
      }
    }
  };
  try {
    const result = visit(body, parameter === null ? null : { name: parameter, bound: { value: x, error: 0 }, parent: null });
    return Number.isFinite(result.error) ? result.error : null;
  } catch (error) {
    if (error instanceof Stop) {
      if (error.budget) return 'budget';
      if (error.domain === 'uncertain') return Infinity;
      return error.domain === 'outside' ? -Infinity : null;
    }
    // A domain failure: the evaluation fails there too, so there is nothing to bound.
    if (error instanceof MathFailure) return null;
    throw error;
  }
}

/** A finite value with its error; a value the evaluator would reject stops the bound. */
function exactly(value: number, error: number): Bounded {
  if (!Number.isFinite(value) || !Number.isFinite(error)) throw new Stop(false);
  return { value, error };
}

const decimals = new WeakMap<NumberNode, { readonly key: string; readonly error: number }>();

/** Normalize the written decimal before using it as provenance. Equal doubles can represent distinct decimals. */
function decimalLiteral(node: NumberNode): { readonly key: string; readonly error: number } {
  const { value, literal } = node;
  if (literal === undefined) return { key: '', error: 0 };
  const cached = decimals.get(node);
  if (cached) return cached;
  const [mantissa, exponent = '0'] = literal.split(/[eE]/);
  const [whole, fractional = ''] = mantissa!.split('.');
  const digits = (whole + fractional).replace(/^0+/, '');
  const coefficient = digits.replace(/0+$/, '');
  const decimalExponent = Number(exponent);
  const shift = decimalExponent + (digits.length - coefficient.length - fractional.length);
  const normalized = Number.isSafeInteger(decimalExponent) && Number.isSafeInteger(shift);
  // Small dyadic decimals, including integer coefficients, are exactly representable.
  const exact = !coefficient || (normalized && (shift >= 0 ? Number.isSafeInteger(value) :
    shift >= -15 && Number.isSafeInteger(Number(coefficient)) && Number(coefficient) % 5 ** -shift === 0));
  const result = {
    key: normalized ? `${coefficient}e${shift}` : literal,
    error: exact ? 0 : U / 2 * (1 + U) * Math.abs(value) + Number.MIN_VALUE,
  };
  decimals.set(node, result);
  return result;
}

const exactLiteral = (node: NumberNode): boolean => decimalLiteral(node).error === 0;

function binary(op: '+' | '-' | '*' | '/' | '^', left: Bounded, right: Bounded, exponent: Node | null): Bounded {
  const l = left.value, r = right.value;
  switch (op) {
    case '+':
    case '-': {
      const signed = op === '+' ? r : -r;
      const value = l + signed;
      if (op === '-' && left.source !== undefined && left.source === right.source) return exactly(value, Math.abs(value));
      const tail = value - l;
      // TwoSum recovers the rounding residual, including under cancellation.
      const residual = (l - (value - tail)) + (signed - tail);
      return exactly(value, inflate(left.error + right.error + Math.abs(residual)));
    }
    case '*': {
      const carried = (Math.abs(r) + right.error) * left.error + Math.abs(l) * right.error;
      return rounded(l * r, carried, (left.error === 0 && right.error === 0) &&
        (l === 0 || r === 0 || safeIntegerProduct(l, r) ||
        Math.abs(l * r) >= 2 ** -1022 && (powerOfTwo(l) || powerOfTwo(r))));
    }
    case '/': {
      const denominator = (Math.abs(r) - right.error) * (1 - U);
      if (!(denominator > 0)) throw new Stop(false);
      const value = l / r;
      const carried = (left.error + (Math.abs(value) * (1 + U) + Number.MIN_VALUE) * right.error) / denominator;
      const exact = l === 0 || ((safeIntegerProduct(value, r) || powerOfTwo(r) && Math.abs(value) >= 2 ** -1022) && value * r === l);
      return rounded(value, carried, exact && left.error === 0 && right.error === 0);
    }
    case '^': {
      const ratio = exponent ? literalRatio(exponent) : null;
      const value = power(l, r, ratio);
      const e = left.error;
      const integer = right.error === 0 && Number.isInteger(r);
      if (integer && r >= 0) {
        // The mean-value bound for (|l|+e)^r - |l|^r avoids subtracting nearly equal powers.
        const carried = r === 0 || e === 0 ? 0 : r * Math.pow((Math.abs(l) + e) * (1 + U), r - 1) * e;
        const exact = r === 0 || (e === 0 && (r === 1 || l === 0 || Math.abs(l) === 1 ||
          (r === 2 && safeIntegerProduct(l, l))));
        return rounded(value, carried, exact);
      }
      if ((l <= e || (r > 0 && r < 1)) &&
          (integer || (exponent && ratio && ratio.denominator % 2 === 1 && literalRatio(exponent, exactLiteral)))) {
        // Odd-denominator powers are real on either side. A negative exponent still has a pole at zero.
        if (r < 0 && Math.abs(l) <= e) throw new Stop(false, 'uncertain');
        const p = l < 0 && ratio && !Number.isInteger(r) ? ratio.numerator / ratio.denominator : r;
        return rounded(value, rootPowerError(Math.abs(l), e, p, right.error + Math.abs(p - r)), e === 0 && l === 0);
      }
      if (e === 0 && right.error === 0) return rounded(value, 0);
      if (l === 0 && e === 0 && r > right.error) return exactly(0, 0);
      if (l - e <= 0) throw new Stop(false, 'uncertain');
      const low = (l - e) * (1 - U), high = (l + e) * (1 + U);
      const rLow = (r - right.error) - U * Math.abs(r - right.error);
      const rHigh = (r + right.error) + U * Math.abs(r + right.error);
      const upper = Math.max(low ** rLow, low ** rHigh, high ** rLow, high ** rHigh) * (1 + 4 * U);
      return rounded(value, Math.max(Math.abs(rLow), Math.abs(rHigh)) * upper / low * e +
        Math.max(Math.abs(Math.log(low)), Math.abs(Math.log(high))) * upper * right.error);
    }
  }
}

const powerOfTwo = (value: number): boolean =>
  Math.abs(value) > 0 && 2 ** Math.floor(Math.log2(Math.abs(value))) === Math.abs(value);

const safeIntegerProduct = (l: number, r: number): boolean =>
  Number.isSafeInteger(l) && Number.isSafeInteger(r) && Number.isSafeInteger(l * r);

const inflate = (error: number): number => error === 0 ? 0 : error * (1 + 8 * U) + Number.MIN_VALUE;

const rounded = (value: number, carried: number, exact = false): Bounded =>
  exactly(value, inflate(carried + (exact ? 0 : U * Math.abs(value) + Number.MIN_VALUE)));

/** Carry errors for a real power. Sublinear powers have a Hölder bound even across zero. */
function rootPowerError(a: number, e: number, p: number, pError: number): number {
  const pLow = (p - pError) - (pError === 0 ? 0 : U * Math.abs(p - pError));
  const pHigh = (p + pError) + (pError === 0 ? 0 : U * Math.abs(p + pError));
  const raised = (x: number): number => Math.max(x ** pLow, x ** pHigh);
  const exponentError = a === 0 || pError === 0 ? 0 : raised(a) * Math.abs(Math.log(a)) * pError;
  if (e === 0) return exponentError;
  const low = Math.max(0, (a - e) * (1 - U));
  if (pLow < 0 && low === 0) throw new Stop(false);
  const high = (a + e) * (1 + U);
  const magnitude = Math.max(Math.abs(pLow), Math.abs(pHigh));
  const slopeAt = (x: number): number => x > 0 ? magnitude * raised(x) / x : pLow < 1 ? Infinity : pLow === 1 ? magnitude : 0;
  const slope = pLow >= 1 ? slopeAt(high) : pHigh <= 1 ? slopeAt(low) : Math.max(slopeAt(low), slopeAt(high));
  const acrossZero = pLow <= 0 ? Infinity : pHigh <= 1 ? raised(e) * 2 ** (1 - pLow) : raised(high) + raised(a);
  return exponentError + Math.min(slope * e, acrossZero);
}

function builtin(name: string, args: readonly Bounded[], angle: Angle): Bounded {
  const value = BUILTINS.get(name)!.apply(args.map(arg => arg.value), angle);
  const [first] = args;
  const a = first?.value ?? 0;
  const e = first?.error ?? 0;
  // Degree mode: the derivative is in radians per degree, and turning the reduced angle into radians rounds it once more.
  const perUnit = angle === 'degrees' ? Math.PI / 180 : 1;
  const turned = angle === 'degrees' ? 2 * U * Math.abs(reducedRadians(a)) : 0;
  switch (name) {
    case 'sqrt': return rounded(value, e === 0 ? 0 : Math.min(Math.sqrt(e), e / value), e === 0 && safeIntegerProduct(value, value) && value * value === a);
    case 'nthroot': {
      const n = args[1]!;
      if (n.error > 0) throw new Stop(false);
      const p = 1 / n.value;
      // Enclose the real exponent around the rounded reciprocal used by pow and by the slope bound.
      const pError = powerOfTwo(n.value) ? 0 : U / 2 * (1 + U) * Math.abs(p);
      const inverseRounding = n.value < 0 ? 2 * U * Math.abs(value) : 0;
      return rounded(value, rootPowerError(Math.abs(a), e, p, pError) + inverseRounding,
        e === 0 && (a === 0 || Math.abs(a) === 1) && n.value > 0);
    }
    // A sign is changed exactly: the error carries over, and there is no rounding of its own.
    case 'abs': return a >= e ? first! : exactly(value, e);
    case 'exp': return rounded(value, Math.abs(value) * Math.exp(e) * e, a === 0 && e === 0);
    case 'ln': return rounded(value, e === 0 ? 0 : e / Math.max(0, (a - e) * (1 - U)), a === 1 && e === 0);
    case 'log': return rounded(value, e === 0 ? 0 : e / (Math.max(0, (a - e) * (1 - U)) * Math.LN10), a === 1 && e === 0);
    // ln x / ln b: each logarithm rounds, then the quotient. A base that is not exact gets no bound.
    case LOG_BASE: {
      const base = args[1]!;
      if (base.error > 0) throw new Stop(false);
      const scale = Math.abs(Math.log(base.value));
      return rounded(value, (e === 0 ? 0 : e / (Math.max(0, (a - e) * (1 - U)) * scale)) + 4 * U * Math.abs(value), a === 1 && e === 0);
    }
    case 'sin': return rounded(value, perUnit * (Math.abs(Math.cos(a * perUnit)) + perUnit * e + turned) * e + turned, a === 0 && e === 0);
    case 'cos': return rounded(value, perUnit * (Math.abs(Math.sin(a * perUnit)) + perUnit * e + turned) * e + turned, a === 0 && e === 0);
    case 'tan': {
      const displacement = perUnit * e + turned;
      if (displacement >= Math.PI / 2) throw new Stop(false);
      const t = Math.tan(displacement) * (1 + 4 * U);
      const magnitude = Math.abs(value) * (1 + 4 * U);
      return rounded(value, t * (1 + magnitude * magnitude) / Math.max(0, 1 - magnitude * t), a === 0 && e === 0);
    }
    case 'asin':
    case 'acos': {
      const limit = (Math.abs(a) + e) * (1 + U);
      const slope = Math.sqrt(Math.max(0, (1 - limit) * (1 + limit)));
      if (slope === 0 && e > 0) throw new Stop(false);
      return rounded(value, (slope === 0 ? 0 : e / slope / perUnit) + (angle === 'degrees' ? U * Math.abs(value) : 0), name === 'asin' && a === 0 && e === 0);
    }
    case 'atan': return rounded(value, e / (1 + Math.max(0, (Math.abs(a) - e) * (1 - U)) ** 2) / perUnit + (angle === 'degrees' ? U * Math.abs(value) : 0), a === 0 && e === 0);
    // A step: a whole number, exact, unless a step lies within its argument's error. The exact argument is in [a - e, a + e], so
    // the exact floor and this one are both between the floors of its ends: off by at most their difference (1 within e < 1 of a
    // whole number, more where e is larger: floor(10(x/0.07 - floor(x/0.07))) at x = 7 is 9 where it should be 0).
    case 'floor': return exactly(value, e === 0 ? 0 : Math.max(Math.floor(a + e + U * Math.abs(a + e)) - value, value - Math.floor(a - e - U * Math.abs(a - e))));
    // A selector returns one of its arguments unchanged, so it carries that argument's error and adds none: max(1, x) where it is
    // 1 is exact. Where another argument is within both errors of the one returned, the exact pick may be that one instead, and
    // the bound is the larger of their errors (min and max move no further than their arguments do).
    case 'min':
    case 'max': {
      const picked = args.find(arg => arg.value === value)!;
      const possible = args.filter(arg => Math.abs(arg.value - value) <= (arg.error + picked.error) * (1 + 4 * U));
      return possible.length === 1 ? picked : exactly(value, Math.max(...possible.map(arg => arg.error)));
    }
    default: throw new Stop(false);
  }
}

// The sampler and intersection search retain their existing rounding estimates.
function estimatedBinary(op: '+' | '-' | '*' | '/' | '^', left: Bounded, right: Bounded, exponent: Node | null): Bounded {
  const l = left.value, r = right.value;
  switch (op) {
    case '+': return estimatedRounded(l + r, left.error + right.error);
    case '-': return estimatedRounded(l - r, left.error + right.error);
    case '*': return estimatedRounded(l * r, Math.abs(r) * left.error + Math.abs(l) * right.error);
    case '/':
      if (r === 0) throw new Stop(false);
      return estimatedRounded(l / r, left.error / Math.abs(r) + Math.abs(l) * right.error / (r * r));
    case '^': {
      const value = power(l, r, exponent ? literalRatio(exponent) : null);
      let error = U * Math.abs(value); // Math.pow is within about an ulp: one more unit than a basic operation
      if (left.error > 0) {
        if (l !== 0) error += Math.abs(r * value / l) * left.error;
        else if (r === 1) error += left.error;
        else if (r < 1) error += Math.pow(left.error, r); // r > 0 here: 0 to a negative power fails
      }
      if (right.error > 0 && value !== 0) {
        if (l < 0) throw new Stop(false); // a negative base needs an exact whole exponent
        error += Math.abs(Math.log(l) * value) * right.error;
      }
      return estimatedRounded(value, error);
    }
  }
}

/** The result of one operation, with the error carried in plus one unit of its own rounding. */
const estimatedRounded = (value: number, carried: number): Bounded => exactly(value, carried + U * Math.abs(value));

function estimatedBuiltin(name: string, args: readonly Bounded[], angle: Angle): Bounded {
  const value = BUILTINS.get(name)!.apply(args.map(arg => arg.value), angle);
  const [first] = args;
  const a = first?.value ?? 0;
  const e = first?.error ?? 0;
  // Degree mode: the derivative is in radians per degree, and turning the reduced angle into radians rounds it once more.
  const perUnit = angle === 'degrees' ? Math.PI / 180 : 1;
  const turned = angle === 'degrees' ? 2 * U * Math.abs(reducedRadians(a)) : 0;
  switch (name) {
    case 'sqrt': return estimatedRounded(value, value > 0 ? e / (2 * value) : Math.sqrt(e));
    case 'nthroot': {
      const n = args[1]!;
      if (n.error > 0) throw new Stop(false);
      return estimatedRounded(value, a !== 0 ? Math.abs(value / (n.value * a)) * e : Math.pow(e, 1 / Math.abs(n.value)));
    }
    // A sign is changed exactly: the error carries over, and there is no rounding of its own.
    case 'abs': return exactly(value, e);
    case 'exp': return estimatedRounded(value, Math.abs(value) * e);
    case 'ln': return estimatedRounded(value, e / Math.abs(a));
    case 'log': return estimatedRounded(value, e / (Math.abs(a) * Math.LN10));
    case LOG_BASE: {
      const base = args[1]!;
      if (base.error > 0) throw new Stop(false);
      return estimatedRounded(value, e / (Math.abs(a * Math.log(base.value))) + 2 * U * Math.abs(value));
    }
    case 'sin': return estimatedRounded(value, perUnit * Math.abs(Math.cos(a * perUnit)) * e + turned);
    case 'cos': return estimatedRounded(value, perUnit * Math.abs(Math.sin(a * perUnit)) * e + turned);
    case 'tan': return estimatedRounded(value, (1 + value * value) * (perUnit * e + turned));
    case 'asin':
    case 'acos': {
      const slope = Math.sqrt(1 - a * a);
      if (slope === 0 && e > 0) throw new Stop(false);
      return estimatedRounded(value, (slope === 0 ? 0 : e / slope / perUnit) + (angle === 'degrees' ? U * Math.abs(value) : 0));
    }
    case 'atan': return estimatedRounded(value, e / (1 + a * a) / perUnit + (angle === 'degrees' ? U * Math.abs(value) : 0));
    // A step: a whole number, exact, unless a step lies within its argument's error. The exact argument is in [a - e, a + e], so
    // the exact floor and this one are both between the floors of its ends: off by at most their difference (1 within e < 1 of a
    // whole number, more where e is larger: floor(10(x/0.07 - floor(x/0.07))) at x = 7 is 9 where it should be 0).
    case 'floor': return exactly(value, e === 0 ? 0 : Math.floor(a + e) - Math.floor(a - e));
    // A selector returns one of its arguments unchanged, so it carries that argument's error and adds none: max(1, x) where it is
    // 1 is exact. Where another argument is within both errors of the one returned, the exact pick may be that one instead, and
    // the bound is the larger of their errors (min and max move no further than their arguments do).
    case 'min':
    case 'max': {
      const picked = args.find(arg => arg.value === value)!;
      return exactly(value, Math.max(...args.filter(arg => Math.abs(arg.value - value) <= arg.error + picked.error).map(arg => arg.error)));
    }
    default: throw new Stop(false);
  }
}

/** The angle, in radians, that degree mode hands to the library after taking out whole quarter turns: at most pi/4. */
function reducedRadians(degrees: number): number {
  const signed = degrees % 360;
  return (signed - 90 * Math.round(signed / 90)) * Math.PI / 180;
}
