import { ENDLESS, reduce, type Rational } from './functions';
import type { Span } from './types';

/**
 * Syntax tree of one expression. Every node carries the span of the text it was parsed from (a
 * parenthesized node's span includes its parentheses), so a failure anywhere can point at the source.
 */
export type Node = NumberNode | NameNode | UnaryNode | BinaryNode | FactorialNode | CallNode | PiecewiseNode;

export interface NumberNode { readonly type: 'number'; readonly value: number; readonly span: Span; readonly literal?: string }
export interface NameNode {
  readonly type: 'name';
  readonly name: string;
  readonly span: Span;
  /** Where the letters stand that this one is written with, when they stand right before a parenthesis: `sgn` in `sgn(x)` (#720). */
  readonly run?: Span;
}
export interface UnaryNode { readonly type: 'unary'; readonly op: '+' | '-'; readonly operand: Node; readonly span: Span }
export interface BinaryNode {
  readonly type: 'binary';
  readonly op: '+' | '-' | '*' | '/' | '^';
  readonly left: Node;
  readonly right: Node;
  /** True for juxtaposition such as `2x` or `2(3+1)`, which multiplies. */
  readonly implicit: boolean;
  readonly span: Span;
}
export interface FactorialNode { readonly type: 'factorial'; readonly operand: Node; readonly span: Span }
export interface CallNode {
  readonly type: 'call';
  readonly name: string;
  readonly nameSpan: Span;
  readonly args: readonly Node[];
  readonly span: Span;
  /** Of a derivative or an integral: the letter its expression is a function of, where that is not x (#720). */
  readonly variable?: string;
  /** As of a name: `tg(x)` with no row that defines g. */
  readonly run?: Span;
}

/**
 * One piece of a piecewise function (#363): `condition : value`, or a bare `value` that applies wherever no earlier piece
 * does (only the last piece may be bare). The condition is a `Comparison` parsed by `parseComparison`, the one grammar of
 * comparisons, so `0 <= x < 2` here is read exactly as it is in a relation row.
 */
export interface Piece { readonly condition: Comparison | null; readonly value: Node; readonly span: Span }

/**
 * `{ x < 0 : -x, 0 <= x < 2 : x^2, 4 }`: the value of the first piece whose condition holds. No piece applying is a failure
 * (the function has no value there), so a single piece `{0 <= x <= 3 : x^2}` restricts a function to its domain.
 */
export interface PiecewiseNode { readonly type: 'piecewise'; readonly pieces: readonly Piece[]; readonly span: Span }

/** The calls whose second argument names an index that the first argument (the term) uses: `sum(k^2, k, 1, 10)`. */
export const INDEXED_CALLS: readonly string[] = ['sum', 'seq'];

/** The letter that a derivative or an integral binds in its first argument, or null for any other call. */
export const boundBy = (node: CallNode): string | null =>
  (node.name === 'derivative' || node.name === 'integral' ? node.variable ?? 'x' : null);

/** The side of a bound that is ∞ or −∞: 1 or -1, and 0 for any other expression. */
export function endless(node: Node): number {
  if (node.type === 'unary') return node.op === '-' ? 0 - endless(node.operand) : endless(node.operand);
  return node.type === 'name' && node.name === ENDLESS ? 1 : 0;
}

/** The comparison operators, the only place they are named (#376). `=` compares only where a row is not a definition. */
export type ComparisonOp = '<' | '<=' | '>' | '>=' | '=';

/**
 * A comparison of expressions: `operands[0] ops[0] operands[1] ops[1] operands[2] ...`, so `1 < x <= 3` has three operands
 * and two operators. One operator is a relation such as `y < 2x + 1` or `x^2 + y^2 = 25`. Not a `Node`: a comparison has
 * no number, so it cannot be an operand of arithmetic. Parsed in one place (`RowParser.parseComparison`), so that a later
 * syntax with conditions, such as the pieces of a piecewise function (#363), reads the same operators the same way.
 */
export interface Comparison {
  readonly operands: readonly Node[];
  readonly ops: readonly ComparisonOp[];
  /** The span of each operator in `ops`. */
  readonly opSpans: readonly Span[];
  readonly span: Span;
}

