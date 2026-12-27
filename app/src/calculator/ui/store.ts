import { CELL_LENGTH, DATA_ROWS, withFitTable, type FitTableState, type Model } from '../fit/state';
import { adoptParameters, carryParameters, parameterProblem, readParameters, withParameters, type ParameterSpec } from '../plot/parameters';
import type { Angle } from '../types';
import {
  DEFAULT_XS, defaultColour, EMPTY_PAIR, freeColour, nextTableId, orderedRows, readSheet, rowsUsed, VALUE_ROWS, withSheet,
  type DataTable, type Item, type Sheet
} from './sheet';
import { LIMITS } from '../limits';
import {
  blankExpression, canAddExpression, nextExpressionId, readCalculatorState,
  type CalculatorExpression, type CalculatorMode, type CalculatorState
} from './state';

/** One committed result in the history list: what was typed and what it gave. Never stored with the attempt. */
export interface HistoryEntry {
  readonly key: number;
  readonly text: string;
  readonly result: string;
}

/** Where focus goes after an undo or a redo: an expression, and the caret in it when the text changed. */
export interface Restore {
  readonly id: string | null;
  readonly caret: number | null;
}

interface Step {
  readonly state: CalculatorState;
  /** The expression the change was about, to put focus back on it. */
  readonly about: string | null;
  /** The step takes the graph's view with it: Clear, which undo brings back whole. */
  readonly view?: boolean;
}

export interface StoreOptions {
  /** The stored `tools.calculator` value, read with `readCalculatorState`. */
  readonly stored?: unknown;
  /** The modes the module allows; the first is the one a fresh calculator opens in. */
  readonly modes: readonly CalculatorMode[];
  /** Called with the new state after every change, to persist it. The state is the ADR 0004 shape and nothing more. */
  readonly onChange?: (state: CalculatorState) => void;
  /** Milliseconds, for grouping keystrokes into one undo step. */
  readonly now?: () => number;
}

/** Keystrokes in one expression this close together are undone together. */
export const TYPING_BURST_MS = 1500;
/** Undo steps kept; the oldest are dropped past this. */
export const UNDO_LIMIT = 200;
/** History entries kept, newest first. */
export const HISTORY_LIMIT = 30;

/**
 * One calculator's working state: the stored ADR shape, its undo and redo steps, and the history of committed
 * results. The host keeps a store for as long as the attempt is open, so closing and reopening the workspace keeps
 * everything; only `state` is handed to `onChange` for storage. Undo and redo cover every change to the
 * expressions, the paired data (#375) and the angle unit; switching mode and moving the graph's view or table are view
 * changes and are not undone.
 */
export class CalculatorStore {
  private current: CalculatorState;
  private past: Step[] = [];
  private future: Step[] = [];
  private burst: { id: string; at: number } | null = null;
  private entries: HistoryEntry[] = [];
  private historyKey = 0;
  private reset: boolean;
  private read: { readonly state: CalculatorState; readonly sheet: Sheet } | null = null;
  private readonly listeners = new Set<() => void>();
  private readonly now: () => number;
  readonly modes: readonly CalculatorMode[];

  constructor(private readonly options: StoreOptions) {
    const reading = readCalculatorState(options.stored, options.modes);
    this.current = reading.state;
    this.reset = reading.reset;
    this.modes = options.modes;
    this.now = options.now ?? (() => Date.now());
  }

  get state(): CalculatorState { return this.current; }
  get canUndo(): boolean { return this.past.length > 0; }
  get canRedo(): boolean { return this.future.length > 0; }
  get history(): readonly HistoryEntry[] { return this.entries; }
  /** True when the stored value could not be read and a fresh calculator replaced it (ADR 0004 section 5). */
  get resetNotice(): boolean { return this.reset; }

  /** The workspace's part of the state (#717): the order of rows and tables, the tables, colours and what the eye chose. */
  get sheet(): Sheet {
    if (this.read?.state !== this.current) this.read = { state: this.current, sheet: readSheet(this.current) };
    return this.read.sheet;
  }

  /** Whether another row or table fits: rows, tables and fitted curves together are at most 32 (ADR 0004 section 2). */
  get canInsert(): boolean { return rowsUsed(this.current, this.sheet) < LIMITS.maxRows; }

