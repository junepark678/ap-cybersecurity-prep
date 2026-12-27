// The keys of the scratch paper (#721): four rows of six, for one thumb. A key writes what it shows; a flick from it
// writes one of the small signs around it. They only write: nothing here computes.
import { paperText } from '../../../text/trainer-paper';
import type { Flick, Key } from '../Keys';
import { OUT, OVER, ROOT, UP, DOWN } from './line';

/** What a key of the paper does. */
export type Stroke =
  | { put: readonly string[] }
  /** `x²` after something: its exponent and out of it again. */
  | { power: string }
  | { do: 'raise' | 'bracket' | 'back' | 'enter' | 'same' | 'ink' };

const put = (...tokens: string[]): Stroke => ({ put: tokens });
const sign = (face: string, name: string, act: Stroke = put(face)): Flick<Stroke> => ({ face, name, act });
const digit = (n: string, extra: Partial<Key<Stroke>> = {}): Key<Stroke> => ({ id: n, face: n, name: n, act: put(n), tone: 'digit', ...extra });

export const PAPER_KEYS: readonly Key<Stroke>[] = [
  { id: 'x', face: 'x', name: 'x', act: put('x'), up: sign('x²', paperText.xSquared, put('x', UP, '2', OUT)), left: sign('u', 'u'), right: sign('v', 'v'), down: sign('dx', paperText.dx, put('d', 'x')) },
  digit('7'), digit('8'), digit('9'),
  { id: 'bracket', face: '( )', name: paperText.parenthesis, act: { do: 'bracket' }, left: sign('(', paperText.opens), right: sign(')', paperText.closes) },
  { id: 'back', face: { icon: 'backspace' }, name: paperText.back, act: { do: 'back' }, repeat: true, tone: 'act' },

  { id: 'e', face: 'e', name: paperText.eTo, act: put('e', UP), up: sign('ln', paperText.log), right: sign('π', paperText.pi) },
  digit('4'), digit('5'), digit('6'),
  { id: 'minus', face: '−', name: paperText.minus, act: put('−'), up: sign('·', paperText.times) },
  { id: 'raise', face: '^', name: paperText.raise, act: { do: 'raise' } },

  { id: 'integral', face: '∫', name: paperText.integral, act: put('∫'), up: sign('∣₀¹', paperText.between, put('|', DOWN)), right: sign('d', 'd') },
  digit('1'),
  digit('2', { up: sign('□²', paperText.squared, { power: '2' }) }),
  digit('3', { up: sign('□³', paperText.cubed, { power: '3' }) }),
  { id: 'plus', face: '+', name: paperText.plus, act: put('+'), up: sign('±', paperText.plusMinus) },
  { id: 'same', face: paperText.same, name: paperText.sameAbove, act: { do: 'same' }, tone: 'act', small: true },

  { id: 'ink', face: { icon: 'pencil' }, name: paperText.write, act: { do: 'ink' }, tone: 'act' },
  digit('0'),
  { id: 'point', face: '.', name: paperText.point, act: put('.'), tone: 'digit' },
  { id: 'over', face: '/', name: paperText.over, act: put(OVER), up: sign('√', paperText.root, put(ROOT)) },
  { id: 'equals', face: '=', name: paperText.equals, act: put('='), up: sign('→', paperText.arrow) },
  { id: 'enter', face: { icon: 'return' }, name: paperText.enter, act: { do: 'enter' }, tone: 'act' },
];

/** While a finger writes: back to the keys, and the two that a line needs. They stand where they stand among the keys. */
export const INK_KEYS: readonly Key<Stroke>[] = [
  { id: 'ink', face: '123', name: paperText.typing, act: { do: 'ink' }, tone: 'act' },
  { id: 'gap', face: '', name: '', act: { do: 'ink' }, gap: true, span: 3 },
  { id: 'back', face: { icon: 'backspace' }, name: paperText.back, act: { do: 'back' }, repeat: true, tone: 'act' },
  { id: 'enter', face: { icon: 'return' }, name: paperText.enter, act: { do: 'enter' }, tone: 'act' },
];
