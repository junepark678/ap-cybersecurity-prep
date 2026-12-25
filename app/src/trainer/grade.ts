// Marks a response to a Trainer item (ADR 0010 section 3.3). Numbers are compared as exact fractions, never in
// floating point.
import { gradeEntry, keyValue, keyValues, type ExactValue } from '../contracts/numeric-entry';
import type { TrainerItem } from '../content/generated/trainer';

/** The most characters a plain numeric entry holds. */
export const PLAIN_LIMIT = 16;

/**
 * `feedback` and `trap` are those of the chosen option, or of the `near` value a typed response matched.
 * `not-a-number`: the text cannot be read as a number, or a short answer is blank. It is neither right nor wrong and
 * nothing is recorded.
 */
export type Grade =
  | { status: 'right' | 'wrong'; feedback: string | null; trap: string | null }
  | { status: 'not-a-number' };

type Answer = TrainerItem['answer'];
type Typed = Extract<Answer, { kind: 'numeric' | 'short' }>;

const NOT_A_NUMBER: Grade = { status: 'not-a-number' };

/** `|a - b| <= tolerance`, with whole numbers only. */
function within(a: ExactValue, b: ExactValue, tolerance: ExactValue): boolean {
  const gap = a.n * b.d - b.n * a.d;
  return (gap < 0n ? -gap : gap) * tolerance.d <= tolerance.n * a.d * b.d;
}

/** Right when the response matches an accepted value, otherwise wrong, with the feedback of the `near` value it matches. */
function judge(answer: Typed, matches: (value: string) => boolean): Grade {
  if (answer.accept.some(matches)) return { status: 'right', feedback: null, trap: null };
  const near = answer.near.find(({ value }) => matches(value));
  return { status: 'wrong', feedback: near?.feedback ?? null, trap: near?.trap ?? null };
}

const NORMALIZE = {
  exact: (text: string) => text,
  case: (text: string) => text.toLowerCase(),
  space: (text: string) => text.replace(/\s+/g, ' ')
};

/** `given` is an option id, the typed text, or null for "I don't know", which is wrong. */
export function gradeAnswer(answer: Answer, given: string | null): Grade {
  if (given === null) return { status: 'wrong', feedback: null, trap: null };
  if (answer.kind === 'choice') {
    const option = answer.options.find(({ id }) => id === given);
    if (!option) throw new RangeError(`Not an option of this item: ${given}`);
    return { status: option.correct ? 'right' : 'wrong', feedback: option.feedback, trap: option.trap ?? null };
  }
  if (answer.kind === 'short') {
    // A phone keyboard adds a space after a word, so the ends are trimmed in every mode.
    const normalize = (text: string) => NORMALIZE[answer.normalize](text.trim());
    const response = normalize(given);
    if (!response) return NOT_A_NUMBER;
    return judge(answer, value => normalize(value) === response);
  }
  if (answer.entry === 'sat') {
    const entry = gradeEntry(given, answer.accept);
    if (entry === 'blank' || entry === 'invalid') return NOT_A_NUMBER;
    return judge(answer, value => gradeEntry(given, value) === 'correct');
  }
  // Spaces around a number are a keyboard's habit, not part of it, and U+2212 is the minus sign some keyboards type.
  const text = given.trim().replace(/\u2212/g, '-');
  const response = text.length <= PLAIN_LIMIT ? keyValue(text) : null;
  if (!response) return NOT_A_NUMBER;
  const [tolerance] = keyValues(answer.tolerance ?? '0');
  return judge(answer, value => within(response, keyValues(value)[0], tolerance));
}
