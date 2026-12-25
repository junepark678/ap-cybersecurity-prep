// Which skill and level a placement set asks next (ADR 0010 section 3.9). Choosing the item is the picker's job.
import type { FoldedState } from './model';
import type { DoneAnswer, LearnerState, Program, Skill, TrainerIndex } from './types';

export const PLACEMENT_QUESTIONS = 12;
export const PLACEMENT_PER_GROUP = 3;
const LEVELS = ['e', 'm', 'h'] as const;

/**
 * The group rate P of section 3.8. `LearnerState` does not carry it, but `foldLearner` returns it with each skill. For a
 * state made some other way, the strength of a skill without records is P exactly, and failing that the first skill's
 * strength stands in.
 */
function rate(state: LearnerState & Partial<Pick<FoldedState, 'facts'>>, group: readonly Skill[]): number {
  const known = state.facts?.get(group[0].id);
  if (known) return known.groupRate;
  const fresh = group.find(skill => state.skills.get(skill.id)!.n === 0) ?? group[0];
  return state.skills.get(fresh.id)!.strength;
}

/** `level` counts from 0 (easy). Null once the set has asked all it may. */
export function placementTurn(
  state: LearnerState, index: TrainerIndex, program: Program, done: readonly DoneAnswer[], available: (skill: string) => boolean
): { skill: string; level: number } | null {
  if (done.length >= PLACEMENT_QUESTIONS) return null;
  const groups = new Map<string, Skill[]>();
  for (const skill of index.skills.filter(skill => skill.program === program).sort((a, b) => a.order - b.order)) {
    const group = groups.get(skill.group);
    if (group) group.push(skill); else groups.set(skill.group, [skill]);
  }
  const open = [...groups.values()].map(skills => {
    const ids = new Set(skills.map(skill => skill.id));
    return { skills, asked: done.filter(answer => ids.has(answer.skill)), candidates: skills.filter(skill => available(skill.id)) };
  }).filter(group => group.candidates.length && group.asked.length < PLACEMENT_PER_GROUP);
  if (!open.length) return null;

  let group = open.find(entry => !entry.asked.length);
  if (!group) {
    const distances = open.map(entry => Math.abs(rate(state, entry.skills) - 0.5));
    const nearest = Math.min(...distances);
    group = open[distances.findIndex(distance => distance <= nearest + 1e-9)];
  }
  const times = (skill: Skill) => done.filter(answer => answer.skill === skill.id).length;
  const [skill] = [...group.candidates].sort((a, b) =>
    times(a) - times(b) || state.skills.get(a.id)!.n - state.skills.get(b.id)!.n || a.order - b.order);
  const last = group.asked[group.asked.length - 1];
  const level = last ? Math.min(2, Math.max(0, LEVELS.indexOf(last.d) + (last.ok ? 1 : -1))) : 1;
  return { skill: skill.id, level };
}
