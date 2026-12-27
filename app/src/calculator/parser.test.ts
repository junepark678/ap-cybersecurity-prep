import { describe, expect, it } from 'vitest';
import type { Node } from './ast';
import { LIMITS } from './limits';
import { parseRow } from './parser';
import { tokenize } from './tokenizer';
import { expectFailure } from './testing';

/** S-expression of a tree: `(+ 1 (* 2 3))`; implicit multiplication prints as `imp*`, negation as `neg`. */
function show(node: Node): string {
  switch (node.type) {
    case 'number': return String(node.value);
    case 'name': return node.name;
    case 'unary': return `(${node.op === '-' ? 'neg' : 'pos'} ${show(node.operand)})`;
    case 'factorial': return `(! ${show(node.operand)})`;
    case 'binary': return `(${node.implicit ? 'imp' : ''}${node.op} ${show(node.left)} ${show(node.right)})`;
    case 'call': return `(${node.name}${node.args.map(arg => ` ${show(arg)}`).join('')})`;
    case 'piecewise': return `(piecewise${node.pieces.map(piece => ` [${piece.condition ? `${showChain(piece.condition)} : ` : ''}${show(piece.value)}]`).join('')})`;
  }
}

const showChain = ({ operands, ops }: { operands: readonly Node[]; ops: readonly string[] }): string =>
  operands.map((operand, index) => (index ? ` ${ops[index - 1]} ` : '') + show(operand)).join('');

function tree(text: string): string {
  const outcome = parseRow(text);
  if (!outcome.ok) throw new Error(`${text}: ${JSON.stringify(outcome.failure)}`);
  if (outcome.row.kind === 'blank') throw new Error('blank');
  if (outcome.row.kind === 'relation') {
    const { operands, ops } = outcome.row.comparison;
    return operands.map((operand, index) => (index ? ` ${ops[index - 1]} ` : '') + show(operand)).join('');
  }
  if (!('expression' in outcome.row)) throw new Error(`${text}: a ${outcome.row.kind} row`);
  return show(outcome.row.expression);
}

describe('tokenizer', () => {
  it('splits numbers, names and punctuation with spans, and ends with an empty end token', () => {
    expect(tokenize('2e3 + x1').map(token => [token.kind, token.text, token.span.start, token.span.end])).toEqual([
      ['number', '2e3', 0, 3], ['+', '+', 4, 5], ['name', 'x1', 6, 8], ['end', '', 8, 8]
    ]);
  });

  it('reads 2e as the number 2 followed by the constant e, and 2e5 as scientific notation', () => {
    expect(tokenize('2e').map(token => token.kind)).toEqual(['number', 'name', 'end']);
    expect(tokenize('2e5')[0]).toMatchObject({ kind: 'number', value: 200000 });
    expect(tokenize('.5')[0]).toMatchObject({ kind: 'number', value: 0.5 });
    expect(tokenize('1.')[0]).toMatchObject({ kind: 'number', value: 1 });
  });
});

