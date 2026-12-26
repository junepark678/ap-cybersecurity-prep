// Sets of several chosen skills (ADR 0010 section 3.9, C47): the questions change between them.
import { beforeAll, describe, expect, it } from 'vitest';
import { lineWriter, syntheticLog } from '../testing/trainer-log';
import { fakeLearner } from './fakes';
import { fnv1a } from './hash';
import { DAY, foldLearner } from './model';
import { findItem, nextPick } from './picker';
import { FULL, syntheticIndex } from './simulate/content';
import { chance, prng } from './simulate/learner';
import type { DoneAnswer, Line, Program, SkillState, TrainerIndex } from './types';

const NOW = Date.UTC(2026, 11, 25, 9), DEVICE = '00000000000000d1';
const full = syntheticIndex();
const setIn = (random: () => number) => Array.from({ length: 32 }, () => Math.floor(random() * 16).toString(16)).join('');

interface Sitting { skills: string[]; log?: readonly Line[]; index?: TrainerIndex; seed?: number; perSet?: number; ability?: (skill: string) => number }
/** The skills of twenty questions in a row, in sets of `perSet`, each answer in the log before the next question is chosen. */
function sit({ skills, log = [], index = full, seed = 1, perSet = 4, ability = () => 0.6 }: Sitting): string[] {
  const random = prng(seed), write = lineWriter(10_000_000), lines = [...log], asked: string[] = [];
  let set = '', done: DoneAnswer[] = [];
  for (let n = 0; n < 20; n++) {
    if (n % perSet === 0) { set = setIn(random); done = []; }
    const t = NOW + n * 60_000;
    const pick = nextPick(foldLearner(lines, index), index, { set, mode: 'quick', minutes: 5, program: null, skills }, done, t);
    if (!pick) break;
    const { item, rev, skill, why } = pick, { d } = findItem(index, skill, item)!, ok = random() < chance(ability(skill), d);
    lines.push(write(DEVICE, { type: 'answer', t: t + 30_000, set, n: done.length + 1, item, rev, skill, d, kind: 'choice', given: 'a', ok, ms: 30_000, why }));
    done.push({ item, skill, d, ok, why });
    asked.push(skill);
  }
  return asked;
}
const timesOf = (asked: string[], skill: string) => asked.filter(one => one === skill).length;
/** The longest run of one skill. */
const longest = (asked: string[]) => Math.max(...asked.map((skill, i) => asked.slice(i).findIndex(one => one !== skill)).map((run, i) => run < 0 ? asked.length - i : run));
/** `count` skills, from each of the programs in turn. */
function some(programs: Program[], count: number, random: () => number): string[] {
  const lists = programs.map(program => full.skills.filter(skill => skill.program === program).map(({ id }) => id));
  return Array.from({ length: count }, (_, i) => { const list = lists[i % lists.length]; return list.splice(Math.floor(random() * list.length), 1)[0]; });
}

describe('twenty questions of several chosen skills', () => {
  let long: Line[];
  beforeAll(() => { long = syntheticLog(full, { answers: 2000, days: 200, now: NOW - 3_600_000 }); });

  describe.each<[string, Program[]]>([['one program', ['sat-rw']], ['two programs', ['sat-rw', 'bc']]])('of %s', (_, programs) => {
    it.each([2, 3, 5, 10])('are of those %i alone, change between them, and leave none out', count => {
      for (const log of [[], long]) for (const perSet of [4, 20]) for (let seed = 1; seed <= 4; seed++) {
        const random = prng(seed), skills = some(programs, count, random);
        const able = new Map(skills.map(skill => [skill, 0.25 + 0.65 * random()]));
        const asked = sit({ skills, log, seed, perSet, ability: skill => able.get(skill)! });
        const told = `${log.length ? 'long' : 'empty'} log, sets of ${perSet}, seed ${seed}: ${asked.join(' ')}`;
        expect(asked, told).toHaveLength(20);
        expect(new Set(asked), told).toEqual(new Set(skills));
        // A retry may follow a question on the same skill when there are only two.
        expect(longest(asked), told).toBeLessThanOrEqual(count === 2 ? 2 : 1);
      }
    });
  });

  it('go on with one skill only when the others have nothing left to ask', () => {
    const [A, B] = ['sat-rw-i-01', 'sat-rw-i-02'];
    const index = syntheticIndex(({ id }) => id === A ? { hand: 2, templates: 0, levels: [] } : id === B ? FULL['sat-rw'] : null);
    const asked = sit({ skills: [A, B], index, perSet: 20 });
    expect(asked).toHaveLength(20);
    expect(timesOf(asked, A)).toBe(2);
    expect(longest(asked.slice(0, 4))).toBe(1);
  });

  it('come more often from a weak skill than from a solid one', () => {
    const skills = full.skills.filter(({ program }) => program === 'sat-rw').map(({ id }) => id);
    let weak = 0, solid = 0;
    for (let seed = 1; seed <= 10; seed++) {
      const asked = sit({ skills, log: long, seed, ability: skill => skill === skills[0] ? 0.1 : 0.95 });
      weak += timesOf(asked, skills[0]);
      solid += timesOf(asked, skills[1]);
    }
    expect(weak).toBeGreaterThan(solid * 1.2);
  });
});

