import { readFileSync } from 'node:fs';
import { expect, it, vi } from 'vitest';
import type { OpenVersionedExam } from '../../engine/plan';
import { createPlanSession, type CalculatorState, type PlanOptions } from '../../engine/plan-session';
import { local } from '../../testing/local-storage';
import { response } from '../../testing/session-fixtures';
import { inspectPlanSnapshot, planIdentity } from '../../engine/plan-snapshot';
import { createPlanAttempts, parsePlanFile, serializePlanAttempt } from '../../storage/plan-attempts';

const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'freezes' };
const clock = { now: () => 1000 };

function fixture(form = 'fx-branch') {
  const plan: OpenVersionedExam['manifest']['plan'] = JSON.parse(readFileSync(
    new URL(`../../../../exams/fixtures/${form}/plan.json`, import.meta.url), 'utf8'));
  const exam: OpenVersionedExam = {
    manifest: { plan, plan_hash: form, profile: { option_count: 4 } } as OpenVersionedExam['manifest'],
    questions: vi.fn<OpenVersionedExam['questions']>(async mid => {
      const [first, ...rest] = plan.modules.find(module => module.id === mid)!.items;
      const prompt = (item: typeof first, index: number): Awaited<ReturnType<OpenVersionedExam['questions']>>['items'][number] => ({
        ...item, number: index + 1, stem: [{ type: 'paragraph', text: 'Test prompt' }]
      });
      return { items: [prompt(first, 0), ...rest.map((item, index) => prompt(item, index + 1))] };
    }),
    answers: vi.fn(),
    routeKeys: vi.fn(async (source: string) => ({
      rule: { kind: 'min-correct', v: 1, threshold: 2 } as const,
      keys: Object.fromEntries(plan.modules.find(module => module.id === source)!.items
        .filter(item => !item.pretest).map(item => [item.id, 'A']))
    }))
  };
  return exam;
}

type Store = ReturnType<typeof createPlanAttempts>;

function start(exam: OpenVersionedExam, store: Store, id = 'first') {
  return createPlanSession({ exam, id, options, clock, persistence: store.start({ id, examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options }) });
}

function restore(exam: OpenVersionedExam, store: Store, id = 'first', observed = clock) {
  const persistence = store.open(exam, id);
  return createPlanSession({ exam, id, options: persistence.options, clock: observed, persistence });
}

async function finish(session: ReturnType<typeof start>) {
  expect(await session.dispatch({ type: 'review' })).toBe(true);
  return session.dispatch({ type: 'finish', confirmed: true });
}

it.each(['before commit', 'after commit'])('recovers %s and repeatedly restores without rescoring a committed choice', async interruption => {
  const source = local();
  const exam = fixture();
  const store = createPlanAttempts(inspectPlanSnapshot, source);
  const session = start(exam, store);
  expect(await session.ready).toBe(true);
  await session.dispatch({ type: 'begin' });
  const [first, second] = exam.manifest.plan.modules[0].items;
  await session.dispatch({ type: 'respond', id: first.id, value: 'A' });
  await session.dispatch({ type: 'mark', id: first.id, marked: true });
  await session.dispatch({ type: 'annotate', id: first.id, payload: { note: 'Keep' } });
  await session.dispatch({ type: 'next' });
  await session.dispatch({ type: 'respond', id: second.id, value: 'A' });
  if (interruption === 'before commit') vi.mocked(exam.routeKeys).mockRejectedValueOnce(new Error('offline'));
  else vi.mocked(exam.questions).mockRejectedValueOnce(new Error('offline'));
  expect(await finish(session)).toBe(false);

  const pending = parsePlanFile(store.export(exam, 'first'));
  expect(pending.state.phase.kind).toBe('routePending');
  expect(pending.state.locked).toEqual(['r1']);
  expect(Object.keys(pending.state.routes)).toEqual(interruption === 'before commit' ? [] : ['r1']);
  const restored = restore(exam, createPlanAttempts(inspectPlanSnapshot, source));
  expect(await restored.ready).toBe(true);
  expect(restored.getState().phase).toEqual({ kind: 'intro', module: 'r2-upper' });
  expect(restored.getState().items[first.id]).toMatchObject({
    response: 'A', marked: true, annotations: { note: 'Keep' }
  });
  const repeated = restore(exam, createPlanAttempts(inspectPlanSnapshot, source));
  expect(await repeated.ready).toBe(true);
  expect(repeated.getState()).toEqual(restored.getState());
  expect(exam.routeKeys).toHaveBeenCalledTimes(interruption === 'before commit' ? 2 : 1);
  expect(exam.questions).not.toHaveBeenCalledWith('r2-lower');

  const good = store.export(exam, 'first');
  for (const change of [
    (file: ReturnType<typeof parsePlanFile>) => { file.state.routes = {}; },
    (file: ReturnType<typeof parsePlanFile>) => { file.state.locked = []; },
    (file: ReturnType<typeof parsePlanFile>) => { file.examHash = 'changed'; },
    (file: ReturnType<typeof parsePlanFile>) => { file.examId = 'cyber/1/other'; },
    (file: ReturnType<typeof parsePlanFile>) => { file.state.items[first.id].response = 'Z'; }
  ]) {
    const file = parsePlanFile(good);
    change(file);
    expect(() => store.import(exam, parsePlanFile(serializePlanAttempt(file)))).toThrow('Invalid attempt file');
    expect(store.export(exam, 'first')).toBe(good);
  }
  expect(() => parsePlanFile(good.replace('"version":2', '"version":3'))).toThrow();
  expect(() => parsePlanFile(good.slice(0, -1))).toThrow();
  expect(() => store.import(exam, pending)).toThrow('Attempt ownership changed');
  expect(store.export(exam, 'first')).toBe(good);
});

