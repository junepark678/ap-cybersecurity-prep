import { freeNames, INDEXED_CALLS, mentionsName, PATH_PARAMETER, type CallNode, type Comparison, type ComparisonOp, type Node, type ParsedRow, type Piece } from './ast';
import { CalcFailure } from './errors';
import { ALSO_VALUES, BUILTINS, CONSTANTS, ENDLESS, isEndless, isReservedName, LOG_BASE } from './functions';
import { LIMITS } from './limits';
import { isCall, isPair, onlyLetter, rowNames, type Names } from './names';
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
 *   ! %  (postfix)    40   so `2^3!` is `2^(3!)`
 */
const BP = { additive: 10, multiplicative: 20, prefix: 25, power: 30, postfix: 40 } as const;

interface Infix { readonly op: '+' | '-' | '*' | '/' | '^'; readonly left: number; readonly right: number; readonly implicit: boolean }

const infix = (op: Infix['op'], left: number, right = left + 1, implicit = false): Infix => ({ op, left, right, implicit });

const INFIX: Partial<Record<TokenKind, Infix>> = {
  '+': infix('+', BP.additive), '-': infix('-', BP.additive), '*': infix('*', BP.multiplicative), '/': infix('/', BP.multiplicative),
  '^': infix('^', BP.power, BP.power)
};
const IMPLICIT_MULTIPLICATION = infix('*', BP.multiplicative, undefined, true);

/** Tokens that compare two expressions (#376). They bind looser than every arithmetic operator: `2x + 1 < y` compares a sum. */
const COMPARISON: ReadonlySet<TokenKind> = new Set<TokenKind>(['<', '<=', '>', '>=', '=']);

/** Tokens that can start an operand, and therefore continue a product by juxtaposition (`2x`, `2(3)`, `(1)(2)`). */
const STARTS_OPERAND: ReadonlySet<TokenKind> = new Set<TokenKind>(['number', 'name', '(']);

/**
 * Parses one row: an empty row, an expression, a variable definition `a=...`, a one-parameter function definition
 * `f(x)=...`, or a relation such as `y < 2x + 1`, `x^2 + y^2 = 25` or `1 < x < 3` (#376). A row that starts `name =` is
 * always a definition, but for x and y: `x = 3` and `y = 2x + 1` are lines and give nothing a value (#720). Applies the per-row limits of ADR 0004 (characters, syntax nodes, depth). Spans in the result and in any
 * failure are offsets into `text`. Never throws. `names` are those the other rows define (`namesOf`): `ab` is a product unless
 * a row defines it, and so is `a(b + c)` unless `a` is a function.
 */
export function parseRow(text: string, names?: Names): ParseOutcome {
  try {
    if (text.length > LIMITS.maxCharacters) {
      throw new CalcFailure('limitExceeded', { start: LIMITS.maxCharacters, end: text.length },
        `at most ${LIMITS.maxCharacters} characters`);
    }
    const known = rowNames(text, names);
    return { ok: true, row: new RowParser(joinThousands(tokenize(text, known), known, isPair(text)), known).parse() };
  } catch (error) {
    if (error instanceof CalcFailure) return { ok: false, failure: error.toFailure() };
    throw error;
  }
}

/** From the start of one part to the end of another. */
const across = (first: { readonly span: Span }, last: { readonly span: Span }): Span => ({ start: first.span.start, end: last.span.end });

/** Three digits with nothing between them and the comma before. */
const THOUSAND = /^\d{3}(?:\.\d*)?$/;

/**
 * `1,250.50` as one number (#720), where a comma can part nothing: not between the arguments of a call or the pieces of a
 * function, nor in a row that is a pair, so `max(1,200)` has two arguments and `(1,200)` is a point.
 */
