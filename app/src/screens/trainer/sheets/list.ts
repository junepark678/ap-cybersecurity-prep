import type { Program, Skill } from '../../../trainer/types';
import { programNames } from '../../../text/trainer-sync';

export interface SheetGroup { id: string; title: string; skills: Skill[] }
export interface ProgramSheets { program: Program; groups: SheetGroup[] }

/** The skills under their programs and groups, each in the order it first comes. */
export function grouped(skills: readonly Skill[]): ProgramSheets[] {
  const programs = new Map<Program, Map<string, SheetGroup>>();
  for (const skill of skills) {
    const groups = programs.get(skill.program) ?? new Map<string, SheetGroup>();
    programs.set(skill.program, groups);
    const group = groups.get(skill.group) ?? { id: skill.group, title: skill.group_title, skills: [] };
    groups.set(skill.group, group);
    group.skills.push(skill);
  }
  return [...programs].map(([program, groups]) => ({ program, groups: [...groups.values()] }));
}

const plain = (text: string): string => text.normalize('NFKD').replace(/[̀-ͯ]/g, '').replace(/[‘’]/g, "'").toLowerCase();

/** The skills whose title, unit or program hold every word of `query`. Those with all of them in the title come first. */
export function matching(skills: readonly Skill[], query: string): Skill[] {
  const words = plain(query).split(/\s+/).filter(Boolean);
  const holds = (text: string) => { const where = plain(text); return words.every(word => where.includes(word)); };
  const byTitle = skills.filter(({ title }) => holds(title));
  return [...byTitle, ...skills.filter(skill => !byTitle.includes(skill) && holds(`${skill.title} ${skill.group_title} ${programNames[skill.program]}`))];
}
