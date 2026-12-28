import type { FieldCommand } from '../field';
import type { IconName } from '../../components';
import type { WorkspaceTextKey } from '../../text/calculator-workspace';

/**
 * The keypad's keys (#717): numbers and what is needed all the time on the first page, functions on the second,
 * letters on the third. A key gives the field one `press`: a command, or what is typed (a digit, an operator, a name
 * of the engine, a piece such as `^2`). A long press gives the near relative (`sin` gives `asin`).
 *
 * A face is drawn text; `^` raises what follows it (`x^2` draws x²) and `_` lowers it.
 */
export type PadPage = 'numbers' | 'functions' | 'letters';

export interface PadKey {
  /** Stable name: the `data-key` of the button. */
  readonly id: string;
  readonly face?: string;
  readonly icon?: IconName;
  readonly name: WorkspaceTextKey;
  readonly nameValues?: Record<string, string>;
  /** What the field is given; absent on a key that changes the page. */
  readonly press?: FieldCommand | (string & {});
  readonly page?: PadPage;
  /** The near relative, on a long press. */
  readonly held?: {
    readonly face: string; readonly press: string; readonly name: WorkspaceTextKey; readonly nameValues?: Record<string, string>;
    /** What stands beside the key's own sign, where that is shorter than the relative's face: only what it adds. */
    readonly mark?: string;
    /** Not drawn in the key's corner: a letter's capital, which every keyboard gives so. */
    readonly plain?: boolean;
  };
  /** Goes on while the key is held: deleting and moving. */
  readonly repeats?: boolean;
  /** How the key is painted: digits are the lightest, what acts is the strongest. */
  readonly tone: 'digit' | 'sign' | 'act' | 'go';
}

const digit = (value: string): PadKey => ({ id: `digit-${value}`, face: value, name: 'keyLetter', nameValues: { letter: value }, press: value, tone: 'digit' });
const letter = (value: string): PadKey => ({
  id: `letter-${value}`, face: value, name: 'keyLetter', nameValues: { letter: value }, press: value, tone: 'digit',
  held: { face: value.toUpperCase(), press: value.toUpperCase(), name: 'keyCapital', nameValues: { letter: value }, plain: true }
});
/** A letter among the signs: x, y, t and n. */
const variable = (value: string): PadKey => ({ id: value, face: value, name: 'keyLetter', nameValues: { letter: value }, press: value, tone: 'sign' });
const sign = (id: string, face: string, name: WorkspaceTextKey, press: string, held?: PadKey['held']): PadKey => ({ id, face, name, press, tone: 'sign', ...(held ? { held } : {}) });
const page = (to: PadPage, face: string, name: WorkspaceTextKey): PadKey => ({ id: `page-${to}`, face, name, page: to, tone: 'act' });

const BACKSPACE: PadKey = { id: 'backspace', icon: 'backspace', name: 'keyBackspace', press: 'Backspace', repeats: true, tone: 'act' };
const LEFT: PadKey = { id: 'left', icon: 'chevron-left', name: 'keyLeft', press: 'ArrowLeft', repeats: true, tone: 'act' };
const RIGHT: PadKey = { id: 'right', icon: 'chevron-right', name: 'keyRight', press: 'ArrowRight', repeats: true, tone: 'act' };
const ENTER: PadKey = { id: 'enter', icon: 'return', name: 'keyEnter', press: 'Enter', tone: 'go' };
const NUMBERS = page('numbers', '123', 'pageNumbers');
const FUNCTIONS = page('functions', 'f(x)', 'pageFunctions');
const LETTERS = page('letters', 'abc', 'pageLetters');

const LESS = sign('less', '<', 'keyLess', '<', { face: '≤', press: '<=', name: 'keyAtMost' });
const GREATER = sign('greater', '>', 'keyGreater', '>', { face: '≥', press: '>=', name: 'keyAtLeast' });
const DERIVATIVE = sign('derivative', 'd/dx', 'keyDerivative', 'derivative');
/** Held, the bound that only an integral takes. */
const INTEGRAL = sign('integral', '∫', 'keyIntegral', 'integral', { face: '∞', press: 'infinity', name: 'keyInfinity' });

