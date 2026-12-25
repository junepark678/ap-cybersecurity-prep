import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { expect, it, vi } from 'vitest';
import { finishedRecord, questionPackage, recordKey } from '../../e2e/support/sitting';
import { EXAM_PROFILES } from '../content/generated/profiles';
import { createExamDataLoader } from '../content/loader';
import type { PlanCatalogueEntry } from '../content/plan-catalogue';
import { entryFor, filesFor, memorySource } from '../content/test-support';
import type { Command } from '../engine';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../engine/plan-snapshot';
import { minute } from '../engine/time';
import { unusedEvidence, usedMocks, type FinishedMocks } from '../screens/trainer';
import { createPlanAttempts } from '../storage/plan-attempts';
import { local } from '../testing/local-storage';
import { finishPart, planFixture, readRepoJson } from '../testing/plan-fixture';
import { fakePrivateStore } from '../trainer/fakes';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import type { DeviceLog, Program, TrainerIndex } from '../trainer/types';
import { createTrainerMocks } from './trainer-mocks';

const skill = (id: string, program: Program) => ({ id, program, group: id.replace(/-\d+$/, ''), group_title: id, title: id, order: 0, exam_weight: 1 });
const SAT = Object.keys((readRepoJson('app/e2e/fixtures/sat-routing-results.json').paths['lower-lower'] as { skills: object }).skills).filter(id => /\d$/.test(id)).map(id => `sat-${id.toLowerCase()}`);
/** Every skill of the fixtures but `cy-5-3`, which stands for one that this copy of the app does not know. */
const index = {
  packs: [], pools: {}, voids: [], skills: [
    ...['cy-1-1', 'cy-1-2', 'cy-2-1', 'cy-3-4', 'cy-4-2'].map(id => skill(id, 'cy')),
    ...SAT.map(id => skill(id, id.startsWith('sat-rw') ? 'sat-rw' : 'sat-math')),
  ],
} as unknown as TrainerIndex;
const ALL: Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];

const mini = JSON.parse(readFileSync(resolve(import.meta.dirname, '../../../exams/fixtures/fx-mini/package.json'), 'utf8')) as Parameters<typeof entryFor>[0];
const select = (question: number, option: 'A' | 'B' | 'C' | 'D'): Command => ({ type: 'selectOption', question, option });

/** Sits the lower path of the routing fixture by its script, on a clock of its own. */
async function finishedPlan(id: string, at: number) {
  const { scripts } = readRepoJson('app/e2e/fixtures/sat-routing-results.json').paths['lower-lower'] as { scripts: Record<string, string> };
  const { start, exam, setTime } = planFixture('fx-sat-routing');
  exam.manifest = { ...exam.manifest, profile: EXAM_PROFILES['sat/1'] } as typeof exam.manifest;
  setTime(at);
  const session = start(id);
  await session.ready;
  let now = at;
  for (const [mid, script] of Object.entries(scripts)) {
    await session.dispatch({ type: 'begin' });
    for (const [k, token] of script.split(' ').entries()) {
      const item = `fx-sat-routing-${mid}-q${String(k + 1).padStart(2, '0')}`;
      if (k) await session.dispatch({ type: 'go', id: item });
      if (token !== '.') expect(await session.dispatch({ type: 'respond', id: item, value: token })).toBe(true);
    }
    setTime(now += 5 * minute);
    await finishPart(session);
    if (mid === 'r2-lower') await session.dispatch({ type: 'skipBreak' });
  }
  const state = session.getState();
  expect(state.phase.kind).toBe('finished');
  const { program, edition, form } = exam.manifest.plan;
  const entry: PlanCatalogueEntry = { id: `${program}/${edition}/${form}`, directory: 'exams/x', hash: exam.manifest.plan_hash, manifestHash: '', title: 'Routing form', program, edition, form, profile: 'sat/1' };
  // The store that the exam app saves with writes the record.
  const saved = local();
  createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot }, saved).start(exam, { id, examId: entry.id, examHash: entry.hash, options: session.options }).save(state);
  return { exam, entry, raw: saved.raw.get(`apcy:v2:attempt:${id}`)! };
}

/** Both attempts in a storage that refuses to be written to. */
async function finishedAttempts() {
  const pack = questionPackage('fx-mini');
  // Right, wrong, right, right, left blank, and one on the skill that is not known here.
  const record = finishedRecord({ id: 'mock-one', pack, section1: [select(1, 'B'), select(2, 'A'), select(3, 'A'), select(4, 'C'), select(6, 'A'), select(7, 'C')], minutes: [5, 5] });
  const plan = await finishedPlan('ab'.repeat(16), Date.UTC(2026, 11, 20));
  const stored = new Map([
    ['apcy:v1:index', '["mock-one"]'],
    [recordKey('mock-one'), JSON.stringify({ revision: 3, writerId: 'w', snapshot: record })],
    [recordKey('unfinished'), JSON.stringify({ ...record, phase: { kind: 'home' } })],
    [recordKey('broken'), '{"revision":'],
    [`apcy:v2:attempt:${'ab'.repeat(16)}`, plan.raw],
    ['apcy:trainer:v1:own/x', 'nothing of ours'],
  ]);
  const refuse = vi.fn(() => { throw new Error('written to'); });
  const storage = { get length() { return stored.size; }, key: (n: number) => [...stored.keys()][n] ?? null, getItem: (key: string) => stored.get(key) ?? null, setItem: refuse, removeItem: refuse, clear: refuse };
  const { source, requested } = memorySource(filesFor(mini));
  const open = vi.fn(async () => plan.exam);
  const mocks = createTrainerMocks({ exams: [entryFor(mini)], examLoader: createExamDataLoader(source), plans: [plan.entry], planLoader: { open } as never, storage: () => storage });
  return { stored, refuse, requested, mocks, open };
}

