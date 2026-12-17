// Hand-written checks for everything that enters the engine from outside: practice options,
// response documents, annotation payloads and stored snapshots. Each returns a problem string
// (a dotted path and what is wrong) or null.
import {
  SNAPSHOT_FORMAT, SNAPSHOT_VERSION, type OptionId, type PracticeOptions, type Snapshot
} from '../contracts/attempt';
import type { ResponseDoc } from '../contracts/response-doc';

export const OPTION_IDS: readonly OptionId[] = ['A', 'B', 'C', 'D'];
const MARKS = new Set(['bold', 'italic', 'underline', 'superscript', 'subscript']);

/** ADR 0001 section 5 and DEC-56: characters per response part. */
export const RESPONSE_CHAR_LIMIT = 20_000;
/** A sanity bound on paragraph indent; the editor's own limit may be lower. */
export const MAX_INDENT = 16;
export const MIN_DIVIDER = 0.3;
export const MAX_DIVIDER = 0.7;
export const MAX_BREAK_MINUTES = 60;
export const MAX_EXTENDED_FACTOR = 3;

/** Provisional practice defaults; B3.1 owns the final values. DEC-19: practice mode on. */
export const DEFAULT_OPTIONS: Readonly<PracticeOptions> = Object.freeze({
  timing: 'standard',
  extendedFactor: 1.5,
  allowEarlyEnd: true,
  breakMinutes: null,
  clockOnExit: 'runs'
});

/** `Object.hasOwn` for the ES2020 library. */
export const hasOwn = (value: object, key: string): boolean => Object.prototype.hasOwnProperty.call(value, key);

const isRecord = (value: unknown): value is Record<string, unknown> =>
  typeof value === 'object' && value !== null && !Array.isArray(value) && Object.getPrototypeOf(value) === Object.prototype;
const isFiniteNumber = (value: unknown): value is number => typeof value === 'number' && Number.isFinite(value);
const isWholeNumber = (value: unknown): value is number => Number.isSafeInteger(value) && (value as number) >= 0;
const isOption = (value: unknown): value is OptionId => typeof value === 'string' && (OPTION_IDS as string[]).includes(value);

function exactKeys(value: Record<string, unknown>, keys: readonly string[], path: string): string | null {
  for (const key of Object.keys(value)) if (!keys.includes(key)) return `${path}.${key}: unexpected field`;
  for (const key of keys) if (!hasOwn(value, key)) return `${path}.${key}: missing`;
  return null;
}

export function optionsProblem(value: unknown, path = 'options'): string | null {
  if (!isRecord(value)) return `${path}: not an object`;
  const keys = exactKeys(value, ['timing', 'extendedFactor', 'allowEarlyEnd', 'breakMinutes', 'clockOnExit'], path);
  if (keys) return keys;
  if (!['standard', 'extended', 'untimed'].includes(value.timing as string)) return `${path}.timing: unknown mode`;
  if (!isFiniteNumber(value.extendedFactor) || value.extendedFactor <= 1 || value.extendedFactor > MAX_EXTENDED_FACTOR) {
    return `${path}.extendedFactor: must be above 1 and at most ${MAX_EXTENDED_FACTOR}`;
  }
  if (typeof value.allowEarlyEnd !== 'boolean') return `${path}.allowEarlyEnd: not a boolean`;
  if (value.breakMinutes !== null && !(isWholeNumber(value.breakMinutes) && value.breakMinutes <= MAX_BREAK_MINUTES)) {
    return `${path}.breakMinutes: must be null or a whole number from 0 to ${MAX_BREAK_MINUTES}`;
  }
  if (!['runs', 'freezes'].includes(value.clockOnExit as string)) return `${path}.clockOnExit: unknown rule`;
  return null;
}

/** Defaults overlaid with the given fields; throws nothing, returns the problem instead. */
export function mergeOptions(partial: unknown): { options: PracticeOptions } | { problem: string } {
  if (partial === undefined) return { options: { ...DEFAULT_OPTIONS } };
  if (!isRecord(partial)) return { problem: 'options: not an object' };
  const options = { ...DEFAULT_OPTIONS, ...partial };
  const problem = optionsProblem(options);
  return problem ? { problem } : { options: options as PracticeOptions };
}

