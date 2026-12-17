/** Plain, serializable data shared by the engine, editor and screens. */
export type SectionId = 'I' | 'II';
export type OptionId = 'A' | 'B' | 'C' | 'D';
export type Mark = 'bold' | 'italic' | 'underline' | 'superscript' | 'subscript';
export interface ResponseDoc {
  v: 1;
  paragraphs: { indent: number; runs: { text: string; marks: Mark[] }[] }[];
}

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

export type Timer =
  | { mode: 'deadline'; deadline: number }
  | { mode: 'frozen'; remainingMs: number }
  | { mode: 'untimed' };

export interface SectionState {
  status: 'notStarted' | 'running' | 'ended';
  index: number;
  timer: Timer;
  remainingSeconds: number | null;
  timerHidden: boolean;
  fiveMinuteReached: boolean;
  fiveMinuteNoticeDismissed: boolean;
  endedBy: null | 'timeUp' | 'student';
}

export type PracticeOptions = {
  allowEarlyEnd: boolean;
  breakMinutes: number;
  clockOnExit: 'runs' | 'freezes';
} & (
  | { timing: 'standard' | 'untimed' }
  | { timing: 'extended'; extendedMinutes: Record<SectionId, number> }
);

export interface QuestionState { selected: OptionId | null; eliminated: OptionId[]; marked: boolean }
export interface Preferences { eliminatorMode: boolean; dividerRatio: number | null; lineReader: boolean }
export type Decision = 0 | 1 | null;
export interface Tally { correct: number; total: number }
export interface Results {
  mcq: Tally;
  byUnit: Record<string, Tally>;
  bySkill: Record<string, Tally>;
  bySkillCategory: Record<string, Tally>;
  criteria: Record<string, Decision>;
  frqPoints: number;
  fraction: { numerator: number; denominator: number } | null;
  composite: number | null;
}

export interface SavedAttempt {
  id: string;
  examId: string;
  examHash: string;
  studentName: string;
  options: PracticeOptions;
  sections: Record<SectionId, SectionState>;
  questions: Record<number, QuestionState>;
  annotations: Record<string, unknown>;
  responses: Record<string, ResponseDoc>;
  break: { deadline: number | null; ended: boolean; skipped: boolean; remainingSeconds: number | null };
  prefs: Preferences;
  decisions: Record<string, 0 | 1>;
  lastObservedNow: number;
}

export interface Attempt extends SavedAttempt {
  results: Results | null;
}

export interface Snapshot {
  version: 1;
  phase: Exclude<Phase, { kind: 'results' }>;
  attempt: SavedAttempt | null;
}

export interface EngineState {
  phase: Phase;
  readOnly: boolean;
  attempt: Attempt | null;
}
