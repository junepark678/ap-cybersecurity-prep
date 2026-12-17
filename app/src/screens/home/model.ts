import { createEngine, type AttemptSnapshot, type PracticeOptions, type QuestionPackage, type SectionId } from '../../engine';
import { formTitle } from '../../content/exam-catalogue';
import type { CatalogueEntry } from '../../content/types';
import { t, text } from '../../text/catalogue';

/** One stored attempt as the storage binding lists it (B0.6 row statuses), with its validated record when ready. */
export interface AttemptEntry {
  id: string;
  status: 'ready' | 'unreadable' | 'unknownExam' | 'examChanged';
  /** The validated saved record, present exactly when `status` is ready. */
  snapshot?: AttemptSnapshot;
  /** The exam id the record names, when it can be read at all; used to name the form of a record that cannot open. */
  examId?: string;
  /** Unsaved copies this window holds for the id after losing it to another writer (B0.6). */
  conflicts?: number;
}

/** Where an attempt stands if it were resumed now: the engine's own resume rule (DEC-29, UI-EXT-04) applied to a copy. */
export type AttemptProgress =
  | { kind: 'intro' }
  | { kind: 'section'; section: SectionId; remainingSeconds: number | null }
  | { kind: 'break'; remainingSeconds: number }
  | { kind: 'breakOver' }
  | { kind: 'timeUp' }
  | { kind: 'finished' };

export interface AttemptRow {
  id: string;
  examId: string;
  form: string;
  name: string;
  timing: string;
  status: string;
  lastObserved: number;
  lastActive: string;
  finished: boolean;
  /** A section or break clock that keeps running while the attempt is closed (B3.1 exit ruling). */
  clockRunning: boolean;
  conflicts: number;
}

/**
 * A record Home cannot open. `exportable` is true when the binding can still write a recovery file for it: a readable
 * record of a changed or missing exam keeps its own exam id, hash and work (storage contract, portable files), and a
 * superseded copy this window holds survives even when the stored record is gone.
 */
export interface ProblemRow { id: string; form: string; reason: string; conflicts: number; exportable: boolean }

export type ExamStatus = 'notStarted' | 'inProgress' | 'completed';
export interface ExamCard {
  id: string;
  title: string;
  questions: string;
  status: ExamStatus;
  statusText: string;
  /** Finished attempts of this exam, latest observation first, each opening Results. */
  finished: AttemptRow[];
}

export interface HomeModel {
  /** Unfinished attempts of every exam, latest observation first, each with Resume (DEC-18, DEC-29). */
  unfinished: AttemptRow[];
  exams: ExamCard[];
  /** Unreadable, changed or unmatched records: listed with their status and never opened (B0.6). */
  problems: ProblemRow[];
}

export interface HomeInputs {
  exams: readonly CatalogueEntry[];
  entries: readonly AttemptEntry[];
  /** The loaded question package of an exam, by id; previews need it, exactly as the engine does. */
  packages: (examId: string) => QuestionPackage | undefined;
  /** Exams whose data failed to load, so their records say why they cannot open. */
  failedExams?: ReadonlySet<string>;
  now: number;
  formatDate?: (epochMs: number) => string;
}

const dateFormat = new Intl.DateTimeFormat(undefined, { dateStyle: 'medium', timeStyle: 'short' });
export const formatDate = (epochMs: number) => dateFormat.format(epochMs);

