import type { ExamAnswers, ExamQuestions } from '../content/types';
import type {
  Decision, EngineState, OptionId, Phase, PracticeOptions, Preferences, ResponseDoc, SectionId, Snapshot
} from '../contracts/session';

export type { ExamAnswers as AnswersData, ExamQuestions as QuestionPackage };
export type { Attempt, Decision, EngineState, Mark, OptionId, Phase, PracticeOptions, Preferences, QuestionState,
  ResponseDoc, Results, SavedAttempt, SectionId, SectionState, Snapshot, Tally, Timer } from '../contracts/session';

export type Command =
  | { type: 'openSetup'; examId: string }
  | { type: 'cancelSetup' }
  | { type: 'startAttempt'; studentName: string; options: PracticeOptions }
  | { type: 'beginSection' }
  | { type: 'goToQuestion'; index: number }
  | { type: 'next' }
  | { type: 'back' }
  | { type: 'openReview' }
  | { type: 'endSection'; confirmed: boolean }
  | { type: 'selectOption'; question: number; option: OptionId }
  | { type: 'clearOption'; question: number }
  | { type: 'setEliminated'; question: number; option: OptionId; eliminated: boolean }
  | { type: 'setMarked'; question: number; marked: boolean }
  | { type: 'setAnnotations'; scope: string; payload: unknown }
  | { type: 'setResponse'; part: string; doc: ResponseDoc }
  | { type: 'setTimerHidden'; hidden: boolean }
  | { type: 'dismissFiveMinuteNotice' }
  | { type: 'setPref'; key: keyof Preferences; value: boolean | number | null }
  | { type: 'startUnscheduledBreak'; confirmed: boolean }
  | { type: 'endUnscheduledBreak' }
  | { type: 'skipBreak' }
  | { type: 'resumeAfterBreak' }
  | { type: 'exitToHome'; confirmed?: boolean }
  | { type: 'openResults'; answers: ExamAnswers }
  | { type: 'scoreCriterion'; criterion: string; value: Decision }
  | { type: 'tick' }
  | { type: 'setReadOnly'; readOnly: boolean }
  | { type: 'continueHere'; snapshot: Snapshot; answers?: ExamAnswers };

export type RejectReason =
  | 'wrongPhase' | 'outOfRange' | 'sectionLocked' | 'notAllowedByOptions'
  | 'needsConfirmation' | 'timeExpired' | 'readOnly' | 'invalidPayload';
export type Result = { ok: true } | { ok: false; reason: RejectReason };

export type AttemptSnapshot = Snapshot & { attempt: NonNullable<Snapshot['attempt']> };
export type SnapshotCheck = { status: 'ready' | 'unknownExam' | 'examChanged'; snapshot: AttemptSnapshot } |
  { status: 'unreadable' };

export type EngineEvent =
  | { type: 'changed'; durable: boolean; flush: boolean }
  | { type: 'phaseChanged'; from: Phase; to: Phase; cause: 'command' | 'timeUp' | 'restore' }
  | { type: 'positionChanged'; section: SectionId; index: number }
  | { type: 'answerChanged'; question: number }
  | { type: 'eliminationChanged'; question: number }
  | { type: 'markChanged'; question: number }
  | { type: 'annotationsChanged'; scope: string }
  | { type: 'responseChanged'; part: string }
  | { type: 'timerChanged'; section: SectionId }
  | { type: 'fiveMinuteReached'; section: SectionId }
  | { type: 'timeUp'; section: SectionId }
  | { type: 'breakEnded' }
  | { type: 'prefChanged'; key: keyof Preferences }
  | { type: 'scoreChanged' }
  | { type: 'commandRejected'; command: Command['type'] | 'restore' | 'unknown'; reason: RejectReason };

export interface Engine {
  getState(): Readonly<EngineState>;
  dispatch(command: Command): Result;
  subscribe(listener: () => void): () => void;
  on<T extends EngineEvent['type']>(type: T, handler: (e: Extract<EngineEvent, { type: T }>) => void): () => void;
  snapshot(): Snapshot;
  inspectSnapshot(value: unknown, source?: 'import'): SnapshotCheck;
  canReplace(previous: AttemptSnapshot | null, next: AttemptSnapshot): boolean;
  /** Storage binding only. Acknowledge the exact snapshot accepted by the store. */
  recordSaved(snapshot: AttemptSnapshot): void;
  restore(snapshot: unknown, source?: 'stored' | 'owner'): Result;
}

export interface Dependencies {
  clock: { now(): number };
  newId(): string;
  getQuestions(examId: string): ExamQuestions | undefined;
}
