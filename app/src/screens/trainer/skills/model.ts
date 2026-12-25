import type { Explanation } from '../../../trainer/explain';
import type { LearnerState, Program, Skill, SkillState, TrainerIndex } from '../../../trainer/types';
import { dueReason } from '../../../trainer/model';
import { fill } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';
import { countDays, daysBetween } from './days';
import { isVoid } from './history';

export interface SkillGroup { id: string; title: string; program: Program; skills: Skill[] }

/**
 * Every skill in the group the curriculum gives it. In a group the weakest is first and New ones, which are not weak,
 * are last, those with an answer before the rest. The groups go by their weakest skill, then in curriculum order.
 */
export function arrange(index: TrainerIndex, state: LearnerState): SkillGroup[] {
  const place = new Map(index.skills.map(({ id }, at) => [id, at]));
  // A strength is under 1, so a New skill ranks after all that have one.
  const rank = ({ id }: Skill): number => {
    const { band, strength, n } = state.skills.get(id)!;
    return band !== 'new' ? strength : n ? 2 : 3;
  };
  const groups = new Map<string, SkillGroup>();
  for (const skill of index.skills) {
    const group = groups.get(skill.group) ?? { id: skill.group, title: skill.group_title, program: skill.program, skills: [] };
    groups.set(skill.group, group);
    group.skills.push(skill);
  }
  const byRank = (a: Skill, b: Skill) => rank(a) - rank(b) || place.get(a.id)! - place.get(b.id)!;
  for (const { skills } of groups.values()) skills.sort(byRank);
  return [...groups.values()].sort((a, b) => byRank(a.skills[0], b.skills[0]));
}

/** When a skill is due, in a word or two. Null while it has no counted answer. */
export function dueWords(state: SkillState, now: number): string | null {
  if (state.dueAt === null) return null;
  if (dueReason(state, now)) return skillsText.due;
  const days = daysBetween(now, state.dueAt);
  return days < 1 ? skillsText.today : days === 1 ? skillsText.tomorrow : fill(skillsText.inDays, { days });
}

/** From here on the plain share of right answers would mislead. */
const FAR = 0.1;

/**
 * The group whose other answers explain a strength that the skill's own right and wrong do not add up to, or null. They
 * always count a little; it is worth saying only when they pull the strength well away from the plain share.
 */
export function pullingGroup(index: TrainerIndex, state: LearnerState, { skill, n, misses, strength, groupRate }: Explanation): string | null {
  const { group, group_title: title } = index.skills.find(({ id }) => id === skill)!;
  const share = (n - misses) / n, by = strength - share;
  if (!n || Math.abs(by) < FAR || (groupRate - share) * by <= 0) return null;
  return index.skills.some(other => other.group === group && other.id !== skill && state.skills.get(other.id)!.n) ? title : null;
}

/** Why the skill has its band and its date: at most two sentences, one after the other. */
export function whyWords({ n, misses, band, step, dueAt, due, intervalDays }: Explanation, now: number, group: string | null = null): string[] {
  if (dueAt === null) return [skillsText.noAnswers];
  const answers = n === 1 ? skillsText.oneAnswer : fill(skillsText.answers, { count: n });
  const days = daysBetween(now, dueAt);
  return [
    band === 'new' ? fill(skillsText.fewAnswers, { answers }) : fill(group ? skillsText.basisGroup : skillsText.basis, { answers, right: n - misses, wrong: misses, group: group ?? '' }),
    due === 'clock' ? skillsText.dueClock
      // Only a wrong answer leads to step 0.
      : due ? step === 0 ? skillsText.dueMissed : fill(skillsText.dueBreak, { interval: countDays(intervalDays) })
      : days < 1 ? skillsText.nextToday : days === 1 ? skillsText.nextTomorrow : fill(skillsText.nextDays, { days }),
  ];
}

/** Whether a set on this skill would have a question. The picker (#530) owns the rule and does the choosing. */
export function hasQuestions(index: TrainerIndex, state: LearnerState, skill: string): boolean {
  return (index.pools[skill] ?? []).some(({ id, rev, n }) =>
    (n === undefined ? [id] : Array.from({ length: n }, (_, k) => `${id}-${String(k + 1).padStart(3, '0')}`))
      .some(item => !state.flagged.has(item) && !isVoid(index, item, rev)));
}

/** A skill from newer content on another device has no title here. */
export const titleOf = (index: TrainerIndex, skill: string): string => index.skills.find(({ id }) => id === skill)?.title ?? skill;
