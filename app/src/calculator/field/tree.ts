import { BUILTINS, CONSTANTS, ENDLESS, isReservedName } from '../functions';
import { keptValue } from '../kept';
import { isCall, nameLength, NO_NAMES, onlyLetter, type Names } from '../names';

/**
 * What a field holds (#715): a row of atoms. A char is one character as the engine's text has it (`≤` and `≥` stand for
 * `<=` and `>=`); a word is a name that is drawn as a sign or upright (`pi`, `sin`), or the result of another row; a box is a structure with rows of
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
  /** Of an integral or a derivative: its letter, where it was said, as in `dt`. `used` once it stood in the expression. */
  readonly letter?: string;
  readonly used?: boolean;
}

export const char = (c: string): Char => ({ t: 'char', c });
export const word = (name: string): Word => ({ t: 'word', name });
export const box = (t: BoxKind, slots: readonly Row[], more?: Partial<Box>): Box => ({ t, slots, ...more });
export const chars = (text: string): Atom[] => [...text].map(char);
/** The result of another row, with all its digits (`kept.ts`). */
export const isKept = (atom: Atom | undefined): boolean => atom?.t === 'word' && keptValue(atom.name) !== null;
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
/** The names that are drawn as one sign. */
export const SIGN_NAMES: Readonly<Record<string, string>> = { pi: 'π', theta: 'θ', [ENDLESS]: '∞' };
/** Names that are drawn as a word: the functions, π, θ and ∞. The constant e stays a letter. */
export const isWord = (name: string): boolean => SIGN_NAMES[name] !== undefined || (name !== 'e' && (BUILTINS.has(name) || CONSTANTS.has(name)));

/** `sin` with −1 raised is the inverse. */
export const INVERSE: Readonly<Record<string, string>> = { sin: 'asin', cos: 'acos', tan: 'atan', sec: 'asec', csc: 'acsc', cot: 'acot' };

export const RELATION = /^[=<>≤≥]$/;
export const LETTER = /^[A-Za-z]$/;
export const WORDY = /^[A-Za-z0-9_.]$/;
/** Signs that belong to what stands before them. */
export const AFTER = /^[!%']$/;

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
      kind = number ? 'number' : name ? 'name' : atom.c === ' ' ? 'space' : /[!%]/.test(atom.c) ? 'post' : 'operator';
      to = at + (number || name || 1);
    }
    if ((kind === 'name' || kind === 'word') && row[to]?.t === 'sub') { to += 1; kind = 'name'; }
    if (kind === 'name') while (isChar(row[to], /^'$/)) to += 1;
    list.push({ kind, from: at, to });
    at = to;
  }
  return list;
}

/** The name a token stands for, without its subscript and its primes. */
export const nameOf = (row: Row, { from, to }: Token): string =>
  row.slice(from, to).map(atom => (atom.t === 'char' ? atom.c.replace("'", '') : atom.t === 'word' ? atom.name : '')).join('');

/** Where the factor that ends the row begins: after the last operator. `2x` in `1+2x` is one factor. */
export function factorStart(row: Row): number {
  const last = tokens(row).filter(token => token.kind === 'operator').pop();
  return last ? last.to : 0;
}

/** Which slot of an integral or a derivative its letter runs through. */
const CALCULUS: Partial<Record<BoxKind, number>> = { integral: 2, derivative: 0 };

/**
 * The names of values in a row that `names` does not have and nothing in the row binds, as the engine's `freeNames`, and
 * `letter` even if it has a value. The x of `x'(t)` calls a function: it is no letter (#720).
 */
function freeIn(row: Row, names: Names, letter = ''): Set<string> {
  const into = new Set<string>();
  const all = tokens(row, names);
  all.forEach((token, index) => {
    const atom = row[token.from]!;
    if (token.kind === 'name' || (atom.t === 'word' && atom.name === 'theta')) {
      const last = row[token.to - 1]!;
      const name = nameOf(row, token) + (last.t === 'sub' ? `_${nameOf(last.slots[0]!, { kind: 'name', from: 0, to: last.slots[0]!.length })}` : '');
      const next = all[index + 1];
      const calls = next && row[next.from]!.t === 'paren' && isCall(name, names);
      if (!calls && (name === letter || !names.has(name)) && !isReservedName(name.replace(/_.*/, ''))) into.add(name);
    } else if (isBox(atom)) {
      const own = letterOf(atom, names) ?? (atom.t === 'sum' ? letters(atom.slots[0]!) : null);
      const inside = CALCULUS[atom.t] ?? 3;
      atom.slots.forEach((slot, at) => {
        if (atom.t === 'sum' && at === 0) return;
        for (const name of freeIn(slot, names, letter)) if (own === null || at !== inside || name !== own) into.add(name);
      });
    }
  });
  return into;
}
const letters = (row: Row): string => row.map(atom => (atom.t === 'char' ? atom.c : atom.t === 'word' ? atom.name : '')).join('');

/** The letter of an integral or a derivative: the one that was said, else as the engine finds it. '' where it is not clear, null for any other box. */
export function letterOf(atom: Box, names: Names): string | null {
  const slot = CALCULUS[atom.t];
  if (slot === undefined) return null;
  if (atom.letter) return atom.letter;
  const inside = atom.slots[slot]!;
  if (stands(atom, 'x', names)) return 'x';
  const free = freeIn(inside, names);
  free.delete('d');
  return free.size > 1 ? '' : onlyLetter(free) ?? 'x';
}

/** Whether the letter that was said stands in the expression. */
export function stands({ t, slots }: Pick<Box, 't' | 'slots'>, letter: string, names: Names): boolean {
  return freeIn(slots[CALCULUS[t]!]!, names, letter).has(letter);
}

/** The letter as the text has to say it, or '' where the engine finds the same one whatever the other rows define. */
export function saidLetter(atom: Box, names: Names): string {
  const letter = letterOf(atom, names) ?? '';
  if (letter !== 'x') return letter;
  return stands(atom, 'x', names) || !freeIn(atom.slots[CALCULUS[atom.t]!]!, NO_NAMES).size ? '' : atom.letter ? 'x' : '';
}

/** A row whose integrals have lost the letter that was said for them, where a hand has written another in its place. */
export function withLetters(row: Row, names: Names): Row {
  let changed = false;
  const next = row.map(atom => {
    if (!isBox(atom)) return atom;
    const slots = atom.slots.map(slot => withLetters(slot, names));
    let now: Box = slots.some((slot, index) => slot !== atom.slots[index]) ? { ...atom, slots } : atom;
    if (now.letter) {
      const used = stands(now, now.letter, names);
      if (used && !now.used) now = { ...now, used: true };
      else if (!used && now.used) now = { ...now, letter: undefined, used: undefined };
    }
    changed ||= now !== atom;
    return now;
  });
  return changed ? next : row;
}

/** Offsets of atoms and rows in a line of text, by the objects themselves. */
export type Spans = Map<Atom | Row, { readonly start: number; readonly end: number }>;
