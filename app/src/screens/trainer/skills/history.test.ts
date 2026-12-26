import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { DEVICE, NOW, PHONE } from '../../../testing/trainer-learners';
import { lineWriter, syntheticLog } from '../../../testing/trainer-log';
import { DAY, foldLearner } from '../../../trainer/model';
import { explain, type Explanation } from '../../../trainer/explain';
import type { AnswerEvent, Line, TrainerIndex } from '../../../trainer/types';
import { summarise } from '../summary/summary';
import { isVoid, readHistory, setOf, type Answered, type History } from './history';
import { arrange, dueWords, hasQuestions, pullingGroup, whyWords } from './model';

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

it('gives a page about one skill, one set or one answer the same as the whole log does', () => {
  const lines = syntheticLog(index, { answers: 3000, days: 200 });
  // A reset of everything names no skill, and counts on the page of each.
  const write = lineWriter(), cut = lines[Math.floor(lines.length / 2)];
  const all = [...lines, write(PHONE, { type: 'reset', t: cut.t, scope: 'all', upto: { [cut.dev]: cut.seq } })];
  const whole = readHistory(all, index);
  expect(whole.answers.some(({ reset }) => reset)).toBe(true);
  for (const { id } of index.skills) {
    const of = ({ skill }: { skill: string }) => skill === id;
    expect(readHistory(all, index, id).answers.filter(of)).toEqual(whole.answers.filter(of));
  }
  for (const [set, plan] of [...whole.sets].slice(-40)) {
    // Whether a question was seen before is not known from one set, and no such page asks it.
    const part = readHistory(all, index, set);
    const plain = (answers: Answered[]) => answers.map(entry => ({ ...entry, first: null }));
    const of = ({ answers }: { answers: Answered[] }) => plain(answers.filter(({ answer }) => answer?.set === set));
    const summary = (history: History) => { const made = summarise(all, index, history, set); return { ...made, answers: plain(made.answers) }; };
    expect([part.sets.get(set), of(part)]).toEqual([plan, of(whole)]);
    expect(summary(part)).toEqual(summary(whole));
  }
  // A second answer in a set is one too when its page alone is read.
  const twice = whole.answers.filter(({ repeated }) => repeated);
  expect(twice.length).toBeGreaterThan(0);
  for (const entry of [...whole.answers.slice(-40), ...twice.slice(-40)])
    expect({ ...readHistory(all, index, setOf(all, entry.id)).answers.find(({ id }) => id === entry.id), first: entry.first }).toEqual(entry);
});

it('says which skills were asked before the day it is read from, and when those asked since were', () => {
  const write = lineWriter(), at = (days: number, given: Given[]) => answered(write, given, { set: String(days).padStart(32, '0'), at: NOW - days * DAY });
  // The latest answer to cy-1-2 is withdrawn, so the one before it stands.
  const bank = { ...index, voids: [{ id: 'cy-1-2-s02', revs: 'all' as const, reason: '' }] };
  const lines = [...at(90, [['cy-1-1-s01', 'cy-1-1', true], ['cy-1-2-s01', 'cy-1-2', true]]), ...at(80, [['cy-3-4-s01', 'cy-3-4', true]]), ...at(70, [['cy-1-2-s02', 'cy-1-2', true]]), ...at(5, [['cy-1-2-s03', 'cy-1-2', true], ['x-fxtrainer-020', 'bc-u3-chain', true]])];
  const { before, older } = readHistory(lines, bank, '', NOW - 56 * DAY);
  expect([...before]).toEqual([['cy-1-2', NOW - 90 * DAY + 60_000]]);
  expect([...older].sort()).toEqual(['cy-1-1', 'cy-1-2', 'cy-3-4']);
});

