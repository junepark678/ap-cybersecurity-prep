import { isCall, NO_NAMES, rowNames, type Names } from '../names';
import { callOf, INVERSE, isFunction, nameOf, saidLetter, tokens, type Atom, type Box, type Row, type Spans } from './tree';

/** Text with the places of what it was made of. */
interface Out { readonly text: string; readonly marks: readonly (readonly [Atom | Row, number, number])[] }

const plain = (text: string): Out => ({ text, marks: [] });
function join(...parts: readonly (Out | string)[]): Out {
  let text = '';
  const marks: [Atom | Row, number, number][] = [];
  for (const part of parts) {
    const { text: more, marks: inner } = typeof part === 'string' ? plain(part) : part;
    for (const [thing, start, end] of inner) marks.push([thing, start + text.length, end + text.length]);
    text += more;
  }
  return { text, marks };
}
const mark = (thing: Atom | Row, out: Out): Out => ({ text: out.text, marks: [...out.marks, [thing, 0, out.text.length]] });

/**
 * A part of a row. `unit` stands alone as an operand; a `name` may be called and a `constant` never is; `loose` is bound
 * more loosely than a power and takes parentheses under one.
 */
interface Part {
  readonly kind: 'operator' | 'space' | 'unit' | 'group' | 'name' | 'constant' | 'function' | 'fraction' | 'power';
  readonly out: Out;
  /** It begins or ends with a typed character, which joins its neighbor as it was typed. */
  readonly head: boolean;
  readonly tail: boolean;
  /** Of a `name`: parentheses right after it, or after a space, would call it. */
  readonly calls?: readonly [boolean, boolean];
  /** Of a `name`: it has several letters, which would be a product without the row that defines it. */
  readonly long?: boolean;
}

const SIGNS: Readonly<Record<string, string>> = { '≤': '<=', '≥': '>=' };
const letters = (row: Row, names: Names): Out => join(...row.map(atom => mark(atom, atom.t === 'char' ? plain(SIGNS[atom.c] ?? atom.c) : atom.t === 'word' ? plain(atom.name) : boxed(atom, names))));
const wrap = (out: Out): Out => join('(', out, ')');
const operand = (part: Part | undefined): part is Part => !!part && part.kind !== 'operator' && part.kind !== 'space';

function parts(row: Row, names: Names): Part[] {
  const list: Part[] = [];
  const all = tokens(row, names);
  const add = (kind: Part['kind'], out: Out, head = false, tail = head) => { list.push({ kind, out, head, tail }); };
  /** Takes what is raised or followed by `!`: the operand just before, in parentheses where it needs them. */
  const base = (): Part | null => {
    if (!operand(list[list.length - 1])) return null;
    const part = list.pop()!;
    return part.kind === 'fraction' || part.kind === 'power' ? { ...part, out: wrap(part.out), head: false } : part;
  };
  for (let index = 0; index < all.length; index += 1) {
    const { kind, from, to } = all[index]!;
    const atom = row[from]!;
    if (kind === 'space') add('space', mark(atom, plain(' ')));
    else if (kind === 'operator') add('operator', letters([atom], names));
    else if (kind === 'number') add('unit', letters(row.slice(from, to), names), true);
    else if (kind === 'name' && atom.t === 'word' && atom.name === 'log') {
      add('function', join(mark(atom, plain('log')), mark(row[to - 1]!, join('_', logBase((row[to - 1] as Box).slots[0]!, names)))));
    } else if (kind === 'name') {
      const out = letters(row.slice(from, to), names);
      const constant = to - from === 1 && atom.t === 'char' && atom.c === 'e';
      list.push({ kind: constant ? 'constant' : 'name', out, head: atom.t === 'char', tail: row[to - 1]!.t === 'char',
        calls: [isCall(out.text, names), isCall(out.text, names, true)], long: atom.t === 'char' && nameOf(row, all[index]!).length > 1 });
    }
    else if (kind === 'word' && atom.t === 'word') {
      const raised = row[all[index + 1]?.from ?? -1];
      const called = row[all[index + 2]?.from ?? -1];
      if (isFunction(atom.name) && raised?.t === 'pow' && called?.t === 'paren') {
        // sin²(x) is (sin(x))², and sin⁻¹(x) the inverse.
        const inside = mark(called, wrap(inner(called.slots[0]!, names)));
        const power = mark(raised, join('^', group(raised.slots[0]!, false, names)));
        const inverse = power.text === '^(-1)' && INVERSE[atom.name];
        if (inverse) add('unit', join(mark(atom, plain(inverse)), { text: '', marks: power.marks.map(([thing]) => [thing, 0, 0]) }, inside));
        else add('power', join(mark(atom, plain(atom.name)), inside, power));
        index += 2;
      } else add(isFunction(atom.name) ? 'function' : 'constant', mark(atom, plain(atom.name)));
    } else if (kind === 'post') {
      const under = base();
      add('unit', join(under?.out ?? '', mark(atom, letters([atom], names))), under?.head);
      list[list.length - 1] = { ...list[list.length - 1]!, tail: false };
    } else if (atom.t === 'pow') {
      const under = base();
      list.push({ kind: 'power', out: join(under?.out ?? '', mark(atom, join('^', group(atom.slots[0]!, false, names)))), head: under?.head ?? false, tail: false });
    } else if (atom.t === 'paren') {
      const before = list[list.length - 1];
      const out = mark(atom, wrap(inner(atom.slots[0]!, names)));
      if (before?.calls?.[0] || before?.kind === 'function') {
        list.pop();
        list.push({ kind: 'unit', out: join(before.out, out), head: before.head, tail: false });
      } else add('group', out);
    } else if (atom.t === 'frac') add('fraction', mark(atom, boxed(atom, names)));
    else add('unit', mark(atom, boxed(atom as Box, names)));
  }
  return list;
}

