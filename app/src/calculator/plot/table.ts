import { LIMITS } from '../limits';
import type { Failure } from '../types';
import type { CompiledFunction } from './compile';
import { niceStep, tidy } from './numbers';
import type { Viewport } from './viewport';

/** A table of values: `rows` x's from `start` in steps of `step`. What `tools.calculator.tables` keeps for the graph. */
export interface TableSpec { readonly start: number; readonly step: number }

export const TABLE_ROWS = 21;

/** Limits of a table's own numbers (judgment call: ADR 0004 only says tables are persisted). */
export const TABLE_LIMIT = 1e9;
export const TABLE_MIN_STEP = 1e-9;

export type TableProblem = 'notFinite' | 'start' | 'step';

export function tableProblem(spec: TableSpec): TableProblem | null {
  if (!Number.isFinite(spec.start) || !Number.isFinite(spec.step)) return 'notFinite';
  if (Math.abs(spec.start) > TABLE_LIMIT) return 'start';
  if (!(spec.step >= TABLE_MIN_STEP) || spec.step > TABLE_LIMIT) return 'step';
  return null;
}

/** A table that covers the viewport's x range in about 20 steps of 1, 2 or 5 times a power of ten. */
export function tableForView(view: Viewport): TableSpec {
  const step = niceStep((view.xMax - view.xMin) / (TABLE_ROWS - 1));
  return { start: tidy(Math.ceil(view.xMin / step) * step), step };
}

/** The x of row `index`: computed from the start, never by repeated addition, so rows never drift. */
export const tableX = (spec: TableSpec, index: number): number => tidy(spec.start + index * spec.step);

/** Moves a table by whole pages (`pages` below zero goes back), one page being the rows minus the shared edge row. */
export function pageTable(spec: TableSpec, pages: number): TableSpec {
  return { start: tidy(spec.start + pages * (TABLE_ROWS - 1) * spec.step), step: spec.step };
}

export interface TableRow {
  readonly x: number;
  /** One entry per function column: its value, or why it has none. */
  readonly cells: readonly (number | Failure)[];
}

/** Computes the table, one evaluation step per yield, like every other graph job. */
export function* tableRows(functions: readonly CompiledFunction[], spec: TableSpec): Generator<void, TableRow[]> {
  const rows: TableRow[] = [];
  for (let index = 0; index < TABLE_ROWS; index += 1) {
    const x = tableX(spec, index);
    const cells: (number | Failure)[] = [];
    for (const fn of functions) {
      if (!fn.ok) {
        cells.push(fn.failure ?? { code: 'syntax', span: { start: 0, end: fn.text.length }, message: 'This row is not a function of x.' });
        continue;
      }
      cells.push(yield* fn.evaluate(x, { remaining: LIMITS.maxSteps }));
    }
    rows.push({ x, cells });
  }
  return rows;
}
