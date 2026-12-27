import { mentionsName, PATH_PARAMETER, type CallNode, type Comparison, type ComparisonOp, type Node, type ParsedRow } from '../ast';
import { MathFailure } from '../errors';
import { evaluateRow, evaluateWith, type Binding, type Budget, type EvalContext } from '../evaluator';
import { BUILTINS } from '../functions';
import { LIMITS } from '../limits';
import type { Names } from '../names';
import { Pieces } from '../pieces';
import { parseRow, type ParseOutcome } from '../parser';
import { assertUniqueIds, planRowModel, type AnalyzedRow, type RowModel } from '../row-model';
import { finish } from '../scheduler';
import { isFailure, isValue, type Angle, type Failure, type Span } from '../types';
import { PATHS, type PathPoint, type PathRange, type PathSource, type SequenceSource } from './paths';
import { analyzePiecewise, pieceMarks, wholePiecewise, type Evaluate, type PieceMarks, type PieceSpec } from './piecewise';
import { roundingOf } from './rounding';

/**
 * One row of the calculator as the graph is given it: `f(x)=x^2-3` names a function, a bare expression such as `x^2-3`
 * is a function of `x`, `a=2` is a value other rows may use. `visible: false` keeps a row out of the graph and the
 * table, but not out of the names the other rows can use.
 */
export interface PlotFunction { readonly id: string; readonly text: string; readonly visible?: boolean }

/** What a graph needs from a function: its name for readouts, and a step-wise evaluator at one x. */
export interface PlottableFunction {
  readonly ok: true;
  readonly id: string;
  readonly text: string;
  /** `f(x)` for a definition, `y1`, `y2`... (by position among the rows given) for a bare expression. */
  readonly label: string;
  /**
   * Evaluates the function at `x`, one evaluation step per yield (the core's own steps, ADR 0004 section 1). Returns
   * the number or the failure, never both. Spends from `budget`. Calls share no state, so jobs may interleave. The
   * first call also evaluates the rows the function names (`a=2`, `g(x)=...`), spending from its own `LIMITS.maxSteps`.
   */
  readonly evaluate: (x: number, budget: Budget) => Generator<void, number | Failure>;
  /**
   * Set where the function has a derivative, an integral or a sum in it, its own or that of a function it calls (#720): the
   * evaluator for its drawing over a view of this width. It keeps the pieces of an integral with a moving bound.
   */
  readonly drawn?: (width: number) => PlottableFunction['evaluate'];
  /** With `drawn`: everything the values depend on, so that a curve can be known again. */
  readonly source?: string;
  /** Evaluates at one point at once, with a fresh budget. For readouts, where one point costs microseconds. */
  readonly valueAt: (x: number) => number | Failure;
  /**
   * A bound on how far `evaluate(x)` can be from the function's exact value at x through rounding alone, output and arguments
   * both (`roundingOf` for a row; for a fitted curve, from the size of the terms it sums). Spends from `budget` like an
   * evaluation and returns its `budgetExceeded` failure when that runs out. Null where there is no bound to give (a row with a
   * derivative or an integral in it). Absent: none is known.
   */
  readonly rounding?: (x: number, budget: Budget) => Generator<void, number | Failure | null>;
  /**
   * Absolute error for root brackets. Infinity indicates an uncertain power domain, and null means no bound is known.
   * With `checkOutside`, -Infinity certifies that a power is outside its real domain.
   */
  readonly rootRounding?: (x: number, budget: Budget, checkOutside?: boolean) => Generator<void, number | Failure | null>;
  /**
   * Why the function cannot be evaluated at any x (a row it names failed), or null. Evaluates the rows it names, once,
   * the first time any function of the set is evaluated.
   */
  readonly definition: () => Generator<void, Failure | null>;
  /**
   * Set when the row is an inequality in y, such as `y < 2x + 1` (#376): this function is its boundary, and the region on
   * `side` of it is shaded. Absent for a function, and for an equation `y = f(x)`, which is a function like any other.
   */
  readonly region?: Region;
  /**
   * Set when the row is a piecewise function written as the whole of its right-hand side (#363): where each piece begins and ends,
   * as open and closed markers, found by evaluating the function's own choice of piece. Absent for any other function.
   */
  readonly marks?: (budget: Budget) => Generator<void, PieceMarks>;
}

/**
 * A parametric `(x(t), y(t))` or polar `r = f(theta)` row (#363): a path in the plane, sampled in its parameter, never in x. It is
 * not a function of x, so it is not traced by x, tabulated or searched for roots; it is drawn, and traced by its parameter.
 */
