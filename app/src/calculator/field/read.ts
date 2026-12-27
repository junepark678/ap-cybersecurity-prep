import { box, char, chars, factorStart, isWord, STRUCTURES, word, WORDY, type Atom, type Box, type Row, type Spans } from './tree';

interface Piece { readonly kind: 'number' | 'name' | 'sign'; readonly text: string; readonly start: number; readonly end: number; readonly apart: boolean }

const PIECE = /(\s+)|((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|[^])/gu;

function split(text: string): Piece[] {
  const list: Piece[] = [];
  let apart = false;
  for (const match of text.matchAll(PIECE)) {
    if (match[1]) { apart = true; continue; }
    const start = match.index;
    list.push({ kind: match[2] ? 'number' : match[3] ? 'name' : 'sign', text: match[0], start, end: start + match[0].length, apart });
    apart = false;
  }
  return list;
}

const SIGNS: Readonly<Record<string, string>> = { '<=': '≤', '>=': '≥' };

/**
 * A line of the engine's text as a tree, grouped as the parser groups it. It never fails: what the parser would refuse is
 * kept as it stands. `spans` says where each atom and each row was in the text.
 */
export function read(text: string): { readonly row: Row; readonly spans: Spans } {
  const pieces = split(text);
  const spans: Spans = new Map();
  let at = 0;

  const mark = <T extends Atom | Row>(thing: T, start: number, end: number): T => { spans.set(thing, { start, end }); return thing; };
  const here = (): number => pieces[at]?.start ?? text.length;
  const next = (sign: string): boolean => pieces[at]?.kind === 'sign' && pieces[at]!.text === sign;
  const letters = (piece: Piece, from = 0): Atom[] => chars(piece.text.slice(from)).map((atom, index) => mark(atom, piece.start + from + index, piece.start + from + index + 1));
  const slot = (atoms: Atom[], start: number, end = start): Row =>
    mark(atoms, atoms.length ? spans.get(atoms[0]!)!.start : start, atoms.length ? spans.get(atoms[atoms.length - 1]!)!.end : end);

  /** A name with what belongs to it: its subscript, or the arguments of a structure. */
  function name(piece: Piece): Atom[] {
    const low = piece.text.indexOf('_');
    if (low > 0) {
      const base = piece.text.slice(0, low);
      const inner = letters(piece, low + 1);
      const sub = mark(box('sub', [mark(inner, piece.start + low + 1, piece.end)]), piece.start + low, piece.end);
      const head = isWord(base) ? [mark(word(base), piece.start, piece.start + low)] : letters({ ...piece, text: base });
      return [...head, sub];
    }
    if (!isWord(piece.text)) return letters(piece);
    const structure = STRUCTURES[piece.text];
    const drawn = mark(word(piece.text), piece.start, piece.end);
    if (!structure || !next('(')) return [drawn];
    const open = pieces[at]!;
    at += 1;
    const slots: Row[] = [];
    const commas: Atom[] = [];
    for (;;) {
      const start = pieces[at - 1]!.end;
      slots.push(slot(row([',', ')']), start));
      if (!next(',')) break;
      commas.push(mark(char(','), pieces[at]!.start, pieces[at]!.end));
      at += 1;
    }
    const closed = next(')');
    if (closed) at += 1;
    const end = pieces[at - 1]!.end;
    if (slots.length === structure.order.length) {
      const placed: Row[] = [];
      structure.order.forEach((to, index) => { placed[to] = slots[index]!; });
      return [mark(box(structure.kind, placed), piece.start, end)];
    }
    // Too few or too many arguments: the call as it is written.
    const inside = slots.flatMap((atoms, index) => (index ? [commas[index - 1]!, ...atoms] : [...atoms]));
    return [drawn, mark(box('paren', [slot(inside, open.end)], closed ? undefined : { soft: true }), open.start, end)];
  }

  function paren(): Box {
    const open = pieces[at]!;
    at += 1;
    const inside = slot(row([')']), open.end);
    const closed = next(')');
    if (closed) at += 1;
    return mark(box('paren', [inside], closed ? undefined : { soft: true }), open.start, pieces[at - 1]!.end);
  }

  function cases(): Box {
    const open = pieces[at]!;
    at += 1;
    const slots: Row[] = [];
    for (;;) {
      const start = pieces[at - 1]!.end;
      const first = slot(row([':', ',', '}']), start);
      if (next(':')) {
        const colon = pieces[at]!;
        at += 1;
        slots.push(slot(row([',', '}']), colon.end), first);
      } else slots.push(first, mark([], first.length ? spans.get(first)!.end : start, first.length ? spans.get(first)!.end : start));
      if (!next(',')) break;
      at += 1;
    }
    if (next('}')) at += 1;
    return mark(box('cases', slots), open.start, pieces[at - 1]!.end);
  }

  /** What `^` or `/` takes from the text after it: signs, one operand and the powers and factorials on it. */
  function operand(): Atom[] {
    const list: Atom[] = [];
    while (next('-') || next('+')) list.push(...one());
    const piece = pieces[at];
    if (!piece || (piece.kind === 'sign' && !'({'.includes(piece.text))) return list;
    const called = piece.kind === 'name';
    list.push(...one());
    if (called && next('(')) list.push(paren());
    while (next('^') || next('!')) list.push(...one());
    return list;
  }

  /** Parentheses around the whole of a slot are not drawn: the slot does what they do. */
  function bare(atoms: Atom[], start: number): Row {
    const only = atoms.length === 1 ? atoms[0]! : undefined;
    return only?.t === 'paren' ? only.slots[0]! : slot(atoms, start);
  }

  /** The atoms of the next piece, alone. */
  function one(): Atom[] {
    const piece = pieces[at]!;
    if (piece.kind === 'number') { at += 1; return letters(piece); }
    if (piece.kind === 'name') { at += 1; return name(piece); }
    if (piece.text === '(') return [paren()];
    if (piece.text === '{') return [cases()];
    at += 1;
    if (piece.text === '^') {
      const raised = bare(operand(), piece.end);
      return [mark(box('pow', [raised]), piece.start, pieces[at - 1]!.end)];
    }
    return [mark(char(SIGNS[piece.text] ?? piece.text), piece.start, piece.end)];
  }

  function row(stops: readonly string[]): Atom[] {
    const list: Atom[] = [];
    while (at < pieces.length && !stops.some(next)) {
      const piece = pieces[at]!;
      if (next('/')) {
        at += 1;
        const above = list.splice(factorStart(list));
        const start = above.length ? spans.get(above[0]!)!.start : piece.start;
        const top = bare(above, start);
        const bottom = bare(operand(), piece.end);
        list.push(mark(box('frac', [top, bottom]), start, pieces[at - 1]!.end));
        continue;
      }
      const before = list[list.length - 1];
      const atoms = one();
      // A space says something only where two names or numbers would become one, as in `x y`, `2 3` and `2 e`.
      const first = atoms[0];
      if (piece.apart && before?.t === 'char' && WORDY.test(before.c) && first?.t === 'char' && WORDY.test(first.c)
        && !(pieces[at - 2]?.kind === 'number' && /[A-DF-Za-df-z_]/.test(first.c)))
        list.push(mark(char(' '), spans.get(before)!.end, piece.start));
      list.push(...atoms);
    }
    return list;
  }

  const whole = row([]);
  return { row: mark(whole, 0, text.length), spans };
}
