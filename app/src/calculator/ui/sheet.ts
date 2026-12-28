import { CELL_LENGTH, DATA_ROWS, MODELS, type DataRow, type Model } from '../fit/state';
import { CURVE_COUNT } from '../graph/colours';
import type { CalculatorExpression, CalculatorState } from './state';

/**
 * What the workspace (#717) keeps beside the rows, inside the stored shape of version 1. The exam engine takes
 * `{v:1, angle, mode, expressions, viewport, tables}` and nothing else (`validCalculator`), so there is no version 2:
 * everything new is a tagged entry of `tables`, as the paired data (#375) and the sliders' ranges (#363) are. An older
 * app opens such a calculator: it shows the rows and the first table and carries the rest through untouched.
 *
 *   {kind: 'paired-data', id, rows, model, prediction, fit, visible}   one typed table; `id`, `fit`, `visible` are new
 *   {kind: 'workspace', order, colours, values, fractions, split, keypad}   the rest, each part left out when it says nothing
 *
 * `tables[0]` stays the old graph's table of values, and is never touched here.
 */
export const SHEET_KIND = 'workspace';
const DATA_KIND = 'paired-data';

/** The x's a function's row is shown at when its table is first opened. */
export const DEFAULT_XS: readonly string[] = ['-2', '-1', '0', '1', '2'];
/** The x's of one function's table, at most. */
export const VALUE_ROWS = 20;

/** A typed table: pairs of cells as text, the model that is fitted (or none) and whether its points are drawn. */
export interface DataTable {
  readonly id: string;
  readonly rows: readonly DataRow[];
  readonly model: Model | null;
  readonly visible: boolean;
}

/** A row or a table, in the order they are listed. */
export interface Item { readonly kind: 'row' | 'table'; readonly id: string }

export interface Sheet {
  readonly items: readonly Item[];
  readonly tables: readonly DataTable[];
  /** A row's or table's colour, where it is not the one its id gives (`defaultColour`): past the sixth it has a line style. */
  readonly colours: Readonly<Record<string, number>>;
  /** The x's typed into the table of a function's row, by row. */
  readonly values: Readonly<Record<string, readonly string[]>>;
  /** Rows whose result is shown as a fraction. */
  readonly fractions: readonly string[];
  /** The graph's share of the room, 0 to 1, or null for the layout's own. */
  readonly split: number | null;
  /** The keypad, where a person chose: null on a desktop means closed, on a phone open. */
  readonly keypad: boolean | null;
}

const isRecord = (value: unknown): value is Record<string, unknown> => typeof value === 'object' && value !== null && !Array.isArray(value);
const isCell = (value: unknown): value is string => typeof value === 'string' && value.length <= CELL_LENGTH;
const isId = (value: unknown): value is string => typeof value === 'string' && /^[A-Za-z0-9_-]{1,64}$/.test(value);
const isData = (value: unknown): value is Record<string, unknown> => isRecord(value) && value.kind === DATA_KIND;
const isSheet = (value: unknown): value is Record<string, unknown> => isRecord(value) && value.kind === SHEET_KIND;

/** The colour an id gives: `e1` and `t1` the first, `e2` the second, and so on round the six. */
export function defaultColour(id: string): number {
  const number = Number(/(\d{1,9})$/.exec(id)?.[1] ?? 1);
  return (Math.max(1, number) - 1) % CURVE_COUNT;
}

export const colourOf = (sheet: Sheet, id: string): number => sheet.colours[id] ?? defaultColour(id);

/** Colours with their line styles: the six, each plain and with one of the five kinds of dashes (`curveLook`). */
export const COLOUR_NUMBERS = CURVE_COUNT * CURVE_COUNT;

/**
 * What a new row or table takes: the colour fewest of `ids` have, the earliest among equals, and of it the first number
 * that none of them has. So six rows have six plain lines, and the seventh has the first colour again with dashes.
 */
