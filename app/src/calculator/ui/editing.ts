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

/**
 * A space between `left` and `right` when they would otherwise run together into one longer name or number: `x`
 * then `pi` would read as the unknown name `xpi`, but `x pi` multiplies; `2` then the `10^` key would read as `210^`,
 * but `2 10^` multiplies. A single digit key still joins a number (`1` then `2` is `12`, as typed).
 */
function separated(left: string, insert: string, right: string): string {
  const startsNumber = /^\d/.test(insert);
  const runsTogether = IDENTIFIER_END.test(left) ? IDENTIFIER_START.test(insert) || startsNumber
    : NUMBER_END.test(left) && startsNumber && insert.length > 1;
  const before = runsTogether ? ' ' : '';
  const after = WORD_END.test(insert) && WORD_START.test(right) ? ' ' : '';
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
