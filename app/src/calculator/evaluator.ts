import type { Node, BinaryNode, CallNode, NameNode } from './ast';
import { derivative, integrate, type Sample } from './calculus';
import { CalcFailure, MathFailure } from './errors';
import { BUILTINS, CONSTANTS, factorial, power, reduce, type Rational } from './functions';
import { LIMITS } from './limits';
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

/** How many derivatives and integrals are being evaluated at once in this job (`LIMITS.maxCalculusDepth`). */
export interface Nesting { depth: number }

export interface EvalContext {
  readonly angle: Angle;
  readonly budget: Budget;
  readonly nesting: Nesting;
  /** The binding of a row-defined name, or undefined when no single row defines it. */
  readonly bindingFor: (name: string) => Binding | undefined;
}

/**
 * The names a body can see besides rows and constants, innermost first: the parameter of the user function
 * being evaluated, and `x` inside a derivative or an integral. A calculus operator adds `x` in front of the
 * scope around it, so that the function's own parameter stays visible inside.
 */
type Scope = Frame | null;
interface Frame { readonly name: string; readonly value: number; readonly parent: Scope }

/** A computed row: its result plus, for a row that defines a name, what that name now stands for. */
export interface ComputedRow { readonly result: RowResult; readonly binding: Binding | null }

/**
 * Computes one row. A generator so that a long computation can be paused: it yields once per evaluation
 * step, and the scheduler decides whether to keep going (see scheduler.ts). Failures become values.
 * Every step is constant-cost by design (see `evaluateNode`), which is what lets the scheduler bound a slice.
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
    if (parsed.kind === 'relation') {
      spend(ctx, parsed.comparison.span);
      yield;
      throw new CalcFailure('syntax', parsed.comparison.opSpans[0]!,
        'A comparison has no single value. In graphing mode, a relation in x and y is drawn.');
    }
    // `+ 0` turns -0 into 0 so identical input always yields an identical (and printable) value.
    const value = (yield* evaluateNode(parsed.expression, null, ctx)) + 0;
    return { result: { value }, binding: parsed.kind === 'variable' ? { kind: 'value', value } : null };
  } catch (error) {
    if (error instanceof CalcFailure) return failed(row, error.toFailure());
    throw error;
  }
}

/**
 * Evaluates `expression` with `variables` in scope (innermost last), as the expression of a relation is evaluated at one point
 * (x, y) of a graph (#376): the names are scoped to this expression alone, as a function's parameter is to its body, so a user
 * function it calls sees its own parameter and the rows, never these. Returns the number or the failure, never both.
 */
