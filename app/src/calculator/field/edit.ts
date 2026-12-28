import { ENDLESS } from '../functions';
import { keptText, keptValue, plainDigits } from '../kept';
import { NO_NAMES, type Names } from '../names';
import { withoutThousands } from '../parser';
import { print } from './print';
import { read } from './read';
import {
  AFTER, box, callOf, char, chars, factorStart, isBox, isChar, isEmpty, isFunction, isKept, isWord, LETTER, nameOf, RELATION, STRUCTURES, tokens, word, WORDY,
  type Atom, type Box, type BoxKind, type Row
} from './tree';

/**
 * What a hand does to a field (#715), as pure steps from one state to the next. A place is a gap of a row: `path` goes
 * down through the boxes, `at` counts the atoms before the gap.
 */
export interface Step { readonly at: number; readonly slot: number }
export interface Place { readonly path: readonly Step[]; readonly at: number }
export interface State {
  readonly row: Row;
  readonly head: Place;
  /** The other end of the selection; the same as `head` for a caret. */
  readonly anchor: Place;
  /** What Backspace goes back to, right after a key that did more than add its own sign. */
  readonly back?: State;
  /** A structure just opened here, or a `(` typed inside one was just closed. Gone with the next key. */
  readonly just?: 'opened' | 'closed';
}

const START: Place = { path: [], at: 0 };
export const caretAt = (row: Row, head: Place, more?: Pick<State, 'back' | 'just'>): State => ({ row, head, anchor: head, ...more });
export const endOf = (row: Row): Place => ({ path: [], at: row.length });
export const startOf = (): Place => START;

export function rowAt(row: Row, path: readonly Step[]): Row {
  return path.reduce<Row>((inside, step) => (inside[step.at] as Box).slots[step.slot]!, row);
}
const boxAt = (row: Row, path: readonly Step[]): Box => rowAt(row, path.slice(0, -1))[path[path.length - 1]!.at] as Box;

/** The tree with the row at `path` replaced. */
function withRow(row: Row, path: readonly Step[], next: Row): Row {
  const [step, ...rest] = path;
  if (!step) return next;
  const inside = row[step.at] as Box;
  const slots = inside.slots.map((slot, index) => (index === step.slot ? withRow(slot, rest, next) : slot));
  return splice(row, step.at, 1, { ...inside, slots });
}
const splice = (row: Row, at: number, remove: number, ...atoms: readonly Atom[]): Row => [...row.slice(0, at), ...atoms, ...row.slice(at + remove)];

const samePlace = (a: Place, b: Place): boolean =>
  a.at === b.at && a.path.length === b.path.length && a.path.every((step, index) => step.at === b.path[index]!.at && step.slot === b.path[index]!.slot);
export const isCaret = (state: State): boolean => samePlace(state.head, state.anchor);

/** The selection as whole atoms of one row: the innermost row that holds both ends. */
export function rangeOf({ head, anchor }: State): { readonly path: readonly Step[]; readonly from: number; readonly to: number } {
  let depth = 0;
  while (depth < head.path.length && depth < anchor.path.length
    && head.path[depth]!.at === anchor.path[depth]!.at && head.path[depth]!.slot === anchor.path[depth]!.slot) depth += 1;
  const side = (place: Place): readonly [number, number] => (place.path.length > depth ? [place.path[depth]!.at, place.path[depth]!.at + 1] : [place.at, place.at]);
  const [a, b] = [side(head), side(anchor)];
  return { path: head.path.slice(0, depth), from: Math.min(a[0], b[0]), to: Math.max(a[1], b[1]) };
}

// Small steps on a caret -------------------------------------------------------------------------------------------------

interface Caret { readonly row: Row; readonly place: Place }
const caretOf = ({ row, head }: State): Caret => ({ row, place: head });
const stateOf = ({ row, place }: Caret, more?: Pick<State, 'back' | 'just'>): State => caretAt(row, place, more);
const here = ({ row, place }: Caret): Row => rowAt(row, place.path);
const go = (caret: Caret, place: Place): Caret => ({ row: caret.row, place });
const parent = (place: Place, after: boolean): Place => {
  const step = place.path[place.path.length - 1]!;
  return { path: place.path.slice(0, -1), at: step.at + (after ? 1 : 0) };
};
const into = (place: Place, at: number, slot: number, inside: number): Place => ({ path: [...place.path, { at, slot }], at: inside });

/** Replaces `remove` atoms before the caret by `atoms` and stands after them. */
function put(caret: Caret, atoms: readonly Atom[], remove = 0): Caret {
  const { place } = caret;
  const from = place.at - remove;
  return { row: withRow(caret.row, place.path, splice(here(caret), from, remove, ...atoms)), place: { path: place.path, at: from + atoms.length } };
}
/** Puts a box in place of the `remove` atoms before the caret and stands in one of its rows. */
function open(caret: Caret, atom: Box, slot: number, remove = 0): Caret {
  const next = put(caret, [atom], remove);
  return go(next, into({ path: next.place.path, at: 0 }, next.place.at - 1, slot, atom.slots[slot]!.length));
}
/** Changes the box the caret is in. */
function changeBox(caret: Caret, change: (atom: Box) => Box): Caret {
  const { path } = caret.place;
  const outer = path.slice(0, -1);
  const row = rowAt(caret.row, outer);
  const { at } = path[path.length - 1]!;
  return { row: withRow(caret.row, outer, splice(row, at, 1, change(row[at] as Box))), place: caret.place };
}
/** Replaces the box the caret is in by atoms, and stands `inside` atoms into them. */
function dissolve(caret: Caret, atoms: readonly Atom[], inside: number, before = 0): Caret {
  const outer = parent(caret.place, false);
  return {
    row: withRow(caret.row, outer.path, splice(rowAt(caret.row, outer.path), outer.at - before, 1 + before, ...atoms)),
    place: { path: outer.path, at: outer.at - before + inside }
  };
}
const around = (caret: Caret): { readonly atom: Box; readonly slot: number } | null =>
  caret.place.path.length ? { atom: boxAt(caret.row, caret.place.path), slot: caret.place.path[caret.place.path.length - 1]!.slot } : null;
