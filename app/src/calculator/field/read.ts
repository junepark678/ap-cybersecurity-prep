import { ENDLESS, isEndless } from '../functions';
import { KEPT } from '../kept';
import { isCall, nameLength, NO_NAMES, rowNames, type Names } from '../names';
import { box, char, chars, factorStart, isFunction, isWord, stands, STRUCTURES, word, WORDY, type Atom, type Box, type Row, type Spans } from './tree';

interface Piece { readonly kind: 'number' | 'name' | 'kept' | 'sign'; readonly text: string; readonly start: number; readonly end: number; readonly apart: boolean }

const PIECE = /(\s+)|((?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(<=|>=|[^])/uy;

function split(text: string, names: Names): Piece[] {
  const list: Piece[] = [];
  let apart = false;
  for (let start = 0; start < text.length;) {
    KEPT.lastIndex = PIECE.lastIndex = start;
    const kept = KEPT.exec(text)?.[0];
    if (kept) {
      list.push({ kind: 'kept', text: kept, start, end: start += kept.length, apart });
      apart = false;
      continue;
    }
    const match = PIECE.exec(text)!;
    if (match[3] === 'log10' && text[start + 5] === '(') {
      // As other tools write a logarithm to the base 10.
      const [low, end] = [start + 3, start + 5];
      list.push({ kind: 'name', text: 'log', start, end: low, apart }, { kind: 'sign', text: '_', start: low, end: low, apart: false }, { kind: 'number', text: '10', start: low, end, apart: false });
      apart = false;
      start = end;
      continue;
    }
    const base = match[3]?.[0] === '_' && list[list.length - 1]?.text === 'log' && !apart;
    const cube = match[3] === CUBE_ROOT && text[start + CUBE_ROOT.length] === '(' && !names.has(CUBE_ROOT);
    const name = cube ? CUBE_ROOT : match[3] && !base ? match[3].slice(0, nameLength(match[3], names)) : '';
    const piece = base ? '_' : name && !isFunction(name) ? name + PRIMES.exec(text.slice(start + name.length))![0] : name || match[0];
    const end = start + piece.length;
    if (match[1]) apart = true;
    else {
      list.push({ kind: match[2] ? 'number' : match[3] && !base ? 'name' : 'sign', text: piece, start, end, apart });
      apart = false;
    }
    start = end;
  }
  return list;
}

const SIGNS: Readonly<Record<string, string>> = { '<=': '≤', '>=': '≥' };
const PRIMES = /^'*/;
/** Not a name of the engine's: it is drawn as a root with a 3. */
const CUBE_ROOT = 'cbrt';
const ENDS = ['+', '-', '*', '=', '<', '>', '<=', '>=', ',', ':', ')', '}'];

/**
 * A line of the engine's text as a tree, grouped as the parser groups it. It never fails: what the parser would refuse is
 * kept as it stands. `spans` says where each atom and each row was in the text. `names` are those that the rows define.
 * `byHand` takes `sin x` and `log_2 8` for calls, as they are taken when they are typed.
 */
export function read(text: string, names: Names = NO_NAMES, byHand = false): { readonly row: Row; readonly spans: Spans } {
  const known = rowNames(text, names);
  const pieces = split(text, known);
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
    if (piece.text === 'log' && next('_')) {
      const start = pieces[at]!.start;
      at += 1;
      const first = pieces[at];
      const base = first?.kind === 'number' || first?.kind === 'name' || first?.kind === 'kept' || next('(') ? bare(one(), here()) : slot([], here());
      return [mark(word('log'), piece.start, piece.end), mark(box('sub', [base]), start, pieces[at - 1]!.end), ...argument()];
    }
    if (piece.text === CUBE_ROOT) {
      const inside = one()[0] as Box;
      const three = mark(chars('3').map(atom => mark(atom, piece.start, piece.end)), piece.start, piece.end);
      return [mark(box('root', [three, inside.slots[0]!]), piece.start, pieces[at - 1]!.end)];
    }
    const low = piece.text.indexOf('_');
    if (low > 0) {
      const base = piece.text.slice(0, low);
      const plain = piece.text.replace(/'+$/, '');
      const [end, primes] = [piece.start + plain.length, letters(piece, plain.length)];
      const inner = letters({ ...piece, text: plain }, low + 1);
      const sub = mark(box('sub', [mark(inner, piece.start + low + 1, end)]), piece.start + low, end);
      const head = isWord(base) ? [mark(word(base), piece.start, piece.start + low)] : letters({ ...piece, text: base });
      return [...head, sub, ...primes];
    }
    if (isEndless(piece.text)) return [mark(word(ENDLESS), piece.start, piece.end)];
    if (!isWord(piece.text)) return letters(piece);
    const structure = STRUCTURES[piece.text];
    const drawn = mark(word(piece.text), piece.start, piece.end);
    if (!structure && byHand && isFunction(piece.text)) {
      const raised = next('^') ? one() : [];
      return [drawn, ...raised, ...argument()];
    }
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
    const count = structure.order.length;
    const calculus = structure.kind === 'integral' || structure.kind === 'derivative';
    const letter = calculus && slots.length === count + 1 ? /^[A-Za-z]+$/.exec(text.slice(commas.length ? spans.get(commas[count - 1]!)!.end : 0, closed ? end - 1 : end).trim())?.[0] : undefined;
    if (letter) slots.pop();
    if (structure.kind === 'derivative' && slots.length === 1) slots.push(slot([], closed ? end - 1 : end));
    if (slots.length === count) {
      const placed: Row[] = [];
      structure.order.forEach((to, index) => { placed[to] = slots[index]!; });
      const said = letter && { letter, used: stands({ t: structure.kind, slots: placed }, letter, known) || undefined };
      return [mark(box(structure.kind, placed, said || undefined), piece.start, end)];
    }
    // Too few or too many arguments: the call as it is written.
    const inside = slots.flatMap((atoms, index) => (index ? [commas[index - 1]!, ...atoms] : [...atoms]));
    return [drawn, mark(box('paren', [slot(inside, open.end)], closed ? undefined : { soft: true }), open.start, end)];
  }

  /** What a function without parentheses is of: a product, up to the next sign or function. */
  function argument(): Atom[] {
    if (!byHand || at >= pieces.length || next('(') || ENDS.filter(sign => sign !== '-').some(next)) return [];
    const start = here();
    const signed = next('-') ? one() : [];
    const inside = [...signed, ...row(ENDS, true)];
    return inside.length ? [mark(box('paren', [slot(inside, start)]), start, pieces[at - 1]!.end)] : [];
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
    list.push(...one());
    if (piece.kind === 'name' && next('(') && isCall(piece.text, known, pieces[at]!.apart)) list.push(paren());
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
    if (piece.kind === 'kept') { at += 1; return [mark(word(piece.text), piece.start, piece.end)]; }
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

  function row(stops: readonly string[], factor = false): Atom[] {
    const list: Atom[] = [];
    while (at < pieces.length && !stops.some(next)) {
      const piece = pieces[at]!;
      if (factor && list.length && piece.kind === 'name' && isFunction(piece.text)) break;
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
      const start = at;
      const last = pieces[start - 1];
      const atoms = one();
      // ` (1/2)` after an operand is a fraction without parentheses: `print` writes it so.
      const only = atoms[0]?.t === 'paren' && !atoms[0].soft && atoms[0].slots[0]!.length === 1 ? atoms[0].slots[0]![0]! : undefined;
      if (piece.apart && piece.text === '(' && only?.t === 'frac' && before && !(before.t === 'char' && !WORDY.test(before.c) && before.c !== '!')
        && !(before.t === 'word' && isFunction(before.name)) && !(last?.kind === 'name' && isCall(last.text, known, true))) {
        list.push(mark(only, spans.get(atoms[0]!)!.start, spans.get(atoms[0]!)!.end));
        continue;
      }
      // A space says something only where two names or numbers would become one, as in `x y`, `2 3` and `2 e`.
      const first = atoms[0];
      const parted = piece.text === '(' && last?.kind === 'name' && isCall(last.text, known) && !isCall(last.text, known, true);
      if (piece.apart && parted) list.push(mark(char(' '), last.end, piece.start));
      else if (piece.apart && before?.t === 'char' && WORDY.test(before.c) && first?.t === 'char' && WORDY.test(first.c)
        && !(pieces[at - 2]?.kind === 'number' && /[A-DF-Za-df-z_]/.test(first.c)))
        list.push(mark(char(' '), spans.get(before)!.end, piece.start));
      list.push(...atoms);
    }
    return list;
  }

  const whole = row([]);
  return { row: mark(whole, 0, text.length), spans };
}
