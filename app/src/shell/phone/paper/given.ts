// What the question gives the paper (#721): its formulas and its numbers, each as the keys would have written it, so
// that a tap puts it on the line. A formula that the keys have no way to write is still shown, and a tap does nothing.
import { parseTex, splitMath, type MathNode } from '../../../content/math';
import { APART, DOWN, isDigit, OUT, OVER, PRIME, ROOT, SLASH, UP, type Line } from './line';

const SAME: Readonly<Record<string, string>> = { '⋅': '·', '/': SLASH, '-': '−' };
const LARGE = new Set(['∫', '∑', '∏']);
const FENCES = new Set(['(', ')', '[', ']', '⟨', '⟩', '{', '}', '⌊', '⌋', '⌈', '⌉', '|']);
const isPrime = (node: MathNode): boolean => node.t === 'mo' && node.text === PRIME;
/** One number or one letter: it needs no parentheses to be raised, lowered, or set over or under a line. */
const simple = (node: MathNode): boolean => node.t === 'mn' || (node.t === 'mi' && [...node.text].length === 1);
/** One thing as a root or the line of a fraction takes it: that, a root, or one of them with something raised or lowered. */
const one = (node: MathNode): boolean => simple(node) || node.t === 'sqrt' || (node.t === 'scripts' && simple(node.base));
/** Things that multiply, with no sign between them: the top of a fraction takes all of them. */
const product = (node: MathNode): boolean => one(node) || (node.t === 'row' && node.items.length > 0 && node.items.every(one));
/** That, or one with its sign. */
const signed = (node: MathNode): boolean => simple(node) || (node.t === 'row' && node.items.length === 2 && node.items[0].t === 'mo' && '−+'.includes(node.items[0].text) && simple(node.items[1]));
/** Bounds stand on it, and they may hold anything. */
const bounded = (node: MathNode): boolean => (node.t === 'mo' && (node.role === 'large' || node.text === '|')) || (node.t === 'fn' && node.limits) || (node.t === 'fenced' && node.open === '' && node.close === '|');
/** Something stands here that the next thing multiplies. */
const operand = (node: MathNode): boolean => !(node.t === 'mo' && node.role !== 'ord' && !(node.role === 'fence' && ')]⟩}⌋⌉'.includes(node.text))) && node.t !== 'space';

const inParentheses = (tokens: readonly string[]): string[] => ['(', ...tokens, ')'];

/** A formula as the keys of the paper write it, or null where they cannot. */
export function written(node: MathNode): string[] | null {
  switch (node.t) {
    case 'row': {
      const all: string[] = [];
      let before: MathNode | null = null;
      for (const item of node.items) {
        const part = written(item);
        if (!part) return null;
        // A fraction takes what stands before it as its top, and a number runs into a number: they are kept apart.
        if (before && operand(before) && part.length && (item.t === 'frac' || (isDigit(all[all.length - 1]) && isDigit(part[0])))) all.push(APART);
        all.push(...part);
        if (item.t !== 'space') before = item;
      }
      return all;
    }
    case 'mi': return [node.text];
    case 'mn': return [...node.text].filter(c => c !== ',' && c !== ' ');
    case 'mo':
      if (node.role === 'large') return LARGE.has(node.text) ? [node.text] : null;
      if (node.role === 'fence') return FENCES.has(node.text) ? [node.text] : null;
      return [SAME[node.text] ?? node.text];
    case 'fn': return [node.name];
    case 'mtext': { const word = node.text.trim(); return /^[A-Za-z]+$/.test(word) ? [word] : null; }
    case 'space': return [];
    case 'frac': {
      const top = written(node.num), low = written(node.den);
      if (!top || !low) return null;
      return [...(product(node.num) ? top : inParentheses(top)), OVER, ...(one(node.den) ? low : inParentheses(low))];
    }
    case 'sqrt': {
      const under = node.index ? null : written(node.body);
      return under && [ROOT, ...inParentheses(under)];
    }
    case 'scripts': {
      const { base, sub, sup } = node;
      const bar = base.t === 'fenced' && base.open === '' && base.close === '|';
      const stands = bar ? written(base.body) : written(base);
      if (!stands) return null;
      const alone = base.t === 'mi' || base.t === 'mn' || base.t === 'fn' || base.t === 'mo' || (base.t === 'fenced' && !bar);
      const all = bar ? [...stands, '|'] : alone ? stands : inParentheses(stands);
      const marks = !sup ? [] : sup.t === 'row' ? sup.items : [sup];
      const primes = marks.findIndex(mark => !isPrime(mark)), count = primes < 0 ? marks.length : primes;
      const rest = marks.slice(count), raised: MathNode | null = !rest.length ? null : rest.length === 1 ? rest[0] : { t: 'row', items: rest };
      for (let k = 0; k < count; k += 1) all.push(PRIME);
      for (const [mark, held] of [[DOWN, sub ?? null], [UP, raised]] as const) {
        if (!held) continue;
        const inner = written(held);
        if (!inner) return null;
        all.push(mark, ...(bounded(base) || signed(held) ? inner : inParentheses(inner)), OUT);
      }
      return all;
    }
    case 'fenced': {
      const inner = written(node.body);
      if (!inner || (node.open && !FENCES.has(node.open)) || (node.close && !FENCES.has(node.close))) return null;
      return [...(node.open ? [node.open] : []), ...inner, ...(node.close ? [node.close] : [])];
    }
    default: return null;
  }
}

/** A part of the question's line. */
export type Given =
  /** A formula. `line` is null where the keys cannot write it: it is drawn from `node`, and a tap does nothing. `tex` is its source without its spaces. */
  | { readonly kind: 'formula'; readonly node: MathNode; readonly line: Line | null; readonly tex: string }
  | { readonly kind: 'number'; readonly text: string; readonly line: Line }
  | { readonly kind: 'words'; readonly text: string };