/** Into another row of the box the caret is in. */
function toSlot(caret: Caret, slot: number, end = true): Caret {
  const { path } = caret.place;
  const step = path[path.length - 1]!;
  return go(caret, { path: [...path.slice(0, -1), { at: step.at, slot }], at: end ? boxAt(caret.row, path).slots[slot]!.length : 0 });
}
const atEnd = (caret: Caret): boolean => caret.place.at === here(caret).length;
const before = (caret: Caret): Atom | undefined => here(caret)[caret.place.at - 1];
const after = (caret: Caret): Atom | undefined => here(caret)[caret.place.at];

const isOperator = (atom: Atom | undefined): boolean => atom?.t === 'char' && !WORDY.test(atom.c) && !AFTER.test(atom.c) && atom.c !== ' ' && atom.c !== '_';

/** Leaves the rows for which `leaves` holds, while the caret stands at their end and something is in them. */
function climb(caret: Caret, leaves: (atom: Box, slot: number) => boolean): Caret {
  let now = caret;
  for (let inside = around(now); inside && here(now).length && atEnd(now) && !isOperator(before(now)) && leaves(inside.atom, inside.slot); inside = around(now))
    now = leave(now);
  return now;
}
/** Out of the box after the caret's row. A group that is left is closed. */
function leave(caret: Caret): Caret {
  const closed = around(caret)!.atom.soft ? changeBox(caret, atom => ({ ...atom, soft: false })) : caret;
  return go(closed, parent(caret.place, true));
}
const script = (atom: Box): boolean => atom.t === 'pow' || atom.t === 'sub';

// Typing -----------------------------------------------------------------------------------------------------------------

/** Other ways to write what a key types. */
const SAME: Readonly<Record<string, string>> = {
  '×': '*', '·': '*', '⋅': '*', '∙': '*', '÷': '/', '∕': '/', '−': '-', '–': '-', '—': '-', '‐': '-', '‑': '-', '‒': '-', '―': '-', '﹣': '-', '－': '-', '’': "'", '′': "'", '‘': "'", '％': '%', '≦': '≤', '≧': '≥', '[': '(', ']': ')'
};
const NAMED: Readonly<Record<string, string>> = { 'π': 'pi', 'θ': 'theta', 'ϑ': 'theta', '∞': ENDLESS, '√': 'sqrt', '∛': 'cbrt', '∫': 'integral', '∑': 'sum', 'Σ': 'sum' };
const RAISED: Readonly<Record<string, string>> = { '⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4', '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9' };

/** The names that turn when their last letter is typed: the engine's, and a few a hand writes for them. */
const ALIASES: Readonly<Record<string, string>> = { arcsin: 'asin', arccos: 'acos', arctan: 'atan', arcsec: 'asec', arccsc: 'acsc', arccot: 'acot', inf: ENDLESS, cbrt: 'nthroot' };
const turns = (name: string): boolean => isWord(name) || ALIASES[name] !== undefined;

/** The rows of a new box; a cube root has its 3. */
const newBox = (name: string): { readonly atom: Box; readonly slot: number } => {
  const { kind } = STRUCTURES[ALIASES[name] ?? name]!;
  const count: Partial<Record<BoxKind, number>> = { root: 2, derivative: 2, integral: 3, sum: 4 };
  const slots: Row[] = Array.from({ length: count[kind] ?? 1 }, () => []);
  if (name === 'cbrt') return { atom: box(kind, [chars('3'), []]), slot: 1 };
  return { atom: box(kind, slots), slot: 0 };
};

/** A name in place of its `remove` letters: a sign, a function with its parentheses, or a structure. */
function turn(caret: Caret, name: string, remove: number): { readonly caret: Caret; readonly just?: 'opened' } {
  const engine = ALIASES[name] ?? name;
  const next = after(caret);
  if (STRUCTURES[engine]) {
    const { atom, slot } = newBox(name);
    if (next?.t === 'paren' && atom.slots.length === 1) {
      // `sqrt` written before parentheses that are already there takes what is in them.
      const without = { row: withRow(caret.row, caret.place.path, splice(here(caret), caret.place.at, 1)), place: caret.place };
      const opened = open(without, { ...atom, slots: [next.slots[0]!] }, 0, remove);
      return { caret: go(opened, { ...opened.place, at: 0 }), just: 'opened' };
    }
    return { caret: open(caret, atom, slot, remove), just: 'opened' };
  }
  const placed = put(caret, [word(engine)], remove);
  if (!isFunction(engine)) return { caret: placed };
  if (next?.t === 'paren') return { caret: go(placed, into({ path: placed.place.path, at: 0 }, placed.place.at, 0, 0)), just: 'opened' };
  return { caret: open(placed, box('paren', [[]], { how: 'auto' }), 0), just: 'opened' };
}

/** In `sin(|)` just typed: back to `sin|`, for what stands between a function and its argument. */
function beforeAuto(caret: Caret): Caret {
  const inside = around(caret);
  return inside?.atom.t === 'paren' && inside.atom.how === 'auto' && !here(caret).length ? dissolve(caret, [], 0) : caret;
}

/** The next slot in the order of the engine's arguments. */
function nextArgument(caret: Caret): Caret | null {
  const inside = around(caret);
  const order = inside && callOf(inside.atom.t)?.order;
  if (!inside || !order || order.length < 2) return null;
  const to = order[order.indexOf(inside.slot) + 1];
  if (to === undefined) return null;
  return toSlot(changeBox(caret, atom => ({ ...atom, held: true })), to);
}

