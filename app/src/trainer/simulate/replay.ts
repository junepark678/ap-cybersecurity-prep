// Seeded picker cases as plain JSON, and their replay. `e2e/trainer-picker.spec.ts` runs one bundle of this in Node and
// in the browser engines and compares the picks.
import { DAY } from '../model';
import { findItem, nextPick } from '../picker';
import type { DoneAnswer, LearnerState, Pick, Program, SetPlan, SkillState, TrainerIndex } from '../types';
import { prng } from './learner';

export interface Case {
  skills: SkillState[];
  groupRate: [string, number][];
  seen: [string, { t: number; ok: boolean }][];
  flagged: string[];
  recent: Program[];
  prefs: LearnerState['prefs'];
  plan: SetPlan;
  /** One per question: the answers of the set. */
  oks: boolean[];
  asOf: number;
}

const PROGRAMS: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];

export function cases(index: TrainerIndex, count: number, seed: number): Case[] {
  const random = prng(seed);
  const below = (n: number) => Math.floor(random() * n);
  const one = <T>(list: readonly T[]): T => list[below(list.length)];
  return Array.from({ length: count }, (_, i): Case => {
    const asOf = Date.UTC(2027, 0, 1) + below(200) * DAY + below(DAY);
    const skills = index.skills.map(({ id }): SkillState => {
      const n = below(7), strength = random(), step = below(7) as SkillState['step'];
      return {
        skill: id, n, strength, step, misses: below(n + 1), lastT: n ? asOf - below(40) * DAY : null,
        band: n < 3 ? 'new' : strength < 0.5 ? 'shaky' : strength < 0.75 ? 'building' : 'solid',
        dueAt: n ? asOf + (below(80) - 30) * DAY + below(DAY) : null
      };
    });
    const some = () => {
      const skill = one(index.skills).id, { id, n } = one(index.pools[skill]);
      return n ? `${id}-${String(1 + below(n)).padStart(3, '0')}` : id;
    };
    const exam = () => random() < 0.5 ? null : new Date(asOf + (below(60) - 10) * DAY).toISOString().slice(0, 10);
    const pref = () => ({ on: random() < 0.8, exam: exam() });
    const mode = one(['quick', 'quick', 'skill', 'placement'] as const);
    return {
      skills, asOf,
      groupRate: [...new Set(index.skills.map(skill => skill.group))].map(group => [group, random()]),
      seen: Array.from({ length: below(600) }, () => [some(), { t: asOf - below(60 * DAY), ok: random() < 0.6 }]),
      flagged: Array.from({ length: below(40) }, some),
      recent: Array.from({ length: below(51) }, () => one(PROGRAMS)),
      prefs: {
        programs: { cy: pref(), bc: pref(), 'sat-rw': pref(), 'sat-math': pref() }, minutes: 5,
        stars: Array.from({ length: below(5) }, () => one(index.skills).id)
      },
      plan: {
        set: i.toString(16).padStart(32, '0'), mode, minutes: 5,
        program: mode === 'placement' || random() < 0.2 ? one(PROGRAMS) : null,
        skills: mode === 'skill' ? [one(index.skills).id, one(index.skills).id] : []
      },
      oks: Array.from({ length: 14 }, () => random() < 0.6)
    };
  });
}

/** The picks of each case's set, question after question, until the answers run out or nothing is left. */
export function replay(index: TrainerIndex, list: readonly Case[]): Pick[][] {
  return list.map(({ skills, groupRate, seen, flagged, recent, prefs, plan, oks, asOf }) => {
    const state: LearnerState = {
      skills: new Map(skills.map(skill => [skill.skill, skill])), groupRate: new Map(groupRate), seen: new Map(seen), flagged: new Set(flagged),
      recent, prefs, openSets: new Map()
    };
    const done: DoneAnswer[] = [], picks: Pick[] = [];
    for (const ok of oks) {
      const pick = nextPick(state, index, plan, done, asOf);
      if (!pick) break;
      picks.push(pick);
      done.push({ item: pick.item, skill: pick.skill, d: findItem(index, pick.skill, pick.item)!.d, ok, why: pick.why });
    }
    return picks;
  });
}
