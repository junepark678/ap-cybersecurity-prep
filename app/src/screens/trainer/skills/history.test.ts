import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { DEVICE, NOW, PHONE } from '../../../testing/trainer-learners';
import { lineWriter, syntheticLog } from '../../../testing/trainer-log';
import { DAY, foldLearner } from '../../../trainer/model';
import { explain } from '../../../trainer/explain';
import type { AnswerEvent, Line, TrainerIndex } from '../../../trainer/types';
import { summarise } from '../summary/summary';
import { readHistory } from './history';
import { arrange, dueWords, hasQuestions, whyWords } from './model';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;

const SET = 'a'.repeat(32);
type Given = [item: string, skill: string, ok: boolean, rev?: number];
/** Answers of one set, a minute apart. */
function answered(write: ReturnType<typeof lineWriter>, given: Given[], { set = SET, at = NOW - 3_600_000, dev = DEVICE } = {}): Line[] {
  return given.map(([item, skill, ok, rev = 1], k) => write(dev, { type: 'answer', t: at + k * 60_000, set, n: k + 1, item, rev, skill, d: 'm', kind: 'choice', given: 'a', ok, ms: 30_000, why: 'weak' } as Omit<AnswerEvent, 'v' | 'id' | 'dev' | 'seq'>));
}

describe('the answers behind a strength', () => {
  it.each([535, 1, 2])('are as many, right and wrong, as the model counts for every skill (seed %i)', seed => {
    const lines = syntheticLog(index, { answers: 5000, days: 365, seed });
    const state = foldLearner(lines, index), { answers } = readHistory(lines, index);
    expect(answers.filter(({ repeated }) => repeated).length).toBeGreaterThan(0);
    for (const { id } of index.skills) {
      const counted = answers.filter(answer => answer.skill === id && answer.counts);
      const { n, misses } = state.skills.get(id)!;
      expect([id, counted.length, counted.filter(({ ok }) => !ok).length]).toEqual([id, n, misses]);
    }
  });

  it('leave out a withdrawn question, a second answer in a set and what a reset covers, as the model does', () => {
    const write = lineWriter();
    const early = answered(write, [['x-fxtrainer-020', 'bc-u3-chain', false], ['x-fxtrainer-022', 'bc-u3-chain', false]], { set: 'b'.repeat(32), at: NOW - 3 * DAY });
    const reset = write(DEVICE, { type: 'reset', t: NOW - 2 * DAY, scope: 'bc-u3-chain', upto: { [DEVICE]: 1 } });
    const late = answered(write, [['x-fxtrainer-020', 'bc-u3-chain', true], ['x-fxtrainer-020', 'bc-u3-chain', false], ['x-fxtrainer-092', 'bc-u3-chain', false]]);
    const lines = [...early, reset, ...late];
    const { answers } = readHistory(lines, index);
    expect(answers.map(({ counts }) => counts)).toEqual([false, true, true, false, false]);
    expect(answers[4]).toMatchObject({ voided: true });
    expect(foldLearner(lines, index).skills.get('bc-u3-chain')).toMatchObject({ n: 2, misses: 1 });
  });
});

describe('the list', () => {
  const lines = syntheticLog(index, { answers: 5000, days: 365 }), state = foldLearner(lines, index);

  it('has every skill once, weakest first, and New after those with a strength', () => {
    const groups = arrange(index, state);
    expect(groups.flatMap(({ skills }) => skills.map(({ id }) => id)).sort()).toEqual(index.skills.map(({ id }) => id).sort());
    for (const { skills } of groups) {
      const bands = skills.map(({ id }) => state.skills.get(id)!);
      const known = bands.filter(({ band }) => band !== 'new').map(({ strength }) => strength);
      expect(known).toEqual([...known].sort((a, b) => a - b));
      expect(bands.slice(known.length).every(({ band }) => band === 'new')).toBe(true);
    }
  });

  it('says what explain() says', () => {
    for (const { id } of index.skills) {
      const why = explain(state, id, NOW), words = whyWords(why, NOW).join(' ');
      if (!why.n) expect(words).toBe('You have not answered a question on this skill yet.');
      else if (why.band === 'new') expect(words).toMatch(`It has ${why.n} answer`);
      else expect(words).toMatch(`Based on ${why.n} answers: ${why.n - why.misses} right and ${why.misses} wrong`);
      expect(words.includes('due now')).toBe(!!why.due);
      expect(dueWords(state.skills.get(id)!, NOW) === 'Due').toBe(!!why.due);
    }
  });

  it('knows a skill without questions', () => {
    expect(hasQuestions(index, state, 'bc-u3-chain')).toBe(true);
    expect(hasQuestions(index, state, 'no-such-skill')).toBe(false);
  });
});

describe('the end of a set', () => {
  const run = (lines: Line[], set = SET) => summarise(lines, index, readHistory(lines, index), set);

  it('gives each skill a direction only when it had a strength before', () => {
    const write = lineWriter();
    const before = answered(write, [['x-fxtrainer-020', 'bc-u3-chain', true], ['x-fxtrainer-022', 'bc-u3-chain', true], ['x-fxtrainer-021', 'bc-u3-chain', true], ['x-fxtrainer-014', 'cy-3-4', false], ['x-fxtrainer-017', 'cy-3-4', false]], { set: 'b'.repeat(32), at: NOW - 2 * DAY });
    const set = answered(write, [['x-fxtrainer-020', 'bc-u3-chain', false], ['x-fxtrainer-014', 'cy-3-4', true], ['x-fxtrainer-046', 'sat-m-a-01', true]]);
    const { moves, stillNew, answers } = run([...before, ...set]);
    expect(answers.map(({ ok }) => ok)).toEqual([false, true, true]);
    expect(moves.map(({ skill, up }) => [skill, up])).toEqual(expect.arrayContaining([['bc-u3-chain', false], ['cy-3-4', null]]));
    expect(moves).toHaveLength(2);
    expect(stillNew).toBe(true);
    // Later answers, on this device or another, do not change what the set did.
    const later = answered(write, [['x-fxtrainer-022', 'bc-u3-chain', true]], { set: 'c'.repeat(32), at: NOW, dev: PHONE });
    expect(run([...before, ...set, ...later]).moves).toEqual(moves);
  });

  it('is empty for a set without answers', () => {
    expect(run([])).toEqual({ answers: [], moves: [], stillNew: false });
  });
});