it('takes a question as withdrawn when any of its rows says so', () => {
  const bank = { ...index, voids: [{ id: 'x', revs: [1], reason: '' }, { id: 'x', revs: [3], reason: '' }] };
  expect([1, 2, 3].map(rev => isVoid(bank, 'x', rev))).toEqual([true, false, true]);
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

  it('tells a due miss from a break that is over', () => {
    const due = (step: number, intervalDays: number) => whyWords({ n: 4, misses: 1, band: 'building', step, intervalDays, dueAt: NOW - 1, due: 'schedule' } as Explanation, NOW)[1];
    expect(due(0, 0)).toBe('It is due now because the last answer was wrong.');
    expect(due(1, 1)).toBe('It is due now because its break of 1 day is over.');
    expect(due(2, 3)).toBe('It is due now because its break of 3 days is over.');
  });

  it('names the day of the next review', () => {
    const known = state.skills.get('bc-u3-chain')!, noon = new Date(2026, 11, 25, 12).getTime();
    expect([0, 1, 2].map(days => dueWords({ ...known, step: 6, dueAt: noon + 3_600_000 + days * DAY }, noon))).toEqual(['Today', 'Tomorrow', 'In 2 days']);
  });

  it('names the group only when its other answers explain what the right and wrong do not add up to', () => {
    const write = lineWriter(), own = (['x-own-001', 'x-own-002', 'x-own-003'] as const).map((item): Given => [item, 'bc-u3-chain', item === 'x-own-001']);
    const [other] = index.skills.filter(({ id, group }) => id !== 'bc-u3-chain' && group === index.skills.find(skill => skill.id === 'bc-u3-chain')!.group);
    const words = (given: Given[]) => {
      const learner = foldLearner(answered(write, given), index), why = explain(learner, 'bc-u3-chain', NOW);
      return whyWords(why, NOW, pullingGroup(index, learner, why))[0];
    };
    // One of three right. The rest of the group is strong and lifts it, or is as weak.
    expect(words([...own, ...[4, 5, 6, 7, 8, 9].map((k): Given => [`x-own-${100 + k}`, other.id, true])])).toMatch(/^Based on 3 answers: 1 right and 2 wrong, .* and other answers in Unit 3 counting a little\.$/);
    expect(words([...own, ...[4, 5, 6, 7, 8, 9].map((k): Given => [`x-own-${100 + k}`, other.id, false])])).not.toContain('Unit 3');
    // The latest are right, which lifts it by itself.
    expect(words([1, 2, 3, 4, 5, 6].map((k): Given => [`x-own-20${k}`, 'bc-u3-chain', k > 4]))).not.toContain('Unit 3');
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

  it('says nothing of a move within a band that goes against every answer the set gave the skill', () => {
    const others = index.skills.filter(({ id, group }) => id !== 'bc-u3-chain' && group === index.skills.find(skill => skill.id === 'bc-u3-chain')!.group).slice(0, 3);
    for (const ok of [true, false]) {
      const write = lineWriter(), past = { set: 'b'.repeat(32), at: NOW - 2 * DAY };
      const before = answered(write, Array.from({ length: 12 }, (_, k): Given => [`x-own-${100 + k}`, 'bc-u3-chain', ok]), past);
      const set = answered(write, [['x-own-020', 'bc-u3-chain', ok], ...others.flatMap(({ id }, k): Given[] => [[`x-own-03${k}`, id, !ok], [`x-own-04${k}`, id, !ok]])]);
      const strength = (lines: Line[]) => foldLearner(lines, index).skills.get('bc-u3-chain')!;
      const was = strength(before), now = strength([...before, ...set]);
      expect([now.band, now.strength > was.strength]).toEqual([was.band, !ok]);
      expect(run([...before, ...set]).moves.filter(({ skill }) => skill === 'bc-u3-chain')).toEqual([]);
      // With an answer of that direction among them, it is told.
      const mixed = [...set, ...answered(write, [['x-own-050', 'bc-u3-chain', !ok]])];
      expect(run([...before, ...mixed]).moves.filter(({ skill }) => skill === 'bc-u3-chain')).toHaveLength(1);
    }
  });

  it('shows the band the set led to, not one that later answers did', () => {
    const write = lineWriter();
    const set = answered(write, [['x-own-001', 'cy-3-4', true], ['x-own-002', 'cy-3-4', true], ['x-own-003', 'cy-3-4', true]]);
    const later = answered(write, Array.from({ length: 6 }, (_, k): Given => [`x-own-01${k}`, 'cy-3-4', false]), { set: 'c'.repeat(32), at: NOW });
    const { moves } = run(set);
    expect(foldLearner([...set, ...later], index).skills.get('cy-3-4')!.band).not.toBe(moves[0].band);
    expect(run([...set, ...later]).moves).toEqual(moves);
  });

  it('is empty for a set without answers', () => {
    expect(run([])).toEqual({ answers: [], moves: [], stillNew: false });
  });
});
