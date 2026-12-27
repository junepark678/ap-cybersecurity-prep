import { BUILTINS, CONSTANTS, isReservedName } from './functions';
import { LIMITS } from './limits';

/** The names the rows define, each a value (`rate = 3`) or a function (`f(x) = x^2`). */
export type Names = ReadonlyMap<string, 'value' | 'function'>;
export const NO_NAMES: Names = new Map();

const HEAD = /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:=|\(\s*([A-Za-z_][A-Za-z0-9_]*)\s*\)\s*=)/;
const INDEXED = /(?:sum|seq)\s*\(/g;
const WHOLE_NAME = /^\s*([A-Za-z_][A-Za-z0-9_]*)\s*$/;

/** `xy`, `yx`, `xxy`: always a product of the coordinates, so `xy = 1` is a hyperbola and defines nothing. */
const COORDINATES_ONLY = /^[xy]{2,}$/;

/** The names that a list of rows defines. Only the beginning of each row is read. */
export function namesOf(texts: readonly string[]): Names {
  const names = new Map<string, 'value' | 'function'>();
  for (const text of texts.slice(0, LIMITS.maxRows)) {
    const head = text.length > LIMITS.maxCharacters ? null : HEAD.exec(text);
    if (!head || isReservedName(head[1]!) || COORDINATES_ONLY.test(head[1]!)) continue;
    if (head[2] || !names.has(head[1]!)) names.set(head[1]!, head[2] ? 'function' : 'value');
  }
  return names;
}

/** `names` with those of one row: what it defines itself, its parameter, and the index of a sum. */
export function rowNames(text: string, names: Names = NO_NAMES): Names {
  const own = new Map(namesOf([text]));
  for (const [name, kind] of own) if (names.get(name) === 'function' && kind === 'value') own.delete(name);
  const parameter = HEAD.exec(text)?.[2];
  if (parameter && !COORDINATES_ONLY.test(parameter)) own.set(parameter, 'value');
  for (const call of text.matchAll(INDEXED)) {
    const index = WHOLE_NAME.exec(secondArgument(text, call.index + call[0].length))?.[1];
    if (index && !COORDINATES_ONLY.test(index) && !names.has(index) && !own.has(index)) own.set(index, 'value');
  }
  return own.size ? new Map([...names, ...own]) : names;
}

function secondArgument(text: string, from: number): string {
  let depth = 0;
  let start = -1;
  for (let at = from; at < text.length && depth >= 0; at += 1) {
    const c = text[at]!;
    if (c === '(' || c === '{') depth += 1;
    else if (c === ')' || c === '}') depth -= 1;
    else if (c === ',' && depth === 0) {
      if (start >= 0) return text.slice(start, at);
      start = at + 1;
    }
  }
  return '';
}

const isKnown = (name: string, names: Names): boolean => names.has(name) || isReservedName(name) || name === 'theta';

/**
 * How much of a run of letters, digits and `_` is its first name (#715). Known names are taken first and longest; what is no
 * name is a product of its letters, so `xy` is x times y and `axsin` is a, x and sin. A subscript belongs to the name before it.
 */
export function nameLength(run: string, names: Names): number {
  if (run[0] === '_') return run.length;
  let length = 1;
  for (let to = run.length; to > 1; to -= 1) {
    if (isKnown(run.slice(0, to), names) && endsAt(run, to)) { length = to; break; }
  }
  return run[length] === '_' && !run.slice(0, length).includes('_') && run.slice(0, length) !== 'log' ? run.length : length;
}

/** A name does not end inside a number, and one with a subscript not inside a word: `a_1` is not in `a_12`, nor `a_m` in `a_max`. */
function endsAt(run: string, to: number): boolean {
  const [last, next] = [run[to - 1]!, run[to] ?? ''];
  if (/[0-9]/.test(last) && /[0-9]/.test(next)) return false;
  return !run.slice(0, to).includes('_') || !(next === '_' || (/[A-Za-z_]/.test(last) && /[A-Za-z]/.test(next)));
}

/** The letters a function is usually called by. `f(x)` with no such row is a function that is missing, not f times x. */
const FUNCTION_LETTER = /^[fghFGH](?:_|$)/;

/** Whether `name(` calls a function; anything else multiplies. `apart`: a space stands before the parenthesis. */
export function isCall(name: string, names: Names, apart = false): boolean {
  const kind = names.get(name);
  return BUILTINS.has(name) || kind === 'function' || (!kind && !apart && !CONSTANTS.has(name) && FUNCTION_LETTER.test(name));
}
