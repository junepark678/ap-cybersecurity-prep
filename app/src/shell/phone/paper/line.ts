// A line of the scratch paper (#721): what the learner typed, key by key, and how it is written by hand. The paper
// never computes, checks or completes anything: a line is read only to be drawn, as the formulas of the question
// are, and it never reaches the calculator's engine. It is the paper's own small model and not the calculator's
// field: a line holds ink between what is typed, signs that stand alone (an integral with no bounds, a bar with two,
// an arrow), and it is written from left to right with one thumb, with no caret to steer through boxes.
import type { MathNode } from '../../../content/math';

/** Strokes written with a finger: each a run of x, y in the units of the line, whose baseline is y = 0. */
export interface Ink { readonly ink: readonly (readonly number[])[] }
/** One key: a digit, a letter, a sign, a name such as `ln`, or one of the marks below. Or ink. */
export type Token = string | Ink;
export type Line = readonly Token[];

/** Raises what follows, lowers it, and ends either. */
export const UP = '^', DOWN = '_', OUT = '›';
/** A fraction of what stands before it over what follows; a root over what follows. */
export const OVER = '/', ROOT = '√';
/** Keeps two things apart that would read as one: `2` and `1/x`. It is not drawn. */
export const APART = ' ';
/**
 * Around what a slot of a fraction, a root or a raised place holds, once the caret was put into it (`mend.ts`): it says
 * where the slot ends, so that anything can be written there. Drawn only where the slot is gone.
 */
export const OPEN = '⟮', SHUT = '⟯';
/** A slash that stays a slash. */
export const SLASH = '∕';
export const PRIME = '′';

export const isInk = (token: Token | undefined): token is Ink => typeof token === 'object';

const RELATIONS = new Set(['=', '→', '<', '>', '≤', '≥', '≠', '≈', ':', '←', '⇒', '⇔', '≡', '∼', '∝', '∈', '⊥', '∥']);
const BINARY = new Set(['+', '−', '·', '×', '÷', '±', '∓']);
const PUNCT = new Set([',', ';', '…', '⋯']);
const SIGNS = new Set(['+', '−', '±', '∓']);
/** Whether its bounds stand under and over it. */
const LARGE: Readonly<Record<string, boolean>> = { '∫': false, '∑': true, '∏': true };
const FENCES: Readonly<Record<string, string>> = { '(': ')', '[': ']', '⟨': '⟩', '{': '}', '⌊': '⌋', '⌈': '⌉', [OPEN]: SHUT };
const CLOSERS = new Set(Object.values(FENCES));
const BAR = '|';
const UNDER = new Set(['lim', 'max', 'min']);
const POSTFIX = new Set(['°', '%', '!']);
const DIGIT = /^[0-9.]$/, WORD = /^[A-Za-z]{2,}$/, LETTER = /^[A-Za-zα-ω]$/;
export const GAP = '□';

export const isDigit = (token: Token | undefined): boolean => typeof token === 'string' && DIGIT.test(token);
export const isOperator = (token: Token | undefined): boolean => typeof token === 'string' && (RELATIONS.has(token) || BINARY.has(token) || PUNCT.has(token) || token === SLASH);
const isWord = (token: Token): boolean => typeof token === 'string' && WORD.test(token);
/** What bounds are given to: an integral, a sum, a limit. */
export const takesBounds = (token: Token | undefined): boolean => typeof token === 'string' && (token in LARGE || UNDER.has(token));

/** A piece of a line: what one tap on an older line repeats. */
export interface Piece {
  /** Null for ink. */
  readonly node: MathNode | null;
  readonly ink?: Ink;
  /** The tokens it was read from. */
  readonly from: number;
  readonly to: number;
  /** A sign between two things, which has room around it. */
  readonly operator: boolean;
}

/** Where the end of a line is, when that is inside something raised or lowered, or under a root. */
export interface Inside {
  readonly way: 'raised' | 'lowered' | 'under';
  /** Nothing is in it yet. */
  readonly empty: boolean;
  /** It is a bound of an integral, a sum, a limit or a bar, which may hold anything. */
  readonly bound: boolean;
  /** A lower bound of something that takes an upper one too. */
  readonly more: boolean;
  /** Where its mark stands in the line. */
  readonly from: number;
}

