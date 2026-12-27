import { h, type VNode } from 'preact';
import { calculatorFieldText as words } from '../../text/calculator-field';
import { keptShown, keptValue } from '../kept';
import { NO_NAMES, type Names } from '../names';
import type { Step } from './edit';
import { INVERSE, isBox, isChar, isFunction, LETTER, letterOf, nameOf, RELATION, tokens, type Atom, type Box, type Row, type Token } from './tree';

/**
 * The tree as native MathML, laid out by the engine in the face of the questions' formulas (`render/Math.css`). Each row
 * carries `data-row` with its path and each atom `data-atom`, so that `places.ts` finds where the gaps are.
 */
export const keyOf = (path: readonly Step[]): string => path.map(({ at, slot }) => `${at}.${slot}`).join('/');

// Attribute values, held in constants so that the text-catalogue lint rule sees they are never shown.
const TRUE = 'true';
const FALSE = 'false';
const NORMAL = 'normal';
const ZERO = '0em';
const TALL = true;
const THIN = '0.1667em';
const LEFT = 'left';
/** A fraction's bar: one px whatever the font's own rule, so that every bar lies on whole pixels and all are alike. */
const BAR = '1px';
/** Room on both sides of an operator, in the line and in a script. */
const ROOM = { operator: ['0.2222em', '0.1em'], relation: ['0.2778em', '0.14em'] } as const;

const m = (tag: string, props: Record<string, unknown> | null, ...kids: (VNode | string | null | false)[]): VNode => h(tag, props, ...kids) as VNode;
const gap = (width: string): VNode => m('mspace', { width });
/** Gives a row the height of its text even when it is empty, and its baseline to the caret. */
const strut = (): VNode => m('mspace', { width: ZERO, height: '0.62em', 'data-strut': '' });
const fence = (sign: string, form: 'prefix' | 'postfix', tall: boolean, soft = false): VNode =>
  m('mo', { fence: TRUE, stretchy: tall ? TRUE : FALSE, form, lspace: ZERO, rspace: ZERO, ...(soft ? { class: 'MathField__soft' } : {}) }, sign);

/**
 * Whether a row is taller than a line of text. Chromium gives a sign that may stretch the width of its widest form, so
 * the ones around a plain line do not.
 */
const isTall = (row: Row): boolean => row.some(atom => isBox(atom) && (!/^(?:pow|sub|paren|abs|floor|sqrt)$/.test(atom.t) || atom.slots.some(isTall)));

const SHOWN: Readonly<Record<string, string>> = { '*': '⋅', '-': '−' };
const show = (c: string): string => SHOWN[c] ?? c;
const INVERSES = new Map(Object.entries(INVERSE).map(([name, inverse]) => [inverse, name]));

interface Where { readonly key: string; readonly small: boolean; readonly names: Names }

function slotRow(row: Row, where: Where, at: number, slot: number, empty: 'hole' | 'room' | 'later', more?: Record<string, unknown>): VNode {
  const step = `${at}.${slot}`;
  return drawRow(row, { key: where.key ? `${where.key}/${step}` : step, small: where.small || !!more?.small, names: where.names }, empty, more?.atom ? { 'data-atom': more.atom } : undefined);
}

function drawRow(row: Row, where: Where, empty: 'hole' | 'room' | 'later' | 'none', props?: Record<string, unknown>): VNode {
  const kids = row.length ? atoms(row, where)
    : empty === 'none' ? [] : empty === 'later' ? [m('mtext', { class: 'MathField__later' }, words.otherwise)] : [gap(empty === 'hole' ? '0.55em' : '0.3em')];
  return m('mrow', { 'data-row': where.key, ...(empty === 'hole' && !row.length ? { class: 'MathField__hole' } : {}), ...props }, strut(), ...kids);
}

/** A space that only keeps two letters apart hardly shows: `x y` is one product. */
function spaceWidth(row: Row, at: number, names: Names): string {
  const next = tokens(row, names).find(({ from }) => from === at + 1);
  if (!next || next.kind === 'number') return '0.25em';
  return next.kind === 'name' && nameOf(row, next).length === 1 ? '0.08em' : THIN;
}

