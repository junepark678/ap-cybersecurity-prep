import type { Comparison, ComparisonOp, Node, ParsedRow } from './ast';
import { CalcFailure } from './errors';
import { BUILTINS, isReservedName } from './functions';
import { LIMITS } from './limits';
import { tokenize, type Token, type TokenKind } from './tokenizer';
import type { Failure, Span } from './types';

export type ParseOutcome = { readonly ok: true; readonly row: ParsedRow } | { readonly ok: false; readonly failure: Failure };

/**
 * Binding powers of the Pratt parser, loosest first. Left-associative operators parse their right
 * operand one level tighter; `^` is right-associative and parses it at its own level.
 *
 *   + -  (infix)      10
 *   * /  and implicit multiplication   20
 *   + -  (prefix)     25   so `-2^2` is `-(2^2)` but `-2*3` is `(-2)*3`
 *   ^                 30
 *   !    (postfix)    40   so `2^3!` is `2^(3!)`
 */
const BP = { additive: 10, multiplicative: 20, prefix: 25, power: 30, postfix: 40 } as const;

interface Infix { readonly op: '+' | '-' | '*' | '/' | '^'; readonly left: number; readonly right: number; readonly implicit: boolean }

const INFIX: Partial<Record<TokenKind, Infix>> = {
  '+': { op: '+', left: BP.additive, right: BP.additive + 1, implicit: false },
  '-': { op: '-', left: BP.additive, right: BP.additive + 1, implicit: false },
  '*': { op: '*', left: BP.multiplicative, right: BP.multiplicative + 1, implicit: false },
  '/': { op: '/', left: BP.multiplicative, right: BP.multiplicative + 1, implicit: false },
  '^': { op: '^', left: BP.power, right: BP.power, implicit: false }
};
const IMPLICIT_MULTIPLICATION: Infix = { op: '*', left: BP.multiplicative, right: BP.multiplicative + 1, implicit: true };

/** Tokens that compare two expressions (#376). They bind looser than every arithmetic operator: `2x + 1 < y` compares a sum. */
const COMPARISON: ReadonlySet<TokenKind> = new Set<TokenKind>(['<', '<=', '>', '>=', '=']);

/** Tokens that can start an operand, and therefore continue a product by juxtaposition (`2x`, `2(3)`, `(1)(2)`). */
const STARTS_OPERAND: ReadonlySet<TokenKind> = new Set<TokenKind>(['number', 'name', '(']);

/**
 * Parses one row: an empty row, an expression, a variable definition `a=...`, a one-parameter function definition
 * `f(x)=...`, or a relation such as `y < 2x + 1`, `x^2 + y^2 = 25` or `1 < x < 3` (#376). A row that starts `name =` is
 * always a definition, so `a = 2` and `y = 2x + 1` keep their meaning; the graph also draws a definition of `x` or `y`
 * (`relationOf`). Applies the per-row limits of ADR 0004 (characters, syntax nodes, depth). Spans in the result and in any
 * failure are offsets into `text`. Never throws.
 */
export function parseRow(text: string): ParseOutcome {
  try {
    if (text.length > LIMITS.maxCharacters) {
      throw new CalcFailure('limitExceeded', { start: LIMITS.maxCharacters, end: text.length },
        `A row can have at most ${LIMITS.maxCharacters} characters.`);
    }
    return { ok: true, row: new RowParser(tokenize(text)).parse() };
  } catch (error) {
    if (error instanceof CalcFailure) return { ok: false, failure: error.toFailure() };
    throw error;
  }
}

type DefinitionHead =
  | { readonly kind: 'variable'; readonly name: string; readonly nameSpan: Span }
  | { readonly kind: 'function'; readonly name: string; readonly nameSpan: Span; readonly parameter: string; readonly parameterSpan: Span };

class RowParser {
  private position = 0;
  private nodeCount = 0;

  constructor(private readonly tokens: readonly Token[]) {}

