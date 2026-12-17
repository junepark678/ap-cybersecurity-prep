// Loads exam data (ADR 0001 section 4, ADR 0002 section 4).
//
// A data file is a classic script that registers one envelope on APCY_DATA. The loader injects the
// script, takes the registration, checks the envelope, then checks the payload against the schema
// and the referential rules. Every refusal is an ExamDataError whose message comes from the text
// catalogue.
//
// Nothing here compiles code at run time: the shape check is standalone code made by `pnpm gen`
// (see scripts/gen.mjs), because the content policy forbids eval and `new Function`.
import type { ErrorObject } from 'ajv';
import { t } from '../text/catalogue';
import { SCHEMA_VERSION } from './generated/info';
import { validateExamPackageShape, validateExamQuestionsShape } from './generated/validators';
import { semanticProblems, type Problem } from './semantic';
import type { CatalogueEntry, ExamAnswers, ExamPackage, ExamQuestions } from './types';

/** The envelope layout written by the build; bumped only when the envelope itself changes. */
export const ENVELOPE_FORMAT = 1;

export type ExamDataErrorCode =
  | 'script-failed' | 'not-registered' | 'duplicate'
  | 'envelope-shape' | 'envelope-format' | 'unsupported-version' | 'envelope-kind' | 'envelope-exam' | 'envelope-hash'
  | 'envelope-disagrees' | 'payload-invalid' | 'catalogue-count'
  | 'answers-before-questions' | 'answers-other-build';

export class ExamDataError extends Error {
  readonly code: ExamDataErrorCode;
  /** Everything found wrong, first to last; empty for errors that are not about a payload. */
  readonly problems: readonly Problem[];
  constructor(code: ExamDataErrorCode, message: string, problems: readonly Problem[] = []) {
    super(message);
    this.name = 'ExamDataError';
    this.code = code;
    this.problems = problems;
  }
}

// ---------------------------------------------------------------------------------------------
// Getting a registration into the page
// ---------------------------------------------------------------------------------------------

/** The two things loading needs from the page, so tests can supply both without a DOM. */
export interface ScriptEnvironment {
  /** Inject a classic script; resolves when it fires `load` and rejects when it fires `error`. */
  inject(path: string): Promise<void>;
  /** The object data scripts register on (`APCY_DATA`). */
  registry: Record<string, unknown>;
}

export function browserScriptEnvironment(
  doc: Document = document, win: { APCY_DATA?: Record<string, unknown> } = window
): ScriptEnvironment {
  const registry = (win.APCY_DATA ??= {});
  return {
    registry,
    inject: (path) => new Promise<void>((resolve, reject) => {
      const script = doc.createElement('script');
      script.src = path;
      script.onload = () => { script.remove(); resolve(); };
      script.onerror = () => { script.remove(); reject(new Error(path)); };
      doc.head.append(script);
    })
  };
}

const has = (registry: Record<string, unknown>, key: string): boolean => Object.prototype.hasOwnProperty.call(registry, key);

/**
 * Load one data script and return what it registered under `key`.
 *
 * Three refusals, each its own message. A key that is already present is refused before any script
 * is injected, because a second registration would silently replace the first. A script that fires
 * `error` is a missing or unreadable file. A script that fires `load` without registering `key` is
 * the case the desktop host produces for a missing file (it answers with index.html, which loads
 * fine and registers nothing), so absence of the key, not the load event, is the failure signal.
 */
export async function loadScript(path: string, key: string, env: ScriptEnvironment = browserScriptEnvironment()): Promise<unknown> {
  if (has(env.registry, key)) throw new ExamDataError('duplicate', t('dataDuplicate', { key }));
  try {
    await env.inject(path);
  } catch {
    throw new ExamDataError('script-failed', t('dataScriptFailed', { path }));
  }
  if (!has(env.registry, key)) throw new ExamDataError('not-registered', t('dataNotRegistered', { path, key }));
  return env.registry[key];
}

/** Where the loader gets registrations from, and how it lets go of one. */
export interface ExamDataSource {
  load(path: string, key: string): Promise<unknown>;
  forget(key: string): void;
}

export function scriptSource(env: ScriptEnvironment = browserScriptEnvironment()): ExamDataSource {
  return {
    load: (path, key) => loadScript(path, key, env),
    forget: (key) => { delete env.registry[key]; }
  };
}

// ---------------------------------------------------------------------------------------------
// Checking a payload
// ---------------------------------------------------------------------------------------------

/** `/section1/questions/0/options` as `section1.questions[0].options`, as `apcy validate` prints it. */
function formatPointer(pointer: string): string {
  let path = '';
  for (const part of pointer.split('/').slice(1)) {
    const member = part.replace(/~1/g, '/').replace(/~0/g, '~');
    path += /^\d+$/.test(member) ? `[${member}]` : path ? `.${member}` : member;
  }
  return path || t('pathRoot');
}

