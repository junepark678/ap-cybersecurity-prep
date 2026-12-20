// Reads exams/catalog.js, the one file the page loads before any code runs.
//
// The catalogue is data from outside the bundle, so nothing in it is trusted until it has been
// read here: a wrong shape would otherwise crash the first screen or print a placeholder such as
// `{count}`. A bad catalogue is refused with a Problem written in the text catalogue's words, the
// same way a bad exam payload is, and the screen shows that one sentence instead of a stack trace.
import { t } from '../text/catalogue';
import { child, type Problem } from './semantic';
import { LEGACY_EDITION, LEGACY_PROGRAM } from './subject';
import type { CatalogueEntry } from './types';

/** The catalogue layout written by the build (scripts/build.mjs); bumped only when it changes. */
export const CATALOGUE_VERSION = 1;

// The same patterns the exam schemas use (common.schema.json exam_id, exam_hash).
const EXAM_ID = /^[a-z0-9]+(-[a-z0-9]+)*$/;
const EXAM_HASH = /^[0-9a-f]{64}$/;
// A data script is a file directly under exams/. No further slash, scheme, query or `..` segment fits.
const DATA_PATH = /^exams\/[A-Za-z0-9][A-Za-z0-9._-]*\.js$/;
const FIELDS = ['id', 'title', 'order', 'hash', 'question_count', 'questions', 'answers'] as const;
// Program, edition and display number (#341). A legacy row leaves them out and reads as cyber/1.
const OPTIONAL = ['program', 'program_title', 'edition', 'edition_title', 'number'] as const;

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
  const known: readonly string[] = [...FIELDS, ...OPTIONAL];
  for (const field of Object.keys(raw)) if (!known.includes(field)) bad(field, t('reasonUnexpected', { field }));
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
  for (const field of ['program', 'edition'] as const) {
    if (!own(raw, field)) continue;
    if (typeof raw[field] !== 'string') bad(field, t('reasonType', { type: 'string' }));
    else if (!EXAM_ID.test(raw[field] as string) || (raw[field] as string).length > 40) bad(field, t('reasonFormat'));
  }
  for (const field of ['program_title', 'edition_title'] as const) {
    if (!own(raw, field)) continue;
    if (typeof raw[field] !== 'string') bad(field, t('reasonType', { type: 'string' }));
    else if (!(raw[field] as string).trim()) bad(field, t('reasonSize'));
  }
  if (own(raw, 'number') && !Number.isSafeInteger(raw.number)) bad('number', t('reasonType', { type: 'integer' }));
  else if (own(raw, 'number') && (raw.number as number) < 1) bad('number', t('reasonSize'));

  if (problems.length > before) return null;
  // Only the known fields are kept, so nothing else in the file can travel into the app.
  const { id, title, order, hash, question_count, questions, answers } = raw as unknown as CatalogueEntry;
  const entry: CatalogueEntry = { id, title, order, hash, question_count, questions, answers };
  for (const field of OPTIONAL) if (own(raw, field)) Object.assign(entry, { [field]: raw[field] });
  return entry;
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
    const numbers = new Set<string>();
    for (const [index, raw] of value.exams.entries()) {
      const path = child('exams', index);
      const entry = readEntry(raw, path, problems);
      if (!entry) continue;
      if (seen.has(entry.id)) { problems.push({ path: child(path, 'id'), reason: t('catalogueDuplicateId', { id: entry.id }) }); continue; }
      // Distinct programs may each have an exam 1; one program and edition may not have two (#341).
      const number = formNumber(entry);
      const { program, edition } = formIdentity(entry);
      const place = JSON.stringify([program, edition, number]);
      if (number !== null && numbers.has(place)) {
        problems.push({ path: child(path, 'number'), reason: t('catalogueDuplicateNumber', { number, program, edition }) });
        continue;
      }
      if (number !== null) numbers.add(place);
      seen.set(entry.id, index);
      exams.push(entry);
    }
  }
  return problems.length ? { ok: false, problems } : { ok: true, exams };
}

