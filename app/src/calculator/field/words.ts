import { calculatorFieldText as own } from '../../text/calculator-field';
import { fillMath, mathFunctions, mathSpeech, mathWords } from '../../text/math';
import { INVERSE, isFunction, tokens, type Atom, type Box, type Row } from './tree';

const SIGNS: Readonly<Record<string, string>> = { '*': '⋅', '-': '−' };
const sign = (c: string): string => mathWords[SIGNS[c] ?? c] ?? c;
const INVERSES = new Map(Object.entries(INVERSE).map(([name, inverse]) => [inverse, name]));
const letters = (atoms: Row): string => atoms.map(atom => (atom.t === 'char' ? atom.c : '')).join('');
const named = (name: string): string => (/^[A-Z]$/.test(name) ? fillMath(mathSpeech.capital, { letter: name }) : name);
const functionName = (name: string): string => {
  const inverse = INVERSES.get(name);
  return inverse ? fillMath(own.inverse, { name: mathFunctions[inverse]! }) : mathFunctions[name] ?? name;
};
const wordName = (name: string): string => (name === 'pi' ? mathWords['π']! : name === 'theta' ? mathWords['θ']! : functionName(name));
/** One number or name needs no word that says where it ends. */
const simple = (row: Row): boolean => tokens(row).length === 1 && row.every(atom => atom.t === 'char' || atom.t === 'word');

/** A row in the words a screen reader says, in reading order. */
export function words(row: Row): string {
  return speak(row).replace(/ {2,}/g, ' ').replace(/ ([,;])/g, '$1').trim();
}

const slot = (row: Row): string => (row.length ? speak(row) : own.blank);

function speak(row: Row): string {
  const list: string[] = [];
  let calls = false;
  for (const { kind, from, to } of tokens(row)) {
    const atom = row[from]!;
    const called = calls;
    calls = kind === 'name' || (atom.t === 'word' && isFunction(atom.name)) || (calls && atom.t === 'pow');
    if (kind === 'space') continue;
    if (kind === 'number') list.push(letters(row.slice(from, to)));
    else if (kind === 'name') list.push(name(row.slice(from, to)));
    else if (atom.t === 'word') list.push(wordName(atom.name));
    else if (atom.t === 'char') list.push(sign(atom.c));
    else if (atom.t === 'pow' && row[from - 1]?.t === 'word' && letters(atom.slots[0]!) === '-1') list.push(fillMath(own.inverse, { name: list.pop()! }));
    else if (atom.t === 'pow') list.push(power(list.pop() ?? own.blank, atom.slots[0]!));
    else if (atom.t === 'paren' && called) {
      const body = atom.slots[0]!;
      list.push(fillMath(simple(body) ? own.call : own.callGroup, { name: list.pop()!, body: slot(body) }));
    } else list.push(box(atom as Box));
  }
  return list.join(' ');
}

function name(atoms: readonly Atom[]): string {
  const last = atoms[atoms.length - 1]!;
  const base = atoms[0]!.t === 'word' ? wordName(atoms[0]!.name) : named(letters(atoms));
  if (last.t !== 'sub') return base;
  const sub = last.slots[0]!;
  return fillMath(simple(sub) || !sub.length ? mathSpeech.subscript : mathSpeech.subscriptEnd, { base, sub: slot(sub) });
}

function power(base: string, raised: Row): string {
  const text = letters(raised);
  if (raised.length === 1 && text === '2') return fillMath(mathSpeech.squared, { base });
  if (raised.length === 1 && text === '3') return fillMath(mathSpeech.cubed, { base });
  return fillMath(simple(raised) || !raised.length ? mathSpeech.power : mathSpeech.powerEnd, { base, sup: slot(raised) });
}

function box({ t, slots }: Box): string {
  const said = slots.map(slot);
  switch (t) {
    case 'frac': return fillMath(slots.every(simple) ? mathSpeech.simpleFraction : mathSpeech.fraction, { num: said[0]!, den: said[1]! });
    case 'sqrt': return fillMath(mathSpeech.squareRoot, { body: said[0]! });
    case 'root': return letters(slots[0]!) === '3' ? fillMath(mathSpeech.cubeRoot, { body: said[1]! }) : fillMath(mathSpeech.root, { index: said[0]!, body: said[1]! });
    case 'abs': return fillMath(mathSpeech.absolute, { body: said[0]! });
    case 'floor': return fillMath(own.floor, { body: said[0]! });
    case 'integral': return fillMath(own.integral, { integral: fillMath(mathSpeech.integralFromTo, { name: mathWords['∫']!, sub: said[0]!, sup: said[1]! }), body: said[2]! });
    case 'derivative': return fillMath(own.derivative, { body: said[0]!, at: said[1]! });
    case 'sum': return fillMath(own.sum, { sum: fillMath(mathSpeech.sumFromTo, { sub: fillMath(own.sumFrom, { index: said[0]!, from: said[1]! }), sup: said[2]! }), body: said[3]! });
    case 'cases': {
      const lines: string[] = [];
      for (let at = 0; at < slots.length; at += 2) {
        const bare = !slots[at + 1]!.length;
        lines.push(bare && at && at === slots.length - 2 ? fillMath(mathSpeech.caseOtherwise, { value: said[at]!, condition: own.otherwise })
          : fillMath(mathSpeech.caseWhen, { value: said[at]!, condition: said[at + 1]! }));
      }
      return fillMath(mathSpeech.piecewise, { body: lines.join('; ') });
    }
    case 'pow': case 'sub': return said[0]!;
    default: return `${sign('(')} ${said[0]} ${sign(')')}`;
  }
}
