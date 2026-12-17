// The sitting engine (B0.5, issue #74): one UI-free model of a sitting that every screen reads and
// commands. No DOM, no timers of its own, no view imports; time comes from the injected clock.
// docs/app/session.md is the reference for every state, command, guard, event and snapshot field.
import {
  SNAPSHOT_FORMAT, SNAPSHOT_VERSION, type Phase, type PracticeOptions, type QuestionRecord, type SectionId,
  type SectionRecord, type SittingPhase, type Snapshot
} from '../contracts/attempt';
import type { ExamAnswers } from '../content/types';
import { examShape, type ExamShape } from './exam';
import { answersProblem, computeResults, criteriaOf } from './scoring';
import type {
  AttemptState, Command, CommandType, Engine, EngineDeps, EngineEvent, EngineState, EventType, PhaseCause,
  RejectReason, Result, SectionState
} from './types';
import {
  MAX_DIVIDER, MIN_DIVIDER, OPTION_IDS, hasOwn, jsonProblem, mergeOptions, responseProblem, snapshotProblem
} from './validate';

/** DEC-24 and ADR 0001 section 6: the five-minute state begins at 300 whole seconds or fewer. */
export const FIVE_MINUTE_SECONDS = 300;
const MINUTE = 60_000;
const MAX_SCOPE_LENGTH = 256;

/** Commands refused with `timeExpired` when a deadline passed in the same dispatch (ADR 0001 section 6). */
const TIME_SENSITIVE: ReadonlySet<CommandType> = new Set<CommandType>([
  'goToQuestion', 'next', 'back', 'openReview', 'endSection', 'selectOption', 'clearOption', 'setEliminated',
  'setMarked', 'setAnnotations', 'setResponse', 'setTimerHidden', 'dismissFiveMinuteNotice',
  'startUnscheduledBreak', 'endUnscheduledBreak'
]);
/** Commands a read-only window still accepts. */
const READ_ONLY_ALLOWED: ReadonlySet<CommandType> = new Set<CommandType>(['tick', 'setReadOnly', 'continueHere']);

/** The stored part of an attempt: the snapshot without its envelope and phase. */
type Stored = Omit<Snapshot, 'format' | 'version' | 'phase'>;

interface Core {
  phase: Phase;
  readOnly: boolean;
  attempt: Stored | null;
  shape: ExamShape | null;
  /** Held only in the results phase; dropped when results close (ADR 0001 section 4). */
  answers: ExamAnswers | null;
}

type Outcome = { core: Core; result: Result };

const ok = (core: Core, changed = true): Outcome => ({ core, result: { ok: true, changed } });
const no = (core: Core, reason: RejectReason, detail?: string): Outcome =>
  ({ core, result: detail === undefined ? { ok: false, reason } : { ok: false, reason, detail } });

const samePhase = (a: Phase, b: Phase) => JSON.stringify(a) === JSON.stringify(b);
const sectionOf = (phase: Phase): SectionId | null =>
  phase.kind === 'question' || phase.kind === 'review' || phase.kind === 'unscheduledBreak' ? phase.section : null;
const copyJson = <T>(value: T): T => JSON.parse(JSON.stringify(value)) as T;
const remainingOf = (deadline: number, now: number) => Math.max(0, deadline - now);
const secondsOf = (ms: number | null) => (ms === null ? null : Math.ceil(ms / 1000));

function patchAttempt(core: Core, patch: Partial<Stored>): Core {
  return { ...core, attempt: { ...core.attempt!, ...patch } };
}
function patchSection(core: Core, id: SectionId, patch: Partial<SectionRecord>): Core {
  const a = core.attempt!;
  return patchAttempt(core, { sections: { ...a.sections, [id]: { ...a.sections[id], ...patch } } });
}
function patchQuestion(core: Core, number: number, record: QuestionRecord): Core {
  const a = core.attempt!;
  return patchAttempt(core, { questions: { ...a.questions, [String(number)]: record } });
}

function newSection(durationMs: number | null): SectionRecord {
  return {
    status: 'notStarted', index: 0, durationMs, timer: null, startedAt: null, endedAt: null, endedBy: null,
    timerHidden: false, fiveMinuteReached: false, fiveMinuteNoticeDismissed: false
  };
}

