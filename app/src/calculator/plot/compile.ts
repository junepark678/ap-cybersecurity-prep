import { relationOf, type CallNode, type Comparison, type ComparisonOp, type Node, type ParsedRow } from '../ast';
import { evaluateRow, evaluateWith, type Binding, type Budget } from '../evaluator';
import { LIMITS } from '../limits';
import { parseRow, type ParseOutcome } from '../parser';
import { assertUniqueIds, planRowModel, type AnalyzedRow, type RowModel } from '../row-model';
import { finish } from '../scheduler';
import { isFailure, isValue, type Angle, type Failure, type Span } from '../types';
import { roundingOf } from './rounding';

/**
 * One row of the calculator as the graph is given it: `f(x)=x^2-3` names a function, a bare expression such as `x^2-3`
 * is a function of `x`, `a=2` is a value other rows may use. `visible: false` keeps a row out of the graph and the
 * table, but not out of the names the other rows can use.
 */
export interface PlotFunction { readonly id: string; readonly text: string; readonly visible?: boolean }

/** What a graph needs from a function: its name for readouts, and a step-wise evaluator at one x. */
export interface PlottableFunction {
  /** A generated fit carries fit uncertainty as well as evaluation error. */
  readonly fitted?: true;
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
   * Why the function cannot be evaluated at any x (a row it names failed), or null. Evaluates the rows it names, once,
   * the first time any function of the set is evaluated.
   */
  readonly definition: () => Generator<void, Failure | null>;
  /**
   * Set when the row is an inequality in y, such as `y < 2x + 1` (#376): this function is its boundary, and the region on
   * `side` of it is shaded. Absent for a function, and for an equation `y = f(x)`, which is a function like any other.
   */
  readonly region?: Region;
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
  readonly reason: 'blank' | 'notFunction' | 'failure' | 'relation' | 'unsupported';
  readonly failure: Failure | null;
  readonly relation?: CompiledRelation;
}

export type CompiledFunction = PlottableFunction | UnplottableFunction;

const HIDDEN = '@';
const NOWHERE: Span = { start: 0, end: 0 };

/**
 * The calculator's row model sees every bare expression as a one-parameter definition named `@<row>`. A name the
 * calculator cannot spell, so no row can use or clash with it; the parameter is `x`, which shadows a row called `x`
 * exactly as a function's own parameter does. This is how a graph resolves names through the row model (ADR 0004
 * section 2: row references and user functions) without a change to the model or the evaluator.
 *
 * A definition of a coordinate (`y = 2`, `x = 3`) gives that name its value for the other rows, exactly as in the calculator
 * (`f(x) = x + y` beside `y = 2` is x + 2). The graph also draws it as the equation it states (#376): with `coordinates` set,
 * such a row is read as that relation instead, for the model the drawing of those rows is checked against.
 */
function bareAsDefinition(coordinates = false): (text: string) => ParseOutcome {
  let row = 0;
  return text => {
    const name = `${HIDDEN}${row}`;
    row += 1;
    const outcome = parseRow(text);
    if (!outcome.ok) return outcome;
    const relation = coordinates && outcome.row.kind === 'variable' ? relationOf(outcome.row) : null;
    if (relation) return { ok: true, row: { kind: 'relation', comparison: relation } };
    if (outcome.row.kind !== 'expression') return outcome;
    const parsed: ParsedRow = {
      kind: 'function', name, nameSpan: NOWHERE, parameter: 'x', parameterSpan: NOWHERE, expression: outcome.row.expression
    };
    return { ok: true, row: parsed };
  };
}

const isHidden = (row: AnalyzedRow): boolean => row.defines?.startsWith(HIDDEN) === true;

/** What the rows a graph job computes stand for: the bindings, and for each value, the bound on its own rounding (null: none). */
interface Named { readonly bindings: ReadonlyMap<string, Binding>; readonly errors: ReadonlyMap<string, number | null> }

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
      }
    }
    this.named ??= { bindings, errors };
    return this.named;
  }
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
  // A coordinate definition is drawn as a relation (#376), checked against a model where it is one: there it shadows x and y
  // and names only the other rows. Planned only when there is such a row.
  const coordinateRow = (row: AnalyzedRow): boolean => row.parsed?.kind === 'variable' && relationOf(row.parsed) !== null;
  const drawing = model.rows.some(coordinateRow) ? finish(planRowModel(inputs, bareAsDefinition(true))) : model;
  const result: CompiledFunction[] = [];
  for (const [position, input] of inputs.entries()) {
    if (input.visible === false) continue;
    const row = model.rows[position]!;
    const fallback = `y${position + 1}`;
    const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, label = fallback): UnplottableFunction =>
      ({ ok: false, id: input.id, text: input.text, label, reason, failure });
    const parsed = row.parsed;
    if (row.kind === 'blank') { result.push(unplottable('blank', null)); continue; }
    if (parsed?.kind === 'variable') {
      const comparison = relationOf(parsed);
      if (comparison) result.push(relationRow(input, drawing.rows[position]!, comparison, position, definitions, angle));
      else result.push(unplottable('notFunction', null, parsed.name));
      continue;
    }
    if (parsed?.kind === 'relation') { result.push(relationRow(input, row, parsed.comparison, position, definitions, angle)); continue; }
    const label = parsed?.kind === 'function' && !isHidden(row) ? `${parsed.name}(${parsed.parameter})` : fallback;
    if (row.staticFailure || !parsed || !row.defines) { result.push(unplottable('failure', row.staticFailure, label)); continue; }
    result.push(plottable(input, row, label, definitions, model, angle));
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
  function* evaluate(x: number, budget: Budget): Generator<void, number | Failure> {
    const bindings = yield* definitions.ready();
    const { result } = direct
      ? yield* evaluateRow(bodyRow, {
        angle, budget, nesting: { depth: 0 }, bindingFor: key => (key === parameter ? { kind: 'value', value: x } : bindings.get(key))
      })
      : yield* evaluateRow(callRow(x), { angle, budget, nesting: { depth: 0 }, bindingFor: key => bindings.get(key) });
    if (isValue(result)) return result.value;
    if (isFailure(result)) return direct ? result : stripCall(result, name);
    return { code: 'syntax', span: { start: 0, end: input.text.length }, message: 'This row has no value.' };
  }
  function* rounding(x: number, budget: Budget): Generator<void, number | Failure | null> {
    const { bindings, errors } = yield* definitions.withErrors();
    const names = { binding: (name: string) => bindings.get(name), error: (name: string) => errors.get(name) };
    const bound = roundingOf(expression, parameter, x, names, angle, budget);
    yield;
    return bound === 'budget' ? { code: 'budgetExceeded', span: NOWHERE, message: 'The calculation is too long to finish.' } : bound;
  }
  const valueAt = (x: number): number | Failure => finish(evaluate(x, { remaining: LIMITS.maxSteps }));
  return { ok: true, id: input.id, text: input.text, label, evaluate, valueAt, definition, rounding };
}

