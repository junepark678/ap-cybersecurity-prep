import { DEFAULT_VIEWPORT, viewportProblem, type Viewport } from './viewport';
import { tableForView, tableProblem, type TableSpec } from './table';

/**
 * The graph's share of the calculator's saved state (ADR 0004 section 5): the viewport and the table. Only source
 * numbers persist; curves, roots and table values are recomputed. The workspace stores these two values under the
 * `viewport` and `tables` keys of `tools.calculator` and owns the version number `v` of the whole record.
 */
export interface PlotState { readonly viewport: Viewport; readonly table: TableSpec }

export const defaultPlotState = (): PlotState => ({ viewport: DEFAULT_VIEWPORT, table: tableForView(DEFAULT_VIEWPORT) });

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

export interface RestoredPlotState {
  readonly state: PlotState;
  /** True when anything was missing or unusable and replaced by its default: the caller may say so. */
  readonly reset: boolean;
}

/**
 * Reads a saved viewport and table (any JSON the storage returned). A part that is missing or not a usable value
 * becomes its default, and `reset` says so; nothing throws, and no number outside the limits gets through.
 */
export function restorePlotState(viewport: unknown, table: unknown): RestoredPlotState {
  const view = readViewport(viewport);
  const spec = readTable(table);
  const usable = view ?? DEFAULT_VIEWPORT;
  return { state: { viewport: usable, table: spec ?? tableForView(usable) }, reset: !view || !spec };
}