export interface PlottablePath extends PathSource {
  readonly id: string;
  readonly text: string;
  readonly label: string;
  readonly kind: 'parametric' | 'polar';
  /** `t` or `theta`. A polar row's value is in the unit of `angle`. */
  readonly parameter: 't' | 'theta';
  readonly angle: Angle;
  readonly definition: () => Generator<void, Failure | null>;
}

/** A `seq(term, n, from, to)` row (#363): the points (n, term) for the whole numbers of its range, drawn as dots and traced by n. */
export interface PlottableSequence extends SequenceSource {
  readonly id: string;
  readonly text: string;
  readonly label: string;
  readonly index: string;
  readonly definition: () => Generator<void, Failure | null>;
}

/** The side of its boundary an inequality shades, and whether the boundary itself is excluded (`<`, `>`). */
export interface Region { readonly side: 'above' | 'below' | 'left' | 'right'; readonly strict: boolean }

/**
 * A relation the graph draws that is not a function of x (#376): `x op g(y)` (form `x`: a vertical line `x = 3`, a parabola
 * opening sideways, a half-plane left or right of one), or any other `left op right` (form `implicit`: a circle
 * `x^2 + y^2 = 25`, the disc inside it). An inequality shades its region; an equation is a curve only.
 */
export interface CompiledRelation {
  readonly id: string;
  readonly text: string;
  readonly label: string;
  readonly form: 'x' | 'implicit';
  /** `x op g(y)` for form `x`; `F op 0` for form `implicit`, with F the left side minus the right. */
  readonly op: ComparisonOp;
  /** The shaded side for an inequality (form `x`: left or right; `implicit`: where F op 0 holds), or null for an equation. */
  readonly region: Region | null;
  /**
   * F at the point (x, y), one evaluation step per yield: left minus right (`implicit`), or x - g(y) (form `x`). The relation
   * holds where `F op 0`. A failure where either side has no value.
   */
  readonly evaluate: (x: number, y: number, budget: Budget) => Generator<void, number | Failure>;
  /** Form `x`: g as a function of its parameter, which is y; the graph samples it along the y axis. Null for `implicit`. */
  readonly boundary: PlottableFunction | null;
  /** Whether F depends on x, and on y, at all: a relation in one of them is evaluated once per pixel column or row. */
  readonly uses: { readonly x: boolean; readonly y: boolean };
  /** Why the relation cannot be evaluated anywhere (a row it names failed), or null. */
  readonly definition: () => Generator<void, Failure | null>;
}

/**
 * A row the graph does not draw as a function of x, and why. A blank row is skipped silently by callers. A `relation` is drawn
 * all the same, as `relation` says (#376); an `unsupported` comparison is one the graph says it does not draw, in `failure`.
 */
export interface UnplottableFunction {
  readonly ok: false;
  readonly id: string;
  readonly text: string;
  readonly label: string;
  readonly reason: 'blank' | 'notFunction' | 'failure' | 'relation' | 'unsupported' | 'path' | 'sequence';
  readonly failure: Failure | null;
  readonly relation?: CompiledRelation;
  /** A parametric or polar row, drawn all the same (#363). */
  readonly path?: PlottablePath;
  /** A sequence row, drawn all the same (#363). */
  readonly sequence?: PlottableSequence;
}

export type CompiledFunction = PlottableFunction | UnplottableFunction;

const HIDDEN = '@';
const NOWHERE: Span = { start: 0, end: 0 };

/**
 * The calculator's row model sees every bare expression as a one-parameter definition named `@<row>`. A name the
 * calculator cannot spell, so no row can use or clash with it; the parameter is `x`, which shadows a row called `x`
 * exactly as a function's own parameter does. This is how a graph resolves names through the row model (ADR 0004
 * section 2: row references and user functions) without a change to the model or the evaluator.
 */
function bareAsDefinition(): (text: string, names: Names) => ParseOutcome {
  let row = 0;
  return (text, names) => {
    const name = `${HIDDEN}${row}`;
    row += 1;
    const outcome = parseRow(text, names);
    if (!outcome.ok) return outcome;
    if (outcome.row.kind !== 'expression') return outcome;
    const parsed: ParsedRow = {
      kind: 'function', name, nameSpan: NOWHERE, parameter: 'x', parameterSpan: NOWHERE, expression: outcome.row.expression
    };
    return { ok: true, row: parsed };
  };
}

