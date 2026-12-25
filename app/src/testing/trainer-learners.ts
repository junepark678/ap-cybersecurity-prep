import { fakeLearner } from '../trainer/fakes';
import type { LearnerState, OpenSet, SkillState, TrainerIndex } from '../trainer/types';

/** Synthetic learners over the fixture bank, for the Start screen's tests (#531). None is a real person's progress. */
export const NOW = Date.UTC(2026, 11, 25, 9);
export const DEVICE = '00000000000000d1';
export const PHONE = '00000000000000e2';
const HOUR = 3_600_000;
const DAY = 24 * HOUR;
const LADDER = [0, 1, 3, 7, 14, 30, 60];

const known = (band: SkillState['band'], strength: number, step: SkillState['step'], dueInDays: number, n = 6): Partial<SkillState> => {
  const dueAt = NOW + dueInDays * DAY;
  return { n, band, strength, step, dueAt, lastT: dueAt - LADDER[step] * DAY, misses: band === 'solid' ? 0 : 3 };
};
const LATER = {
  'cy-1-1': known('solid', 0.86, 4, 9), 'bc-u3-chain': known('solid', 0.8, 3, 4), 'sat-rw-i-01': known('solid', 0.82, 3, 2),
  'sat-rw-c-01': known('shaky', 0.38, 1, 1), 'sat-m-a-02': known('building', 0.61, 2, 2),
};
const DUE = {
  ...LATER, 'sat-rw-c-03': known('building', 0.55, 1, -1), 'cy-3-4': known('solid', 0.78, 3, -2), 'bc-u6-ftc-evaluate': known('shaky', 0.44, 0, -0.2),
};
const openSet = (minutes: number, lastT: number, answers: number): OpenSet => ({
  plan: { set: '5e7'.padStart(32, '0'), mode: 'quick', minutes, program: null, skills: [] }, lastT,
  done: Array.from({ length: answers }, (_, k) => ({ item: `x-fxtrainer-${String(46 + k).padStart(3, '0')}`, skill: 'sat-m-a-01', d: 'e' as const, ok: true, why: 'new' as const })),
});

const only = (state: LearnerState, program: keyof LearnerState['prefs']['programs']): LearnerState => {
  for (const [id, setting] of Object.entries(state.prefs.programs)) setting.on = id === program;
  return state;
};
const withOpen = (state: LearnerState, device: string, set: OpenSet): LearnerState => { state.openSets.set(device, set); return state; };

export const LEARNERS = {
  'brand-new': index => fakeLearner(index),
  'three-due-two-weak': index => fakeLearner(index, DUE),
  'nothing-due': index => fakeLearner(index, LATER),
  'one-program': index => only(fakeLearner(index, DUE), 'sat-rw'),
  interrupted: index => withOpen(fakeLearner(index, DUE), DEVICE, openSet(5, NOW - 2 * HOUR, 4)),
  'open-on-phone': index => withOpen(fakeLearner(index, DUE), PHONE, openSet(5, NOW - HOUR, 4)),
  'no-program': index => { const state = fakeLearner(index); for (const setting of Object.values(state.prefs.programs)) setting.on = false; return state; },
  'all-flagged': index => {
    const state = fakeLearner(index);
    for (const { id, n } of Object.values(index.pools).flat()) {
      if (n === undefined) state.flagged.add(id);
      else for (let k = 1; k <= n; k += 1) state.flagged.add(`${id}-${String(k).padStart(3, '0')}`);
    }
    return state;
  },
  'many-due': index => fakeLearner(index, Object.fromEntries(index.skills.map(({ id }, k) => [id, known(k % 5 ? 'shaky' : 'solid', 0.2 + k / 500, 3, k % 4 ? -k : 5)]))),
} satisfies Record<string, (index: TrainerIndex) => LearnerState>;
export type LearnerName = keyof typeof LEARNERS;
