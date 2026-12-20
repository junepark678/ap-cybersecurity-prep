/**
 * An independent oracle for the student-produced response grader (#372), for tests only. The grader reads an entry and
 * compares exact values with whole-number BigInt arithmetic. This oracle works the other way round: from a key written
 * as a small fraction, it writes out every entry string the rules accept, using long division on ordinary numbers and
 * digit-by-digit string rounding. The two share no code, so a test can compare them over every string of a universe.
 *
 * Rules, restated from `specs/sat/responses-and-scoring.md`: an entry is at most five characters, or six with a
 * leading minus sign; it is an integer, a decimal or a fraction of whole numbers; any form with the key's exact value
 * is accepted (lines 16-20). "If a decimal answer is longer than the available space, enter as many digits as fit,
 * either truncated or rounded" (lines 23-25): so when the answer, written out as a decimal, fits in no form, the oracle
 * takes each way of writing it the whole part allows (below one, with the zero before the point and without it), writes
 * its digits in that form one place at a time until the next would not fit, and accepts the value cut off there, or
 * rounded there half away from zero (the digits of the magnitude rounded up on a 5 or more), written in that same form
 * with any trailing zeros, or as a whole number or a fraction.
 */

export interface OracleKey { num: number; den: number }

const limitFor = (sign: string) => sign === '-' ? 6 : 5;

/** Leading-zero paddings of a digit string, shortest first, up to `room` characters. */
function padded(digits: string, room: number): string[] {
  const out: string[] = [];
  for (let text = digits; text.length <= room; text = `0${text}`) out.push(text);
  return out;
}

/** The whole part and `count` decimal digits of num/den (num >= 0), by schoolbook long division. */
function longDivision(num: number, den: number, count: number): { whole: string; digits: string; exact: number | null } {
  let remainder = num % den;
  let digits = '';
  let exact: number | null = remainder === 0 ? 0 : null;
  for (let index = 0; index < count; index++) {
    remainder *= 10;
    digits += String(Math.floor(remainder / den));
    remainder %= den;
    if (remainder === 0 && exact === null) exact = index + 1;
  }
  return { whole: String(Math.floor(num / den)), digits, exact };
}

/** Adds one unit in the last place of a decimal written as whole part and digits, carrying by hand. */
function roundUp(whole: string, digits: string): { whole: string; digits: string } {
  const chars = (whole + digits).split('');
  let at = chars.length - 1;
  while (at >= 0 && chars[at] === '9') { chars[at] = '0'; at--; }
  if (at < 0) chars.unshift('1');
  else chars[at] = String(Number(chars[at]) + 1);
  const all = chars.join('');
  return { whole: all.slice(0, all.length - digits.length), digits: all.slice(all.length - digits.length) };
}

/** A decimal as it is shortest written: no zero before the point of a value below one, and no point without digits. */
const shortest = (whole: string, digits: string) => digits ? `${whole === '0' ? '' : whole}.${digits}` : whole;

/** How a decimal below one is written: without the zero before its point, or with it (and any padding zeros). */
type Lead = 'bare' | 'zero';

/**
 * Adds every string within the limit whose value is the magnitude num/den with the given sign: as a whole number with
 * any leading zeros, as a decimal with any leading and trailing zeros, and as every fraction of whole numbers equal to
 * it, with any leading zeros. With `lead`, a decimal below one is written only in that form. Zero has no sign, so it
 * is written with and without a minus sign.
 */
function writeValue(accepted: Set<string>, negative: boolean, num: number, den: number, lead?: Lead) {
  const add = (text: string, sign: string) => { if (text.length <= limitFor(sign)) accepted.add(text); };
  const expansion = longDivision(num, den, 12);
  for (const sign of num === 0 ? ['', '-'] : [negative ? '-' : '']) {
    const room = limitFor(sign) - sign.length;
    // Exact decimals and integers: the terminating expansion, any leading zeros, any trailing zeros.
    if (expansion.exact !== null) {
      const fractionDigits = expansion.digits.slice(0, expansion.exact);
      const padding = padded(expansion.whole, room);
      if (!fractionDigits) for (const whole of padding) add(sign + whole, sign);
      const below = expansion.whole === '0';
      const wholes = !below ? padding : lead === 'bare' ? [''] : lead === 'zero' ? padding : [...padding, ''];
      for (const whole of wholes) {
        for (let zeros = 0; whole.length + 1 + fractionDigits.length + zeros <= room; zeros++) {
          const tail = fractionDigits + '0'.repeat(zeros);
          if (tail) add(`${sign}${whole}.${tail}`, sign);
        }
      }
    }
    // Exact fractions: every denominator that leaves room for a slash and a numerator digit, every numerator that makes
    // the value, and their leading zeros.
    for (let bottom = 1; String(bottom).length <= room - 2; bottom++) {
      if ((num * bottom) % den !== 0) continue;
      const top = String((num * bottom) / den);
      for (const numerator of padded(top, room))
        for (const denominator of padded(String(bottom), room - numerator.length - 1)) add(`${sign}${numerator}/${denominator}`, sign);
    }
  }
}

/** Every entry string the rules accept for the key. */
export function acceptedEntries(key: OracleKey): Set<string> {
  if (!Number.isInteger(key.num) || !Number.isInteger(key.den) || key.den <= 0 || Math.abs(key.num) > 1e9 || key.den > 1e9)
    throw new RangeError('The oracle takes a small fraction with a positive denominator');
  const accepted = new Set<string>();
  const negative = key.num < 0;
  const magnitude = Math.abs(key.num);
  writeValue(accepted, negative, magnitude, key.den);

  // The answer written out as a decimal. One that ends, and fits as written, is entered exactly and never shortened.
  const room = limitFor('');
  const expansion = longDivision(magnitude, key.den, 12);
  if (expansion.exact !== null && shortest(expansion.whole, expansion.digits.slice(0, expansion.exact)).length <= room)
    return accepted;

  // Each way of writing the whole part: below one, ".ddd" and "0.ddd"; otherwise the whole part as it is.
  const ways: { whole: string; lead?: Lead }[] = expansion.whole === '0'
    ? [{ whole: '', lead: 'bare' }, { whole: '0', lead: 'zero' }] : [{ whole: expansion.whole }];
  for (const { whole: written, lead } of ways) {
    // As many digits as fit in this form: write one more place at a time until the next would not fit.
    let places = 0;
    while (`${written}.${expansion.digits.slice(0, places + 1)}`.length <= room) places++;
    const cut = { whole: expansion.whole, digits: expansion.digits.slice(0, places) };
    const shortened = [cut];
    if (Number(expansion.digits[places]) >= 5) shortened.push(roundUp(cut.whole, cut.digits));
    // Each shortened value in this form, with trailing zeros or without, or as a whole number or a fraction: 10.000
    // as 10.00, 10.0 or 10.
    for (const { whole, digits } of shortened) writeValue(accepted, negative, Number(whole + digits), 10 ** digits.length, lead);
  }
  return accepted;
}

/** Every string of `alphabet` from length 0 to `length`, each with `prefix` in front. */
export function* strings(alphabet: string, length: number, prefix = ''): Generator<string> {
  yield prefix;
  if (length === 0) return;
  for (const character of alphabet) yield* strings(alphabet, length - 1, prefix + character);
}