const isHidden = (row: AnalyzedRow): boolean => row.defines?.startsWith(HIDDEN) === true;

/** What the rows a graph job computes stand for: the bindings, and for each value, the bound on its own rounding (null: none). */
interface Named { readonly bindings: ReadonlyMap<string, Binding>; readonly errors: ReadonlyMap<string, number | null>; readonly rootErrors: ReadonlyMap<string, number | null> }

/** The rows a graph job computes, once: the values and functions the plotted rows may name. */
class Definitions {
  private named: Named | null = null;

  constructor(private readonly model: RowModel, private readonly angle: Angle) {}

  *ready(): Generator<void, ReadonlyMap<string, Binding>> {
    return (yield* this.withErrors()).bindings;
  }

  *withErrors(): Generator<void, Named> {
    if (this.named) return this.named;
    const bindings = new Map<string, Binding>();
    const errors = new Map<string, number | null>();
    const rootErrors = new Map<string, number | null>();
    const rootBudget: Budget = { remaining: LIMITS.maxSteps };
    const budget: Budget = { remaining: LIMITS.maxSteps };
    for (const index of this.model.order) {
      const row = this.model.rows[index]!;
      const { binding } = yield* evaluateRow(row, { angle: this.angle, budget, nesting: { depth: 0 }, bindingFor: name => bindings.get(name) });
      if (!binding || !row.defines || this.model.definers.get(row.defines)?.length !== 1) continue;
      bindings.set(row.defines, binding);
      if (binding.kind === 'value' && row.parsed?.kind === 'variable') {
        const names = { binding: (name: string) => bindings.get(name), error: (name: string) => errors.get(name) };
        const error = roundingOf(row.parsed.expression, null, 0, names, this.angle, budget);
        errors.set(row.defines, typeof error === 'number' ? error : null);
        const rootError = roundingOf(row.parsed.expression, null, 0,
          { ...names, error: name => rootErrors.get(name) }, this.angle, rootBudget, true);
        rootErrors.set(row.defines, typeof rootError === 'number' ? rootError : null);
      }
    }
    this.named ??= { bindings, errors, rootErrors };
    return this.named;
  }
}

/** Whether a row works a derivative, an integral or a sum out at every place, itself or through the functions it calls. */
function isLong(row: AnalyzedRow, model: RowModel, seen: Set<number> = new Set()): boolean {
  if (seen.has(row.index)) return false;
  seen.add(row.index);
  return row.references.some(({ name, isCall }) => isCall && (name === 'derivative' || name === 'integral' || name === 'sum'))
    || row.dependencies.some(index => model.rows[index]!.kind === 'function' && isLong(model.rows[index]!, model, seen));
}

const stripCall = (failure: Failure, name: string): Failure => {
  const prefix = `In ${name}: `;
  return failure.message.startsWith(prefix) ? { ...failure, message: failure.message.slice(prefix.length) } : failure;
};

/**
 * Prepares the rows of a graph. Every row goes through the calculator's row model, hidden ones included, so a plotted
 * `g(x)=f(x)+1` or `a*x` finds `f` and `a` the way any row does. Parsing and linking happen here, once (a few
 * microseconds a row); evaluating the named rows waits for the first sample, inside a cooperative job.
 * The result lists each visible row that is not blank, in order.
 */
export function compileAll(inputs: readonly PlotFunction[], angle: Angle): CompiledFunction[] {
  assertUniqueIds(inputs);
  const model = finish(planRowModel(inputs, bareAsDefinition()));
  const definitions = new Definitions(model, angle);
  const result: CompiledFunction[] = [];
  for (const [position, input] of inputs.entries()) {
    if (input.visible === false) continue;
    const row = model.rows[position]!;
    const fallback = `y${position + 1}`;
    const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, label = fallback): UnplottableFunction =>
      ({ ok: false, id: input.id, text: input.text, label, reason, failure });
    const parsed = row.parsed;
    if (row.kind === 'blank') { result.push(unplottable('blank', null)); continue; }
    if (parsed?.kind === 'variable') { result.push(unplottable('notFunction', null, parsed.name)); continue; }
    if (parsed?.kind === 'relation') { result.push(relationRow(input, row, parsed.comparison, position, definitions, model, angle)); continue; }
    if (parsed?.kind === 'parametric' || parsed?.kind === 'polar') { result.push(pathRow(input, row, parsed, position, definitions, angle)); continue; }
    if (parsed?.kind === 'sequence') { result.push(sequenceRow(input, row, parsed, position, definitions, angle)); continue; }
    const label = parsed?.kind === 'function' && !isHidden(row) ? `${parsed.name}(${parsed.parameter})` : fallback;
    if (row.staticFailure || !parsed || !row.defines) { result.push(unplottable('failure', row.staticFailure, label)); continue; }
    const marked = parsed.kind === 'function' ? markedPiecewise(parsed.expression, parsed.parameter, definitions, angle) : null;
    if (marked && !marked.ok) { result.push(unplottable('unsupported', marked.failure, label)); continue; }
    const drawn = plottable(input, row, label, definitions, model, angle);
    result.push(marked ? { ...drawn, marks: marked.marks } : drawn);
  }
  return result;
}

