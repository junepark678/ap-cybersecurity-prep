/**
 * The practice composite of a form that weighs its keyed questions and its rubric-scored responses equally (#361):
 * 50% of the keyed fraction plus 50% of the rubric fraction, as a percentage of the practice composite. It is a local
 * practice estimate. It is never converted to a 1–5 score, and no official score is claimed for it.
 *
 * Everything is worked out from exact integer counts. The two fractions meet over one denominator, `keyedTotal ×
 * possible`, and only the display rounds: to one decimal of a percent, half away from zero. BigInt keeps the products
 * exact however many points a rubric holds.
 */
export interface CompositeInput {
  /** Keyed questions answered correctly, and all keyed questions counted. */
  correct: number;
  total: number;
  /** Rubric points earned, and every rubric point available. */
  earned: number;
  possible: number;
}

export interface Composite {
  /** The composite as a fraction of 1: `numerator / denominator`, exact. */
  numerator: bigint;
  denominator: bigint;
  /** The percentage in tenths of a percent, rounded half away from zero (never negative here, so half up). */
  tenths: bigint;
  /** The percentage as shown: one decimal, such as `73.4`. */
  display: string;
}

const isCount = (value: number) => Number.isSafeInteger(value) && value >= 0;

/**
 * The composite of exact counts, or null when it cannot be worked out: a count that is not a non-negative integer, more
 * correct than keyed, more earned than possible, or nothing keyed or nothing to earn on one side.
 */
export function practiceComposite({ correct, total, earned, possible }: CompositeInput): Composite | null {
  if (![correct, total, earned, possible].every(isCount) || correct > total || earned > possible || !total || !possible) return null;
  const mcq = BigInt(total);
  const frq = BigInt(possible);
  // 50% × correct/total + 50% × earned/possible, over one denominator.
  const numerator = BigInt(correct) * frq + BigInt(earned) * mcq;
  const denominator = 2n * mcq * frq;
  // Percent in tenths is 1000 × numerator / denominator; add half the divisor before the floor to round half up.
  const tenths = (2n * 1000n * numerator + denominator) / (2n * denominator);
  return { numerator, denominator, tenths, display: `${tenths / 10n}.${tenths % 10n}` };
}