function joinThousands(tokens: readonly Token[], names: Names, pair: boolean): readonly Token[] {
  if (!tokens.some(token => token.kind === ',')) return tokens;
  const joined: Token[] = [];
  const parted = [false];
  for (let index = 0; index < tokens.length; index += 1) {
    const token = tokens[index]!;
    const before = joined[joined.length - 1];
    const next = tokens[index + 1];
    if (token.kind === '(') {
      const calls = before?.kind === 'name' ? isCall(before.text, names, token.span.start > before.span.end) : before?.kind === "'" || joined[joined.length - 2]?.kind === '_';
      parted.push(calls || (pair && index === 0));
    } else if (token.kind === '{') parted.push(true);
    else if (token.kind === ')' || token.kind === '}') { if (parted.length > 1) parted.pop(); }
    else if (token.kind === ',' && !parted[parted.length - 1] && before?.kind === 'number' && /^\d{1,3}(?:,\d{3})*$/.test(before.text)
      && next && THOUSAND.test(next.text) && before.span.end === token.span.start && token.span.end === next.span.start) {
      const text = `${before.text},${next.text}`;
      joined[joined.length - 1] = { kind: 'number', text, span: across(before, next), value: Number(text.replace(/,/g, '')) };
      index += 1;
      continue;
    }
    joined.push(token);
  }
  return joined;
}

/** `text` without the commas that only part thousands. */
export function withoutThousands(text: string, names?: Names): string {
  try {
    const known = rowNames(text, names);
    let plain = '';
    let from = 0;
    for (const { kind, span } of joinThousands(tokenize(text, known), known, isPair(text))) {
      if (kind !== 'number') continue;
      plain += text.slice(from, span.start) + text.slice(span.start, span.end).replace(/,/g, '');
      from = span.end;
    }
    return plain + text.slice(from);
  } catch (error) {
    if (error instanceof CalcFailure) return text;
    throw error;
  }
}

/** The name of a polar row's radius: `r = 1 + cos(theta)` (#363). */
const POLAR_RADIUS = 'r';

/** The row `seq(term, n, from, to)` draws: its parts, from a call `checkIndexedCall` has already checked. */
function sequenceRow(call: CallNode): ParsedRow {
  const index = call.args[1]!;
  if (index.type !== 'name') throw new Error('The index of a sequence is a name.');
  return { kind: 'sequence', term: call.args[0]!, index: index.name, indexSpan: index.span, from: call.args[2]!, to: call.args[3]!, span: call.span };
}

/** Stands for the letter of a derivative until it is known. */
const ITSELF = '';

type DefinitionHead =
  | { readonly kind: 'variable'; readonly name: string; readonly nameSpan: Span }
  | { readonly kind: 'function'; readonly name: string; readonly nameSpan: Span; readonly parameter: string; readonly parameterSpan: Span };

class RowParser {
  private position = 0;
  private nodeCount = 0;
  private readonly sequenceCalls: CallNode[] = [];

  constructor(private readonly tokens: readonly Token[], private readonly names: Names) {}

  parse(): ParsedRow {
    const row = this.parseRow();
    // `seq(...)` draws a sequence, so it is a whole row and never an operand: the one place it is allowed is here.
    const sequence = this.sequenceCalls[0];
    if (!sequence) return row;
    if (this.sequenceCalls.length === 1 && row.kind === 'expression' && row.expression === sequence) return sequenceRow(sequence);
    const stray = row.kind === 'expression' && row.expression === sequence ? this.sequenceCalls[1]! : sequence;
    throw new CalcFailure('syntax', stray.nameSpan, 'seq is a row of its own');
  }

