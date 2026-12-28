import { COORDINATES, PATH_PARAMETER } from '../ast';
import { fitRows, type FitResult, type FittedModel } from '../fit/fit';
import { BUILTINS, CONSTANTS } from '../functions';
import { drawnRows, type GraphPoints, type GraphRow } from '../graph';
import { parseRow } from '../parser';
import { compileAll } from '../plot/compile';
import { defaultSpec, parameterRows, readParameters, type ParameterRow, type ParameterSpec } from '../plot/parameters';
import { planRowModel, type RowModel } from '../row-model';
import { namesOf, type Names } from '../names';
import { finish } from '../scheduler';
import { isFailure, isValue, type Angle, type Failure, type RowOutput } from '../types';
import { plainRows } from './plain';
import { colourOf, type DataTable, type Sheet } from './sheet';
import type { CalculatorExpression, CalculatorState } from './state';

/**
 * What the workspace reads off the rows before anything is computed (#717): which rows are curves and which are
 * numbers, which letters have no value yet and can become sliders, which rows a slider moves, and the fitted curves of
 * the tables. It parses and links the rows and fits the tables; nothing is evaluated or sampled.
 */

/** A fitted curve of a table, as a row of its own: `f(x) = 1.5x + 0.2`, so that another row can ask for `f(10)`. */
export interface FitLine {
  readonly table: string;
  /** The id of its hidden row in the engine and of its curve in the graph. */
  readonly id: string;
  /** The name it defines: the first of f, g, h… that no row uses. */
  readonly name: string;
  readonly result: FitResult;
  /** The definition as the engine reads it, with every digit, or null when there is no fit. */
  readonly text: string | null;
}

/** A letter of a row that has no value: a tap gives it one, and a slider. */
export interface Offer { readonly name: string }

/** The range a path is drawn over while it has none written: 0 to `to`, a whole turn as the row would write it. */
export interface PathRange { readonly name: string; readonly to: string }

/** The range as the row takes it after its formula. */
export const rangeText = (path: PathRange): string => `:0<=${path.name}<=${path.to}`;

export interface Reading {
  /** The rows the engine computes: the typed rows, then the fitted curves as definitions. */
  readonly engine: readonly CalculatorExpression[];
  /** Rows that are drawn where there is a graph: a row in x, a relation, a path, a sequence. */
  readonly curves: ReadonlySet<string>;
  /** Rows that a slider moves, by row. */
  readonly sliders: ReadonlyMap<string, { readonly row: ParameterRow; readonly spec: ParameterSpec }>;
  /** Rows whose right side is only a number they state: there is no result to show beside it. */
  readonly stated: ReadonlySet<string>;
  /** Drawn paths without a written range, by row. */
  readonly paths: ReadonlyMap<string, PathRange>;
  readonly offers: ReadonlyMap<string, readonly Offer[]>;
  readonly fits: ReadonlyMap<string, FitLine>;
  /** Every row as the graph takes it: numbers are not drawn, and a fit comes with its definition. */
  readonly graphRows: readonly GraphRow[];
  readonly graphPoints: readonly GraphPoints[];
  /** Whether anything can be drawn: a curve, or a point of a table. */
  readonly drawable: boolean;
  /** Rows that can be shown as a table of values: functions of x. */
  readonly functions: ReadonlySet<string>;
  /** What the rows and the fits define, for the fields: a run of letters that is no name is a product. */
  readonly names: Names;
}

const FIT_NAMES = ['f', 'g', 'h', 'p', 'q', 'u', 'v', 'w'];
export const fitId = (table: string): string => `${table}-fit`;

/** A number as the engine's text, in brackets when it has a sign or an exponent. */
const literal = (value: number): string => {
  const text = String(value);
  return /^[0-9.]+$/.test(text) ? text : `(${text})`;
};

/** A fitted model as a definition the engine reads, with every digit of its coefficients. */
export function fitDefinition(name: string, fit: FittedModel): string {
  if (fit.model === 'linear') return `${name}(x) = ${literal(fit.m)}*x + ${literal(fit.b)}`;
  if (fit.model === 'quadratic') return `${name}(x) = ${literal(fit.a)}*x^2 + ${literal(fit.b)}*x + ${literal(fit.c)}`;
  return `${name}(x) = ${literal(fit.a)}*${literal(fit.b)}^x`;
}

