import type { CalculatorTextKey } from '../../text/calculator';
import type { EditKey } from './editing';

/**
 * The scientific keypad: two blocks of four columns and six rows, functions on the left and numbers on the right.
 * Every key types plain ASCII syntax the evaluator reads (ADR 0004 section 2), so a key and the physical keyboard
 * always agree. A key face shows a symbol where one reads better, drawn from the vendored faces (Roboto, then Noto
 * Sans Math), and under it the ASCII it types, so the key stays usable if the math face or a glyph fails (ADR 0004
 * section 5). Editing keys show our own icons instead of glyphs.
 *
 * `face` is a tiny markup: a `^` raises the next character (`x^2` draws x²), so no superscript code point the
 * vendored faces lack is needed.
 */
export type KeyAction = EditKey | { readonly kind: 'enter' };

export interface KeyDef {
  /** Stable id: the `data-key` of the button. */
  readonly id: string;
  readonly face: string;
  /** The ASCII the key types, shown under a symbolic face. Omitted where the face is already that ASCII. */
  readonly ascii?: string;
  readonly icon?: 'chevron-left' | 'chevron-right' | 'backspace' | 'return';
  readonly name: CalculatorTextKey;
  /** Values for a templated name (the digit keys). */
  readonly nameValues?: Record<string, string>;
  readonly action: KeyAction;
  /** Columns the key spans; the enter key spans its whole block. */
  readonly span?: number;
}

const insert = (text: string): EditKey => ({ kind: 'insert', text });
const call = (name: string, args: 1 | 2 = 1): EditKey => ({ kind: 'call', name, arguments: args });
const digit = (value: string): KeyDef => ({ id: `digit-${value}`, face: value, name: 'keyDigit', nameValues: { digit: value }, action: insert(value) });

export const FUNCTION_KEYS: readonly KeyDef[] = [
  { id: 'sin', face: 'sin', name: 'keySin', action: call('sin') },
  { id: 'cos', face: 'cos', name: 'keyCos', action: call('cos') },
  { id: 'tan', face: 'tan', name: 'keyTan', action: call('tan') },
  { id: 'pi', face: 'π', ascii: 'pi', name: 'keyPi', action: insert('pi') },

  { id: 'asin', face: 'asin', name: 'keyAsin', action: call('asin') },
  { id: 'acos', face: 'acos', name: 'keyAcos', action: call('acos') },
  { id: 'atan', face: 'atan', name: 'keyAtan', action: call('atan') },
  { id: 'e', face: 'e', name: 'keyE', action: insert('e') },

  { id: 'ln', face: 'ln', name: 'keyLn', action: call('ln') },
  { id: 'log', face: 'log', name: 'keyLog', action: call('log') },
  { id: 'exp', face: 'e^x', ascii: 'exp', name: 'keyExp', action: call('exp') },
  { id: 'x', face: 'x', name: 'keyX', action: insert('x') },

  { id: 'sqrt', face: '√', ascii: 'sqrt', name: 'keySqrt', action: call('sqrt') },
  { id: 'nthroot', face: '^n√', ascii: 'nthroot', name: 'keyNthroot', action: call('nthroot', 2) },
  { id: 'square', face: 'x^2', ascii: '^2', name: 'keySquare', action: insert('^2') },
  { id: 'power', face: 'x^y', ascii: '^', name: 'keyPower', action: insert('^') },

  { id: 'abs', face: '|x|', ascii: 'abs', name: 'keyAbs', action: call('abs') },
  { id: 'floor', face: '⌊x⌋', ascii: 'floor', name: 'keyFloor', action: call('floor') },
  { id: 'factorial', face: 'n!', ascii: '!', name: 'keyFactorial', action: insert('!') },
  { id: 'ten-power', face: '10^x', ascii: '10^', name: 'keyTenPower', action: insert('10^') },

  { id: 'min', face: 'min', name: 'keyMin', action: call('min', 2) },
  { id: 'max', face: 'max', name: 'keyMax', action: call('max', 2) },
  { id: 'comma', face: ',', name: 'keyComma', action: insert(',') },
  { id: 'equals', face: '=', name: 'keyEquals', action: insert('=') }
];

export const NUMBER_KEYS: readonly KeyDef[] = [
  { id: 'open', face: '(', name: 'keyOpen', action: insert('(') },
  { id: 'close', face: ')', name: 'keyClose', action: insert(')') },
  { id: 'backspace', face: '', icon: 'backspace', name: 'keyBackspace', action: { kind: 'backspace' } },
  { id: 'divide', face: '÷', ascii: '/', name: 'keyDivide', action: insert('/') },

  digit('7'), digit('8'), digit('9'),
  { id: 'times', face: '×', ascii: '*', name: 'keyTimes', action: insert('*') },

  digit('4'), digit('5'), digit('6'),
  { id: 'minus', face: '−', ascii: '-', name: 'keyMinus', action: insert('-') },

  digit('1'), digit('2'), digit('3'),
  { id: 'plus', face: '+', name: 'keyPlus', action: insert('+') },

  digit('0'),
  { id: 'point', face: '.', name: 'keyPoint', action: insert('.') },
  { id: 'left', face: '', icon: 'chevron-left', name: 'keyLeft', action: { kind: 'left' } },
  { id: 'right', face: '', icon: 'chevron-right', name: 'keyRight', action: { kind: 'right' } },

  { id: 'enter', face: '', icon: 'return', name: 'keyEnter', action: { kind: 'enter' }, span: 4 }
];

/** Columns in each block. */
export const BLOCK_COLUMNS = 4;

/**
 * How the two blocks stand: side by side (eight columns, the number block's columns after the function block's), or
 * stacked (four columns, the number block's rows under the function block's), as the workspace draws them when it is
 * narrow (the 400 px dock, a narrow window).
 */
export type KeypadLayout = 'side' | 'stacked';

/**
 * The keypad as one grid for arrow-key movement in `layout`: each key's row and column as drawn. A spanning key fills
 * every cell it covers.
 */
export function keyGrid(layout: KeypadLayout = 'side'): readonly (readonly KeyDef[])[] {
  const rows: KeyDef[][] = [];
  const place = (keys: readonly KeyDef[], firstRow: number, firstColumn: number): number => {
    let row = firstRow;
    let column = 0;
    for (const key of keys) {
      const span = key.span ?? 1;
      for (let filled = 0; filled < span; filled += 1) {
        (rows[row] ??= [])[firstColumn + column] = key;
        column += 1;
      }
      if (column >= BLOCK_COLUMNS) { row += 1; column = 0; }
    }
    return row;
  };
  const functionRows = place(FUNCTION_KEYS, 0, 0);
  if (layout === 'stacked') place(NUMBER_KEYS, functionRows, 0);
  else place(NUMBER_KEYS, 0, BLOCK_COLUMNS);
  return rows;
}