/** Unicode code points in a response, paragraph breaks not counted. */
export function responseLength(doc: ResponseDoc): number {
  let count = 0;
  for (const paragraph of doc.paragraphs) for (const run of paragraph.runs) for (const _ of run.text) count++;
  return count;
}

/** DEC-60: a part counts as answered only when it holds a non-whitespace character. */
export function isResponseAnswered(doc: ResponseDoc | undefined): boolean {
  return !!doc && doc.paragraphs.some((paragraph) => paragraph.runs.some((run) => /\S/u.test(run.text)));
}

export function responseProblem(value: unknown, path = 'doc'): string | null {
  if (!isRecord(value)) return `${path}: not an object`;
  const keys = exactKeys(value, ['v', 'paragraphs'], path);
  if (keys) return keys;
  if (value.v !== 1) return `${path}.v: unsupported version`;
  if (!Array.isArray(value.paragraphs)) return `${path}.paragraphs: not a list`;
  for (const [p, paragraph] of value.paragraphs.entries()) {
    const at = `${path}.paragraphs.${p}`;
    if (!isRecord(paragraph)) return `${at}: not an object`;
    const pk = exactKeys(paragraph, ['indent', 'runs'], at);
    if (pk) return pk;
    if (!isWholeNumber(paragraph.indent) || paragraph.indent > MAX_INDENT) return `${at}.indent: out of range`;
    if (!Array.isArray(paragraph.runs)) return `${at}.runs: not a list`;
    for (const [r, run] of paragraph.runs.entries()) {
      const rat = `${at}.runs.${r}`;
      if (!isRecord(run)) return `${rat}: not an object`;
      const rk = exactKeys(run, ['text', 'marks'], rat);
      if (rk) return rk;
      if (typeof run.text !== 'string') return `${rat}.text: not a string`;
      if (!Array.isArray(run.marks) || run.marks.some((mark) => !MARKS.has(mark as string)) ||
        new Set(run.marks).size !== run.marks.length) return `${rat}.marks: unknown or repeated mark`;
    }
  }
  if (responseLength(value as unknown as ResponseDoc) > RESPONSE_CHAR_LIMIT) return `${path}: longer than ${RESPONSE_CHAR_LIMIT} characters`;
  return null;
}

/** Plain JSON data only: no functions, class instances, cycles, undefined or non-finite numbers. */
export function jsonProblem(value: unknown, path = 'payload', seen = new Set<object>()): string | null {
  if (value === null || typeof value === 'string' || typeof value === 'boolean') return null;
  if (typeof value === 'number') return Number.isFinite(value) ? null : `${path}: non-finite number`;
  if (typeof value !== 'object') return `${path}: not JSON data`;
  if (seen.has(value)) return `${path}: cycle`;
  seen.add(value);
  try {
    if (Array.isArray(value)) {
      for (const [index, item] of value.entries()) {
        const problem = jsonProblem(item, `${path}.${index}`, seen);
        if (problem) return problem;
      }
      return null;
    }
    if (!isRecord(value)) return `${path}: not a plain object`;
    for (const [key, item] of Object.entries(value)) {
      const problem = jsonProblem(item, `${path}.${key}`, seen);
      if (problem) return problem;
    }
    return null;
  } finally {
    seen.delete(value);
  }
}

// ---------------------------------------------------------------------------------------------
// Snapshots
// ---------------------------------------------------------------------------------------------

const nullableNumber = (value: unknown) => value === null || isFiniteNumber(value);

function timerProblem(value: unknown, path: string): string | null {
  if (value === null) return null;
  if (!isRecord(value)) return `${path}: not an object`;
  if (value.mode === 'deadline') return exactKeys(value, ['mode', 'deadline'], path) ?? (isFiniteNumber(value.deadline) ? null : `${path}.deadline: not a number`);
  if (value.mode === 'frozen') return exactKeys(value, ['mode', 'remainingMs'], path) ?? (isFiniteNumber(value.remainingMs) && value.remainingMs >= 0 ? null : `${path}.remainingMs: not a non-negative number`);
  if (value.mode === 'untimed') return exactKeys(value, ['mode'], path);
  return `${path}.mode: unknown`;
}