/** What a row text parses to. */
export type ParsedRow =
  | { readonly kind: 'blank' }
  | { readonly kind: 'expression'; readonly expression: Node }
  /** A comparison that is not a definition: `y < 2x + 1`, `x^2 + y^2 = 25`, `1 < x < 3`. It has no single value. */
  | { readonly kind: 'relation'; readonly comparison: Comparison }
  | { readonly kind: 'variable'; readonly name: string; readonly nameSpan: Span; readonly expression: Node }
  /** `(x(t), y(t))` with an optional `: lo <= t <= hi` (#363). Drawn as a path; it has no single value. */
  | { readonly kind: 'parametric'; readonly x: Node; readonly y: Node; readonly range: Comparison | null; readonly span: Span }
  /** `r = f(theta)` with an optional `: lo <= theta <= hi` (#363). Drawn as a path in polar coordinates; it has no single value. */
  | { readonly kind: 'polar'; readonly radius: Node; readonly range: Comparison | null; readonly span: Span }
  /** `seq(term, n, from, to)` (#363): the points (n, term) for the whole numbers from `from` to `to`. Drawn as dots. */
  | {
    readonly kind: 'sequence';
    readonly term: Node;
    readonly index: string;
    readonly indexSpan: Span;
    readonly from: Node;
    readonly to: Node;
    readonly span: Span;
  }
  | {
    readonly kind: 'function';
    readonly name: string;
    readonly nameSpan: Span;
    readonly parameter: string;
    readonly parameterSpan: Span;
    readonly expression: Node;
  };

/** The names a relation is drawn in: its coordinates. No row gives them a value: `x = 3` is a line (#376, #720). */
export const COORDINATES = ['x', 'y'] as const;

/** The names of the parameters of a parametric and of a polar row (#363). */
export const PATH_PARAMETER = { parametric: 't', polar: 'theta' } as const;

/**
 * True when `node` uses the free name `name`: a name no index or calculus variable of its own shadows. Inside `sum` or `seq`
 * the index name is the call's own, and the expression of a derivative or an integral has its own letter. Syntax only: a user
 * function's body is not looked into.
 */
export function mentionsName(node: Node, name: string): boolean {
  switch (node.type) {
    case 'number': return false;
    case 'name': return node.name === name;
    case 'unary':
    case 'factorial': return mentionsName(node.operand, name);
    case 'binary': return mentionsName(node.left, name) || mentionsName(node.right, name);
    case 'piecewise':
      return node.pieces.some(piece => mentionsName(piece.value, name) || (piece.condition?.operands.some(operand => mentionsName(operand, name)) ?? false));
    case 'call': {
      const bound = boundBy(node);
      const indexed = INDEXED_CALLS.includes(node.name);
      const index = indexed && node.args[1]?.type === 'name' ? node.args[1].name : null;
      return node.args.some((arg, position) => {
        if (indexed && position === 1) return false;
        if (position === 0 && (bound === name || (index !== null && index === name))) return false;
        return mentionsName(arg, name);
      });
    }
  }
}

/** Adds the names of values in `node` that `known` does not have and nothing inside `node` binds. */
export function freeNames(node: Node, known: (name: string) => boolean, into: Set<string> = new Set()): Set<string> {
  switch (node.type) {
    case 'number': break;
    case 'name': if (!known(node.name)) into.add(node.name); break;
    case 'unary':
    case 'factorial': freeNames(node.operand, known, into); break;
    case 'binary': freeNames(node.left, known, into); freeNames(node.right, known, into); break;
    case 'piecewise':
      for (const { value, condition } of node.pieces) for (const part of [...(condition?.operands ?? []), value]) freeNames(part, known, into);
      break;
    case 'call': {
      const index = INDEXED_CALLS.includes(node.name) && node.args[1]?.type === 'name' ? node.args[1].name : null;
      const own = index ?? boundBy(node);
      node.args.forEach((arg, position) => {
        if (index === null || position !== 1) freeNames(arg, position === 0 && own !== null ? name => name === own || known(name) : known, into);
      });
    }
  }
  return into;
}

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