/** `)`: closes the nearest open group at the caret. What stood after the caret in the group goes behind it. */
function close(caret: Caret): { readonly caret: Caret; readonly just?: 'closed' } {
  const { path } = caret.place;
  let depth = path.length - 1;
  let inside: Box | undefined;
  for (; depth >= 0; depth -= 1) {
    inside = boxAt(caret.row, path.slice(0, depth + 1));
    if (inside.t === 'paren' || inside.held || inside.t === 'cases') break;
  }
  if (!inside || depth < 0 || inside.t === 'cases') return { caret: closeNothing(caret, depth) };
  const now = go(caret, depth === path.length - 1 ? caret.place : { path: path.slice(0, depth + 1), at: path[depth + 1]!.at + 1 });
  if (inside.t !== 'paren') return { caret: leave(now) };
  const body = here(now).slice(0, now.place.at);
  const rest = here(now).slice(now.place.at);
  const flat = dissolve(now, body, body.length);
  const outer = around(flat);
  if (inside.how === 'text' && outer && !rest.length && here(flat).length === body.length) {
    // `sqrt(x)`, `x^(1/3)`: the parentheses said where the structure ends.
    if (script(outer.atom) || outer.atom.slots.length === 1 || outer.atom.held || (outer.atom.t === 'derivative' && outer.slot === 0) || (outer.atom.t === 'root' && outer.slot === 1)) return { caret: leave(flat) };
    return { caret: dissolve(now, [box('paren', [body])], 1), just: outer.atom.t === 'frac' && outer.slot === 1 ? 'closed' : undefined };
  }
  return { caret: dissolve(now, [box('paren', [body]), ...rest], 1) };
}

/** `)` with no group to close: out of a root or bars, after a group that closed itself, or around what stands before. */
function closeNothing(caret: Caret, floor: number): Caret {
  const single = climb(caret, atom => atom.t === 'sqrt' || atom.t === 'root' || atom.t === 'abs' || atom.t === 'floor');
  if (single.place.path.length < caret.place.path.length) return single;
  const { path } = caret.place;
  const now = path.length > floor + 1 ? go(caret, { path: path.slice(0, floor + 1), at: path[floor + 1]!.at + 1 }) : caret;
  const previous = before(now);
  if (previous?.t === 'paren' && previous.soft) return put(now, [{ ...previous, soft: false }], 1);
  const row = here(now).slice(0, now.place.at);
  const from = row.reduce((start, atom, index) => (isChar(atom, RELATION) || isChar(atom, /[,:]/) ? index + 1 : start), 0);
  return row.length > from ? put(now, [box('paren', [row.slice(from)])], row.length - from) : put(now, [char(')')]);
}

/** An operator, a relation or a mark: out of what it cannot stand in, then in its place. */
function sign(caret: Caret, c: string, just: State['just']): Caret {
  let now = caret;
  const inside = around(now);
  if (just === 'closed' && inside) {
    // `1/(x+1)` and an operator: the parentheses were only there to say what the bottom is.
    const body = (here(now)[0] as Box).slots[0]!;
    now = { row: withRow(now.row, now.place.path, body), place: parent(now.place, true) };
  }
  now = climb(now, script);
  if (RELATION.test(c) || c === ':') {
    const index = around(now);
    if (c === '=' && index?.atom.t === 'sum' && index.slot === 0) return toSlot(now, 1);
    now = climb(now, atom => atom.t !== 'cases');
  }
  const previous = before(now);
  if (c === '=' && isChar(previous, /^[<>]$/)) return put(now, [char(previous.c === '<' ? '≤' : '≥')], 1);
  return put(now, [char(c)], isChar(previous, /^ $/) ? 1 : 0);
}

function comma(caret: Caret): Caret {
  // Out of a power, a fraction or a root first: none of them holds a comma.
  let now = climb(caret, atom => atom.t !== 'paren' && atom.t !== 'cases' && !((callOf(atom.t)?.order.length ?? 0) > 1));
  const inside = around(now);
  if (inside?.atom.t === 'paren' && inside.atom.how === 'text' && atEnd(now) && rowAt(now.row, now.place.path.slice(0, -1)).length === 1) {
    // `integral(x^2,`: the parentheses were those of the call.
    const row = here(now);
    const next = nextArgument(dissolve(now, row, row.length));
    if (next) return next;
  }
  const next = atEnd(now) ? nextArgument(now) : null;
  if (next) return next;
  now = climb(now, atom => atom.t !== 'paren' && atom.t !== 'cases');
  const outer = around(now);
  if (outer?.atom.t === 'cases' && atEnd(now)) {
    const at = outer.slot - (outer.slot % 2);
    // From a value to its condition, if it has none yet, and else on to the next line.
    if (outer.slot === at && !outer.atom.slots[at + 1]!.length && here(now).length) return toSlot(now, at + 1);
    return toSlot(changeBox(now, atom => ({ ...atom, slots: [...atom.slots.slice(0, at + 2), [], [], ...atom.slots.slice(at + 2)] })), at + 2);
  }
  return put(now, [char(',')], isChar(before(now), /^ $/) ? 1 : 0);
}

/** `:` between a condition and its value: `x < 0 :` typed where the value stands is the condition. */
function colon(caret: Caret, just: State['just']): Caret {
  const now = climb(caret, atom => atom.t !== 'cases');
  const inside = around(now);
  if (inside?.atom.t !== 'cases') return sign(now, ':', just);
  const at = inside.slot - (inside.slot % 2);
  const swap = inside.slot === at && !inside.atom.slots[at + 1]!.length;
  return toSlot(swap ? changeBox(now, atom => ({ ...atom, slots: atom.slots.map((slot, index) => (index === at ? [] : index === at + 1 ? atom.slots[at]! : slot)) })) : now, at);
}

/** `/`: a fraction with the factor before the caret on top. */
function divide(caret: Caret, just: State['just']): Caret {
  const inside = around(caret);
  if (just === 'closed' && inside) {
    const body = (here(caret)[0] as Box).slots[0]!;
    return divide({ row: withRow(caret.row, caret.place.path, body), place: parent(caret.place, true) }, undefined);
  }
  const now = climb(caret, script);
  const row = here(now).slice(0, now.place.at);
  while (isChar(row[row.length - 1], /^ $/)) (row as Atom[]).pop();
  const from = factorStart(row);
  const top = row.slice(from);
  const only = top.length === 1 && top[0]!.t === 'paren' ? (top[0] as Box).slots[0]! : top;
  return open(now, box('frac', [only, []]), only.length ? 1 : 0, now.place.at - from);
}

