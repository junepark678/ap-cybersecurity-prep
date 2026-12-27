import { compileAll, type CompiledFunction } from '../plot/compile';
import { fitCurve } from '../plot/fit-curve';
import { finish } from '../scheduler';
import type { Angle } from '../types';
import type { GraphRow } from './types';

/** The rows as the plot engine reads them, in row order: typed rows through the row model, fits from their models. */
export function compileRows(rows: readonly GraphRow[], angle: Angle): CompiledFunction[] {
  const typed = compileAll(rows.flatMap(row => (row.kind === 'expression' ? [{ id: row.id, text: row.text, visible: row.visible }] : [])), angle);
  const byId = new Map(typed.map(fn => [fn.id, fn]));
  return rows.flatMap(row => {
    if (row.kind === 'fit') return row.visible ? [fitCurve(row.id, row.fit)] : [];
    const fn = byId.get(row.id);
    return fn ? [fn] : [];
  });
}

/** Whether a compiled row has something to draw: a path or a sequence only with a range the engine takes. */
function draws(fn: CompiledFunction): boolean {
  if (fn.ok || fn.relation) return true;
  const source = fn.path ?? fn.sequence;
  if (!source || finish(source.definition())) return false;
  return !('code' in finish(source.range()));
}

/**
 * The ids of the rows that the graph draws. The workspace shows the graph when this, or a table with a point, is not
 * empty. A few steps a row; nothing is sampled.
 */
export function drawnRows(rows: readonly GraphRow[], angle: Angle): ReadonlySet<string> {
  return new Set(compileRows(rows, angle).filter(draws).map(fn => fn.id));
}
