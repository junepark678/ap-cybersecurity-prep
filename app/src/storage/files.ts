import type { AttemptSnapshot, Engine } from '../engine';
import { migrate, validate } from './snapshot';

const format = 'apcy-attempt';

// The build supplies only qualified one-point ids, scoped by installed
// exam and hash. A missing index cannot authorize a decision.
declare const __ATTEMPT_CRITERIA__: Record<string, readonly string[]>;

export function serializeAttempt(snapshot: AttemptSnapshot, revision: number | null) {
  const { examId, examHash, decisions } = snapshot.attempt;
  const results = snapshot.phase.kind === 'finished' ? { decisions } : undefined;
  return JSON.stringify({ format, version: 1, revision, examId, examHash, snapshot, results });
}

/** `name` is what a browser calls the file. The desktop shell takes the marked link and names the file itself. */
function download(text: string, name: string, marker: 'attempt-export' | 'trainer-log-export') {
  const url = URL.createObjectURL(new Blob([text], { type: 'application/json' }));
  try {
    const link = document.createElement('a');
    link.href = `${url}#${marker}`;
    link.download = name;
    link.click();
  } finally {
    // The host may consume the URL after the click returns.
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  }
}

export const downloadAttempt = (json: string, name = 'practice-attempt.json') => download(json, name, 'attempt-export');

/** The Trainer's log, one record to a line. */
export const downloadTrainerLog = (lines: string, name: string) => download(lines, name, 'trainer-log-export');

export type ImportError = 'attemptInvalid' | 'attemptVersion' | 'attemptUnknownExam' | 'attemptExamChanged' |
  'attemptRevision' | 'attemptLocked' | 'attemptConflict' | 'attemptInUse' | 'attemptConfirm';
export const refused = (message: ImportError) => ({ ok: false, message } as const);

export function fields(value: unknown, names: string[]) {
  return !!value && typeof value === 'object' && !Array.isArray(value) &&
    Object.keys(value).length === names.length && names.every(name => Object.prototype.hasOwnProperty.call(value, name));
}

function validResults(value: { decisions: Record<string, number> }, snapshot: AttemptSnapshot) {
  const { decisions, examId, examHash } = snapshot.attempt;
  if (!fields(value, ['decisions']) || !fields(value.decisions, Object.keys(decisions))) return false;
  const ids = typeof __ATTEMPT_CRITERIA__ === 'undefined' ? undefined : __ATTEMPT_CRITERIA__[examId + ':' + examHash];
  return Object.entries(decisions).every(([key, n]) => ids?.includes(key) && value.decisions[key] === n);
}

export function parseAttempt(engine: Engine, json: string) {
  try {
    const file = JSON.parse(json);
    if (file?.format !== format) return refused('attemptInvalid');
    const migrated = migrate(file.snapshot);
    if (file.version !== 1 || !migrated) return refused('attemptVersion');
    const checked = validate(engine, migrated, 'import');
    if (checked.status === 'unknownExam') return refused('attemptUnknownExam');
    if (checked.status === 'examChanged') return refused('attemptExamChanged');
    if (checked.status !== 'ready') return refused('attemptInvalid');
    const { snapshot } = checked;
    const names = ['format', 'version', 'examId', 'examHash', 'snapshot'];
    // Revisionless files can start a new history entry only. Leave room
    // for the mandatory save on the next resume.
    if ('revision' in file) names.push('revision');
    const revision: number | null = file.revision ?? null;
    if (revision !== null && (!Number.isSafeInteger(revision) || revision < 1 ||
        revision >= Number.MAX_SAFE_INTEGER)) return refused('attemptInvalid');
    if (snapshot.phase.kind === 'finished') {
      names.push('results');
      if (!validResults(file.results, snapshot)) return refused('attemptInvalid');
    }
    if (!fields(file, names) || file.examId !== snapshot.attempt.examId ||
        file.examHash !== snapshot.attempt.examHash) return refused('attemptInvalid');
    return { ok: true, snapshot, revision } as const;
  } catch {
    return refused('attemptInvalid');
  }
}
