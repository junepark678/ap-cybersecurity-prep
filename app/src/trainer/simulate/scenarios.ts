// The synthetic learners and indexes of the simulation, shared by its tests and its report.
import { describe, beforeAll, expect, it } from 'vitest';
import type { Program, TrainerIndex } from '../types';
import { FULL, syntheticIndex } from './content';
import { between, practise, type Learner } from './learner';
import { crowding, measure, missing, mix, placement, plainCorrelation, weakInFour, weakRuns, type Start } from './measure';

export const full = syntheticIndex();
export const rw = syntheticIndex(skill => skill.program === 'sat-rw' ? FULL['sat-rw'] : null);
const off = { on: false, exam: null };
const rwOnly = { cy: off, bc: off, 'sat-math': off };
export const uniform = (low: number, high: number) => (_: string, random: () => number) => between(random, low, high);
export const PROGRAMS: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
export const SPREAD: [number, number] = [0.25, 0.95];
/** Just under what was measured (ADR 0010 section 3.9). */
const FLOOR: Record<Program, number> = { cy: 0.45, bc: 0.35, 'sat-rw': 0.45, 'sat-math': 0.45 };

export const LEARNERS: { name: string; what: string; index: TrainerIndex; learner: Learner }[] = [
  { name: 'steady, SAT RW only', what: 'only SAT RW on, 120 items a skill; ability 0.45-0.75; 10 minutes a day', index: rw,
    learner: { seed: 1, ability: uniform(0.45, 0.75), learns: 0.01, sets: () => [10], programs: rwOnly } },
  { name: 'strong', what: 'all four on, full content; ability 0.75-0.9; two 5-minute sets a day', index: full,
    learner: { seed: 3, ability: uniform(0.75, 0.9), learns: 0.02, sets: () => [5, 5] } },
  { name: 'struggling', what: 'all four on, full content; ability 0.25-0.45; one 5-minute set a day', index: full,
    learner: { seed: 4, ability: uniform(0.25, 0.45), learns: 0.005, sets: () => [5] } },
  { name: 'irregular', what: 'all four on, SAT RW exam on 2027-03-06; a 20-minute set on one day in five', index: full,
    learner: { seed: 5, ability: uniform(0.45, 0.75), learns: 0.01, sets: (_, random) => random() < 0.2 ? [20] : [],
      programs: { 'sat-rw': { on: true, exam: '2027-03-06' } } } },
  { name: 'weak in 4 of 30', what: 'SAT RW and SAT Math on; 0.25 in four skills, 0.9 in the rest; 10 minutes a day', index: full,
    learner: weakInFour(1, full, 'empty').learner }
];

export async function longRuns() {
  const runs: (ReturnType<typeof measure> & { name: string; skills: number; unasked: number })[] = [];
  for (const { name, index, learner } of LEARNERS) {
    const asked = await practise(learner, index, 200);
    const skills = index.skills.filter(skill => index.pools[skill.id] && learner.programs?.[skill.program]?.on !== false).map(skill => skill.id);
    runs.push({ name, ...measure(asked, index), skills: skills.length, unasked: missing(asked, skills, 42).length });
  }
  return runs;
}

export async function placementRuns() {
  const placed: (Awaited<ReturnType<typeof placement>> & { plain: number })[] = [];
  for (const program of PROGRAMS) {
    const result = await placement(full, program, 500, SPREAD);
    placed.push({ ...result, plain: plainCorrelation(result.groups, 12, 3, 20_000, SPREAD) });
  }
  return placed;
}
export function expectFloors(placed: () => Awaited<ReturnType<typeof placementRuns>>): void {
  it('asks 12 questions', () => {
    for (const { fewest, most } of placed()) expect([fewest, most]).toEqual([12, 12]);
  });
  it.each(PROGRAMS)('ranks the groups of %s no worse than the floor', program => {
    expect(placed().find(result => result.program === program)!.correlation).toBeGreaterThanOrEqual(FLOOR[program]);
  });
}

/** Weak in 4 of 30 at 10 minutes a day. A file for each start, so that they run side by side. */
export function tenMinutes(start: Exclude<Start, 'three'>): void {
  describe(`weak in 4 of 30 skills, 50 learners at 10 minutes a day, from ${start}`, () => {
    let result: Awaited<ReturnType<typeof weakRuns>>;
    beforeAll(async () => { result = await weakRuns(full, start, 50, 10); }, 600_000);
    it.runIf(start !== 'empty')('spends at least 35% of the first week on the four, on average', () => {
      expect(result.mean).toBeGreaterThanOrEqual(0.35);
    });
    it('asks every skill within six weeks', () => {
      expect(result.unasked).toBe(0);
    });
  });
}

/** `mix` of one program alone, 10 minutes a day for 200 days, over three learners: mean shares, the longest run, the times. */
export async function mixed(program: Program) {
  const index = syntheticIndex(skill => skill.program === program ? FULL[program] : null);
  const programs = Object.fromEntries(PROGRAMS.map(other => [other, { on: other === program, exam: null }]));
  let written = 0, longest = 0, twice = 0, weak = 0, due = 0;
  for (let seed = 1; seed <= 3; seed++) {
    const learner = { seed, ability: uniform(0.45, 0.75), learns: 0.01, sets: () => [10], programs };
    const one = mix(await practise(learner, index, 200), index);
    written += one.written / 3;
    longest = Math.max(longest, one.longest);
    twice += one.twice;
    weak += one.weak / 3;
    due += one.due / 3;
  }
  return { written, longest, twice, weak, due };
}

/** Ten-minute sets of SAT RW alone: how often one skill, or three, take up a set. 20 learners, six weeks each. */
export async function crowded(low: number, high: number, learns: number) {
  let thrice = 0, narrow = 0;
  for (let seed = 1; seed <= 20; seed++) {
    const one = crowding(await practise({ seed, ability: uniform(low, high), learns, sets: () => [10], programs: rwOnly }, rw, 42));
    thrice += one.thrice / 20;
    narrow += one.narrow / 20;
  }
  return { thrice, narrow };
}