function sectionProblem(value: unknown, path: string): string | null {
  if (!isRecord(value)) return `${path}: not an object`;
  const keys = exactKeys(value, ['status', 'index', 'durationMs', 'timer', 'startedAt', 'endedAt', 'endedBy',
    'timerHidden', 'fiveMinuteReached', 'fiveMinuteNoticeDismissed'], path);
  if (keys) return keys;
  if (!['notStarted', 'running', 'ended'].includes(value.status as string)) return `${path}.status: unknown`;
  if (!isWholeNumber(value.index)) return `${path}.index: not a whole number`;
  if (value.durationMs !== null && !(isWholeNumber(value.durationMs) && value.durationMs > 0)) return `${path}.durationMs: not a positive whole number`;
  const timer = timerProblem(value.timer, `${path}.timer`);
  if (timer) return timer;
  if (!nullableNumber(value.startedAt) || !nullableNumber(value.endedAt)) return `${path}: startedAt or endedAt not a number`;
  if (![null, 'timeUp', 'student'].includes(value.endedBy as string | null)) return `${path}.endedBy: unknown`;
  for (const flag of ['timerHidden', 'fiveMinuteReached', 'fiveMinuteNoticeDismissed']) {
    if (typeof value[flag] !== 'boolean') return `${path}.${flag}: not a boolean`;
  }
  // Status and the fields that go with it must agree, so a restored section is never half-started.
  const started = value.timer !== null && value.startedAt !== null;
  if (value.status === 'notStarted' && (started || value.endedAt !== null)) return `${path}: not started but has a clock`;
  if (value.status !== 'notStarted' && !started) return `${path}: started without a clock`;
  if (value.status === 'ended' && (value.endedAt === null || value.endedBy === null)) return `${path}: ended without an end`;
  if (value.status !== 'ended' && (value.endedAt !== null || value.endedBy !== null)) return `${path}: end recorded while not ended`;
  if (value.timer !== null && (value.durationMs === null) !== ((value.timer as { mode: string }).mode === 'untimed')) {
    return `${path}: duration and timer mode disagree`;
  }
  return null;
}

function phaseProblem(value: unknown, path: string): string | null {
  if (!isRecord(value)) return `${path}: not an object`;
  const section = (v: unknown) => v === 'I' || v === 'II';
  switch (value.kind) {
    case 'sectionIntro': return exactKeys(value, ['kind', 'section'], path) ?? (value.section === 'I' ? null : `${path}.section: must be I`);
    case 'question': return exactKeys(value, ['kind', 'section', 'index'], path) ??
      (section(value.section) && isWholeNumber(value.index) ? null : `${path}: bad section or index`);
    case 'review': return exactKeys(value, ['kind', 'section'], path) ?? (section(value.section) ? null : `${path}.section: unknown`);
    case 'unscheduledBreak': return exactKeys(value, ['kind', 'section', 'returnTo'], path) ??
      (section(value.section) && (value.returnTo === 'question' || value.returnTo === 'review') ? null : `${path}: bad section or returnTo`);
    case 'break': return exactKeys(value, ['kind', 'ended'], path) ?? (typeof value.ended === 'boolean' ? null : `${path}.ended: not a boolean`);
    case 'finished': return exactKeys(value, ['kind'], path);
    default: return `${path}.kind: not a stored phase`;
  }
}

