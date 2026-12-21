import { useMemo } from 'preact/hooks';
import { compileAll, GraphPanel, restorePlotState, type PlotState, type PlottablePath, type PlottableSequence } from '../plot';
import { finish } from '../scheduler';
import { isFailure, type Angle, type RowOutput } from '../types';
import type { CalculatorExpression } from './state';
import type { CalculatorStore } from './store';

export interface WorkspaceGraphProps {
  readonly store: CalculatorStore;
  /** False while the calculator cannot be used: the graph's running work is cancelled and none is started. */
  readonly active?: boolean;
}

/**
 * Whether a path or sequence has a range to draw: its bounds are numbers within the limits (#363). The bounds are read here, a few
 * steps each, so that a row the graph refuses (`seq(n, n, 1, 501)`) is not reported as graphed.
 */
function drawable(source: PlottablePath | PlottableSequence | undefined): boolean {
  if (!source) return false;
  if (finish(source.definition())) return false;
  const range = finish(source.range());
  return !('code' in range);
}

/**
 * The graph's name for each row it draws (`y1`, `f(x)`, `r2`), by row id: parsing and resolving names, and for a path or sequence the evaluation of its bounds. The
 * graph reads a bare expression in x (`x^2-2`) as a function of x, which the row evaluator cannot give one value, and a
 * comparison or a definition of x or y (`y < 2x + 1`, `x = 3`) as a relation it draws (#376).
 */
export function graphedRows(expressions: readonly CalculatorExpression[], angle: Angle): ReadonlyMap<string, string> {
  const labels = new Map<string, string>();
  for (const fn of compileAll(expressions, angle)) if (fn.ok || fn.relation || drawable(fn.ok ? undefined : fn.path ?? fn.sequence)) labels.set(fn.id, fn.label);
  return labels;
}

/**
 * In graphing mode, a row the graph draws is graphed, not wrong and not a value: the name the graph gives it, or null for any
 * other row. That is a row whose only problem for the row evaluator is a name it does not know (that name is x, the graph's
 * own), a comparison (#376), which has no single value, or a definition of x or y (`x = 3`), which the graph draws as the line
 * it states.
 */
export function graphedAs(output: RowOutput | undefined, label: string | undefined): string | null {
  if (label === undefined || output === undefined) return null;
  if (output.kind === 'relation' || output.kind === 'variable' || output.kind === 'parametric' || output.kind === 'polar' || output.kind === 'sequence') return label;
  return isFailure(output.result) && output.result.code === 'unknownName' ? label : null;
}

/**
 * The workspace's graph (ADR 0004 section 4, G5 of #348): the graph panel bound to the store. It draws the store's rows
 * in the store's angle unit, and reads and saves its view and table of values through the store's `viewport` and
 * `tables`, so the plot is part of the attempt's calculator state and is still there when the panel is closed and
 * opened again. Entries of `tables` after the first are the paired data (#375): the panel draws their points and fitted
 * curve, and the store keeps them as they are when it saves the view.
 */
export function WorkspaceGraph({ store, active = true }: WorkspaceGraphProps) {
  const { expressions, angle, viewport, tables } = store.state;
  const plot = useMemo(() => restorePlotState(viewport, tables).state, [viewport, tables]);
  return <GraphPanel functions={expressions} angle={angle} state={plot} active={active} onRowText={(id, text) => store.edit(id, text)}
    onStateChange={(next: PlotState) => store.setPlotState({ ...next.viewport }, next.tables)} />;
}
