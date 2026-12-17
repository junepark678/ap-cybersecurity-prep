// An engine on a fake clock with every event recorded, plus shortcuts to each phase. Tests only.
import type { ExamAnswers, ExamQuestions } from '../content/types';
import { createEngine } from '../engine';
import type { Command, Engine, EngineEvent, EventType, PracticeOptions, Result, SectionId } from '../engine';
import { FakeClock } from './clock';
import { fixturePackage } from './exam-packages';
import { FIXTURE_EPOCH } from './fixtures';

export const MINUTE = 60_000;
export const SECOND = 1_000;

export const EVENT_TYPES: readonly EventType[] = [
  'changed', 'phaseChanged', 'positionChanged', 'answerChanged', 'eliminationChanged', 'markChanged',
  'annotationsChanged', 'responseChanged', 'timerChanged', 'fiveMinuteReached', 'timeUp', 'breakEnded',
  'sectionStarted', 'prefChanged', 'scoreChanged', 'readOnlyChanged', 'flushRequired', 'commandRejected'
];

export interface Harness {
  engine: Engine;
  clock: FakeClock;
  questions: ExamQuestions;
  answers: ExamAnswers;
  events: EngineEvent[];
  /** Dispatch and fail the test if refused. */
  ok(command: Command): Result;
  send(command: Command): Result;
  /** Events of one type recorded so far. */
  seen<T extends EventType>(type: T): Extract<EngineEvent, { type: T }>[];
  /** The latest event of one type; fails the test when there is none. */
  last<T extends EventType>(type: T): Extract<EngineEvent, { type: T }>;
  phase(): string;
  remaining(section: SectionId): number | null;
  /** Fresh engine on the same clock and exam, for restore tests. */
  twin(): Harness;
  // Shortcuts; each starts from where the previous one ends.
  toSetup(): Harness;
  toIntro(options?: Partial<PracticeOptions>): Harness;
  toSectionOne(options?: Partial<PracticeOptions>): Harness;
  toBreakByTimeUp(options?: Partial<PracticeOptions>): Harness;
  toSectionTwo(options?: Partial<PracticeOptions>): Harness;
  toFinished(options?: Partial<PracticeOptions>): Harness;
}

/** A compact phase label: `question I 3`, `break ended`, `review II`. */
export function phaseLabel(engine: Engine): string {
  const p = engine.getState().phase;
  switch (p.kind) {
    case 'setup': return 'setup';
    case 'sectionIntro': return 'sectionIntro';
    case 'question': return `question ${p.section} ${p.index}`;
    case 'review': return `review ${p.section}`;
    case 'unscheduledBreak': return `unscheduledBreak ${p.section} ${p.returnTo}`;
    case 'break': return p.ended ? 'break ended' : 'break';
    default: return p.kind;
  }
}

export function harness(exam: 'fx-full' | 'fx-mini' = 'fx-full', clock = new FakeClock(FIXTURE_EPOCH)): Harness {
  const { questions, answers } = fixturePackage(exam);
  let ids = 0;
  const engine = createEngine({
    clock, newId: () => `attempt-${++ids}`, getQuestions: (id) => (id === questions.exam ? questions : undefined)
  });
  const events: EngineEvent[] = [];
  for (const type of EVENT_TYPES) engine.on(type, (event) => { events.push(event); });

  const h: Harness = {
    engine, clock, questions, answers, events,
    send: (command) => engine.dispatch(command),
    ok(command) {
      const result = engine.dispatch(command);
      if (!result.ok) throw new Error(`${command.type} refused: ${result.reason} ${result.detail ?? ''} in ${phaseLabel(engine)}`);
      return result;
    },
    seen: <T extends EventType>(type: T) => events.filter((event): event is Extract<EngineEvent, { type: T }> => event.type === type),
    last<T extends EventType>(type: T) {
      const all = h.seen(type);
      if (!all.length) throw new Error(`no ${type} event`);
      return all[all.length - 1];
    },
    phase: () => phaseLabel(engine),
    remaining: (section) => engine.getState().attempt?.sections[section].remainingSeconds ?? null,
    twin: () => harness(exam, clock),
    toSetup() { h.ok({ type: 'openSetup', examId: questions.exam }); return h; },
    toIntro(options) { h.toSetup().ok({ type: 'startAttempt', studentName: '  Practice Student ', options }); return h; },
    toSectionOne(options) { h.toIntro(options).ok({ type: 'beginSection' }); return h; },
    toBreakByTimeUp(options) {
      h.toSectionOne(options);
      clock.advance(questions.section1.minutes * MINUTE);
      h.ok({ type: 'tick' });
      return h;
    },
    toSectionTwo(options) { h.toBreakByTimeUp(options).ok({ type: 'skipBreak' }); return h; },
    toFinished(options) {
      h.toSectionTwo(options);
      clock.advance(questions.section2.minutes * MINUTE);
      h.ok({ type: 'tick' });
      return h;
    }
  };
  return h;
}