/** A place in a line that holds part of it: over and under the line of a fraction, under a root, raised, lowered. */
export interface Slot {
  readonly kind: 'top' | 'low' | 'under' | 'raised' | 'lowered';
  /** The tokens it holds: `from` to `to`, where the mark that ends it stands or would stand. */
  readonly from: number;
  readonly to: number;
  /** A bound, which holds anything up to its end. */
  readonly bound: boolean;
  /** It is one group in parentheses: they are not drawn, and say where it ends. */
  readonly grouped: boolean;
  /** `OUT` ends it. */
  readonly ended: boolean;
  /** A lower bound of something that takes an upper one too. */
  readonly more: boolean;
}
/** Where what is drawn came from: the tokens of a letter, a number, a sign; both of a pair of parentheses. */
export type Origin = readonly [from: number, to: number];
export interface Reading {
  readonly pieces: readonly Piece[];
  readonly slots: readonly Slot[];
  readonly origins: ReadonlyMap<MathNode, Origin>;
  /** The same for the parentheses that are drawn with what is between them: where they stand, -1 for one that is not there. */
  readonly fences: ReadonlyMap<MathNode, Origin>;
  /** Innermost first. */
  readonly inside: readonly Inside[];
}

interface Item { node: MathNode | null; ink?: Ink; from: number; to: number; kind: 'operator' | 'sign' | 'operand' | 'large' | 'ink' | 'apart' }
type Base = 'e' | 'bound' | 'under' | 'other';
interface Atom { node: MathNode; to: number; base: Base; /** What its parentheses hold, where they can be left out. */ group?: MathNode; kind: Item['kind'] }

const row = (nodes: readonly MathNode[]): MathNode => nodes.length === 1 ? nodes[0] : { t: 'row', items: [...nodes] };
const role = (sign: string): 'rel' | 'bin' | 'punct' | 'ord' => RELATIONS.has(sign) ? 'rel' : BINARY.has(sign) ? 'bin' : PUNCT.has(sign) ? 'punct' : 'ord';

/**
 * Reads a line as it is written by hand. Nothing in it is ever wrong: a fraction with nothing under it has a gap
 * there, a parenthesis that is not closed stays open, and a sign with nothing around it stands alone.
 */
