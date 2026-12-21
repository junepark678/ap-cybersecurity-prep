import { DEFAULT_VIEWPORT, viewportProblem, type Viewport } from './viewport';
import { tableForView, tableProblem, type TableSpec } from './table';

/**
 * The graph's share of the calculator's saved state (ADR 0004 section 5): the `viewport` and the `tables` of
 * `tools.calculator`. `tables` is a list, as the workspace keeps it; the graph reads and writes its first entry (the
 * table of values) and leaves any others as they were. Only source numbers persist; curves, roots and table values
 * are recomputed. The workspace owns the version number `v` of the whole record.
 */
export interface PlotState { readonly viewport: Viewport; readonly tables: readonly [TableSpec, ...unknown[]] }

export const defaultPlotState = (): PlotState => ({ viewport: DEFAULT_VIEWPORT, tables: [tableForView(DEFAULT_VIEWPORT)] });

const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);

function readViewport(value: unknown): Viewport | null {
  if (!isRecord(value)) return null;
  const { xMin, xMax, yMin, yMax } = value;
  if (typeof xMin !== 'number' || typeof xMax !== 'number' || typeof yMin !== 'number' || typeof yMax !== 'number') return null;
  const view = { xMin, xMax, yMin, yMax };
  return viewportProblem(view) ? null : view;
}

function readTable(value: unknown): TableSpec | null {
  if (!isRecord(value) || typeof value.start !== 'number' || typeof value.step !== 'number') return null;
  const spec = { start: value.start, step: value.step };
  return tableProblem(spec) ? null : spec;
}

/** The table of values of a state: its first entry. */
export const tableOf = (state: PlotState): TableSpec => state.tables[0];

/** The same state with its table of values replaced and every other saved table kept. */
export const withTable = (state: PlotState, table: TableSpec): PlotState => ({ ...state, tables: [table, ...state.tables.slice(1)] });

export interface RestoredPlotState {
  readonly state: PlotState;
  /** True when anything was missing or unusable and replaced by its default: the caller may say so. */
  readonly reset: boolean;
}

/**
 * Reads a saved `viewport` and `tables` (any JSON the storage returned). A part that is missing or not a usable value
 * becomes its default, and `reset` says so; nothing throws, and no number outside the limits gets through. Entries
 * of `tables` after the first are not the graph's and are kept exactly as they were stored.
 */
export function restorePlotState(viewport: unknown, tables: unknown): RestoredPlotState {
  const view = readViewport(viewport);
  const list = Array.isArray(tables) ? tables as unknown[] : [];
  const first = readTable(list[0]);
  const usable = view ?? DEFAULT_VIEWPORT;
  return { state: { viewport: usable, tables: [first ?? tableForView(usable), ...list.slice(1)] }, reset: !view || !first };
}