  parse(): ParsedRow {
    if (this.peek().kind === 'end') return { kind: 'blank' };
    const head = this.readDefinitionHead();
    if (head) {
      const expression = this.parseExpression(0, 0);
      const leftover = this.peek();
      if (leftover.kind !== 'end') throw this.unexpected(leftover);
      return { ...head, expression };
    }
    const comparison = this.parseComparison(0);
    const leftover = this.peek();
    if (leftover.kind !== 'end') throw this.unexpected(leftover);
    return comparison.ops.length ? { kind: 'relation', comparison } : { kind: 'expression', expression: comparison.operands[0]! };
  }

  /**
   * The one grammar of comparisons (#376): expressions joined by `<`, `<=`, `>`, `>=` or `=`, loosest of all, so each side is a
   * whole expression. With no operator it is that one expression. A chain (`1 < x < 3`) is kept as a chain: what it means is
   * for the reader of the row to say, and the graph of #376 says it does not draw one. `==` is not an operator: the second
   * `=` is unexpected, where it stands.
   */
  private parseComparison(depth: number): Comparison {
    const operands = [this.parseExpression(0, depth)];
    const ops: ComparisonOp[] = [];
    const opSpans: Span[] = [];
    for (let token = this.peek(); COMPARISON.has(token.kind); token = this.peek()) {
      this.position += 1;
      ops.push(token.kind as ComparisonOp);
      opSpans.push(token.span);
      operands.push(this.parseExpression(0, depth));
    }
    return { operands, ops, opSpans, span: { start: operands[0]!.span.start, end: operands[operands.length - 1]!.span.end } };
  }

  /**
   * Recognizes `name =` or `name ( name ) =` at the start of the row and consumes it. A call of a built-in function is never a
   * head: `abs(x) = y` and `sqrt(x + 1) = y` compare two sides (#376), as `y = abs(x)` does written the other way round.
   */
  private readDefinitionHead(): DefinitionHead | null {
    const [first, second, third, fourth, fifth] = this.tokens;
    if (first?.kind !== 'name') return null;
    if (second?.kind === '=') {
      this.reserve(first);
      this.position = 2;
      return { kind: 'variable', name: first.text, nameSpan: first.span };
    }
    if (second?.kind !== '(' || BUILTINS.has(first.text)) return null;
    if (third?.kind === 'name' && fourth?.kind === ')' && fifth?.kind === '=') {
      this.reserve(first);
      this.reserve(third);
      this.position = 5;
      return { kind: 'function', name: first.text, nameSpan: first.span, parameter: third.text, parameterSpan: third.span };
    }
    this.rejectMalformedFunctionHead();
    return null;
  }

  /** `f(x, y) = ...` and `f(2) = ...` look like definitions but are not ones this calculator has. */
  private rejectMalformedFunctionHead(): void {
    let depth = 0;
    let commas = 0;
    for (let i = 1; i < this.tokens.length; i += 1) {
      const token = this.tokens[i]!;
      if (token.kind === '(') depth += 1;
      else if (token.kind === ')') {
        depth -= 1;
        if (depth > 0) continue;
        if (this.tokens[i + 1]?.kind !== '=') return;
        const span = { start: this.tokens[2]!.span.start, end: token.span.start };
        if (commas > 0) throw new CalcFailure('arity', span, 'A user function takes exactly one parameter.');
        throw new CalcFailure('syntax', span, 'A function definition needs a single parameter name, as in f(x)=x^2.');
      } else if (token.kind === ',' && depth === 1) commas += 1;
    }
  }

  private reserve(token: Token): void {
    if (isReservedName(token.text)) {
      throw new CalcFailure('syntax', token.span, `'${token.text}' is a built-in name and cannot be redefined.`);
    }
  }

