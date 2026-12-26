// Synthetic learners, and a loop that lets one practise through the real set controller.
import { fakeEventLog, fakePrivateStore } from '../fakes';
import { DAY, foldLearner } from '../model';
import { findItem } from '../picker';
import { createSetController } from '../set';
import type { Difficulty, NewEvent, Pick, Program, SetPlan, TrainerIndex } from '../types';

export const START = Date.UTC(2027, 0, 4, 8);

/** Mulberry32: small, seeded, and the same everywhere. */
export function prng(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}
export const between = (random: () => number, low: number, high: number): number => low + random() * (high - low);

/** How likely a learner of this ability answers a question of level `d`. */
export const chance = (ability: number, d: Difficulty): number =>
  Math.min(0.98, Math.max(0.02, ability + (d === 'e' ? 0.15 : d === 'h' ? -0.15 : 0)));

export interface Learner {
  seed: number;
  /** Chance of answering a medium question of this skill, at the start. */
  ability: (skill: string, random: () => number) => number;
  /** Share of the gap to certainty closed by each question, right or wrong. */
  learns: number;
  /** How likely an answer is right on day `day`, in place of `chance`: a learner who gets better or worse, or finds the levels further apart. */
  chance?: (ability: number, d: Difficulty, day: number) => number;
  /** Sets on day `day` (0 first), each this many minutes. */
  sets: (day: number, random: () => number) => number[];
  programs?: Partial<Record<Program, { on: boolean; exam: string | null }>>;
  /** Records the learner starts with. */
  history?: NewEvent[];
  /** Programs the learner takes a placement set in, just before the first day. */
  placement?: Program[];
}
export interface Asked { day: number; set: number; position: number; pick: Pick; d: Difficulty; ok: boolean; t: number }

export async function practise(learner: Learner, index: TrainerIndex, days: number): Promise<Asked[]> {
  const random = prng(learner.seed);
  let now = START;
  // Set ids come from a stream of their own, random as in the app: a set's rhythm starts where its id's hash says.
  const ids = prng(learner.seed * 65_537 + 1);
  const clock = () => now;
  const log = fakeEventLog(clock);
  if (learner.programs) {
    await log.append({ type: 'prefs', programs: learner.programs });
  }
  for (const event of learner.history ?? []) await log.append(event);
  const controller = createSetController({
    log, store: fakePrivateStore(clock), index, fold: foldLearner, clock,
    random: bytes => Array.from({ length: bytes }, () => Math.floor(ids() * 256).toString(16).padStart(2, '0')).join('')
  });
  const abilities = new Map(index.skills.map(skill => [skill.id, learner.ability(skill.id, random)]));
  const likely = (ability: number, d: Difficulty) => learner.chance ? learner.chance(ability, d, Math.max(0, (now - START) / DAY)) : chance(ability, d);
  /** Answers the set on screen to its end, telling `record` about each question. */
  async function answer(record: (question: Omit<Asked, 'day' | 'set'>) => void): Promise<void> {
    for (let view = controller.view(); view.phase === 'question'; view = controller.view()) {
      const { pick, n } = view;
      const { d } = findItem(index, pick.skill, pick.item)!;
      const ability = abilities.get(pick.skill)!;
      const ok = random() < likely(ability, d);
      now += Math.round(between(random, 30_000, 90_000));
      await controller.check({ kind: 'choice', given: ok ? 'a' : 'b', ok });
      record({ position: n - 1, pick, d, ok, t: now });
      abilities.set(pick.skill, ability + learner.learns * (1 - ability));
      now += 10_000; // reading the feedback
      await controller.next();
    }
  }
  for (const [nth, program] of (learner.placement ?? []).entries()) {
    now = START - (6 - nth) * 3_600_000;
    await controller.start({ mode: 'placement', minutes: 5, program, skills: [] });
    await answer(() => {});
  }
  const asked: Asked[] = [];
  let sets = 0;
  for (let day = 0; day < days; day++) {
    for (const [nth, minutes] of learner.sets(day, random).entries()) {
      now = START + day * DAY + nth * 3 * 3_600_000;
      const choice: Omit<SetPlan, 'set'> = { mode: 'quick', minutes, program: null, skills: [] };
      if (!await controller.start(choice)) continue;
      sets++;
      await answer(question => asked.push({ day, set: sets, ...question }));
    }
  }
  return asked;
}
