// The keys of the scratch paper (#721): four rows of six, for one thumb. A key writes what it shows; a flick from it
// writes one of the small signs around it. They only write: nothing here computes.
import { paperText } from '../../../text/trainer-paper';
import type { Flick, Key } from '../Keys';
import type { MathNode } from '../../../content/math';
import { DOWN, OUT, OVER, PRIME, ROOT, UP } from './line';
import type { More } from './Strip';

/** What a key of the paper does. */
export type Stroke =
  | { put: readonly string[] }
  /** `x²` after something: its exponent and out of it again. */
  | { power: string }
  /** A sign with its bounds. */
  | { bounds: string }
  | { do: 'raise' | 'bracket' | 'back' | 'undo' | 'enter' | 'same' | 'ink' };

const put = (...tokens: string[]): Stroke => ({ put: tokens });
const sign = (face: string, name: string, act: Stroke = put(face)): Flick<Stroke> => ({ face, name, act });
const digit = (n: string, extra: Partial<Key<Stroke>> = {}): Key<Stroke> => ({ id: n, face: n, name: n, act: put(n), tone: 'digit', ...extra });

/** Delete, and what brings back what it took. */
const BACK: Key<Stroke> = { id: 'back', face: { icon: 'backspace' }, name: paperText.back, act: { do: 'back' }, repeat: true, tone: 'act', up: { face: { icon: 'undo' }, name: paperText.undo, act: { do: 'undo' } } };

/** The programs whose questions are worked out on paper. */
export type Program = 'sat-math' | 'bc';

const x = (extra: Partial<Key<Stroke>>): Key<Stroke> => ({ id: 'x', face: 'x', name: 'x', act: put('x'), up: sign('x²', paperText.xSquared, put('x', UP, '2', OUT)), hold: paperText.letters, ...extra });
/** The three keys above the pencil are the program's own. Every other key stands where it stands in both, so that the thumb learns one board. */
const OWN: Readonly<Record<Program, readonly Key<Stroke>[]>> = {
  bc: [
    x({ left: sign('u', 'u'), right: sign('y', 'y'), down: sign('dx', paperText.dx, put('d', 'x')) }),
    { id: 'e', face: 'e', name: paperText.eTo, act: put('e', UP), up: sign('ln', paperText.log), right: sign('π', paperText.pi) },
    { id: 'integral', face: '∫', name: paperText.integral, act: put('∫'), up: sign('∫₀¹', paperText.integralBounds, { bounds: '∫' }), left: sign('∣₀¹', paperText.between, put('|', DOWN)), right: sign('d', 'd') },
  ],
  'sat-math': [
    x({ right: sign('|', paperText.bar) }),
    { id: 'y', face: 'y', name: 'y', act: put('y'), up: sign('y²', paperText.ySquared, put('y', UP, '2', OUT)), right: sign('π', paperText.pi), hold: paperText.letters },
    { id: 'less', face: '<', name: paperText.less, act: put('<'), up: sign('≤', paperText.atMost), right: sign('>', paperText.greater), down: sign('≥', paperText.atLeast) },
  ],
};

/** The keys of a program's paper. */
export function paperKeys(program: Program): readonly Key<Stroke>[] {
  const [first, second, third] = OWN[program];
  return [
    first,
    digit('7'), digit('8'), digit('9'),
    { id: 'bracket', face: '( )', name: paperText.parenthesis, act: { do: 'bracket' }, left: sign('(', paperText.opens), right: sign(')', paperText.closes), hold: paperText.functions },
    BACK,

    second,
    digit('4'), digit('5'), digit('6'),
    { id: 'minus', face: '−', name: paperText.minus, act: put('−'), up: sign('·', paperText.times) },
    { id: 'raise', face: '^', name: paperText.raise, act: { do: 'raise' } },

    third,
    digit('1'),
    digit('2', { up: sign('□²', paperText.squared, { power: '2' }) }),
    digit('3', { up: sign('□³', paperText.cubed, { power: '3' }) }),
    { id: 'plus', face: '+', name: paperText.plus, act: put('+'), up: sign('±', paperText.plusMinus) },
    { id: 'same', face: paperText.same, name: paperText.sameAbove, act: { do: 'same' }, tone: 'act', small: true },

    { id: 'ink', face: { icon: 'pencil' }, name: paperText.write, act: { do: 'ink' }, tone: 'act' },
    digit('0'),
    { id: 'point', face: '.', name: paperText.point, act: put('.'), tone: 'digit', up: sign(',', paperText.comma), ...(program === 'bc' ? { right: sign(PRIME, paperText.prime) } : {}) },
    { id: 'over', face: '/', name: paperText.over, act: put(OVER), up: sign('√', paperText.root, put(ROOT)), down: sign('%', paperText.percent) },
    { id: 'equals', face: '=', name: paperText.equals, act: put('='), up: sign('→', paperText.arrow), left: sign('<', paperText.less), right: sign('>', paperText.greater), hold: paperText.signs },
    { id: 'enter', face: { icon: 'return' }, name: paperText.enter, act: { do: 'enter' }, tone: 'act' },
  ];
}