// A released form is exams/exam-N (exams/README layout); fixtures keep their own names.
const RELEASED_FORM = /^exam-([1-9][0-9]*)$/;

/** A form's display number within its program and edition: the catalogue's `number`, a released form's N, else none. */
export function formNumber(entry: Pick<CatalogueEntry, 'id' | 'number'>): number | null {
  if (entry.number !== undefined) return entry.number;
  const released = RELEASED_FORM.exec(entry.id);
  return released ? Number(released[1]) : null;
}

/**
 * The name a student sees for an exam (R14): a numbered form is "Practice Exam N" by its number, whatever its package
 * calls itself, and a development fixture keeps its fixture title.
 */
export function formTitle(entry: Pick<CatalogueEntry, 'id' | 'title' | 'number'>): string {
  const number = formNumber(entry);
  return number === null ? entry.title : t('practiceExamTitle', { number });
}

/** Catalogue identity (ADR 0003 section 2): the program, edition and form a row stands for. */
export interface FormIdentity { program: string; edition: string; form: string }
export function formIdentity(entry: Pick<CatalogueEntry, 'id' | 'program' | 'edition'>): FormIdentity {
  return { program: entry.program ?? LEGACY_PROGRAM, edition: entry.edition ?? LEGACY_EDITION, form: entry.id };
}

/** The program's display name: the catalogue's own title, our name for the legacy program, or else its id. */
export function programTitle(entry: Pick<CatalogueEntry, 'program' | 'program_title'>): string {
  if (entry.program_title !== undefined) return entry.program_title;
  return (entry.program ?? LEGACY_PROGRAM) === LEGACY_PROGRAM ? t('programLegacy') : entry.program!;
}

export function editionTitle(entry: Pick<CatalogueEntry, 'edition' | 'edition_title'>): string {
  return entry.edition_title ?? t('editionTitle', { edition: entry.edition ?? LEGACY_EDITION });
}

export interface CatalogueEdition { id: string; title: string; exams: CatalogueEntry[] }
export interface CatalogueProgram { id: string; title: string; editions: CatalogueEdition[] }

/**
 * Programs, their editions and their forms, each in catalogue order: a program or edition sits where its first form
 * does. Separate program, edition and form choices are drawn from this (#341).
 */
export function catalogueTree(entries: readonly CatalogueEntry[]): CatalogueProgram[] {
  const programs: CatalogueProgram[] = [];
  for (const entry of [...entries].sort((a, b) => a.order - b.order)) {
    const { program: programId, edition: editionId } = formIdentity(entry);
    let program = programs.find(item => item.id === programId);
    if (!program) programs.push(program = { id: programId, title: programTitle(entry), editions: [] });
    let edition = program.editions.find(item => item.id === editionId);
    if (!edition) program.editions.push(edition = { id: editionId, title: editionTitle(entry), exams: [] });
    edition.exams.push(entry);
  }
  return programs;
}

/**
 * The form's name where several programs or editions could share it: "Practice Exam 1" alone in a one-program
 * catalogue, as before, and with its program (and edition, where its program has several) otherwise.
 */
export function qualifiedFormTitle(entry: CatalogueEntry, entries: readonly CatalogueEntry[]): string {
  const tree = catalogueTree(entries);
  const { program, edition } = formIdentity(entry);
  const own = tree.find(item => item.id === program);
  if (!own || (tree.length === 1 && own.editions.length === 1)) return formTitle(entry);
  const form = formTitle(entry);
  return own.editions.length > 1
    ? t('qualifiedFormEdition', { program: own.title, edition: own.editions.find(item => item.id === edition)!.title, form })
    : t('qualifiedForm', { program: own.title, form });
}

/** The one sentence a person reads for the first problem: where it is and what is wrong. */
export function describeCatalogueProblem(problem: Problem): string {
  return t('catalogueInvalid', { path: problem.path, reason: problem.reason });
}