export function freeColour(sheet: Sheet, ids: readonly string[]): number {
  const used = new Array<number>(CURVE_COUNT).fill(0);
  const taken = new Set<number>();
  for (const id of ids) {
    const colour = colourOf(sheet, id);
    used[colour % CURVE_COUNT]! += 1;
    taken.add(colour);
  }
  const hue = used.indexOf(Math.min(...used));
  for (let number = hue; number < COLOUR_NUMBERS; number += CURVE_COUNT) if (!taken.has(number)) return number;
  return hue;
}

function readTable(entry: Record<string, unknown>, id: string): DataTable | null {
  const { rows, model, fit, visible } = entry;
  if (!Array.isArray(rows) || rows.length < 1 || rows.length > DATA_ROWS ||
      !rows.every(row => Array.isArray(row) && row.length === 2 && row.every(isCell))) return null;
  const typed = (rows as DataRow[]).some(([x, y]) => x.trim() !== '' || y.trim() !== '');
  const known = MODELS.find(candidate => candidate === model) ?? 'linear';
  // A table of the old interface has no `fit`: it drew its curve whenever it had data.
  const fitted = typeof fit === 'boolean' ? fit : typed;
  return { id, rows: rows as DataRow[], model: fitted ? known : null, visible: visible !== false };
}

/** The next id of a table: `t` and one more than the largest in use. */
export function nextTableId(taken: Iterable<string>): string {
  let largest = 0;
  const all = new Set(taken);
  for (const id of all) {
    const match = /^t([0-9]{1,9})$/.exec(id);
    if (match) largest = Math.max(largest, Number(match[1]));
  }
  let next = largest + 1;
  while (all.has(`t${next}`)) next += 1;
  return `t${next}`;
}

/**
 * Reads the workspace's part of a state. Nothing in it can make the state unreadable: an entry that is not as
 * expected is left out, an id that names no row is dropped, and a row that is not listed comes after the listed ones.
 */
export function readSheet(state: CalculatorState): Sheet {
  const entries = state.tables.slice(1);
  const rowIds = new Set(state.expressions.map(row => row.id));
  const tables: DataTable[] = [];
  const taken = new Set<string>(rowIds);
  for (const entry of entries) {
    if (!isData(entry)) continue;
    const id = isId(entry.id) && !taken.has(entry.id) ? entry.id : nextTableId(taken);
    const table = readTable(entry, id);
    if (!table) continue;
    // An empty table of the old interface is no table.
    if (!isId(entry.id) && table.model === null) continue;
    taken.add(id);
    tables.push(table);
  }
  const tableIds = new Set(tables.map(table => table.id));
  const own = entries.find(isSheet);
  const listed = Array.isArray(own?.order) ? (own.order as unknown[]).filter(isId) : [];
  const items: Item[] = [];
  const seen = new Set<string>();
  const put = (id: string) => {
    if (seen.has(id)) return;
    if (rowIds.has(id)) items.push({ kind: 'row', id });
    else if (tableIds.has(id)) items.push({ kind: 'table', id });
    else return;
    seen.add(id);
  };
  // The rows keep the order of `expressions`: a listed table stands after the row it was listed after.
  const after = new Map<string | null, string[]>();
  let last: string | null = null;
  for (const id of listed) {
    if (rowIds.has(id)) last = id;
    else if (tableIds.has(id)) after.set(last, [...(after.get(last) ?? []), id]);
  }
  for (const id of after.get(null) ?? []) put(id);
  for (const row of state.expressions) {
    put(row.id);
    for (const id of after.get(row.id) ?? []) put(id);
  }
  for (const table of tables) put(table.id);

  const colours: Record<string, number> = {};
  if (isRecord(own?.colours)) {
    for (const [id, colour] of Object.entries(own.colours)) {
      if (seen.has(id) && Number.isInteger(colour) && (colour as number) >= 0 && (colour as number) < COLOUR_NUMBERS) colours[id] = colour as number;
    }
  }
  // Where an older app left two with one colour, the later has it with dashes.
  const numbers = new Set(Object.values(colours));
  for (const { id } of items) {
    if (id in colours) continue;
    let number = defaultColour(id);
    while (numbers.has(number) && number + CURVE_COUNT < COLOUR_NUMBERS) number += CURVE_COUNT;
    numbers.add(number);
    if (number !== defaultColour(id)) colours[id] = number;
  }
  const values: Record<string, readonly string[]> = {};
  if (isRecord(own?.values)) {
    for (const [id, xs] of Object.entries(own.values)) {
      if (rowIds.has(id) && Array.isArray(xs) && xs.length <= VALUE_ROWS && xs.every(isCell)) values[id] = xs as string[];
    }
  }
  const fractions = Array.isArray(own?.fractions) ? (own.fractions as unknown[]).filter((id): id is string => isId(id) && rowIds.has(id)) : [];
  const split = typeof own?.split === 'number' && own.split > 0 && own.split < 1 ? own.split : null;
  const keypad = typeof own?.keypad === 'boolean' ? own.keypad : null;
  return { items, tables, colours, values, fractions: [...new Set(fractions)], split, keypad };
}

