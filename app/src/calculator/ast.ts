import type { Span } from './types';

/**
 * Syntax tree of one expression. Every node carries the span of the text it was parsed from (a
 * parenthesized node's span includes its parentheses), so a failure anywhere can point at the source.
 */
export type Node = NumberNode | NameNode | UnaryNode | BinaryNode | FactorialNode | CallNode;

export interface NumberNode { readonly type: 'number'; readonly value: number; readonly span: Span }
export interface NameNode { readonly type: 'name'; readonly name: string; readonly span: Span }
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
  | {
    readonly kind: 'function';
    readonly name: string;
    readonly nameSpan: Span;
    readonly parameter: string;
    readonly parameterSpan: Span;
    readonly expression: Node;
  };

/** The names a relation is drawn in: its coordinates. Inside a relation they are never rows (#376). */
export const COORDINATES = ['x', 'y'] as const;

/**
 * The relation a row states, for a graph: a `relation` row's comparison, or a definition of `x` or `y` read as the equation it
 * also is (`y = 2x + 1`, `x = 3`). A definition of `y` still defines `y` for other rows; the graph also draws it. Null for any
 * other row.
 */
export function relationOf(row: ParsedRow): Comparison | null {
  if (row.kind === 'relation') return row.comparison;
  if (row.kind !== 'variable' || !(COORDINATES as readonly string[]).includes(row.name)) return null;
  const name: Node = { type: 'name', name: row.name, span: row.nameSpan };
  const equals = { start: row.nameSpan.end, end: row.expression.span.start };
  return { operands: [name, row.expression], ops: ['='], opSpans: [equals], span: { start: row.nameSpan.start, end: row.expression.span.end } };
}
