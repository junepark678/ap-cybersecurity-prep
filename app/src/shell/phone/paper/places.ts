// Where the caret of the paper's line stands on the screen, and which place in the line a finger means (#721). The
// renderer's signs are met with the tokens they were written from: both are walked in the order they are written in.
import type { MathNode } from '../../../content/math';
import { APART, drawn, isInk, OUT, SHUT, type Line, type Origin, type Reading, type Slot } from './line';

/** A sign on the screen, and the tokens it was written from. */
interface Mark { readonly element: Element; readonly origin: Origin }
/** Where the caret stands, in the row's own px, and how large its letters are. */
export interface Stand { readonly left: number; readonly middle: number; readonly size: number }
/** A place in the line, and what the finger was on. Null: beside all that the line holds there. */
export interface Aim { readonly offset: number; readonly on: Origin | null }

const LEAVES = 'mi, mn, mo, mtext';
const APPLIES = '⁡';
const isPrime = (node: MathNode): boolean => node.t === 'mo' && node.text === '′';
const items = (node: MathNode): readonly MathNode[] => node.t === 'row' ? node.items : [node];

/** The signs of a formula in the order the renderer draws them. */
function signs(node: MathNode, open: ReadonlyMap<MathNode, Origin>, origins: ReadonlyMap<MathNode, Origin>, into: (Origin | null)[]): void {
  const go = (part: MathNode): void => signs(part, open, origins, into);
  switch (node.t) {
    case 'row': node.items.forEach(go); return;
    case 'frac': go(node.num); go(node.den); return;
    case 'sqrt': go(node.body); return;
    case 'scripts': {
      go(node.base);
      const raised = node.sup ? items(node.sup) : [], rest = raised.findIndex(item => !isPrime(item));
      const primes = rest < 0 ? raised.length : rest;
      raised.slice(0, primes).forEach(go);
      if (node.sub) go(node.sub);
      raised.slice(primes).forEach(go);
      return;
    }
    case 'fenced': {
      const [from, to] = open.get(node) ?? [-1, -1];
      if (node.open) into.push(from < 0 ? null : [from, from + 1]);
      go(node.body);
      if (node.close) into.push(to < 0 ? null : [to, to + 1]);
      return;
    }
    case 'space': return;
    default: into.push(origins.get(node) ?? null);
  }
}

/** The signs of a line that stand in `row`, piece by piece. */
export function marks(row: Element, line: Line, reading: Reading): Mark[] {
  const all: Mark[] = [];
  const boxes = [...row.querySelectorAll('.PaperPiece')];
  reading.pieces.forEach((piece, k) => {
    const box = boxes[k];
    if (!box) return;
    if (!piece.node) {
      const at = line.findIndex((token, place) => place >= piece.from && isInk(token)), element = box.querySelector('svg');
      if (element) all.push({ element, origin: [at, at + 1] });
      return;
    }
    const origins = new Map(reading.origins), fences = new Map(reading.fences);
    const node = drawn(piece.node, (made, from, side) => {
      const held = reading.fences.get(from);
      if (!held) return;
      if (!side) fences.set(made, held); else { const at = held[side === 'open' ? 0 : 1]; if (at >= 0) origins.set(made, [at, at + 1]); }
    });
    const found: (Origin | null)[] = [];
    signs(node, fences, origins, found);
    const leaves = [...box.querySelectorAll(LEAVES)].filter(leaf => leaf.textContent !== APPLIES);
    if (leaves.length === found.length) found.forEach((origin, at) => { if (origin) all.push({ element: leaves[at], origin }); });
  });
  return all;
}

/** The box of a sign: of its letters, which is as tall for each of them, or of one of its letters. */
function boxOf(element: Element, letter?: number): DOMRect {
  const text = element.firstChild;
  if (text?.nodeType !== Node.TEXT_NODE) return element.getBoundingClientRect();
  const range = document.createRange();
  range.selectNodeContents(text);
  if (letter !== undefined) { range.setStart(text, letter); range.setEnd(text, letter + 1); }
  return range.getBoundingClientRect();
}
const sizeOf = (element: Element): number => parseFloat(getComputedStyle(element).fontSize) || 16;

/** A parenthesis in these tokens waits for its other one. */
function waits(line: Line, from: number, to: number): boolean {
  let open = 0;
  for (const token of line.slice(from, to)) open += token === '(' || token === '⟮' ? 1 : token === ')' || token === SHUT ? -1 : 0;
  return open > 0;
}
/** The largest thing that ends right before `caret`: a fraction, a root, something raised. What is written next stands beside it. */
function ending(line: Line, slots: readonly Slot[], caret: number): Slot | undefined {
  return slots.filter(({ kind, from, to, ended, grouped }) => kind === 'top' || to === from ? ended && to + 1 === caret && kind !== 'top'
    : kind === 'low' ? to === caret && !waits(line, from, to)
    : kind === 'under' ? (ended ? to + 1 : grouped ? to : -1) === caret
    : ended && to + 1 === caret).sort((a, b) => a.from - b.from)[0];
}

