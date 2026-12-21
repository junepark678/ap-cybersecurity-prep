import { LIMITS } from '../limits';
import type { Angle } from '../types';

/**
 * The stored calculator state of ADR 0004 section 5, and nothing else: `{v:1, angle, mode, expressions:[{id,text,
 * visible}], viewport, tables}`. Only source text persists; every result is recomputed from it. The workspace never
 * writes results, history, caret positions or undo steps into it.
 *
 * `viewport` and `tables` hold the graph's state (#348) and the paired data (#375). The workspace's graph reads them
 * with `restorePlotState` and saves its view and table of values through the store (`setPlotState`); the paired data
 * is changed with `setFitTable`. This reader only checks their outer shape (an object or null, and an array) and
 * carries them through untouched.
 */
export const STATE_VERSION = 1;

/** The calculator modes a module policy can allow (ADR 0003 section 5: `off`, `scientific`, `graphing`, `switchable`). */
export type CalculatorMode = 'scientific' | 'graphing';
export type CalculatorPolicy = 'off' | CalculatorMode | 'switchable';

export interface CalculatorExpression {
  readonly id: string;
  readonly text: string;
  readonly visible: boolean;
}

export interface CalculatorState {
  readonly v: typeof STATE_VERSION;
  readonly angle: Angle;
  readonly mode: CalculatorMode;
  readonly expressions: readonly CalculatorExpression[];
  readonly viewport: Readonly<Record<string, unknown>> | null;
  readonly tables: readonly unknown[];
}

/** What a stored value turned out to be. `reset` means it was present but unreadable, so a fresh state replaced it. */
export interface StateReading {
  readonly state: CalculatorState;
  readonly reset: boolean;
}

/** The modes a module policy allows, first the one a fresh calculator opens in. `off` allows none. */
export function policyModes(policy: CalculatorPolicy): readonly CalculatorMode[] {
  switch (policy) {
    case 'off': return [];
    case 'scientific': return ['scientific'];
    case 'graphing': return ['graphing'];
    case 'switchable': return ['scientific', 'graphing'];
  }
}

/** One blank expression: what a new calculator, or one cleared of everything, shows. */
export function freshState(modes: readonly CalculatorMode[]): CalculatorState {
  return { v: STATE_VERSION, angle: 'radians', mode: modes[0] ?? 'scientific', expressions: [blankExpression('e1')], viewport: null, tables: [] };
}

export const blankExpression = (id: string): CalculatorExpression => ({ id, text: '', visible: true });

/**
 * The next expression id: `e` and one more than the largest number any `e<n>` id already uses, passed over while
 * another id holds it. Ids are never reused within a state, so undo can bring a deleted expression back under its own
 * id; `expressions` is every expression the store can still show, the undo and redo steps included. A stored id may be
 * any short name (`e999999999`, `e1000000000`, `row-1`), so the number is only a start: the id is checked against
 * every id in use. Deterministic, so tests can name them.
 */
export function nextExpressionId(expressions: Iterable<CalculatorExpression>): string {
  const taken = new Set<string>();
  let largest = 0;
  for (const { id } of expressions) {
    taken.add(id);
    // Up to 15 digits: the number and the one after it are exact.
    const match = /^e([0-9]{1,15})$/.exec(id);
    if (match) largest = Math.max(largest, Number(match[1]));
  }
  let next = largest + 1;
  while (taken.has(`e${next}`)) next += 1;
  return `e${next}`;
}

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);

const STATE_KEYS = ['angle', 'expressions', 'mode', 'tables', 'v', 'viewport'];
const EXPRESSION_KEYS = ['id', 'text', 'visible'];
const sameKeys = (value: Record<string, unknown>, keys: readonly string[]) => {
  const own = Object.keys(value).sort();
  return own.length === keys.length && own.every((key, index) => key === keys[index]);
};

function readExpression(value: unknown): CalculatorExpression | null {
  if (!isRecord(value) || !sameKeys(value, EXPRESSION_KEYS)) return null;
  const { id, text, visible } = value;
  if (typeof id !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(id) || typeof text !== 'string' || typeof visible !== 'boolean') return null;
  return { id, text, visible };
}

/**
 * Reads a stored `tools.calculator` value for a module that allows `modes`. Nothing stored opens a fresh calculator.
 * A value of another version, or one that is not exactly the version 1 shape, is replaced by a fresh state and
 * reported as `reset`, so the workspace can say so (ADR 0004 section 5). A stored mode the module does not allow
 * becomes its first allowed mode; the expressions are kept either way. A stored list longer than the row limit is
 * kept as it is: the evaluator reports the rows past the limit.
 */
export function readCalculatorState(value: unknown, modes: readonly CalculatorMode[]): StateReading {
  if (value === undefined || value === null) return { state: freshState(modes), reset: false };
  const reset = { state: freshState(modes), reset: true };
  if (!isRecord(value) || value.v !== STATE_VERSION || !sameKeys(value, STATE_KEYS)) return reset;
  const { angle, mode, expressions, viewport, tables } = value;
  if (angle !== 'radians' && angle !== 'degrees') return reset;
  if (mode !== 'scientific' && mode !== 'graphing') return reset;
  if (!Array.isArray(expressions) || !Array.isArray(tables) || !(viewport === null || isRecord(viewport))) return reset;
  const read: CalculatorExpression[] = [];
  const ids = new Set<string>();
  for (const item of expressions) {
    const expression = readExpression(item);
    if (!expression || ids.has(expression.id)) return reset;
    ids.add(expression.id);
    read.push(expression);
  }
  return {
    state: {
      v: STATE_VERSION, angle,
      mode: modes.length === 0 || modes.includes(mode) ? mode : modes[0]!,
      expressions: read.length ? read : [blankExpression('e1')],
      viewport, tables
    },
    reset: false
  };
}

/** Whether another expression can be added (ADR 0004 section 2: at most 32 rows). */
export const canAddExpression = (state: CalculatorState): boolean => state.expressions.length < LIMITS.maxRows;
