import {
  ENTRY_LIMIT, entryLength, entryLimit, keyApproximations, keyValue, readEntry, type DecimalLead, type EntryProblem,
  type ExactValue,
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

const typeable = (written: string) => readEntry(written).status === 'valid';
const gcd = (a: bigint, b: bigint): bigint => b === 0n ? a : gcd(b, a % b);

/** A value's shortest exact decimal, with no zero before the point below one (".4375"), or null when it never ends. */
function exactDecimal(value: ExactValue): string | null {
  const magnitude = value.n < 0n ? -value.n : value.n;
  for (let places = 0; places < ENTRY_LIMIT; places++) {
    const scaled = magnitude * 10n ** BigInt(places);
    if (scaled % value.d !== 0n) continue;
    const digits = (scaled / value.d).toString().padStart(places + 1, '0');
    const whole = digits.slice(0, digits.length - places);
    const written = places ? `${/^0+$/.test(whole) ? '' : whole}.${digits.slice(digits.length - places)}` : whole;
    return (value.n < 0n ? '-' : '') + written;
  }
  return null;
}

/** A value as a fraction in lowest terms. */
function lowestFraction(value: ExactValue): string {
  const divisor = gcd(value.n < 0n ? -value.n : value.n, value.d);
  return `${value.n / divisor}/${value.d / divisor}`;
}

/**
 * How the review writes an accepted value: the first form the key lists it in that can be typed, and otherwise its own
 * shortest exact decimal or its fraction in lowest terms, whichever fits first. A key may list a form longer than an
 * entry ("0.4375"); naming it would recommend an answer the field refuses. Only a value with no exact spelling that
 * fits keeps its listed form, and its rounding sentence then gives the entries that do.
 */
export function spelling(forms: readonly string[], value: ExactValue): string {
  return forms.find(typeable) ?? [exactDecimal(value), lowestFraction(value)].find(written => written !== null && typeable(written))
    ?? forms[0];
}

/**
 * The key as the attempt's grader reads it. The shared grader accepts any value equal to one of the key's values, so
 * each distinct value is named once, in a spelling that can be typed (`spelling`), and any approximation it allows is
 * spelt out. Routing v1, kept for attempts begun before #372, accepts the listed forms only, ignoring spaces around
 * the answer.
 */
export function numericKeyText(key: string | readonly string[], grader: NumericGrader): NumericKeyText {
  const forms = typeof key === 'string' ? [key] : [...key];
  if (grader === LEGACY_NUMERIC_GRADER) return { accepts: t('planReviewListedKey', { forms: alternativesOf(forms) }), rounding: [] };
  const distinct: { forms: string[]; value: ExactValue }[] = [];
  for (const form of forms) {
    const value = keyValue(form);
    if (!value) continue;
    const seen = distinct.find(entry => same(entry.value, value));
    if (seen) seen.forms.push(form);
    else distinct.push({ forms: [form], value });
  }
  const named = distinct.map(({ forms: listed, value }) => ({ form: spelling(listed, value), value }));
  const accepts = named.length === 1 ? t('planReviewNumericKey', { value: named[0].form })
    : t('planReviewNumericKeys', { values: alternativesOf(named.map(({ form }) => form)) });
  return { accepts, rounding: named.flatMap(({ form, value }) => roundingText(form, value)) };
}

/** A response as typed, in runs, each white-space run marked so it can be drawn visibly. */
export interface ShownEntry { runs: { text: string; space: boolean }[]; problem: string | null }

/**
 * A numeric response as its grader read it, white space included, and why the grader refused it, in the response
 * field's own words. The shared grader reads the response exactly as typed. Routing v1 trims it first and compares
 * text, so spaces around the answer are left out (they made no difference) and no format problem is named.
 */
export function shownEntry(raw: string, grader: NumericGrader): ShownEntry {
  const read = grader === LEGACY_NUMERIC_GRADER ? raw.trim() : raw;
  const runs = [...read.matchAll(SPACE_RUN)].map(match => ({ text: match[0], space: match[1] !== undefined }));
  const check = readEntry(raw);
  const problem = grader !== LEGACY_NUMERIC_GRADER && check.status === 'invalid'
    ? t('planReviewInvalidEntry', { problem: t(PROBLEMS[check.problem], { limit: check.limit }) }) : null;
  return { runs, problem };
}
