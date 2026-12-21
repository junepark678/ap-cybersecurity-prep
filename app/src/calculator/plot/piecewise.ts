import { mentionsName, type Comparison, type Node, type PiecewiseNode } from '../ast';
import { LIMITS } from '../limits';
import type { Failure } from '../types';

/**
 * Pieces of a piecewise function as the graph marks them (ADR 0004, #363 amendment).
 *
 * The graph draws a piecewise function with the ordinary sampler, which already ends a piece at a jump or an undefined place and
 * never joins them. What it adds is the ends: a closed dot where a piece includes its end as written, an open circle where it
 * does not. That needs the conditions in a form it can read, so the graph accepts, in a piecewise function that is the whole
 * right-hand side of a row, only conditions that compare the variable with numbers:
 *
 *   x < b   x <= b   x > b   x >= b   x = b   b < x   a < x < b   a <= x < b   a > x >= b ...   (one direction in a chain)
 *
 * where a and b are any expression without x: numbers, rows (a slider's value), calls. They are evaluated, never solved for.
 * Any other condition (`x^2 < 4`, `sin(x) > 0`, a chain that turns back) still evaluates in the calculator, but the graph says
 * it cannot mark its ends and does not draw the row, rather than draw ends it cannot vouch for.
 *
 * Which piece applies is never decided here: a marker's side and openness come from evaluating the function's own selection
 * (`selectorOf`), at the end and a hair inside it, so overlapping pieces and an earlier piece that covers a later one's end are
 * judged as the function itself judges them.
 */
export interface PieceBound { readonly expression: Node; readonly closed: boolean }

export interface PieceSpec {
  readonly index: number;
  readonly lower: PieceBound | null;
  readonly upper: PieceBound | null;
  /** `x = b`: the piece is the single point b. */
  readonly point: Node | null;
}

export type PieceAnalysis =
  | { readonly ok: true; readonly pieces: readonly PieceSpec[] }
  | { readonly ok: false; readonly failure: Failure };

const ASCENDING = new Set(['<', '<=']);
const DESCENDING = new Set(['>', '>=']);

/** The bounds a condition puts on `name`, or null when it is not one of the forms above. */
function boundsOf(condition: Comparison, name: string): Omit<PieceSpec, 'index'> | null {
  const free = (node: Node): boolean => !mentionsName(node, name);
  const isName = (node: Node): boolean => node.type === 'name' && node.name === name;
  const { operands, ops } = condition;
  if (operands.length === 2) {
    const [left, right] = operands as [Node, Node], op = ops[0]!;
    if (isName(left) && free(right)) {
      if (op === '=') return { lower: null, upper: null, point: right };
      return op === '<' || op === '<=' ? { lower: null, upper: { expression: right, closed: op === '<=' }, point: null }
        : { lower: { expression: right, closed: op === '>=' }, upper: null, point: null };
    }
    if (isName(right) && free(left)) {
      if (op === '=') return { lower: null, upper: null, point: left };
      return op === '<' || op === '<=' ? { lower: { expression: left, closed: op === '<=' }, upper: null, point: null }
        : { lower: null, upper: { expression: left, closed: op === '>=' }, point: null };
    }
    return null;
  }
  if (operands.length === 3) {
    const [a, m, b] = operands as [Node, Node, Node];
    if (!isName(m) || !free(a) || !free(b)) return null;
    if (ASCENDING.has(ops[0]!) && ASCENDING.has(ops[1]!)) {
      return { lower: { expression: a, closed: ops[0] === '<=' }, upper: { expression: b, closed: ops[1] === '<=' }, point: null };
    }
    if (DESCENDING.has(ops[0]!) && DESCENDING.has(ops[1]!)) {
      return { lower: { expression: b, closed: ops[1] === '>=' }, upper: { expression: a, closed: ops[0] === '>=' }, point: null };
    }
  }
  return null;
}

/**
 * Reads every condition of `node`, a piecewise function of `name`, or says which one the graph cannot mark. A piece with no
 * condition applies to the rest and has no end of its own.
 */
export function analyzePiecewise(node: PiecewiseNode, name: string): PieceAnalysis {
  const pieces: PieceSpec[] = [];
  for (const [index, piece] of node.pieces.entries()) {
    if (!piece.condition) {
      pieces.push({ index, lower: null, upper: null, point: null });
      continue;
    }
    const bounds = boundsOf(piece.condition, name);
    if (!bounds) {
      return {
        ok: false,
        failure: {
          code: 'syntax', span: piece.condition.span,
          message: `The graph marks the ends of a piece whose condition compares ${name} with numbers, such as ${name} < 2, 0 <= ${name} < 3 or ${name} = 1. `
            + 'This condition has another form, so its ends cannot be drawn as open or closed.'
        }
      };
    }
    pieces.push({ index, ...bounds });
  }
  return { ok: true, pieces };
}