it('isolates two q01 items and rejects an exact-hash snapshot offered to a different form', async () => {
  const first = fixture();
  const other = fixture();
  first.manifest.plan.modules[0].items[0].id = other.manifest.plan.modules[0].items[0].id = 'q01';
  other.manifest.plan.form = 'other-form';
  const store = createPlanAttempts(inspectPlanSnapshot, null);
  const a = start(first, store);
  const b = start(other, store, 'second');
  await Promise.all([a.ready, b.ready]);
  await a.dispatch({ type: 'begin' });
  await b.dispatch({ type: 'begin' });
  await a.dispatch({ type: 'respond', id: 'q01', value: 'A' });
  const file = parsePlanFile(store.export(first, 'first'));
  expect(() => store.open(other, 'first')).toThrow();
  expect(() => store.import(other, { ...file, id: 'new' })).toThrow();
  expect(b.getState().items.q01.response).toBeNull();
  const reopened = restore(first, store);
  await reopened.ready;
  expect(reopened.getState().items.q01.response).toBe('A');
});

it('a second owner supersedes the first without replaying its edits', async () => {
  const source = local();
  const exam = fixture();
  const older = start(exam, createPlanAttempts(inspectPlanSnapshot, source));
  await older.ready;
  await older.dispatch({ type: 'begin' });
  const latest = restore(exam, createPlanAttempts(inspectPlanSnapshot, source));
  await latest.ready;
  const id = exam.manifest.plan.modules[0].items[0].id;
  expect(older.owns()).toBe(false);
  expect(await older.dispatch({ type: 'respond', id, value: 'D' })).toBe(false);
  expect(await latest.dispatch({ type: 'respond', id, value: 'B' })).toBe(true);
  expect(older.getState().items[id].response).toBeNull();
  expect(latest.getState().items[id].response).toBe('B');
});

it('memory-only export and import preserve typed work, a frozen clock and calculator source state', async () => {
  const store = createPlanAttempts(inspectPlanSnapshot, null);
  const exam = fixture('fx-paper4');
  const session = start(exam, store);
  const calculator: CalculatorState = {
    v: 1, angle: 'radians', mode: 'graphing', expressions: [{ id: 'row', text: 'x^2', visible: true }],
    viewport: { x: [-1, 1], y: [-2, 2] }, tables: []
  };
  expect(store.memoryOnly).toBe(true);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  await finish(session);
  await session.dispatch({ type: 'begin' });
  const id = exam.manifest.plan.modules[1].items[0].id;
  const doc = response('Keep this paragraph');
  expect(await session.dispatch({ type: 'respond', id, value: doc })).toBe(true);
  expect(await session.dispatch({ type: 'calculator', value: calculator })).toBe(true);
  await session.dispatch({ type: 'leave' });

  const file = parsePlanFile(store.export(exam, 'first'));
  const fresh = createPlanAttempts(inspectPlanSnapshot, null);
  expect(fresh.list()).toEqual([]);
  fresh.import(exam, file);
  const reopened = restore(exam, fresh, 'first', { now: () => 2500 });
  await reopened.ready;
  await reopened.dispatch({ type: 'reopen' });
  expect(reopened.getState().items[id].response).toEqual(doc);
  expect(reopened.getState().tools.calculator).toEqual(calculator);
  expect(reopened.getState().deadline).toBe(file.state.deadline! + 1500);
  expect(reopened.remaining()).toBe(session.remaining());

  const unknown = { ...file, id: 'new' };
  Object.assign(unknown.state.tools.calculator!, { v: 99 });
  fresh.import(exam, unknown);
  expect(fresh.open(exam, 'new')).toMatchObject({ calculatorReset: true, initial: { tools: {} } });
});