/** Shape and internal consistency of a stored attempt. Exam-specific ranges are checked by the engine. */
export function snapshotProblem(value: unknown): string | null {
  if (!isRecord(value)) return 'snapshot: not an object';
  if (value.format !== SNAPSHOT_FORMAT) return 'snapshot.format: not an attempt snapshot';
  if (value.version !== SNAPSHOT_VERSION) return `snapshot.version: unsupported version ${String(value.version)}`;
  const keys = exactKeys(value, ['format', 'version', 'id', 'examId', 'examHash', 'studentName', 'options', 'createdAt',
    'phase', 'sections', 'questions', 'annotations', 'responses', 'break', 'prefs', 'frqScores', 'lastObservedNow'], 'snapshot');
  if (keys) return keys;
  for (const field of ['id', 'examId', 'examHash']) {
    if (typeof value[field] !== 'string' || !(value[field] as string)) return `snapshot.${field}: not a nonempty string`;
  }
  if (typeof value.studentName !== 'string' || !value.studentName.trim()) return 'snapshot.studentName: blank';
  const options = optionsProblem(value.options, 'snapshot.options');
  if (options) return options;
  if (!isFiniteNumber(value.createdAt) || !isFiniteNumber(value.lastObservedNow)) return 'snapshot: createdAt or lastObservedNow not a number';
  const phase = phaseProblem(value.phase, 'snapshot.phase');
  if (phase) return phase;
  if (!isRecord(value.sections)) return 'snapshot.sections: not an object';
  const sk = exactKeys(value.sections, ['I', 'II'], 'snapshot.sections');
  if (sk) return sk;
  for (const id of ['I', 'II']) {
    const problem = sectionProblem(value.sections[id], `snapshot.sections.${id}`);
    if (problem) return problem;
  }
  if (!isRecord(value.questions)) return 'snapshot.questions: not an object';
  for (const [key, record] of Object.entries(value.questions)) {
    const at = `snapshot.questions.${key}`;
    if (!/^[1-9]\d*$/.test(key)) return `${at}: key is not a question number`;
    if (!isRecord(record)) return `${at}: not an object`;
    const qk = exactKeys(record, ['selected', 'eliminated', 'marked'], at);
    if (qk) return qk;
    if (record.selected !== null && !isOption(record.selected)) return `${at}.selected: not A to D`;
    if (!Array.isArray(record.eliminated) || !record.eliminated.every(isOption) ||
      new Set(record.eliminated).size !== record.eliminated.length) return `${at}.eliminated: not distinct options`;
    if (record.selected !== null && record.eliminated.includes(record.selected)) return `${at}: selected option is eliminated`;
    if (typeof record.marked !== 'boolean') return `${at}.marked: not a boolean`;
  }
  if (!isRecord(value.annotations)) return 'snapshot.annotations: not an object';
  const annotations = jsonProblem(value.annotations, 'snapshot.annotations');
  if (annotations) return annotations;
  if (!isRecord(value.responses)) return 'snapshot.responses: not an object';
  for (const [part, doc] of Object.entries(value.responses)) {
    const problem = responseProblem(doc, `snapshot.responses.${part}`);
    if (problem) return problem;
  }
  const brk = value.break;
  if (!isRecord(brk)) return 'snapshot.break: not an object';
  const bk = exactKeys(brk, ['anchor', 'deadline', 'ended', 'resolution'], 'snapshot.break');
  if (bk) return bk;
  if (!nullableNumber(brk.anchor) || !nullableNumber(brk.deadline) || (brk.anchor === null) !== (brk.deadline === null)) {
    return 'snapshot.break: anchor and deadline must both be numbers or both null';
  }
  if (typeof brk.ended !== 'boolean' || ![null, 'skipped', 'resumed'].includes(brk.resolution as string | null)) return 'snapshot.break: bad ended or resolution';
  const prefs = value.prefs;
  if (!isRecord(prefs)) return 'snapshot.prefs: not an object';
  const pk = exactKeys(prefs, ['eliminatorMode', 'dividerRatio', 'lineReader'], 'snapshot.prefs');
  if (pk) return pk;
  if (typeof prefs.eliminatorMode !== 'boolean' || typeof prefs.lineReader !== 'boolean') return 'snapshot.prefs: flag not a boolean';
  if (prefs.dividerRatio !== null && !(isFiniteNumber(prefs.dividerRatio) && prefs.dividerRatio >= MIN_DIVIDER && prefs.dividerRatio <= MAX_DIVIDER)) {
    return 'snapshot.prefs.dividerRatio: out of range';
  }
  if (!isRecord(value.frqScores)) return 'snapshot.frqScores: not an object';
  for (const [id, score] of Object.entries(value.frqScores)) if (score !== 0 && score !== 1) return `snapshot.frqScores.${id}: not 0 or 1`;
  return null;
}

export type { Snapshot };