export function* evaluateWith(
  expression: Node, variables: readonly { readonly name: string; readonly value: number }[], ctx: EvalContext
): Generator<void, number | Failure> {
  let scope: Scope = null;
  for (const { name, value } of variables) scope = { name, value, parent: scope };
  try {
    return (yield* evaluateNode(expression, scope, ctx)) + 0;
  } catch (error) {
    if (error instanceof CalcFailure) return error.toFailure();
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

/**
 * One pending piece of work of `evaluateNode`. `visit` evaluates a node (its operands first); `apply` combines
 * the operand values already on the value stack; `leave` marks the end of a user function's body.
 */
type Task =
  | { readonly kind: 'visit'; readonly node: Node; readonly scope: Scope }
  | { readonly kind: 'apply'; readonly node: Node; readonly scope: Scope }
  | { readonly kind: 'leave'; readonly call: CallNode };

/**
 * Evaluates a syntax tree, one bounded step at a time. Every task popped from the stack is its own step and
 * is followed by a yield, so callers can pause between any two: visiting a node (which also spends one unit of
 * the job's budget), applying an operator or call to its operands, leaving a user function's body, and, when
 * a failure unwinds, each task dropped from the stack. The budget counts only visits (ADR 0004: one step per
 * node visited); an apply or a leave always follows a visit already paid for, so they cannot run unbounded.
 *
 * A step is constant-cost by design, never proportional to the size of the job: it pushes or pops at most
 * `LIMITS.maxNodes` operands, and the numeric work inside it has a fixed bound (`factorial` multiplies at most
 * 169 times, `reduce` runs Euclid's algorithm on a double, at most about 1,500 rounds). No step loops over
 * the stack or the tree. That is the premise of the scheduler's slice bound: a single step cannot be preempted.
 *
 * The tree is walked with an explicit task stack and value stack, never by recursion: a user function's body
 * is just more tasks, so nesting (up to 256 nodes deep, in up to 32 functions calling one another) costs heap,
 * not call-stack frames. A chain of thousands of pending applications is therefore thousands of steps, not one.
 * The one exception is the expression of a derivative or integral, which is a separate walk at each sample
 * point (see `calculus`); how many of those can be active at once is bounded, so recursion stays shallow.
 */
function* evaluateNode(root: Node, rootScope: Scope, ctx: EvalContext): Generator<void, number> {
  const tasks: Task[] = [{ kind: 'visit', node: root, scope: rootScope }];
  const values: number[] = [];
  try {
    for (let task = tasks.pop(); task; task = tasks.pop()) {
      if (task.kind === 'visit') {
        spend(ctx, task.node.span);
        yield;
        visit(task.node, task.scope, tasks, values, ctx);
      } else if (task.kind === 'apply') {
        yield;
        yield* apply(task.node, task.scope, tasks, values, ctx);
      } else {
        yield; // the end of a user function's body: nothing to compute, but the unwind is a step of its own
      }
    }
  } catch (error) {
    if (!(error instanceof CalcFailure)) throw error;
    // A failure inside a function body is reported where the call is, because that is the text the user is
    // looking at; one wrapper per enclosing call, innermost first. Each task dropped here is a step too.
    let failure = error;
    for (let task = tasks.pop(); task; task = tasks.pop()) {
      yield;
      if (task.kind === 'leave') failure = new CalcFailure(failure.code, task.call.span, `In ${task.call.name}: ${failure.message}`);
    }
    throw failure;
  }
  return values.pop()!;
}

/** Pushes the value of a leaf, or schedules the operands of an inner node followed by the node's own `apply`. */
function visit(node: Node, scope: Scope, tasks: Task[], values: number[], ctx: EvalContext): void {
  switch (node.type) {
    case 'number':
      values.push(finite(node.value, node.span));
      return;
    case 'name':
      values.push(lookup(node, scope, ctx));
      return;
    case 'unary':
    case 'factorial':
      tasks.push({ kind: 'apply', node, scope }, { kind: 'visit', node: node.operand, scope });
      return;
    case 'binary':
      tasks.push({ kind: 'apply', node, scope }, { kind: 'visit', node: node.right, scope }, { kind: 'visit', node: node.left, scope });
      return;
    case 'call': {
      tasks.push({ kind: 'apply', node, scope });
      // The expression of a calculus call is not an operand: it is evaluated at each sample point instead.
      const firstOperand = isCalculus(node) ? 1 : 0;
      for (let index = node.args.length - 1; index >= firstOperand; index -= 1) tasks.push({ kind: 'visit', node: node.args[index]!, scope });
      return;
    }
  }
}

/** Combines the operand values on top of `values`, pushing the result (or, for a user function, its body's tasks). */
function* apply(node: Node, scope: Scope, tasks: Task[], values: number[], ctx: EvalContext): Generator<void> {
  switch (node.type) {
    case 'unary': {
      const operand = values.pop()!;
      values.push(node.op === '-' ? -operand : operand);
      return;
    }
    case 'factorial': {
      const operand = values.pop()!;
      values.push(guarded(node.span, () => factorial(operand)));
      return;
    }
    case 'binary': {
      const right = values.pop()!;
      const left = values.pop()!;
      values.push(applyBinary(node, left, right));
      return;
    }
    case 'call': {
      if (isCalculus(node)) {
        const expected = node.name === 'derivative' ? 2 : 3;
        if (node.args.length !== expected) throw new CalcFailure('arity', node.span, `${node.name} takes ${expected} arguments.`);
        const operands = values.splice(values.length - (expected - 1));
        values.push(yield* calculus(node, operands, scope, ctx));
        return;
      }
      const args = values.splice(values.length - node.args.length);
      const builtin = BUILTINS.get(node.name);
      if (builtin) {
        values.push(guarded(node.span, () => builtin.apply(args, ctx.angle), node.args));
        return;
      }
      const binding = ctx.bindingFor(node.name);
      if (binding?.kind === 'error') throw inherited(node.name, binding.failure, node.span);
      if (binding?.kind !== 'function') throw new CalcFailure('unknownName', node.nameSpan, `Unknown function '${node.name}'.`);
      tasks.push({ kind: 'leave', call: node }, { kind: 'visit', node: binding.body, scope: { name: binding.parameter, value: args[0]!, parent: null } });
      return;
    }
    default:
      throw new Error(`A ${node.type} node has no operands to combine.`);
  }
}

const isCalculus = (node: CallNode): boolean => node.name === 'derivative' || node.name === 'integral';

/**
 * Evaluates `derivative(expression, at)` or `integral(expression, lower, upper)` from the operand values already
 * computed (`at`, or the two limits). The expression is a sampled function of `x`, which shadows only another `x`:
 * the enclosing function's parameter and the rows stay visible inside it.
 *
 * Sampling delegates to the evaluator again (one generator per nested calculus call), so how many can be
 * active at once is bounded (`LIMITS.maxCalculusDepth`); beyond that the call fails with `limitExceeded`.
 */
function* calculus(node: CallNode, operands: readonly number[], scope: Scope, ctx: EvalContext): Generator<void, number> {
  if (ctx.nesting.depth >= LIMITS.maxCalculusDepth) {
    throw new CalcFailure('limitExceeded', node.span, `Derivatives and integrals can be nested at most ${LIMITS.maxCalculusDepth} deep.`);
  }
  ctx.nesting.depth += 1;
  try {
    const sample: Sample = x => evaluateNode(node.args[0]!, { name: 'x', value: x, parent: scope }, ctx);
    return node.name === 'derivative'
      ? yield* derivative(sample, operands[0]!, node.span)
      : yield* integrate(sample, operands[0]!, operands[1]!, node.span);
  } finally {
    ctx.nesting.depth -= 1;
  }
}

function lookup(node: NameNode, scope: Scope, ctx: EvalContext): number {
  for (let frame = scope; frame; frame = frame.parent) if (frame.name === node.name) return frame.value;
  const constant = CONSTANTS.get(node.name);
  if (constant !== undefined) return constant;
  const binding = ctx.bindingFor(node.name);
  if (binding?.kind === 'value') return binding.value;
  if (binding?.kind === 'error') throw inherited(node.name, binding.failure, node.span);
  // Static analysis rejects unknown names and misused functions, so this is only reachable through a bug.
  throw new CalcFailure('unknownName', node.span, `Unknown name '${node.name}'.`);
}

function applyBinary(node: BinaryNode, left: number, right: number): number {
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

/**
 * Runs numeric code, turning its domain failures and non-finite results into failures located at `span`, or at
 * the span of the call argument the failure names (`MathFailure.argument`), when `args` are given.
 */
function guarded(span: Span, compute: () => number, args: readonly Node[] = []): number {
  try {
    return finite(compute(), span);
  } catch (error) {
    if (error instanceof MathFailure) {
      const argument = error.argument === undefined ? undefined : args[error.argument];
      throw new CalcFailure(error.code, argument ? argument.span : span, error.message);
    }
    throw error;
  }
}

function finite(value: number, span: Span): number {
  if (Number.isNaN(value)) throw new CalcFailure('invalidDomain', span, 'The result is not a number.');
  if (!Number.isFinite(value)) throw new CalcFailure('overflow', span, 'The result is too large to represent.');
  return value;
}

/**
 * An exponent written as a ratio of integer literals, such as `1/3`, `-2/5` or `-(1/3)`, with any number of
 * unary signs in front; null for anything else (a computed exponent has no exact ratio).
 */
export function literalRatio(node: Node): Rational | null {
  if (node.type === 'unary') {
    const inner = literalRatio(node.operand);
    return inner && node.op === '-' ? { numerator: -inner.numerator, denominator: inner.denominator } : inner;
  }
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