/** Compiles one row on its own: the other rows are not there to name. For tests and tools. */
export function compileFunction(input: PlotFunction, position: number, angle: Angle): CompiledFunction {
  const rows = Array.from({ length: position }, (_, index) => ({ id: `blank-${index}`, text: '', visible: false }));
  return compileAll([...rows, input], angle).find(fn => fn.id === input.id)!;
}

function plottable(
  input: PlotFunction, row: AnalyzedRow, label: string, definitions: Definitions, model: RowModel, angle: Angle
): PlottableFunction {
  const name = row.defines!;
  const { parameter, expression } = row.parsed as Extract<ParsedRow, { kind: 'function' }>;
  const analyzed = (parsed: ParsedRow): AnalyzedRow => ({
    index: row.index, id: row.id, text: row.text, kind: 'expression', parsed,
    defines: null, references: [], usesAngle: true, dependencies: [], staticFailure: null
  });
  // Normally the row's body is evaluated as it stands, with the parameter bound to x: no call, no extra steps. If a
  // row also defines the parameter's name (`t=5` beside `f(t)=...`), other functions' bodies would see x there instead of
  // the row, so the function is called by name instead, which scopes the parameter to its own body.
  const direct = !model.definers.has(parameter);
  const bodyRow = analyzed({ kind: 'expression', expression });
  const callRow = (x: number): AnalyzedRow => {
    const call: CallNode = { type: 'call', name, nameSpan: NOWHERE, span: NOWHERE, args: [{ type: 'number', value: x, span: NOWHERE }] };
    return analyzed({ kind: 'expression', expression: call });
  };
  function* definition(): Generator<void, Failure | null> {
    const binding = (yield* definitions.ready()).get(name);
    return binding?.kind === 'error' ? binding.failure : null;
  }
  function* evaluate(x: number, budget: Budget, pieces?: Pieces): Generator<void, number | Failure> {
    const bindings = yield* definitions.ready();
    const drawing = pieces && { pieces, moving: direct ? parameter : null };
    const { result } = direct
      ? yield* evaluateRow(bodyRow, {
        angle, budget, nesting: { depth: 0 }, bindingFor: key => (key === parameter ? { kind: 'value', value: x } : bindings.get(key)), drawing
      })
      : yield* evaluateRow(callRow(x), { angle, budget, nesting: { depth: 0 }, bindingFor: key => bindings.get(key), drawing });
    if (isValue(result)) return result.value;
    if (isFailure(result)) return direct ? result : stripCall(result, name);
    return { code: 'syntax', span: { start: 0, end: input.text.length }, message: 'no value' };
  }
  function* rounding(x: number, budget: Budget, certified = false, checkOutside = false): Generator<void, number | Failure | null> {
    const { bindings, errors, rootErrors } = yield* definitions.withErrors();
    const names = { binding: (name: string) => bindings.get(name), error: (name: string) => (certified ? rootErrors : errors).get(name) };
    const bound = roundingOf(expression, parameter, x, names, angle, budget, certified, checkOutside);
    yield;
    return bound === 'budget' ? { code: 'budgetExceeded', span: NOWHERE, message: 'too long' } : bound;
  }
  const valueAt = (x: number): number | Failure => finish(evaluate(x, { remaining: LIMITS.maxSteps }));
  return { ok: true, id: input.id, text: input.text, label, evaluate: (x, budget) => evaluate(x, budget), valueAt, definition, rounding, ...drawnWith(row, model, angle, evaluate),
    rootRounding: (x, budget, checkOutside) => rounding(x, budget, true, checkOutside) };
}

