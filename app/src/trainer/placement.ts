// Which skill and level a placement set asks next (ADR 0010 section 3.9). Choosing the item is the picker's job.
import type { DoneAnswer, LearnerState, Program, Skill, TrainerIndex } from './types';

export const PLACEMENT_QUESTIONS = 12;
export const PLACEMENT_PER_GROUP = 3;
const LEVELS = ['e', 'm', 'h'] as const;

interface Turn { skill: string; level: number }

/**
 * `level` counts from 0 (easy). Null once the set has asked all it may. Several programs share the questions (C50): the
 * one that was asked least comes next, and one with nothing left to ask leaves its share to the others.
 */
export function placementTurn(
  state: LearnerState, index: TrainerIndex, programs: readonly Program[], done: readonly DoneAnswer[], available: (skill: string) => boolean
): Turn | null {
  if (done.length >= PLACEMENT_QUESTIONS) return null;
  const share = Math.ceil(PLACEMENT_QUESTIONS / programs.length), of = new Map(index.skills.map(({ id, program }) => [id, program]));
  const asked = (program: Program) => done.filter(({ skill }) => of.get(skill) === program).length;
  for (const program of [...programs].sort((a, b) => asked(a) - asked(b))) {
    const turn = turnIn(state, index, program, share, done, available);
    if (turn) return turn;
  }
  return null;
}

function turnIn(
  state: LearnerState, index: TrainerIndex, program: Program, share: number, done: readonly DoneAnswer[], available: (skill: string) => boolean
): Turn | null {
  const groups = new Map<string, Skill[]>();
  for (const skill of index.skills.filter(skill => skill.program === program).sort((a, b) => a.order - b.order)) {
    const group = groups.get(skill.group);
    if (group) group.push(skill); else groups.set(skill.group, [skill]);
  }
  const open = [...groups.values()].map((skills, place) => {
    const ids = new Set(skills.map(skill => skill.id));
    return { place, skills, asked: done.filter(answer => ids.has(answer.skill)), candidates: skills.filter(skill => available(skill.id)) };
  }).filter(group => group.candidates.length && group.asked.length < PLACEMENT_PER_GROUP);
  if (!open.length) return null;

  const fresh = open.filter(entry => !entry.asked.length);
  let group: typeof open[number] | undefined = fresh[0];
  if (group && groups.size > share) {
    // Too few questions for every group: they are spread over the whole program, not spent on its beginning.
    const begun = [...groups.values()].filter(skills => done.some(answer => skills.some(({ id }) => id === answer.skill))).length;
    const wanted = Math.floor((begun + 0.5) * groups.size / share);
    group = fresh.reduce((best, entry) => Math.abs(entry.place - wanted) < Math.abs(best.place - wanted) ? entry : best);
  }
  if (!group) {
    const distances = open.map(entry => Math.abs(state.groupRate.get(entry.skills[0].group)! - 0.5));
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
