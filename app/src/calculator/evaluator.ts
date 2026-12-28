import { boundBy, endless, mentionsName, type BinaryNode, type CallNode, type Comparison, type ComparisonOp, type NameNode, type Node, type NumberNode, type PiecewiseNode } from './ast';
import { derivative, integrate, integrateToInfinity, isUndefinedSample, type Sample } from './calculus';
import { CalcFailure, MathFailure } from './errors';
import { BUILTINS, CONSTANTS, factorial, power, reduce, type Rational } from './functions';
import { LIMITS } from './limits';
import type { Pieces } from './pieces';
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
  /** For the drawing of a curve: the integrals known so far, and the name whose value `bindingFor` changes from place to place. */
  readonly drawing?: { readonly pieces: Pieces; readonly moving: string | null };
}

/**
 * The names a body can see besides rows and constants, innermost first: the parameter of the user function
 * being evaluated, and the letter of a derivative or an integral. A calculus operator adds its letter in front of the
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
        'a comparison has no single value');
    }
    if (parsed.kind === 'parametric' || parsed.kind === 'polar' || parsed.kind === 'sequence') {
      spend(ctx, parsed.span);
      yield;
      const what = parsed.kind === 'sequence' ? 'a sequence' : 'a path';
      throw new CalcFailure('syntax', parsed.span, `${what} has no single value`);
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
  if (ctx.budget.remaining <= 0) throw new CalcFailure('budgetExceeded', span, 'too long');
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
  | { readonly kind: 'leave'; readonly call: CallNode }
  /** Starts piece `index` of a piecewise function: a piece with a condition evaluates its operands first, then `select`s. */
  | { readonly kind: 'piece'; readonly node: PiecewiseNode; readonly index: number; readonly scope: Scope }
  /** The operand values of piece `index`'s condition are on the value stack: its value, or the next piece. */
  | { readonly kind: 'select'; readonly node: PiecewiseNode; readonly index: number; readonly scope: Scope };

const visiting = (node: Node, scope: Scope): Task => ({ kind: 'visit', node, scope });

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
  const tasks: Task[] = [visiting(root, rootScope)];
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
      } else if (task.kind === 'piece') {
        yield;
        startPiece(task.node, task.index, task.scope, tasks);
      } else if (task.kind === 'select') {
        yield;
        selectPiece(task.node, task.index, task.scope, tasks, values);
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
      tasks.push({ kind: 'apply', node, scope }, visiting(node.operand, scope));
      return;
    case 'binary':
      tasks.push({ kind: 'apply', node, scope }, visiting(node.right, scope), visiting(node.left, scope));
      return;
    case 'piecewise':
      tasks.push({ kind: 'piece', node, index: 0, scope });
      return;
    case 'call': {
      tasks.push({ kind: 'apply', node, scope });
      // The expression of a calculus call is not an operand: it is evaluated at each sample point instead. The same holds for the
      // term of a sum, and its index is a name, not a value.
      const firstOperand = isCalculus(node) ? 1 : isSum(node) ? 2 : 0;
      for (let index = node.args.length - 1; index >= firstOperand; index -= 1) {
        if (!endlessBound(node, index)) tasks.push(visiting(node.args[index]!, scope));
      }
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
      if (isSum(node)) {
        if (node.args.length !== 4) throw new CalcFailure('arity', node.span, 'sum takes 4 arguments.');
        const operands = values.splice(values.length - 2);
        values.push(yield* summation(node, operands[0]!, operands[1]!, scope, ctx));
        return;
      }
      if (isCalculus(node)) {
        const expected = node.name === 'derivative' ? 2 : 3;
        if (node.args.length !== expected) throw new CalcFailure('arity', node.span, `${node.name} takes ${expected} arguments.`);
        // A bound at ∞ was not visited: it is no value.
        const ends = node.args.slice(1).map((_, index) => endlessBound(node, index + 1));
        const given = values.splice(values.length - ends.filter(end => !end).length);
        const operands = ends.map(end => (end ? end * Infinity : given.shift()!));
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
      tasks.push({ kind: 'leave', call: node }, visiting(binding.body, { name: binding.parameter, value: args[0]!, parent: null }));
      return;
    }
    default:
      throw new Error(`A ${node.type} node has no operands to combine.`);
  }
}

const endlessBound = (node: CallNode, index: number): number => (node.name === 'integral' && index > 0 ? endless(node.args[index]!) : 0);
const isCalculus = (node: CallNode): boolean => node.name === 'derivative' || node.name === 'integral';
const isSum = (node: CallNode): boolean => node.name === 'sum';

/** Whether `a op b` holds. `=` is exact equality of the two doubles. */
export function compares(op: ComparisonOp, a: number, b: number): boolean {
  switch (op) {
    case '<': return a < b;
    case '<=': return a <= b;
    case '>': return a > b;
    case '>=': return a >= b;
    case '=': return a === b;
  }
}

