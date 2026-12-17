// Public types of the sitting engine (ADR 0001 section 11, refined by B0.5). See docs/app/session.md.
import type {
  AttemptPrefs, BreakRecord, OptionId, Phase, PracticeOptions, QuestionRecord, SectionId, SectionRecord,
  Snapshot
} from '../contracts/attempt';
import type { ResponseDoc } from '../contracts/response-doc';
import type { Results } from '../contracts/results';
import type { ExamAnswers, ExamQuestions } from '../content/types';

export type {
  AttemptPrefs, BreakRecord, OptionId, Phase, PracticeOptions, QuestionRecord, ResponseDoc, Results, SectionId,
  SectionRecord, Snapshot
};

/** A section as screens read it: the stored record plus the clock read at `AttemptState.now`. */
export interface SectionState extends SectionRecord {
  /** Milliseconds left on a running timed clock, never below zero; null when not applicable. */
  remainingMs: number | null;
  /** `ceil(remainingMs / 1000)`; null when not applicable. */
  remainingSeconds: number | null;
}

export interface AttemptState {
  id: string;
  examId: string;
  examHash: string;
  studentName: string;
  options: PracticeOptions;
  createdAt: number;
  sections: Record<SectionId, SectionState>;
  questions: Readonly<Record<string, QuestionRecord>>;
  annotations: Readonly<Record<string, unknown>>;
  responses: Readonly<Record<string, ResponseDoc>>;
  break: BreakRecord & { remainingMs: number | null; remainingSeconds: number | null };
  prefs: AttemptPrefs;
  frqScores: Readonly<Record<string, 0 | 1>>;
  /** Effective time of the last reconciliation: the larger of the clock and the high-water mark. */
  now: number;
  lastObservedNow: number;
  /** Present only in the results phase. */
  results: Results | null;
}

export interface EngineState {
  phase: Phase;
  readOnly: boolean;
  attempt: AttemptState | null;
}

export type PrefKey = keyof AttemptPrefs;

export type Command =
  | { type: 'openSetup'; examId: string }
  | { type: 'cancelSetup' }
  | { type: 'startAttempt'; studentName: string; options?: Partial<PracticeOptions> }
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
  | { type: 'setPref'; key: PrefKey; value: boolean | number | null }
  | { type: 'startUnscheduledBreak' }
  | { type: 'endUnscheduledBreak' }
  | { type: 'skipBreak' }
  | { type: 'resumeAfterBreak' }
  | { type: 'exitToHome' }
  | { type: 'openResults'; answers: ExamAnswers }
  | { type: 'scoreCriterion'; criterion: string; value: 0 | 1 | null }
  | { type: 'tick' }
  | { type: 'setReadOnly'; readOnly: boolean }
  | { type: 'continueHere'; snapshot: unknown };

export type CommandType = Command['type'];

export type RejectReason =
  | 'wrongPhase' | 'outOfRange' | 'sectionLocked' | 'notAllowedByOptions'
  | 'needsConfirmation' | 'timeExpired' | 'readOnly' | 'invalidPayload' | 'timerForcedVisible';

/** `changed: false` marks an accepted command that had nothing to do (idempotent repeat). */
export type Result = { ok: true; changed: boolean } | { ok: false; reason: RejectReason; detail?: string };

export type PhaseCause = 'command' | 'timeUp' | 'restore';
export type FlushReason = 'phase' | 'exit' | 'restore';

export type EngineEvent =
  | { type: 'changed'; durable: boolean }
  | { type: 'phaseChanged'; from: Phase; to: Phase; cause: PhaseCause }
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
  | { type: 'sectionStarted'; section: SectionId; deadline: number | null }
  | { type: 'prefChanged'; key: PrefKey }
  | { type: 'scoreChanged' }
  | { type: 'readOnlyChanged'; readOnly: boolean }
  | { type: 'flushRequired'; reason: FlushReason; snapshot: Snapshot }
  | { type: 'commandRejected'; command: CommandType | 'restore'; reason: RejectReason };

export type EventType = EngineEvent['type'];

export interface Clock { now(): number }

export interface EngineDeps {
  clock: Clock;
  /** A fresh attempt id; the shell passes one built on crypto.getRandomValues. */
  newId(): string;
  /** The question part of a loaded exam, or undefined when it is not loaded. */
  getQuestions(examId: string): ExamQuestions | undefined;
}

export interface Engine {
  getState(): Readonly<EngineState>;
  dispatch(command: Command): Result;
  /** Called after every dispatch or restore that replaced the state. */
  subscribe(listener: () => void): () => void;
  on<T extends EventType>(type: T, handler: (event: Extract<EngineEvent, { type: T }>) => void): () => void;
  /** The attempt as a plain versioned object, or null when no attempt is open. */
  snapshot(): Snapshot | null;
  /** Open a stored attempt from home or setup, applying every transition its deadlines passed. */
  restore(snapshot: unknown): Result;
}
