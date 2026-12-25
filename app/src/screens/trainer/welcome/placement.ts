import { PLACEMENT_PER_GROUP, PLACEMENT_QUESTIONS } from '../../../trainer/placement';
import type { Program, TrainerIndex } from '../../../trainer/types';
import type { Answered, History } from '../skills/history';

const inOrder = (index: TrainerIndex, program: Program) => index.skills.filter(skill => skill.program === program).sort((a, b) => a.order - b.order);

/** How many questions a placement asks, by the limits of `trainer/placement.ts`. One that was flagged may make it shorter. */
export function placementLength(index: TrainerIndex, program: Program): number {
  const held = new Map<string, number>();
  for (const { id, group } of inOrder(index, program))
    held.set(group, (held.get(group) ?? 0) + (index.pools[id] ?? []).reduce((sum, { n }) => sum + (n ?? 1), 0));
  return Math.min(PLACEMENT_QUESTIONS, [...held.values()].reduce((sum, count) => sum + Math.min(PLACEMENT_PER_GROUP, count), 0));
}

export interface Unit { id: string; title: string; right: number; count: number }

/** What a placement found, unit by unit in curriculum order. A withdrawn question says nothing about the learner. */
export function unitsOf(index: TrainerIndex, program: Program, answers: readonly Answered[]): Unit[] {
  const units = new Map<string, Unit>();
  const groups = new Map<string, string>();
  for (const { id, group, group_title: title } of inOrder(index, program)) {
    groups.set(id, group);
    if (!units.has(group)) units.set(group, { id: group, title, right: 0, count: 0 });
  }
  for (const { skill, ok, voided } of answers) {
    const unit = units.get(groups.get(skill) ?? '');
    if (!unit || voided) continue;
    unit.count++;
    if (ok) unit.right++;
  }
  return [...units.values()];
}

/** The latest placement of a program that has an answer, wherever it was taken. */
export function lastPlacement({ sets, answers }: History, program: Program): { set: string; t: number; count: number } | null {
  let last: { set: string; t: number; count: number } | null = null;
  for (const { set, mode, program: of } of sets.values()) {
    if (mode !== 'placement' || of !== program) continue;
    const own = answers.filter(({ answer, repeated }) => answer?.set === set && !repeated);
    if (own.length) last = { set, t: own[own.length - 1].t, count: own.length };
  }
  return last;
}