/** The texts of a row and of all the rows it uses. */
function sourceOf(row: AnalyzedRow, model: RowModel, angle: Angle): string {
  const used = new Set([row.index]);
  for (const index of used) for (const next of model.rows[index]!.dependencies) used.add(next);
  return JSON.stringify([angle, ...[...used].map(index => model.rows[index]!.text)]);
}

/** What a function that takes long is drawn with. Its pieces stay from view to view. */
function drawnWith(
  row: AnalyzedRow, model: RowModel, angle: Angle, evaluate: (x: number, budget: Budget, pieces: Pieces) => Generator<void, number | Failure>
): Pick<PlottableFunction, 'drawn' | 'source'> {
  if (!isLong(row, model)) return {};
  const pieces = new Pieces();
  return { source: sourceOf(row, model, angle), drawn: width => { pieces.view(width); return (x, budget) => evaluate(x, budget, pieces); } };
}

/** `<` read from the other side: `a < b` is `b > a`. */
const FLIP: Readonly<Record<ComparisonOp, ComparisonOp>> = { '<': '>', '<=': '>=', '>': '<', '>=': '<=', '=': '=' };

const isName = (node: Node, name: string): boolean => node.type === 'name' && node.name === name;

/**
 * True when `node` uses the coordinate `name` itself. Inside the expression of a derivative or an integral, `x` is that
 * operator's own variable, not the coordinate; a user function's body has its own scope and is not looked into.
 */
export const mentions = mentionsName;

/** What a comparison is to the graph: which form it is drawn in, or why it is not drawn. */
type Classified =
  | { readonly kind: 'y'; readonly op: ComparisonOp; readonly side: Node }
  | { readonly kind: 'x'; readonly op: ComparisonOp; readonly side: Node }
  | { readonly kind: 'implicit'; readonly op: ComparisonOp; readonly left: Node; readonly right: Node }
  | { readonly kind: 'unsupported'; readonly span: Span; readonly message: string };

/**
 * Sorts a comparison into the form it is drawn in (#376). `y op f(x)` (either way round, with no y in f) is a function of x and
 * its side; `x op g(y)` (no x in g) is drawn along y; anything else in x and y is implicit, F = left - right against 0. A chain
 * (`1 < x < 3`) and a comparison with neither x nor y are not drawn, and say so.
 */
export function classifyRelation(comparison: Comparison): Classified {
  if (comparison.ops.length !== 1) {
    return {
      kind: 'unsupported', span: comparison.opSpans[1] ?? comparison.span,
      message: 'a chain is not graphed'
    };
  }
  const [left, right] = comparison.operands as [Node, Node];
  const op = comparison.ops[0]!;
  const uses = (name: string): boolean => mentions(left, name) || mentions(right, name);
  if (!uses('x') && !uses('y')) {
    return { kind: 'unsupported', span: comparison.span, message: 'no x or y: nothing to graph' };
  }
  if (isName(left, 'y') && !mentions(right, 'y')) return { kind: 'y', op, side: right };
  if (isName(right, 'y') && !mentions(left, 'y')) return { kind: 'y', op: FLIP[op], side: left };
  if (isName(left, 'x') && !mentions(right, 'x')) return { kind: 'x', op, side: right };
  if (isName(right, 'x') && !mentions(left, 'x')) return { kind: 'x', op: FLIP[op], side: left };
  return { kind: 'implicit', op, left, right };
}

const strictOp = (op: ComparisonOp): boolean => op === '<' || op === '>';
const below = (op: ComparisonOp): boolean => op === '<' || op === '<=';