/**
 * A state with the workspace's part replaced. The first entry and every entry of another kind are kept where they
 * are; the tables follow, and then the workspace's own entry, when it has anything to say.
 */
export function withSheet(state: CalculatorState, sheet: Sheet, expressions: readonly CalculatorExpression[] = state.expressions): CalculatorState {
  const others = state.tables.slice(1).filter(entry => !isData(entry) && !isSheet(entry));
  const data = sheet.tables.map(table => ({
    kind: DATA_KIND, id: table.id, rows: table.rows.map(([x, y]) => [x, y]), model: table.model ?? 'linear', prediction: '',
    fit: table.model !== null, visible: table.visible
  }));
  const ids = new Set([...expressions.map(row => row.id), ...sheet.tables.map(table => table.id)]);
  const rowIds = new Set(expressions.map(row => row.id));
  const own: Record<string, unknown> = { kind: SHEET_KIND };
  if (sheet.tables.length) own.order = sheet.items.map(item => item.id).filter(id => ids.has(id));
  const colours = Object.fromEntries(Object.entries(sheet.colours).filter(([id, colour]) => ids.has(id) && colour !== defaultColour(id)));
  if (Object.keys(colours).length) own.colours = colours;
  const values = Object.fromEntries(Object.entries(sheet.values).filter(([id]) => rowIds.has(id)).map(([id, xs]) => [id, [...xs]]));
  if (Object.keys(values).length) own.values = values;
  const fractions = sheet.fractions.filter(id => rowIds.has(id));
  if (fractions.length) own.fractions = fractions;
  if (sheet.split !== null) own.split = Math.round(sheet.split * 1000) / 1000;
  if (sheet.keypad !== null) own.keypad = sheet.keypad;
  const said = Object.keys(own).length > 1;
  const rest = [...others, ...data, ...(said ? [own] : [])];
  const tables = rest.length || state.tables.length ? [state.tables[0] ?? null, ...rest] : [];
  return { ...state, expressions, tables };
}

/** The rows in the order of `items`, for `expressions`: the engine and an older app read them in this order. */
export function orderedRows(expressions: readonly CalculatorExpression[], items: readonly Item[]): CalculatorExpression[] {
  const byId = new Map(expressions.map(row => [row.id, row]));
  const ordered: CalculatorExpression[] = [];
  for (const item of items) {
    const row = item.kind === 'row' ? byId.get(item.id) : undefined;
    if (row) ordered.push(row);
  }
  return ordered;
}

/** How many of the 32 rows a state uses: every row, every table, and every fitted curve (it is a row of the engine). */
export const rowsUsed = (state: CalculatorState, sheet: Sheet): number =>
  state.expressions.length + sheet.tables.length + sheet.tables.filter(table => table.model !== null).length;

export const EMPTY_PAIR: DataRow = ['', ''];