  subscribe(listener: () => void): () => void {
    this.listeners.add(listener);
    return () => { this.listeners.delete(listener); };
  }

  dismissNotice(): void {
    if (!this.reset) return;
    this.reset = false;
    this.notify();
  }

  /** Ends the current typing burst, so the next keystroke starts a new undo step. */
  checkpoint(): void { this.burst = null; }

  /** Replaces the text of expression `id`. Keystrokes in a burst form one undo step. */
  edit(id: string, text: string): void {
    const index = this.indexOf(id);
    if (index < 0 || this.current.expressions[index]!.text === text) return;
    const at = this.now();
    const continuing = this.burst?.id === id && at - this.burst.at < TYPING_BURST_MS && this.past.length > 0;
    const expressions = this.current.expressions.map(item => item.id === id ? { ...item, text } : item);
    this.commit({ ...this.current, expressions }, id, !continuing);
    this.burst = { id, at };
  }

  /** Adds an expression after `after` (or at the end) and returns its id, or null at the row limit. */
  add(after: string | null = null, text = ''): string | null {
    if (!canAddExpression(this.current)) return null;
    const id = nextExpressionId(this.allIds());
    const expressions = [...this.current.expressions];
    const index = after === null ? -1 : this.indexOf(after);
    expressions.splice(index < 0 ? expressions.length : index + 1, 0, { ...blankExpression(id), text });
    this.commit({ ...this.current, expressions }, id);
    return id;
  }

  /**
   * Deletes expression `id` and returns the id focus should move to: the expression now in its place, else the one
   * before it. Deleting the only expression leaves one empty expression, under a new id.
   */
  remove(id: string): string | null {
    const index = this.indexOf(id);
    if (index < 0) return null;
    let expressions = this.current.expressions.filter(item => item.id !== id);
    if (!expressions.length) expressions = [blankExpression(nextExpressionId(this.allIds()))];
    this.commit({ ...this.current, expressions }, id);
    return (expressions[index] ?? expressions[index - 1])!.id;
  }

  /** Moves expression `id` one place up (-1) or down (1). Returns its new position from 1, or null if it cannot move. */
  move(id: string, by: -1 | 1): number | null {
    const index = this.indexOf(id);
    const target = index + by;
    if (index < 0 || target < 0 || target >= this.current.expressions.length) return null;
    const expressions = [...this.current.expressions];
    [expressions[index], expressions[target]] = [expressions[target]!, expressions[index]!];
    this.commit({ ...this.current, expressions }, id);
    return target + 1;
  }

  /** Shows or hides expression `id`. A hidden expression still defines its names; only its result is not shown. */
  toggleVisible(id: string): boolean | null {
    const index = this.indexOf(id);
    if (index < 0) return null;
    const visible = !this.current.expressions[index]!.visible;
    const expressions = this.current.expressions.map(item => item.id === id ? { ...item, visible } : item);
    this.commit({ ...this.current, expressions }, id);
    return visible;
  }

  /**
   * Adds a row after the row or table `after` (or at the end) and returns its id, or null when the calculator is full.
   * The row takes the colour the fewest rows have.
   */
  insert(after: string | null = null, text = ''): string | null {
    if (!this.canInsert) return null;
    const sheet = this.sheet;
    const id = nextExpressionId(this.allIds());
    const at = after === null ? -1 : sheet.items.findIndex(item => item.id === after);
    const items = [...sheet.items];
    items.splice(at < 0 ? items.length : at + 1, 0, { kind: 'row', id });
    const colour = freeColour(sheet, sheet.items.map(item => item.id));
    const colours = colour === defaultColour(id) ? sheet.colours : { ...sheet.colours, [id]: colour };
    const expressions = orderedRows([...this.current.expressions, { ...blankExpression(id), text }], items);
    this.commit(withSheet(this.current, { ...sheet, items, colours }, expressions), id);
    return id;
  }

  /** Adds an empty table after the row or table `after` (or at the end) and returns its id, or null when full. */
  addTable(after: string | null = null): string | null {
    if (!this.canInsert) return null;
    const sheet = this.sheet;
    const id = nextTableId(this.allTableIds());
    const at = after === null ? -1 : sheet.items.findIndex(item => item.id === after);
    const items = [...sheet.items];
    items.splice(at < 0 ? items.length : at + 1, 0, { kind: 'table', id });
    const colour = freeColour(sheet, sheet.items.map(item => item.id));
    const colours = colour === defaultColour(id) ? sheet.colours : { ...sheet.colours, [id]: colour };
    const table: DataTable = { id, rows: [EMPTY_PAIR, EMPTY_PAIR], model: null, visible: true };
    this.commit(withSheet(this.current, { ...sheet, items, colours, tables: [...sheet.tables, table] }), id);
    return id;
  }