function raise(caret: Caret): Caret {
  const now = beforeAuto(caret);
  const previous = before(now);
  const next = after(now);
  if (previous?.t === 'pow') return go(now, into(now.place, now.place.at - 1, 0, previous.slots[0]!.length));
  if (next?.t === 'pow') return go(now, into(now.place, now.place.at, 0, 0));
  return open(now, box('pow', [[]]), 0, isChar(previous, /^ $/) ? 1 : 0);
}

function lower(caret: Caret): Caret {
  const now = beforeAuto(caret);
  const previous = before(now);
  if (previous?.t === 'sub') return go(now, into(now.place, now.place.at - 1, 0, previous.slots[0]!.length));
  const names = previous?.t === 'word' || (previous?.t === 'char' && tokens(here(now).slice(0, now.place.at)).pop()?.kind === 'name');
  return names ? open(now, box('sub', [[]]), 0) : put(now, [char('_')]);
}

const isEndlessSign = (atom: Atom | undefined): boolean => atom?.t === 'word' && atom.name === ENDLESS;

/** The atoms just before the caret as text; a word or a box is a blank. */
const textBefore = (caret: Caret): string => here(caret).slice(0, caret.place.at).map(atom => (atom.t === 'char' ? atom.c : '\0')).join('');

/** What was typed so far, as the next sign shows it was meant: `int0` is an integral, `sin²x` has an argument, `1,000/` is a number. */
function meant(state: State, c: string): State | null {
  const caret = caretOf(state);
  const text = textBefore(caret);
  const begins = /^[A-Za-z0-9.|√∛∫∑Σπθ]$/.test(c);
  if (/(?:^|[^A-Za-z])int$/.test(text) && c !== 'e' && (begins || /^[(_ -]$/.test(c))) {
    const turned = turn(caret, 'integral', 3);
    return stateOf(turned.caret, { back: stateOf(caretOf(state)), just: turned.just });
  }
  const inside = around(caret);
  const row = here(caret);
  const [on, last] = [row[caret.place.at - 2], before(caret)];
  if (begins && on?.t === 'word' && ((last?.t === 'pow' && isFunction(on.name)) || (last?.t === 'sub' && on.name === 'log')) && after(caret)?.t !== 'paren') {
    const opened = open(caret, box('paren', [[]], { how: 'auto' }), 0);
    return stateOf(opened);
  }
  const number = /^[0-9.,]$/.test(c) || inside?.atom.t === 'paren' || inside?.atom.t === 'cases' ? null : /(?:^|[^A-Za-z0-9_.,])(\d{1,3}(?:,\d{3})+(?:\.\d*)?)$/.exec(text)?.[1];
  if (number) {
    const plain = put(caret, chars(number.replace(/,/g, '')), number.length);
    return stateOf(plain);
  }
  return null;
}

/**
 * The two signs of `dt`, or of the bottom of `d/dt`, once the letter is there (#720): they say what an integral is over, and end
 * it; or they make the fraction a derivative. A `d` that a row gives a value is a factor like any other.
 */
function differential(typed: Caret, names: Names): { readonly caret: Caret; readonly just?: 'opened' } | null {
  if (names.has('d') || !atEnd(typed) || !typed.place.path.length) return null;
  const row = here(typed);
  const list = tokens(row, names).filter(({ kind }) => kind !== 'space');
  const [d, letter] = list.slice(-2);
  if (!d || !letter || d.kind !== 'name' || nameOf(row, d) !== 'd' || d.to - d.from !== 1) return null;
  const name = nameOf(row, letter);
  if (name !== 'theta' && (letter.kind !== 'name' || !LETTER.test(name) || name === 'd' || name === 'e')) return null;
  const inside = around(typed)!;
  if (inside.atom.t === 'frac' && inside.slot === 1 && list.length === 2) {
    const top = inside.atom.slots[0]!;
    if (!isChar(top[top.length - 1], /^d$/) || tokens(top, names).pop()!.from !== top.length - 1) return null;
    const next = dissolve(typed, [...top.slice(0, -1), box('derivative', [[], []], { letter: name })], top.length);
    return { caret: go(next, into({ path: next.place.path, at: 0 }, next.place.at - 1, 0, 0)), just: 'opened' };
  }
  const from = isChar(row[d.from - 1], /^ $/) ? d.from - 1 : d.from;
  if (!from) return null;
  let now = put(typed, [], row.length - from);
  for (let outer = around(now); outer; outer = around(now)) {
    if (!atEnd(now)) return null;
    if (outer.atom.t === 'integral' && outer.slot === 2) return { caret: leave(changeBox(now, atom => ({ ...atom, letter: name, used: undefined }))) };
    now = leave(now);
  }
  return null;
}

/** One sign typed at a caret. */
function typeSign(given: State, c: string, names: Names): State {
  const state = meant(given, c) ?? given;
  if (state !== given && c === '_' && state.just) return state;
  const next = typeOne(state, c, names);
  return state !== given && next.back ? { ...next, back: bareState(given) } : next;
}

/** The rest of `dtheta`, or of `d/dtheta`: its `dt` was a differential already. */
function theta(caret: Caret): { readonly caret: Caret; readonly just?: 'opened' } | null {
  if (!/(?:^|\0)het$/.test(textBefore(caret))) return null;
  const cut = put(caret, [], 3);
  const [last, inside] = [before(cut), around(cut)];
  if (last?.t === 'integral' && last.letter === 't') return { caret: put(cut, [{ ...last, letter: 'theta' }], 1) };
  if (last || inside?.atom.t !== 'derivative' || inside.slot !== 0 || inside.atom.letter !== 't') return null;
  return { caret: changeBox(cut, atom => ({ ...atom, letter: 'theta' })), just: 'opened' };
}

function typeOne(state: State, c: string, names: Names): State {
  const { just } = state;
  const caret = caretOf(state);
  const bare = stateOf(caretOf(state));
  const done = stateOf;
  const inside = around(caret);

  if (NAMED[c]) {
    const turned = turn(caret, NAMED[c], 0);
    const over = differential(turned.caret, names);
    return done((over ?? turned).caret, { back: bare, just: (over ?? turned).just });
  }
  if (RAISED[c]) {
    const raised = put(raise(caret), [char(RAISED[c])]);
    return done(isChar(after(raised), WORDY) ? raised : go(raised, parent(raised.place, true)));
  }
  // A digit after the result of another row does not lengthen it.
  if (/^[0-9.]$/.test(c)) return done(put(caret, isKept(before(caret)) ? [char('*'), char(c)] : [char(c)]), isKept(before(caret)) ? { back: bare } : undefined);
  if (LETTER.test(c)) {
    const typed = put(caret, [char(c)]);
    if (inside?.atom.t === 'sub') return done(typed);
    const said = c === 'a' ? theta(caret) : differential(typed, names);
    if (said) return done(said.caret, { back: done(typed), just: said.just });
    const run = /[A-Za-z]*$/.exec(here(typed).slice(0, typed.place.at).map(atom => (atom.t === 'char' ? atom.c : ' ')).join(''))![0];
    // The rest of `infinity`: its `inf` is the sign already.
    if (run === 'inity' && isEndlessSign(here(typed)[typed.place.at - 6])) return done(put(typed, [], 5), { back: done(typed) });
    for (let from = 0; from < run.length; from += 1) {
      const name = run.slice(from);
      if (!turns(name)) continue;
      const turned = turn(typed, name, name.length);
      const over = differential(turned.caret, names);
      return done((over ?? turned).caret, { back: done(typed), just: (over ?? turned).just });
    }
    return done(typed);
  }
  switch (c) {
    case ' ': {
      if (!here(caret).length || isChar(before(caret), /^ $/)) return bare;
      const out = climb(caret, (atom, slot) => script(atom) || (atom.t === 'frac' && slot === 1) || atom.t === 'sqrt' || atom.t === 'root' || (atom.t === 'paren' && atom.how === 'auto'));
      if (out.place.path.length < caret.place.path.length) return done(out);
      const previous = before(caret);
      return (previous?.t === 'char' && WORDY.test(previous.c)) || previous?.t === 'word' ? done(put(caret, [char(' ')])) : bare;
    }
    case '^': return done(raise(climb(caret, atom => atom.t === 'sub')), { back: bare, just: 'opened' });
    case '_': return done(lower(caret), { back: bare });
    case '/': return done(divide(caret, just), { back: bare, just: 'opened' });
    case '(': {
      const base = tenth(caret);
      if (base) return done(base, { back: bare });
      if (just === 'opened' && inside?.atom.t === 'paren') {
        // The parentheses of `sin(` are there already.
        return done(changeBox(caret, atom => ({ ...atom, how: undefined, soft: true })), { back: bare });
      }
      const order = just === 'opened' && inside ? callOf(inside.atom.t)?.order : undefined;
      const start = order && order.length > 1 && !(inside!.atom.t === 'root' && inside!.slot === 1)
        ? toSlot(caret, order[0]!) : caret;
      const from = calls(start) ? leave(start) : start;
      const row = here(from);
      const next = after(from);
      // Before an operand the group takes what follows, until `)` says where it ends.
      const takes = next !== undefined && !isOperator(next) && next.t !== 'pow' && next.t !== 'sub' && !isChar(next, /^[ !]$/);
      const body = takes ? row.slice(from.place.at) : [];
      const group = box('paren', [body], { soft: true, how: just === 'opened' ? 'text' : undefined });
      const cut = takes ? { row: withRow(from.row, from.place.path, row.slice(0, from.place.at)), place: from.place } : from;
      const opened = open(cut, group, 0);
      return done(go(opened, { ...opened.place, at: 0 }), { back: bare });
    }
    case ')': {
      const closed = close(caret);
      return done(closed.caret, { back: { ...bare, just }, just: closed.just });
    }
    case '|': {
      if (inside?.atom.t === 'abs' && here(caret).length && atEnd(caret)) return done(go(caret, parent(caret.place, true)), { back: bare });
      return done(open(caret, box('abs', [[]]), 0), { back: bare });
    }
    case '{': return done(open(caret, box('cases', [[], []]), 0), { back: bare });
    case '}': {
      const out = climb(caret, atom => atom.t !== 'cases');
      return around(out)?.atom.t === 'cases' ? done(go(out, parent(out.place, true)), { back: bare }) : done(put(caret, [char(c)]));
    }
    case ',': return done(comma(caret), { back: bare });
    case ':': return done(colon(caret, just), { back: bare });
    case '*':
      if (isChar(before(caret), /^\*$/)) return done(raise(put(caret, [], 1)), { back: bare, just: 'opened' });
      return done(sign(caret, c, just), { back: bare });
    case '!': case '%': case "'": return done(put(caret, [char(c)]));
    default:
      return done(isOperator(char(c)) && /^[-+=<>≤≥]$/.test(c) ? sign(caret, c, just) : put(caret, [char(c)]), { back: bare });
  }
}

/** After `sin²` or `log₂` a `(` opens the argument, not a product in the script. */
function calls(caret: Caret): boolean {
  const inside = around(caret);
  if (!inside || !script(inside.atom) || !here(caret).length || !atEnd(caret)) return false;
  const outer = parent(caret.place, false);
  return inside.atom.t === 'sub' || rowAt(caret.row, outer.path)[outer.at - 1]?.t === 'word';
}

/** `log10(`: the 10 that went into the parentheses of `log` was its base. */
function tenth(caret: Caret): Caret | null {
  const inside = around(caret);
  if (inside?.atom.t !== 'paren' || inside.atom.how !== 'auto' || !atEnd(caret) || textBefore(caret) !== '10') return null;
  const outer = parent(caret.place, false);
  const on = rowAt(caret.row, outer.path)[outer.at - 1];
  return on?.t === 'word' && on.name === 'log' ? open(dissolve(caret, [box('sub', [here(caret)])], 1), box('paren', [[]], { soft: true }), 0) : null;
}

/** Typing over a selection: some signs take it in, everything else replaces it. */
function typeOver(state: State, c: string, names: Names): State {
  const { path, from, to } = rangeOf(state);
  const taken = rowAt(state.row, path).slice(from, to);
  const cut: Caret = { row: withRow(state.row, path, splice(rowAt(state.row, path), from, to - from)), place: { path, at: from } };
  const back = bareState(state);
  const done = (next: Caret, just?: 'opened') => stateOf(next, { back, just });
  const key = SAME[c] ?? c;
  if (key === '(' || key === ')') return done(put(cut, [box('paren', [taken])]));
  if (key === '|') return done(put(cut, [box('abs', [taken])]));
  const single = taken.length === 1 && taken[0]!.t !== 'frac' ? taken : [box('paren', [taken])];
  if (key === '^') return done(raise(put(cut, taken.every(atom => isChar(atom, /[0-9.]/)) ? taken : single)), 'opened');
  if (key === '/') return done(open(cut, box('frac', [taken.length === 1 && taken[0]!.t === 'paren' ? taken[0]!.slots[0]! : taken, []]), 1), 'opened');
  const next = key === ' ' ? stateOf(cut) : typeSign(stateOf(cut), key, names);
  return key === ' ' ? { ...next, back } : next;
}

/** One character typed on a keyboard. */
export function typeChar(state: State, c: string, names: Names = NO_NAMES): State {
  const key = SAME[c] ?? c;
  return isCaret(state) ? typeSign(state, key, names) : typeOver(state, key, names);
}

/** A whole name put in by one key, around the selection if there is one. */
function putName(given: State, name: string, names: Names): State {
  if (isCaret(given)) {
    const state = meant(given, 'x') ?? given;
    const placed = turn(caretOf(state), name, 0);
    const turned = differential(placed.caret, names) ?? placed;
    return stateOf(turned.caret, { back: stateOf(caretOf(given)), just: turned.just });
  }
  const state = given;
  const { path, from, to } = rangeOf(state);
  const row = rowAt(state.row, path);
  const cut: Caret = { row: withRow(state.row, path, splice(row, from, to - from)), place: { path, at: from } };
  const { caret, just } = turn(cut, name, 0);
  const back = bareState(state);
  const inside = around(caret);
  if (!just || !inside) return stateOf(caret, { back });
  const filled = put(toSlot(caret, callOf(inside.atom.t)?.order[0] ?? 0, false), row.slice(from, to));
  const empty = around(filled)!.atom.slots.findIndex(slot => !slot.length);
  const next = empty < 0 ? leave(filled) : toSlot(filled, empty);
  return stateOf(next, { back });
}

/**
 * The result of another row at the caret, or in place of what is selected: as plain digits where they say all of it, else as
 * one thing. It multiplies a number beside it, which the signs then say: 2 and 0.5 side by side would read 20.5.
 */
function putKept(given: State, value: number): State {
  const state = isCaret(given) ? meant(given, 'x') ?? given : remove(given);
  const caret = caretOf(state);
  const digits = plainDigits(value);
  const number = (atom: Atom | undefined): boolean => isKept(atom) || isChar(atom, /[0-9.]/);
  const atoms: Atom[] = digits === null ? [word(keptText(value))] : value < 0 ? [box('paren', [chars(digits)])] : chars(digits);
  const alone = digits !== null && value < 0;
  return stateOf(put(put(caret, [...(!alone && number(before(caret)) ? [char('*')] : []), ...atoms]), !alone && number(after(caret)) ? [char('*')] : []), { back: bareState(given) });
}

/**
 * One key of a keypad. A name is put in whole, and letters pressed one after the other multiply. A piece such as `^2`
 * is finished when it is typed: the caret stands after it.
 */
export function pressKey(state: State, key: string, names: Names = NO_NAMES): State {
  if (turns(key)) return putName(state, key, names);
  const kept = keptValue(key);
  if (kept !== null) return putKept(state, kept);
  const caret = caretOf(state);
  const gap = isCaret(state) && around(caret)?.atom.t !== 'sub' ? apart(here(caret).slice(0, state.head.at), key) : '';
  const parted = gap ? spelled(caret, key) ?? put(caret, [char(gap)]) : caret;
  let now = gap ? stateOf(parted) : state;
  for (const c of key) now = typeChar(now, c, names);
  if (/\^.+$/.test(key)) {
    const out = climb({ row: now.row, place: now.head }, script);
    now = stateOf(out);
  }
  return gap || key.length > 1 ? { ...now, back: bareState(state) } : now;
}
const bareState = ({ row, head, anchor, just }: State): State => ({ row, head, anchor, just });

/**
 * A function spelled with the letters of the keypad, `s`, `e`, `c`: the spaces that part their product go. Two letters stay a
 * product.
 */
function spelled(caret: Caret, key: string): Caret | null {
  if (!LETTER.test(key)) return null;
  const run = /(?:[A-Za-z] )*[A-Za-z]$/.exec(textBefore(caret))?.[0] ?? '';
  for (let from = 0; from < run.length - 2; from += 2) {
    const letters = run.slice(from).replace(/ /g, '');
    if (turns(letters + key)) return put(caret, chars(letters), run.length - from);
  }
  return null;
}

/** What parts a key from the name or number before it, so that the two multiply. */
function apart(row: Row, key: string): string {
  const last = tokens(row).pop();
  if (!isChar(row[row.length - 1], WORDY) || (last?.kind !== 'number' && last?.kind !== 'name')) return '';
  if (LETTER.test(key[0]!)) return last.kind === 'name' || /^e/i.test(key) ? ' ' : '';
  if (!/^[0-9]/.test(key)) return '';
  return last.kind === 'name' ? ' ' : key.length > 1 ? '*' : '';
}

/** Text put in from elsewhere, read as the engine reads it, with what a page or a hand writes for its signs. */
export function insertText(state: State, text: string, names: Names = NO_NAMES): State {
  const line = plainLine(text, names);
  const base = isCaret(state) ? state : remove(state);
  const next = put(caretOf(base), read(line, names, true).row);
  return stateOf(next, { back: bareState(state) });
}

/** The lines of a text from elsewhere that have something in them: each is a row of its own. */
export const linesOf = (text: string): string[] => text.split(/\r\n|[\n\r\u2028\u2029]/).filter(line => line.trim());

/** One line from elsewhere as the engine's text. */
export const lineOf = (text: string, names: Names = NO_NAMES): string => print(insertText(caretAt([], START), text, names).row, names).text;

/** Signs that take no room, and those that leave some. */
const UNSEEN = /[\u00ad\u200b-\u200f\u2060-\u2064\ufeff]/g;
const WRITTEN: readonly (readonly [RegExp, string])[] = [[/\$/g, ''], [/″/g, "''"], [/\barc(sin|cos|tan|sec|csc|cot)\b/g, 'a$1'], [/\bint(?=\s*\()/g, 'integral']];

function plainLine(text: string, names: Names): string {
  const clean = WRITTEN.reduce((line, [from, to]) => line.replace(from, to), text.replace(UNSEEN, '')).replace(/\s+/g, ' ').trim();
  const line = [...clean].map(c => (NAMED[c] ? ` ${NAMED[c]} ` : RAISED[c] ? `^${RAISED[c]}` : c === '[' || c === ']' ? c : c === '∣' || c === '｜' ? '|' : SAME[c] ?? c)).join('')
    .replace(/≤/g, '<=').replace(/≥/g, '>=');
  return withoutThousands(bars(line), names);
}

/** Bars in pairs as `abs(...)`: one opens where an operand can begin, and closes where one has ended. */
function bars(line: string): string {
  let out = '';
  const open: number[] = [];
  for (const c of line) {
    if (c !== '|') { out += c; continue; }
    if (open.length && /[^-+*/^(,=<>{:]\s*$/.test(out.slice(open[open.length - 1]!))) { out += ')'; open.pop(); continue; }
    out += 'abs(';
    open.push(out.length);
  }
  return open.length ? line : out;
}

// Taking away ------------------------------------------------------------------------------------------------------------

/** The state without what is selected. */
export function remove(state: State): State {
  const { path, from, to } = rangeOf(state);
  return caretAt(withRow(state.row, path, splice(rowAt(state.row, path), from, to - from)), { path, at: from });
}

export function backspace(state: State): State {
  if (!isCaret(state)) return remove(state);
  if (state.back) return state.back;
  const caret = caretOf(state);
  const { at } = state.head;
  if (at > 0) {
    const previous = before(caret)!;
    if (!isBox(previous)) return stateOf(put(caret, [], 1));
    if (isEmpty(previous)) return stateOf(put(caret, [], previous.t === 'paren' && functionBefore(here(caret), at - 1) ? 2 : 1));
    const inside = go(caret, into(state.head, at - 1, previous.slots.length - 1, previous.slots[previous.slots.length - 1]!.length));
    if (script(previous)) return backspace(stateOf(inside));
    if (previous.t === 'paren') return stateOf(changeBox(inside, atom => ({ ...atom, soft: true })));
    if (previous.t === 'cases' && !here(inside).length) return stateOf(go(inside, into(state.head, at - 1, previous.slots.length - 2, previous.slots[previous.slots.length - 2]!.length)));
    return stateOf(inside);
  }
  const outer = around(caret);
  if (!outer) return state;
  const { atom, slot } = outer;
  const place = parent(state.head, false);
  const row = rowAt(state.row, place.path);
  const next = (index: number): State => caretAt(state.row, { path: [...place.path, { at: place.at, slot: index }], at: atom.slots[index]!.length });
  if (atom.t === 'paren' && isEmpty(atom) && functionBefore(row, place.at)) return stateOf(dissolve(caret, [], 0, 1));
  if (isEmpty(atom)) return stateOf(dissolve(caret, [], 0));
  if (atom.t === 'frac') {
    const [top, bottom] = [atom.slots[0]!, atom.slots[1]!];
    if (slot === 1) return stateOf(dissolve(caret, [...top, ...bottom], top.length));
    if (!top.length) return stateOf(dissolve(caret, bottom, 0));
    const left = caretAt(state.row, place);
    return place.at || place.path.length ? backspace(left) : left;
  }
  if (atom.slots.length === 1) return stateOf(dissolve(caret, atom.slots[0]!, 0));
  if (atom.t === 'cases' && slot > 1 && slot % 2 === 0 && !atom.slots[slot]!.length && !atom.slots[slot + 1]!.length) {
    const removed = changeBox(caret, cases => ({ ...cases, slots: splice_(cases.slots, slot) }));
    const to = atom.slots[slot - 1]!.length ? slot - 1 : slot - 2;
    return stateOf(go(removed, { path: [...place.path, { at: place.at, slot: to }], at: atom.slots[to]!.length }));
  }
  if (atom.t === 'root' && !atom.slots[0]!.length) return stateOf(dissolve(caret, atom.slots[1]!, 0));
  if (slot > 0) return next(slot - 1);
  // The whole structure is selected first, so that nothing large goes at one press.
  return { row: state.row, anchor: place, head: { path: place.path, at: place.at + 1 } };
}
const splice_ = (slots: readonly Row[], at: number): readonly Row[] => [...slots.slice(0, at), ...slots.slice(at + 2)];
const functionBefore = (row: Row, at: number): boolean => { const atom = row[at - 1]; return atom?.t === 'word' && isFunction(atom.name); };

export function deleteForward(state: State): State {
  if (!isCaret(state)) return remove(state);
  const next = after(caretOf(state));
  if (!next) return move(state, 1);
  if (isBox(next) && !isEmpty(next)) return move(state, 1);
  return caretAt(withRow(state.row, state.head.path, splice(rowAt(state.row, state.head.path), state.head.at, 1)), state.head);
}

// Moving -----------------------------------------------------------------------------------------------------------------

/** A gap before a space is no place of its own: the space belongs to the gap after it. */
const settle = (row: Row, place: Place, direction: -1 | 1): Place =>
  (isChar(rowAt(row, place.path)[place.at], /^ $/) ? { path: place.path, at: place.at + direction } : place);

/** One gap left or right, through every row of a structure on the way. */
export function move(state: State, direction: -1 | 1): State {
  if (!isCaret(state)) {
    const { path, from, to } = rangeOf(state);
    return caretAt(state.row, { path, at: direction < 0 ? from : to });
  }
  const { head } = state;
  const caret: Caret = { row: state.row, place: head };
  const next = direction < 0 ? before(caret) : after(caret);
  if (isBox(next)) {
    const slot = direction < 0 ? next.slots.length - 1 : 0;
    return caretAt(state.row, into(head, direction < 0 ? head.at - 1 : head.at, slot, direction < 0 ? next.slots[slot]!.length : 0));
  }
  if (next) return caretAt(state.row, settle(state.row, { path: head.path, at: head.at + direction }, direction));
  const outer = around(caret);
  if (!outer) return caretAt(state.row, head);
  if (direction > 0 && outer.atom.t === 'paren' && outer.atom.how === 'text') {
    // The parentheses of `abs(x-2` said where the bars end: right leaves both, as `)` does.
    const flat = dissolve(caret, here(caret), here(caret).length);
    const holder = around(flat);
    const whole = holder && here(flat).length === here(caret).length;
    if (whole && (script(holder.atom) || holder.atom.slots.length === 1 || holder.atom.held || (holder.atom.t === 'root' && holder.slot === 1))) {
      const out = leave(flat);
      return stateOf(out);
    }
  }
  const beside = outer.slot + direction;
  if (outer.atom.slots[beside]) {
    const step = head.path[head.path.length - 1]!;
    return caretAt(state.row, { path: [...head.path.slice(0, -1), { ...step, slot: beside }], at: direction < 0 ? outer.atom.slots[beside]!.length : 0 });
  }
  return caretAt(state.row, parent(head, direction > 0));
}

/**
 * Where Tab and Shift+Tab lead (#720): to the next or the previous row of the structure around the caret that has several, from
 * its last or its first one to the gap beside it. Null outside every structure: there they leave the field.
 */
export function tabbed(state: State, direction: -1 | 1): State | null {
  const { path } = state.head;
  if (!path.length) return null;
  let depth = path.length - 1;
  while (depth > 0 && boxAt(state.row, path.slice(0, depth + 1)).slots.length === 1) depth -= 1;
  const step = path[depth]!;
  const { slots } = boxAt(state.row, path.slice(0, depth + 1));
  const to = slots[step.slot + direction];
  return caretAt(state.row, to ? { path: [...path.slice(0, depth), { at: step.at, slot: step.slot + direction }], at: to.length }
    : { path: path.slice(0, depth), at: step.at + (direction > 0 ? 1 : 0) });
}

/** The next atom left or right joins the selection; at the end of a row the structure around it does. */
export function extend(state: State, direction: -1 | 1): State {
  const { head } = state;
  const next = head.at + direction;
  const row = rowAt(state.row, head.path);
  if (next >= 0 && next <= row.length) return { row: state.row, anchor: state.anchor, head: settle(state.row, { path: head.path, at: next }, direction) };
  return { row: state.row, anchor: state.anchor, head: head.path.length ? parent(head, direction > 0) : head };
}

/** One number, name or structure left or right, for a key with Ctrl. */
export function leap(state: State, direction: -1 | 1, names: Names = NO_NAMES): Place {
  const row = rowAt(state.row, state.head.path);
  const list = tokens(row, names).filter(token => token.kind !== 'space');
  const token = direction < 0 ? list.filter(({ from }) => from < state.head.at).pop() : list.find(({ to }) => to > state.head.at);
  if (token) return { path: state.head.path, at: direction < 0 ? token.from : token.to };
  return state.head.path.length ? parent(state.head, direction > 0) : state.head;
}

/** Where Up and Down lead from one row of a structure: to another of its rows, or out of it. */
const VERTICAL: Partial<Record<BoxKind, { readonly up: Readonly<Record<number, number>>; readonly down: Readonly<Record<number, number>> }>> = {
  frac: { up: { 1: 0 }, down: { 0: 1 } },
  integral: { up: { 0: 1 }, down: { 1: 0 } },
  sum: { up: { 0: 2, 1: 2 }, down: { 2: 1 } }
};

/** The row above or below the caret's own, or the gap beside a script; null where the field has none. */
export function vertical(state: State, direction: 'up' | 'down'): { readonly path: readonly Step[] } | Place | null {
  const { path } = state.head;
  for (let depth = path.length - 1; depth >= 0; depth -= 1) {
    const step = path[depth]!;
    const outer = path.slice(0, depth);
    const atom = rowAt(state.row, outer)[step.at] as Box;
    const slot = atom.t === 'cases' ? step.slot + (direction === 'up' ? -2 : 2) : VERTICAL[atom.t]?.[direction][step.slot];
    if (slot !== undefined && atom.slots[slot]) return { path: [...outer, { at: step.at, slot }] };
    if ((atom.t === 'pow' && direction === 'down') || (atom.t === 'sub' && direction === 'up')) return { path: outer, at: step.at + 1 };
  }
  return null;
}

/** The number, name or structure at a gap, for a double click. */
export function tokenAt(state: State, names: Names = NO_NAMES): State {
  const { path, at } = state.head;
  const list = tokens(rowAt(state.row, path), names).filter(({ kind }) => kind !== 'space');
  const token = list.find(({ from, to }) => from <= at && at < to) ?? list.find(({ to }) => to === at);
  return token ? { row: state.row, anchor: { path, at: token.from }, head: { path, at: token.to } } : state;
}

export const selectAll = (state: State): State => ({ row: state.row, anchor: startOf(), head: endOf(state.row) });

/** Every group counts as closed once the field is left. */
export function settled(row: Row): Row {
  let changed = false;
  const next = row.map(atom => {
    if (!isBox(atom)) return atom;
    const slots = atom.slots.map(settled);
    if (!atom.soft && !atom.how && slots.every((slot, index) => slot === atom.slots[index])) return atom;
    changed = true;
    const { soft: _soft, how: _how, ...rest } = atom;
    return { ...rest, slots };
  });
  return changed ? next : row;
}