/** Where the caret stands. Null: behind everything, or where nothing says. */
export function standOf(row: Element, line: Line, reading: Reading, caret: number | null): Stand | null {
  const all = marks(row, line, reading), from = row.getBoundingClientRect();
  const at = caret ?? line.length;
  if (!all.length) return null;
  const stand = (left: number, box: DOMRect, size: number): Stand => ({ left: left - from.left + row.scrollLeft, middle: box.top + box.height / 2 - from.top, size });
  const before = (mark: Mark): Stand => stand(boxOf(mark.element).left - 1, boxOf(mark.element), sizeOf(mark.element));
  const leaf = (place: number): Mark | undefined => all.find(({ origin }) => origin[0] <= place && place < origin[1]);

  const whole = ending(line, reading.slots, at);
  if (whole) {
    const held = all.filter(({ origin }) => origin[0] >= whole.from && origin[1] <= whole.to), first = held[0];
    if (first && whole.kind === 'low') {
      const fraction = all.filter(({ origin }) => origin[1] <= whole.from && origin[1] > 0).reverse().map(({ element }) => element.closest('mfrac')).find(box => box?.contains(first.element)) ?? first.element.closest('mfrac');
      if (fraction) { const box = fraction.getBoundingClientRect(); return stand(box.right + 1, box, sizeOf(fraction)); }
    } else if (first && whole.kind === 'under') {
      const root = first.element.closest('msqrt');
      if (root) { const box = root.getBoundingClientRect(); return stand(box.right + 1, box, sizeOf(root)); }
    } else if (first) {
      // Beside its base, at the base's own height. A bound may stand between the two.
      let foot = whole.from - 1;
      for (let lower: Slot | undefined; (lower = reading.slots.find(({ kind, ended, to }) => kind !== 'top' && kind !== 'low' && ended && to + 1 === foot)); ) foot = lower.from - 1;
      const base = [...all].reverse().find(({ origin }) => origin[1] <= foot);
      let script: Element | null = first.element;
      while (script && !(/^m(sub|sup|under|over)/.test(script.localName) && (!base || script.contains(base.element)))) script = script.parentElement?.closest('msub, msup, msubsup, munder, mover, munderover') ?? null;
      const right = (script ?? first.element).getBoundingClientRect().right;
      if (base) return stand(right + 1, boxOf(base.element), sizeOf(base.element));
      return stand(right + 1, boxOf(first.element), sizeOf(script ?? first.element));
    }
  }
  // An empty place takes the caret in.
  const gap = all.find(({ origin }) => origin[0] === at && origin[1] === at);
  if (gap) return before(gap);
  const last = line[at - 1], behind = last !== OUT && last !== SHUT && last !== APART ? leaf(at - 1) : undefined;
  if (behind) {
    const box = boxOf(behind.element);
    // In the middle of a number the caret is between two digits.
    if (at < behind.origin[1]) return stand(boxOf(behind.element, at - behind.origin[0]).left, box, sizeOf(behind.element));
    return stand(box.right, box, sizeOf(behind.element));
  }
  const next = all.filter(({ origin }) => origin[0] >= at).sort((a, b) => a.origin[0] - b.origin[0])[0];
  if (next) return before(next);
  return null;
}

/** The place in the line that a finger at `x`, `y` means. */
export function aimAt(row: Element, line: Line, reading: Reading, x: number, y: number): Aim {
  const all = marks(row, line, reading);
  const pieces = [...row.querySelectorAll('.PaperPiece')], first = pieces[0]?.getBoundingClientRect(), end = pieces[pieces.length - 1]?.getBoundingClientRect();
  if (!all.length || !first || !end || x > end.right + 2) return { offset: line.length, on: null };
  if (x < first.left - 2) return { offset: 0, on: null };
  let near = all[0], distance = Infinity;
  for (const mark of all) {
    // A letter's box is taller than the letter: what stands over the line of a fraction and what stands under it do not share a point.
    const box = boxOf(mark.element), inset = isInk(line[mark.origin[0]]) ? 0 : box.height * 0.2;
    const dx = Math.max(box.left - x, 0, x - box.right), dy = Math.max(box.top + inset - y, 0, y - box.bottom + inset);
    const far = Math.hypot(dx, dy * 1.5);
    if (far < distance) { near = mark; distance = far; }
  }
  const [from, to] = near.origin;
  if (to - from > 1) {
    for (let at = from; at < to; at += 1) { const box = boxOf(near.element, at - from); if (x < box.left + box.width / 2) return { offset: at, on: near.origin }; }
    return { offset: to, on: near.origin };
  }
  const box = boxOf(near.element);
  return { offset: x < box.left + box.width / 2 ? from : to, on: near.origin };
}
