import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { runInNewContext } from 'node:vm';
import { describe, expect, it } from 'vitest';
import { fakePrivateStore } from '../../../trainer/fakes';
import { openEventLog } from '../../../trainer/log';
import { foldLearner } from '../../../trainer/model';
import { nextPick, programsWithQuestions } from '../../../trainer/picker';
import { latestPrefs, prefsChange } from '../../../trainer/prefs';
import type { DeviceLog, NewEvent, Prefs, Program, SetPlan, TrainerIndex } from '../../../trainer/types';
import { readHistory } from '../skills/history';
import { lastPlacement, placementLength, unitsOf } from '../welcome/placement';
import { isNew } from '../welcome/Welcome';
import { resetEvent, standing, total } from './reset';

const registry: Record<string, unknown> = {};
runInNewContext(readFileSync(resolve(import.meta.dirname, '../../../../e2e/fixtures/trainer/compiled/index.js'), 'utf8'), { self: { APCY_DATA: registry } });
const index = registry['trainer/index'] as TrainerIndex;

let now = Date.UTC(2026, 11, 25, 9);
const device = (n: number): Promise<DeviceLog> => openEventLog(fakePrivateStore(), () => now += 1000, bytes => [...crypto.getRandomValues(new Uint8Array(bytes))].map((byte, k) => (k ? byte : n).toString(16).padStart(2, '0')).join(''),
  async () => ({ name: `Device ${n}`, platform: 'web', app: '0', tz: 'UTC' }));
/** What sync does between two devices, in both directions. */
async function sync(a: DeviceLog, b: DeviceLog) { await a.importLines(b.stored()); await b.importLines(a.stored()); }
const SET = 'c'.repeat(32);
const plan = (program: Program): SetPlan => ({ set: SET, mode: 'placement', minutes: 5, program, skills: [] });
const answer = (n: number, item: string, skill: string, ok: boolean, set = SET): NewEvent => ({ type: 'answer', set, n, item, rev: 1, skill, d: 'm', kind: 'choice', given: 'a', ok, ms: 20_000, why: 'placement' });
const change = (log: DeviceLog, next: Partial<Prefs>) => { const prefs = latestPrefs(log.lines()); return log.append(prefsChange(prefs, { ...prefs, ...next })!); };

describe('goals', () => {
  it('are the ones of the latest change, on whichever device it was made', async () => {
    const phone = await device(1), desk = await device(2);
    await change(phone, { stars: ['sat-rw-c-01'] });
    await sync(phone, desk);
    await change(desk, { minutes: 20 });
    await sync(phone, desk);
    for (const log of [phone, desk]) expect(latestPrefs(log.lines())).toMatchObject({ stars: ['sat-rw-c-01'], minutes: 20 });
  });

  it('keep both of two changes that neither device had seen, and the later one of the same goal', async () => {
    const phone = await device(1), desk = await device(2);
    await change(phone, { stars: ['sat-rw-c-01'] });
    await change(phone, { minutes: 10 });
    await change(desk, { minutes: 20 });
    await sync(phone, desk);
    for (const log of [phone, desk]) expect(latestPrefs(log.lines())).toMatchObject({ stars: ['sat-rw-c-01'], minutes: 20 });
  });
});

describe('a reset', () => {
  const [one, two] = index.skills.filter(({ program }) => program === 'sat-rw');
  async function answered() {
    const phone = await device(1), desk = await device(2);
    await phone.append(answer(1, 'x-one-001', one.id, false));
    await phone.append(answer(2, 'x-two-001', two.id, true));
    await desk.append({ type: 'evidence', id: 'd'.repeat(32), attempt: 'mock', form: 'fx-mini', question: 'q01', skill: one.id, d: 'm', ok: true, taken: null });
    await sync(phone, desk);
    return { phone, desk };
  }
  const counts = (log: DeviceLog) => total(standing(readHistory(log.lines(), index)).values());

  it('of one skill stops what every device had of it, there too, and deletes nothing', async () => {
    const { phone, desk } = await answered();
    expect(standing(readHistory(phone.lines(), index)).get(one.id)).toEqual({ answers: 1, mocks: 1 });
    const held = phone.stored().map(({ raw }) => raw);
    await phone.append(resetEvent(one.id, phone.stored()));
    await sync(phone, desk);
    for (const log of [phone, desk]) {
      expect(counts(log)).toEqual({ answers: 1, mocks: 0 });
      const { skills } = foldLearner(log.lines(), index);
      expect([skills.get(one.id)!.n, skills.get(two.id)!.n]).toEqual([0, 1]);
      expect(log.stored().map(({ raw }) => raw)).toEqual(expect.arrayContaining(held));
    }
  });

  it('of everything counts nothing before it and everything after it', async () => {
    const { phone } = await answered();
    await phone.append(resetEvent('all', phone.stored()));
    expect(counts(phone)).toEqual({ answers: 0, mocks: 0 });
    expect([...foldLearner(phone.lines(), index).skills.values()].every(({ n }) => n === 0)).toBe(true);
    await phone.append(answer(1, 'x-one-002', one.id, true, 'e'.repeat(32)));
    expect(counts(phone)).toEqual({ answers: 1, mocks: 0 });
  });
});

describe('placement', () => {
  it.each(programsWithQuestions(index))('asks as many questions of %s as is said beforehand', async program => {
    const done: { item: string; skill: string; ok: boolean }[] = [];
    const state = foldLearner([], index);
    for (;;) {
      const pick = nextPick(state, index, plan(program), done as never, now);
      if (!pick || done.length > 50) break;
      done.push({ ...pick, ok: true });
    }
    expect(done.length).toBeGreaterThan(0);
    expect(placementLength(index, program)).toBe(done.length);
  });

  it('is told unit by unit, with the units that were not asked', async () => {
    const log = await device(1);
    const skills = index.skills.filter(({ program }) => program === 'sat-rw').sort((a, b) => a.order - b.order);
    await log.append({ type: 'set_start', ...plan('sat-rw') });
    await log.append(answer(1, 'x-one-001', skills[0].id, true));
    await log.append(answer(2, 'x-one-002', skills[0].id, false));
    const history = readHistory(log.lines(), index);
    const [first, ...rest] = unitsOf(index, 'sat-rw', history.answers);
    expect(first).toEqual({ id: skills[0].group, title: skills[0].group_title, right: 1, count: 2 });
    expect(rest.length).toBeGreaterThan(0);
    expect(rest.every(({ count }) => count === 0)).toBe(true);
    expect(lastPlacement(history, 'sat-rw')).toMatchObject({ set: SET, count: 2 });
    expect(lastPlacement(history, 'cy')).toBeNull();
  });
});

it('a learner is new until a set begins, whatever goals and mock exams came first', async () => {
  const log = await device(1), fresh = () => isNew(log.lines(), foldLearner(log.lines(), index));
  expect(fresh()).toBe(true);
  await change(log, { minutes: 10 });
  await log.append({ type: 'evidence', id: 'd'.repeat(32), attempt: 'mock', form: 'fx-mini', question: 'q01', skill: index.skills[0].id, d: 'm', ok: true, taken: null });
  expect(fresh()).toBe(true);
  await log.append({ type: 'set_start', ...plan('sat-rw') });
  expect(fresh()).toBe(false);
});
