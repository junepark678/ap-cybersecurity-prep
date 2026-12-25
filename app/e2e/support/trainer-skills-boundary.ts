import type { TrainerNav } from '../../src/shell/trainer-nav';
import type { EventLog, TrainerEvent } from '../../src/trainer/types';

type Body<E> = E extends unknown ? Omit<E, 'v' | 'id' | 'dev' | 'seq'> : never;
/** What the harness of the skill screens (#535) hands to its tests. */
export interface SkillsHarness {
  nav: TrainerNav;
  log: EventLog;
  now: number;
  /** Records from another device, as a sync pass brings them in. Resolves to their ids. */
  receive(events: Body<TrainerEvent>[]): Promise<string[]>;
  /** Imports the text of an exported file. Returns how many lines were stored and how many could not be read. */
  importText(text: string): Promise<{ stored: number; bad: number }>;
  /** The learner's whole state, as text. */
  state(): string;
  /** `explain()` of a skill at the harness's time. */
  explain(skill: string): { n: number; misses: number; band: string; dueAt: number | null };
  /** Every later write fails while this is set. */
  failWrites: boolean;
  /** The test's own place to keep the content while a pack is missing. */
  packs?: typeof window.APCY_DATA;
}

declare global {
  interface Window { progress?: SkillsHarness }
}
