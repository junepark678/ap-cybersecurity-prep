// @vitest-environment jsdom
// The numbers of the phone's Progress against the page that the desktop draws for the same record (#709): the page is
// drawn here, and read.
import { readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { afterAll, beforeAll, describe, expect, it } from 'vitest';
import { FEW, isoDay, midnight, numbersOf, ProgressPage, shiftDay, wholeList, type History } from '../../screens/trainer';
import { NOW } from '../../testing/trainer-learners';
import { numbersText } from '../../text/trainer-progress';
import { syntheticLog } from '../../testing/trainer-log';
import { foldLearner } from '../../trainer/model';
import type { Line, Program, TrainerIndex, TrainerPack } from '../../trainer/types';
import type { ProgressPart, ProgressView } from './contract';
import { programsInUse, type Learner } from './parts';
import { plainWords } from './plain';
import { createProgress, progressPart, recentHistory } from './progress';

const DAY = 86_400_000;
const compiled = resolve(import.meta.dirname, '../../../e2e/fixtures/trainer/compiled');
const registry: Record<string, unknown> = {};
for (const file of ['index.js', ...readdirSync(resolve(compiled, 'packs')).map(name => `packs/${name}`)]) runInNewContext(readFileSync(resolve(compiled, file), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;
const pack = async (skill: string) => registry[`trainer/pack/${skill}`] as TrainerPack;
const items = index.packs.flatMap(({ id }) => (registry[`trainer/pack/${id}`] as TrainerPack).items);

const zone = process.env.TZ;
beforeAll(() => { process.env.TZ = 'UTC'; Element.prototype.scrollTo = () => {}; });
afterAll(() => { if (zone === undefined) delete process.env.TZ; else process.env.TZ = zone; });

const learnerOf = (lines: Line[], now = NOW): Learner => ({ index, state: foldLearner(lines, index), lines, now });
/** The same answers, each of them taking longer. */
const slower = (lines: Line[]): Line[] => lines.map(line => line.type === 'answer' ? { ...line, raw: line.raw.replace(/"ms":(\d+)/, (_, ms: string) => `"ms":${Math.round(Number(ms) * 1.8)}`) } : line);
/** Learners of nobody: a new one, a few answers, some weeks, a long time, and one who gets better. */
const LEARNERS: [string, Learner][] = [
  ['nothing', learnerOf([])],
  ['seven answers', learnerOf(syntheticLog(index, { answers: 7, days: 1, items }))],
  ['two weeks', learnerOf(syntheticLog(index, { answers: 90, days: 14, items, seed: 4 }))],
  ['eight weeks', learnerOf(syntheticLog(index, { answers: 500, days: 60, items, seed: 5 }))],
  ['invented questions', learnerOf(syntheticLog(index, { answers: 700, days: 55, seed: 6 }))],
  ['slow answers', learnerOf(slower(syntheticLog(index, { answers: 700, days: 56, items, seed: 9 })))],
  ['getting better', learnerOf(syntheticLog(index, { answers: 900, days: 56, seed: 7, drift: 0.08 }))],
  ['long ago', learnerOf(syntheticLog(index, { answers: 60, days: 20, items, seed: 8, now: NOW - 100 * DAY }))],
];

/** The part once the mistakes are found. */
async function partOf(learner: Learner): Promise<ProgressPart> {
  return new Promise(done => {
    const progress = createProgress(pack, () => {
      const part = progress.part(learner);
      if (part.views.every(({ mistakes }) => mistakes)) done(part);
    });
    progress.part(learner);
  });
}

const read = (root: ParentNode, selector: string): string[] => [...root.querySelectorAll(selector)].map(({ textContent }) => textContent!.replace(/\s+/g, ' ').trim());
const numbersIn = (words: string): number[] => (words.match(/\d+/g) ?? []).map(Number);

/** The desktop's page, with its mistakes found. */
async function page({ index: bank, state, now }: Learner, history: History, program: Program | null): Promise<HTMLElement> {
  const element = document.createElement('div');
  const nothing = () => {};
  await act(async () => {
    render(h(ProgressPage, {
      state, index: bank, history, now, program, pack, left: wholeList().numbers,
      onProgram: nothing, onLeave: nothing, onSkill: nothing, onPractise: nothing, onStart: nothing, onSettings: nothing,
    }), element);
  });
  // The mistakes come a moment after the rest.
  for (let tries = 0; tries < 50 && element.querySelector('.Numbers__mistakes [role=status]'); tries += 1) await act(() => new Promise<void>(settled => { setTimeout(settled, 10); }));
  return element;
}

function sameNumbers(view: ProgressView, element: HTMLElement) {
  // What is weak: names, strengths and counts.
  expect((view.weakest ?? []).map(({ title, right, answers }) => `${title} ${right} ${answers}`))
    .toEqual([...element.querySelectorAll('.Numbers__weak li')].map(row => `${read(row, '.NumberRow__title')[0]} ${numbersIn(read(row, '.NumberRow__words span')[0]).join(' ')}`));
  // Better or not.
  const verdict = read(element, '.Numbers__better h2')[0], told = { more: numbersText.more, fewer: numbersText.fewer, same: numbersText.same };
  if (view.change) {
    expect(verdict).toBe(told[view.change.verdict]);
    // The share of now and of before, beside the dot and the ring that stand for them.
    expect(read(element, '.Numbers__better > p b').flatMap(numbersIn)).toEqual([view.change.now, view.change.before]);
  } else expect(Object.values(told)).not.toContain(verdict);
  // The time. A program without an answer has no line on the desktop, and a count of none here. The phone has its own
  // order of programs, so each is known by the time its exam gives.
  const times = [...element.querySelectorAll('.Time')].map(row => ({ now: numbersIn(read(row, '.Time__name b')[0] ?? ''), about: numbersIn(read(row, '.Quiet')[0]) }))
    .sort((a, b) => a.about[0] - b.about[0]);
  const answered = view.pace.filter(({ seconds, before, answers }) => seconds !== null || before !== null || answers).sort((a, b) => a.exam - b.exam);
  expect(answered.length).toBeLessThanOrEqual(times.length);
  for (const [at, { seconds, before, exam }] of (answered.length === times.length ? answered : []).entries())
    expect(times[at]).toEqual({ now: seconds === null ? [] : [seconds], about: before === null ? [exam] : [exam, before] });
  // What takes too long. The desktop names three over all programs, the phone three under each.
  const slow = [...element.querySelectorAll('.Numbers__time .TrainerList li')].map(row => `${read(row, '.NumberRow__title')[0]} ${numbersIn(read(row, '.NumberRow__words')[0]).join(' ')}`);
  const mine = view.pace.flatMap(({ slow: skills, exam }) => skills.map(({ title, seconds }) => `${title} ${seconds} ${exam}`));
  if (view.program) expect(mine).toEqual(slow); else expect(mine).toEqual(expect.arrayContaining(slow));
  // The mistakes.
  const mistakes = [...element.querySelectorAll('.Mistakes li')].map(row => numbersIn(read(row, '.Quiet')[0]).slice(0, 2));
  expect(view.mistakes!.map(({ times: made, chances }) => [made, chances])).toEqual(mistakes);
  if (view.mistakes!.length) expect(plainWords(view.mistakes![0].words).slice(0, 8)).toBe(read(element, '.Mistakes li')[0].slice(0, 8));
}

describe('Progress shows the numbers of the desktop', () => {
  it.each(LEARNERS)('to a learner of %s', async (_, learner) => {
    const history = recentHistory(learner), part = await partOf(learner);
    expect(part.views.map(({ program }) => program)).toEqual([null, ...programsInUse(learner)]);
    for (const view of part.views) {
      const element = await page(learner, history, view.program);
      sameNumbers(view, element);
      // The desktop lists four weeks, latest first, up to the first one that has something.
      const rows = [...element.querySelectorAll('.ActivityTable tbody tr')].filter(row => row.querySelector('td')).map(row => [...row.querySelectorAll('td')].map(({ textContent }) => Number(textContent || 0)));
      expect([...part.days].reverse().slice(0, rows.length).map(({ questions, minutes }) => [questions, minutes])).toEqual(rows);
    }
  });

  it('has something of everything to compare', async () => {
    const parts = await Promise.all(LEARNERS.map(([, learner]) => partOf(learner))), views = parts.flatMap(part => part.views);
    expect(new Set(views.map(({ change }) => change?.verdict))).toEqual(new Set([undefined, 'same', 'more']));
    expect(views.some(({ weakest }) => weakest === null) && views.some(({ weakest }) => weakest?.length)).toBe(true);
    expect(views.some(({ mistakes }) => mistakes!.length)).toBe(true);
    expect(views.some(({ pace }) => pace.some(({ slow, before }) => slow.length && before !== null))).toBe(true);
    expect(views.some(({ pace }) => pace.some(({ seconds, answers }) => seconds === null && answers > 0))).toBe(true);
  });
});

describe('the weeks', () => {
  // On a Sunday the eight calendar weeks are the 56 days that the desktop counts.
  const sunday = Date.UTC(2026, 11, 27, 21);
  it.each([1, 2, 3, 4, 5])('hold together what the desktop counts in both periods, seed %i', seed => {
    const learner = learnerOf(syntheticLog(index, { answers: 400, days: 80, seed, now: sunday }), sunday), history = recentHistory(learner);
    for (const { program, weeks } of progressPart(learner, history, () => null).views) {
      const numbers = numbersOf(history, index, skill => program ? index.skills.find(({ id }) => id === skill)?.program === program : true, midnight(sunday))!;
      const sum = (from: number, to: number) => weeks.slice(from, to).reduce((all, { right, answers }) => ({ right: all.right + right, total: all.total + answers }), { right: 0, total: 0 });
      expect({ before: sum(0, 4), now: sum(4, 8) }).toEqual(numbers.total);
    }
  });

  it('begin on a Monday, and give a share from five answers on', () => {
    for (const [, learner] of LEARNERS) for (const { weeks } of progressPart(learner, recentHistory(learner), () => null).views) {
      expect(weeks.map(({ from }) => new Date(`${from}T00:00Z`).getUTCDay())).toEqual(Array(8).fill(1));
      for (const { right, answers, percent } of weeks) expect(percent).toBe(answers < FEW ? null : Math.round(100 * right / answers));
    }
  });

  it.each(['America/New_York', 'Asia/Seoul'])('and the days follow the calendar of %s over the change of the clock', name => {
    process.env.TZ = name;
    const learner = learnerOf(syntheticLog(index, { answers: 100, days: 50, now: Date.UTC(2026, 10, 25, 4) }), Date.UTC(2026, 10, 25, 4));
    const { days, views: [{ weeks }] } = progressPart(learner, recentHistory(learner), () => null);
    process.env.TZ = 'UTC';
    expect(days[0].day).toBe(weeks[0].from);
    days.forEach(({ day }, at) => expect(Date.parse(day)).toBe(Date.parse(days[0].day) + at * DAY));
    expect(isoDay(shiftDay(Date.parse(days[0].day), days.length - 1))).toBe(days[days.length - 1].day);
  });
});

describe('the mistakes', () => {
  const [, long] = LEARNERS[3];
  it('are looked for once, and stay while new answers are looked through', async () => {
    let asked = 0, told = 0;
    const progress = createProgress(skill => { asked += 1; return pack(skill); }, () => { told += 1; });
    expect(progress.part(long).views[0].mistakes).toBeNull();
    await expect.poll(() => told).toBe(2);
    const { mistakes } = progress.part(long).views[0], before = asked;
    expect(mistakes!.length).toBeGreaterThan(0);
    progress.part(long);
    expect(asked).toBe(before);
    // The log has grown: the state is another.
    expect(progress.part({ ...long, state: { ...long.state } }).views[0].mistakes).toEqual(mistakes);
    await expect.poll(() => told).toBe(4);
  });

  it('say that some may be missing, and are looked for again when the page is opened', async () => {
    let broken = true, told = 0;
    const progress = createProgress(skill => broken ? Promise.reject(new Error('gone')) : pack(skill), () => { told += 1; progress.part(long); });
    progress.part(long);
    await expect.poll(() => told).toBe(2);
    expect(progress.part(long).views[0]).toMatchObject({ mistakes: [], incomplete: true });
    broken = false;
    progress.arrive();
    progress.part(long);
    await expect.poll(() => progress.part(long).views[0].incomplete).toBe(false);
    expect(progress.part(long).views[0].mistakes!.length).toBeGreaterThan(0);
  });
});