/** DEC-22: total minutes, unpadded, then two digits of seconds. */
export function formatClock(seconds: number): string {
  const whole = Math.max(0, Math.ceil(seconds));
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`;
}

export function timingLabel(options: PracticeOptions): string {
  return options.timing === 'extended' ? text.timingExtended : options.timing === 'untimed' ? text.timingUntimed : text.timingStandard;
}

/**
 * Restores a copy of the record into a throwaway engine at `now` and reads where it lands. Nothing is saved and no
 * clock of the real sitting moves; the copy applies the same reconciliation Resume will apply, so the time shown here
 * is the time the student will get, to the second.
 */
export function previewAttempt(snapshot: AttemptSnapshot, now: number, pack: QuestionPackage): AttemptProgress | null {
  const engine = createEngine({ clock: { now: () => now }, newId: () => snapshot.attempt.id, getQuestions: id => (id === pack.exam ? pack : undefined) });
  if (!engine.restore(snapshot).ok) return null;
  const { phase, attempt } = engine.getState();
  if (!attempt) return null;
  switch (phase.kind) {
    case 'sectionIntro': return { kind: 'intro' };
    case 'question': case 'review': case 'unscheduledBreak':
      return { kind: 'section', section: phase.section, remainingSeconds: attempt.sections[phase.section].remainingSeconds };
    case 'break':
      return phase.ended ? { kind: 'breakOver' } : { kind: 'break', remainingSeconds: attempt.break.remainingSeconds ?? 0 };
    case 'finished': return snapshot.phase.kind === 'finished' ? { kind: 'finished' } : { kind: 'timeUp' };
    default: return null;
  }
}

export function describeProgress(progress: AttemptProgress | null): string {
  if (!progress) return text.recordUnreadable;
  switch (progress.kind) {
    case 'intro': return text.attemptIntro;
    case 'section': {
      const section = progress.section === 'I' ? text.sectionI : text.sectionII;
      return progress.remainingSeconds === null ? t('attemptSectionUntimed', { section })
        : t('attemptSection', { section, time: formatClock(progress.remainingSeconds) });
    }
    case 'break': return t('attemptBreak', { time: formatClock(progress.remainingSeconds) });
    case 'breakOver': return text.attemptBreakOver;
    case 'timeUp': return text.attemptTimeUp;
    case 'finished': return text.attemptFinished;
  }
}

/** True while a stored deadline is counting down: a started timed section, or a scheduled break before zero. */
function clockRuns(snapshot: AttemptSnapshot): boolean {
  const { sections, break: rest } = snapshot.attempt;
  if (snapshot.phase.kind === 'finished') return false;
  if ((['I', 'II'] as const).some(id => sections[id].status === 'running' && sections[id].timer.mode === 'deadline')) return true;
  return sections.II.status === 'notStarted' && rest.deadline !== null && !rest.ended;
}

const latestFirst = (a: { lastObserved: number; id: string }, b: { lastObserved: number; id: string }) =>
  b.lastObserved - a.lastObserved || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);

/**
 * Everything home (S0) lists, from the binding's rows alone. It never opens an attempt, starts a clock or asks for
 * answers, and it shows no score (B3.1 history ruling).
 */
export function homeModel({ exams, entries, packages, failedExams = new Set(), now, formatDate: format = formatDate }: HomeInputs): HomeModel {
  const byId = new Map(exams.map(exam => [exam.id, exam]));
  const formOf = (examId: string | undefined) => {
    const entry = examId === undefined ? undefined : byId.get(examId);
    return entry ? formTitle(entry) : text.recordUnknownForm;
  };
  const rows: AttemptRow[] = [];
  const problems: ProblemRow[] = [];
  for (const entry of entries) {
    const conflicts = entry.conflicts ?? 0;
    const pack = entry.snapshot && packages(entry.snapshot.attempt.examId);
    const progress = entry.status === 'ready' && entry.snapshot && pack ? previewAttempt(entry.snapshot, now, pack) : null;
    if (!entry.snapshot || !progress) {
      const examId = entry.snapshot?.attempt.examId ?? entry.examId;
      const reason = entry.status === 'examChanged' ? t('recordExamChanged', { exam: formOf(examId) })
        : entry.status === 'unknownExam' ? (examId !== undefined && failedExams.has(examId) ? text.recordExamFailed : text.recordUnknownExam)
        : text.recordUnreadable;
      problems.push({ id: entry.id, form: formOf(examId), reason, conflicts, exportable: entry.status !== 'unreadable' || conflicts > 0 });
      continue;
    }
    const { attempt } = entry.snapshot;
    rows.push({
      id: entry.id, examId: attempt.examId, form: formOf(attempt.examId), name: attempt.studentName,
      timing: timingLabel(attempt.options), status: describeProgress(progress),
      lastObserved: attempt.lastObservedNow, lastActive: format(attempt.lastObservedNow),
      finished: entry.snapshot.phase.kind === 'finished', clockRunning: clockRuns(entry.snapshot), conflicts
    });
  }
  rows.sort(latestFirst);
  const unfinished = rows.filter(row => !row.finished);
  const cards = [...exams].sort((a, b) => a.order - b.order).map((exam): ExamCard => {
    const open = unfinished.find(row => row.examId === exam.id);
    const finished = rows.filter(row => row.finished && row.examId === exam.id);
    const base = { id: exam.id, title: formTitle(exam), questions: t('examQuestions', { count: exam.question_count }), finished };
    if (open) return { ...base, status: 'inProgress', statusText: t('examInProgress', { status: open.status }) };
    if (finished.length) return { ...base, status: 'completed', statusText: t('examCompleted', { date: finished[0].lastActive }) };
    return { ...base, status: 'notStarted', statusText: text.examNotStarted };
  });
  return { unfinished, exams: cards, problems };
}