/** A relation row as the graph draws it: a function of x (with its region, for an inequality), a relation, or a reason it is not drawn. */
function relationRow(
  input: PlotFunction, row: AnalyzedRow, comparison: Comparison, position: number, definitions: Definitions, model: RowModel, angle: Angle
): CompiledFunction {
  const classified = classifyRelation(comparison);
  const relationLabel = `r${position + 1}`;
  const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, label = relationLabel, relation?: CompiledRelation): UnplottableFunction =>
    ({ ok: false, id: input.id, text: input.text, label, reason, failure, ...(relation ? { relation } : {}) });
  if (classified.kind === 'y' && classified.op === '=') {
    if (row.staticFailure) return unplottable('failure', row.staticFailure, `y${position + 1}`);
    const marked = markedPiecewise(classified.side, 'x', definitions, angle);
    if (marked && !marked.ok) return unplottable('unsupported', marked.failure, `y${position + 1}`);
    const drawn = sideFunction(input, row, classified.side, 'x', `y${position + 1}`, definitions, model, angle);
    return marked ? { ...drawn, marks: marked.marks } : drawn;
  }
  if (row.staticFailure) return unplottable('failure', row.staticFailure);
  if (classified.kind === 'unsupported') return unplottable('unsupported', { code: 'syntax', span: classified.span, message: classified.message });
  const strict = strictOp(classified.op);
  if (classified.kind === 'y') {
    const marked = markedPiecewise(classified.side, 'x', definitions, angle);
    if (marked && !marked.ok) return unplottable('unsupported', marked.failure);
    const boundary = sideFunction(input, row, classified.side, 'x', relationLabel, definitions, model, angle);
    return { ...boundary, ...(marked ? { marks: marked.marks } : {}), region: { side: below(classified.op) ? 'below' : 'above', strict } };
  }
  const definition = (): Generator<void, Failure | null> => namedFailure(row, definitions);
  if (classified.kind === 'x') {
    const boundary = sideFunction(input, row, classified.side, 'y', relationLabel, definitions, model, angle);
    function* evaluate(x: number, y: number, budget: Budget): Generator<void, number | Failure> {
      const g = yield* boundary.evaluate(y, budget);
      return typeof g === 'number' ? x - g : g;
    }
    const region: Region | null = classified.op === '=' ? null : { side: below(classified.op) ? 'left' : 'right', strict };
    return unplottable('relation', null, relationLabel, {
      id: input.id, text: input.text, label: relationLabel, form: 'x', op: classified.op, region, evaluate, boundary,
      uses: { x: true, y: mentions(classified.side, 'y') }, definition
    });
  }
  const { left, right } = classified;
  function* evaluate(x: number, y: number, budget: Budget): Generator<void, number | Failure> {
    const bindings = yield* definitions.ready();
    const ctx = { angle, budget, nesting: { depth: 0 }, bindingFor: (key: string) => bindings.get(key) };
    const point = [{ name: 'x', value: x }, { name: 'y', value: y }];
    const a = yield* evaluateWith(left, point, ctx);
    if (typeof a !== 'number') return a;
    const b = yield* evaluateWith(right, point, ctx);
    if (typeof b !== 'number') return b;
    const difference = a - b;
    return Number.isFinite(difference) ? difference : { code: 'overflow', span: comparison.span, message: 'too large' };
  }
  const region: Region | null = classified.op === '=' ? null : { side: below(classified.op) ? 'below' : 'above', strict };
  return unplottable('relation', null, relationLabel, {
    id: input.id, text: input.text, label: relationLabel, form: 'implicit', op: classified.op, region, evaluate, boundary: null,
    uses: { x: mentions(left, 'x') || mentions(right, 'x'), y: mentions(left, 'y') || mentions(right, 'y') }, definition
  });
}

/** A failure of a row the relation names, as the evaluator reports it at the use of that name; null when every one has a value. */
function* namedFailure(row: AnalyzedRow, definitions: Definitions): Generator<void, Failure | null> {
  const bindings = yield* definitions.ready();
  for (const ref of row.references) {
    const binding = bindings.get(ref.name);
    if (binding?.kind === 'error') return { code: binding.failure.code, span: ref.span, message: `'${ref.name}' has an error: ${binding.failure.message}` };
  }
  return null;
}

/**
 * One side of a relation as a function of one coordinate: `2x + 1` of `y < 2x + 1` in x, or `y^2` of `x = y^2` in y. Evaluated
 * with the coordinate scoped to this expression, as a function's parameter is to its body (`evaluateWith`).
 */
function sideFunction(
  input: PlotFunction, row: AnalyzedRow, side: Node, parameter: 'x' | 'y', label: string, definitions: Definitions, model: RowModel, angle: Angle
): PlottableFunction {
  function* evaluate(t: number, budget: Budget, pieces?: Pieces): Generator<void, number | Failure> {
    const bindings = yield* definitions.ready();
    const drawing = pieces && { pieces, moving: null };
    return yield* evaluateWith(side, [{ name: parameter, value: t }], { angle, budget, nesting: { depth: 0 }, bindingFor: key => bindings.get(key), drawing });
  }
  function* rounding(t: number, budget: Budget): Generator<void, number | Failure | null> {
    const { bindings, errors } = yield* definitions.withErrors();
    const names = { binding: (name: string) => bindings.get(name), error: (name: string) => errors.get(name) };
    const bound = roundingOf(side, parameter, t, names, angle, budget);
    yield;
    return bound === 'budget' ? { code: 'budgetExceeded', span: NOWHERE, message: 'too long' } : bound;
  }
  const valueAt = (t: number): number | Failure => finish(evaluate(t, { remaining: LIMITS.maxSteps }));
  return { ok: true, id: input.id, text: input.text, label, evaluate: (t, budget) => evaluate(t, budget), valueAt, rounding,
    ...drawnWith(row, model, angle, evaluate), definition: () => namedFailure(row, definitions) };
}