const known = (name: string, model: RowModel): boolean =>
  model.definers.has(name) || CONSTANTS.has(name) || BUILTINS.has(name) || (COORDINATES as readonly string[]).includes(name);

/** The letters of each row that have no value, in the order they are written. */
function offersOf(model: RowModel, extra: ReadonlySet<string>): Map<string, Offer[]> {
  const offers = new Map<string, Offer[]>();
  const has = (name: string) => known(name, model) || extra.has(name);
  for (const row of model.rows) {
    const names: string[] = [];
    for (const reference of row.references) {
      if (reference.isCall || reference.shadowed || has(reference.name)) continue;
      if (!names.includes(reference.name)) names.push(reference.name);
    }
    if (names.length) offers.set(row.id, names.slice(0, 4).map(name => ({ name })));
  }
  return offers;
}

/** Whether a row is a number rather than a curve: a bare expression that does not use x. */
const isNumber = (row: RowModel['rows'][number]): boolean =>
  row.kind === 'expression' && !row.references.some(reference => reference.name === 'x' && !reference.isCall);

export function readRows(state: CalculatorState, sheet: Sheet, angle: Angle, graph: boolean): Reading {
  // Without a graph x and y can have a value: the engine then takes them under other letters (`plainRows`).
  const plain = graph ? null : plainRows(state.expressions, finish(planRowModel(state.expressions, parseRow)));
  const rows = plain?.rows ?? state.expressions;
  const model = finish(planRowModel(rows, parseRow));

  // The fits, each under the first name no row and no earlier fit has.
  const fits = new Map<string, FitLine>();
  const taken = new Set<string>();
  const nameFor = (): string => {
    for (let round = 0; ; round += 1) {
      for (const letter of FIT_NAMES) {
        const name = round ? `${letter}${round}` : letter;
        if (!known(name, model) && !taken.has(name)) { taken.add(name); return name; }
      }
    }
  };
  for (const table of sheet.tables) {
    if (table.model === null) continue;
    const result = fitRows(table.rows, table.model);
    const name = nameFor();
    fits.set(table.id, { table: table.id, id: fitId(table.id), name, result, text: result.status === 'fit' ? fitDefinition(name, result.fit) : null });
  }
  const defined = [...fits.values()].filter(fit => fit.text !== null);
  const engine: CalculatorExpression[] = [...rows, ...defined.map(fit => ({ id: fit.id, text: fit.text!, visible: false }))];

  const numbers = new Set(model.rows.filter(isNumber).map(row => row.id));
  const stated = new Set<string>();
  for (const row of model.rows) {
    const parsed = row.parsed;
    if (parsed?.kind === 'variable' && (parsed.expression.type === 'number' ||
        (parsed.expression.type === 'unary' && parsed.expression.operand.type === 'number'))) stated.add(row.id);
  }

  const ranges = readParameters(state.tables);
  const sliders = new Map<string, { row: ParameterRow; spec: ParameterSpec }>();
  for (const found of parameterRows(engine)) {
    // The slider has the letter as it is written.
    const row = { ...found, name: plain?.letters.get(found.name) ?? found.name };
    sliders.set(row.id, { row, spec: ranges.find(spec => spec.name === row.name) ?? defaultSpec(row.name, row.value) });
  }

  const typed: GraphRow[] = rows.map(row => ({
    kind: 'expression', id: row.id, text: row.text, colour: colourOf(sheet, row.id), visible: row.visible && !numbers.has(row.id)
  }));
  // A fit is drawn from its model; its definition is there too, unseen, for the rows that call it.
  const fitted: GraphRow[] = defined.flatMap((fit): GraphRow[] => {
    const table = sheet.tables.find(candidate => candidate.id === fit.table)!;
    return [
      { kind: 'expression', id: `${fit.id}-name`, text: fit.text!, colour: colourOf(sheet, table.id), visible: false },
      { kind: 'fit', id: fit.id, text: `${fit.name}(x)`, colour: colourOf(sheet, table.id), visible: table.visible, fit: (fit.result as Extract<FitResult, { status: 'fit' }>).fit }
    ];
  });
  const graphRows = [...typed, ...fitted];
  const graphPoints: GraphPoints[] = sheet.tables.map(table => ({
    id: table.id, colour: colourOf(sheet, table.id), visible: table.visible, points: pointsOf(table)
  }));

  // A row stays a curve while its dot hides it.
  const drawn = graph ? drawnRows(typed.map(row => ({ ...row, visible: !numbers.has(row.id) })), angle) : new Set<string>();
  const curves = new Set(rows.filter(row => drawn.has(row.id)).map(row => row.id));
  const paths = new Map<string, PathRange>();
  for (const row of model.rows) {
    const parsed = row.parsed;
    if ((parsed?.kind === 'parametric' || parsed?.kind === 'polar') && !parsed.range && curves.has(row.id)) {
      paths.set(row.id, { name: PATH_PARAMETER[parsed.kind], to: angle === 'degrees' ? '360' : '2pi' });
    }
  }
  const functions = new Set<string>();
  if (graph) for (const fn of compileAll(engine, angle)) if (fn.ok && !fn.region && curves.has(fn.id)) functions.add(fn.id);

  return {
    engine, curves, sliders, stated, paths, offers: offersOf(model, new Set(defined.map(fit => fit.name))), fits, graphRows, graphPoints, functions,
    names: namesOf([...state.expressions, ...engine.slice(rows.length)].map(row => row.text)),
    drawable: graph && (rows.some(row => row.visible && curves.has(row.id)) || graphPoints.some(table => table.visible && table.points.length > 0))
  };
}