/** A block of a question as the bank has it. The words of an older one are runs, some of them emphasized or code. */
export interface Block { readonly type: string; readonly text?: unknown; readonly tex?: unknown }
const wordsOf = (text: unknown): string | null => typeof text === 'string' ? text
  : Array.isArray(text) ? text.map((run: string | { em?: string; code?: string }) => typeof run === 'string' ? run : run.em ?? run.code ?? '').join('') : null;

/** Blocks that show a drawing. */
const FIGURES = new Set(['figure', 'diagram']);
const NUMBER = /\d[\d,]*(?:\.\d+)?|\.\d+/g;

/** A number that a chip saves keys for: two digits and more. One digit is a key away already. */
const SHORT = /^(?:\d[\d,]*(?:\.\d+)?|\.\d+)$/;
const digitsOf = (number: string): string[] => [...number].filter(c => c !== ',' && c !== ' ');
/** As many numbers as the line begins with: more would push the formulas out of the thumb's reach. */
const NUMBERS = 6;

/** The single letters of a formula, the prime where it has one, and its numbers, in the order they come. */
function signsOf(node: MathNode, letters: Set<string>, numbers: Set<string>): void {
  if (node.t === 'mi' && [...node.text].length === 1) letters.add(node.text);
  else if (isPrime(node)) letters.add(PRIME);
  else if (node.t === 'mn' && SHORT.test(node.text)) numbers.add(digitsOf(node.text).join(''));
  for (const held of Object.values(node) as unknown[]) {
    for (const inner of Array.isArray(held) ? held.flat() as unknown[] : [held]) {
      if (typeof inner === 'object' && inner !== null && 't' in inner) signsOf(inner as MathNode, letters, numbers);
    }
  }
}

/**
 * The question as one line. With formulas it begins with what is quickest to take: its letters that have no key
 * (`onKeys` are the ones that have), then its numbers of two digits and more, then the formulas, each once, in the
 * order they come. Without a formula it is those numbers and then its words with the numbers in them. Tables, figures and diagrams are not
 * in it: the whole question shows them.
 */
export function givens(stem: readonly Block[], onKeys: ReadonlySet<string>): Given[] {
  const formulas: Extract<Given, { kind: 'formula' }>[] = [], seen = new Set<string>(), words: string[] = [];
  const take = (tex: string) => {
    const key = tex.replace(/\s+/g, '');
    if (seen.has(key)) return;
    seen.add(key);
    const parsed = parseTex(tex);
    if (parsed.ok) formulas.push({ kind: 'formula', node: parsed.node, line: written(parsed.node), tex: key });
  };
  for (const block of stem) {
    const said = block.type === 'paragraph' ? wordsOf(block.text) : null;
    if (said !== null) {
      const split = splitMath(said);
      if (!split.ok) { words.push(said); continue; }
      for (const segment of split.segments) { if (segment.kind === 'math') take(segment.tex); else words.push(segment.text); }
    } else if ((block.type === 'math-inline' || block.type === 'math-display') && typeof block.tex === 'string') take(block.tex);
  }
  const text = words.join(' ').replace(/\s+/g, ' ').trim();
  if (formulas.length) {
    const letters = new Set<string>(), numbers = new Set<string>();
    for (const formula of formulas) signsOf(formula.node, letters, numbers);
    // The numbers of the words too: a word problem gives most of its numbers there.
    for (const found of text.matchAll(NUMBER)) numbers.add(digitsOf(found[0].replace(/[,.]+$/, '')).join(''));
    const first: Given[] = [], points: Given[] = [];
    // The points of a figure are named more often than they are written: its numbers come before them.
    const drawn = stem.some(({ type }) => FIGURES.has(type));
    for (const letter of letters) {
      if (!onKeys.has(letter)) (drawn && /^[A-Z]$/.test(letter) ? points : first).push({ kind: 'formula', node: letter === PRIME ? { t: 'mo', text: PRIME, role: 'ord' } : { t: 'mi', text: letter }, line: [letter], tex: letter });
    }
    for (const number of [...numbers].filter(number => number.length > 1).slice(0, NUMBERS)) first.push({ kind: 'number', text: number, line: [...number] });
    first.push(...points);
    // A formula that is one letter or one number stands at the beginning already, or on a key.
    const alone = (node: MathNode): boolean => (node.t === 'mi' && [...node.text].length === 1) || node.t === 'mn';
    return [...first, ...formulas.filter(formula => !alone(formula.node))];
  }
  const parts: Given[] = [];
  let at = 0;
  for (const found of text.matchAll(NUMBER)) {
    // A comma or a point that ends a sentence is not the number's.
    const number = found[0].replace(/[,.]+$/, '');
    if (found.index > at) parts.push({ kind: 'words', text: text.slice(at, found.index) });
    parts.push({ kind: 'number', text: number, line: digitsOf(number) });
    at = found.index + number.length;
  }
  if (at < text.length) parts.push({ kind: 'words', text: text.slice(at) });
  // Its numbers of two digits and more stand first here too, each once: the words run on past the screen's edge.
  const first: Given[] = [], had = new Set<string>();
  for (const part of parts) {
    if (part.kind !== 'number' || part.line.length < 2 || had.has(part.text) || first.length >= NUMBERS) continue;
    had.add(part.text);
    first.push(part);
  }
  return [...first, ...parts];
}

/** What `same` copies into the first line of a paper: the last formula of the question that the keys can write. */
export function lastFormula(parts: readonly Given[]): Line | null {
  for (let at = parts.length - 1; at >= 0; at -= 1) {
    const part = parts[at];
    if (part.kind === 'formula' && part.line && part.line.length > 1) return part.line;
  }
  return null;
}