export function read(line: Line): Reading {
  const n = line.length;
  const inside: Inside[] = [];
  const slots: Slot[] = [];
  const origins = new Map<MathNode, Origin>(), fences = new Map<MathNode, Origin>();
  /** A letter, a number or a sign with where it came from. */
  const leaf = (node: MathNode, from: number, to = from + 1): MathNode => { origins.set(node, [from, to]); return node; };
  /** An empty place, before the token at `at`. */
  const gap = (at: number): MathNode => leaf({ t: 'mi', text: GAP }, at, at);
  /** One group in parentheses is all of the slot. */
  const whole = (from: number, to: number): boolean => {
    const close = FENCES[text(from) ?? ''];
    if ((text(from) !== '(' && text(from) !== OPEN) || line[to - 1] !== close) return false;
    let depth = 0;
    for (let at = from; at < to; at += 1) {
      if (line[at] === line[from]) depth += 1; else if (line[at] === close && (depth -= 1) === 0) return at === to - 1;
    }
    return false;
  };
  const slot = (kind: Slot['kind'], from: number, to: number, more: Partial<Slot> = {}): void => { slots.push({ kind, from, to, bound: false, ended: false, more: false, grouped: whole(from, to), ...more }); };
  const text = (at: number): string | null => { const token = line[at]; return typeof token === 'string' ? token : null; };
  /** Something can begin here that a fraction, a root or an exponent takes. */
  const begins = (at: number, stop: (token: string) => boolean): boolean => {
    const token = text(at);
    return token !== null && !isOperator(token) && !CLOSERS.has(token) && ![OVER, OUT, UP, DOWN, APART, PRIME].includes(token) && !POSTFIX.has(token) && !stop(token);
  };
  const never = (): boolean => false;
  /** How many things at the end of `top` are a d with its letter, or a d alone: `dy`, `d²y`, `d`. */
  const differential = (top: readonly Item[]): number => {
    const is = (item: Item | undefined, letter: RegExp): boolean => {
      const node = item?.node?.t === 'scripts' ? item.node.base : item?.node;
      return node?.t === 'mi' && letter.test(node.text);
    };
    const end = top.length - 1;
    return is(top[end - 1], /^d$/) && is(top[end], LETTER) ? 2 : is(top[end], /^d$/) ? 1 : 0;
  };

  function sequence(at: number, stop: (token: string) => boolean): { items: Item[]; to: number } {
    const items: Item[] = [];
    while (at < n) {
      const token = line[at];
      // Ink stands on the line itself: what was opened before it goes on behind it, and is closed there by its own sign.
      if (isInk(token)) { if (stop !== never) break; items.push({ node: null, ink: token, from: at, to: at += 1, kind: 'ink' }); continue; }
      if (stop(token)) break;
      const last = items[items.length - 1];
      if (token === OUT) { if (last) last.to = at + 1; at += 1; continue; }
      if (token === APART) { items.push({ node: null, from: at, to: at += 1, kind: 'apart' }); continue; }
      if (isOperator(token)) {
        // A minus after ink: nobody can tell whether the finger wrote a letter or a relation, so it is set as a sign, close to what follows.
        const sign = SIGNS.has(token) && (!last || last.kind === 'operator' || last.kind === 'sign' || last.kind === 'large' || last.kind === 'apart' || (last.kind === 'ink' && token === '−'));
        const node = leaf({ t: 'mo', text: token === SLASH ? '/' : token, role: role(token) }, at);
        // Alone in a row, a sign is set close to what it signs.
        items.push({ node: sign ? { t: 'row', items: [node] } : node, from: at, to: at += 1, kind: sign ? 'sign' : 'operator' });
        continue;
      }
      if (token === OVER) {
        const top: Item[] = [];
        while (items.length && items[items.length - 1].kind === 'operand' && !(top.length && line[at - 1] === SHUT)) top.unshift(items.pop()!);
        const own = differential(top);
        // A sign right after the slash belongs to what stands under the line, as one in an exponent does.
        const first = text(at + 1), sign = first !== null && SIGNS.has(first) && !stop(first) ? leaf({ t: 'mo', text: first, role: 'bin' }, at + 1) : null;
        const start = sign ? at + 2 : at + 1;
        let low: { node: MathNode; to: number } | null = begins(start, stop) ? power(start, stop, !sign) : null;
        // dy/dx: the d and its letter are one piece, under the line and over it. What stands before them is beside the fraction.
        if (own && (!low || line[at + 1] === 'd')) {
          if (low && LETTER.test(text(low.to) ?? '') && !stop(text(low.to)!)) {
            const letter = power(low.to, stop, false);
            low = { node: row([low.node, letter.node]), to: letter.to };
          }
          items.push(...top.splice(0, top.length - own));
        }
        if (sign) low = { node: low ? row([sign, low.node]) : sign, to: low?.to ?? start };
        const only = top.length === 1 ? top[0].node : null;
        const above = only?.t === 'fenced' && only.open === '(' && only.close === ')' ? only.body : top.length ? row(top.map(item => item.node!)) : gap(at);
        const from = top[0]?.from ?? at, to = low?.to ?? at + 1;
        slot('top', from, at);
        slot('low', at + 1, to);
        items.push({ node: { t: 'frac', num: above, den: low?.node ?? gap(at + 1) }, from, to: at = to, kind: 'operand' });
        continue;
      }
      if (CLOSERS.has(token) || token === UP || token === DOWN || token === PRIME || POSTFIX.has(token)) {
        // With nothing to close, to raise or to mark: as it stands.
        const shown = token === UP || token === DOWN ? scripted(gap(at), at, stop) : scripted(leaf({ t: 'mo', text: token === SHUT ? ')' : token, role: CLOSERS.has(token) ? 'fence' : 'ord' }, at), at + 1, stop);
        items.push({ node: shown.node, from: at, to: at = shown.to, kind: 'operand' });
        continue;
      }
      const found = power(at, stop, false);
      items.push({ node: found.node, from: at, to: at = found.to, kind: found.kind });
    }
    return { items, to: at };
  }

  /** What is raised or lowered from `at`, the mark itself. */
  function scope(at: number, base: Base, stop: (token: string) => boolean): { node: MathNode; to: number } {
    const way = line[at] === UP ? 'raised' : 'lowered';
    const nodes: MathNode[] = [];
    let to = at + 1;
    if (base === 'bound' || base === 'under') {
      const held = sequence(to, token => token === OUT);
      for (const item of held.items) if (item.node) nodes.push(item.node);
      to = held.to;
    } else {
      const sign = text(to);
      if (sign !== null && SIGNS.has(sign)) { nodes.push(leaf({ t: 'mo', text: sign, role: 'bin' }, to)); to += 1; }
      // After e everything up to the next sign is raised; after another base, one number, letter or group is.
      // A function is raised where it comes first, `e^(sin x)`, and stands beside the power after something.
      const held: Atom[] = [];
      let named = true;
      const ends = (token: string): boolean => stop(token) || (base === 'e' && (token === 'd' || token === 'e' || token in LARGE || UNDER.has(token) || (isWord(token) && !named)));
      while (begins(to, ends)) {
        named = isWord(line[to]);
        held.push(base === 'e' ? power(to, ends, false) : atom(to, stop));
        to = held[held.length - 1].to;
        if (base !== 'e') break;
      }
      // One group alone needs no parentheses up there.
      nodes.push(...(held.length === 1 && held[0].group ? [held[0].group] : held.map(found => found.node)));
    }
    const closed = line[to] === OUT;
    const open = !closed && to === n;
    slot(way, at + 1, to, { bound: base === 'bound' || base === 'under', ended: closed, more: base === 'bound' && way === 'lowered' });
    if (open) {
      inside.push({ way, empty: to === at + 1, bound: base === 'bound' || base === 'under', more: base === 'bound' && way === 'lowered', from: at });
    }
    return { node: nodes.length ? row(nodes) : gap(at + 1), to: closed ? to + 1 : to };
  }

  /** `node` with what is raised and lowered from `at` on. */
  function scripted(node: MathNode, at: number, stop: (token: string) => boolean, base: Base = 'other'): { node: MathNode; to: number; marked: boolean } {
    let sub: MathNode | undefined, sup: MathNode | undefined, primes: number[] = [], marked = false;
    const done = (): MathNode => {
      const marks = primes.map(from => leaf({ t: 'mo', text: PRIME, role: 'ord' }, from));
      const raised = marks.length ? row([...marks, ...(sup ? [sup] : [])]) : sup;
      return sub || raised ? { t: 'scripts', base: node, ...(sub ? { sub } : {}), ...(raised ? { sup: raised } : {}) } : node;
    };
    for (;;) {
      const token = line[at];
      if (token === PRIME && !sup) { primes.push(at); at += 1; marked = true; continue; }
      if (token !== UP && token !== DOWN) break;
      // A second one is of the whole.
      if (token === UP ? sup : sub) { node = done(); sub = sup = undefined; primes = []; base = 'other'; }
      const held = scope(at, base, stop);
      if (token === UP) sup = held.node; else sub = held.node;
      at = held.to;
      marked = true;
    }
    return { node: done(), to: at, marked };
  }

  function atom(at: number, stop: (token: string) => boolean): Atom {
    const token = line[at] as string;
    if (DIGIT.test(token)) {
      let to = at;
      while (to < n && isDigit(line[to])) to += 1;
      return { node: leaf({ t: 'mn', text: line.slice(at, to).join('') }, at, to), to, base: 'other', kind: 'operand' };
    }
    const close = FENCES[token];
    if (close) {
      const held = sequence(at + 1, inner => inner === close);
      const closed = line[held.to] === close;
      const plain = token === '(' || token === OPEN;
      const inner = held.items.length || !plain ? row(held.items.flatMap(item => item.node ? [item.node] : [])) : gap(at + 1);
      const node: MathNode = { t: 'fenced', open: plain ? '(' : token, close: !closed ? '' : plain ? ')' : close, body: held.items.length ? inner : row([]) };
      fences.set(node, [at, closed ? held.to : -1]);
      return { node, to: closed ? held.to + 1 : held.to, base: 'other', kind: 'operand', ...(closed && plain ? { group: inner } : {}) };
    }
    if (token === BAR) {
      // A bar with bounds is where something is taken between them; two bars hold what is between.
      if (line[at + 1] === UP || line[at + 1] === DOWN) return { node: leaf({ t: 'mo', text: BAR, role: 'ord' }, at), to: at + 1, base: 'bound', kind: 'operand' };
      const held = sequence(at + 1, inner => inner === BAR);
      const closed = line[held.to] === BAR;
      const node: MathNode = { t: 'fenced', open: BAR, close: closed ? BAR : '', body: row(held.items.flatMap(item => item.node ? [item.node] : [])) };
      fences.set(node, [at, closed ? held.to : -1]);
      return { node, to: closed ? held.to + 1 : held.to, base: 'other', kind: 'operand' };
    }
    if (token === ROOT) {
      const grouped = line[at + 1] === '(' || line[at + 1] === OPEN;
      const held: Atom[] = [];
      let to = at + 1;
      // As under the line of a fraction, a group says where it ends. Without one all that is multiplied stands under the
      // root, up to a function, an e or the d of dx.
      const ends = (token: string): boolean => stop(token) || (held.length > 0 && (token === 'd' || token === 'e' || token in LARGE || isWord(token)));
      while (begins(to, ends) && !(grouped && held.length)) {
        held.push(power(to, ends, held.length === 0 && grouped));
        to = held[held.length - 1].to;
      }
      const closed = !grouped && held.length > 0 && line[to] === OUT;
      slot('under', at + 1, to, { ended: closed });
      if (!grouped && held.length && !closed && to === n) inside.push({ way: 'under', empty: false, bound: false, more: false, from: at });
      return { node: { t: 'sqrt', body: held.length ? row(held.map(found => found.node)) : gap(at + 1) }, to: closed ? to + 1 : to, base: 'other', kind: 'operand' };
    }
    if (token in LARGE) return { node: leaf({ t: 'mo', text: token, role: 'large', limits: LARGE[token] }, at), to: at + 1, base: 'bound', kind: 'large' };
    // A limit is not part of the top of a fraction that follows it, as an integral is not.
    if (WORD.test(token)) return { node: leaf({ t: 'fn', name: token, limits: UNDER.has(token) }, at), to: at + 1, base: UNDER.has(token) ? 'under' : 'other', kind: UNDER.has(token) ? 'large' : 'operand' };
    return { node: leaf({ t: 'mi', text: token }, at), to: at + 1, base: token === 'e' ? 'e' : 'other', kind: 'operand' };
  }

  /** One thing with all that is raised, lowered and marked on it. `bare`: its parentheses are left out where nothing is on them. */
  function power(at: number, stop: (token: string) => boolean, bare: boolean): Atom {
    const found = atom(at, stop);
    const held = scripted(found.node, found.to, stop, found.base);
    // What follows the marks on a large sign is still its own.
    let to = held.to;
    while (text(to) !== null && POSTFIX.has(text(to)!)) to += 1;
    const after: MathNode[] = line.slice(held.to, to).map((sign, k) => leaf({ t: 'mo', text: sign as string, role: 'ord' }, held.to + k));
    const group = held.marked || after.length ? undefined : found.group;
    const node = bare && group ? group : held.node;
    return { node: after.length ? row([node, ...after]) : node, to, base: found.base, kind: found.kind, ...(group ? { group } : {}) };
  }

  const { items } = sequence(0, never);
  const pieces: Piece[] = [];
  let from: number | null = null;
  for (const item of items) {
    // What keeps two things apart goes with the one after it.
    if (item.kind === 'apart') { from ??= item.from; continue; }
    pieces.push({ node: item.node, ...(item.ink ? { ink: item.ink } : {}), from: from ?? item.from, to: item.to, operator: item.kind === 'operator' });
    from = null;
  }
  return { pieces, slots, origins, fences, inside };
}