  /**
   * Deletes the row or table `id` and returns the id of what now stands in its place, else of what stood before it.
   * Deleting the last thing leaves one empty row, under a new id.
   */
  removeItem(id: string): string | null {
    const sheet = this.sheet;
    const at = sheet.items.findIndex(item => item.id === id);
    if (at < 0) return null;
    let items = sheet.items.filter(item => item.id !== id);
    let expressions = this.current.expressions.filter(row => row.id !== id);
    if (!items.length) {
      const fresh = nextExpressionId(this.allIds());
      expressions = [blankExpression(fresh)];
      items = [{ kind: 'row', id: fresh }];
    }
    const tables = sheet.tables.filter(table => table.id !== id);
    this.commit(withSheet(this.current, { ...sheet, items, tables }, expressions), id);
    return (items[at] ?? items[at - 1])!.id;
  }

  /** Moves the row or table `id` to place `to` (from 0) among the others. True when it moved. */
  reorder(id: string, to: number): boolean {
    const sheet = this.sheet;
    const from = sheet.items.findIndex(item => item.id === id);
    const target = Math.max(0, Math.min(sheet.items.length - 1, to));
    if (from < 0 || from === target) return false;
    const items: Item[] = [...sheet.items];
    items.splice(target, 0, ...items.splice(from, 1));
    this.commit(withSheet(this.current, { ...sheet, items }, orderedRows(this.current.expressions, items)), id);
    return true;
  }

  /** Types into one cell of a table. The table grows to hold the cell; rows with nothing in them at its end are let go. */
  setCell(id: string, row: number, column: 0 | 1, text: string): void {
    const sheet = this.sheet;
    const table = sheet.tables.find(candidate => candidate.id === id);
    if (!table || row < 0 || row >= DATA_ROWS || text.length > CELL_LENGTH) return;
    const rows = table.rows.map(pair => [...pair] as [string, string]);
    while (rows.length <= row) rows.push(['', '']);
    if (rows[row]![column] === text) return;
    rows[row]![column] = text;
    while (rows.length > 1 && rows[rows.length - 1]!.every(cell => cell.trim() === '')) rows.pop();
    const key = `${id}:${row}:${column}`;
    const at = this.now();
    const continuing = this.burst?.id === key && at - this.burst.at < TYPING_BURST_MS && this.past.length > 0;
    this.commit(withSheet(this.current, { ...sheet, tables: sheet.tables.map(candidate => candidate === table ? { ...table, rows } : candidate) }), id, !continuing);
    this.burst = { id: key, at };
  }

  /** Fits `model` to a table, or takes its fit away (null). */
  setModel(id: string, model: Model | null): void {
    const sheet = this.sheet;
    const table = sheet.tables.find(candidate => candidate.id === id);
    if (!table || table.model === model) return;
    if (model !== null && table.model === null && !this.canInsert) return;
    this.commit(withSheet(this.current, { ...sheet, tables: sheet.tables.map(candidate => candidate === table ? { ...table, model } : candidate) }), id);
  }

  /** Shows or hides the points of a table. */
  togglePoints(id: string): boolean | null {
    const sheet = this.sheet;
    const table = sheet.tables.find(candidate => candidate.id === id);
    if (!table) return null;
    this.commit(withSheet(this.current, { ...sheet, tables: sheet.tables.map(candidate => candidate === table ? { ...table, visible: !table.visible } : candidate) }), id);
    return !table.visible;
  }

  /** Shows a function's row as a table of values, at the x's given or the first five, or puts the table away (null). */
  setValues(id: string, xs: readonly string[] | null | undefined = undefined): void {
    const sheet = this.sheet;
    if (!this.current.expressions.some(row => row.id === id)) return;
    const values = { ...sheet.values };
    if (xs === null) delete values[id];
    else values[id] = (xs ?? DEFAULT_XS).slice(0, VALUE_ROWS).map(cell => cell.slice(0, CELL_LENGTH));
    if (JSON.stringify(values) === JSON.stringify(sheet.values)) return;
    this.commit(withSheet(this.current, { ...sheet, values }), id);
  }

