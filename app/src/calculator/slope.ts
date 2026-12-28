import { boundBy, compares, endless, literalRatio, mentionsName, type BinaryNode, type CallNode, type NameNode, type Node, type PiecewiseNode } from './ast';
import { CalcFailure, MathFailure } from './errors';
import { BUILTINS, factorial } from './functions';
import { add, call, compare, compose, divide, from, multiply, negative, raise, scale, slopes, UNSURE, varies, written, ZERO, type Jet, type Near } from './jets';
import { LIMITS } from './limits';
import type { Angle } from './types';

/**
 * The names a body can see besides rows and constants, innermost first: the parameter of the user function being evaluated,
 * and the letter of a derivative or an integral. A calculus operator adds its letter in front of the scope around it, so that
 * the function's own parameter stays visible inside. `jet` is there while a slope is worked out and the name moves with it.
 */
export type Scope = Frame | null;
export interface Frame { readonly name: string; readonly value: number; readonly parent: Scope; readonly jet?: Jet }

/** What the evaluator does for a slope. */
export interface Host {
  readonly angle: Angle;
  /** Pays for one node. */
  readonly spend: (node: Node) => void;
  /** Runs `inside` one derivative, integral or sum deeper. */
  readonly nested: <T>(node: CallNode, inside: Generator<void, T>) => Generator<void, T>;
  /** The value of an integral; `aside` where only its slope counts, and that it has a value at all. */
  readonly value: (node: CallNode, scope: Scope, aside: boolean) => Generator<void, number>;
  /** The value of a constant or a row. */
  readonly row: (node: NameNode) => number;
  readonly body: (call: CallNode) => { readonly parameter: string; readonly body: Node };
}

/** How deep expressions can stand in one another here. Deeper ones have no jet. */
const DEEPEST = 256;
/** An integral is as good as this. */
const INTEGRAL_ERROR = 1e-12;

/** The value and the slope of a function at one place. */
export interface Slope { readonly height: Near; readonly slope: Near }

/** The slope that `node`, a derivative, asks for at `at`, by the rules for slopes; null where they cannot say. */
export function* slopeOf(node: CallNode, at: number, scope: Scope, host: Host): Generator<void, Slope | null> {
  try {
    const jet = yield* walk(node.args[0]!, moving(boundBy(node)!, [written(at)], 2, scope), host, 0, true);
    return { height: jet[0]!, slope: jet[1] ?? ZERO };
  } catch (error) {
    // What has no value there is reported by the measured slope, which looks at the same place first.
    if (error === UNSURE || error instanceof MathFailure || (error instanceof CalcFailure && error.code !== 'budgetExceeded')) return null;
    throw error;
  }
}

/** The letter `name` about the first number of `place`, as a jet of `length` numbers. */
const moving = (name: string, place: Jet, length: number, parent: Scope): Frame =>
  ({ name, value: place[0]!.v, parent, jet: Array.from({ length }, (_, k) => (k === 0 ? place[0]! : written(k === 1 ? 1 : 0))) });

/** Whether the expression of `node`, which has a letter of its own, also uses a name around it that moves. */
function usesMoving(node: CallNode, scope: Scope): boolean {
  for (let frame = scope; frame; frame = frame.parent) {
    if (frame.jet && varies(frame.jet) && frame.name !== boundBy(node) && mentionsName(node.args[0]!, frame.name)) return true;
  }
  return false;
}

/** The jet of `node`, one step per node as the evaluator takes them. `aside`: its first number does not count for the slope asked for. */
function* walk(node: Node, scope: Scope, host: Host, depth: number, aside: boolean): Generator<void, Jet> {
  if (depth > DEEPEST) throw UNSURE;
  host.spend(node);
  yield;
  const inner: Inner = (part, within = scope, still = false) => walk(part, within, host, depth + 1, still);
  switch (node.type) {
    case 'number': return [written(node.value)];
    case 'name': {
      for (let frame = scope; frame; frame = frame.parent) if (frame.name === node.name) return frame.jet ?? [written(frame.value)];
      return [written(host.row(node))];
    }
    case 'unary': {
      const operand = yield* inner(node.operand, scope, aside);
      return node.op === '-' ? negative(operand) : operand;
    }
    case 'factorial': {
      const operand = yield* inner(node.operand);
      if (varies(operand)) throw UNSURE;
      return [written(factorial(operand[0]!.v))];
    }
    case 'binary': {
      const still = aside && (node.op === '+' || node.op === '-');
      return combine(node, yield* inner(node.left, scope, still), yield* inner(node.right, scope, still));
    }
    case 'piecewise': return yield* inner(yield* pieceAt(node, inner));
    case 'call': return yield* called(node, scope, host, inner, aside);
  }
}