// ---- Writing ----------------------------------------------------------------------------------------------------------

export const last = (line: Line): Token | undefined => line[line.length - 1];

/** Where the exponent of an e that ends the line begins, while it holds nothing but a minus. -1 where there is none. */
function unraised(line: Line): number {
  const at = line.length - (last(line) === '−' ? 2 : 1);
  return line[at] === UP && line[at - 1] === 'e' ? at : -1;
}
/** The line without an exponent of e that nothing was written in: the letter is then the number. */
export function ended(line: Line): Line {
  const at = unraised(line);
  return at < 0 ? line : [...line.slice(0, at), ...line.slice(at + 1)];
}
/** The exponent that e came with, and nothing in it yet. */
export const waits = (line: Line): boolean => last(line) === UP && line[line.length - 2] === 'e';
export const isSign = (token: Token | undefined): boolean => typeof token === 'string' && SIGNS.has(token);
/** What cannot begin an exponent after e: it stands beside the letter. A minus can. */
const beside = (token: Token, next: Token | undefined, signed: boolean): boolean => isInk(token) || (token === '−' ? signed : isOperator(token))
  || token === OVER || token === PRIME || token === 'd' || token === 'e' || POSTFIX.has(token) || CLOSERS.has(token) || token in LARGE || UNDER.has(token) || (token === BAR && next === DOWN);