/** The points of a table that have both numbers. */
export function pointsOf(table: DataTable): { x: number; y: number }[] {
  const points: { x: number; y: number }[] = [];
  for (const [x, y] of table.rows) {
    const [px, py] = [cellNumber(x), cellNumber(y)];
    if (px !== null && py !== null) points.push({ x: px, y: py });
  }
  return points;
}

const DECIMAL = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?$/i;

/** The number a cell holds, with a typed or a real minus sign, or null. */
export function cellNumber(text: string): number | null {
  const plain = text.trim().replace(/−/g, '-');
  const value = Number(plain);
  return DECIMAL.test(plain) && Number.isFinite(value) ? value : null;
}

/** The values of a function's row at each x of its table: a number, or null where it has none or the cell is no number. */
export function valuesAt(rows: readonly CalculatorExpression[], angle: Angle, id: string, xs: readonly string[]): (number | null)[] {
  const fn = compileAll(rows, angle).find(candidate => candidate.id === id);
  return xs.map(cell => {
    const x = cellNumber(cell);
    if (x === null || !fn?.ok) return null;
    const value: number | Failure = fn.valueAt(x);
    return typeof value === 'number' && Number.isFinite(value) ? value : null;
  });
}

/** What stands at the right end of a row. */
export type Shown =
  | { readonly kind: 'none' }
  | { readonly kind: 'value'; readonly value: number }
  /** Something only a graph shows (`x = 3`, a circle, a path), where there is none: no fault of the row's. */
  | { readonly kind: 'graphless' }
  | { readonly kind: 'problem'; readonly failure: Failure };

/** The kinds of row that have no number of their own: a graph is all that shows them. */
const DRAWN_ONLY: readonly RowOutput['kind'][] = ['relation', 'parametric', 'polar', 'sequence'];

/**
 * What a row shows of its output: a number, a problem, or nothing (a curve, a definition, a number it only states).
 * `graph`: the calculator has one.
 */
export function shownOf(row: CalculatorExpression, output: RowOutput | undefined, curve: boolean, stated: boolean, offered: boolean, graph = true): Shown {
  if (!row.text.trim() || curve || !output) return { kind: 'none' };
  if (!graph && DRAWN_ONLY.includes(output.kind)) return { kind: 'graphless' };
  if (isValue(output.result)) return stated ? { kind: 'none' } : { kind: 'value', value: output.result.value };
  if (isFailure(output.result)) {
    // A letter without a value is offered a slider instead of being called a problem.
    if (offered && output.result.code === 'unknownName') return { kind: 'none' };
    return { kind: 'problem', failure: output.result };
  }
  return { kind: 'none' };
}
