// What a focus session is made of (ADR 0010 section 2.5): its lengths, its steps, the skills to propose and how it went.
// The session itself is one set of the set controller (`set.ts`), which holds its clock, its answers and its draft.
import { dueReason } from './model';
import type { Step } from './set';
import type { DoneAnswer, LearnerState, Skill, TrainerIndex, TrainerSheet } from './types';

export const FOCUS_MINUTES = [15, 25, 45] as const;
/** What the learner can add when the time is up. */
export const MORE_MINUTES = 5;
export const MOST_SKILLS = 2;

/** The quick checks of a sheet, as a set asks them. */
export const checkSteps = ({ skill, checks }: TrainerSheet): Step[] => checks.map(ask => ({ ask, skill }));
/** Each sheet with its quick checks. The questions that follow are the picker's. */
export const sessionSteps = (sheets: readonly TrainerSheet[]): Step[] =>
  sheets.flatMap(sheet => [{ read: sheet.skill }, ...checkSteps(sheet)]);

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

/** How many answers were right for each skill, in the order the session met them. */
export function bySkill(answers: readonly DoneAnswer[]): { skill: string; right: number; count: number }[] {
  const rows = new Map<string, { skill: string; right: number; count: number }>();
  for (const { skill, ok } of answers) {
    const row = rows.get(skill) ?? { skill, right: 0, count: 0 };
    rows.set(skill, { skill, right: row.right + Number(ok), count: row.count + 1 });
  }
  return [...rows.values()];
}

/** The time left as minutes and seconds. It stands at 0:00 once the time is up. */
export function timeLeft({ ms, limit }: { ms: number; limit: number }): string {
  const seconds = Math.max(0, Math.ceil((limit - ms) / 1000));
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
}