/** One key at the end of the line. e comes with its exponent: a second tap leaves the letter plain. */
export function put(line: Line, ...tokens: Token[]): Line {
  const at = unraised(line), signed = last(line) === '−';
  if (at < 0 || !beside(tokens[0], tokens[1], signed)) return [...line, ...tokens];
  return !signed && tokens.length === 2 && tokens[0] === 'e' && tokens[1] === UP ? ended(line) : [...ended(line), ...tokens];
}

/** The line ends in something that the next thing would multiply. */
export function standsAlone(line: Line): boolean {
  const end = last(line);
  return end !== undefined && !isInk(end) && !isOperator(end) && !(end in FENCES) && ![UP, DOWN, OVER, ROOT, APART].includes(end);
}

/**
 * A piece that is repeated from another line, or from the question. It stays closed: what follows it does not slip
 * into its exponent. It stands apart from what is before it where the two would read as one: a number after a
 * number, and a fraction, which would take what stands before it as its top.
 */
export function repeat(line: Line, piece: Line): Line {
  const open = read(piece).inside.length;
  const closed = [...piece, ...Array.from({ length: open }, () => OUT)];
  // Under a slash or a root, and raised, a fraction is one thing.
  if (piece.includes(OVER) && [OVER, ROOT, UP].includes(last(line) as string)) return [...line, '(', ...closed, ')'];
  const apart = standsAlone(line) && (piece.includes(OVER) || (isDigit(last(line)) && isDigit(piece[0]))) && piece[0] !== APART;
  return apart ? [...line, APART, ...closed] : put(line, ...closed);
}