/** A row as MathML children: a script stands on the atom before it, so there may be fewer than there are atoms. */
function atoms(row: Row, where: Where): VNode[] {
  const list: VNode[] = [];
  const size = where.small ? 1 : 0;
  const name = (at: number) => `${where.key}:${at}`;
  let operand = false;
  let wide = false;
  /** What a script stands on: the last atom, and its subscript if it has one. */
  let base: { readonly drawn: VNode; readonly sub?: VNode } | null = null;

  const add = (drawn: VNode): void => { list.push(drawn); base = { drawn }; };
  const single = (token: Token, at: number): VNode => {
    const { c } = row[at] as { c: string };
    if (token.kind === 'name' && LETTER.test(c)) {
      const letters = row.slice(token.from, token.to).filter(atom => atom.t === 'char' && LETTER.test(atom.c)).length;
      // A name of several letters is upright, apart from a product of letters. `mn` is upright in every engine.
      if (letters === 1) return m('mi', { 'data-atom': name(at) }, c);
    }
    return m('mn', { 'data-atom': name(at) }, show(c));
  };

  for (const token of tokens(row, where.names)) {
    // A name of several letters and a fraction keep a little room from what they multiply.
    const first = row[token.from]!;
    const roomy = first.t === 'frac' || (token.kind === 'name' && first.t === 'char' && nameOf(row, token).length > 1);
    const joined = first.t === 'pow' || first.t === 'sub' || first.t === 'paren';
    if (operand && (roomy || wide) && !joined && token.kind !== 'operator' && token.kind !== 'space' && token.kind !== 'post') list.push(gap(THIN));
    wide = roomy || (wide && joined);
    for (let at = token.from; at < token.to; at += 1) {
      const atom = row[at]!;
      if (atom.t === 'sub' || atom.t === 'pow') {
        const script = slotRow(atom.slots[0]!, where, at, 0, 'hole', { small: true, atom: name(at) });
        const on: { readonly drawn: VNode; readonly sub?: VNode } | null = base;
        if (on) list.pop();
        const drawn: VNode = on?.drawn ?? m('mrow', { class: 'MathField__hole' }, strut(), gap('0.55em'));
        if (atom.t === 'sub') { list.push(m('msub', null, drawn, script)); base = { drawn, sub: script }; }
        else if (on?.sub) { list.push(m('msubsup', null, drawn, on.sub, script)); base = { drawn: list[list.length - 1]! }; }
        else add(m('msup', null, drawn, script));
      } else if (atom.t === 'word') {
        const kept = keptValue(atom.name);
        if (kept !== null) { add(result(kept, name(at))); continue; }
        if (operand && isFunction(atom.name)) list.push(gap(THIN));
        const inverse = INVERSES.get(atom.name);
        const upright = m('mi', { mathvariant: NORMAL, 'data-atom': inverse ? undefined : name(at) }, inverse ?? atom.name);
        add(inverse ? m('msup', { 'data-atom': name(at) }, upright, m('mn', null, '−1')) : isFunction(atom.name) ? upright
          : m('mi', { 'data-atom': name(at) }, atom.name === 'pi' ? 'π' : 'θ'));
      } else if (atom.t === 'char' && atom.c === "'" && token.kind === 'name' && base) {
        // The primes stand together behind the end of the name: the sign is drawn high as it is.
        const from = at;
        while (at + 1 < token.to && isChar(row[at + 1], /^'$/)) at += 1;
        list.pop();
        const primes = Array.from({ length: at - from + 1 }, (_, index) => m('mo', { 'data-atom': name(from + index), lspace: ZERO, rspace: ZERO, form: 'postfix', stretchy: FALSE }, '′'));
        const on: { readonly drawn: VNode; readonly sub?: VNode } = base;
        add(m('mrow', null, on.sub ? m('msub', null, on.drawn, on.sub) : on.drawn, gap('0.08em'), ...primes));
      } else if (atom.t === 'char') {
        if (token.kind === 'space') { list.push(m('mspace', { width: spaceWidth(row, at, where.names), 'data-atom': name(at) })); base = null; continue; }
        if (token.kind !== 'operator') { add(single(token, at)); continue; }
        const { c } = atom;
        const room = RELATION.test(c) || c === ':' ? ROOM.relation[size] : /[-+*]/.test(c) && operand ? ROOM.operator[size] : ZERO;
        // The room is made of spaces, not of the sign's own attributes, so that every engine gives the sign the same box.
        if (room !== ZERO) list.push(gap(room));
        list.push(m('mo', { 'data-atom': name(at), stretchy: FALSE, form: 'infix', lspace: ZERO, rspace: ZERO }, show(c)));
        if (room !== ZERO || c === ',') list.push(gap(c === ',' ? '0.3em' : room));
        base = null;
      } else {
        if (operand && (atom.t === 'integral' || atom.t === 'sum' || atom.t === 'derivative')) list.push(gap(THIN));
        add(structure(atom, where, at, name(at)));
      }
    }
    operand = token.kind !== 'operator' && token.kind !== 'space';
  }
  return list;
}

/** The result of another row: its first digits, one thing for the caret. With a sign or a power of ten it is in parentheses, as it is computed. */
function result(value: number, name: string): VNode {
  const { digits, exponent } = keptShown(value);
  const signed = digits.startsWith('−');
  const parts = [signed && m('mo', { form: 'prefix', lspace: ZERO, rspace: ZERO }, '−'), m('mn', null, signed ? digits.slice(1) : digits),
    exponent !== null && m('mo', { lspace: ZERO, rspace: ZERO }, '⋅'),
    exponent !== null && m('msup', null, m('mn', null, '10'), m('mn', null, String(exponent).replace('-', '−')))];
  return signed || exponent !== null ? m('mrow', { 'data-atom': name }, fence('(', 'prefix', false), ...parts, fence(')', 'postfix', false))
    : m('mrow', { 'data-atom': name }, ...parts);
}

const equals = (): VNode[] => [gap(ROOM.relation[1]), m('mo', { lspace: ZERO, rspace: ZERO }, '='), gap(ROOM.relation[1])];

/** Bars and brackets around one row. */
const FENCES: Partial<Record<Box['t'], readonly [string, string]>> = { paren: ['(', ')'], abs: ['|', '|'], floor: ['⌊', '⌋'] };
const isSum = (row: Row): boolean => tokens(row).some(({ kind, from }, index) => index > 0 && kind === 'operator' && (row[from] as { c?: string }).c !== '*');

function structure(atom: Box, where: Where, at: number, name: string): VNode {
  const { slots } = atom;
  const slot = (index: number, empty: 'hole' | 'room' | 'later' = 'hole', small = false): VNode => slotRow(slots[index]!, where, at, index, empty, { small });
  /** The letter of an integral or a derivative; an empty place where it is not clear. */
  const over = (): VNode => {
    const letter = letterOf(atom, where.names);
    return letter ? m('mi', null, letter === 'theta' ? 'θ' : letter) : m('mrow', { class: 'MathField__hole' }, strut(), gap('0.55em'));
  };
  const fences = FENCES[atom.t];
  if (fences) return m('mrow', { 'data-atom': name }, fence(fences[0], 'prefix', isTall(slots[0]!)), slot(0, atom.t === 'paren' ? 'room' : 'hole'), fence(fences[1], 'postfix', isTall(slots[0]!), atom.soft));
  switch (atom.t) {
    case 'frac': return m('mfrac', { 'data-atom': name, displaystyle: TRUE, linethickness: BAR }, slot(0), slot(1));
    case 'sqrt': return m('msqrt', { 'data-atom': name }, slot(0));
    case 'root': return m('mroot', { 'data-atom': name }, slot(1), slot(0, 'hole', true));
    case 'integral': return m('mrow', { 'data-atom': name },
      m('msubsup', null, m('mo', { largeop: TRUE, stretchy: FALSE, lspace: ZERO, rspace: ZERO }, '∫'), slot(0, 'hole', true), slot(1, 'hole', true)),
      gap(THIN), slot(2), gap(THIN), m('mi', null, 'd'), over());
    case 'sum': {
      const grouped = isSum(slots[3]!);
      return m('mrow', { 'data-atom': name },
        m('munderover', null, m('mo', { largeop: TRUE, stretchy: FALSE, movablelimits: FALSE, lspace: ZERO, rspace: ZERO }, '∑'),
          m('mrow', { class: 'MathField__script' }, slot(0, 'hole', true), ...equals(), slot(1, 'hole', true)), slot(2, 'hole', true)),
        gap(THIN), grouped && fence('(', 'prefix', isTall(slots[3]!)), slot(3), grouped && fence(')', 'postfix', isTall(slots[3]!)));
    }
    case 'derivative': return m('mrow', { 'data-atom': name },
      m('mfrac', { displaystyle: TRUE, linethickness: BAR }, m('mi', null, 'd'), m('mrow', null, m('mi', null, 'd'), over())),
      gap(THIN), m('msub', null, m('mrow', null, fence('(', 'prefix', isTall(slots[0]!)), slot(0), fence(')', 'postfix', isTall(slots[0]!)), fence('|', 'postfix', TALL)), m('mrow', { class: 'MathField__script' }, over(), ...equals(), slot(1, 'hole', true))));
    default: {
      const lines: VNode[] = [];
      for (let index = 0; index < slots.length; index += 2) {
        const last = index > 0 && index === slots.length - 2;
        lines.push(m('mtr', null, m('mtd', null, slot(index)), m('mtd', null, slot(index + 1, last ? 'later' : 'hole'))));
      }
      return m('mrow', { 'data-atom': name }, fence('{', 'prefix', TALL), m('mtable', { class: 'MathField__cases', columnalign: LEFT }, ...lines));
    }
  }
}

/** The whole field as one formula. What it says is the text box's value, so the drawing itself is silent. */
export function draw(row: readonly Atom[], names: Names = NO_NAMES): VNode {
  return m('math', { 'aria-hidden': TRUE, displaystyle: TRUE }, drawRow(row, { key: '', small: false, names }, 'none'));
}
