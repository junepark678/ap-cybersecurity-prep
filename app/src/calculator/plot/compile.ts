import type { CallNode, ParsedRow } from '../ast';
import { evaluateRow, type Binding, type Budget } from '../evaluator';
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
}

/** A row the graph cannot draw, and why. A blank row is skipped silently by callers. */
export interface UnplottableFunction {
  readonly ok: false;
  readonly id: string;
  readonly text: string;
  readonly label: string;
  readonly reason: 'blank' | 'notFunction' | 'failure';
  readonly failure: Failure | null;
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
function bareAsDefinition(): (text: string) => ParseOutcome {
  let row = 0;
  return text => {
    const name = `${HIDDEN}${row}`;
    row += 1;
    const outcome = parseRow(text);
    if (!outcome.ok || outcome.row.kind !== 'expression') return outcome;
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
