/**
 * Keypad editing of one native single-line input (ADR 0004 section 1: "native single-line expression inputs with
 * keypad insertion"). Pure: a field is its text and its selection, and every key turns one field into the next. The
 * workspace reads the selection from the input, applies a key here and writes text and selection back.
 */
export interface Field {
  readonly text: string;
  /** Selection start and end, UTF-16 offsets with `start <= end`; equal for a caret. */
  readonly start: number;
  readonly end: number;
}

export type EditKey =
  /** Types `text` over the selection, as typing would. */
  | { readonly kind: 'insert'; readonly text: string }
  /**
   * A call of a built-in function: `name(` and `)` around the selection. With `arguments: 2` a comma follows the
   * selection, ready for the second argument (`nthroot(x,n)`, `min(a,b)`).
   */
  | { readonly kind: 'call'; readonly name: string; readonly arguments: 1 | 2 }
  | { readonly kind: 'left' }
  | { readonly kind: 'right' }
  | { readonly kind: 'backspace' };

const IDENTIFIER_END = /[A-Za-z_][A-Za-z0-9_]*$/;
const IDENTIFIER_START = /^[A-Za-z_]/;
const WORD_START = /^[A-Za-z0-9_]/;
const WORD_END = /[A-Za-z_]$/;
const NUMBER_END = /[0-9.]$/;
/** The exponent letter of scientific notation: `2e3`, `2e+3` and `2e-3` are one number each to the evaluator. */
const EXPONENT_START = /^[eE]/;
const SIGN_START = /^[+-]/;
/** A number, standing as a token of its own, followed by the exponent letter: `2e` is 2 times e until a sign and digit follow. */
const NUMBER_THEN_E = /(?:^|[^A-Za-z0-9_.])(?:\d+\.?\d*|\.\d+)[eE]$/;

/**
 * A space between `left` and `right` when they would otherwise run together into one longer name or number: `x`
 * then `pi` would read as the unknown name `xpi`, but `x pi` multiplies; `2` then the `10^` key would read as `210^`,
 * but `2 10^` multiplies. A single digit key still joins a number (`1` then `2` is `12`, as typed).
 *
 * The constant e is the exponent letter of scientific notation too, so it is kept apart from a number on either side:
 * `2` then the e key gives `2 e` (two times e), never `2e`, which `+3` would turn into the number 2e+3 = 2000; a sign
 * key after a typed `2e` gives `2e +`, so the product it showed stays a product; and a number key before an `e`
 * gives `2 e`. Typed text is never changed: `2e+3` typed on the keyboard is scientific notation, as the evaluator reads it.
 */
function separated(left: string, insert: string, right: string): string {
  const startsNumber = /^\d/.test(insert);
  const runsTogether = IDENTIFIER_END.test(left)
    ? IDENTIFIER_START.test(insert) || startsNumber || (SIGN_START.test(insert) && NUMBER_THEN_E.test(left))
    : NUMBER_END.test(left) && ((startsNumber && insert.length > 1) || EXPONENT_START.test(insert));
  const before = runsTogether ? ' ' : '';
  // The insert ends in a number of its own (not digits joining the number before it), and an `e` follows.
  const startsOwnNumber = runsTogether || !NUMBER_END.test(left);
  const after = (WORD_END.test(insert) && WORD_START.test(right)) || (startsOwnNumber && NUMBER_END.test(insert) && EXPONENT_START.test(right)) ? ' ' : '';
  return `${before}${insert}${after}`;
}

/** Clamps a selection read from the DOM (which may be null or stale) into the text, start first. */
export function field(text: string, start: number | null | undefined, end: number | null | undefined): Field {
  const clamp = (value: number | null | undefined) => Math.min(Math.max(value ?? text.length, 0), text.length);
  const a = clamp(start);
  const b = clamp(end);
  return { text, start: Math.min(a, b), end: Math.max(a, b) };
}

function replace(current: Field, insert: string, caretOffset = insert.length, selectEnd = caretOffset): Field {
  const left = current.text.slice(0, current.start);
  const right = current.text.slice(current.end);
  const spaced = separated(left, insert, right);
  const lead = spaced.length - insert.length - (spaced.endsWith(' ') && !insert.endsWith(' ') ? 1 : 0);
  const text = left + spaced + right;
  return { text, start: left.length + lead + caretOffset, end: left.length + lead + selectEnd };
}

/** Applies one key to a field. Keys never select: the result is always a caret. */
export function applyKey(current: Field, key: EditKey): Field {
  switch (key.kind) {
    case 'insert': {
      const next = replace(current, key.text);
      return { ...next, start: next.end };
    }
    case 'call': {
      const selected = current.text.slice(current.start, current.end);
      const comma = key.arguments === 2 ? ',' : '';
      const insert = `${key.name}(${selected}${comma})`;
      // An empty selection leaves the caret inside the parentheses; a wrapped selection leaves it where the next
      // argument goes, or after the call when there is none.
      const caret = !selected ? key.name.length + 1 : insert.length - (comma ? 1 : 0);
      return replace(current, insert, caret);
    }
    case 'left': {
      const at = current.start === current.end ? Math.max(0, current.start - 1) : current.start;
      return { text: current.text, start: at, end: at };
    }
    case 'right': {
      const at = current.start === current.end ? Math.min(current.text.length, current.end + 1) : current.end;
      return { text: current.text, start: at, end: at };
    }
    case 'backspace': {
      if (current.start !== current.end) {
        return { text: current.text.slice(0, current.start) + current.text.slice(current.end), start: current.start, end: current.start };
      }
      if (current.start === 0) return current;
      const at = current.start - 1;
      return { text: current.text.slice(0, at) + current.text.slice(current.end), start: at, end: at };
    }
  }
}

export type HistoryAction = 'undo' | 'redo';

export function historyShortcut(event: KeyboardEvent): HistoryAction | null {
  if (!(event.ctrlKey || event.metaKey) || event.altKey) return null;
  const key = event.key.toLowerCase();
  if (key === 'z') return event.shiftKey ? 'redo' : 'undo';
  return key === 'y' && !event.shiftKey ? 'redo' : null;
}

export function historyInputAction(event: InputEvent): HistoryAction | null {
  if (event.inputType === 'historyUndo') return 'undo';
  return event.inputType === 'historyRedo' ? 'redo' : null;
}