  /** Pratt loop: parse one operand, then keep absorbing operators that bind at least as tightly as `minimum`. */
  private parseExpression(minimum: number, depth: number): Node {
    let left = this.parsePrefix(minimum, depth);
    for (;;) {
      const token = this.peek();
      if (token.kind === '!') {
        this.position += 1;
        left = this.make({ type: 'factorial', operand: left, span: { start: left.span.start, end: token.span.end } });
        continue;
      }
      const infix = INFIX[token.kind] ?? (STARTS_OPERAND.has(token.kind) ? IMPLICIT_MULTIPLICATION : undefined);
      if (!infix || infix.left < minimum) return left;
      if (!infix.implicit) this.position += 1;
      const right = this.parseExpression(infix.right, this.enter(depth, token));
      left = this.make({
        type: 'binary', op: infix.op, left, right, implicit: infix.implicit,
        span: { start: left.span.start, end: right.span.end }
      });
    }
  }

  private parsePrefix(minimum: number, depth: number): Node {
    const token = this.take();
    switch (token.kind) {
      case 'number':
        return this.make({ type: 'number', value: token.value!, span: token.span });
      case 'name':
        return this.peek().kind === '(' ? this.parseCall(token, depth) : this.make({ type: 'name', name: token.text, span: token.span });
      case '(': {
        const inner = this.parseExpression(0, this.enter(depth, token));
        const close = this.expect(')');
        // The group has no node of its own; the inner node's span widens to include the parentheses.
        return { ...inner, span: { start: token.span.start, end: close.span.end } };
      }
      case '+':
      case '-': {
        // Never looser than the surrounding operator, so `2^-3*4` is `(2^-3)*4`.
        const operand = this.parseExpression(Math.max(BP.prefix, minimum), this.enter(depth, token));
        return this.make({ type: 'unary', op: token.kind, operand, span: { start: token.span.start, end: operand.span.end } });
      }
      default:
        throw this.unexpected(token);
    }
  }

  private parseCall(name: Token, depth: number): Node {
    const open = this.take();
    const inner = this.enter(depth, open);
    const args: Node[] = [];
    if (this.peek().kind !== ')') {
      for (;;) {
        args.push(this.parseExpression(0, inner));
        if (this.peek().kind !== ',') break;
        this.position += 1;
      }
    }
    const close = this.expect(')');
    return this.make({ type: 'call', name: name.text, nameSpan: name.span, args, span: { start: name.span.start, end: close.span.end } });
  }

  private make<T extends Node>(node: T): T {
    this.nodeCount += 1;
    if (this.nodeCount > LIMITS.maxNodes) {
      throw new CalcFailure('limitExceeded', node.span, `A row can have at most ${LIMITS.maxNodes} syntax nodes.`);
    }
    return node;
  }

  /** Depth of the construct that `token` opens; fails when it would nest too deeply. */
  private enter(depth: number, token: Token): number {
    if (depth + 1 > LIMITS.maxDepth) {
      throw new CalcFailure('limitExceeded', token.span, `Expressions can nest at most ${LIMITS.maxDepth} levels deep.`);
    }
    return depth + 1;
  }

  private peek(): Token {
    return this.tokens[this.position]!;
  }

  private take(): Token {
    const token = this.peek();
    // Never step past the final `end` token.
    if (token.kind !== 'end') this.position += 1;
    return token;
  }

  private expect(kind: TokenKind): Token {
    const token = this.peek();
    if (token.kind !== kind) throw this.unexpected(token, `Expected '${kind}'`);
    return this.take();
  }

  private unexpected(token: Token, prefix = 'Unexpected'): CalcFailure {
    const found = token.kind === 'end' ? 'the end of the row' : `'${token.text}'`;
    const hint = COMPARISON.has(token.kind) ? ' (a row can hold one definition, written name=... or f(x)=..., or compare two sides, as in y<2x+1)' : '';
    const message = prefix === 'Unexpected' ? `Unexpected ${found}${hint}.` : `${prefix} but found ${found}.`;
    return new CalcFailure('syntax', token.span, message);
  }
}
