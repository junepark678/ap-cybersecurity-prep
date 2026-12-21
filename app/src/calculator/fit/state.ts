import { LIMITS } from '../limits';

const KIND = 'paired-data';
export const MODELS = ['linear', 'quadratic', 'exponential'] as const;
export const DATA_ROWS = LIMITS.maxRows;
export const CELL_LENGTH = 64;

export type Model = typeof MODELS[number];
export type DataRow = readonly [string, string];

export interface FitTableState {
  readonly kind: typeof KIND;
  readonly rows: readonly DataRow[];
  readonly model: Model;
  readonly prediction: string;
}

export const EMPTY_ROW: DataRow = ['', ''];
const EMPTY_TABLE: FitTableState = { kind: KIND, rows: [EMPTY_ROW, EMPTY_ROW, EMPTY_ROW], model: 'linear', prediction: '' };

function isTable(value: unknown): value is Record<string, unknown> {
  return typeof value === 'object' && value !== null && 'kind' in value && value.kind === KIND;
}

const isCell = (value: unknown): value is string => typeof value === 'string' && value.length <= CELL_LENGTH;

export function readFitTable(tables: readonly unknown[]): FitTableState {
  const table = tables.slice(1).find(isTable);
  if (!table) return EMPTY_TABLE;
  const { rows, model, prediction } = table;
  if (!Array.isArray(rows) || rows.length < 1 || rows.length > DATA_ROWS ||
      !rows.every(row => Array.isArray(row) && row.length === 2 && row.every(isCell))) return EMPTY_TABLE;
  return {
    kind: KIND,
    rows: rows as DataRow[],
    model: MODELS.find(candidate => candidate === model) ?? 'linear',
    prediction: isCell(prediction) ? prediction : ''
  };
}

/** Slot zero is reserved for the graph's function-value table, including when no graph state has been saved yet. */
export function withFitTable(tables: readonly unknown[], table: FitTableState): readonly unknown[] {
  const index = tables.findIndex((entry, position) => position > 0 && isTable(entry));
  if (index >= 0) return tables.map((entry, position) => position === index ? table : entry);
  return [tables[0] ?? null, ...tables.slice(1), table];
}
