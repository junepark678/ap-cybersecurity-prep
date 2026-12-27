/**
 * The result of one row taken into another (#718), with every digit it has: `ans(0.3333333333333333)`. The engine reads it
 * as that number, its sign included, so that a third times 3 is 1; it is no function and no name, and it stays what it was
 * when the row it came from changes or goes. The field draws it as one thing, a few digits and the sign that there are more.
 */
export const KEPT = /ans\((-?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\)/y;
export const keptText = (value: number): string => `ans(${value})`;

/** The number of a kept one, or null for any other text. */
export function keptValue(text: string): number | null {
  KEPT.lastIndex = 0;
  const found = KEPT.exec(text);
  return found && found[0].length === text.length ? Number(found[1]) : null;
}

/** Digits of a kept number that are drawn. */
const FEW = 6;
/** The rounding of a computation, beside the number's own size. */
const NOISE = 4 * Number.EPSILON;

/** The number in digits that anybody could have typed, where it has no more of them than are shown for a result; null else. */
export function plainDigits(value: number): string | null {
  const text = String(value);
  if (Math.abs(value) >= 1e15) return null;
  if (Number.isInteger(value)) return text;
  const short = Number(value.toPrecision(10));
  return /^-?[0-9.]+$/.test(String(short)) && Math.abs(short - value) <= NOISE * Math.abs(value) ? String(short) : null;
}

/**
 * What is drawn of a kept number: all of it, or its first digits and `…`, and the power of ten it is multiplied by, where a
 * result has one. Never rounded: the digits shown are its own.
 */
export function keptShown(value: number): { readonly digits: string; readonly exponent: number | null } {
  const short = Number(value.toPrecision(10));
  const all = Math.abs(short - value) <= NOISE * Math.abs(value);
  const size = Math.abs(value);
  const said = all ? short : Number(value.toPrecision(15));
  const [mantissa, exponent] = (size >= 1e10 || (size < 1e-6 && value !== 0) ? said.toExponential() : String(said)).split('e') as [string, string?];
  const digits = mantissa.replace('-', '−');
  const power = exponent === undefined ? null : Number(exponent);
  if (all) return { digits, exponent: power };
  // All before the point, and after it as far as makes six from the first digit that is not 0.
  const [whole, after = ''] = digits.split('.') as [string, string?];
  const before = whole.replace(/^−?0?/, '').length;
  const room = before ? Math.max(0, FEW - before) : /^0*/.exec(after)![0].length + FEW;
  return { digits: `${room && after ? `${whole}.${after.slice(0, room)}` : whole}…`, exponent: power };
}
