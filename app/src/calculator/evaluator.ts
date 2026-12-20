import type { Node, BinaryNode, CallNode, NameNode } from './ast';
import { CalcFailure, MathFailure } from './errors';
import { BUILTINS, CONSTANTS, factorial, power, reduce, type Rational } from './functions';
import type { AnalyzedRow } from './row-model';
import type { Angle, Failure, RowResult, Span } from './types';

/**
 * What a defined name stands for, derived from the row that defines it. A function keeps its syntax tree so
 * that any row can call it; a failed definition keeps its failure so that users of the name fail the same way.
 */
export type Binding =
  | { readonly kind: 'value'; readonly value: number }
  | { readonly kind: 'function'; readonly parameter: string; readonly body: Node }
  | { readonly kind: 'error'; readonly failure: Failure };

/** Steps left in one evaluation job. Shared by every row the job computes, function calls included. */
export interface Budget { remaining: number }

export interface EvalContext {
  readonly angle: Angle;
  readonly budget: Budget;
  /** The binding of a row-defined name, or undefined when no single row defines it. */
  readonly bindingFor: (name: string) => Binding | undefined;
}

/** The parameter of the user function being evaluated, if any. */
type Scope = { readonly name: string; readonly value: number } | null;

/** A computed row: its result plus, for a row that defines a name, what that name now stands for. */
export interface ComputedRow { readonly result: RowResult; readonly binding: Binding | null }

/**
 * Computes one row. A generator so that a long computation can be paused: it yields once per evaluation
 * step, and the scheduler decides whether to keep going (see scheduler.ts). Failures become values.
 */
export function* evaluateRow(row: AnalyzedRow, ctx: EvalContext): Generator<void, ComputedRow> {
  const parsed = row.parsed;
  try {
    if (row.staticFailure) return failed(row, row.staticFailure);
    if (!parsed || parsed.kind === 'blank') return { result: { blank: true }, binding: null };
    if (parsed.kind === 'function') {
      spend(ctx, parsed.expression.span);
      yield;
      checkDefinition(row, ctx);
      return {
        result: { defined: { kind: 'function', name: parsed.name, parameter: parsed.parameter } },
        binding: { kind: 'function', parameter: parsed.parameter, body: parsed.expression }
      };
    }
    // `+ 0` turns -0 into 0 so identical input always yields an identical (and printable) value.
    const value = (yield* evaluateNode(parsed.expression, null, ctx)) + 0;
    return { result: { value }, binding: parsed.kind === 'variable' ? { kind: 'value', value } : null };
  } catch (error) {
    if (error instanceof CalcFailure) return failed(row, error.toFailure());
    throw error;
  }
}

function failed(row: AnalyzedRow, failure: Failure): ComputedRow {
  return { result: failure, binding: row.defines ? { kind: 'error', failure } : null };
}

/**
 * A function definition has no value, but it is only usable if everything its body names is. A name whose
 * own row failed makes this row fail the same way, at the use of that name.
 */
function checkDefinition(row: AnalyzedRow, ctx: EvalContext): void {
  for (const ref of row.references) {
    if (CONSTANTS.has(ref.name) || BUILTINS.has(ref.name)) continue;
    const binding = ctx.bindingFor(ref.name);
    if (binding?.kind === 'error') throw inherited(ref.name, binding.failure, ref.span);
  }
}

function spend(ctx: EvalContext, span: Span): void {
  if (ctx.budget.remaining <= 0) throw new CalcFailure('budgetExceeded', span, 'The calculation is too long to finish.');
  ctx.budget.remaining -= 1;
}

const inherited = (name: string, failure: Failure, span: Span): CalcFailure =>
  new CalcFailure(failure.code, span, `'${name}' has an error: ${failure.message}`);

