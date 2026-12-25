// The Trainer's app-side contracts (ADR 0010 sections 3.6, 3.8 and 3.9). No behaviour lives here: the log, the learner
// model and the picker implement these, and `fakes.ts` stands in for them until they exist.
import type { PrivateStore } from '../native/types';
import type { PoolEntry, Skill, TrainerIndex, TrainerItem, TrainerPack, TrainerSheet } from '../content/generated/trainer';
import type {
  AnswerEvent, DeviceEvent, Difficulty, PickReason, Program, SetMode, TrainerEvent
} from '../content/generated/trainer-event';

export type { AnswerEvent, Difficulty, PickReason, PoolEntry, Program, SetMode, Skill, TrainerEvent, TrainerIndex, TrainerItem, TrainerPack, TrainerSheet };

// ---- Event log (section 3.6) --------------------------------------------------------------------------------------

/**
 * One line. `raw` is the line exactly as it was read or written, without its `\n`; everything else is parsed from it.
 * A line is identified by `raw`, a record by `id`: storing, presence in the folder and the check for a copied
 * installation compare `raw`, counting and merging compare `id`.
 */
export interface Line { id: string; dev: string; seq: number; t: number; type: string; v: number; raw: string }

/**
 * What `parseSegment` returns. `lines` holds every line with a valid envelope that this version can read or must keep,
 * `newer` how many of those it can only keep. `bad` counts the lines it skipped. `torn`: the text did not end in `\n`.
 */
export interface Segment { lines: Line[]; torn: boolean; bad: number; newer: number }

type Envelope = 'v' | 'dev' | 'seq' | 't';
type Body<E> = E extends { type: 'evidence' } ? Omit<E, Envelope> : E extends unknown ? Omit<E, Envelope | 'id'> : never;
/**
 * A record before the log stamps it. Only `evidence` brings its own id, which is made from the attempt and question.
 * There is no `device` here: the log writes those itself.
 */
export type NewEvent = Body<Exclude<TrainerEvent, DeviceEvent>>;
/** What the log puts in a `device` record. The host builds it from `DeviceHost.info()` and the time zone. */
export type DeviceDescription = Omit<DeviceEvent, Envelope | 'id' | 'type'>;

export interface EventLog {
  readonly dev: string;
  /** Merged: one line per id, in `(t, id)` order. */
  lines(): readonly Line[];
  /** Every line held, own and imported, also those that lost a merge. The sync pass compares the folder with these. */
  stored(): readonly Line[];
  /**
   * Resolves only after the private write is durable. After a rejection nothing is in `lines()`; appending the same
   * event object again continues that write under the same id. An `evidence` id already held writes nothing and
   * resolves to the line that counts. A `prefs` that could not be saved is not left behind either: the next one that is
   * saved holds its fields too, except those it names itself.
   */
  append(event: NewEvent): Promise<Line>;
  /** Stores each line that is not held byte for byte, whatever its id. Returns how many it stored. */
  importLines(lines: readonly Line[]): Promise<number>;
  /** Takes a new random device id, saves it, writes a `device` record for it and returns it. Stored lines keep their `dev`. */
  rotateDevice(): Promise<string>;
  subscribe(listener: () => void): () => void;
}
/** The log as it is opened. `rename` writes a `device` record with another name, or nothing if that is the name already. */
export interface DeviceLog extends EventLog { rename(name: string): Promise<void> }
/**
 * `random(bytes)` returns that many random bytes as lower-case hex. On opening, the log writes a `device` record when
 * it holds none for its id or `describe` gives something else than the latest one. Only the first record takes its
 * name from `describe`: later ones keep the name of the latest, which `rename` changes.
 */
export type OpenEventLog = (
  store: PrivateStore, clock: () => number, random: (bytes: number) => string, describe: () => Promise<DeviceDescription>
) => Promise<DeviceLog>;

// ---- Learner model (section 3.8) ----------------------------------------------------------------------------------

/** The goals after every `prefs` record. A record itself holds only what changed (`prefs.ts`). */
export interface Prefs { programs: Record<Program, { on: boolean; exam: string | null }>; minutes: number; stars: string[] }
export type Band = 'new' | 'shaky' | 'building' | 'solid';
export interface SkillState {
  skill: string;
  /** Counted records, answers and mock evidence alike. */
  n: number;
  strength: number;
  band: Band;
  step: 0 | 1 | 2 | 3 | 4 | 5 | 6;
  dueAt: number | null;
  /** `t` of the latest counted record. */
  lastT: number | null;
  /** How many of the `n` were wrong. */
  misses: number;
}
/** A question answered in the running set. */
export interface DoneAnswer { item: string; skill: string; d: Difficulty; ok: boolean; why: PickReason }
export interface SetPlan { set: string; mode: SetMode; minutes: number; program: Program | null; skills: string[] }
/** A set without a `set_end`. `lastT` is the `t` of its latest record. */
export interface OpenSet { plan: SetPlan; done: DoneAnswer[]; lastT: number }
export interface LearnerState {
  /** Every skill of the index, answered or not. */
  skills: Map<string, SkillState>;
  /** The rate P of each group of the index, by group id: where a skill without records starts. Placement compares these. */
  groupRate: Map<string, number>;
  /** The latest answer to each item, counted or not. */
  seen: Map<string, { t: number; ok: boolean }>;
  /** Items whose latest flag is on. */
  flagged: Set<string>;
  /** Programs of the last 50 answers to skills the index knows, counted or not, oldest first. */
  recent: Program[];
  prefs: Prefs;
  /** The latest open set of each device, by the `dev` of its `set_start`. A device offers to continue only its own. */
  openSets: Map<string, OpenSet>;
}
export type FoldLearner = (lines: readonly Line[], index: TrainerIndex) => LearnerState;

// ---- Picker (section 3.9) -----------------------------------------------------------------------------------------

export interface Pick { item: string; rev: number; skill: string; why: PickReason }
export type NextPick = (state: LearnerState, index: TrainerIndex, plan: SetPlan, done: readonly DoneAnswer[], asOf: number) => Pick | null;