  /** Types an x into the table of a function's row. Empty cells at its end are let go. */
  setValueCell(id: string, index: number, text: string): void {
    const xs = [...(this.sheet.values[id] ?? [])];
    if (index < 0 || index >= VALUE_ROWS) return;
    while (xs.length <= index) xs.push('');
    xs[index] = text;
    while (xs.length && xs[xs.length - 1]!.trim() === '') xs.pop();
    this.setValues(id, xs);
  }

  /** Removes everything typed: the rows, the tables and the graph's view. The angle unit and the layout stay. */
  clear(): string {
    const sheet = this.sheet;
    const id = nextExpressionId(this.allIds());
    const empty: Sheet = { ...sheet, items: [{ kind: 'row', id }], tables: [], colours: {}, values: {}, fractions: [] };
    this.commit(withSheet({ ...this.current, viewport: null }, empty, [blankExpression(id)]), id, true, true);
    return id;
  }

  /** Whether anything is typed that Clear would take away. */
  get clearable(): boolean {
    return this.current.expressions.some(row => row.text !== '') || this.current.expressions.length > 1 || this.sheet.tables.length > 0;
  }

  // What the eye chose is kept with the calculator and is not an undo step: undo and redo keep what is open now.

  /** Shows a row's result as a fraction, or as a decimal again. */
  toggleFraction(id: string): void {
    const sheet = this.sheet;
    const fractions = sheet.fractions.includes(id) ? sheet.fractions.filter(other => other !== id) : [...sheet.fractions, id];
    this.look(withSheet(this.current, { ...sheet, fractions }));
  }

  /** The graph's share of the room, 0 to 1, or null for the layout's own. */
  setSplit(split: number | null): void {
    if (this.sheet.split === split) return;
    this.look(withSheet(this.current, { ...this.sheet, split }));
  }

  setKeypad(keypad: boolean): void {
    if (this.sheet.keypad === keypad) return;
    this.look(withSheet(this.current, { ...this.sheet, keypad }));
  }

  /** The part of the plane the graph shows, or null for its home view. */
  setView(viewport: CalculatorState['viewport']): void {
    if (JSON.stringify(viewport) === JSON.stringify(this.current.viewport)) return;
    this.look({ ...this.current, viewport });
  }

  /** The ends and step of a slider, by the name it moves. One that cannot be used is not kept. */
  setRange(spec: ParameterSpec): void {
    if (parameterProblem(spec)) return;
    const saved = readParameters(this.current.tables).filter(other => other.name !== spec.name);
    const tables = withParameters(this.current.tables.length ? this.current.tables : [null], [...saved, spec]);
    if (JSON.stringify(tables) === JSON.stringify(this.current.tables)) return;
    this.look({ ...this.current, tables });
  }

  private look(next: CalculatorState): void {
    this.current = next;
    this.burst = null;
    this.changed();
  }

  setAngle(angle: Angle): void {
    if (this.current.angle === angle) return;
    this.commit({ ...this.current, angle }, null);
  }

  setFitTable(table: FitTableState): void {
    this.commit({ ...this.current, tables: withFitTable(this.current.tables, table) }, null);
  }

  /** Switches between the modes the module allows. The expressions are kept; it is not an undo step. */
  setMode(mode: CalculatorMode): void {
    if (this.current.mode === mode || !this.modes.includes(mode)) return;
    this.current = { ...this.current, mode };
    this.burst = null;
    this.changed();
  }

  /**
   * Saves the graph's `viewport` and its table of values, `tables[0]` (ADR 0004 section 5), as the graph gives them.
   * Like the mode, they are a view of the expressions and not an undo step: undo and redo keep the view that is open
   * now. The entries after the first (the paired data of #375) are the store's own, changed only by their own steps, so
   * an older copy the graph was drawn from never replaces them; the one exception is the saved ranges of the graph's parameters
   * (#363), which the graph owns and which are not an undo step either.
   */
  setPlotState(viewport: CalculatorState['viewport'], tables: readonly unknown[]): void {
    const next = adoptParameters([tables[0] ?? null, ...this.current.tables.slice(1)], tables);
    if (JSON.stringify([viewport, next]) === JSON.stringify([this.current.viewport, this.current.tables])) return;
    this.current = { ...this.current, viewport, tables: next };
    this.burst = null;
    this.changed();
  }

