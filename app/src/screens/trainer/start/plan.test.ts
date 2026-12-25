import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { DEVICE, LEARNERS, NOW, type LearnerName } from '../../../testing/trainer-learners';
import type { LearnerState, TrainerIndex } from '../../../trainer/types';
import { emptyWords, leadWords, outlook, resumeWords, startWords } from './plan';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const DAY = 86_400_000;

const learner = (name: LearnerName): LearnerState => LEARNERS[name](index);
const button = (state: LearnerState, minutes = 5, bank = index) => startWords(outlook(state, bank, NOW), minutes)?.name;
const lead = (state: LearnerState) => leadWords(outlook(state, index, NOW), NOW);
const ids = (skills: { id: string }[]) => skills.map(({ id }) => id);

describe('what the Start button says', () => {
  it.each<[LearnerName, string]>([
    ['brand-new', 'Start 5 minutes: new skills'],
    ['three-due-two-weak', 'Start 5 minutes: 3 due, 2 weak'],
    ['nothing-due', 'Start 5 minutes: 2 weak'],
    ['one-program', 'Start 5 minutes: 1 due, 1 weak'],
    ['interrupted', 'Start 5 minutes: 3 due, 2 weak'],
    ['open-on-phone', 'Start 5 minutes: 3 due, 2 weak'],
  ])('%s: %s', (name, words) => { expect(button(learner(name))).toBe(words); });

  it('names the length, and counts all that waits even when a set of that length cannot hold it', () => {
    expect(button(learner('three-due-two-weak'), 20)).toBe('Start 20 minutes: 3 due, 2 weak');
    expect(button(learner('three-due-two-weak'), 2)).toBe('Start 2 minutes: 3 due, 2 weak');
  });

  it('offers new skills, then harder questions, when nothing is due or weak', () => {
    const state = learner('nothing-due');
    for (const known of state.skills.values()) if (known.n) known.band = 'solid';
    expect(button(state)).toBe('Start 5 minutes: new skills');
    for (const known of state.skills.values()) { known.n = 6; known.band = 'solid'; }
    expect(button(state)).toBe('Start 5 minutes: harder questions');
  });

  it.each<[LearnerName, string]>([
    ['no-program', 'No program is switched on.'],
    ['all-flagged', 'There are no questions for the programs that are switched on.'],
  ])('has nothing to start for %s, and the page says why', (name, words) => {
    expect(button(learner(name))).toBeUndefined();
    expect(emptyWords(learner(name), index)).toBe(words);
  });

  it('says that no program is on when only programs without a question in this copy are', () => {
    const state = learner('brand-new'), some = { ...index, pools: { 'sat-rw-c-01': index.pools['sat-rw-c-01'] } };
    expect(button(state, 5, some)).toBe('Start 5 minutes: new skills');
    state.prefs.programs['sat-rw'].on = false;
    expect(button(state, 5, some)).toBeUndefined();
    expect(emptyWords(state, some)).toBe('No program is switched on.');
  });
});

describe('due, weak and new', () => {
  it('counts a skill once: one that is due and weak is due', () => {
    const { due, weak } = outlook(learner('three-due-two-weak'), index, NOW);
    expect(ids(due)).toEqual(['sat-rw-c-03', 'cy-3-4', 'bc-u6-ftc-evaluate']);
    expect(ids(weak)).toEqual(['sat-rw-c-01', 'sat-m-a-02']);
  });

  it('is due from the very millisecond, also before the third answer', () => {
    const state = learner('brand-new');
    Object.assign(state.skills.get('cy-1-1')!, { n: 1, step: 0, dueAt: NOW });
    expect(ids(outlook(state, index, NOW).due)).toEqual(['cy-1-1']);
    expect(outlook(state, index, NOW - 1).due).toEqual([]);
    expect(ids(outlook(state, index, NOW - 1).fresh)).toContain('cy-1-1');
  });

  it('takes a skill last answered by a clock far ahead as due, after the others', () => {
    const state = learner('three-due-two-weak');
    Object.assign(state.skills.get('sat-m-a-01')!, { n: 4, band: 'solid', step: 2, dueAt: NOW + 403 * DAY });
    expect(ids(outlook(state, index, NOW).due)[3]).toBe('sat-m-a-01');
  });

  it('leaves out a skill without a question to ask, and a voided question does not count as one', () => {
    const { fresh } = outlook(learner('brand-new'), index, NOW);
    expect(ids(fresh)).toHaveLength(12);
    expect(ids(fresh)).not.toContain('cy-1-3');
    const bank = { ...index, voids: [...index.voids, ...index.pools['sat-rw-c-01'].map(({ id }) => ({ id, revs: [1] }))] };
    expect(ids(outlook(learner('brand-new'), bank, NOW).fresh)).not.toContain('sat-rw-c-01');
  });
});

describe('the sentence above the skills', () => {
  it('explains the first set, says when the next review is, and stays silent when skills are due', () => {
    expect(lead(learner('brand-new'))).toBe('Every skill is new. Your first sets show which ones need work.');
    expect(lead(learner('nothing-due'))).toBe('Nothing is due. The next review is tomorrow.');
    expect(lead(learner('three-due-two-weak'))).toBeNull();
    const state = learner('nothing-due');
    for (const known of state.skills.values()) if (known.dueAt) Object.assign(known, { step: 3, dueAt: NOW + 6 * DAY, band: 'solid' });
    expect(lead(state)).toBe('Nothing is due or weak. The next review is in 6 days.');
  });
});

describe('continuing a set', () => {
  it('says how far the set got', () => {
    const open = learner('interrupted').openSets.get(DEVICE)!;
    expect(resumeWords(open, index).name).toBe('Continue, 4 done');
    expect(resumeWords({ ...open, done: [] }, index).name).toBe('Continue, none done yet');
  });
});