/** `<` read from the other side: `a < b` is `b > a`. */
const FLIP: Readonly<Record<ComparisonOp, ComparisonOp>> = { '<': '>', '<=': '>=', '>': '<', '>=': '<=', '=': '=' };

const isName = (node: Node, name: string): boolean => node.type === 'name' && node.name === name;

/**
 * True when `node` uses the coordinate `name` itself. Inside the expression of a derivative or an integral, `x` is that
 * operator's own variable, not the coordinate; a user function's body has its own scope and is not looked into.
 */
export function mentions(node: Node, name: string): boolean {
  switch (node.type) {
    case 'number': return false;
    case 'name': return node.name === name;
    case 'unary':
    case 'factorial': return mentions(node.operand, name);
    case 'binary': return mentions(node.left, name) || mentions(node.right, name);
    case 'call': {
      const calculus = node.name === 'derivative' || node.name === 'integral';
      return node.args.some((arg, index) => !(calculus && index === 0 && name === 'x') && mentions(arg, name));
    }
  }
}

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
      message: 'A chain of comparisons, such as 1 < x < 3, is not graphed. Write each comparison on its own row; the graph shades where their regions overlap.'
    };
  }
  const [left, right] = comparison.operands as [Node, Node];
  const op = comparison.ops[0]!;
  const uses = (name: string): boolean => mentions(left, name) || mentions(right, name);
  if (!uses('x') && !uses('y')) {
    return { kind: 'unsupported', span: comparison.span, message: 'This comparison has no x or y in it, so there is nothing to graph.' };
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
  input: PlotFunction, row: AnalyzedRow, comparison: Comparison, position: number, definitions: Definitions, angle: Angle
): CompiledFunction {
  const classified = classifyRelation(comparison);
  const relationLabel = `r${position + 1}`;
  const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, label = relationLabel, relation?: CompiledRelation): UnplottableFunction =>
    ({ ok: false, id: input.id, text: input.text, label, reason, failure, ...(relation ? { relation } : {}) });
  if (classified.kind === 'y' && classified.op === '=') {
    if (row.staticFailure) return unplottable('failure', row.staticFailure, `y${position + 1}`);
    return sideFunction(input, row, classified.side, 'x', `y${position + 1}`, definitions, angle);
  }
  if (row.staticFailure) return unplottable('failure', row.staticFailure);
  if (classified.kind === 'unsupported') return unplottable('unsupported', { code: 'syntax', span: classified.span, message: classified.message });
  const strict = strictOp(classified.op);
  if (classified.kind === 'y') {
    return { ...sideFunction(input, row, classified.side, 'x', relationLabel, definitions, angle), region: { side: below(classified.op) ? 'below' : 'above', strict } };
  }
  const definition = (): Generator<void, Failure | null> => namedFailure(row, definitions);
  if (classified.kind === 'x') {
    const boundary = sideFunction(input, row, classified.side, 'y', relationLabel, definitions, angle);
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
    return Number.isFinite(difference) ? difference : { code: 'overflow', span: comparison.span, message: 'The result is too large to represent.' };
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
  input: PlotFunction, row: AnalyzedRow, side: Node, parameter: 'x' | 'y', label: string, definitions: Definitions, angle: Angle
): PlottableFunction {
  function* evaluate(t: number, budget: Budget): Generator<void, number | Failure> {
    const bindings = yield* definitions.ready();
    return yield* evaluateWith(side, [{ name: parameter, value: t }], { angle, budget, nesting: { depth: 0 }, bindingFor: key => bindings.get(key) });
  }
  function* rounding(t: number, budget: Budget): Generator<void, number | Failure | null> {
    const { bindings, errors } = yield* definitions.withErrors();
    const names = { binding: (name: string) => bindings.get(name), error: (name: string) => errors.get(name) };
    const bound = roundingOf(side, parameter, t, names, angle, budget);
    yield;
    return bound === 'budget' ? { code: 'budgetExceeded', span: NOWHERE, message: 'The calculation is too long to finish.' } : bound;
  }
  const valueAt = (t: number): number | Failure => finish(evaluate(t, { remaining: LIMITS.maxSteps }));
  return { ok: true, id: input.id, text: input.text, label, evaluate, valueAt, rounding, definition: () => namedFailure(row, definitions) };
}
