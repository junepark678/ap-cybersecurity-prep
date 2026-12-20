/**
 * Student-produced numeric responses (#372): the entry rules, the format check a response field shows, and the grader
 * that routing and results share. Every rule comes from the certified specification
 * (`specs/sat/responses-and-scoring.md`, "Entry rules" and "Local practice assumptions"):
 *
 * - an entry is one integer, decimal or fraction, at most five characters, or six when it begins with a minus sign;
 *   the decimal point, minus sign and fraction slash each count as a character;
 * - mixed numbers, commas, percent signs, currency signs (wall log F5) and spaces (a local assumption) are rejected;
 * - an entry whose value equals an accepted value is correct, in any form that fits;
 * - only a decimal answer longer than the space may be approximated (lines 23-25): its value cut off toward zero, or
 *   rounded half away from zero, at as many decimal places as fit after its whole part, is also correct, in any form
 *   that fits; a value cut or rounded at fewer places is not (wall log X5 and F14: "the rejection example governs").
 *
 * The answer key holds exact values (an integer, decimal or fraction of any length). The grader works on those exact
 * values with whole-number arithmetic: it never evaluates an expression, never converts to floating point and applies
 * no tolerance. It keeps no state and touches nothing outside its arguments, so the calculator, the sitting and the
 * results all reach the same verdict on the same text. The response itself is never trimmed or rewritten.
 */

/** The longest entry, in characters, for an answer that does not begin with a minus sign. */
export const ENTRY_LIMIT = 5;
/** The longest entry, in characters, when it begins with a minus sign. */
export const NEGATIVE_ENTRY_LIMIT = 6;

export type EntryForm = 'integer' | 'decimal' | 'fraction';

/**
 * Why an entry does not follow the rules, in the order they are checked. `sign` (a lone minus sign) and `unfinished`
 * ("3/", "4.", ".") are starts that one more digit completes within the limit; `room` is such a start that already
 * uses every character ("1234/"), so it can only be shortened or rewritten. Every other problem needs a change to what
 * is already there.
 */
export type EntryProblem =
  | 'space' | 'mixed' | 'comma' | 'percent' | 'symbol' | 'minus' | 'sign' | 'unfinished' | 'room' | 'shape' | 'zero'
  | 'long';

/** An exact value: `n / d` with `d` positive. Not necessarily in lowest terms. */
export interface ExactValue { readonly n: bigint; readonly d: bigint }

export type EntryCheck =
  | { status: 'blank'; length: number; limit: number }
  | { status: 'invalid'; problem: EntryProblem; length: number; limit: number }
  | {
    status: 'valid'; form: EntryForm; negative: boolean; length: number; limit: number; value: ExactValue;
    /** Digits after the decimal point; 0 for an integer or a fraction. */
    places: number;
    /** A fraction's numerator and denominator digits, as typed. */
    numerator?: string; denominator?: string;
  };

export type Grade = 'blank' | 'invalid' | 'correct' | 'incorrect';

// Characters an entry may hold at all; everything else is reported before its shape is read.
const ALLOWED = /^[0-9./-]*$/;
// A mixed number: a whole number, a gap, then a fraction ("1 3/4").
const MIXED = /^-?[0-9]+\s+[0-9]+\/[0-9]+$/;
// One numeral: an optional leading minus, then a fraction of whole numbers, a decimal with at least one digit after the
// point, or a whole number. Groups: 1 minus, 2 numerator, 3 denominator, 4 whole part, 5 decimal digits, 6 integer.
const NUMERAL = /^(-?)(?:([0-9]+)\/([0-9]+)|([0-9]*)\.([0-9]+)|([0-9]+))$/;
// A start that one more digit finishes: a lone minus, a numerator and its slash, or digits and a point.
const UNFINISHED = /^-?(?:[0-9]+\/|[0-9]*\.)?$/;
// ECMAScript white space and line terminators, the set `String.prototype.trim` removes.
const BLANK = /^\s*$/;
const SPACE = /\s/;

/** The character limit for an entry as typed: six once it begins with a minus sign, otherwise five. */
export const entryLimit = (raw: string) => raw.startsWith('-') ? NEGATIVE_ENTRY_LIMIT : ENTRY_LIMIT;

/** Characters as a reader counts them: one per code point, so an emoji or a combining mark is not counted twice. */
export const entryLength = (raw: string) => [...raw].length;

const TEN = 10n;
const pow10 = (places: number) => TEN ** BigInt(places);
const abs = (value: bigint) => value < 0n ? -value : value;

interface Numeral {
  negative: boolean; form: EntryForm; value: ExactValue; places: number;
  numerator?: string; denominator?: string;
}

/** Reads one numeral of the shared grammar, or null. A zero denominator is reported through `value.d === 0n`. */
function numeral(text: string): Numeral | null {
  const match = NUMERAL.exec(text);
  if (!match) return null;
  const [, minus, numerator, denominator, whole, decimals, integer] = match;
  const negative = minus === '-';
  const sign = negative ? -1n : 1n;
  if (numerator !== undefined)
    return { negative, form: 'fraction', places: 0, numerator, denominator,
      value: { n: sign * BigInt(numerator), d: BigInt(denominator) } };
  if (decimals !== undefined)
    return { negative, form: 'decimal', places: decimals.length,
      value: { n: sign * BigInt(whole + decimals), d: pow10(decimals.length) } };
  return { negative, form: 'integer', places: 0, value: { n: sign * BigInt(integer), d: 1n } };
}

/**
 * The format of a response as typed, without any key: what a response field may show while the student works. Nothing
 * here says whether the answer is right. A response that is empty or only white space is blank.
 */