type Marked = { readonly ok: true; readonly marks: NonNullable<PlottableFunction['marks']> } | { readonly ok: false; readonly failure: Failure };

/**
 * For a function whose body is a piecewise function (#363): its marker search, or the failure that says which condition the graph
 * cannot mark. Null for any other body: a piecewise function nested in an expression, or reached through a named function, is
 * drawn by the sampler like any other function (jumps and undefined places are never joined) but its ends are not marked.
 */
function markedPiecewise(body: Node, parameter: string, definitions: Definitions, angle: Angle): Marked | null {
  const node = wholePiecewise(body);
  if (!node) return null;
  const analysis = analyzePiecewise(node, parameter);
  if (!analysis.ok) return analysis;
  const pieces: readonly PieceSpec[] = analysis.pieces;
  return {
    ok: true,
    marks: function* (budget) {
      const bindings = yield* definitions.ready();
      const ctx: EvalContext = { angle, budget, nesting: { depth: 0 }, bindingFor: key => bindings.get(key) };
      const evaluate: Evaluate = (expression, variable) => evaluateWith(expression, variable === null ? [] : [{ name: parameter, value: variable }], ctx);
      return yield* pieceMarks(node, pieces, evaluate);
    }
  };
}

/** The bounds a chain `lo <= t < hi` puts on its parameter, or why it is not one the graph reads. */
function classifyRange(comparison: Comparison, name: string): { low: Node; high: Node; lowClosed: boolean; highClosed: boolean } | Failure {
  const refuse = (): Failure => ({
    code: 'syntax', span: comparison.span,
    message: `the range of ${name} is written ${name} between two bounds`
  });
  const [a, m, b] = comparison.operands;
  if (comparison.ops.length !== 2 || !a || !m || !b || m.type !== 'name' || m.name !== name || mentionsName(a, name) || mentionsName(b, name)) return refuse();
  const [first, second] = comparison.ops as [ComparisonOp, ComparisonOp];
  if ((first === '<' || first === '<=') && (second === '<' || second === '<=')) {
    return { low: a, high: b, lowClosed: first === '<=', highClosed: second === '<=' };
  }
  if ((first === '>' || first === '>=') && (second === '>' || second === '>=')) {
    return { low: b, high: a, lowClosed: second === '>=', highClosed: first === '>=' };
  }
  return refuse();
}

/** What a path's own evaluator shares with the other compiled rows: the named rows, once. */
function evaluationContext(definitions: Definitions, angle: Angle, budget: Budget): Generator<void, EvalContext> {
  return (function* () {
    const bindings = yield* definitions.ready();
    return { angle, budget, nesting: { depth: 0 }, bindingFor: (key: string) => bindings.get(key) };
  })();
}

/**
 * A parametric or polar row as a path (#363). Its parameter is `t` (parametric) or `theta` (polar) and shadows a row of that name,
 * as a function's parameter does. A polar row's parameter is an angle in the unit of the calculator's angle setting, so its
 * trigonometry and its range agree: the point is (r cos theta, r sin theta) with cos and sin the calculator's own, which are exact at
 * the quarter turns in degrees. The range is the written chain or, when the row has none, a whole turn (0 to 2 pi, or 0 to 360 degrees),
 * which also draws a complete unit circle for `(cos(t), sin(t))` in either unit.
 */