  private parseRow(): ParsedRow {
    if (this.peek().kind === 'end') return { kind: 'blank' };
    const parametric = this.parseParametric();
    if (parametric) return parametric;
    const head = this.readDefinitionHead();
    if (head) {
      const expression = this.parseExpression(0, 0);
      // `r = f(theta)` is a polar curve when it uses theta (#363): such a row defines no `r`, and `theta` is its parameter.
      // So is `r = 3 : 0 <= theta <= 2pi`: a radius that does not change, with the range that says it is a curve and not a value.
      if (head.kind === 'variable' && head.name === POLAR_RADIUS) {
        const uses = mentionsName(expression, PATH_PARAMETER.polar);
        const colon = this.peek();
        if (uses || colon.kind === ':') {
          const range = this.parseRange();
          const names = range?.operands.length === 3 && range.operands[1]!.type === 'name' && range.operands[1]!.name === PATH_PARAMETER.polar;
          if (!uses && !names) throw this.unexpected(colon);
          return { kind: 'polar', radius: expression, range, span: { start: head.nameSpan.start, end: (range ?? expression).span.end } };
        }
      }
      this.finished();
      return { ...head, expression };
    }
    const comparison = this.parseComparison(0);
    const [first, second] = this.tokens;
    if (comparison.ops.length > 1 && second?.kind === '=' && (first!.text === 'x' || first!.text === 'y')) {
      throw this.unexpected({ kind: comparison.ops[1]!, text: comparison.ops[1]!, span: comparison.opSpans[1]! });
    }
    this.finished();
    return comparison.ops.length ? { kind: 'relation', comparison } : { kind: 'expression', expression: comparison.operands[0]! };
  }

  /**
   * `(x(t), y(t))`, with an optional `: lo <= t <= hi` (#363). It is a pair only when the first parenthesis closes on a comma
   * at its own level and nothing but the end of the row or a `:` follows it, so `(1 + 2) * 3` and `(2)(3)` are untouched and
   * `(1, 2) + 3` keeps failing at its comma.
   */
  private parseParametric(): ParsedRow | null {
    if (this.peek().kind !== '(') return null;
    let depth = 0;
    let commas = 0;
    let close = -1;
    for (let index = 0; index < this.tokens.length && close < 0; index += 1) {
      const kind = this.tokens[index]!.kind;
      if (kind === '(' || kind === '{') depth += 1;
      else if (kind === ')' || kind === '}') {
        depth -= 1;
        if (depth === 0) close = index;
      } else if (kind === ',' && depth === 1) commas += 1;
    }
    const after = close < 0 ? undefined : this.tokens[close + 1]?.kind;
    if (commas === 0 || (after !== 'end' && after !== ':')) return null;
    const open = this.take();
    const inner = this.enter(0, open);
    const x = this.parseExpression(0, inner);
    this.expect(',');
    const y = this.parseExpression(0, inner);
    if (this.peek().kind === ',') {
      throw new CalcFailure('syntax', this.peek().span, 'a pair has two parts');
    }
    const end = this.expect(')');
    const range = this.parseRange();
    return { kind: 'parametric', x, y, range, span: across(open, range ?? end) };
  }

