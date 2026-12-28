// The keys of the calculator on the phone (#718), in the places of the paper's keys where they mean the same. What has
// no key of its own is a flick away, or behind a held key as on the paper: the letters behind `x`, the inverse
// functions behind `sin`.
import { linear } from '../../../render/math';
import { lineOf } from '../../../calculator/field/edit';
import { BUILTINS } from '../../../calculator/functions';
import type { Names } from '../../../calculator/names';
import { parseRow } from '../../../calculator/parser';
import type { MathNode } from '../../../content/math';
import { wt } from '../../../text/calculator-workspace';
import { paperText } from '../../../text/trainer-paper';
import type { Flick, Key } from '../Keys';
import { written } from './given';
import type { Program } from './keys';
import { PRIME } from './line';
import type { More } from './Strip';

/** What a key gives the field of the row that is written in, or the answer of the row above. */
export type Press = { press: readonly string[] } | { ans: true };
const press = (...keys: string[]): Press => ({ press: keys });
const sign = (face: string, name: string, act: Press): Flick<Press> => ({ face, name, act });
const digit = (n: string): Key<Press> => ({ id: n, face: n, name: n, act: press(n), tone: 'digit' });
const letter = (name: string) => wt('keyLetter', { letter: name });

/** The keys of a program's calculator. Calculus has its integral, its derivative and ∞ one flick away. */
export function calculatorKeys(program: Program): readonly Key<Press>[] {
  const bc = program === 'bc';
  return [
    { id: 'x', face: 'x', name: letter('x'), act: press('x'), up: sign('x²', wt('keySquare'), press('x', '^2')), right: sign('y', letter('y'), press('y')), ...(bc ? { down: sign('d/dx', wt('keyDerivative'), press('derivative')) } : {}), hold: paperText.letters },
    digit('7'), digit('8'), digit('9'),
    { id: 'bracket', face: '(', name: wt('keyOpen'), act: press('('), up: sign('|x|', wt('keyAbs'), press('abs')), right: sign(')', wt('keyClose'), press(')')) },
    { id: 'back', face: { icon: 'backspace' }, name: wt('keyBackspace'), act: press('Backspace'), repeat: true, tone: 'act' },

    { id: 'sin', face: 'sin', name: wt('keySin'), act: press('sin'), up: sign('cos', wt('keyCos'), press('cos')), down: sign('tan', wt('keyTan'), press('tan')), small: true, hold: paperText.functions },
    digit('4'), digit('5'), digit('6'),
    { id: 'minus', face: '−', name: wt('keyMinus'), act: press('-'), up: sign('·', wt('keyTimes'), press('*')) },
    { id: 'raise', face: '^', name: wt('keyPower'), act: press('^'), right: sign('→', wt('keyRight'), press('ArrowRight')), left: sign('←', wt('keyLeft'), press('ArrowLeft')) },

    { id: 'ln', face: 'ln', name: wt('keyLn'), act: press('ln'), up: sign('log', wt('keyLog'), press('log')), down: sign('eˣ', wt('keyExp'), press('e', '^')), ...(bc ? { right: sign('∫', wt('keyIntegral'), press('integral')) } : {}), small: true },
    digit('1'), digit('2'), digit('3'),
    { id: 'plus', face: '+', name: wt('keyPlus'), act: press('+') },
    { id: 'ans', face: paperText.ans, name: paperText.lastAnswer, act: { ans: true }, tone: 'act', small: true },

    { id: 'pi', face: 'π', name: wt('keyPi'), act: press('pi'), up: sign('e', wt('keyE'), press('e')), ...(bc ? { right: sign('∞', wt('keyInfinity'), press('infinity')) } : {}) },
    digit('0'),
    { id: 'point', face: '.', name: wt('keyPoint'), act: press('.'), tone: 'digit' },
    { id: 'over', face: '/', name: wt('keyDivide'), act: press('/'), up: sign('√', wt('keySqrt'), press('sqrt')), down: sign('%', wt('keyPercent'), press('%')) },
    { id: 'equals', face: '=', name: wt('keyEquals'), act: press('=') },
    { id: 'enter', face: { icon: 'return' }, name: wt('keyEnter'), act: press('Enter'), tone: 'act' },
  ];
}

const one = (text: string, key = text): More<Press> => ({ id: key, node: { t: 'mi', text }, name: letter(text), act: press(key) });
/** The usual names of a number and of a function first. */
const LETTERS = ['a', 'b', 'c', 'k', 'm', 'n', 'r', 't', 'f', 'g', 'h', 'd', 'p', 's', 'u', 'v', 'w', 'z', 'i', 'j', 'l', 'o', 'q'];
/** Any letter, those that a row gives a meaning before the others: `a = 3` in one row, `a` in the next. */
export function calculatorLetters(names: Names, capitals: boolean): readonly More<Press>[] {
  const all = capitals ? LETTERS.map(name => name.toUpperCase()) : LETTERS;
  const used = [...names.keys()].filter(name => all.includes(name));
  const letters = [...used, ...all.filter(name => !used.includes(name))].map(name => one(name));
  if (capitals) return letters;
  const after = letters.findIndex(({ id }) => id === 'h') + 1;
  return [...letters.slice(0, after), { id: "'", node: { t: 'mo', text: PRIME, role: 'ord' }, name: wt('keyPrime'), act: press("'") }, one('θ', 'theta'), ...letters.slice(after)];
}

const inverse = (name: string, engine: string, said: string): More<Press> => ({
  id: engine, name: said, act: press(engine),
  node: { t: 'scripts', base: { t: 'fn', name, limits: false }, sup: { t: 'row', items: [{ t: 'mo', text: '−', role: 'ord' }, { t: 'mn', text: '1' }] } },
});
/** What is behind `sin`: the inverse functions, and in Calculus the three others where the engine has them. */
export function calculatorFunctions(program: Program): readonly More<Press>[] {
  const others = program === 'bc' ? ['sec', 'csc', 'cot'].filter(name => BUILTINS.has(name)) : [];
  return [
    inverse('sin', 'asin', wt('keyAsin')), inverse('cos', 'acos', wt('keyAcos')), inverse('tan', 'atan', wt('keyAtan')),
    ...others.map((name): More<Press> => ({ id: name, node: { t: 'fn', name, limits: false }, name, act: press(name) })),
  ];
}

/** Signs that would be read as something else, or as nothing. */
const UNREAD = /[±∓→…⋯°∘∞α-ηι-οσ-ωΑ-Ω]/;
/** A formula of the question as a row of the calculator reads it, or null where it has no way to. */
export function readable(node: MathNode, program: Program, names?: Names): string | null {
  if (node.t === 'mo' && node.text === PRIME) return "'";
  const tokens = written(node);
  // A word is a unit or part of a sentence, and dx is no product of two letters.
  if (!tokens || tokens.some(token => UNREAD.test(token) || (/^[A-Za-z]{2,}$/.test(token) && !BUILTINS.has(token)) || (program === 'bc' && token === 'd'))) return null;
  const line = lineOf(linear(node), names);
  return line && parseRow(line, names).ok ? line : null;
}
