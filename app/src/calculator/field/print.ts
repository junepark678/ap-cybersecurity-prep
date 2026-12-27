import { callOf, INVERSE, isFunction, tokens, type Atom, type Box, type Row, type Spans } from './tree';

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
}

const SIGNS: Readonly<Record<string, string>> = { '≤': '<=', '≥': '>=' };
const letters = (row: Row): Out => join(...row.map(atom => mark(atom, atom.t === 'char' ? plain(SIGNS[atom.c] ?? atom.c) : atom.t === 'word' ? plain(atom.name) : boxed(atom))));
const wrap = (out: Out): Out => join('(', out, ')');
const operand = (part: Part | undefined): part is Part => !!part && part.kind !== 'operator' && part.kind !== 'space';

function parts(row: Row): Part[] {
  const list: Part[] = [];
  const all = tokens(row);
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
    else if (kind === 'operator') add('operator', letters([atom]));
    else if (kind === 'number') add('unit', letters(row.slice(from, to)), true);
    else if (kind === 'name') add(to - from === 1 && atom.t === 'char' && atom.c === 'e' ? 'constant' : 'name', letters(row.slice(from, to)), atom.t === 'char', row[to - 1]!.t === 'char');
    else if (kind === 'word' && atom.t === 'word') {
      const raised = row[all[index + 1]?.from ?? -1];
      const called = row[all[index + 2]?.from ?? -1];
      if (isFunction(atom.name) && raised?.t === 'pow' && called?.t === 'paren') {
        // sin²(x) is (sin(x))², and sin⁻¹(x) the inverse.
        const inside = mark(called, wrap(inner(called.slots[0]!)));
        const power = mark(raised, join('^', group(raised.slots[0]!, false)));
        const inverse = power.text === '^(-1)' && INVERSE[atom.name];
        if (inverse) add('unit', join(mark(atom, plain(inverse)), { text: '', marks: power.marks.map(([thing]) => [thing, 0, 0]) }, inside));
        else add('power', join(mark(atom, plain(atom.name)), inside, power));
        index += 2;
      } else add(isFunction(atom.name) ? 'function' : 'constant', mark(atom, plain(atom.name)));
    } else if (kind === 'post') {
      const under = base();
      add('unit', join(under?.out ?? '', mark(atom, plain('!'))), under?.head);
      list[list.length - 1] = { ...list[list.length - 1]!, tail: false };
    } else if (atom.t === 'pow') {
      const under = base();
      list.push({ kind: 'power', out: join(under?.out ?? '', mark(atom, join('^', group(atom.slots[0]!, false)))), head: under?.head ?? false, tail: false });
    } else if (atom.t === 'paren') {
      const before = list[list.length - 1];
      const out = mark(atom, wrap(inner(atom.slots[0]!)));
      if (before?.kind === 'name' || before?.kind === 'function') {
        list.pop();
        list.push({ kind: 'unit', out: join(before.out, out), head: before.head, tail: false });
      } else add('group', out);
    } else if (atom.t === 'frac') add('fraction', mark(atom, boxed(atom)));
    else add('unit', mark(atom, boxed(atom as Box)));
  }
  return list;
}

/** Two operands that stand together: what has to be between them so that the engine multiplies them. */
function between(before: Part, after: Part, apart: boolean): string {
  if (after.kind === 'fraction') return '*';
  if (after.out.text.startsWith('(') && /[A-Za-z_][A-Za-z0-9_]*$/.test(before.out.text)) return '*';
  if (apart) return ' ';
  if (before.tail && after.head) return '';
  if (!/[A-Za-z0-9_.]$/.test(before.out.text) || !/^[A-Za-z0-9_.]/.test(after.out.text)) return '';
  return /(?:^|[^A-Za-z0-9_.])[0-9.]+$/.test(before.out.text) && /^[A-DF-Za-df-z_]/.test(after.out.text) ? '' : ' ';
}

function line(list: readonly Part[]): { readonly out: Out; readonly added: boolean } {
  const pieces: (Out | string)[] = [];
  let before: Part | undefined;
  let space: Out | null = null;
  let added = false;
  for (const part of list) {
    if (part.kind === 'space') { space = part.out; continue; }
    if (operand(before) && operand(part)) {
      const gap = between(before, part, space !== null);
      added ||= gap === '*';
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
const inner = (row: Row): Out => mark(row, line(parts(row)).out);

/** A row that `^` or `/` takes as one operand: in parentheses unless it is one already. */
function group(row: Row, powers: boolean): Out {
  const list = parts(row);
  const only = list.length === 1 ? list[0]!.kind : null;
  const single = only === 'unit' || only === 'name' || only === 'constant' || only === 'function' || (powers && only === 'power');
  const out = inner(row);
  return single ? out : wrap(out);
}

/** The top of a fraction: a product needs no parentheses, since the engine divides all of it. */
function top(row: Row): Out {
  const list = parts(row);
  const { added } = line(list);
  const product = list.length > 0 && !added && list.every(part => part.kind !== 'operator' && part.kind !== 'fraction') && !(list.length === 1 && list[0]!.kind === 'group');
  return product ? inner(row) : wrap(inner(row));
}

function boxed(atom: Box): Out {
  const { slots } = atom;
  switch (atom.t) {
    case 'frac': return join(top(slots[0]!), '/', group(slots[1]!, true));
    case 'pow': return join('^', group(slots[0]!, false));
    case 'sub': return join('_', mark(slots[0]!, letters(slots[0]!)));
    case 'paren': return wrap(inner(slots[0]!));
    case 'cases': {
      const list: (Out | string)[] = ['{'];
      for (let at = 0; at < slots.length; at += 2) {
        if (at) list.push(',');
        if (slots[at + 1]!.length) list.push(inner(slots[at + 1]!), ':', inner(slots[at]!));
        else list.push(inner(slots[at]!), mark(slots[at + 1]!, plain('')));
      }
      return join(...list, '}');
    }
    default: {
      const { name, order } = callOf(atom.t)!;
      return join(`${name}(`, ...order.flatMap((slot, index) => (index ? [',', inner(slots[slot]!)] : [inner(slots[slot]!)])), ')');
    }
  }
}

/** The tree as a line of the engine's text, which means what is drawn. `spans` says where each atom and row is in it. */
export function print(row: Row): { readonly text: string; readonly spans: Spans } {
  const { text, marks } = inner(row);
  return { text, spans: new Map(marks.map(([thing, start, end]) => [thing, { start, end }])) };
}