describe('one question of several chosen skills', () => {
  const [A, B, C, D] = ['sat-rw-i-01', 'sat-rw-i-02', 'sat-rw-i-03', 'bc-u1-continuity'];
  const solid = (daysAgo: number): Partial<SkillState> => ({ n: 5, band: 'solid', strength: 0.9, step: 4, dueAt: NOW + 9 * DAY, lastT: NOW - daysAgo * DAY });
  const weak = (daysAgo: number): Partial<SkillState> => ({ ...solid(daysAgo), band: 'shaky', strength: 0.3 });
  /** A set id whose rhythm starts at `slot`. */
  const setAt = (slot: number) => Array.from({ length: 200 }, (_, i) => i.toString(16).padStart(32, '0')).find(set => fnv1a(set) % 10 === slot)!;
  const first = (known: Record<string, Partial<SkillState>>, slot: number) => {
    const state = fakeLearner(full, known);
    state.recent = Array<Program>(50).fill('bc');
    return nextPick(state, full, { set: setAt(slot), mode: 'quick', minutes: 5, program: null, skills: Object.keys(known) }, [], NOW);
  };

  it('goes by the rhythm in one slot and to the one that waited longest in the next', () => {
    const known = { [A]: solid(9), [B]: weak(5), [C]: solid(2), [D]: solid(1) };
    expect([0, 1, 2, 3].map(slot => first(known, slot)!.skill)).toEqual([B, A, B, A]);
    expect(first({ ...known, [C]: {} }, 1)).toMatchObject({ skill: C, why: 'chosen' });
  });

  it('goes by the shares of the programs when all the skills of two programs are chosen', () => {
    const of = (program: Program) => full.skills.filter(skill => skill.program === program).map(({ id }) => id);
    const ask = (skills: string[], slot: number) => {
      const state = fakeLearner(full);
      state.recent = Array<Program>(50).fill('bc');
      return nextPick(state, full, { set: setAt(slot), mode: 'quick', minutes: 5, program: null, skills }, [], NOW)!;
    };
    // Calculus BC gave all of the last 50 answers, so Reading and Writing is far below its share.
    for (let slot = 0; slot < 10; slot++) expect(ask([...of('sat-rw'), ...of('bc')], slot).skill, `slot ${slot}`).toMatch(/^sat-rw/);
    expect(ask([...of('sat-rw'), ...of('bc')], 0).why).not.toBe('chosen');
    // One skill fewer is a list again: one pool, in which the 73 of Calculus BC come as often as their number says.
    const list = [...of('sat-rw'), ...of('bc').slice(1)];
    expect(Array.from({ length: 10 }, (_, slot) => ask(list, slot)).every(pick => pick.why === 'chosen')).toBe(true);
  });

  it('keeps two of the five slots of the rhythm for a due skill, and none for a new one, which waits for a slot between', () => {
    const known: Record<string, Partial<SkillState>> = { [A]: weak(5), [B]: { ...solid(6), dueAt: NOW - DAY }, [C]: { n: 1, dueAt: NOW + DAY, lastT: NOW - 7 * DAY, step: 1 }, [D]: solid(1), 'bc-u1-ivt': solid(2) };
    expect(Array.from({ length: 10 }, (_, slot) => first(known, slot)!.skill)).toEqual([A, C, A, C, B, C, B, C, A, C]);
  });

  it('is not of the two that were asked last, by the log, whatever their strength or their program’s share', () => {
    const known = { [A]: weak(0.1), [B]: weak(0.2), [C]: solid(3), [D]: solid(4) };
    for (let slot = 0; slot < 10; slot++) expect([C, D], `slot ${slot}`).toContain(first(known, slot)!.skill);
    expect(first(known, 1)!.skill).toBe(D);
  });
});