/** Evaluates a syntax tree. Costs one step per node and yields after each, so callers can pause between steps. */
function* evaluateNode(node: Node, scope: Scope, ctx: EvalContext): Generator<void, number> {
  spend(ctx, node.span);
  yield;
  switch (node.type) {
    case 'number':
      return finite(node.value, node.span);
    case 'name':
      return lookup(node, scope, ctx);
    case 'unary': {
      const operand = yield* evaluateNode(node.operand, scope, ctx);
      return node.op === '-' ? -operand : operand;
    }
    case 'factorial': {
      const operand = yield* evaluateNode(node.operand, scope, ctx);
      return guarded(node.span, () => factorial(operand));
    }
    case 'binary':
      return yield* evaluateBinary(node, scope, ctx);
    case 'call':
      return yield* evaluateCall(node, scope, ctx);
  }
}

function lookup(node: NameNode, scope: Scope, ctx: EvalContext): number {
  if (scope && scope.name === node.name) return scope.value;
  const constant = CONSTANTS.get(node.name);
  if (constant !== undefined) return constant;
  const binding = ctx.bindingFor(node.name);
  if (binding?.kind === 'value') return binding.value;
  if (binding?.kind === 'error') throw inherited(node.name, binding.failure, node.span);
  // Static analysis rejects unknown names and misused functions, so this is only reachable through a bug.
  throw new CalcFailure('unknownName', node.span, `Unknown name '${node.name}'.`);
}

function* evaluateBinary(node: BinaryNode, scope: Scope, ctx: EvalContext): Generator<void, number> {
  const left = yield* evaluateNode(node.left, scope, ctx);
  const right = yield* evaluateNode(node.right, scope, ctx);
  switch (node.op) {
    case '+': return finite(left + right, node.span);
    case '-': return finite(left - right, node.span);
    case '*': return finite(left * right, node.span);
    case '/':
      if (right === 0) throw new CalcFailure('divisionByZero', node.span, 'Division by zero.');
      return finite(left / right, node.span);
    case '^':
      return guarded(node.span, () => power(left, right, literalRatio(node.right)));
  }
}

function* evaluateCall(node: CallNode, scope: Scope, ctx: EvalContext): Generator<void, number> {
  const args: number[] = [];
  for (const arg of node.args) args.push(yield* evaluateNode(arg, scope, ctx));
  const builtin = BUILTINS.get(node.name);
  if (builtin) return guarded(node.span, () => builtin.apply(args, ctx.angle));

  const binding = ctx.bindingFor(node.name);
  if (binding?.kind === 'error') throw inherited(node.name, binding.failure, node.span);
  if (binding?.kind !== 'function') throw new CalcFailure('unknownName', node.nameSpan, `Unknown function '${node.name}'.`);
  try {
    return yield* evaluateNode(binding.body, { name: binding.parameter, value: args[0]! }, ctx);
  } catch (error) {
    // A failure inside the body is reported where the call is, because that is the text the user is looking at.
    if (error instanceof CalcFailure) throw new CalcFailure(error.code, node.span, `In ${node.name}: ${error.message}`);
    throw error;
  }
}

/** Runs numeric code, turning its domain failures and non-finite results into failures located at `span`. */
function guarded(span: Span, compute: () => number): number {
  try {
    return finite(compute(), span);
  } catch (error) {
    if (error instanceof MathFailure) throw new CalcFailure(error.code, span, error.message);
    throw error;
  }
}

function finite(value: number, span: Span): number {
  if (Number.isNaN(value)) throw new CalcFailure('invalidDomain', span, 'The result is not a number.');
  if (!Number.isFinite(value)) throw new CalcFailure('overflow', span, 'The result is too large to represent.');
  return value;
}

/** An exponent written as a ratio of integer literals, such as `1/3` or `-2/5`; null for anything else. */
function literalRatio(node: Node): Rational | null {
  const whole = literalInteger(node);
  if (whole !== null) return { numerator: whole, denominator: 1 };
  if (node.type !== 'binary' || node.op !== '/') return null;
  const numerator = literalInteger(node.left);
  const denominator = literalInteger(node.right);
  return numerator === null || denominator === null || denominator === 0 ? null : reduce(numerator, denominator);
}

function literalInteger(node: Node): number | null {
  if (node.type === 'number') return Number.isInteger(node.value) ? node.value : null;
  if (node.type === 'unary' && node.operand.type === 'number' && Number.isInteger(node.operand.value)) {
    return node.op === '-' ? -node.operand.value : node.operand.value;
  }
  return null;
}
