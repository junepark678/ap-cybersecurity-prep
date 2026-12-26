// What a focus session is made of (ADR 0010 section 2.5): its lengths, its steps and the skills to propose.
// The session itself is one set of the set controller (`set.ts`), which holds its clock, its answers and its draft.
import { dueReason } from './model';
import { findItem } from './picker';
import type { Resumable, Step } from './set';
import type { LearnerState, Skill, TrainerIndex, TrainerSheet } from './types';

export const FOCUS_MINUTES = [15, 25, 45] as const;
/** What the learner can add when the time is up. */
export const MORE_MINUTES = 5;
export const MOST_SKILLS = 2;

/** Within this time a sheet or a quick check is still in mind. Seen again, it is neither a new reading nor a new answer. */
export const IN_MIND_MS = 60 * 60 * 1000;

/** The quick checks of a sheet, as a set asks them. */
export const checkSteps = ({ skill, checks }: TrainerSheet): { ask: string; skill: string }[] => checks.map(ask => ({ ask, skill }));

export interface ChecksNow {
  steps: Step[];
  /** They are what is left of the set that is open, which goes on with them. */
  open: boolean;
  /** When the first of those left out because they are in mind is back, or null when there is none. */
  backAt: number | null;
}
/** The quick checks of a sheet that can be asked now. Those that are flagged or gone never are. */
export function checksNow(sheet: TrainerSheet, state: LearnerState, index: TrainerIndex, asOf: number, open: Resumable | null = null): ChecksNow {
  const there = checkSteps(sheet).filter(({ ask, skill }) => !state.flagged.has(ask) && findItem(index, skill, ask));
  if (open?.own && open.plan.skills.includes(sheet.skill)) {
    const left = there.filter(({ ask }) => !open.done.some(({ item }) => item === ask));
    if (left.length) return { steps: left, open: true, backAt: null };
  }
  const inMind = there.flatMap(({ ask }) => {
    const seen = state.seen.get(ask);
    // An answer of a device whose clock is wrong is not waited for.
    return seen && Math.abs(asOf - seen.t) < IN_MIND_MS ? [{ ask, back: seen.t + IN_MIND_MS }] : [];
  });
  return {
    steps: there.filter(({ ask }) => !inMind.some(one => one.ask === ask)), open: false,
    backAt: inMind.length ? Math.min(...inMind.map(({ back }) => back)) : null,
  };
}
/** Each sheet with its quick checks. The questions that follow are the picker's, and the sheets' further examples come last. */
export const sessionSteps = (sheets: readonly TrainerSheet[], state: LearnerState, index: TrainerIndex, asOf: number): Step[] => [
  ...sheets.flatMap(sheet => [{ read: sheet.skill }, ...checksNow(sheet, state, index, asOf).steps]),
  ...sheets.filter(({ more }) => more?.length).map(({ skill }) => ({ more: skill })),
];

/** Why a skill is worth a sheet now, or null when it can wait. A weak one that is also due counts as weak. */
export type Need = 'weak' | 'due' | 'new' | null;
export function needOf(state: LearnerState, skill: string, asOf: number): Need {
  const known = state.skills.get(skill);
  if (!known) return null;
  if (known.n >= 3 && known.band !== 'solid') return 'weak';
  if (dueReason(known, asOf)) return 'due';
  return known.n < 3 ? 'new' : null;
}

/** The skills of the programs that are on and that have a sheet, in the order of the index. */
export function sheetSkills(state: LearnerState, index: TrainerIndex): Skill[] {
  const sheets = new Set(index.sheets.map(({ skill }) => skill));
  return index.skills.filter(({ id, program }) => sheets.has(id) && state.prefs.programs[program].on);
}

const NEEDS: readonly Need[] = ['weak', 'due', 'new', null];
/**
 * The skills with a sheet and questions, the ones to propose first in front: weak by strength, due by date, new with the
 * starred first and then every program's first ones, and the rest.
 */
export function proposals(state: LearnerState, index: TrainerIndex, asOf: number): { skill: Skill; need: Need }[] {
  const rank = ({ skill, need }: { skill: Skill; need: Need }): number[] => {
    const { strength, dueAt } = state.skills.get(skill.id)!;
    return [NEEDS.indexOf(need), need === 'weak' ? strength : need === 'due' ? dueAt! : state.prefs.stars.includes(skill.id) ? 0 : 1, skill.order];
  };
  return sheetSkills(state, index).filter(({ id }) => index.pools[id]?.length)
    .map(skill => ({ skill, need: needOf(state, skill.id, asOf) }))
    .sort((a, b) => { const [x, y] = [rank(a), rank(b)]; return x[0] - y[0] || x[1] - y[1] || x[2] - y[2]; });
}

/** The time left as minutes and seconds. It stands at 0:00 once the time is up. */
export function timeLeft({ ms, limit }: { ms: number; limit: number }): string {
  const seconds = Math.max(0, Math.ceil((limit - ms) / 1000));
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
}
