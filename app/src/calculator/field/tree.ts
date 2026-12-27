import { BUILTINS, CONSTANTS } from '../functions';
import { nameLength, NO_NAMES, type Names } from '../names';

/**
 * What a field holds (#715): a row of atoms. A char is one character as the engine's text has it (`≤` and `≥` stand for
 * `<=` and `>=`); a word is a name that is drawn as a sign or upright (`pi`, `sin`); a box is a structure with rows of
 * its own. Nothing here is ever changed in place, so an older state stays what it was.
 */
export type Atom = Char | Word | Box;
export type Row = readonly Atom[];
export interface Char { readonly t: 'char'; readonly c: string }
export interface Word { readonly t: 'word'; readonly name: string }

/**
 * The rows of a box, in the order the caret goes through them:
 *
 *   frac        top, bottom              pow, sub               the raised or lowered row
 *   sqrt        what is under it         root                   which root, what is under it
 *   paren, abs, floor   what is inside   integral               lower bound, upper bound, integrand
 *   derivative  function, place          sum                    index, first, last, term
 *   cases       value, condition, value, condition, ...
 */
export type BoxKind = 'frac' | 'pow' | 'sub' | 'sqrt' | 'root' | 'paren' | 'abs' | 'floor' | 'integral' | 'derivative' | 'sum' | 'cases';
export interface Box {
  readonly t: BoxKind;
  readonly slots: readonly Row[];
  /** Of a `paren`: its `)` was not typed yet. Drawn lighter. */
  readonly soft?: boolean;
  /**
   * How a `paren` came: `auto` with the name of a function, `text` right after a structure opened, by a hand that writes
   * `sqrt(x)` or `x^(1/3)`. Closing the latter leaves the structure and the parentheses go.
   */
  readonly how?: 'auto' | 'text';
  /** Of a structure filled in the engine's order, with commas: `)` leaves it. */
  readonly held?: boolean;
}

export const char = (c: string): Char => ({ t: 'char', c });
export const word = (name: string): Word => ({ t: 'word', name });
export const box = (t: BoxKind, slots: readonly Row[], more?: Partial<Box>): Box => ({ t, slots, ...more });
export const chars = (text: string): Atom[] => [...text].map(char);
export const isBox = (atom: Atom | undefined): atom is Box => !!atom && atom.t !== 'char' && atom.t !== 'word';
export const isChar = (atom: Atom | undefined, pattern: RegExp): atom is Char => atom?.t === 'char' && pattern.test(atom.c);
export const isEmpty = (atom: Box): boolean => atom.slots.every(slot => slot.length === 0);

/** The functions drawn as a structure: its kind, and for each argument of the call the slot it stands in. */
export const STRUCTURES: Readonly<Record<string, { readonly kind: BoxKind; readonly order: readonly number[] }>> = {
  sqrt: { kind: 'sqrt', order: [0] },
  nthroot: { kind: 'root', order: [1, 0] },
  abs: { kind: 'abs', order: [0] },
  floor: { kind: 'floor', order: [0] },
  integral: { kind: 'integral', order: [2, 0, 1] },
  derivative: { kind: 'derivative', order: [0, 1] },
  sum: { kind: 'sum', order: [3, 0, 1, 2] }
};
const BY_KIND = new Map(Object.entries(STRUCTURES).map(([name, { kind, order }]) => [kind, { name, order }]));
/** The call a box is written as, or undefined. */
export const callOf = (kind: BoxKind) => BY_KIND.get(kind);

export const isFunction = (name: string): boolean => BUILTINS.has(name);
/** Names that are drawn as a word: the functions, π and θ. The constant e stays a letter. */
export const isWord = (name: string): boolean => name === 'theta' || (name !== 'e' && (BUILTINS.has(name) || CONSTANTS.has(name)));

/** `sin` with −1 raised is the inverse. */
export const INVERSE: Readonly<Record<string, string>> = { sin: 'asin', cos: 'acos', tan: 'atan' };

export const RELATION = /^[=<>≤≥]$/;
export const LETTER = /^[A-Za-z]$/;
export const WORDY = /^[A-Za-z0-9_.]$/;

/** One token of a row: atoms `from` to `to`, read as the engine reads its text. */
export interface Token {
  readonly kind: 'number' | 'name' | 'word' | 'operator' | 'post' | 'space' | 'box';
  readonly from: number;
  readonly to: number;
}

const NUMBER = /(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?/y;
const NAME = /[A-Za-z_][A-Za-z0-9_]*/y;

/** The tokens of a row, with letters that are no name one by one. A subscript belongs to the name before it. */
export function tokens(row: Row, names: Names = NO_NAMES): Token[] {
  const text = row.map(atom => (atom.t === 'char' && atom.c.length === 1 ? atom.c : '\0')).join('');
  const list: Token[] = [];
  for (let at = 0; at < row.length;) {
    const atom = row[at]!;
    let to = at + 1;
    let kind: Token['kind'];
    if (atom.t === 'word') kind = 'word';
    else if (atom.t !== 'char') kind = 'box';
    else {
      const matched = (pattern: RegExp) => { pattern.lastIndex = at; return pattern.exec(text)?.[0] ?? ''; };
      const number = matched(NUMBER).length;
      const run = matched(NAME);
      const name = run && nameLength(run, names);
      kind = number ? 'number' : name ? 'name' : atom.c === ' ' ? 'space' : atom.c === '!' ? 'post' : 'operator';
      to = at + (number || name || 1);
    }
    if ((kind === 'name' || kind === 'word') && row[to]?.t === 'sub') { to += 1; kind = 'name'; }
    list.push({ kind, from: at, to });
    at = to;
  }
  return list;
}

/** The name a token stands for, without its subscript. */
export const nameOf = (row: Row, { from, to }: Token): string =>
  row.slice(from, to).map(atom => (atom.t === 'char' ? atom.c : atom.t === 'word' ? atom.name : '')).join('');

/** Where the factor that ends the row begins: after the last operator. `2x` in `1+2x` is one factor. */
export function factorStart(row: Row): number {
  const last = tokens(row).filter(token => token.kind === 'operator').pop();
  return last ? last.to : 0;
}

/** Offsets of atoms and rows in a line of text, by the objects themselves. */
export type Spans = Map<Atom | Row, { readonly start: number; readonly end: number }>;
