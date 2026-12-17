// The versioned, plain-data record of one sitting (B0.5, issue #74). The engine produces and
// accepts it; storage writes it; attempt files (B0.6) wrap it. It never holds the answer key, a
// score derived from the key, or any view state that belongs to one window (zoom, scroll, focus).
import type { ResponseDoc } from './response-doc';

export type SectionId = 'I' | 'II';
export type OptionId = 'A' | 'B' | 'C' | 'D';

/** Practice settings fixed when the attempt begins. Defaults are provisional until B3.1. */
export interface PracticeOptions {
  /** `standard` uses the package durations, `extended` multiplies them, `untimed` has no clocks. */
  timing: 'standard' | 'extended' | 'untimed';
  /** Used only when `timing` is `extended`: the multiplier on each section duration. */
  extendedFactor: number;
  /** Practice mode (DEC-19): a confirmed early end from a review page. Untimed always allows it. */
  allowEarlyEnd: boolean;
  /** Scheduled break length in whole minutes, or null for the package value. */
  breakMinutes: number | null;
  /** What Exit the Exam does to a running section clock: keep running (DEC-28) or freeze. */
  clockOnExit: 'runs' | 'freezes';
}

/** Where a sitting stands. `home`, `setup` and `results` are never stored in a snapshot. */
export type Phase =
  | { kind: 'home' }
  | { kind: 'setup'; examId: string }
  | { kind: 'sectionIntro'; section: 'I' }
  | { kind: 'question'; section: SectionId; index: number }
  | { kind: 'review'; section: SectionId }
  | { kind: 'unscheduledBreak'; section: SectionId; returnTo: 'question' | 'review' }
  | { kind: 'break'; ended: boolean }
  | { kind: 'finished' }
  | { kind: 'results' };

/** The phases a snapshot can hold. */
export type SittingPhase = Extract<Phase, { kind: 'sectionIntro' | 'question' | 'review' | 'unscheduledBreak' | 'break' | 'finished' }>;

/** A started section clock. Epoch milliseconds throughout. */
export type Timer =
  | { mode: 'deadline'; deadline: number }
  | { mode: 'frozen'; remainingMs: number }
  | { mode: 'untimed' };

export interface SectionRecord {
  status: 'notStarted' | 'running' | 'ended';
  /** Zero-based position: question index in Section I, part index in Section II. */
  index: number;
  /** Full clock in ms, fixed at attempt start; null when untimed. */
  durationMs: number | null;
  /** Null until the section starts. */
  timer: Timer | null;
  startedAt: number | null;
  endedAt: number | null;
  endedBy: null | 'timeUp' | 'student';
  timerHidden: boolean;
  fiveMinuteReached: boolean;
  fiveMinuteNoticeDismissed: boolean;
}

export interface QuestionRecord {
  selected: OptionId | null;
  /** Sorted A to D, no repeats, never containing `selected`. */
  eliminated: OptionId[];
  marked: boolean;
}

export interface BreakRecord {
  /** Section I deadline (time-up) or the instant of the confirmed early end; null before. */
  anchor: number | null;
  /** `anchor` plus the break length; null before the break. */
  deadline: number | null;
  ended: boolean;
  /** How the break was left, once; later break commands are ignored. */
  resolution: null | 'skipped' | 'resumed';
}

export interface AttemptPrefs {
  eliminatorMode: boolean;
  /** Left-pane share of the divider for the current section, 0.3 to 0.7, or null for 50%. */
  dividerRatio: number | null;
  lineReader: boolean;
}

export const SNAPSHOT_FORMAT = 'apcy.attempt';
export const SNAPSHOT_VERSION = 1;

export interface Snapshot {
  format: typeof SNAPSHOT_FORMAT;
  version: typeof SNAPSHOT_VERSION;
  id: string;
  examId: string;
  examHash: string;
  studentName: string;
  options: PracticeOptions;
  createdAt: number;
  phase: SittingPhase;
  sections: Record<SectionId, SectionRecord>;
  /** Keyed by question number (1 to N) as a decimal string; only questions touched appear. */
  questions: Record<string, QuestionRecord>;
  /** Scope id to opaque JSON payload owned by B2.3. */
  annotations: Record<string, unknown>;
  /** Part letter to response. */
  responses: Record<string, ResponseDoc>;
  break: BreakRecord;
  prefs: AttemptPrefs;
  /** Self-scored FRQ criteria: criterion id to 0 or 1. Absent means not yet scored. */
  frqScores: Record<string, 0 | 1>;
  /** The largest clock value the engine has observed (ADR 0001 section 6). */
  lastObservedNow: number;
}
