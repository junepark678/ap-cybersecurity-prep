/**
 * An independent oracle for the student-produced response grader (#372), for tests only. The grader reads an entry and
 * compares exact values with whole-number BigInt arithmetic. This oracle works the other way round: from a key written
 * as a small fraction, it writes out every entry string the rules accept, using long division on ordinary numbers and
 * digit-by-digit string rounding. The two share no code, so a test can compare them over every string of a universe.
 *
 * Rules, restated from `specs/sat/responses-and-scoring.md`: an entry is at most five characters, or six with a
 * leading minus sign; it is an integer, a decimal or a fraction of whole numbers; any form with the key's exact value
 * is accepted; a decimal that fills the space, cut off or rounded at its last place, is accepted.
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

/** Every entry string the rules accept for the key. */
export function acceptedEntries(key: OracleKey): Set<string> {
  if (!Number.isInteger(key.num) || !Number.isInteger(key.den) || key.den <= 0 || Math.abs(key.num) > 1e9 || key.den > 1e9)
    throw new RangeError('The oracle takes a small fraction with a positive denominator');
  const accepted = new Set<string>();
  const zero = key.num === 0;
  const magnitude = Math.abs(key.num);
  // Zero has no sign; every other key has its own.
  const signs = zero ? ['', '-'] : [key.num < 0 ? '-' : ''];
  const add = (text: string, sign: string) => { if (text.length <= limitFor(sign)) accepted.add(text); };
  const expansion = longDivision(magnitude, key.den, 12);

  for (const sign of signs) {
    const room = limitFor(sign) - sign.length;
    // Exact decimals and integers: the terminating expansion, any leading zeros, any trailing zeros.
    if (expansion.exact !== null) {
      const fractionDigits = expansion.digits.slice(0, expansion.exact);
      const wholes = padded(expansion.whole, room);
      if (expansion.whole === '0') wholes.push('');
      for (const whole of wholes) {
        if (!fractionDigits && whole) add(sign + whole, sign);
        for (let zeros = 0; whole.length + 1 + fractionDigits.length + zeros <= room; zeros++) {
          const tail = fractionDigits + '0'.repeat(zeros);
          if (tail) add(`${sign}${whole}.${tail}`, sign);
        }
      }
    }
    // Exact fractions: every denominator that leaves room for a slash and a numerator digit, every numerator that makes
    // the value, and their leading zeros.
    for (let den = 1; String(den).length <= room - 2; den++) {
      if ((magnitude * den) % key.den !== 0) continue;
      const num = String((magnitude * den) / key.den);
      for (const top of padded(num, room))
        for (const bottom of padded(String(den), room - top.length - 1)) add(`${sign}${top}/${bottom}`, sign);
    }
  }

  // Cut-off and rounded decimals that fill the space: for each count of places, the expansion's digits as they stand
  // and rounded up when the next digit is 5 or more, each with and without a lone leading zero.
  for (let places = 0; places <= 5; places++) {
    const cut = { whole: expansion.whole, digits: expansion.digits.slice(0, places) };
    const forms = [cut];
    if (Number(expansion.digits[places]) >= 5) forms.push(roundUp(cut.whole, cut.digits));
    for (const { whole, digits } of forms) {
      const isZero = /^0*$/.test(whole + digits);
      for (const sign of isZero ? ['', '-'] : [key.num < 0 ? '-' : '']) {
        const limit = limitFor(sign);
        const written = places === 0 ? [sign + whole] : [`${sign}${whole}.${digits}`, ...(whole === '0' ? [`${sign}.${digits}`] : [])];
        for (const text of written) {
          // Full: at the limit with digits after the point; a whole number with no room for a point and a digit.
          if (places > 0 ? text.length === limit : text.length + 2 > limit && text.length <= limit) accepted.add(text);
        }
      }
    }
  }
  return accepted;
}

/** Every string of `alphabet` from length 0 to `length`, each with `prefix` in front. */
export function* strings(alphabet: string, length: number, prefix = ''): Generator<string> {
  yield prefix;
  if (length === 0) return;
  for (const character of alphabet) yield* strings(alphabet, length - 1, prefix + character);
}
