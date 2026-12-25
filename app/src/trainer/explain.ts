// The facts behind a skill's strength and review date (ADR 0010 section 3.8). Numbers and codes only: the interface
// turns them into words.
import { dueReason, LADDER_DAYS, type FoldedState, type Miss } from './model';
import type { SkillState } from './types';

export interface Explanation extends SkillState {
  /** The success rate of the skill's group, where a skill without records starts. */
  groupRate: number;
  lastMiss: Miss | null;
  /** The interval of the skill's step, in days. */
  intervalDays: number;
  /** Why it is due at `asOf`, or null when it is not (see `dueReason`). */
  due: 'schedule' | 'clock' | null;
}

export function explain(state: FoldedState, skill: string, asOf: number): Explanation {
  const found = state.skills.get(skill), facts = state.facts.get(skill);
  if (!found || !facts) throw new RangeError(`Not a skill of the index: ${skill}`);
  return { ...found, ...facts, intervalDays: LADDER_DAYS[found.step], due: dueReason(found, asOf) };
}