/** Each page is rows of keys of one width: the numbers and the functions have eight to a row, the letters ten. */
const PAD: Readonly<Record<PadPage, readonly (readonly PadKey[])[]>> = {
  numbers: [
    [variable('x'), variable('y'), sign('pi', 'π', 'keyPi', 'pi', { face: 'e', press: 'e', name: 'keyE' }),
      digit('7'), digit('8'), digit('9'), sign('divide', '÷', 'keyDivide', '/'), BACKSPACE],
    [sign('square', 'a^2', 'keySquare', '^2'), sign('power', 'a^b', 'keyPower', '^'), sign('sqrt', '√', 'keySqrt', 'sqrt', { face: '^n√', press: 'nthroot', name: 'keyNthroot' }),
      digit('4'), digit('5'), digit('6'), sign('times', '×', 'keyTimes', '*'), LEFT],
    [sign('open', '(', 'keyOpen', '('), sign('close', ')', 'keyClose', ')'), LESS,
      digit('1'), digit('2'), digit('3'), sign('minus', '−', 'keyMinus', '-'), RIGHT],
    [FUNCTIONS, LETTERS, sign('equals', '=', 'keyEquals', '='),
      digit('0'), sign('point', '.', 'keyPoint', '.'), sign('comma', ',', 'keyComma', ','), sign('plus', '+', 'keyPlus', '+'), ENTER]
  ],
  functions: [
    [sign('sin', 'sin', 'keySin', 'sin', { face: 'sin^−1', mark: '^−1', press: 'asin', name: 'keyAsin' }),
      sign('cos', 'cos', 'keyCos', 'cos', { face: 'cos^−1', mark: '^−1', press: 'acos', name: 'keyAcos' }),
      sign('tan', 'tan', 'keyTan', 'tan', { face: 'tan^−1', mark: '^−1', press: 'atan', name: 'keyAtan' }),
      sign('ln', 'ln', 'keyLn', 'ln'), sign('log', 'log', 'keyLog', 'log'),
      sign('exp', 'e^x', 'keyExp', 'exp', { face: '10^x', press: '10^', name: 'keyTenPower' }),
      sign('abs', '|a|', 'keyAbs', 'abs'), BACKSPACE],
    [DERIVATIVE, INTEGRAL, sign('sum', 'Σ', 'keySum', 'sum'),
      sign('factorial', 'n!', 'keyFactorial', '!'), sign('floor', '⌊a⌋', 'keyFloor', 'floor'),
      sign('min', 'min', 'keyMin', 'min'), sign('max', 'max', 'keyMax', 'max'), LEFT],
    [LESS, GREATER, sign('brace', '{', 'keyBrace', '{'), sign('colon', ':', 'keyColon', ':'), sign('theta', 'θ', 'keyTheta', 'theta'),
      sign('prime', 'f′', 'keyPrime', '\''), sign('percent', '%', 'keyPercent', '%'), RIGHT],
    // The standard deviation of a sample, and held, of all there is.
    [NUMBERS, LETTERS, variable('t'), variable('n'), sign('mean', 'mean', 'keyMean', 'mean'), sign('median', 'med', 'keyMedian', 'median'),
      sign('stdev', 'sd', 'keyStdev', 'stdev', { face: 'σ', press: 'stdevp', name: 'keyStdevp' }), ENTER]
  ],
  letters: [
    ['q', 'w', 'e', 'r', 't', 'y', 'u', 'i', 'o', 'p'].map(letter),
    [...['a', 's', 'd', 'f', 'g', 'h', 'j', 'k', 'l'].map(letter), BACKSPACE],
    [...['z', 'x', 'c', 'v', 'b', 'n', 'm'].map(letter), sign('underscore', '_', 'keyUnderscore', '_'), LEFT, RIGHT],
    [NUMBERS, FUNCTIONS, sign('open', '(', 'keyOpen', '('), sign('close', ')', 'keyClose', ')'), sign('equals', '=', 'keyEquals', '='),
      sign('comma', ',', 'keyComma', ','), sign('point', '.', 'keyPoint', '.'), sign('theta', 'θ', 'keyTheta', 'theta'), sign('pi', 'π', 'keyPi', 'pi'), ENTER]
  ]
};

/**
 * One more key in each row where the keys have a desktop's room. Beside the numbers stands what calculus is typed with;
 * beside the functions, what a list is written with, which a phone has among its numbers.
 */
const BESIDE: Readonly<Partial<Record<PadPage, { readonly before: number; readonly keys: readonly PadKey[] }>>> = {
  numbers: { before: 3, keys: [DERIVATIVE, INTEGRAL, GREATER, sign('abs', '|a|', 'keyAbs', 'abs')] },
  functions: { before: 7, keys: [sign('open', '(', 'keyOpen', '('), sign('close', ')', 'keyClose', ')'), sign('comma', ',', 'keyComma', ','), sign('e', 'e', 'keyE', 'e')] }
};
const WIDE = Object.fromEntries(Object.entries(PAD).map(([page, rows]) => {
  const beside = BESIDE[page as PadPage];
  return [page, beside ? rows.map((row, index) => [...row.slice(0, beside.before), beside.keys[index]!, ...row.slice(beside.before)]) : rows];
})) as typeof PAD;

/** The rows of a page; `wide` is the look with a desktop's room, where the numbers and the functions have nine keys to a row. */
export const padOf = (page: PadPage, wide: boolean): readonly (readonly PadKey[])[] => (wide ? WIDE : PAD)[page];

/** How long a key is held before its relative is given, and before a repeating key goes on, in ms. */
export const HOLD_MS = 380;
/** The time between two repeats. */
export const REPEAT_MS = 55;
