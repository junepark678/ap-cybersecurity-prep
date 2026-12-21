import { withFitTable, type FitTableState } from '../fit/state';
import { adoptParameters, carryParameters } from '../plot/parameters';
import type { Angle } from '../types';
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
    to.push({ state: before, about: step.about });
    // Mode and the graph's view and table of values are view choices, not undo steps: travelling keeps the ones open
    // now, and takes the paired data of the step.
    const pairedTables = step.state.tables.slice(1);
    const tables = before.tables.length || pairedTables.length ? carryParameters([before.tables[0] ?? null, ...pairedTables], before.tables) : [];
    this.current = { ...step.state, mode: before.mode, viewport: before.viewport, tables };
    this.burst = null;
    this.changed();
    return { id: step.about, caret: step.about === null ? null : caretAfter(before, step.state, step.about) };
  }

  private commit(next: CalculatorState, about: string | null, newStep = true): void {
    if (newStep) {
      this.past.push({ state: this.current, about });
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