/** Whether every comparison of a chain holds, given the values of its operands in order (`1 < x <= 3` holds when both do). */
export function chainHolds(condition: Comparison, values: readonly number[]): boolean {
  return condition.ops.every((op, index) => compares(op, values[index]!, values[index + 1]!));
}

/** The first piece to try, or the next after one whose condition did not hold; no piece left means the function has no value here. */
function startPiece(node: PiecewiseNode, index: number, scope: Scope, tasks: Task[]): void {
  const piece = node.pieces[index];
  if (!piece) throw new CalcFailure('invalidDomain', node.span, 'no piece applies');
  if (!piece.condition) {
    tasks.push(visiting(piece.value, scope));
    return;
  }
  tasks.push({ kind: 'select', node, index, scope });
  for (let operand = piece.condition.operands.length - 1; operand >= 0; operand -= 1) {
    tasks.push(visiting(piece.condition.operands[operand]!, scope));
  }
}

function selectPiece(node: PiecewiseNode, index: number, scope: Scope, tasks: Task[], values: number[]): void {
  const piece = node.pieces[index]!;
  const condition = piece.condition!;
  const operands = values.splice(values.length - condition.operands.length);
  if (chainHolds(condition, operands)) tasks.push(visiting(piece.value, scope));
  else tasks.push({ kind: 'piece', node, index: index + 1, scope });
}

/** One more expression inside another that is worked out again and again; `depth` goes back down when it is done. */
function nest(node: CallNode, ctx: EvalContext): void {
  if (ctx.nesting.depth >= LIMITS.maxCalculusDepth) throw new CalcFailure('limitExceeded', node.span, `at most ${LIMITS.maxCalculusDepth} deep`);
  ctx.nesting.depth += 1;
}

/**
 * `sum(term, k, from, to)`: the term at each whole number k from `from` to `to`, added with compensation (Neumaier), so a long
 * sum of terms of one size loses nothing a plain running total would. The bounds must be whole numbers within
 * `LIMITS.maxIndex` and span at most `LIMITS.maxSumTerms` terms; a sum is never truncated. `to` below `from` is the empty sum, 0.
 * Counts against the same nesting bound as a derivative or an integral, because each term is another walk of the evaluator.
 */
function* summation(node: CallNode, from: number, to: number, scope: Scope, ctx: EvalContext): Generator<void, number> {
  const bound = (value: number, argument: number): void => {
    const span = node.args[argument]!.span;
    if (!Number.isInteger(value)) throw new CalcFailure('invalidDomain', span, 'whole bounds');
    if (Math.abs(value) > LIMITS.maxIndex) throw new CalcFailure('limitExceeded', span, 'bound too large');
  };
  bound(from, 2);
  bound(to, 3);
  if (to - from + 1 > LIMITS.maxSumTerms) {
    throw new CalcFailure('limitExceeded', node.span, `at most ${LIMITS.maxSumTerms} terms`);
  }
  const index = (node.args[1] as NameNode).name;
  nest(node, ctx);
  try {
    let total = 0;
    let error = 0;
    for (let k = from; k <= to; k += 1) {
      const term = yield* evaluateNode(node.args[0]!, { name: index, value: k, parent: scope }, ctx);
      const next = finite(total + term, node.span);
      error += Math.abs(total) >= Math.abs(term) ? (total - next) + term : (term - next) + total;
      total = next;
    }
    return finite(total + error, node.span) + 0;
  } finally {
    ctx.nesting.depth -= 1;
  }
}

/**
 * Evaluates `derivative(expression, at)` or `integral(expression, lower, upper)` from the operand values already
 * computed (`at`, or the two limits). The expression is a sampled function of its letter, which shadows only that name:
 * the enclosing function's parameter and the rows stay visible inside it.
 *
 * Sampling delegates to the evaluator again (one generator per nested calculus call), so how many can be
 * active at once is bounded (`LIMITS.maxCalculusDepth`); beyond that the call fails with `limitExceeded`.
 */
function* calculus(node: CallNode, operands: readonly number[], scope: Scope, ctx: EvalContext): Generator<void, number> {
  nest(node, ctx);
  try {
    const sample: Sample = x => evaluateNode(node.args[0]!, { name: boundBy(node)!, value: x, parent: scope }, ctx);
    if (node.name === 'derivative') {
      const slope = ctx.drawing ? yield* slopeOfIntegral(node, operands[0]!, scope, ctx, ctx.drawing.pieces.column) : null;
      return slope ?? (yield* derivative(sample, operands[0]!, node.span, ctx.drawing?.pieces.column));
    }
    const [lower, upper] = operands as [number, number];
    if (!Number.isFinite(lower) || !Number.isFinite(upper)) return yield* integrateToInfinity(sample, lower, upper, node.span);
    if (ctx.drawing && !changes(node, scope, ctx.drawing.moving)) {
      return yield* ctx.drawing.pieces.integral(node, lower, upper, { sample, whole: (from, to) => integrate(sample, from, to, node.span) });
    }
    return yield* integrate(sample, lower, upper, node.span);
  } finally {
    ctx.nesting.depth -= 1;
  }
}