/** Takes back the last key. Null where there is none. */
export function back(line: Line): Line | null {
  if (!line.length) return null;
  const end = last(line);
  if (isInk(end)) return end.ink.length > 1 ? [...line.slice(0, -1), { ink: end.ink.slice(0, -1) }] : line.slice(0, -1);
  let cut = 1;
  // A mark that only ends something, or keeps two things apart, goes with the key before it.
  while (cut < line.length && (line[line.length - cut] === OUT || line[line.length - cut] === APART)) cut += 1;
  // e came with its exponent.
  if (line[line.length - cut] === UP && line[line.length - cut - 1] === 'e') cut += 1;
  return line.slice(0, line.length - cut);
}

/** What is raised or lowered at the end of the line, the innermost of it. A root is left by the next sign, and not by the key. */
const script = (line: Line): Inside | undefined => read(line).inside.find(({ way }) => way !== 'under');

/** What the key for raising does now: it raises, gives bounds to the sign before it, or leaves what is raised or lowered. */
export function raising(line: Line): 'raise' | 'bounds' | 'leave' | 'none' {
  if (unraised(line) >= 0) return 'leave';
  const innermost = script(line);
  if (innermost) return innermost.empty && !(innermost.bound && innermost.way === 'raised') ? 'none' : 'leave';
  const end = last(line);
  if (end === undefined || isInk(end)) return 'none';
  if (takesBounds(end)) return 'bounds';
  return isOperator(end) || end in FENCES || end === ROOT || end === OVER || end === APART ? 'none' : 'raise';
}