/** One end of a piece, drawn closed (the piece includes it) or open (it does not). */
export interface PieceMark {
  readonly piece: number;
  readonly x: number;
  readonly y: number;
  readonly closed: boolean;
}

/** An end that was left unmarked because the piece has no value there, with where. */
export interface UnmarkedEnd { readonly piece: number; readonly x: number }

export interface PieceMarks {
  readonly marks: readonly PieceMark[];
  readonly unmarked: readonly UnmarkedEnd[];
}

/** What the marker search needs from its caller: evaluating an expression with the variable bound (or no variable), as a value or a failure. */
export type Evaluate = (expression: Node, variable: number | null) => Generator<void, number | Failure>;

/** The same piecewise with each piece's value replaced by that piece's index, so evaluating it says which piece applies. */
export function selectorOf(node: PiecewiseNode): PiecewiseNode {
  return {
    ...node,
    pieces: node.pieces.map((piece, index) => ({ ...piece, value: { type: 'number', value: index, span: piece.value.span } }))
  };
}

/** How far to either side of an end the selection is read: a part in 10^9 of the end's size, never less than 10^-9. */
const INSIDE = 1e-9;

/**
 * The ends of the pieces of `node` as open and closed markers. The places are the numbers its conditions compare the variable
 * with (`analysis`). At each place b the function's own choice of piece is read just left of b, at b, and just right of b, never
 * decided here, so overlapping pieces and a piece that covers another's end are judged as the function judges them. Each side that
 * has a piece gets a marker at (b, that piece's own value at b): closed when the piece also applies at b itself, open when it does
 * not, so an open end shows where the curve is heading. A piece that applies only at b (`x = b`) is a closed marker alone. A place
 * where one piece applies on both sides and at b has no end. A piece that has no value at b is reported in `unmarked`. An open
 * marker where a closed one stands at the same point is dropped: the curve is continuous there.
 */
export function* pieceMarks(
  node: PiecewiseNode, analysis: readonly PieceSpec[], evaluate: Evaluate
): Generator<void, PieceMarks> {
  const selector = selectorOf(node);
  const places: number[] = [];
  for (const spec of analysis.slice(0, LIMITS.maxPieces)) {
    for (const expression of [spec.lower?.expression, spec.upper?.expression, spec.point ?? undefined]) {
      if (!expression) continue;
      const b = yield* evaluate(expression, null);
      if (typeof b === 'number' && !places.includes(b)) places.push(b);
    }
  }
  const selected = function* (x: number): Generator<void, number | null> {
    const result = yield* evaluate(selector, x);
    return typeof result === 'number' ? result : null;
  };
  const marks: PieceMark[] = [];
  const unmarked: UnmarkedEnd[] = [];
  for (const b of places) {
    const delta = Math.max(Math.abs(b), 1) * INSIDE;
    const left = yield* selected(b - delta);
    const here = yield* selected(b);
    const right = yield* selected(b + delta);
    if (left !== null && left === here && here === right) continue;
    const mark = function* (piece: number): Generator<void> {
      const y = yield* evaluate(node.pieces[piece]!.value, b);
      if (typeof y === 'number') marks.push({ piece, x: b, y, closed: piece === here });
      else unmarked.push({ piece, x: b });
    };
    for (const piece of new Set([left, right])) if (piece !== null) yield* mark(piece);
    if (here !== null && here !== left && here !== right) yield* mark(here);
  }
  const sameSpot = (a: PieceMark, b: PieceMark): boolean => a.x === b.x && Math.abs(a.y - b.y) <= 1e-9 * Math.max(1, Math.abs(a.y));
  const kept = marks.filter((mark, index) => marks.findIndex(other => sameSpot(other, mark) && other.closed === mark.closed) === index)
    .filter(mark => mark.closed || !marks.some(other => other.closed && sameSpot(other, mark)));
  kept.sort((a, b) => a.x - b.x || Number(b.closed) - Number(a.closed) || a.y - b.y);
  return { marks: kept, unmarked };
}

/** The piecewise function that is the whole of `node`, looking through nothing else: the form whose ends the graph marks. */
export const wholePiecewise = (node: Node): PiecewiseNode | null => (node.type === 'piecewise' ? node : null);
