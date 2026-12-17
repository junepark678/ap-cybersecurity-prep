// Reads exams/catalog.js, the one file the page loads before any code runs.
//
// The catalogue is data from outside the bundle, so nothing in it is trusted until it has been
// read here: a wrong shape would otherwise crash the first screen or print a placeholder such as
// `{count}`. A bad catalogue is refused with a Problem written in the text catalogue's words, the
// same way a bad exam payload is, and the screen shows that one sentence instead of a stack trace.
import { t } from '../text/catalogue';
import { child, type Problem } from './semantic';
import type { CatalogueEntry } from './types';

/** The catalogue layout written by the build (scripts/build.mjs); bumped only when it changes. */
export const CATALOGUE_VERSION = 1;

// The same patterns the exam schemas use (common.schema.json exam_id, exam_hash).
const EXAM_ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const EXAM_HASH = /^[0-9a-f]{64}$/;
// A data script is a file directly under exams/. No further slash, scheme, query or `..` segment fits.
const DATA_PATH = /^exams\/[A-Za-z0-9][A-Za-z0-9._-]*\.js$/;
const FIELDS = ['id', 'title', 'order', 'hash', 'question_count', 'questions', 'answers'] as const;

export type CatalogueReading =
  | { ok: true; exams: CatalogueEntry[] }
  | { ok: false; problems: Problem[] };

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value);
const own = (record: object, key: string): boolean => Object.prototype.hasOwnProperty.call(record, key);

function readEntry(raw: unknown, path: string, problems: Problem[]): CatalogueEntry | null {
  if (!isRecord(raw)) { problems.push({ path, reason: t('reasonType', { type: 'object' }) }); return null; }
  const before = problems.length;
  const bad = (field: string, reason: string) => problems.push({ path: child(path, field), reason });
  for (const field of Object.keys(raw)) if (!(FIELDS as readonly string[]).includes(field)) bad(field, t('reasonUnexpected', { field }));
  for (const field of FIELDS) if (!own(raw, field)) bad(field, t('reasonRequired', { field }));
  const present = (field: (typeof FIELDS)[number]) => own(raw, field);

  if (present('id') && !(typeof raw.id === 'string')) bad('id', t('reasonType', { type: 'string' }));
  else if (present('id') && (!EXAM_ID.test(raw.id as string) || (raw.id as string).length > 40)) bad('id', t('reasonFormat'));
  if (present('title') && typeof raw.title !== 'string') bad('title', t('reasonType', { type: 'string' }));
  else if (present('title') && !(raw.title as string).trim()) bad('title', t('reasonSize'));
  if (present('order') && !Number.isSafeInteger(raw.order)) bad('order', t('reasonType', { type: 'integer' }));
  if (present('hash') && typeof raw.hash !== 'string') bad('hash', t('reasonType', { type: 'string' }));
  else if (present('hash') && !EXAM_HASH.test(raw.hash as string)) bad('hash', t('reasonFormat'));
  if (present('question_count') && !Number.isSafeInteger(raw.question_count)) bad('question_count', t('reasonType', { type: 'integer' }));
  else if (present('question_count') && (raw.question_count as number) < 1) bad('question_count', t('reasonSize'));
  for (const field of ['questions', 'answers'] as const) {
    if (present(field) && typeof raw[field] !== 'string') bad(field, t('reasonType', { type: 'string' }));
    else if (present(field) && !DATA_PATH.test(raw[field] as string)) bad(field, t('reasonFormat'));
  }
  if (typeof raw.questions === 'string' && raw.questions === raw.answers) bad('answers', t('cataloguePathsSame'));

  if (problems.length > before) return null;
  // Only the known fields are kept, so nothing else in the file can travel into the app.
  const { id, title, order, hash, question_count, questions, answers } = raw as unknown as CatalogueEntry;
  return { id, title, order, hash, question_count, questions, answers };
}

/**
 * Check an exam catalogue and return its exams, or every problem found, in file order. The check
 * is total: whatever `value` is, this returns instead of throwing.
 */
export function readCatalogue(value: unknown): CatalogueReading {
  const root = t('pathRoot');
  if (!isRecord(value)) return { ok: false, problems: [{ path: root, reason: t('reasonType', { type: 'object' }) }] };
  const problems: Problem[] = [];
  if (!own(value, 'schema_version')) problems.push({ path: 'schema_version', reason: t('reasonRequired', { field: 'schema_version' }) });
  else if (typeof value.schema_version !== 'number')
    problems.push({ path: 'schema_version', reason: t('reasonType', { type: 'number' }) });
  else if (value.schema_version !== CATALOGUE_VERSION)
    problems.push({ path: 'schema_version', reason: t('catalogueVersion', { version: String(value.schema_version), expected: CATALOGUE_VERSION }) });
  for (const field of Object.keys(value)) if (field !== 'schema_version' && field !== 'exams') problems.push({ path: field, reason: t('reasonUnexpected', { field }) });

  const exams: CatalogueEntry[] = [];
  if (!own(value, 'exams')) problems.push({ path: 'exams', reason: t('reasonRequired', { field: 'exams' }) });
  else if (!Array.isArray(value.exams)) problems.push({ path: 'exams', reason: t('reasonType', { type: 'array' }) });
  else if (value.exams.length === 0) problems.push({ path: 'exams', reason: t('reasonSize') });
  else {
    const seen = new Map<string, number>();
    for (const [index, raw] of value.exams.entries()) {
      const path = child('exams', index);
      const entry = readEntry(raw, path, problems);
      if (!entry) continue;
      if (seen.has(entry.id)) problems.push({ path: child(path, 'id'), reason: t('catalogueDuplicateId', { id: entry.id }) });
      else { seen.set(entry.id, index); exams.push(entry); }
    }
  }
  return problems.length ? { ok: false, problems } : { ok: true, exams };
}

// A released form is exams/exam-N (exams/README layout); fixtures keep their own names.
const RELEASED_FORM = /^exam-([1-9][0-9]*)$/;

/**
 * The name a student sees for an exam (R14): a released form is "Practice Exam N" by its number, whatever its package
 * calls itself, and a development fixture keeps its fixture title.
 */
export function formTitle(entry: Pick<CatalogueEntry, 'id' | 'title'>): string {
  const released = RELEASED_FORM.exec(entry.id);
  return released ? t('practiceExamTitle', { number: Number(released[1]) }) : entry.title;
}

/** The one sentence a person reads for the first problem: where it is and what is wrong. */
export function describeCatalogueProblem(problem: Problem): string {
  return t('catalogueInvalid', { path: problem.path, reason: problem.reason });
}