/** The key for raising. A lower bound that is left leads to the upper one, and an upper one that is left empty goes. */
export function raise(line: Line): Line {
  const way = raising(line);
  if (way === 'raise') return [...line, UP];
  if (way === 'bounds') return [...line, DOWN];
  if (way === 'none') return line;
  if (unraised(line) >= 0) return ended(line);
  const innermost = script(line)!;
  if (innermost.empty) return line.slice(0, -1);
  // What was opened in it is closed with it.
  let open = 0;
  for (const token of line.slice(innermost.from + 1)) open += token === '(' ? 1 : token === ')' ? -1 : 0;
  const whole = [...line, ...Array.from({ length: Math.max(0, open) }, () => ')')];
  const roots = read(whole).inside.findIndex(({ way }) => way !== 'under');
  const closed = [...whole, ...Array.from({ length: roots + 1 }, () => OUT)];
  return innermost.more ? [...closed, UP] : closed;
}

/** What a parenthesis follows as the name of its function: `f(`, `g′(`, `ln(`. */
const NAMED = /^(?:[fghFGH]|[a-z]{2,})$/;
function named(line: Line): boolean {
  let at = line.length - 1;
  while (at > 0 && line[at] === PRIME) at -= 1;
  const token = line[at];
  return typeof token === 'string' && NAMED.test(token);
}
/**
 * The key for parentheses: it closes one that is open and holds something, and opens one otherwise. After the name
 * of a function it opens one, as in `f(g(x))`. A flick from the key writes the one or the other outright.
 */
export function bracket(line: Line): Line {
  let open = 0;
  for (const token of line) open += token === '(' ? 1 : token === ')' ? -1 : 0;
  const end = last(line);
  // What waits for something to stand after it (a sign, a root, a fraction's line, a raised place) is given a parenthesis to open.
  const waits = isOperator(end) || end === ROOT || end === OVER || end === UP || end === DOWN;
  return [...line, open > 0 && end !== '(' && !waits && !named(line) ? ')' : '('];
}

/** Whether it stands taller than a letter: a fraction, a sum's sign, a table, or something that holds one. */
export function tall(node: MathNode): boolean {
  switch (node.t) {
    case 'frac': case 'binom': case 'table': return true;
    case 'mo': return node.role === 'large';
    case 'row': return node.items.some(tall);
    case 'sqrt': return tall(node.body);
    case 'scripts': return tall(node.base);
    case 'fenced': return tall(node.body);
    case 'accent': return tall(node.base);
    default: return false;
  }
}
/**
 * A formula as the paper draws it. Parentheses around what is a letter high are a letter high and stand close to
 * it, as the question's do; around a fraction they grow with it. `moved` hears of what it made anew, and from what.
 */
export function drawn(node: MathNode, moved?: (made: MathNode, from: MathNode, side?: 'open' | 'close') => void): MathNode {
  const inner = (part: MathNode): MathNode => drawn(part, moved);
  switch (node.t) {
    case 'row': return { ...node, items: node.items.map(inner) };
    case 'frac': return { ...node, num: inner(node.num), den: inner(node.den) };
    case 'sqrt': return { ...node, body: inner(node.body) };
    case 'scripts': return { ...node, base: inner(node.base), ...(node.sub ? { sub: inner(node.sub) } : {}), ...(node.sup ? { sup: inner(node.sup) } : {}) };
    case 'fenced': {
      const body = inner(node.body);
      if (tall(body)) { const made: MathNode = { ...node, body }; moved?.(made, node); return made; }
      const fence = (text: string, side: 'open' | 'close'): MathNode[] => { if (!text) return []; const made: MathNode = { t: 'mo', text, role: 'fence' }; moved?.(made, node, side); return [made]; };
      return { t: 'row', items: [...fence(node.open, 'open'), ...(body.t === 'row' ? body.items : [body]), ...fence(node.close, 'close')] };
    }
    default: return node;
  }
}

/**
 * The rest of the line above, from the equals sign that this line has come to: an empty line takes all of it, a line
 * that ends in its first equals sign what follows the first one above, and so on.
 */
export function same(above: Line, line: Line): Line {
  if (!line.length) return [...above];
  const signs = line.filter(token => token === '=').length;
  let seen = 0, from = -1;
  above.forEach((token, at) => { if (token === '=' && seen++ === signs && from < 0) from = at; });
  if (last(line) === '=') from = above.lastIndexOf('=') + 1;
  return from < 0 ? line : put(line, ...above.slice(from));
}