function pathRow(
  input: PlotFunction, row: AnalyzedRow, parsed: Extract<ParsedRow, { kind: 'parametric' | 'polar' }>, position: number,
  definitions: Definitions, angle: Angle
): UnplottableFunction {
  const kind = parsed.kind;
  const label = `${kind === 'polar' ? 'polar' : 'path'}${position + 1}`;
  const parameter = PATH_PARAMETER[kind];
  const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, path?: PlottablePath): UnplottableFunction =>
    ({ ok: false, id: input.id, text: input.text, label, reason, failure, ...(path ? { path } : {}) });
  if (row.staticFailure) return unplottable('failure', row.staticFailure);
  const classified = parsed.range ? classifyRange(parsed.range, parameter) : null;
  if (classified && 'code' in classified) return unplottable('unsupported', classified);
  const written = classified;
  function* range(): Generator<void, PathRange | Failure> {
    if (!written) return { from: 0, to: angle === 'degrees' ? 360 : 2 * Math.PI, fromClosed: true, toClosed: true, written: false };
    const ctx = yield* evaluationContext(definitions, angle, { remaining: LIMITS.maxSteps });
    const low = yield* evaluateWith(written.low, [], ctx);
    if (typeof low !== 'number') return low;
    const high = yield* evaluateWith(written.high, [], ctx);
    if (typeof high !== 'number') return high;
    const span = parsed.range!.span;
    if (Math.abs(low) > PATHS.maxRange || Math.abs(high) > PATHS.maxRange) {
      return { code: 'limitExceeded', span, message: `range too large` };
    }
    if (!(low < high)) return { code: 'invalidDomain', span, message: `range must run upward` };
    return { from: low, to: high, fromClosed: written.lowClosed, toClosed: written.highClosed, written: true };
  }
  function* evaluate(value: number, budget: Budget): Generator<void, PathPoint | Failure> {
    const ctx = yield* evaluationContext(definitions, angle, budget);
    const at = [{ name: parameter, value }];
    if (parsed.kind === 'parametric') {
      const x = yield* evaluateWith(parsed.x, at, ctx);
      if (typeof x !== 'number') return x;
      const y = yield* evaluateWith(parsed.y, at, ctx);
      return typeof y === 'number' ? { x, y } : y;
    }
    const r = yield* evaluateWith(parsed.radius, at, ctx);
    if (typeof r !== 'number') return r;
    try {
      const x = r * BUILTINS.get('cos')!.apply([value], angle);
      const y = r * BUILTINS.get('sin')!.apply([value], angle);
      if (!Number.isFinite(x) || !Number.isFinite(y)) return { code: 'overflow', span: parsed.span, message: 'too large' };
      return { x: x + 0, y: y + 0, r };
    } catch (error) {
      if (error instanceof MathFailure) return { code: error.code, span: parsed.span, message: error.message };
      throw error;
    }
  }
  const path: PlottablePath = {
    id: input.id, text: input.text, label, kind, parameter, angle, range, evaluate, definition: () => namedFailure(row, definitions)
  };
  return unplottable('path', null, path);
}

/** A `seq(term, n, from, to)` row as a sequence (#363): whole-number bounds, at most `LIMITS.maxSequenceTerms` terms. */
function sequenceRow(
  input: PlotFunction, row: AnalyzedRow, parsed: Extract<ParsedRow, { kind: 'sequence' }>, position: number, definitions: Definitions, angle: Angle
): UnplottableFunction {
  const label = `seq${position + 1}`;
  const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, sequence?: PlottableSequence): UnplottableFunction =>
    ({ ok: false, id: input.id, text: input.text, label, reason, failure, ...(sequence ? { sequence } : {}) });
  if (row.staticFailure) return unplottable('failure', row.staticFailure);
  function* range(): Generator<void, { readonly from: number; readonly to: number } | Failure> {
    const ctx = yield* evaluationContext(definitions, angle, { remaining: LIMITS.maxSteps });
    const bounds: number[] = [];
    for (const [node, name] of [[parsed.from, 'from'], [parsed.to, 'to']] as const) {
      const value = yield* evaluateWith(node, [], ctx);
      if (typeof value !== 'number') return value;
      if (!Number.isInteger(value)) return { code: 'invalidDomain', span: node.span, message: `whole bounds` };
      if (Math.abs(value) > LIMITS.maxIndex) return { code: 'limitExceeded', span: node.span, message: `bound too large` };
      bounds.push(value);
    }
    const [from, to] = bounds as [number, number];
    if (to < from) return { code: 'invalidDomain', span: parsed.span, message: `range must run upward` };
    if (to - from + 1 > LIMITS.maxSequenceTerms) {
      return { code: 'limitExceeded', span: parsed.span, message: `at most ${LIMITS.maxSequenceTerms} terms` };
    }
    return { from, to };
  }
  return unplottable('sequence', null, {
    id: input.id, text: input.text, label, index: parsed.index, range, definition: () => namedFailure(row, definitions),
    *evaluate(n: number, budget: Budget): Generator<void, number | Failure> {
      const ctx = yield* evaluationContext(definitions, angle, budget);
      return yield* evaluateWith(parsed.term, [{ name: parsed.index, value: n }], ctx);
    }
  });
}
