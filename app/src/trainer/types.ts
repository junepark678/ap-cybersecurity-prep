// The Trainer's app-side contracts (ADR 0010 sections 3.6, 3.8 and 3.9). No behaviour lives here: the log, the learner
// model and the picker implement these, and `fakes.ts` stands in for them until they exist.
import type {
  AnswerEvent, Difficulty, PickReason, PrefsEvent, Program, SetMode, TrainerEvent
} from '../content/generated/trainer-event';

export type { AnswerEvent, Difficulty, PickReason, Program, SetMode, TrainerEvent };

// ---- Content (section 3.5) ----------------------------------------------------------------------------------------
// TE0.7 owns these. This is the part the app contracts need; take the types generated from the trainer pack schemas in
// `content/generated/` once they exist, and delete these.

/** A row of `trainer/skills.json`. */
export interface Skill { id: string; program: Program; group: string; group_title: string; title: string; order: number; source: string }
/** `n`: the entry stands for the variants `<id>-001` to `<id>-<n>`. `s`: estimated seconds. */
export interface PoolEntry { id: string; rev: number; d: Difficulty; s: number; n?: number }
export interface TrainerIndex {
  format: 1;
  content_version: string;
  skills: Skill[];
  packs: { id: string; program: Program; file: string; hash: string; skills: string[] }[];
  pools: Record<string, PoolEntry[]>;
  sheets: { skill: string; rev: number; title: string; minutes: number }[];
  voids: { id: string; revs: 'all' | number[] }[];
}

// ---- Event log (section 3.6) --------------------------------------------------------------------------------------

/** One stored line. `raw` is the line exactly as it was read or written, without its `\n`; everything else is parsed from it. */
export interface Line { id: string; dev: string; seq: number; t: number; type: string; v: number; raw: string }

/**
 * What `parseSegment` returns. `lines` holds every line with a valid envelope that this version can read or must keep,
 * `newer` how many of those it can only keep. `bad` counts the lines it skipped. `torn`: the text did not end in `\n`.
 */
export interface Segment { lines: Line[]; torn: boolean; bad: number; newer: number }

type Envelope = 'v' | 'dev' | 'seq' | 't';
type Body<E> = E extends { type: 'evidence' } ? Omit<E, Envelope> : E extends unknown ? Omit<E, Envelope | 'id'> : never;
/** A record before the log stamps it. Only `evidence` brings its own id, which is made from the attempt and question. */
export type NewEvent = Body<TrainerEvent>;

export interface EventLog {
  readonly dev: string;
  /** Merged: one line per id, in `(t, id)` order. */
  lines(): readonly Line[];
  /**
   * Resolves only after the private write is durable. After a rejection nothing is in `lines()`; appending the same
   * event object again continues that write under the same id. An `evidence` id already held writes nothing.
   */
  append(event: NewEvent): Promise<Line>;
  /** Stores each line whose id is not held, or that wins over the held line with its id. Returns how many it stored. */
  importLines(lines: readonly Line[]): Promise<number>;
  /** Takes a new random device id, saves it, writes a `device` record for it and returns it. Stored lines keep their `dev`. */
  rotateDevice(): Promise<string>;
  subscribe(listener: () => void): () => void;
}

// ---- Learner model (section 3.8) ----------------------------------------------------------------------------------

export interface Prefs { programs: PrefsEvent['programs']; minutes: number; stars: string[] }
export type Band = 'new' | 'shaky' | 'building' | 'solid';
export interface SkillState {
  skill: string;
  /** Counted records, answers and mock evidence alike. */
  n: number;
  strength: number;
  band: Band;
  step: 0 | 1 | 2 | 3 | 4 | 5 | 6;
  dueAt: number | null;
  lastT: number | null;
  /** How many of the `n` were wrong. */
  misses: number;
}
/** A question answered in the running set. */
export interface DoneAnswer { item: string; skill: string; d: Difficulty; ok: boolean; why: PickReason }
export interface SetPlan { set: string; mode: SetMode; minutes: number; program: Program | null; skills: string[] }
/** The latest set without a `set_end`. Only the device that started it (`dev`) may offer to continue it. */
export interface OpenSet { plan: SetPlan; dev: string; done: DoneAnswer[]; lastT: number }
export interface LearnerState {
  /** Every skill of the index, answered or not. */
  skills: Map<string, SkillState>;
  /** The latest answer to each item, counted or not. */
  seen: Map<string, { t: number; ok: boolean }>;
  /** Items whose latest flag is on. */
  flagged: Set<string>;
  /** Programs of the last 50 answers to skills the index knows, counted or not, oldest first. */
  recent: Program[];
  prefs: Prefs;
  openSet: OpenSet | null;
}
export type FoldLearner = (lines: readonly Line[], index: TrainerIndex) => LearnerState;

// ---- Picker (section 3.9) -----------------------------------------------------------------------------------------

export interface Pick { item: string; rev: number; skill: string; why: PickReason }
export type NextPick = (state: LearnerState, index: TrainerIndex, plan: SetPlan, done: readonly DoneAnswer[], asOf: number) => Pick | null;