  /** Removes every expression and leaves one empty one. The angle unit, mode, viewport and tables stay. */
  clearAll(): string {
    const id = nextExpressionId(this.allIds());
    this.commit({ ...this.current, expressions: [blankExpression(id)] }, id);
    return id;
  }

  undo(): Restore | null { return this.travel(this.past, this.future); }
  redo(): Restore | null { return this.travel(this.future, this.past); }

  /** Records a committed result, newest first; the same text and result twice in a row is kept once. */
  record(text: string, result: string): void {
    const latest = this.entries[0];
    if (!text.trim() || (latest && latest.text === text && latest.result === result)) return;
    this.historyKey += 1;
    this.entries = [{ key: this.historyKey, text, result }, ...this.entries].slice(0, HISTORY_LIMIT);
    this.notify();
  }

  clearHistory(): void {
    if (!this.entries.length) return;
    this.entries = [];
    this.notify();
  }

  private travel(from: Step[], to: Step[]): Restore | null {
    const step = from.pop();
    if (!step) return null;
    const before = this.current;
    to.push({ state: before, about: step.about, ...(step.view ? { view: true } : {}) });
    // Mode and the graph's view and table of values are view choices, not undo steps: travelling keeps the ones open
    // now, and takes the paired data of the step.
    const pairedTables = step.state.tables.slice(1);
    const tables = before.tables.length || pairedTables.length ? carryParameters([before.tables[0] ?? null, ...pairedTables], before.tables) : [];
    const next = { ...step.state, mode: before.mode, viewport: step.view ? step.state.viewport : before.viewport, tables };
    // So are the fractions, the divider's place and the keypad (#717).
    const open = readSheet(before);
    const back = readSheet(next);
    const kept = { ...back, split: open.split, keypad: open.keypad, fractions: open.fractions };
    this.current = JSON.stringify([back.split, back.keypad, back.fractions]) === JSON.stringify([open.split, open.keypad, open.fractions]) ? next : withSheet(next, kept);
    this.burst = null;
    this.changed();
    return { id: step.about, caret: step.about === null ? null : caretAfter(before, step.state, step.about) };
  }

  private commit(next: CalculatorState, about: string | null, newStep = true, view = false): void {
    if (newStep) {
      this.past.push({ state: this.current, about, ...(view ? { view: true } : {}) });
      if (this.past.length > UNDO_LIMIT) this.past.shift();
    }
    this.future = [];
    // Any change ends a typing burst; `edit` starts the next one after committing.
    this.burst = null;
    this.current = next;
    this.changed();
  }

  private changed(): void {
    this.options.onChange?.(this.current);
    this.notify();
  }

  private notify(): void {
    for (const listener of [...this.listeners]) listener();
  }

  private indexOf(id: string): number {
    return this.current.expressions.findIndex(item => item.id === id);
  }

  /** Every table id undo could bring back, and every row id: a table never takes the id of a row. */
  private allTableIds(): string[] {
    const all = this.allIds().map(row => row.id);
    for (const state of [this.current, ...this.past.map(step => step.state), ...this.future.map(step => step.state)]) {
      for (const table of readSheet(state).tables) all.push(table.id);
    }
    return all;
  }

  /** Every id in the current state and the undo and redo steps, so a new id never collides with one undo could bring back. */
  private allIds(): CalculatorExpression[] {
    const all: CalculatorExpression[] = [...this.current.expressions];
    for (const step of [...this.past, ...this.future]) all.push(...step.state.expressions);
    return all;
  }
}

/** Where the caret goes in `id` after its text went from `before` to `after`: the end of the part that changed. */
function caretAfter(before: CalculatorState, after: CalculatorState, id: string): number | null {
  const was = before.expressions.find(item => item.id === id)?.text;
  const now = after.expressions.find(item => item.id === id)?.text;
  if (now === undefined) return null;
  if (was === undefined || was === now) return now.length;
  let suffix = 0;
  while (suffix < was.length && suffix < now.length && was[was.length - 1 - suffix] === now[now.length - 1 - suffix]) suffix += 1;
  return now.length - suffix;
}
