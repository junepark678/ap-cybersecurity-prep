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

/** What a row text parses to. */
export type ParsedRow =
  | { readonly kind: 'blank' }
  | { readonly kind: 'expression'; readonly expression: Node }
  | { readonly kind: 'variable'; readonly name: string; readonly nameSpan: Span; readonly expression: Node }
  | {
    readonly kind: 'function';
    readonly name: string;
    readonly nameSpan: Span;
    readonly parameter: string;
    readonly parameterSpan: Span;
    readonly expression: Node;
  };
