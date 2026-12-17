import type { AttemptSnapshot, Engine, Results, Tally } from '../engine';
import { migrate, validate } from './snapshot';

const format = 'apcy-attempt';

export function serializeAttempt(snapshot: AttemptSnapshot, scores: Results | null) {
  const { examId, examHash, decisions } = snapshot.attempt;
  const results = snapshot.phase.kind === 'finished' ? { decisions, scores } : undefined;
  return JSON.stringify({ format, version: 1, examId, examHash, snapshot, results });
}

export function downloadAttempt(json: string) {
  const url = URL.createObjectURL(new Blob([json], { type: 'application/json' }));
  try {
    const link = document.createElement('a');
    link.href = url + '#attempt-export';
    link.download = 'practice-attempt.json';
    link.click();
  } finally {
    // The host may consume the URL after the click returns.
    setTimeout(() => URL.revokeObjectURL(url), 60_000);
  }
}

export type ImportError = 'attemptInvalid' | 'attemptVersion' | 'attemptUnknownExam' | 'attemptExamChanged' |
  'attemptLocked' | 'attemptConflict' | 'attemptInUse' | 'attemptConfirm';
export const refused = (message: ImportError) => ({ ok: false, message } as const);

function fields(value: unknown, names: string[]) {
  return !!value && typeof value === 'object' && !Array.isArray(value) &&
    Object.keys(value).length === names.length && names.every(name => Object.prototype.hasOwnProperty.call(value, name));
}

function validTally(tally: Tally) {
  return fields(tally, ['correct', 'total']) && Number.isSafeInteger(tally.total) && tally.total > 0 &&
    Number.isSafeInteger(tally.correct) && tally.correct >= 0 && tally.correct <= tally.total;
}

function validGroups(groups: Record<string, Tally>, total: number) {
  return !!groups && typeof groups === 'object' && !Array.isArray(groups) &&
    Object.values(groups).every(validTally) && Object.values(groups).reduce((sum, row) => sum + row.total, 0) === total;
}

// A score report is informational. It never enters a snapshot or opens results.
// Only the validated answer package can supply the key and the real criteria.
function reportMatches(value: { decisions: Record<string, number>; scores: Results | null }, snapshot: AttemptSnapshot) {
  const { decisions, questions } = snapshot.attempt;
  if (!fields(value, ['decisions', 'scores']) || !fields(value.decisions, Object.keys(decisions)) ||
      !Object.entries(decisions).every(([key, n]) => value.decisions[key] === n)) return false;
  const s = value.scores;
  if (s === null) return true;
  if (!fields(s, ['mcq', 'byUnit', 'bySkill', 'bySkillCategory', 'criteria', 'frqPoints', 'fraction', 'composite']) ||
      !validTally(s.mcq) || s.mcq.total !== Object.keys(questions).length ||
      ![s.byUnit, s.bySkill, s.bySkillCategory].every(group => validGroups(group, s.mcq.total)) ||
      s.frqPoints !== Object.values(decisions).filter(n => n === 1).length ||
      !s.criteria || typeof s.criteria !== 'object' || Array.isArray(s.criteria)) return false;
  if (s.fraction === null) {
    if (s.composite !== null) return false;
  } else if (!fields(s.fraction, ['numerator', 'denominator']) || !Number.isSafeInteger(s.fraction.numerator) ||
      !Number.isSafeInteger(s.fraction.denominator) || s.fraction.denominator <= 0 ||
      s.composite !== s.fraction.numerator / s.fraction.denominator || s.composite < 0 || s.composite > 100) return false;
  return Object.entries(decisions).every(([key, n]) => s.criteria[key] === n) &&
    Object.entries(s.criteria).every(([key, n]) => n === (decisions[key] ?? null));
}

export function parseAttempt(engine: Engine, json: string) {
  try {
    const file = JSON.parse(json);
    if (file?.format !== format) return refused('attemptInvalid');
    const migrated = migrate(file.snapshot);
    if (file.version !== 1 || !migrated) return refused('attemptVersion');
    const checked = validate(engine, migrated);
    if (checked.status === 'unknownExam') return refused('attemptUnknownExam');
    if (checked.status === 'examChanged') return refused('attemptExamChanged');
    if (checked.status !== 'ready') return refused('attemptInvalid');
    const { snapshot } = checked;
    const names = ['format', 'version', 'examId', 'examHash', 'snapshot'];
    if (snapshot.phase.kind === 'finished') {
      names.push('results');
      if (!reportMatches(file.results, snapshot)) return refused('attemptInvalid');
    }
    if (!fields(file, names) || file.examId !== snapshot.attempt.examId ||
        file.examHash !== snapshot.attempt.examHash) return refused('attemptInvalid');
    return { ok: true, snapshot } as const;
  } catch {
    return refused('attemptInvalid');
  }
}