/** The letters a key writes by itself or by a flick, in each program: the question's line and the letters held open leave them out. */
export const ON_KEYS: Readonly<Record<Program, ReadonlySet<string>>> = {
  bc: new Set(['x', 'u', 'y', 'e', 'd', 'π']),
  'sat-math': new Set(['x', 'y', 'π']),
};

/**
 * Any letter without the pencil: holding `x` (or `y`) shows these in the place of the question's line, the usual
 * ones first. Calculus begins with the constant of an integral, the time and the letter that left its key.
 */
const USUAL = ['a', 'b', 'c', 'd', 'h', 'k', 'm', 'n', 'p', 'r', 't', 'θ'], REST = ['f', 'g', 'w', 's', 'z', 'i', 'j', 'l', 'o', 'q', 'u', 'v', 'e', 'α', 'β', 'λ', 'μ', 'σ'];
export function letters(program: Program, capitals: boolean): readonly string[] {
  const all = [...(program === 'bc' ? ['C', 't', 'v'] : []), ...USUAL, ...REST].filter((letter, at, list) => !ON_KEYS[program].has(letter) && list.indexOf(letter) === at);
  return capitals ? [...new Set(all.map(letter => letter === 'θ' ? 'Δ' : /^[a-z]$/.test(letter) ? letter.toUpperCase() : null).filter((letter): letter is string => letter !== null))] : all;
}

const more = (node: MathNode, name: string, ...tokens: string[]): More<Stroke> => ({ id: name, node, name, act: put(...tokens) });
const named = (name: string, ...after: string[]): More<Stroke> => more({ t: 'fn', name, limits: false }, name, name, ...after);
const relation = (text: string, name: string): More<Stroke> => more({ t: 'mo', text, role: 'rel' }, name, text);
/** The letters of a strip. */
export const letterItems = (program: Program, capitals: boolean): readonly More<Stroke>[] => letters(program, capitals).map(text => more({ t: 'mi', text }, text, text));
/** The functions that `( )` holds: the usual ones stand last, at the thumb. The arrow of a limit stands under it. */
const FUNCTIONS: Readonly<Record<Program, readonly More<Stroke>[]>> = {
  bc: [named('log'), named('arcsin'), named('arctan'), named('cot'), named('csc'), named('sec'), more({ t: 'fn', name: 'lim', limits: false }, paperText.limit, 'lim', DOWN), named('sin'), named('cos'), named('tan')],
  'sat-math': [named('sin'), named('cos'), named('tan')],
};
export const functionItems = (program: Program): readonly More<Stroke>[] => FUNCTIONS[program];
/** The signs that `=` holds: the ones that are no flick away come first. Calculus has a bar and a letter's index with them. */
export const signItems = (program: Program): readonly More<Stroke>[] => [
  relation('≤', paperText.atMost), relation('≥', paperText.atLeast), relation('≠', paperText.unequal), relation('≈', paperText.about),
  ...(program === 'bc' ? [more({ t: 'mo', text: '|', role: 'ord' }, paperText.bar, '|'), more({ t: 'scripts', base: { t: 'mi', text: '□' }, sub: { t: 'mi', text: 'n' } }, paperText.index, DOWN)] : []),
  relation('<', paperText.less), relation('>', paperText.greater),
];

/** While a finger writes: back to the keys, and the two that a line needs. They stand where they stand among the keys. */
export const INK_KEYS: readonly Key<Stroke>[] = [
  { id: 'ink', face: '123', name: paperText.typing, act: { do: 'ink' }, tone: 'act' },
  { id: 'gap', face: '', name: '', act: { do: 'ink' }, gap: true, span: 3 },
  BACK,
  { id: 'enter', face: { icon: 'return' }, name: paperText.enter, act: { do: 'enter' }, tone: 'act' },
];