describe('Pratt parser', () => {
  it.each([
    ['1+2*3', '(+ 1 (* 2 3))'],
    ['1-2-3', '(- (- 1 2) 3)'],
    ['8/4/2', '(/ (/ 8 4) 2)'],
    ['2^3^2', '(^ 2 (^ 3 2))'],
    ['-2^2', '(neg (^ 2 2))'],
    ['-2*3', '(* (neg 2) 3)'],
    ['2*-3', '(* 2 (neg 3))'],
    ['2^-3*4', '(* (^ 2 (neg 3)) 4)'],
    ['2^-3^2', '(^ 2 (neg (^ 3 2)))'],
    ['2^3!', '(^ 2 (! 3))'],
    ['-3!', '(neg (! 3))'],
    ['2x^2', '(imp* 2 (^ x 2))'],
    ['x^2y', '(imp* (^ x 2) y)'],
    ['2(3+4)', '(imp* 2 (+ 3 4))'],
    ['(1+2)(3+4)', '(imp* (+ 1 2) (+ 3 4))'],
    ['1/2x', '(imp* (/ 1 2) x)'],
    ['2pi', '(imp* 2 pi)'],
    ['sin(x)cos(x)', '(imp* (sin x) (cos x))'],
    ['min(1,2+3)', '(min 1 (+ 2 3))'],
    ['f()', '(f)'],
    ['2 - -3', '(- 2 (neg 3))']
  ])('%s parses as %s', (text, expected) => {
    expect(tree(text)).toBe(expected);
  });

  it('gives every node the span of the text it came from, parentheses included', () => {
    const outcome = parseRow('(1+2)*sin(3)');
    if (!outcome.ok || outcome.row.kind !== 'expression') throw new Error('expected an expression');
    const product = outcome.row.expression;
    expect(product.span).toEqual({ start: 0, end: 12 });
    if (product.type !== 'binary') throw new Error('expected a product');
    expect(product.left.span).toEqual({ start: 0, end: 5 });
    expect(product.right.span).toEqual({ start: 6, end: 12 });
  });

  it('recognizes blank rows and definitions', () => {
    expect(parseRow('   ')).toEqual({ ok: true, row: { kind: 'blank' } });
    expect(parseRow('a = 2')).toMatchObject({ ok: true, row: { kind: 'variable', name: 'a', nameSpan: { start: 0, end: 1 } } });
    expect(parseRow('f(x)=x^2+a')).toMatchObject({
      ok: true, row: { kind: 'function', name: 'f', parameter: 'x', parameterSpan: { start: 2, end: 3 } }
    });
  });

  it('rejects definitions this calculator does not have', () => {
    expectFailure(failureOf('f(x,y)=x+y'), 'arity', { start: 2, end: 5 });
    expectFailure(failureOf('f(2)=3'), 'syntax', { start: 2, end: 3 });
    expectFailure(failureOf('pi=3'), 'syntax', { start: 0, end: 2 });
    expectFailure(failureOf('f(e)=e'), 'syntax', { start: 2, end: 3 });
    expectFailure(failureOf('a=b=2'), 'syntax', { start: 3, end: 4 });
  });
});

describe('comparisons and relations (#376)', () => {
  it('reads <, <=, > and >= as one token each, and = as its own', () => {
    expect(tokenize('y<=2x>=1<3>4=5').map(token => token.kind)).toEqual(
      ['name', '<=', 'number', 'name', '>=', 'number', '<', 'number', '>', 'number', '=', 'number', 'end']);
    expect(tokenize('a <= b').map(token => [token.kind, token.span.start, token.span.end])).toEqual(
      [['name', 0, 1], ['<=', 2, 4], ['name', 5, 6], ['end', 6, 6]]);
  });

  it('compares whole expressions, looser than every arithmetic operator', () => {
    expect(tree('y < 2x + 1')).toBe('y < (+ (imp* 2 x) 1)');
    expect(tree('x^2 + y^2 = 25')).toBe('(+ (^ x 2) (^ y 2)) = 25');
    expect(tree('-y >= x!')).toBe('(neg y) >= (! x)');
    expect(tree('1 < x <= 3')).toBe('1 < x <= 3');
  });

  it('takes name= for a definition, but not of x or y: those are lines (#720)', () => {
    expect(parseRow('y = 2x + 1')).toMatchObject({ ok: true, row: { kind: 'relation', comparison: { ops: ['='] } } });
    expect(parseRow('a = 2x + 1')).toMatchObject({ ok: true, row: { kind: 'variable', name: 'a' } });
    expect(parseRow('x(t) = cos(t)')).toMatchObject({ ok: true, row: { kind: 'function', name: 'x' } });
    expect(parseRow('x=3')).toMatchObject({ ok: true, row: { kind: 'relation', comparison: { ops: ['='] } } });
    expect(parseRow('2x + 1 = y')).toMatchObject({ ok: true, row: { kind: 'relation', comparison: { ops: ['='] } } });
  });

  it('reads a call of a built-in function on the left as a side, never as a definition, so either way round is a relation', () => {
    expect(tree('abs(x) = y')).toBe('(abs x) = y');
    expect(tree('sqrt(x+1)=y')).toBe('(sqrt (+ x 1)) = y');
    expect(tree('sin(x)=x')).toBe('(sin x) = x');
    expect(tree('ln(x) < y')).toBe('(ln x) < y');
    expect(parseRow('sqrt(x+1)=y')).toMatchObject({ ok: true, row: { kind: 'relation', comparison: { ops: ['='], opSpans: [{ start: 9, end: 10 }] } } });
    // A user function is still defined by its head, and a malformed head is still refused where it stands.
    expect(parseRow('g(x) = abs(x)')).toMatchObject({ ok: true, row: { kind: 'function', name: 'g', parameter: 'x' } });
    expectFailure(failureOf('g(x+1)=y'), 'syntax', { start: 2, end: 5 });
    expectFailure(failureOf('pi=3'), 'syntax', { start: 0, end: 2 });
  });

  it('records each operator and its span, and the span of the whole comparison', () => {
    const outcome = parseRow(' x <= y + 1 ');
    if (!outcome.ok || outcome.row.kind !== 'relation') throw new Error('not a relation');
    expect(outcome.row.comparison).toMatchObject({ ops: ['<='], opSpans: [{ start: 3, end: 5 }], span: { start: 1, end: 11 } });
  });

  it('rejects a comparison after a definition, a doubled =, and a missing side, where they stand', () => {
    expectFailure(failureOf('y = x < 3'), 'syntax', { start: 6, end: 7 });
    expectFailure(failureOf('f(x) = x <= 3'), 'syntax', { start: 9, end: 11 });
    expectFailure(failureOf('x == 3'), 'syntax', { start: 3, end: 4 });
    expectFailure(failureOf('x <'), 'syntax', { start: 3, end: 3 });
    expectFailure(failureOf('< 3'), 'syntax', { start: 0, end: 1 });
    expectFailure(failureOf('x => 3'), 'syntax', { start: 3, end: 4 });
  });

  it('reads a relation from a row of x or y, and none from other rows', () => {
    const relation = (text: string) => {
      const outcome = parseRow(text);
      if (!outcome.ok) throw new Error(text);
      return outcome.row.kind === 'relation' ? outcome.row.comparison : null;
    };
    expect(relation('y = x^2')).toMatchObject({ ops: ['='], operands: [{ type: 'name', name: 'y' }, { type: 'binary', op: '^' }] });
    expect(relation('x = 3')).toMatchObject({ ops: ['='], operands: [{ type: 'name', name: 'x' }, { type: 'number', value: 3 }] });
    expect(relation('y > 1')).toMatchObject({ ops: ['>'] });
    expect(relation('a = 3')).toBeNull();
    expect(relation('x^2')).toBeNull();
    expect(relation('f(x) = x')).toBeNull();
  });
});

