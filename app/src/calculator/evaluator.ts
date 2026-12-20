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
    case 'call':
      tasks.push({ kind: 'apply', node, scope });
      const firstEvaluated = node.name === 'derivative' || node.name === 'integral' ? node.args.length : 0;
      for (let index = node.args.length - 1; index >= firstEvaluated; index -= 1) tasks.push({ kind: 'visit', node: node.args[index]!, scope });
      return;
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
      if (node.name === 'derivative' || node.name === 'integral') {
        const expected = node.name === 'derivative' ? 2 : 3;
        if (node.args.length !== expected) throw new CalcFailure('arity', node.span, `${node.name} takes ${expected} arguments.`);
        const numbers: number[] = [];
        for (const arg of node.args.slice(1)) numbers.push(yield* evaluateNode(arg, scope, ctx));
        const fn = function* (x: number): Generator<void, number> {
          return yield* evaluateNode(node.args[0]!, { name: 'x', value: x }, ctx);
        };
        values.push(node.name === 'derivative'
          ? yield* ridders(fn, numbers[0]!, ctx, node.span)
          : yield* integrate(fn, numbers[0]!, numbers[1]!, ctx, node.span));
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
      tasks.push({ kind: 'leave', call: node }, { kind: 'visit', node: binding.body, scope: { name: binding.parameter, value: args[0]! } });
      return;
    }
    default:
      throw new Error(`A ${node.type} node has no operands to combine.`);
  }
}

/** Numerical tolerances are relative 1e-8 for derivatives and absolute 1e-9 for integrals (ADR 0004). */
const DERIVATIVE_TOLERANCE = 1e-8;
const INTEGRAL_TOLERANCE = 1e-9;

type Sample = (x: number) => Generator<void, number>;

/** Ridders extrapolation with an independent one-sided check at the best step size. */
function* ridders(fn: Sample, x: number, ctx: EvalContext, span: Span): Generator<void, number> {
  let h = Math.sqrt(Number.EPSILON) * Math.max(1, Math.abs(x));
  let best = NaN;
  let previous: number[] = [];
  for (let level = 0; level < 10; level += 1) {
    const left = yield* fn(x - h);
    const right = yield* fn(x + h);
    const central = (right - left) / (2 * h);
    const row = [central];
    let factor = 1;
    for (let order = 1; order <= level; order += 1) {
      factor *= 4;
      row.push((factor * row[order - 1]! - previous[order - 1]!) / (factor - 1));
    }
    const candidate = row[row.length - 1]!;
    if (Number.isFinite(candidate) && (!Number.isFinite(best) || Math.abs(candidate - best) < Math.abs(best) * DERIVATIVE_TOLERANCE)) best = candidate;
    if (level >= 2 && Number.isFinite(best) && Math.abs(candidate - best) <= DERIVATIVE_TOLERANCE * Math.max(1, Math.abs(best))) {
      const forward = (right - (yield* fn(x))) / h;
      const backward = ((yield* fn(x)) - left) / h;
      if (Math.abs(forward - backward) <= 8 * DERIVATIVE_TOLERANCE * Math.max(1, Math.abs(best))) return best;
    }
    previous = row;
    h *= 0.5;
    yield;
  }
  throw new CalcFailure('notConverged', span, 'The derivative did not converge or its one-sided estimates disagree.');
}

/** Adaptive 7/15 Gauss-Kronrod quadrature; every integrand call is a cancellable evaluator walk. */
function* integrate(fn: Sample, a: number, b: number, ctx: EvalContext, span: Span): Generator<void, number> {
  if (a === b) return 0;
  const sign = a < b ? 1 : -1;
  const low = Math.min(a, b);
  const high = Math.max(a, b);
  const nodes = [0.9914553711208126, 0.9491079123427585, 0.8648644233597691, 0.7415311855993945, 0.5860872354676911, 0.4058451513773972, 0.2077849550078985, 0];
  const kronrod = [0.02293532201052922, 0.06309209262997855, 0.1047900103222502, 0.1406532597155259, 0.1690047266392679, 0.1903505780647854, 0.2044329400752989, 0.2094821410847278];
  const gauss = [0, 0.1294849661688697, 0, 0.2797053914892766, 0, 0.3818300505051189, 0, 0.4179591836734694];
  type Interval = { lo: number; hi: number; depth: number };
  const pending: Interval[] = [{ lo: low, hi: high, depth: 0 }];
  let total = 0;
  while (pending.length) {
    const interval = pending.pop()!;
    const mid = (interval.lo + interval.hi) / 2;
    const half = (interval.hi - interval.lo) / 2;
    let k = 0;
    let g = 0;
    for (let i = 0; i < nodes.length; i += 1) {
      const offset = half * nodes[i]!;
      const centerValue = yield* integralSample(fn, mid + offset, span);
      if (!Number.isFinite(centerValue)) throw new CalcFailure('undefinedInInterval', span, 'The integrand is undefined in this interval.');
      let pair = centerValue;
      if (i < nodes.length - 1) {
        const other = yield* integralSample(fn, mid - offset, span);
        if (!Number.isFinite(other)) throw new CalcFailure('undefinedInInterval', span, 'The integrand is undefined in this interval.');
        pair += other;
      }
      k += kronrod[i]! * pair;
      g += gauss[i]! * pair;
      yield;
    }
    const kv = k * half;
    const gv = g * half;
    if (Math.abs(kv - gv) <= INTEGRAL_TOLERANCE * Math.max(1, Math.abs(kv))) total += kv;
    else {
      if (interval.depth >= 20) throw new CalcFailure('notConverged', span, 'The integral did not converge to the requested tolerance.');
      pending.push({ lo: mid, hi: interval.hi, depth: interval.depth + 1 }, { lo: interval.lo, hi: mid, depth: interval.depth + 1 });
    }
  }
  return sign * total;
}

function* integralSample(fn: Sample, x: number, span: Span): Generator<void, number> {
  try {
    const value = yield* fn(x);
    if (!Number.isFinite(value)) throw new CalcFailure('undefinedInInterval', span, 'The integrand is undefined in this interval.');
    return value;
  } catch (error) {
    if (error instanceof CalcFailure && error.code !== 'budgetExceeded') {
      throw new CalcFailure('undefinedInInterval', span, 'The integrand is undefined in this interval.');
    }
    throw error;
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
function literalRatio(node: Node): Rational | null {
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
