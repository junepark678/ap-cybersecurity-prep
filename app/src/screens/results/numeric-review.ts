import {
  entryLength, entryLimit, keyApproximations, keyValue, readEntry, type DecimalLead, type EntryProblem, type ExactValue,
} from '../../contracts/numeric-entry';
import { LEGACY_NUMERIC_GRADER, type NumericGrader } from '../../engine/plan';
import { alternativesOf, entryProblemText, t, text } from '../../text/catalogue';

/**
 * What the question review (#373) says about a numeric question, worked out by the grader the attempt is scored with,
 * so the review can never disagree with the outcome beside it. Nothing here grades: the shared grader's own key values,
 * approximations and format check (contracts/numeric-entry.ts, #372) are only put into words.
 */

const PROBLEMS: Record<EntryProblem, keyof typeof text> = entryProblemText;
const SPACE_RUN = /(\s+)|(\S+)/gu;
const same = (a: ExactValue, b: ExactValue) => a.n * b.d === b.n * a.d;

/** What a numeric key accepts: every distinct value, and for a value too long to fit, its cut-off and rounded forms. */
export interface NumericKeyText { accepts: string; rounding: string[] }

/**
 * An approximation as it may be entered: its form's places, with the zero before the point only in the form that has
 * it. Rounding can carry into the whole part (9.99996 rounds to 10.000 at three places); such a value drops trailing
 * zeros until it fits, as the grader allows (10.00).
 */
export function approximationText(value: ExactValue, lead?: DecimalLead): string {
  const places = value.d.toString().length - 1;
  const negative = value.n < 0n;
  const digits = (negative ? -value.n : value.n).toString().padStart(places + 1, '0');
  const whole = digits.slice(0, digits.length - places);
  let written = places ? `${lead === 'bare' && /^0+$/.test(whole) ? '' : whole}.${digits.slice(digits.length - places)}` : whole;
  const sign = negative ? '-' : '';
  while (entryLength(sign + written) > entryLimit(sign + written) && /\.[0-9]*0$/.test(written)) written = written.slice(0, -1);
  return sign + written.replace(/\.$/, '');
}

/**
 * The approximations a key accepts, as they may be entered, with the form each belongs to. One that no entry can hold
 * (99999.5 rounds to 100000, a sixth character) is left out: nothing typed can match it.
 */
export function enteredApproximations(value: ExactValue): { written: string; lead?: DecimalLead }[] {
  return keyApproximations(value).map(entry => ({ written: approximationText(entry.value, entry.lead), ...(entry.lead ? { lead: entry.lead } : {}) }))
    .filter(({ written }) => entryLength(written) <= entryLimit(written));
}

function roundingText(form: string, value: ExactValue): string[] {
  const approximations = enteredApproximations(value);
  if (!approximations.length) return [];
  const written = (lead?: DecimalLead) => approximations.filter(entry => entry.lead === lead).map(entry => entry.written);
  const plain = written();
  const forms = plain.length ? alternativesOf(plain)
    : t('planReviewNumericLeads', { bare: alternativesOf(written('bare')), zero: alternativesOf(written('zero')) });
  return [t('planReviewNumericRounded', { value: form, forms })];
}

/**
 * The key as the attempt's grader reads it. The shared grader accepts any value equal to one of the key's values, so
 * each distinct value is named once, by the first form the key lists it in, and any approximation it allows is spelt
 * out. Routing v1, kept for attempts begun before #372, accepts exactly the listed forms.
 */
export function numericKeyText(key: string | readonly string[], grader: NumericGrader): NumericKeyText {
  const forms = typeof key === 'string' ? [key] : [...key];
  if (grader === LEGACY_NUMERIC_GRADER) return { accepts: t('planReviewListedKey', { forms: alternativesOf(forms) }), rounding: [] };
  const distinct: { form: string; value: ExactValue }[] = [];
  for (const form of forms) {
    const value = keyValue(form);
    if (value && !distinct.some(seen => same(seen.value, value))) distinct.push({ form, value });
  }
  const accepts = distinct.length === 1 ? t('planReviewNumericKey', { value: distinct[0].form })
    : t('planReviewNumericKeys', { values: alternativesOf(distinct.map(({ form }) => form)) });
  return { accepts, rounding: distinct.flatMap(({ form, value }) => roundingText(form, value)) };
}

/** A response as typed, in runs, each white-space run marked so it can be drawn visibly. */
export interface ShownEntry { runs: { text: string; space: boolean }[]; problem: string | null }

/**
 * A numeric response exactly as it was typed, white space included, and why the grader refused it, in the response
 * field's own words. Routing v1 trims and compares text, so it refuses nothing for its form and names no problem.
 */
export function shownEntry(raw: string, grader: NumericGrader): ShownEntry {
  const runs = [...raw.matchAll(SPACE_RUN)].map(match => ({ text: match[0], space: match[1] !== undefined }));
  const check = readEntry(raw);
  const problem = grader !== LEGACY_NUMERIC_GRADER && check.status === 'invalid'
    ? t('planReviewInvalidEntry', { problem: t(PROBLEMS[check.problem], { limit: check.limit }) }) : null;
  return { runs, problem };
}