function failureOf(text: string) {
  const outcome = parseRow(text);
  if (outcome.ok) throw new Error(`${text} should not parse`);
  return outcome.failure;
}

describe('ADR 0004 limits', () => {
  it('accepts exactly 512 characters and rejects the excess with that excess as the span', () => {
    expect(parseRow(`${' '.repeat(LIMITS.maxCharacters - 1)}1`).ok).toBe(true);
    expectFailure(failureOf(`${' '.repeat(LIMITS.maxCharacters)}1`), 'limitExceeded', { start: 512, end: 513 });
    expectFailure(failureOf('1'.repeat(600)), 'limitExceeded', { start: 512, end: 600 });
  });

  it('accepts 256 syntax nodes and rejects the node that would be the 257th', () => {
    const unaryPlus127 = `-1${'+1'.repeat(127)}`; // 128 numbers + 127 sums + 1 negation
    expect(parseRow(unaryPlus127).ok).toBe(true);
    const text = `1${'+1'.repeat(128)}`; // 129 numbers + 128 sums = 257
    expectFailure(failureOf(text), 'limitExceeded', { start: 0, end: text.length });
  });

  it('accepts 32 nested parentheses and rejects the 33rd at that parenthesis', () => {
    const nested = (depth: number) => `${'('.repeat(depth)}1${')'.repeat(depth)}`;
    expect(parseRow(nested(LIMITS.maxDepth)).ok).toBe(true);
    expectFailure(failureOf(nested(LIMITS.maxDepth + 1)), 'limitExceeded', { start: 32, end: 33 });
  });

  it('counts nested calls, prefix operators and right operands of ^ as depth too', () => {
    expect(parseRow(`${'-'.repeat(32)}1`).ok).toBe(true);
    expectFailure(failureOf(`${'-'.repeat(33)}1`), 'limitExceeded', { start: 32, end: 33 });
    expectFailure(failureOf(`${'abs('.repeat(33)}1${')'.repeat(33)}`), 'limitExceeded', { start: 4 * 32 + 3, end: 4 * 32 + 4 });
    expectFailure(failureOf(`${'2^'.repeat(33)}1`), 'limitExceeded', { start: 65, end: 66 });
  });

  it('does not count a long left-associative chain as nesting', () => {
    expect(parseRow(`1${'+1'.repeat(100)}`).ok).toBe(true);
  });
});