  /** An optional `: <comparison>` after a path's expressions: the range of its parameter, read by the one grammar of comparisons. */
  private parseRange(): Comparison | null {
    if (this.peek().kind !== ':') {
      this.finished();
      return null;
    }
    this.take();
    const range = this.parseComparison(0);
    this.finished();
    if (!range.ops.length) throw new CalcFailure('syntax', range.span, 'range expected');
    return range;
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
      this.take();
      ops.push(token.kind as ComparisonOp);
      opSpans.push(token.span);
      operands.push(this.parseExpression(0, depth));
    }
    return { operands, ops, opSpans, span: across(operands[0]!, operands[operands.length - 1]!) };
  }

  /**
   * Recognizes `name =` or `name ( name ) =` at the start of the row and consumes it. A call of a built-in function is never a
   * head: `abs(x) = y` and `sqrt(x + 1) = y` compare two sides (#376), as `y = abs(x)` does written the other way round.
   */
  private readDefinitionHead(): DefinitionHead | null {
    const [first, second, third, fourth, fifth] = this.tokens;
    if (first?.kind !== 'name') return null;
    if (second?.kind === '=') {
      if (first.text === 'x' || first.text === 'y') return null;
      if (!ALSO_VALUES.has(first.text)) this.reserve(first);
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
    this.rejectMalformedFunctionHead(this.calls(first, second));
    return null;
  }

  /** `f(x, y) = ...` and `f(2) = ...` look like definitions but are not ones this calculator has. `x(x - 3) = 0` is a product. */
  private rejectMalformedFunctionHead(called: boolean): void {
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
        if (commas > 0) throw new CalcFailure('arity', span, 'one parameter');
        if (called) throw new CalcFailure('syntax', span, 'one parameter');
      } else if (token.kind === ',' && depth === 1) commas += 1;
    }
  }

  private calls(name: Token, open: Token): boolean {
    return isCall(name.text, this.names, open.span.start > name.span.end);
  }

  private reserve(token: Token): void {
    if (isReservedName(token.text)) {
      throw new CalcFailure('syntax', token.span, `'${token.text}' is a built-in name`);
    }
  }

  /** Pratt loop: parse one operand, then keep absorbing operators that bind at least as tightly as `minimum`. */
  private parseExpression(minimum: number, depth: number): Node {
    let left = this.parsePrefix(minimum, depth);
    for (;;) {
      const token = this.peek();
      if (token.kind === '!') {
        this.take();
        left = this.make({ type: 'factorial', operand: left, span: across(left, token) });
        continue;
      }
      if (token.kind === '%') {
        const last = this.tokens[this.position - 1]!.kind;
        if (last !== 'number' && last !== ')') throw this.unexpected(token);
        this.take();
        const hundred = this.make<Node>({ type: 'number', value: 100, span: token.span });
        left = this.make({ type: 'binary', op: '/', left, right: hundred, implicit: false, span: across(left, token) });
        continue;
      }
      const next = INFIX[token.kind] ?? (STARTS_OPERAND.has(token.kind) ? IMPLICIT_MULTIPLICATION : undefined);
      if (!next || next.left < minimum) return left;
      if (!next.implicit) this.take();
      const right = this.parseExpression(next.right, this.enter(depth, token));
      left = this.make({ type: 'binary', op: next.op, left, right, implicit: next.implicit, span: across(left, right) });
    }
  }

  private parsePrefix(minimum: number, depth: number): Node {
    const token = this.take();
    switch (token.kind) {
      case 'number':
        return this.make({ type: 'number', value: token.value!, span: token.span, literal: token.text });
      case 'name':
        if (this.peek().kind === '_') return this.parseLogarithm(token, depth);
        if (this.peek().kind === "'") return this.parsePrimes(token, depth);
        // A name that is no function multiplies the parentheses after it, as a number does.
        return this.peek().kind === '(' && this.calls(token, this.peek()) ? this.parseCall(token, depth)
          : this.make({ type: 'name', name: isEndless(token.text) ? ENDLESS : token.text, span: token.span, ...this.runOf(this.position - 1) });
      case '(': {
        const inner = this.parseExpression(0, this.enter(depth, token));
        const close = this.expect(')');
        // The group has no node of its own; the inner node's span widens to include the parentheses.
        return { ...inner, span: across(token, close) };
      }
      case '{':
        return this.parsePiecewise(token, depth);
      case '+':
      case '-': {
        // Never looser than the surrounding operator, so `2^-3*4` is `(2^-3)*4`.
        const operand = this.parseExpression(Math.max(BP.prefix, minimum), this.enter(depth, token));
        return this.make({ type: 'unary', op: token.kind, operand, span: across(token, operand) });
      }
      default:
        throw this.unexpected(token);
    }
  }

  /** The letters without a gap that the name at `at` is one of, if a parenthesis follows them at once and the last is no function. */
  private runOf(at: number): { readonly run?: Span } {
    const joined = (index: number): boolean => this.tokens[index]?.kind === 'name' && this.tokens[index]!.span.end === this.tokens[index + 1]?.span.start;
    let [first, last] = [at, at];
    while (joined(first - 1)) first -= 1;
    while (joined(last) && this.tokens[last + 1]!.kind === 'name') last += 1;
    const { kind, text } = this.tokens[last]!;
    if (kind !== 'name' || BUILTINS.has(text) || this.names.get(text) === 'function') return {};
    return first < last && joined(last) && this.tokens[last + 1]!.kind === '(' ? { run: across(this.tokens[first]!, this.tokens[last]!) } : {};
  }

  /** `log_2(x)`, `log_b(x)`, `log_(1/2)(x)`: the base is one number, one name or a group. */
  private parseLogarithm(name: Token, depth: number): Node {
    this.take();
    const token = this.peek();
    if (token.kind !== 'number' && token.kind !== 'name' && token.kind !== '(') throw this.unexpected(token);
    this.take();
    let base: Node;
    if (token.kind === '(') {
      const group = this.parseExpression(0, this.enter(depth, token));
      base = { ...group, span: across(token, this.expect(')')) };
    } else base = this.make(token.kind === 'number' ? { type: 'number', value: token.value!, span: token.span, literal: token.text } : { type: 'name', name: token.text, span: token.span });
    const open = this.expect('(');
    const x = this.parseExpression(0, this.enter(depth, open));
    const close = this.expect(')');
    return this.make<CallNode>({ type: 'call', name: LOG_BASE, nameSpan: name.span, args: [x, base], span: across(name, close) });
  }

  /** `f'(2)`, `f''(x)`: the derivative of a row's function there. */
  private parsePrimes(name: Token, depth: number): Node {
    const first = this.peek();
    let primes = 0;
    for (; this.peek().kind === "'"; primes += 1) this.take();
    if (BUILTINS.has(name.text) || !isCall(name.text, this.names)) throw this.unexpected(first);
    if (this.peek().kind !== '(') throw this.unexpected(this.peek(), '(');
    const call = this.parseCall(name, depth) as CallNode;
    if (call.args.length !== 1) return call;
    const { span, nameSpan } = call;
    // `x'(2)` of `x(t) = t^2`: with the letter x it would no longer be a function inside.
    const variable = name.text === 'x' ? 't' : 'x';
    const letter = (): Node => this.make({ type: 'name', name: variable, span });
    let body: Node = this.make<CallNode>({ ...call, args: [letter()] });
    for (; primes > 0; primes -= 1) {
      body = this.make<CallNode>({ type: 'call', name: 'derivative', nameSpan, args: [body, primes > 1 ? letter() : call.args[0]!], span, ...(variable === 'x' ? {} : { variable }) });
    }
    return body;
  }

  private parseCall(name: Token, depth: number): Node {
    const calculus = name.text === 'derivative' || name.text === 'integral';
    const run = this.runOf(this.position - 1);
    const open = this.take();
    const inner = this.enter(depth, open);
    const args: Node[] = [];
    if (this.peek().kind !== ')') {
      for (;;) {
        // `derivative(x^2)` and `derivative(t^2,,t)` have no place: they are the derivative at the letter itself.
        const nowhere = name.text === 'derivative' && args.length === 1 && (this.peek().kind === ',' || this.peek().kind === ')');
        args.push(nowhere ? this.itself(this.peek()) : this.parseExpression(0, inner));
        if (this.peek().kind !== ',') break;
        this.take();
      }
    }
    const close = this.expect(')');
    if (calculus && args.length) return this.calculusCall(name, args, across(name, close));
    const call = this.make<CallNode>({ type: 'call', name: name.text, nameSpan: name.span, args, span: across(name, close), ...run });
    if (INDEXED_CALLS.includes(call.name)) this.checkIndexedCall(call);
    return call;
  }

  private itself(token: Token): Node {
    return { type: 'name', name: ITSELF, span: { start: token.span.start, end: token.span.start } };
  }

  /**
   * `integral(t^2, 0, 1)`, and with its letter said last, `integral(a t^2, 0, 1, t)` (#720). Without it the letter is x where
   * the expression has one, and else the only letter in it that nothing gives a value. Where there are more it stays x, and
   * the letters are missing as they are in any row.
   */
  private calculusCall(name: Token, given: readonly Node[], span: Span): Node {
    const count = name.text === 'derivative' ? 2 : 3;
    const last = given[count];
    const said = given.length === count + 1 && last?.type === 'name' && !isReservedName(last.name) ? last.name : null;
    const args = said === null ? [...given] : given.slice(0, count);
    const variable = said ?? this.letterOf(args[0]!);
    if (name.text === 'derivative' && args.length === 1) args.push(this.itself({ ...name, span: { start: span.end - 1, end: span.end } }));
    const at = args[1];
    if (at?.type === 'name' && at.name === ITSELF) args[1] = this.make({ ...at, name: variable });
    return this.make<CallNode>({ type: 'call', name: name.text, nameSpan: name.span, args, span, ...(variable === 'x' ? {} : { variable }) });
  }

  private letterOf(expression: Node): string {
    return mentionsName(expression, 'x') ? 'x'
      : onlyLetter(freeNames(expression, name => this.names.has(name) || isReservedName(name))) ?? 'x';
  }

  /** `sum(term, k, from, to)` and `seq(term, n, from, to)`: four arguments, the second a plain name of the index (#363). */
  private checkIndexedCall(call: CallNode): void {
    if (call.args.length !== 4) {
      throw new CalcFailure('arity', call.span, `${call.name} takes 4 arguments`);
    }
    const index = call.args[1]!;
    if (index.type !== 'name') {
      throw new CalcFailure('syntax', index.span, `the second argument names the index`);
    }
    if (CONSTANTS.has(index.name) || BUILTINS.has(index.name)) {
      throw new CalcFailure('syntax', index.span, `'${index.name}' is a built-in name`);
    }
    if (call.name === 'seq') this.sequenceCalls.push(call);
  }

  /**
   * `{ condition : value, ..., value }` (#363). Every condition is read by `parseComparison`, the one grammar of comparisons,
   * so a piece's `0 <= x < 2` is the chain a relation row would read. The piece without a condition applies wherever no
   * earlier piece does and can only be last.
   */
  private parsePiecewise(open: Token, depth: number): Node {
    const inner = this.enter(depth, open);
    const pieces: Piece[] = [];
    for (;;) {
      if (pieces.length >= LIMITS.maxPieces) {
        throw new CalcFailure('limitExceeded', this.peek().span, `at most ${LIMITS.maxPieces} pieces`);
      }
      const start = this.peek().span.start;
      const first = this.parseComparison(inner);
      let piece: Piece;
      if (this.peek().kind === ':') {
        this.take();
        const value = this.parseExpression(0, inner);
        piece = { condition: first, value, span: { start, end: value.span.end } };
      } else if (first.ops.length === 0) {
        piece = { condition: null, value: first.operands[0]!, span: first.span };
      } else {
        throw new CalcFailure('syntax', first.opSpans[0]!, "a condition needs a value after a colon");
      }
      pieces.push(piece);
      if (this.peek().kind !== ',') break;
      if (piece.condition === null) {
        throw new CalcFailure('syntax', this.peek().span, 'the piece without a condition is the last');
      }
      this.take();
    }
    const close = this.expect('}');
    return this.make({ type: 'piecewise', pieces, span: across(open, close) });
  }

  private make<T extends Node>(node: T): T {
    this.nodeCount += 1;
    if (this.nodeCount > LIMITS.maxNodes) {
      throw new CalcFailure('limitExceeded', node.span, `at most ${LIMITS.maxNodes} nodes`);
    }
    return node;
  }

  /** Depth of the construct that `token` opens; fails when it would nest too deeply. */
  private enter(depth: number, token: Token): number {
    if (depth + 1 > LIMITS.maxDepth) {
      throw new CalcFailure('limitExceeded', token.span, `at most ${LIMITS.maxDepth} deep`);
    }
    return depth + 1;
  }

  /** Nothing is left of the row. */
  private finished(): void {
    if (this.peek().kind !== 'end') throw this.unexpected(this.peek());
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
    if (token.kind !== kind) throw this.unexpected(token, kind);
    return this.take();
  }

  private unexpected(token: Token, expected?: string): CalcFailure {
    const found = token.kind === 'end' ? 'the end of the row' : `'${token.text}'`;
    return new CalcFailure('syntax', token.span, expected ? `Expected '${expected}' but found ${found}.` : `Unexpected ${found}.`);
  }
}
