// A synthetic index over the real skill list: ids of the right shape and no questions. For tests and the simulation.
import { readFileSync } from 'node:fs';
import type { PoolEntry, Program, Skill, TrainerIndex } from '../types';

export const SKILLS = (JSON.parse(readFileSync(new URL('../../../../trainer/skills.json', import.meta.url), 'utf8')) as
  { skills: Skill[] }).skills;

export interface Supply { hand: number; templates: number; levels: PoolEntry['d'][] }
/** The raised volume targets of ADR 0010 section 2.8 (C37). Every template level has its 40 variants (C32). */
export const FULL: Record<Program, Supply> = {
  cy: { hand: 48, templates: 0, levels: [] },
  bc: { hand: 15, templates: 2, levels: ['e', 'm', 'h'] },
  'sat-math': { hand: 30, templates: 2, levels: ['e', 'm', 'h'] },
  'sat-rw': { hand: 120, templates: 0, levels: [] }
};
const SECONDS: Record<Program, number> = { cy: 60, bc: 75, 'sat-math': 75, 'sat-rw': 70 };
const LEVELS: PoolEntry['d'][] = ['e', 'm', 'h'];

export function poolOf(skill: Skill, { hand, templates, levels }: Supply): PoolEntry[] {
  const s = SECONDS[skill.program];
  const entries: PoolEntry[] = Array.from({ length: hand }, (_, i) =>
    ({ id: `${skill.id}-s${String(i + 1).padStart(2, '0')}`, rev: 1, d: LEVELS[i % 3], s }));
  for (let t = 1; t <= templates; t++) for (const d of levels) entries.push({ id: `${skill.id}-t${t}${d}`, rev: 1, d, s, n: 40 });
  return entries;
}

/** `supply` answers for each skill what it has; nothing means no content yet. */
export function syntheticIndex(supply: (skill: Skill) => Supply | null = skill => FULL[skill.program]): TrainerIndex {
  const pools: TrainerIndex['pools'] = {};
  for (const skill of SKILLS) {
    const has = supply(skill);
    if (has) pools[skill.id] = poolOf(skill, has);
  }
  return { format: 1, content_version: '00000000', skills: SKILLS, packs: [], pools, sheets: [], voids: [] };
}