// Keywords whose errors only say that some branch failed; the branch's own error is the useful one.
const WRAPPER_KEYWORDS = new Set(['if', 'anyOf', 'oneOf', 'allOf', 'not']);

function describeShapeError(error: ErrorObject): Problem {
  const path = formatPointer(error.instancePath);
  const params = error.params as Record<string, string>;
  switch (error.keyword) {
    case 'required': return { path, reason: t('reasonRequired', { field: params.missingProperty }) };
    case 'additionalProperties': return { path, reason: t('reasonUnexpected', { field: params.additionalProperty }) };
    case 'unevaluatedProperties': return { path, reason: t('reasonUnexpected', { field: params.unevaluatedProperty }) };
    case 'type': return { path, reason: t('reasonType', { type: String(params.type) }) };
    case 'const': case 'enum': return { path, reason: t('reasonValue') };
    case 'pattern': case 'format': return { path, reason: t('reasonFormat') };
    case 'minimum': case 'maximum': case 'exclusiveMinimum': case 'exclusiveMaximum': case 'multipleOf':
    case 'minLength': case 'maxLength': case 'minItems': case 'maxItems': case 'minProperties': case 'maxProperties':
      return { path, reason: t('reasonSize') };
    case 'uniqueItems': return { path, reason: t('reasonUnique') };
    default: return { path, reason: t('reasonOther') };
  }
}

function shapeProblems(errors: ErrorObject[] | null | undefined): Problem[] {
  const all = errors ?? [];
  const useful = all.filter((error) => !WRAPPER_KEYWORDS.has(error.keyword));
  const seen = new Set<string>();
  const problems: Problem[] = [];
  for (const error of useful.length ? useful : all) {
    const problem = describeShapeError(error);
    const id = `${problem.path}\u0000${problem.reason}`;
    if (!seen.has(id)) { seen.add(id); problems.push(problem); }
  }
  return problems.sort((a, b) => (a.path < b.path ? -1 : a.path > b.path ? 1 : 0));
}

/** The refusal for a payload whose own schema_version is not the one this build reads, if it is one. */
function versionProblem(value: object): Problem | null {
  const version = (value as { schema_version?: unknown }).schema_version;
  return 'schema_version' in value && version !== SCHEMA_VERSION
    ? { path: 'schema_version', reason: t('schemaVersion', { version: String(version), expected: SCHEMA_VERSION }) }
    : null;
}

function checkPayload(shape: typeof validateExamPackageShape | typeof validateExamQuestionsShape, value: unknown): Problem[] {
  if (!value || typeof value !== 'object' || Array.isArray(value)) return [{ path: t('pathRoot'), reason: t('reasonType', { type: 'object' }) }];
  const version = versionProblem(value);
  if (version) return [version];
  if (!shape(value)) return shapeProblems(shape.errors);
  return semanticProblems(value);
}

/** Every problem with a question-only payload: version, then shape, then referential rules. Empty when sound. */
export function checkExamQuestions(value: unknown): Problem[] { return checkPayload(validateExamQuestionsShape, value); }
/** The same for a full package, answers included. */
export function checkExamPackage(value: unknown): Problem[] { return checkPayload(validateExamPackageShape, value); }

const unsupportedVersion = (version: unknown): ExamDataError => {
  const reason = t('schemaVersion', { version: String(version), expected: SCHEMA_VERSION });
  return new ExamDataError('unsupported-version', reason, [{ path: 'schema_version', reason }]);
};

// ---------------------------------------------------------------------------------------------
// The loader
// ---------------------------------------------------------------------------------------------

type Kind = 'questions' | 'answers';
interface Envelope { format: unknown; kind: unknown; exam_id: unknown; exam_hash: unknown; schema_version: unknown; payload: unknown }

/** The envelope checks, in order: shape, format, version, kind, exam id, hash. */
function readEnvelope(raw: unknown, key: string, kind: Kind, entry: CatalogueEntry): Envelope {
  if (!raw || typeof raw !== 'object' || Array.isArray(raw)) throw new ExamDataError('envelope-shape', t('envelopeShape', { key }));
  const envelope = raw as Envelope;
  if (envelope.format !== ENVELOPE_FORMAT)
    throw new ExamDataError('envelope-format', t('envelopeFormat', { key, found: String(envelope.format), expected: ENVELOPE_FORMAT }));
  if (envelope.schema_version !== SCHEMA_VERSION) throw unsupportedVersion(envelope.schema_version);
  if (envelope.kind !== kind) throw new ExamDataError('envelope-kind', t('envelopeKind', { key, found: String(envelope.kind), expected: kind }));
  if (envelope.exam_id !== entry.id) throw new ExamDataError('envelope-exam', t('envelopeExam', { key, found: String(envelope.exam_id), expected: entry.id }));
  if (envelope.exam_hash !== entry.hash) throw new ExamDataError('envelope-hash', t('envelopeHash', { key, found: String(envelope.exam_hash), expected: entry.hash }));
  return envelope;
}