/**
 * For a curve (#720): the slope at `at` of an integral whose bounds move, as in `f'(x)` with `f(x) = integral(g(t), 0, x)`, is the
 * integrand at each bound times the slope of the bound, when the integral has a value and the integrand is level close by.
 * Null for everything else, which is measured as any slope is; a value that is shown always is.
 */
function* slopeOfIntegral(node: CallNode, at: number, scope: Scope, ctx: EvalContext, column: number): Generator<void, number | null> {
  let body = node.args[0]!;
  let letter = boundBy(node)!;
  let around = scope;
  const isLetter = (bound: Node | undefined): boolean => bound?.type === 'name' && bound.name === letter;
  while (body.type === 'call' && body.args.length === 1 && isLetter(body.args[0])) {
    const binding = BUILTINS.has(body.name) ? null : ctx.bindingFor(body.name);
    if (binding?.kind !== 'function') return null;
    ({ body, parameter: letter } = binding);
    around = null;
  }
  if (body.type !== 'call' || body.name !== 'integral' || body.args.length !== 3) return null;
  const [integrand, lower, upper] = body.args as [Node, Node, Node];
  const inside = boundBy(body)!;
  if (inside !== letter && mentionsName(integrand, letter)) return null;
  const inScope = (value: number): Scope => ({ name: letter, value, parent: around });
  try {
    yield* evaluateNode(body, inScope(at), ctx);
    let slope = 0;
    for (const bound of [lower, upper]) {
      if (!mentionsName(bound, letter)) continue;
      const place = yield* evaluateNode(bound, inScope(at), ctx);
      const speed = isLetter(bound) ? 1 : yield* derivative(x => evaluateNode(bound, inScope(x), ctx), at, node.span, column);
      const height = yield* levelAt(x => evaluateNode(integrand, { name: inside, value: x, parent: inScope(at) }, ctx), place, column);
      if (height === null) return null;
      slope += bound === upper ? height * speed : -height * speed;
    }
    return slope;
  } catch (error) {
    if (error instanceof CalcFailure && error.code !== 'budgetExceeded') return null;
    throw error;
  }
}

/** The value at `at` of a function that is level right beside it, or null where it steps or is too steep to tell. */
function* levelAt(sample: Sample, at: number, column: number): Generator<void, number | null> {
  const near = Math.max(column * 2 ** -30, Math.abs(at) * 2 ** -44);
  const value = yield* sample(at);
  const step = Math.max(Math.abs((yield* sample(at - near)) - value), Math.abs((yield* sample(at + near)) - value));
  let size = Math.abs(value);
  // A column away only says how large the values are hereabouts, where there is one.
  for (const x of [at - column, at + column]) {
    try {
      size = Math.max(size, Math.abs(yield* sample(x)));
    } catch (error) {
      if (!isUndefinedSample(error)) throw error;
    }
  }
  return step <= 1e-4 * size ? value : null;
}

/** Whether the integrand uses a name around it whose value changes while a curve is drawn, so that no piece can be kept. */
function changes(node: CallNode, scope: Scope, moving: string | null): boolean {
  const uses = (name: string): boolean => name !== boundBy(node) && mentionsName(node.args[0]!, name);
  if (moving !== null && uses(moving)) return true;
  for (let frame = scope; frame; frame = frame.parent) if (uses(frame.name)) return true;
  return false;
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
  if (Number.isNaN(value)) throw new CalcFailure('invalidDomain', span, 'not a number');
  if (!Number.isFinite(value)) throw new CalcFailure('overflow', span, 'too large');
  return value;
}

/**
 * An exponent written as a ratio of integer literals, such as `1/3`, `-2/5` or `-(1/3)`, with any number of
 * unary signs in front; null for anything else (a computed exponent has no exact ratio).
 */
export function literalRatio(node: Node, exact?: (node: NumberNode) => boolean): Rational | null {
  if (node.type === 'unary') {
    const inner = literalRatio(node.operand, exact);
    return inner && node.op === '-' ? { numerator: -inner.numerator, denominator: inner.denominator } : inner;
  }
  const whole = literalInteger(node, exact);
  if (whole !== null) return { numerator: whole, denominator: 1 };
  if (node.type !== 'binary' || node.op !== '/') return null;
  const numerator = literalInteger(node.left, exact);
  const denominator = literalInteger(node.right, exact);
  return numerator === null || denominator === null || denominator === 0 ? null : reduce(numerator, denominator);
}

function literalInteger(node: Node, exact?: (node: NumberNode) => boolean): number | null {
  if (node.type === 'number') return Number.isInteger(node.value) && (exact?.(node) ?? true) ? node.value : null;
  if (node.type === 'unary' && node.operand.type === 'number') {
    const operand = literalInteger(node.operand, exact);
    return operand === null || node.op === '+' ? operand : -operand;
  }
  return null;
}