function durationFor(options: PracticeOptions, ms: number): number | null {
  if (options.timing === 'untimed') return null;
  return options.timing === 'extended' ? Math.round(ms * options.extendedFactor) : ms;
}

/** Remaining ms on a section clock at `now`; null when the section has no counting clock. */
function sectionRemaining(section: SectionRecord, now: number): number | null {
  if (section.status === 'notStarted') return section.durationMs;
  if (section.status === 'ended') return section.endedBy === 'timeUp' ? 0 : null;
  if (!section.timer || section.timer.mode === 'untimed') return null;
  return section.timer.mode === 'frozen' ? section.timer.remainingMs : remainingOf(section.timer.deadline, now);
}

function storedPhase(phase: Phase): SittingPhase | null {
  if (phase.kind === 'home' || phase.kind === 'setup') return null;
  return phase.kind === 'results' ? { kind: 'finished' } : phase;
}

export function createEngine(deps: EngineDeps): Engine {
  let core: Core = { phase: { kind: 'home' }, readOnly: false, attempt: null, shape: null, answers: null };
  let view: EngineState = buildView(core);
  const listeners = new Set<() => void>();
  const handlers = new Map<EventType, Set<(event: EngineEvent) => void>>();

  function buildView(c: Core): EngineState {
    const a = c.attempt;
    if (!a) return Object.freeze({ phase: c.phase, readOnly: c.readOnly, attempt: null });
    const now = a.lastObservedNow;
    const section = (id: SectionId): SectionState => {
      const remainingMs = sectionRemaining(a.sections[id], now);
      return { ...a.sections[id], remainingMs, remainingSeconds: secondsOf(remainingMs) };
    };
    const breakMs = c.phase.kind === 'break' && a.break.deadline !== null ? remainingOf(a.break.deadline, now) : null;
    const results = c.phase.kind === 'results' && c.answers && c.shape
      ? computeResults(c.shape, a.questions, a.frqScores, c.answers) : null;
    const attempt: AttemptState = {
      id: a.id, examId: a.examId, examHash: a.examHash, studentName: a.studentName, options: a.options,
      createdAt: a.createdAt, sections: { I: section('I'), II: section('II') }, questions: a.questions,
      annotations: a.annotations, responses: a.responses,
      break: { ...a.break, remainingMs: breakMs, remainingSeconds: secondsOf(breakMs) },
      prefs: a.prefs, frqScores: a.frqScores, now, lastObservedNow: a.lastObservedNow, results
    };
    return Object.freeze({ phase: c.phase, readOnly: c.readOnly, attempt });
  }

  function toSnapshot(c: Core): Snapshot | null {
    const phase = storedPhase(c.phase);
    if (!c.attempt || !phase) return null;
    return copyJson({ format: SNAPSHOT_FORMAT, version: SNAPSHOT_VERSION, ...c.attempt, phase });
  }

  // -------------------------------------------------------------------------------------------
  // Automatic transitions
  // -------------------------------------------------------------------------------------------

  /** End a section. Section I opens the break anchored at `at`; Section II finishes the attempt. */
  function endSection(c: Core, id: SectionId, by: 'timeUp' | 'student', at: number, now: number, emit: Emit): Core {
    const from = c.phase;
    let next = patchSection(c, id, { status: 'ended', endedAt: at, endedBy: by, timerHidden: false });
    if (by === 'timeUp') emit({ type: 'timeUp', section: id });
    const cause: PhaseCause = by === 'timeUp' ? 'timeUp' : 'command';
    if (id === 'I') {
      const a = next.attempt!;
      const minutes = a.options.breakMinutes ?? next.shape!.breakMinutes;
      const deadline = at + minutes * MINUTE;
      const ended = now >= deadline;
      next = patchAttempt(next, {
        break: { anchor: at, deadline, ended, resolution: null },
        // DEC-36: the eliminator mode ends with Section I. DEC-40: the split lasts one section.
        prefs: { ...a.prefs, eliminatorMode: false, dividerRatio: null }
      });
      next = { ...next, phase: { kind: 'break', ended } };
      emit({ type: 'phaseChanged', from, to: next.phase, cause });
      if (ended) emit({ type: 'breakEnded' });
    } else {
      next = { ...next, phase: { kind: 'finished' } };
      emit({ type: 'phaseChanged', from, to: next.phase, cause });
    }
    return next;
  }

  /** Apply every transition the clock has passed, in order; never one that needs the student. */
  function reconcile(c: Core, now: number, emit: Emit): { core: Core; timeUp: boolean } {
    if (!c.attempt) return { core: c, timeUp: false };
    let next = now > c.attempt.lastObservedNow ? patchAttempt(c, { lastObservedNow: now }) : c;
    let timeUp = false;
    for (;;) {
      const id = sectionOf(next.phase);
      const section = id ? next.attempt!.sections[id] : null;
      if (id && section && section.status === 'running' && section.timer?.mode === 'deadline' && now >= section.timer.deadline) {
        next = endSection(next, id, 'timeUp', section.timer.deadline, now, emit);
        timeUp = true;
        continue;
      }
      const brk = next.attempt!.break;
      if (next.phase.kind === 'break' && !next.phase.ended && brk.deadline !== null && now >= brk.deadline) {
        const from = next.phase;
        next = { ...patchAttempt(next, { break: { ...brk, ended: true } }), phase: { kind: 'break', ended: true } };
        emit({ type: 'phaseChanged', from, to: next.phase, cause: 'timeUp' });
        emit({ type: 'breakEnded' });
        continue;
      }
      break;
    }
    const id = sectionOf(next.phase);
    if (id) {
      const section = next.attempt!.sections[id];
      if (section.status === 'running' && section.timer?.mode === 'deadline' && !section.fiveMinuteReached) {
        const remaining = remainingOf(section.timer.deadline, now);
        if (remaining > 0 && Math.ceil(remaining / 1000) <= FIVE_MINUTE_SECONDS) {
          next = patchSection(next, id, { fiveMinuteReached: true, timerHidden: false });
          emit({ type: 'fiveMinuteReached', section: id });
        }
      }
    }
    return { core: next, timeUp };
  }

  // -------------------------------------------------------------------------------------------
  // Commands
  // -------------------------------------------------------------------------------------------

  function startSection(c: Core, id: SectionId, now: number, emit: Emit): Core {
    const section = c.attempt!.sections[id];
    const timer = section.durationMs === null ? { mode: 'untimed' as const } : { mode: 'deadline' as const, deadline: now + section.durationMs };
    const next = patchSection(c, id, { status: 'running', timer, startedAt: now, index: 0 });
    emit({ type: 'sectionStarted', section: id, deadline: timer.mode === 'deadline' ? timer.deadline : null });
    return next;
  }

  function goTo(c: Core, phase: Phase, emit: Emit): Core {
    if (samePhase(c.phase, phase)) return c;
    const from = c.phase;
    let next: Core = { ...c, phase };
    if (phase.kind === 'question' && c.attempt!.sections[phase.section].index !== phase.index) {
      next = patchSection(next, phase.section, { index: phase.index });
      emit({ type: 'positionChanged', section: phase.section, index: phase.index });
    }
    if (from.kind !== phase.kind || sectionOf(from) !== sectionOf(phase)) emit({ type: 'phaseChanged', from, to: phase, cause: 'command' });
    return next;
  }

  /** Leave the break for Section II, once. Later break commands are accepted and ignored. */
  function leaveBreak(c: Core, resolution: 'skipped' | 'resumed', now: number, emit: Emit): Outcome {
    let next = patchAttempt(c, { break: { ...c.attempt!.break, resolution } });
    next = startSection(next, 'II', now, emit);
    return ok(goTo(next, { kind: 'question', section: 'II', index: 0 }, emit));
  }

  function count(c: Core, id: SectionId): number {
    return id === 'I' ? c.shape!.questionNumbers.length : c.shape!.parts.length;
  }

  /** Guards shared by the Section I answer tools (select, clear, eliminate, mark). */
  function sectionOneQuestion(c: Core, question: unknown): { number: number } | RejectReason {
    if (!c.attempt) return 'wrongPhase';
    if (c.attempt.sections.I.status === 'ended') return 'sectionLocked';
    if (c.phase.kind !== 'question' || c.phase.section !== 'I') return 'wrongPhase';
    if (!Number.isSafeInteger(question)) return 'invalidPayload';
    if (!c.shape!.questionNumbers.includes(question as number)) return 'outOfRange';
    return { number: question as number };
  }

  function questionRecord(c: Core, number: number): QuestionRecord {
    return c.attempt!.questions[String(number)] ?? { selected: null, eliminated: [], marked: false };
  }

  function apply(c: Core, command: Command, now: number, emit: Emit): Outcome {
    const phase = c.phase;
    const a = c.attempt;
    switch (command.type) {
      case 'openSetup': {
        if (phase.kind !== 'home') return no(c, 'wrongPhase');
        if (typeof command.examId !== 'string' || !deps.getQuestions(command.examId)) return no(c, 'invalidPayload', 'exam not loaded');
        return ok(goTo(c, { kind: 'setup', examId: command.examId }, emit));
      }
      case 'cancelSetup': {
        if (phase.kind !== 'setup') return no(c, 'wrongPhase');
        return ok(goTo(c, { kind: 'home' }, emit));
      }
      case 'startAttempt': {
        if (phase.kind !== 'setup') return no(c, 'wrongPhase');
        const name = typeof command.studentName === 'string' ? command.studentName.trim() : '';
        if (!name) return no(c, 'invalidPayload', 'blank name');
        const merged = mergeOptions(command.options);
        if ('problem' in merged) return no(c, 'invalidPayload', merged.problem);
        const questions = deps.getQuestions(phase.examId);
        if (!questions) return no(c, 'invalidPayload', 'exam not loaded');
        const shape = examShape(questions);
        const options = merged.options;
        const attempt: Stored = {
          id: deps.newId(), examId: shape.examId, examHash: shape.examHash, studentName: name, options, createdAt: now,
          sections: { I: newSection(durationFor(options, shape.section1Ms)), II: newSection(durationFor(options, shape.section2Ms)) },
          questions: {}, annotations: {}, responses: {},
          break: { anchor: null, deadline: null, ended: false, resolution: null },
          prefs: { eliminatorMode: false, dividerRatio: null, lineReader: false },
          frqScores: {}, lastObservedNow: now
        };
        return ok(goTo({ ...c, attempt, shape, answers: null }, { kind: 'sectionIntro', section: 'I' }, emit));
      }
      case 'beginSection': {
        if (phase.kind !== 'sectionIntro') return no(c, 'wrongPhase');
        const next = startSection(c, 'I', now, emit);
        return ok(goTo(next, { kind: 'question', section: 'I', index: 0 }, emit));
      }
      case 'goToQuestion': {
        if (phase.kind !== 'question' && phase.kind !== 'review') return no(c, 'wrongPhase');
        if (!Number.isSafeInteger(command.index)) return no(c, 'invalidPayload');
        if (command.index < 0 || command.index >= count(c, phase.section)) return no(c, 'outOfRange');
        const next = goTo(c, { kind: 'question', section: phase.section, index: command.index }, emit);
        return ok(next, next !== c);
      }
      case 'next': {
        if (phase.kind !== 'question') return no(c, 'wrongPhase');
        const last = count(c, phase.section) - 1;
        const target: Phase = phase.index < last ? { kind: 'question', section: phase.section, index: phase.index + 1 } : { kind: 'review', section: phase.section };
        return ok(goTo(c, target, emit));
      }
      case 'back': {
        if (phase.kind === 'review') return ok(goTo(c, { kind: 'question', section: phase.section, index: count(c, phase.section) - 1 }, emit));
        if (phase.kind !== 'question') return no(c, 'wrongPhase');
        if (phase.index === 0) return no(c, 'outOfRange');
        return ok(goTo(c, { kind: 'question', section: phase.section, index: phase.index - 1 }, emit));
      }
      case 'openReview': {
        if (phase.kind === 'review') return ok(c, false);
        if (phase.kind !== 'question') return no(c, 'wrongPhase');
        return ok(goTo(c, { kind: 'review', section: phase.section }, emit));
      }
      case 'endSection': {
        if (phase.kind !== 'review') return no(c, 'wrongPhase');
        if (a!.options.timing !== 'untimed' && !a!.options.allowEarlyEnd) return no(c, 'notAllowedByOptions');
        if (command.confirmed !== true) return no(c, 'needsConfirmation');
        return ok(endSection(c, phase.section, 'student', now, now, emit));
      }
      case 'selectOption':
      case 'clearOption':
      case 'setEliminated':
      case 'setMarked': {
        const target = sectionOneQuestion(c, command.question);
        if (typeof target === 'string') return no(c, target);
        const record = questionRecord(c, target.number);
        let updated: QuestionRecord;
        if (command.type === 'selectOption') {
          if (!OPTION_IDS.includes(command.option)) return no(c, 'invalidPayload');
          // DEC-35: selecting a struck choice restores and selects it in one action.
          updated = { ...record, selected: command.option, eliminated: record.eliminated.filter((o) => o !== command.option) };
        } else if (command.type === 'clearOption') {
          updated = { ...record, selected: null };
        } else if (command.type === 'setEliminated') {
          if (!OPTION_IDS.includes(command.option) || typeof command.eliminated !== 'boolean') return no(c, 'invalidPayload');
          const set = new Set(record.eliminated);
          if (command.eliminated) set.add(command.option); else set.delete(command.option);
          // DEC-35: striking the selected answer clears it; striking another leaves it.
          const selected = command.eliminated && record.selected === command.option ? null : record.selected;
          updated = { ...record, selected, eliminated: OPTION_IDS.filter((o) => set.has(o)) };
        } else {
          if (typeof command.marked !== 'boolean') return no(c, 'invalidPayload');
          updated = { ...record, marked: command.marked };
        }
        if (JSON.stringify(updated) === JSON.stringify(record)) return ok(c, false);
        if (updated.selected !== record.selected) emit({ type: 'answerChanged', question: target.number });
        if (updated.eliminated.join() !== record.eliminated.join()) emit({ type: 'eliminationChanged', question: target.number });
        if (updated.marked !== record.marked) emit({ type: 'markChanged', question: target.number });
        return ok(patchQuestion(c, target.number, updated));
      }
      case 'setAnnotations': {
        if (phase.kind !== 'question') return no(c, 'wrongPhase');
        if (typeof command.scope !== 'string' || !command.scope || command.scope.length > MAX_SCOPE_LENGTH) return no(c, 'invalidPayload', 'scope');
        const problem = command.payload === null ? null : jsonProblem(command.payload);
        if (problem) return no(c, 'invalidPayload', problem);
        const current = hasOwn(a!.annotations, command.scope) ? a!.annotations[command.scope] : undefined;
        if (command.payload === null ? current === undefined : JSON.stringify(current) === JSON.stringify(command.payload)) return ok(c, false);
        const annotations = { ...a!.annotations };
        if (command.payload === null) delete annotations[command.scope]; else annotations[command.scope] = copyJson(command.payload);
        emit({ type: 'annotationsChanged', scope: command.scope });
        return ok(patchAttempt(c, { annotations }));
      }
      case 'setResponse': {
        if (a?.sections.II.status === 'ended') return no(c, 'sectionLocked');
        if (phase.kind !== 'question' || phase.section !== 'II') return no(c, 'wrongPhase');
        if (typeof command.part !== 'string') return no(c, 'invalidPayload');
        if (!c.shape!.parts.includes(command.part)) return no(c, 'outOfRange');
        const problem = responseProblem(command.doc);
        if (problem) return no(c, 'invalidPayload', problem);
        if (JSON.stringify(a!.responses[command.part]) === JSON.stringify(command.doc)) return ok(c, false);
        emit({ type: 'responseChanged', part: command.part });
        return ok(patchAttempt(c, { responses: { ...a!.responses, [command.part]: copyJson(command.doc) } }));
      }
      case 'setTimerHidden': {
        if (phase.kind !== 'question' && phase.kind !== 'review') return no(c, 'wrongPhase');
        if (typeof command.hidden !== 'boolean') return no(c, 'invalidPayload');
        const section = a!.sections[phase.section];
        if (section.durationMs === null) return no(c, 'notAllowedByOptions');
        if (command.hidden && section.fiveMinuteReached) return no(c, 'timerForcedVisible');
        if (section.timerHidden === command.hidden) return ok(c, false);
        emit({ type: 'timerChanged', section: phase.section });
        return ok(patchSection(c, phase.section, { timerHidden: command.hidden }));
      }
      case 'dismissFiveMinuteNotice': {
        const id = sectionOf(phase);
        if (!id || !a!.sections[id].fiveMinuteReached) return no(c, 'wrongPhase');
        if (a!.sections[id].fiveMinuteNoticeDismissed) return ok(c, false);
        emit({ type: 'timerChanged', section: id });
        return ok(patchSection(c, id, { fiveMinuteNoticeDismissed: true }));
      }
      case 'setPref': {
        if (!a || !['sectionIntro', 'question', 'review', 'unscheduledBreak', 'break'].includes(phase.kind)) return no(c, 'wrongPhase');
        const { key, value } = command;
        if (key === 'eliminatorMode' || key === 'lineReader') {
          if (typeof value !== 'boolean') return no(c, 'invalidPayload');
          if (key === 'eliminatorMode' && a.sections.I.status === 'ended') return no(c, 'sectionLocked');
        } else if (key === 'dividerRatio') {
          if (value !== null && !(typeof value === 'number' && value >= MIN_DIVIDER && value <= MAX_DIVIDER)) return no(c, 'invalidPayload');
        } else {
          return no(c, 'invalidPayload', 'unknown preference');
        }
        if (a.prefs[key] === value) return ok(c, false);
        emit({ type: 'prefChanged', key });
        return ok(patchAttempt(c, { prefs: { ...a.prefs, [key]: value } }));
      }
      case 'startUnscheduledBreak': {
        if (phase.kind !== 'question' && phase.kind !== 'review') return no(c, 'wrongPhase');
        return ok(goTo(c, { kind: 'unscheduledBreak', section: phase.section, returnTo: phase.kind }, emit));
      }
      case 'endUnscheduledBreak': {
        if (phase.kind !== 'unscheduledBreak') return no(c, 'wrongPhase');
        const target: Phase = phase.returnTo === 'review' ? { kind: 'review', section: phase.section }
          : { kind: 'question', section: phase.section, index: a!.sections[phase.section].index };
        return ok(goTo(c, target, emit));
      }
      case 'skipBreak':
      case 'resumeAfterBreak': {
        if (phase.kind === 'break') {
          // Skip is valid at any moment of the break; resume only once its clock reached zero.
          if (command.type === 'resumeAfterBreak' && !phase.ended) return no(c, 'wrongPhase', 'break still running');
          return leaveBreak(c, command.type === 'skipBreak' ? 'skipped' : 'resumed', now, emit);
        }
        if (a && a.break.resolution !== null) return ok(c, false);
        return no(c, 'wrongPhase');
      }
      case 'exitToHome': {
        if (!['sectionIntro', 'question', 'review', 'finished', 'results'].includes(phase.kind)) return no(c, 'wrongPhase');
        let saved = c;
        const id = sectionOf(phase);
        const section = id ? a!.sections[id] : null;
        if (id && section && a!.options.clockOnExit === 'freezes' && section.status === 'running' && section.timer?.mode === 'deadline') {
          saved = patchSection(c, id, { timer: { mode: 'frozen', remainingMs: remainingOf(section.timer.deadline, now) } });
        }
        emit({ type: 'flushRequired', reason: 'exit', snapshot: toSnapshot(saved)! });
        const home: Core = { phase: { kind: 'home' }, readOnly: c.readOnly, attempt: null, shape: null, answers: null };
        emit({ type: 'phaseChanged', from: phase, to: home.phase, cause: 'command' });
        return ok(home);
      }
      case 'openResults': {
        if (phase.kind !== 'finished') return no(c, 'wrongPhase');
        const problem = answersProblem(c.shape!, command.answers);
        if (problem) return no(c, 'invalidPayload', problem);
        return ok(goTo({ ...c, answers: command.answers }, { kind: 'results' }, emit));
      }
      case 'scoreCriterion': {
        if (phase.kind !== 'results') return no(c, 'wrongPhase');
        if (command.value !== 0 && command.value !== 1 && command.value !== null) return no(c, 'invalidPayload');
        if (!criteriaOf(c.answers!).some((criterion) => criterion.id === command.criterion)) return no(c, 'outOfRange');
        const scores = { ...a!.frqScores };
        const current = hasOwn(scores, command.criterion) ? scores[command.criterion] : null;
        if (current === command.value) return ok(c, false);
        if (command.value === null) delete scores[command.criterion]; else scores[command.criterion] = command.value;
        emit({ type: 'scoreChanged' });
        return ok(patchAttempt(c, { frqScores: scores }));
      }
      case 'tick':
        return ok(c, false);
      case 'setReadOnly': {
        if (typeof command.readOnly !== 'boolean') return no(c, 'invalidPayload');
        if (c.readOnly === command.readOnly) return ok(c, false);
        emit({ type: 'readOnlyChanged', readOnly: command.readOnly });
        return ok({ ...c, readOnly: command.readOnly });
      }
      case 'continueHere': {
        if (!c.readOnly) return no(c, 'wrongPhase');
        const opened = open({ ...c, readOnly: false, attempt: null, shape: null, answers: null, phase: { kind: 'home' } }, command.snapshot, now, emit);
        if ('reason' in opened) return no(c, opened.reason, opened.detail);
        emit({ type: 'readOnlyChanged', readOnly: false });
        return ok(opened.core);
      }
      default:
        return no(c, 'invalidPayload', 'unknown command');
    }
  }

  // -------------------------------------------------------------------------------------------
  // Restore
  // -------------------------------------------------------------------------------------------

  /** Validate a stored attempt against its exam and open it at its stored phase. */
  function open(c: Core, raw: unknown, now: number, emit: Emit): { core: Core } | { reason: RejectReason; detail: string } {
    const problem = snapshotProblem(raw);
    if (problem) return { reason: 'invalidPayload', detail: problem };
    const snapshot = copyJson(raw as Snapshot);
    const questions = deps.getQuestions(snapshot.examId);
    if (!questions) return { reason: 'invalidPayload', detail: 'exam not loaded' };
    const shape = examShape(questions);
    if (shape.examHash !== snapshot.examHash) return { reason: 'invalidPayload', detail: 'exam hash differs' };
    const fit = fitProblem(shape, snapshot);
    if (fit) return { reason: 'invalidPayload', detail: fit };
    const { format: _f, version: _v, phase: storedAt, ...stored } = snapshot;
    const effective = Math.max(now, stored.lastObservedNow);
    // A clock frozen by an exit runs again from the moment of resumption.
    for (const id of ['I', 'II'] as const) {
      const timer = stored.sections[id].timer;
      if (timer?.mode === 'frozen') stored.sections[id] = { ...stored.sections[id], timer: { mode: 'deadline', deadline: effective + timer.remainingMs } };
    }
    // DEC-29: resumption reopens the working screen; an interrupted unscheduled break is not resumed.
    const phase: Phase = storedAt.kind === 'unscheduledBreak'
      ? (storedAt.returnTo === 'review' ? { kind: 'review', section: storedAt.section } : { kind: 'question', section: storedAt.section, index: stored.sections[storedAt.section].index })
      : storedAt;
    const next: Core = { ...c, phase, attempt: { ...stored, lastObservedNow: effective }, shape, answers: null };
    emit({ type: 'phaseChanged', from: c.phase, to: phase, cause: 'restore' });
    return { core: next };
  }

  /** Exam-specific consistency the generic snapshot check cannot see. */
  function fitProblem(shape: ExamShape, s: Snapshot): string | null {
    for (const key of Object.keys(s.questions)) if (!shape.questionNumbers.includes(Number(key))) return `questions.${key}: not in this exam`;
    for (const part of Object.keys(s.responses)) if (!shape.parts.includes(part)) return `responses.${part}: not in this exam`;
    if (s.sections.I.index >= shape.questionNumbers.length || s.sections.II.index >= shape.parts.length) return 'sections: position out of range';
    if (s.phase.kind === 'question' && s.phase.index >= (s.phase.section === 'I' ? shape.questionNumbers.length : shape.parts.length)) return 'phase.index: out of range';
    const working = sectionOf(s.phase);
    const expected = s.phase.kind === 'sectionIntro' ? 'notStarted,notStarted'
      : working === 'I' ? 'running,notStarted'
      : working === 'II' ? 'ended,running'
      : s.phase.kind === 'break' ? 'ended,notStarted' : 'ended,ended';
    if (`${s.sections.I.status},${s.sections.II.status}` !== expected) return `phase: ${s.phase.kind} does not match the section states`;
    if (s.sections.I.status === 'ended' && s.break.deadline === null) return 'break: Section I ended without a break';
    if (s.phase.kind === 'break' && (s.phase.ended !== s.break.ended || s.break.resolution !== null)) return 'break: phase and record disagree';
    if (s.sections.II.status !== 'notStarted' && s.break.resolution === null) return 'break: Section II started without leaving the break';
    return null;
  }

  // -------------------------------------------------------------------------------------------
  // Dispatch and events
  // -------------------------------------------------------------------------------------------

  function run(step: (c: Core, now: number, emit: Emit) => Outcome): Result {
    const events: EngineEvent[] = [];
    const emit: Emit = (event) => { events.push(event); };
    const before = core;
    const clockNow = deps.clock.now();
    const now = before.attempt ? Math.max(clockNow, before.attempt.lastObservedNow) : clockNow;
    const { core: after, result } = step(before, now, emit);
    if (!result.ok) emit({ type: 'commandRejected', command: currentCommand!, reason: result.reason });
    commit(before, after, events);
    return result;
  }

  let currentCommand: CommandType | 'restore' | null = null;

  function commit(before: Core, after: Core, events: EngineEvent[]) {
    if (after !== before) {
      const oldView = view;
      core = after;
      view = buildView(after);
      for (const id of ['I', 'II'] as const) {
        const o = oldView.attempt?.sections[id];
        const n = view.attempt?.sections[id];
        if (o && n && (o.remainingSeconds !== n.remainingSeconds || o.timerHidden !== n.timerHidden) &&
          !events.some((e) => e.type === 'timerChanged' && e.section === id)) events.push({ type: 'timerChanged', section: id });
      }
      const phaseMoved = events.some((e) => e.type === 'phaseChanged');
      const exited = events.some((e) => e.type === 'flushRequired');
      if (phaseMoved && !exited && after.attempt) {
        const restored = events.some((e) => e.type === 'phaseChanged' && e.cause === 'restore');
        events.push({ type: 'flushRequired', reason: restored ? 'restore' : 'phase', snapshot: toSnapshot(after)! });
      }
      events.push({ type: 'changed', durable: isDurable(before, after) });
    }
    for (const event of events) for (const handler of handlers.get(event.type) ?? []) handler(event);
    if (after !== before) for (const listener of [...listeners]) listener();
  }

  /** Whether anything a snapshot holds changed, other than the clock high-water mark. */
  function isDurable(before: Core, after: Core): boolean {
    if (JSON.stringify(storedPhase(before.phase)) !== JSON.stringify(storedPhase(after.phase))) return true;
    const a = before.attempt;
    const b = after.attempt;
    if (a === b) return false;
    if (!a || !b) return true;
    return (Object.keys(b) as (keyof Stored)[]).some((key) => key !== 'lastObservedNow' && a[key] !== b[key]);
  }

  return {
    getState: () => view,
    dispatch(command) {
      currentCommand = command?.type ?? null;
      return run((c, now, emit) => {
        if (c.readOnly && !READ_ONLY_ALLOWED.has(command.type)) return no(c, 'readOnly');
        const reconciled = reconcile(c, now, emit);
        if (reconciled.timeUp && TIME_SENSITIVE.has(command.type)) return no(reconciled.core, 'timeExpired');
        const applied = apply(reconciled.core, command, now, emit);
        // Reconciled time still counts when the command is refused.
        if (!applied.result.ok) return { core: reconciled.core, result: applied.result };
        // A command may open a phase whose own transitions are already due (a zero-minute break).
        const settled = applied.core === reconciled.core ? applied.core : reconcile(applied.core, now, emit).core;
        return { core: settled, result: { ok: true, changed: command.type === 'tick' ? settled !== c : applied.result.changed } };
      });
    },
    subscribe(listener) {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    on(type, handler) {
      const set = handlers.get(type) ?? new Set();
      handlers.set(type, set);
      set.add(handler as (event: EngineEvent) => void);
      return () => { set.delete(handler as (event: EngineEvent) => void); };
    },
    snapshot: () => toSnapshot(core),
    restore(raw) {
      currentCommand = 'restore';
      return run((c, now, emit) => {
        if (c.readOnly) return no(c, 'readOnly');
        if (c.attempt) return no(c, 'wrongPhase', 'an attempt is open');
        const opened = open(c, raw, now, emit);
        if ('reason' in opened) return no(c, opened.reason, opened.detail);
        return { core: reconcile(opened.core, Math.max(now, opened.core.attempt!.lastObservedNow), emit).core, result: { ok: true, changed: true } };
      });
    }
  };
}

type Emit = (event: EngineEvent) => void;