function refusePayload(key: string, problems: Problem[]): never {
  const [first] = problems;
  // A wrong version is reported by itself, in the same words whether the envelope or the payload carries it.
  if (first.path === 'schema_version' && problems.length === 1) throw new ExamDataError('unsupported-version', first.reason, problems);
  throw new ExamDataError('payload-invalid', t('payloadInvalid', { key, path: first.path, reason: first.reason }), problems);
}

interface LoadedQuestions { hash: string; payload: ExamQuestions }

export interface ExamDataLoader {
  /** Load and check an exam's questions. Never requests the answers file. */
  questions(entry: CatalogueEntry): Promise<ExamQuestions>;
  /** Load and check an exam's answers against its already loaded questions. */
  answers(entry: CatalogueEntry): Promise<ExamAnswers>;
  /** Drop the loaded answers, as results are left (ADR 0001 section 4); a later `answers` loads them again. */
  releaseAnswers(entry: CatalogueEntry): void;
}

export function createExamDataLoader(source: ExamDataSource = scriptSource()): ExamDataLoader {
  const questions = new Map<string, Promise<LoadedQuestions>>();
  const answers = new Map<string, Promise<ExamAnswers>>();
  const keyOf = (entry: CatalogueEntry, kind: Kind) => `${entry.id}/${kind}`;

  async function loadQuestions(entry: CatalogueEntry): Promise<LoadedQuestions> {
    const key = keyOf(entry, 'questions');
    try {
      const envelope = readEnvelope(await source.load(entry.questions, key), key, 'questions', entry);
      const problems = checkExamQuestions(envelope.payload);
      if (problems.length) refusePayload(key, problems);
      const payload = envelope.payload as ExamQuestions;
      // The envelope is the build's claim about the file; the payload must say the same thing.
      if (payload.exam !== envelope.exam_id) throw new ExamDataError('envelope-disagrees', t('envelopeDisagrees', { key, field: t('fieldExamId') }));
      if (payload.exam_hash !== envelope.exam_hash) throw new ExamDataError('envelope-disagrees', t('envelopeDisagrees', { key, field: t('fieldExamHash') }));
      if (payload.section1.questions.length !== entry.question_count)
        throw new ExamDataError('catalogue-count', t('catalogueCount', { exam: entry.id, expected: entry.question_count, found: payload.section1.questions.length }));
      return { hash: entry.hash, payload };
    } catch (error) {
      source.forget(key); // refused data must not stay registered, or a retry would report a duplicate
      throw error;
    }
  }

  async function loadAnswers(entry: CatalogueEntry): Promise<ExamAnswers> {
    const key = keyOf(entry, 'answers');
    const loaded = await questions.get(entry.id)?.catch(() => undefined);
    if (!loaded) throw new ExamDataError('answers-before-questions', t('answersBeforeQuestions', { exam: entry.id }));
    try {
      const envelope = readEnvelope(await source.load(entry.answers, key), key, 'answers', entry);
      if (envelope.exam_hash !== loaded.hash) throw new ExamDataError('answers-other-build', t('answersFromOtherBuild', { exam: entry.id }));
      // Answers are checked as part of the whole package they belong to: the cross-references
      // (key and explanation numbers, scoring parts, cited rows) span both files.
      const whole = { ...loaded.payload, answers: envelope.payload } as unknown as ExamPackage;
      const problems = checkExamPackage(whole);
      if (problems.length) refusePayload(key, problems);
      return whole.answers;
    } catch (error) {
      source.forget(key);
      throw error;
    }
  }

  function startQuestions(entry: CatalogueEntry): Promise<ExamQuestions> {
    const fresh = loadQuestions(entry);
    questions.set(entry.id, fresh);
    fresh.catch(() => { if (questions.get(entry.id) === fresh) questions.delete(entry.id); });
    return fresh.then((loaded) => loaded.payload);
  }

  return {
    questions(entry) {
      const known = questions.get(entry.id);
      if (!known) return startQuestions(entry);
      return known.then(
        (loaded) => {
          if (loaded.hash === entry.hash) return loaded.payload;
          // The catalogue now names a different build of this exam: start again from nothing.
          questions.delete(entry.id);
          answers.delete(entry.id);
          source.forget(keyOf(entry, 'questions'));
          source.forget(keyOf(entry, 'answers'));
          return startQuestions(entry);
        },
        () => startQuestions(entry)
      );
    },
    answers(entry) {
      const known = answers.get(entry.id);
      if (known) return known;
      const fresh = loadAnswers(entry);
      answers.set(entry.id, fresh);
      fresh.catch(() => { if (answers.get(entry.id) === fresh) answers.delete(entry.id); });
      return fresh;
    },
    releaseAnswers(entry) {
      answers.delete(entry.id);
      source.forget(keyOf(entry, 'answers'));
    }
  };
}
