import type { Node, ParsedRow } from '../ast';
import { evaluateRow, type Binding, type Budget } from '../evaluator';
import { BUILTINS, CONSTANTS } from '../functions';
import { LIMITS } from '../limits';
import { parseRow } from '../parser';
import type { AnalyzedRow } from '../row-model';
import { isFailure, isValue, type Angle, type Failure } from '../types';

/**
 * One function the graph is asked to draw. `text` is a row as the calculator accepts it: either `f(x)=x^2-3`, which
 * names the function and its variable, or a bare expression such as `x^2-3` in the variable `x`.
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
   * the number or the failure, never both. Spends from `budget`. Calls share no state, so jobs may interleave.
   */
  readonly evaluate: (x: number, budget: Budget) => Generator<void, number | Failure>;
  /** Evaluates at one point at once, with a fresh budget. For readouts, where one point costs microseconds. */
  readonly valueAt: (x: number) => number | Failure;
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

/**
 * Evaluation steps one function may spend in one graph job (ADR 0004: the job budget bounds the work; the number
 * here is a judgment call, since the 100,000 of section 2 is sized for a row, not for thousands of samples).
 */
export const STEPS_PER_FUNCTION = 1_500_000;

const whole = (text: string): Failure['span'] => ({ start: 0, end: text.length });

/**
 * Checks, without evaluating, that every name in `node` is the variable, a constant, a number the caller supplied or a
 * built-in called with a fitting number of arguments. The graph evaluates a body on its own, outside the row model, so
 * the checks the row model makes for rows are repeated here.
 */
function firstProblem(node: Node, variable: string, known: ReadonlySet<string>): Failure | null {
  switch (node.type) {
    case 'number': return null;
    case 'name':
      if (node.name === variable || CONSTANTS.has(node.name) || known.has(node.name)) return null;
      if (BUILTINS.has(node.name)) return fail(node.span, `'${node.name}' is a function; write ${node.name}(...) to call it.`);
      return fail(node.span, `Unknown name '${node.name}'. A graphed function can use x, pi, e and the functions of the calculator.`);
    case 'unary':
    case 'factorial': return firstProblem(node.operand, variable, known);
    case 'binary': return firstProblem(node.left, variable, known) ?? firstProblem(node.right, variable, known);
    case 'call': {
      const builtin = BUILTINS.get(node.name);
      if (!builtin) return fail(node.nameSpan, `Unknown function '${node.name}'.`);
      if (node.args.length < builtin.minArgs || node.args.length > builtin.maxArgs) {
        const expected = builtin.maxArgs === Infinity ? `at least ${builtin.minArgs}` : `${builtin.minArgs}`;
        return { code: 'arity', span: node.span, message: `${node.name} takes ${expected} argument${builtin.minArgs === 1 ? '' : 's'}, not ${node.args.length}.` };
      }
      for (const argument of node.args) {
        const problem = firstProblem(argument, variable, known);
        if (problem) return problem;
      }
      return null;
    }
  }
}

const fail = (span: Failure['span'], message: string): Failure => ({ code: 'unknownName', span, message });

/**
 * Prepares one row for graphing. Parsing and name checks happen here, once; evaluation reuses the core's step-wise
 * evaluator, so every sample is a number or a failure value, never an exception. `variables` are numbers the
 * caller supplies by name (for example the values of rows such as `a=2`); they are constants to the graph.
 */
export function compileFunction(
  input: PlotFunction, position: number, angle: Angle, variables: Readonly<Record<string, number>> = {}
): CompiledFunction {
  const fallback = `y${position + 1}`;
  const unplottable = (reason: UnplottableFunction['reason'], failure: Failure | null, label = fallback): UnplottableFunction =>
    ({ ok: false, id: input.id, text: input.text, label, reason, failure });
  const outcome = parseRow(input.text);
  if (!outcome.ok) return unplottable('failure', outcome.failure);
  const parsed: ParsedRow = outcome.row;
  if (parsed.kind === 'blank') return unplottable('blank', null);
  if (parsed.kind === 'variable') return unplottable('notFunction', null, parsed.name);
  const variable = parsed.kind === 'function' ? parsed.parameter : 'x';
  const label = parsed.kind === 'function' ? `${parsed.name}(${parsed.parameter})` : fallback;
  const problem = firstProblem(parsed.expression, variable, new Set(Object.keys(variables)));
  if (problem) return unplottable('failure', problem, label);

  const row: AnalyzedRow = {
    index: 0, id: input.id, text: input.text, kind: 'expression', parsed: { kind: 'expression', expression: parsed.expression },
    defines: null, references: [], usesAngle: true, dependencies: [], staticFailure: null
  };
  function* evaluate(x: number, budget: Budget): Generator<void, number | Failure> {
    // The variable and the caller's numbers are looked up like row-defined values; the core's own lookup does the rest.
    const bindingFor = (name: string): Binding | undefined => {
      if (name === variable) return { kind: 'value', value: x };
      const value = variables[name];
      return value === undefined ? undefined : { kind: 'value', value };
    };
    const { result } = yield* evaluateRow(row, { angle, budget, bindingFor });
    if (isValue(result)) return result.value;
    if (isFailure(result)) return result;
    return { code: 'syntax', span: whole(input.text), message: 'This row has no value.' };
  }
  const valueAt = (x: number): number | Failure => {
    const job = evaluate(x, { remaining: LIMITS.maxSteps });
    for (let step = job.next(); ; step = job.next()) if (step.done) return step.value;
  };
  return { ok: true, id: input.id, text: input.text, label, evaluate, valueAt };
}

/** Compiles every visible function of `inputs`, keeping order and skipping rows marked hidden. */
export function compileAll(
  inputs: readonly PlotFunction[], angle: Angle, variables: Readonly<Record<string, number>> = {}
): CompiledFunction[] {
  const result: CompiledFunction[] = [];
  for (const [position, input] of inputs.entries()) {
    if (input.visible === false) continue;
    result.push(compileFunction(input, position, angle, variables));
  }
  return result;
}