function combine(node: BinaryNode, left: Jet, right: Jet): Jet {
  switch (node.op) {
    case '+': return add(left, right);
    case '-': return add(left, negative(right));
    case '*': return multiply(left, right);
    case '/': return divide(left, right);
    case '^': return raise(left, right, literalRatio(node.right));
  }
}

type Inner = (part: Node, within?: Scope, aside?: boolean) => Generator<void, Jet>;

/** The value of the first piece that holds. */
function* pieceAt(node: PiecewiseNode, inner: Inner): Generator<void, Node> {
  for (const { condition, value } of node.pieces) {
    const operands: Jet[] = [];
    for (const operand of condition?.operands ?? []) operands.push(yield* inner(operand));
    if (condition?.ops.every((op, index) => compares(op, compare(operands[index]!, operands[index + 1]!), 0)) ?? true) return value;
  }
  throw UNSURE;
}

function* called(node: CallNode, scope: Scope, host: Host, inner: Inner, aside: boolean): Generator<void, Jet> {
  const own = boundBy(node);
  if (own !== null && usesMoving(node, scope)) throw UNSURE;
  if (node.name === 'derivative') {
    const place = yield* inner(node.args[1]!);
    const body = yield* host.nested(node, inner(node.args[0]!, moving(own!, place, place.length + 1, scope), true));
    return compose(slopes(body), place);
  }
  if (node.name === 'integral') return yield* area(node, scope, host, inner, aside);
  if (node.name === 'sum') return yield* host.nested(node, sum(node, scope, inner));
  const args: Jet[] = [];
  for (const arg of node.args) args.push(yield* inner(arg));
  if (BUILTINS.has(node.name)) return call(node.name, args, host.angle);
  const { parameter, body } = host.body(node);
  return yield* inner(body, { name: parameter, value: args[0]![0]!.v, parent: null, jet: args[0]! }, aside);
}

/** An integral moves with its bounds: its slope is the integrand at each, times the slope of the bound. */
function* area(node: CallNode, scope: Scope, host: Host, inner: Inner, aside: boolean): Generator<void, Jet> {
  const value = yield* host.value(node, scope, aside);
  let slope: Jet = [ZERO];
  let bounds: Jet = [ZERO];
  for (const [index, sign] of [[1, -1], [2, 1]] as const) {
    if (endless(node.args[index]!)) continue;
    const bound = yield* inner(node.args[index]!);
    if (!varies(bound)) continue;
    const height = yield* host.nested(node, inner(node.args[0]!, moving(boundBy(node)!, bound, bound.length, scope)));
    slope = add(slope, scale(multiply(compose(height, bound), slopes(bound)), written(sign)));
    bounds = bound;
  }
  return from({ v: value, e: INTEGRAL_ERROR * Math.abs(value) }, slope, bounds);
}

function* sum(node: CallNode, scope: Scope, inner: Inner): Generator<void, Jet> {
  const [first, last] = [yield* inner(node.args[2]!), yield* inner(node.args[3]!)];
  if (varies(first) || varies(last)) throw UNSURE;
  const [k, end] = [first[0]!.v, last[0]!.v];
  if (!Number.isInteger(k) || !Number.isInteger(end) || Math.abs(k) > LIMITS.maxIndex || end - k >= LIMITS.maxSumTerms) throw UNSURE;
  let total: Jet = [ZERO];
  for (let value = k; value <= end; value += 1) {
    total = add(total, yield* inner(node.args[0]!, { name: (node.args[1] as NameNode).name, value, parent: scope }));
  }
  return total;
}