export function readEntry(raw: string): EntryCheck {
  const length = entryLength(raw);
  const limit = entryLimit(raw);
  if (BLANK.test(raw)) return { status: 'blank', length, limit };
  const invalid = (problem: EntryProblem): EntryCheck => ({ status: 'invalid', problem, length, limit });
  if (MIXED.test(raw)) return invalid('mixed');
  if (SPACE.test(raw)) return invalid('space');
  if (raw.includes(',')) return invalid('comma');
  if (raw.includes('%')) return invalid('percent');
  if (!ALLOWED.test(raw)) return invalid('symbol');
  if (raw.lastIndexOf('-') > 0) return invalid('minus');
  const read = numeral(raw);
  // A start needs one more digit: with no character left for it, it cannot be finished, only shortened or rewritten.
  if (!read) {
    if (!UNFINISHED.test(raw)) return invalid('shape');
    if (length > limit) return invalid('long');
    if (length === limit) return invalid('room');
    return invalid(raw === '-' ? 'sign' : 'unfinished');
  }
  if (read.value.d === 0n) return invalid('zero');
  if (length > limit) return invalid('long');
  const { form, negative, value, places, numerator, denominator } = read;
  return {
    status: 'valid', form, negative, length, limit, value, places,
    ...(form === 'fraction' ? { numerator, denominator } : {})
  };
}

/** An accepted value from the answer key: a numeral of the same grammar, of any length, with a nonzero denominator. */
export function keyValue(key: string): ExactValue | null {
  const read = numeral(key);
  return read && read.value.d !== 0n ? read.value : null;
}

/**
 * Whether a key can be answered at all within the limits: its whole part must fit in five digits. Every such value has
 * at least one correct entry: its exact decimal when that fits, and otherwise its value cut off at the places that fit.
 */
export function enterableKey(key: string): boolean {
  const value = keyValue(key);
  return !!value && abs(value.n) < 100_000n * value.d;
}

const same = (a: ExactValue, b: ExactValue) => a.n * b.d === b.n * a.d;

/** Digits of the whole part, cut off toward zero; a value below one has none, since its zero may be left out. */
const wholeDigits = (value: ExactValue) => {
  const whole = abs(value.n) / value.d;
  return whole === 0n ? 0 : whole.toString().length;
};

/**
 * Whether the exact value, written as a decimal in its shortest form, fits the space: no padding zero, no trailing
 * zero, and no zero before the point of a value below one (".4375"). A value that needs more than four decimal places
 * never fits, and one that does not end at all (2/3) is not a decimal answer of any length.
 */
function decimalFits(value: ExactValue): boolean {
  const room = ENTRY_LIMIT;
  for (let places = 0; places < room; places++) {
    if ((abs(value.n) * pow10(places)) % value.d !== 0n) continue;
    // The whole number zero is written "0"; a fraction of one writes no zero before its point.
    const written = places === 0 ? Math.max(1, wholeDigits(value)) : wholeDigits(value) + 1 + places;
    return written <= room;
  }
  return false;
}

/**
 * How many decimal places fit after the whole part (cut off toward zero) and the point: four below one (".6667"),
 * none once a point and a digit no longer fit (1234.56 is entered as a whole number). The sign has its own character.
 */
const placesThatFit = (value: ExactValue) => Math.max(0, ENTRY_LIMIT - wholeDigits(value) - 1);

/**
 * The approximate values a key also accepts (lines 23-25 and 51-54): none when its exact decimal fits the space;
 * otherwise the value cut off toward zero and the value rounded half away from zero, both at the most places that fit.
 * They are values, not spellings: 9.99996 rounded at three places is 10.000, which is entered as 10.00 or any equal
 * form that fits. A value cut or rounded at fewer places (4.37 for 4.37682) is never accepted.
 */
export function keyApproximations(value: ExactValue): ExactValue[] {
  if (decimalFits(value)) return [];
  const places = placesThatFit(value);
  const sign = value.n < 0n ? -1n : 1n;
  const scaled = abs(value.n) * pow10(places);
  const cut = scaled / value.d;
  const rounded = (2n * scaled + value.d) / (2n * value.d);
  const d = pow10(places);
  return cut === rounded ? [{ n: sign * cut, d }] : [{ n: sign * cut, d }, { n: sign * rounded, d }];
}

const matches = (entry: ExactValue, key: ExactValue) =>
  same(entry, key) || keyApproximations(key).some(value => same(entry, value));

/** The accepted values of a numeric key: one value, or a list of values any of which is correct. */
export function keyValues(key: string | readonly string[]): ExactValue[] {
  const forms = typeof key === 'string' ? [key] : key;
  if (!forms.length) throw new RangeError('A numeric key needs at least one accepted value');
  return forms.map(form => {
    const value = keyValue(form);
    if (!value) throw new RangeError(`Not an exact numeric value: ${JSON.stringify(form)}`);
    return value;
  });
}

/**
 * Grades a response, exactly as it was typed, against a numeric key. Blank and invalid responses are never correct;
 * the caller decides whether a blank counts apart from a wrong answer. A key that is not an exact value throws: the
 * loader rejects such keys, so reaching one here is a defect, not a wrong answer.
 */
export function gradeEntry(raw: string | null | undefined, key: string | readonly string[]): Grade {
  const values = keyValues(key);
  const entry = readEntry(raw ?? '');
  if (entry.status !== 'valid') return entry.status;
  return values.some(value => matches(entry.value, value)) ? 'correct' : 'incorrect';
}
