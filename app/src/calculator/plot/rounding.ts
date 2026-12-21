import type { Node } from '../ast';
import { MathFailure } from '../errors';
import { literalRatio, type Binding, type Budget } from '../evaluator';
import { BUILTINS, CONSTANTS, factorial, power } from '../functions';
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
 * most sqrt(e). There is no bound (null) where the row is not computed by rounding alone or first order says nothing: a
 * derivative or an integral (numeric, with errors of their own), the factorial of an inexact number, a negative base to an
 * inexact power, asin or acos of an inexact +/-1, or a failure.
 */

/** One unit of rounding: 2^-52. */
const U = Number.EPSILON;

/** Most syntax nodes one bound may visit, user-function bodies included, before it gives up (null): a few rows' worth. */
const MAX_VISITS = 1024;

/** A value and a bound on its error. */
export interface Bounded { readonly value: number; readonly error: number }

/** What the rows a function names stand for: their bindings, and for a value, the bound on its own rounding (null: none). */
export interface Names {
  readonly binding: (name: string) => Binding | undefined;
  readonly error: (name: string) => number | null | undefined;
}

interface Frame { readonly name: string; readonly bound: Bounded; readonly parent: Frame | null }

/** Why a walk stopped: the budget ran out, or there is no bound to give. */
class Stop {
  constructor(readonly budget: boolean) {}
}

/**
 * The bound on the rounding in `body` evaluated with `parameter` = x (null for a bare value), the way the evaluator computes it:
 * 'budget' when `budget` runs out first (one step a node visited, as for an evaluation), null where there is none.
 */
export function roundingOf(
  body: Node, parameter: string | null, x: number, names: Names, angle: Angle, budget: Budget
): number | null | 'budget' {
  let visits = 0;
  const visit = (node: Node, scope: Frame | null): Bounded => {
    if (budget.remaining <= 0) throw new Stop(true);
    if ((visits += 1) > MAX_VISITS) throw new Stop(false);
    budget.remaining -= 1;
    switch (node.type) {
      case 'number':
        return exactly(node.value, Number.isInteger(node.value) ? 0 : U / 2 * Math.abs(node.value));
      case 'name': {
        for (let frame = scope; frame; frame = frame.parent) if (frame.name === node.name) return frame.bound;
        const constant = CONSTANTS.get(node.name);
        if (constant !== undefined) return exactly(constant, U / 2 * Math.abs(constant));
        const binding = names.binding(node.name);
        const error = names.error(node.name);
        if (binding?.kind !== 'value' || error === null) throw new Stop(false);
        return exactly(binding.value, error ?? U * Math.abs(binding.value));
      }
      case 'unary': {
        const operand = visit(node.operand, scope);
        return node.op === '-' ? { value: -operand.value, error: operand.error } : operand;
      }
      case 'factorial': {
        const operand = visit(node.operand, scope);
        if (operand.error > 0) throw new Stop(false);
        const value = factorial(operand.value);
        return exactly(value, Math.max(1, operand.value - 1) * U * Math.abs(value));
      }
      case 'binary':
        return binary(node.op, visit(node.left, scope), visit(node.right, scope), node.op === '^' ? node.right : null);
      case 'call': {
        if (node.name === 'derivative' || node.name === 'integral') throw new Stop(false);
        const args = node.args.map(arg => visit(arg, scope));
        if (BUILTINS.has(node.name)) return builtin(node.name, args, angle);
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
    if (error instanceof Stop) return error.budget ? 'budget' : null;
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

function binary(op: '+' | '-' | '*' | '/' | '^', left: Bounded, right: Bounded, exponent: Node | null): Bounded {
  const l = left.value, r = right.value;
  const exactIntegers = left.error === 0 && right.error === 0 && Number.isSafeInteger(l) && Number.isSafeInteger(r);
  const integerResult = (value: number, carried: number): Bounded =>
    exactIntegers && Number.isSafeInteger(value) ? exactly(value, 0) : rounded(value, carried);
  switch (op) {
    case '+': return integerResult(l + r, left.error + right.error);
    case '-': return integerResult(l - r, left.error + right.error);
    case '*': return integerResult(l * r, Math.abs(r) * left.error + Math.abs(l) * right.error);
    case '/':
      if (r === 0) throw new Stop(false);
      return rounded(l / r, left.error / Math.abs(r) + Math.abs(l) * right.error / (r * r));
    case '^': {
      const value = power(l, r, exponent ? literalRatio(exponent) : null);
      if (exactIntegers && r >= 0 && r <= 53 && Number.isSafeInteger(value) && BigInt(l) ** BigInt(r) === BigInt(value)) {
        return exactly(value, 0);
      }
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
      return rounded(value, error);
    }
  }
}

/** The result of one operation, with the error carried in plus one unit of its own rounding. */
const rounded = (value: number, carried: number): Bounded => exactly(value, carried + U * Math.abs(value));

function builtin(name: string, args: readonly Bounded[], angle: Angle): Bounded {
  const value = BUILTINS.get(name)!.apply(args.map(arg => arg.value), angle);
  const [first] = args;
  const a = first?.value ?? 0;
  const e = first?.error ?? 0;
  // Degree mode: the derivative is in radians per degree, and turning the reduced angle into radians rounds it once more.
  const perUnit = angle === 'degrees' ? Math.PI / 180 : 1;
  const turned = angle === 'degrees' ? 2 * U * Math.abs(reducedRadians(a)) : 0;
  switch (name) {
    case 'sqrt': return rounded(value, value > 0 ? e / (2 * value) : Math.sqrt(e));
    case 'nthroot': {
      const n = args[1]!;
      if (n.error > 0) throw new Stop(false);
      return rounded(value, a !== 0 ? Math.abs(value / (n.value * a)) * e : Math.pow(e, 1 / Math.abs(n.value)));
    }
    // A sign is changed exactly: the error carries over, and there is no rounding of its own.
    case 'abs': return exactly(value, e);
    case 'exp': return rounded(value, Math.abs(value) * e);
    case 'ln': return rounded(value, e / Math.abs(a));
    case 'log': return rounded(value, e / (Math.abs(a) * Math.LN10));
    case 'sin': return rounded(value, perUnit * Math.abs(Math.cos(a * perUnit)) * e + turned);
    case 'cos': return rounded(value, perUnit * Math.abs(Math.sin(a * perUnit)) * e + turned);
    case 'tan': return rounded(value, (1 + value * value) * (perUnit * e + turned));
    case 'asin':
    case 'acos': {
      const slope = Math.sqrt(1 - a * a);
      if (slope === 0 && e > 0) throw new Stop(false);
      return rounded(value, (slope === 0 ? 0 : e / slope / perUnit) + (angle === 'degrees' ? U * Math.abs(value) : 0));
    }
    case 'atan': return rounded(value, e / (1 + a * a) / perUnit + (angle === 'degrees' ? U * Math.abs(value) : 0));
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