/** Two operands that stand together: what has to be between them so that the engine multiplies them. */
function between(before: Part, after: Part, apart: boolean, names: Names): string {
  // The name that ends `x^f` or `1/f` would call what follows it as well.
  const last = before.kind === 'power' || before.kind === 'fraction' ? /[A-Za-z_][A-Za-z0-9_]*$/.exec(before.out.text)?.[0] : undefined;
  const called = before.calls ?? (last ? [isCall(last, names), isCall(last, names, true)] : [before.kind === 'function', before.kind === 'function']);
  // A fraction in parentheses after a space is read as the fraction alone.
  if (after.kind === 'fraction') return called[1] ? '*' : ' ';
  if (after.out.text.startsWith('(')) return called[1] ? '*' : called[0] ? ' ' : '';
  if (apart) return ' ';
  if (before.tail && after.head) return '';
  if (!/[A-Za-z0-9_.]$/.test(before.out.text) || !/^[A-Za-z0-9_.]/.test(after.out.text)) return '';
  return /(?:^|[^A-Za-z0-9_.])[0-9.]+$/.test(before.out.text) && /^[A-DF-Za-df-z_]/.test(after.out.text) ? '' : ' ';
}

function line(list: readonly Part[], names: Names): { readonly out: Out; readonly added: boolean } {
  const pieces: (Out | string)[] = [];
  let before: Part | undefined;
  let space: Out | null = null;
  let added = false;
  for (const part of list) {
    if (part.kind === 'space') { space = part.out; continue; }
    if (operand(before) && operand(part)) {
      const gap = between(before, part, space !== null, names);
      added ||= gap === '*';
      if (part.kind === 'fraction' && gap === ' ') { pieces.push({ text: gap, marks: space?.marks.map(([thing]) => [thing, 0, 1]) ?? [] }, wrap(part.out)); space = null; before = part; continue; }
      pieces.push(space ? { text: gap, marks: space.marks.map(([thing]) => [thing, 0, gap.length]) } : gap);
    } else if (space) pieces.push({ text: '', marks: space.marks.map(([thing]) => [thing, 0, 0]) });
    space = null;
    pieces.push(part.out);
    before = part;
  }
  if (space) pieces.push({ text: '', marks: space.marks.map(([thing]) => [thing, 0, 0]) });
  return { out: join(...pieces), added };
}

/** A row where it needs no parentheses. */
const inner = (row: Row, names: Names): Out => mark(row, line(parts(row, names), names).out);

/** A row that `^` or `/` takes as one operand: in parentheses unless it is one already. */
function group(row: Row, powers: boolean, names: Names): Out {
  const list = parts(row, names);
  const only = list.length === 1 && !list[0]!.long ? list[0]!.kind : null;
  const single = only === 'unit' || only === 'name' || only === 'constant' || only === 'function' || (powers && only === 'power');
  const out = inner(row, names);
  return single ? out : wrap(out);
}

/** What stands low after `log`: a number or a name of one letter as it is, anything else in parentheses. */
function logBase(row: Row, names: Names): Out {
  const list = parts(row, names);
  const plainly = list.length === 1 && (list[0]!.kind === 'group' || (list[0]!.head && !list[0]!.long));
  return plainly ? inner(row, names) : wrap(inner(row, names));
}

/** The top of a fraction: a product needs no parentheses, since the engine divides all of it. */
function top(row: Row, names: Names): Out {
  const list = parts(row, names);
  const { added } = line(list, names);
  const product = list.length > 0 && !added && list.every(part => part.kind !== 'operator' && part.kind !== 'fraction') && !(list.length === 1 && list[0]!.kind === 'group');
  return product ? inner(row, names) : wrap(inner(row, names));
}

function boxed(atom: Box, names: Names): Out {
  const { slots } = atom;
  switch (atom.t) {
    case 'frac': return join(top(slots[0]!, names), '/', group(slots[1]!, true, names));
    case 'pow': return join('^', group(slots[0]!, false, names));
    case 'sub': return join('_', mark(slots[0]!, letters(slots[0]!, names)));
    case 'paren': return wrap(inner(slots[0]!, names));
    case 'cases': {
      const list: (Out | string)[] = ['{'];
      for (let at = 0; at < slots.length; at += 2) {
        if (at) list.push(',');
        if (slots[at + 1]!.length) list.push(inner(slots[at + 1]!, names), ':', inner(slots[at]!, names));
        else list.push(inner(slots[at]!, names), mark(slots[at + 1]!, plain('')));
      }
      return join(...list, '}');
    }
    default: {
      const { name, order } = callOf(atom.t)!;
      const letter = saidLetter(atom, names);
      // A derivative with no place is the one at its own letter.
      const nowhere = atom.t === 'derivative' && !slots[1]!.length;
      return join(`${name}(`, ...order.flatMap((slot, index) => (index ? [nowhere && !letter ? '' : ',', inner(slots[slot]!, names)] : [inner(slots[slot]!, names)])), letter && `,${letter}`, ')');
    }
  }
}

/** The tree as a line of the engine's text, which means what is drawn. `spans` says where each atom and row is in it. */
export function print(row: Row, names: Names = NO_NAMES): { readonly text: string; readonly spans: Spans } {
  const first = inner(row, names);
  // What the row itself defines says how its letters are read, too.
  const own = rowNames(first.text, names);
  const { text, marks } = own === names ? first : inner(row, own);
  return { text, spans: new Map(marks.map(([thing, start, end]) => [thing, { start, end }])) };
}