const device = (dev: number, clock: () => number): Promise<DeviceLog> => openEventLog(fakePrivateStore(), clock, bytes => dev.toString(16).padStart(bytes * 2, '0'), async () => ({ name: 'Test', platform: 'web', app: '0', tz: 'UTC' }));
/** What the page does when it is asked to use the mock exams. */
async function use(mocks: FinishedMocks, log: DeviceLog, programs = ALL): Promise<number> {
  const { mocks: found } = await mocks.read(index, programs);
  const unused = found.flatMap(mock => unusedEvidence(mock, log.lines()));
  for (const evidence of unused) await log.append(evidence);
  return unused.length;
}
const strengths = (log: DeviceLog) => [...foldLearner(log.lines(), index).skills.values()].map(({ skill: id, n, strength, band }) => [id, n, strength, band]);

it('reads right and wrong by skill, without blank questions, unknown skills and unscored questions', async () => {
  const { mocks } = await finishedAttempts();
  const { mocks: found, unread } = await mocks.read(index, ALL);
  expect(unread).toBe(0);
  expect(found.map(({ attempt }) => attempt)).toEqual(['mock-one', 'ab'.repeat(16)]);
  expect(found[0].evidence.map(({ question, skill: of, d, ok }) => [question, of, d, ok])).toEqual([
    ['q01', 'cy-1-1', 'm', true], ['q02', 'cy-1-2', 'h', false], ['q03', 'cy-2-1', 'e', true], ['q04', 'cy-3-4', 'm', true], ['q07', 'cy-1-1', 'm', false],
  ]);
  const id = createHash('sha256').update('mock|mock-one|q01').digest('hex').slice(0, 32);
  expect(found[0].evidence[0]).toEqual({ type: 'evidence', id, attempt: 'mock-one', question: 'q01', skill: 'cy-1-1', d: 'm', ok: true });

  // The counts that were made by hand for the results page: [right, asked], where asked also holds the blank ones.
  const { skills, modules } = readRepoJson('app/e2e/fixtures/sat-routing-results.json').paths['lower-lower'] as { skills: Record<string, [number, number]>; modules: Record<string, { incorrect: number }> };
  const right = new Map<string, number>();
  for (const { skill: of, ok } of found[1].evidence) if (ok) right.set(of, (right.get(of) ?? 0) + 1);
  for (const id of SAT) expect([id, right.get(id) ?? 0]).toEqual([id, skills[id.slice(4).toUpperCase()][0]]);
  expect(found[1].evidence.filter(({ ok }) => !ok).length).toBe(Object.values(modules).reduce((sum, { incorrect }) => sum + incorrect, 0));
});

it('offers only what this copy of the app has questions for, and opens no exam to say so', async () => {
  const { mocks, requested, open } = await finishedAttempts();
  expect(mocks.finished(['sat-rw'])).toEqual(['ab'.repeat(16)]);
  expect(mocks.finished(['cy'])).toEqual(['mock-one']);
  expect(mocks.finished(['bc'])).toEqual([]);
  expect(requested).toEqual([]);
  expect(open).not.toHaveBeenCalled();
  const { mocks: found } = await mocks.read(index, ['sat-rw']);
  expect(found).toHaveLength(1);
  expect(found[0].evidence.every(({ skill: of }) => of.startsWith('sat-rw-'))).toBe(true);
});

it('leaves every saved attempt byte for byte as it was, and writes no word of a question to the log', async () => {
  const { mocks, stored, refuse } = await finishedAttempts();
  const before = new Map(stored), log = await device(1, () => 1_800_000_000_000);
  expect(await use(mocks, log)).toBeGreaterThan(50);
  expect(refuse).not.toHaveBeenCalled();
  expect(stored).toEqual(before);
  for (const { type, raw } of log.lines()) if (type === 'evidence')
    expect(Object.keys(JSON.parse(raw) as object).sort()).toEqual(['attempt', 'd', 'dev', 'id', 'ok', 'question', 'seq', 'skill', 't', 'type', 'v']);
});

it('changes nothing the second time, nor when a second device used the same mock exams', async () => {
  const { mocks } = await finishedAttempts();
  const now = 1_800_000_000_000, one = await device(1, () => now), other = await device(2, () => now + 60_000);
  await use(mocks, one);
  const once = strengths(one), lines = one.stored().length;
  expect(once.some(([, n]) => (n as number) > 0)).toBe(true);
  expect(await use(mocks, one)).toBe(0);
  expect(one.stored()).toHaveLength(lines);

  await use(mocks, other);
  await one.importLines(other.stored());
  await other.importLines(one.stored());
  expect(strengths(one)).toEqual(once);
  expect(strengths(other)).toEqual(once);
  expect(usedMocks(one.lines())).toEqual(new Set(['mock-one', 'ab'.repeat(16)]));
});

it('counts an attempt it cannot read, and still gives the others', async () => {
  const { mocks, open } = await finishedAttempts();
  open.mockRejectedValue(new Error('no such file'));
  const { mocks: found, unread } = await mocks.read(index, ALL);
  expect([found.map(({ attempt }) => attempt), unread]).toEqual([['mock-one'], 1]);
});
