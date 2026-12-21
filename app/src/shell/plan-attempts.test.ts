// @vitest-environment jsdom
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { h, render } from 'preact';
import { act } from 'preact/test-utils';
import { describe, expect, it, vi } from 'vitest';
import type { OpenVersionedExam } from '../engine/plan';
import { createPlanSession, type CalculatorState, type PlanOptions } from '../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot, planIdentity } from '../engine/plan-snapshot';
import { minute } from '../engine/time';
import { maxTypedResponseLength } from '../engine/validation';
import { createPlanAttempts, maxPlanFileBytes, parsePlanFile, readPlanFile, serializePlanAttempt } from '../storage/plan-attempts';
import { local } from '../testing/local-storage';
import { response } from '../testing/session-fixtures';
import { planFixture } from '../testing/plan-fixture';
import { text } from '../text/catalogue';
import { PlanSittingScreen } from './plan-sitting';

const snapshotValidation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };

const options: PlanOptions = { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'freezes' };
const clock = { now: () => 1000 };

it('keeps AB and BC synthetic forms in separate save and import identities', () => {
  const ab = planFixture('fx-ab-score').exam;
  const bc = planFixture('fx-bc-score').exam;
  expect(planIdentity(ab)).toBe('calculus-ab/may-2027/fx-ab-score');
  expect(planIdentity(bc)).toBe('calculus-bc/may-2027/fx-bc-score');
  expect(planIdentity(ab)).not.toBe(planIdentity(bc));
});

function deferred<T = void>() {
  let resolve!: (value: T) => void;
  const promise = new Promise<T>(done => { resolve = done; });
  return { promise, resolve };
}

function countValues(value: unknown): number {
  return 1 + (value && typeof value === 'object'
    ? Object.values(value).reduce<number>((sum, child) => sum + countValues(child), 0) : 0);
}

/** A valid v1 payload (ADR 0007): one yellow highlight on the stem's first word, with a note. */
const keepNote = {
  v: 1, scopes: { stem: [{ anchor: { startBlock: '0', endBlock: '0', start: 0, end: 4 }, style: { colour: 'yellow', underline: false }, note: 'Keep', order: 1 }] },
};

/**
 * Calculator settings holding `padding` as their viewport: opaque to the snapshot, so the budget tests fill an attempt
 * with them. Highlights cannot: an attempt holds at most 400 of them, with notes of 250 units (ADR 0007).
 */
const paddedCalculator = (padding: unknown): CalculatorState => ({
  v: 1, angle: 'degrees', mode: 'scientific', expressions: [], viewport: padding, tables: null,
});

function fixture(form = 'fx-branch') {
  const plan: OpenVersionedExam['manifest']['plan'] = JSON.parse(readFileSync(
    resolve(import.meta.dirname, `../../../exams/fixtures/${form}/plan.json`), 'utf8'));
  const exam: OpenVersionedExam = {
    manifest: { plan, plan_hash: form, profile: { option_count: 4 } } as OpenVersionedExam['manifest'],
    questions: vi.fn<OpenVersionedExam['questions']>(async mid => {
      const [first, ...rest] = plan.modules.find(module => module.id === mid)!.items;
      const prompt = (item: typeof first, index: number): Awaited<ReturnType<OpenVersionedExam['questions']>>['items'][number] => ({
        ...item as Omit<typeof item, 'parts' | 'passage'>, number: index + 1, stem: [{ type: 'paragraph', text: 'Test prompt' }]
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

function start(exam: OpenVersionedExam, store: Store, id = 'first', observed = clock) {
  return createPlanSession({ exam, id, options, clock: observed, persistence: store.start(exam, { id, examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options }) });
}

async function restore(exam: OpenVersionedExam, store: Store, id = 'first', observed = clock) {
  const persistence = await store.open(exam, id);
  return createPlanSession({ exam, id, options: persistence.options, clock: observed, persistence });
}

async function finish(session: ReturnType<typeof start>) {
  expect(await session.dispatch({ type: 'review' })).toBe(true);
  return session.dispatch({ type: 'finish', confirmed: true });
}

it.each(['before commit', 'after commit'])('recovers %s and repeatedly restores without rescoring a committed choice', async interruption => {
  const source = local();
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, source);
  const session = start(exam, store);
  expect(await session.ready).toBe(true);
  await session.dispatch({ type: 'begin' });
  const [first, second] = exam.manifest.plan.modules[0].items;
  await session.dispatch({ type: 'respond', id: first.id, value: 'A' });
  await session.dispatch({ type: 'mark', id: first.id, marked: true });
  await session.dispatch({ type: 'annotate', id: first.id, payload: keepNote });
  await session.dispatch({ type: 'next' });
  await session.dispatch({ type: 'respond', id: second.id, value: 'A' });
  if (interruption === 'before commit') vi.mocked(exam.routeKeys).mockRejectedValueOnce(new Error('offline'));
  else vi.mocked(exam.questions).mockRejectedValueOnce(new Error('offline'));
  expect(await finish(session)).toBe(false);

  const pending = parsePlanFile(store.export(exam, 'first'));
  expect(pending.state.phase.kind).toBe('routePending');
  expect(pending.state.locked).toEqual(['r1']);
  expect(Object.keys(pending.state.routes)).toEqual(interruption === 'before commit' ? [] : ['r1']);
  const restored = await restore(exam, createPlanAttempts(snapshotValidation, source));
  expect(await restored.ready).toBe(true);
  expect(restored.getState().phase).toEqual({ kind: 'intro', module: 'r2-upper' });
  expect(restored.getState().items[first.id]).toMatchObject({
    response: 'A', marked: true, annotations: keepNote
  });
  const repeated = await restore(exam, createPlanAttempts(snapshotValidation, source));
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
    await expect(store.import(exam, parsePlanFile(serializePlanAttempt(file)))).rejects.toThrow('Invalid attempt file');
    expect(store.export(exam, 'first')).toBe(good);
  }
  expect(() => parsePlanFile(good.replace('"version":2', '"version":3'))).toThrow();
  expect(() => parsePlanFile(good.slice(0, -1))).toThrow();
  await expect(store.import(exam, pending)).rejects.toThrow('Attempt ownership changed');
  expect(store.export(exam, 'first')).toBe(good);
});

it('isolates two q01 items and rejects an exact-hash snapshot offered to a different form', async () => {
  const first = fixture();
  const other = fixture();
  first.manifest.plan.modules[0].items[0].id = other.manifest.plan.modules[0].items[0].id = 'q01';
  other.manifest.plan.form = 'other-form';
  const store = createPlanAttempts(snapshotValidation, null);
  const a = start(first, store);
  const b = start(other, store, 'second');
  await Promise.all([a.ready, b.ready]);
  await a.dispatch({ type: 'begin' });
  await b.dispatch({ type: 'begin' });
  await a.dispatch({ type: 'respond', id: 'q01', value: 'A' });
  const file = parsePlanFile(store.export(first, 'first'));
  await expect(store.open(other, 'first')).rejects.toThrow();
  await expect(store.import(other, { ...file, id: 'new' })).rejects.toThrow();
  expect(b.getState().items.q01.response).toBeNull();
  const reopened = await restore(first, store);
  await reopened.ready;
  expect(reopened.getState().items.q01.response).toBe('A');
});

it.each([['fx-ab-score', 'fx-bc-score'], ['fx-bc-score', 'fx-ab-score']])(
  'rejects importing %s into %s with a matching local item id and hash', async (sourceForm, targetForm) => {
    const source = fixture(sourceForm);
    // Deliberately collide on the edition, form, all item IDs and the package hash.
    const target = fixture(sourceForm);
    target.manifest.plan.program = fixture(targetForm).manifest.plan.program;
    const id = source.manifest.plan.modules[0].items[0].id;
    const store = createPlanAttempts(snapshotValidation, null);
    const from = start(source, store);
    await from.ready;
    await from.dispatch({ type: 'begin' });
    await from.dispatch({ type: 'respond', id, value: 'A' });
    const file = parsePlanFile(store.export(source, 'first'));
    expect(file.state.items[id].response).toBe('A');
    await expect(store.import(target, { ...file, id: 'new' })).rejects.toThrow('Invalid attempt file');
    await store.import(source, { ...file, id: 'new' });
  }
);

it('a second owner supersedes the first without replaying its edits', async () => {
  const source = local();
  const exam = fixture();
  const older = start(exam, createPlanAttempts(snapshotValidation, source));
  await older.ready;
  await older.dispatch({ type: 'begin' });
  const latest = await restore(exam, createPlanAttempts(snapshotValidation, source));
  await latest.ready;
  const id = exam.manifest.plan.modules[0].items[0].id;
  expect(older.owns()).toBe(false);
  expect(await older.dispatch({ type: 'respond', id, value: 'D' })).toBe(false);
  expect(await latest.dispatch({ type: 'respond', id, value: 'B' })).toBe(true);
  expect(older.getState().items[id].response).toBeNull();
  expect(latest.getState().items[id].response).toBe('B');
});

it('memory-only export and import preserve typed work, a frozen clock and calculator source state', async () => {
  const store = createPlanAttempts(snapshotValidation, null);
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
  const fresh = createPlanAttempts(snapshotValidation, null);
  expect(fresh.list()).toEqual([]);
  await fresh.import(exam, file);
  const reopened = await restore(exam, fresh, 'first', { now: () => 2500 });
  await reopened.ready;
  await reopened.dispatch({ type: 'reopen' });
  expect(reopened.getState().items[id].response).toEqual(doc);
  expect(reopened.getState().tools.calculator).toEqual(calculator);
  expect(reopened.getState().deadline).toBe(file.state.deadline! + 1500);
  expect(reopened.remaining()).toBe(session.remaining());

  const unknown = { ...file, id: 'new' };
  Object.assign(unknown.state.tools.calculator!, { v: 99 });
  await fresh.import(exam, unknown);
  await expect(fresh.open(exam, 'new')).resolves.toMatchObject({ calculatorReset: true, initial: { tools: {} } });
});

describe('highlights and notes in a saved attempt (ADR 0007)', () => {
  const second = { ...keepNote, scopes: { 'choice:B': [{ ...keepNote.scopes.stem[0], note: '', order: 2 }] } };

  async function annotated(store: Store, exam: OpenVersionedExam) {
    const session = start(exam, store);
    await session.ready;
    await session.dispatch({ type: 'begin' });
    const [first, next] = exam.manifest.plan.modules[0].items.map(item => item.id);
    await session.dispatch({ type: 'respond', id: first, value: 'A' });
    await session.dispatch({ type: 'eliminate', id: first, option: 'C', eliminated: true });
    await session.dispatch({ type: 'mark', id: first, marked: true });
    expect(await session.dispatch({ type: 'annotate', id: first, payload: keepNote })).toBe(true);
    await session.dispatch({ type: 'next' });
    expect(await session.dispatch({ type: 'annotate', id: next, payload: second })).toBe(true);
    await session.dispatch({ type: 'leave' });
    return { session, first, next };
  }

  it('travels through export and import and is kept on restore', async () => {
    const exam = fixture();
    const source = local();
    const store = createPlanAttempts(snapshotValidation, source);
    const { session, first, next } = await annotated(store, exam);
    const file = parsePlanFile(store.export(exam, 'first'));
    expect(file.version).toBe(2);
    expect(file.state.items[first].annotations).toEqual(keepNote);
    await store.import(exam, { ...file, id: 'copy' });
    for (const id of ['first', 'copy']) {
      const opened = await createPlanAttempts(snapshotValidation, source).open(exam, id);
      expect(opened.annotationsReset).toBe(false);
      expect(opened.initial.items).toEqual(session.getState().items);
      expect(opened.initial.items[next].annotations).toEqual(second);
    }
  });

  it.each(['import', 'local restore'])('removes every highlight on %s when one payload is not version 1, keeping answers, marks and strikes', async mode => {
    const exam = fixture();
    const source = local();
    const store = createPlanAttempts(snapshotValidation, source);
    const { session, first, next } = await annotated(store, exam);
    const kept = Object.fromEntries(Object.entries(session.getState().items).map(([id, { annotations: _, ...item }]) => [id, item]));
    let id = 'first';
    if (mode === 'import') {
      const file = parsePlanFile(store.export(exam, 'first'));
      file.state.items[next].annotations = { v: 2, scopes: {} };
      id = 'future';
      await store.import(exam, { ...file, id });
    } else {
      const raw = JSON.parse(source.raw.get('apcy:v2:attempt:first')!);
      raw.snapshot.state.items[next].annotations = { ...second, extra: true };
      source.raw.set('apcy:v2:attempt:first', JSON.stringify(raw));
    }
    const opened = await createPlanAttempts(snapshotValidation, source).open(exam, id);
    expect(opened).toMatchObject({ annotationsReset: true, calculatorReset: false });
    expect(opened.initial.items).toEqual(kept);
    expect(opened.initial.items[first]).toMatchObject({ response: 'A', marked: true, eliminated: ['C'] });
    expect(parsePlanFile(store.export(exam, id)).state.items[first]).not.toHaveProperty('annotations');
    expect((await createPlanAttempts(snapshotValidation, source).open(exam, id)).annotationsReset).toBe(false);
    if (mode === 'import') expect(parsePlanFile(store.export(exam, 'first')).state.items[first].annotations).toEqual(keepNote);
  });

  it.each([
    ['a surface the item lacks', { v: 1, scopes: { directions: [] } }],
    ['an order another item holds', { v: 1, scopes: { stem: [{ ...keepNote.scopes.stem[0], order: 2 }] } }],
  ])('counts %s as unsupported', async (_, value) => {
    const exam = fixture();
    const store = createPlanAttempts(snapshotValidation, local());
    const { first } = await annotated(store, exam);
    const file = parsePlanFile(store.export(exam, 'first'));
    expect(inspectPlanSnapshot(exam, file, { importing: true }).annotationsReset).toBe(false);
    file.state.items[first].annotations = value;
    expect(inspectPlanSnapshot(exam, file, { importing: true }).annotationsReset).toBe(true);
  });
});

it('keeps a quota-failed edit exportable and retries its write before routing', async () => {
  const exam = fixture();
  const source = local();
  const store = createPlanAttempts(snapshotValidation, source);
  const id = 'first';
  const persistence = store.start(exam, { id, examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options });
  const session = createPlanSession({ exam, id, options, clock, persistence });
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const item = exam.manifest.plan.modules[0].items[0].id;
  const workingWrite = source.setItem.getMockImplementation()!;
  source.setItem.mockImplementation(() => { throw new DOMException('full', 'QuotaExceededError'); });

  expect(await session.dispatch({ type: 'respond', id: item, value: 'B' })).toBe(false);
  expect(session.getState().saveFailed).toBe(true);
  const exported = parsePlanFile(serializePlanAttempt(persistence.snapshot(session.getState())));
  expect(exported.state.items[item].response).toBe('B');
  expect(exported.state).not.toHaveProperty('saveFailed');
  expect(parsePlanFile(store.export(exam, id)).state.items[item].response).toBeNull();
  expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
  expect(exam.routeKeys).not.toHaveBeenCalled();
  expect(await session.dispatch({ type: 'retry' })).toBe(false);
  source.setItem.mockImplementation(workingWrite);
  expect(await session.dispatch({ type: 'retry' })).toBe(true);
  expect(session.getState().saveFailed).toBe(false);
  expect(parsePlanFile(store.export(exam, id)).state.items[item].response).toBe('B');
  expect(exam.questions).toHaveBeenCalledTimes(1);
  expect(await finish(session)).toBe(true);
});

it('queues an overlapping Resume behind a route commit and refuses decision rollback', async () => {
  const source = local();
  const exam = fixture();
  let queue = Promise.resolve();
  let pauseNext = false;
  const entered = deferred<void>();
  const release = deferred<void>();
  const lock = <T>(operation: () => T) => {
    const result = queue.then(async () => {
      if (pauseNext) {
        pauseNext = false;
        entered.resolve();
        await release.promise;
      }
      return operation();
    });
    queue = result.then(() => undefined, () => undefined);
    return result;
  };
  const a = createPlanAttempts(snapshotValidation, source, lock);
  const b = createPlanAttempts(snapshotValidation, source, lock);
  const session = start(exam, a);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const scoring = deferred<Awaited<ReturnType<typeof exam.routeKeys>>>();
  const requested = deferred<void>();
  const keys = await exam.routeKeys('r1');
  vi.mocked(exam.routeKeys).mockClear().mockImplementationOnce(() => {
    requested.resolve();
    return scoring.promise;
  });
  const finishing = finish(session);
  await requested.promise;
  const stale = parsePlanFile(a.export(exam, 'first'));

  pauseNext = true;
  scoring.resolve(keys);
  await entered.promise;
  const opening = b.open(exam, 'first');
  expect(parsePlanFile(a.export(exam, 'first')).state.routes).toEqual({});
  release.resolve();

  const claimed = await opening;
  expect(claimed.initial.routes.r1).toEqual({ branch: 'lower', rule: keys.rule });
  expect(() => claimed.save(stale.state)).toThrow('Committed route cannot change');
  const reopened = createPlanSession({ exam, id: 'first', options, clock, persistence: claimed });
  expect(await reopened.ready).toBe(true);
  await finishing;
  expect(exam.routeKeys).toHaveBeenCalledTimes(1);
  expect(reopened.getState().phase).toEqual({ kind: 'intro', module: 'r2-lower' });
});

it('opens the new slot when a restored prompt retry spans expiry', async () => {
  const store = createPlanAttempts(snapshotValidation, null);
  const exam = fixture();
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const deadline = session.getState().deadline!;
  let now = deadline - 1;
  const questions = exam.questions;
  const original = vi.mocked(questions).getMockImplementation()!;
  vi.mocked(questions).mockRejectedValueOnce(new Error('offline'));
  const restored = await restore(exam, store, 'first', { now: () => now });
  expect(await restored.ready).toBe(false);
  const requested = deferred<void>();
  const release = deferred<void>();
  vi.mocked(questions).mockImplementationOnce(async module => {
    requested.resolve();
    await release.promise;
    return original(module);
  });

  const retrying = restored.dispatch({ type: 'retry' });
  await requested.promise;
  now = deadline + 1;
  const advancing = restored.dispatch({ type: 'tick' });
  expect(restored.getState().phase.kind).toBe('routePending');
  release.resolve();
  await retrying;
  expect(await advancing).toBe(true);
  expect(restored.getState()).toMatchObject({ phase: { kind: 'intro', module: 'r2-lower' }, error: false });
  expect(await restored.dispatch({ type: 'leave' })).toBe(true);
});

it('flushes the clock high-water mark before restoring with a backwards clock', async () => {
  const source = local();
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, source);
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  let now = 5000;
  const restored = await restore(exam, store, 'first', { now: () => now });
  await restored.ready;
  await restored.dispatch({ type: 'tick' });
  const observed = restored.remaining();
  now = 3000;
  await restored.dispatch({ type: 'flush' });

  const reloaded = await restore(exam, createPlanAttempts(snapshotValidation, source), 'first', { now: () => now });
  await reloaded.ready;
  await reloaded.dispatch({ type: 'tick' });
  expect(reloaded.getState().now).toBe(5000);
  expect(reloaded.remaining()).toBe(observed);
});

it('rejects oversized files before reading and preserves work when nested data exceeds its budget', async () => {
  const text = vi.fn(async () => '{}');
  await expect(readPlanFile({ size: maxPlanFileBytes + 1, text })).rejects.toThrow('too large');
  expect(text).not.toHaveBeenCalled();
  const store = createPlanAttempts(snapshotValidation, null);
  const exam = fixture('fx-paper4');
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const saved = store.export(exam, 'first');
  const item = exam.manifest.plan.modules[0].items[0].id;
  const deep = Array.from({ length: 30 }).reduce<unknown>(value => [value], null);
  const wide = Object.fromEntries(Array.from({ length: 60_000 }, (_, i) => [i, null]));
  for (const payload of [deep, wide, 'x'.repeat(64_001)]) {
    const incoming = parsePlanFile(saved);
    incoming.id = 'imported';
    incoming.state.items[item].annotations = payload;
    await expect(store.import(exam, incoming)).rejects.toThrow('Invalid attempt file');
    expect(store.export(exam, 'first')).toBe(saved);
    expect(store.list().map(row => row.id)).toEqual(['first']);
  }
  const incoming = parsePlanFile(saved);
  incoming.id = 'imported';
  incoming.state.tools.calculator = {
    v: 1, angle: 'degrees', mode: 'scientific', expressions: [], viewport: {}, tables: deep
  };
  await expect(store.import(exam, incoming)).rejects.toThrow('Invalid attempt file');
  expect(store.export(exam, 'first')).toBe(saved);
});

it('keeps attempt numbering stable when storage enumerates keys in reverse', async () => {
  const source = local();
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, source);
  await start(exam, store, 'z-first').ready;
  await start(exam, store, 'a-second').ready;
  const reversed = { ...source, length: source.length, key: (i: number) => [...source.raw.keys()].reverse()[i] ?? null };
  const reloaded = createPlanAttempts(snapshotValidation, reversed);
  expect(reloaded.list().map(row => row.id)).toEqual(['z-first', 'a-second']);
});

it('keeps the highest synchronous observation while clock flushes wait for the lock', async () => {
  const source = local();
  const exam = fixture();
  let blocked: ReturnType<typeof deferred> | undefined;
  const store = createPlanAttempts(snapshotValidation, source, operation =>
    blocked ? blocked.promise.then(operation) : operation());
  await start(exam, store).ready;
  let now = 1000;
  const session = await restore(exam, store, 'first', { now: () => now });
  await session.ready;
  await session.dispatch({ type: 'begin' });

  const gate = blocked = deferred();
  now += 6000;
  const higher = session.dispatch({ type: 'flush' });
  now -= 4000;
  const lower = session.dispatch({ type: 'flush' });
  expect([...source.raw].find(([key]) => key.startsWith('apcy:v2:clock:'))?.[1]).toBe('7000');
  expect(parsePlanFile(store.export(exam, 'first')).state.now).toBe(1000);
  const copied = local();
  for (const [key, value] of source.raw) copied.raw.set(key, value);
  const recovered = await restore(exam, createPlanAttempts(snapshotValidation, copied), 'first', { now: () => now });
  expect(await recovered.ready).toBe(true);
  expect(recovered.getState().now).toBe(7000);
  gate.resolve(undefined);
  blocked = undefined;
  await Promise.all([higher, lower]);
  expect(parsePlanFile(store.export(exam, 'first')).state.now).toBe(7000);

  const reloaded = await restore(exam, store, 'first', { now: () => now });
  await reloaded.ready;
  await reloaded.dispatch({ type: 'tick' });
  expect(reloaded.getState().now).toBe(7000);
});

it('rejects a 64,001-character numeric edit and reopens the last saved response', async () => {
  const exam = fixture();
  const item = exam.manifest.plan.modules[0].items[0];
  item.kind = 'numeric';
  const store = createPlanAttempts(snapshotValidation, local());
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const value = '1'.repeat(64_000);
  expect(await session.dispatch({ type: 'respond', id: item.id, value })).toBe(true);
  expect(await session.dispatch({ type: 'respond', id: item.id, value: value + '1' })).toBe(false);
  expect(await session.dispatch({ type: 'leave' })).toBe(true);

  const reopened = await restore(exam, store);
  expect(await reopened.ready).toBe(true);
  expect(reopened.getState().items[item.id].response).toBe(value);
});

it('reopens a 50,000-value import after review, finish and route growth', async () => {
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, local());
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const snapshot = parsePlanFile(store.export(exam, 'first'));
  snapshot.id = 'large';
  snapshot.state.tools = { calculator: paddedCalculator([]) };
  (snapshot.state.tools.calculator!.viewport as null[]).push(...Array(50_000 - countValues(snapshot)).fill(null));
  expect(countValues(snapshot)).toBe(50_000);
  await store.import(exam, snapshot);
  const imported = await restore(exam, store, 'large');
  await imported.ready;
  expect(await finish(imported)).toBe(true);
  expect(countValues(parsePlanFile(store.export(exam, 'large')))).toBeGreaterThan(50_000);
  const reopened = await restore(exam, store, 'large');
  expect(await reopened.ready).toBe(true);
  expect(reopened.getState().phase.kind).toBe('intro');
  expect(reopened.getState().tools).toEqual(snapshot.state.tools);
  const anotherStore = createPlanAttempts(snapshotValidation, null);
  await anotherStore.import(exam, parsePlanFile(store.export(exam, 'large')));
  expect((await anotherStore.open(exam, 'large')).initial.phase.kind).toBe('intro');
});

it('rejects edits and imports that would consume the plan’s transition headroom', async () => {
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, local());
  const imported = start(exam, store, 'large');
  await imported.ready;
  await imported.dispatch({ type: 'begin' });
  const item = exam.manifest.plan.modules[0].items[0].id;
  const snapshot = parsePlanFile(store.export(exam, 'large'));
  const largeEdit = Array(59_999 - countValues(snapshot) - 7).fill(null);
  await expect(store.import(exam, { ...snapshot, id: 'over-budget', state: { ...snapshot.state, tools: { calculator: paddedCalculator(largeEdit) } } }))
    .rejects.toThrow('Invalid attempt file');

  // The most padding an import takes leaves no room for the one highlight an edit would add (ADR 0007): the session
  // refuses it and the saved attempt is unchanged.
  const padded = (size: number) => ({ ...snapshot, id: 'near-budget', state: { ...snapshot.state, tools: { calculator: paddedCalculator(Array(size).fill(null)) } } });
  const fits = (size: number) => fitsPlanSnapshot(padded(size), maxPlanFileBytes - Buffer.byteLength(serializePlanAttempt(padded(size))), exam);
  let low = 0;
  let high = 60_000;
  while (low < high) {
    const size = Math.ceil((low + high) / 2);
    if (fits(size)) low = size;
    else high = size - 1;
  }
  await store.import(exam, padded(low));
  const near = await restore(exam, store, 'near-budget');
  expect(await near.ready).toBe(true);
  const before = store.export(exam, 'near-budget');
  expect(await near.dispatch({ type: 'annotate', id: item, payload: keepNote })).toBe(false);
  expect(store.export(exam, 'near-budget')).toBe(before);
  expect(near.getState().items[item].annotations).toBeUndefined();
});

it('imports a mid-part BC attempt with its remaining time and graphing state', async () => {
  const exam = fixture('fx-bc-timed');
  const store = createPlanAttempts(snapshotValidation, null);
  let now = clock.now();
  const observed = { now: () => now };
  const session = start(exam, store, 'first', observed);
  const calculator: CalculatorState = {
    v: 1, angle: 'radians', mode: 'graphing', expressions: [{ id: 'row', text: 'x^2', visible: true }],
    viewport: { x: [-1, 1], y: [-2, 2] }, tables: []
  };
  await session.ready;
  await session.dispatch({ type: 'begin' });
  expect(await finish(session)).toBe(true);
  await session.dispatch({ type: 'begin' });
  expect(await session.dispatch({ type: 'calculator', value: calculator })).toBe(true);
  now += 12 * 60_000;
  expect(await session.dispatch({ type: 'leave' })).toBe(true);

  const fresh = createPlanAttempts(snapshotValidation, null);
  await fresh.import(exam, parsePlanFile(store.export(exam, 'first')));
  now += 60_000;
  const reopened = await restore(exam, fresh, 'first', observed);
  expect(await reopened.ready).toBe(true);
  expect(await reopened.dispatch({ type: 'reopen' })).toBe(true);
  expect(reopened.getState()).toMatchObject({ slot: 1, active: 'mcq-b', phase: { kind: 'item' }, tools: { calculator } });
  expect(reopened.remaining()).toBe(26 * 60);
  expect(reopened.policy()?.tools.calculator.mode).toBe('graphing');

  expect(await finish(reopened)).toBe(true);
  expect(await reopened.dispatch({ type: 'skipBreak' })).toBe(true);
  expect(reopened.getState()).toMatchObject({ phase: { kind: 'intro', module: 'frq-a' } });
  expect(reopened.getState().tools).toEqual({});
});

describe('BC calculator access follows the saved attempt', () => {
  const graphing: CalculatorState = {
    v: 1, angle: 'radians', mode: 'graphing', expressions: [{ id: 'row', text: 'x^2', visible: true }],
    viewport: { x: [-1, 1], y: [-2, 2] }, tables: []
  };

  function attempt() {
    const exam = fixture('fx-bc-timed');
    const source = local();
    let held: ReturnType<typeof deferred<void>> | undefined;
    const store = createPlanAttempts(snapshotValidation, source, operation => held ? held.promise.then(operation) : operation());
    let now = 1000;
    const calculator = { cancel: vi.fn(), reset: vi.fn() };
    const persistence = store.start(exam, { id: 'first', examId: planIdentity(exam), examHash: exam.manifest.plan_hash, options });
    const session = createPlanSession({ exam, id: 'first', options, clock: { now: () => now }, persistence, calculator });
    const working = source.setItem.getMockImplementation()!;
    return {
      exam, store, session, calculator,
      mode: () => session.policy()?.tools.calculator.mode,
      setTime: (value: number) => { now = value; },
      fillStorage: () => source.setItem.mockImplementation(() => { throw new DOMException('full', 'QuotaExceededError'); }),
      freeStorage: () => source.setItem.mockImplementation(working),
      holdLock: () => { held = deferred<void>(); return () => { const gate = held!; held = undefined; gate.resolve(); }; },
      async enterMcqB() {
        await session.ready;
        await session.dispatch({ type: 'begin' });
        await session.dispatch({ type: 'review' });
        await session.dispatch({ type: 'finish', confirmed: true });
        await session.dispatch({ type: 'begin' });
        expect(session.getState()).toMatchObject({ active: 'mcq-b', phase: { kind: 'item' } });
        calculator.cancel.mockClear();
        calculator.reset.mockClear();
      }
    };
  }

  it('restores graphing when a failed early finish is retried and the student goes back', async () => {
    const { exam, store, session, calculator, mode, fillStorage, freeStorage, enterMcqB } = attempt();
    await enterMcqB();
    expect(await session.dispatch({ type: 'calculator', value: graphing })).toBe(true);
    expect(await session.dispatch({ type: 'review' })).toBe(true);
    fillStorage();
    expect(await session.dispatch({ type: 'finish', confirmed: true })).toBe(false);
    expect(calculator.cancel).toHaveBeenCalledTimes(1);
    expect(session.getState()).toMatchObject({ saveFailed: true, slot: 1, active: 'mcq-b', phase: { kind: 'review' } });

    freeStorage();
    expect(await session.dispatch({ type: 'retry' })).toBe(true);
    expect(await session.dispatch({ type: 'back' })).toBe(true);
    expect(session.getState()).toMatchObject({ saveFailed: false, phase: { kind: 'item' } });
    expect(session.remaining()).toBe(38 * 60);
    expect(mode()).toBe('graphing');
    expect(await session.dispatch({ type: 'calculator', value: { ...graphing, expressions: [] } })).toBe(true);

    // The live session agrees with a fresh reload of what it saved.
    const reloaded = createPlanSession({ exam, id: 'first', options, clock: { now: () => 1000 }, persistence: await store.open(exam, 'first') });
    expect(reloaded.policy()?.tools.calculator.mode).toBe(mode());
  });

  it('keeps graphing withdrawn through a quota failure at expiry until the advance is saved', async () => {
    const { session, calculator, mode, setTime, fillStorage, freeStorage, enterMcqB } = attempt();
    await enterMcqB();
    fillStorage();
    setTime(1000 + 38 * minute);
    const ticking = session.dispatch({ type: 'tick' });
    expect(calculator.cancel).toHaveBeenCalledTimes(1);
    expect(mode()).toBe('off');
    expect(await ticking).toBe(false);
    expect(mode()).toBe('off');
    expect(session.getState()).toMatchObject({ saveFailed: true, active: 'mcq-b', phase: { kind: 'item' } });
    expect(await session.dispatch({ type: 'calculator', value: graphing })).toBe(false);

    freeStorage();
    expect(await session.dispatch({ type: 'retry' })).toBe(true);
    expect(session.getState()).toMatchObject({ saveFailed: false, locked: ['mcq-a', 'mcq-b'], phase: { kind: 'break' } });
    expect(mode()).toBeUndefined();
  });

  it('closes graphing while a finish waits for the lock and reopens it if an earlier command wins', async () => {
    const { session, calculator, mode, enterMcqB, holdLock } = attempt();
    await enterMcqB();
    expect(await session.dispatch({ type: 'review' })).toBe(true);
    const release = holdLock();
    const pausing = session.dispatch({ type: 'pause' });
    const finishing = session.dispatch({ type: 'finish', confirmed: true });
    expect(mode()).toBe('off');
    expect(calculator.cancel).toHaveBeenCalledTimes(1);
    release();
    expect(await pausing).toBe(true);
    expect(await finishing).toBe(false);
    expect(session.getState()).toMatchObject({ slot: 1, phase: { kind: 'unscheduledBreak' } });
    expect(mode()).toBe('graphing');
  });

  it('closes graphing for a finish that waits for the lock and then saves', async () => {
    const { session, mode, enterMcqB, holdLock } = attempt();
    await enterMcqB();
    expect(await session.dispatch({ type: 'review' })).toBe(true);
    const release = holdLock();
    const finishing = session.dispatch({ type: 'finish', confirmed: true });
    expect(mode()).toBe('off');
    release();
    expect(await finishing).toBe(true);
    expect(session.getState().phase.kind).toBe('break');
  });

  it('cancels queued work for a pause and a leave whose save fails without withdrawing graphing', async () => {
    const { session, calculator, mode, fillStorage, freeStorage, enterMcqB } = attempt();
    await enterMcqB();
    fillStorage();
    for (const type of ['pause', 'leave'] as const) {
      calculator.cancel.mockClear();
      expect(await session.dispatch({ type })).toBe(false);
      expect(calculator.cancel).toHaveBeenCalledTimes(1);
      expect(session.getState()).toMatchObject({ saveFailed: true, left: false, phase: { kind: 'item' } });
      expect(mode()).toBe('graphing');
      freeStorage();
      expect(await session.dispatch({ type: 'retry' })).toBe(true);
      fillStorage();
    }
  });

  it('stops the calculator for the first part, which offers none, before an initial save that fails, then again on Retry', async () => {
    const { session, calculator, fillStorage, freeStorage } = attempt();
    fillStorage();
    expect(await session.ready).toBe(false);
    expect(calculator.cancel).toHaveBeenCalledTimes(1);
    expect(session.getState()).toMatchObject({ saveFailed: true, phase: { kind: 'loading' } });
    freeStorage();
    expect(await session.dispatch({ type: 'retry' })).toBe(true);
    expect(session.getState()).toMatchObject({ saveFailed: false, phase: { kind: 'intro', module: 'mcq-a' } });
    expect(calculator.cancel).toHaveBeenCalledTimes(2);
    // mcq-a is `off` with `clear`: a part that offers no calculator applies no reset rule (#350).
    expect(calculator.reset).not.toHaveBeenCalled();
  });
});

it('keeps the saved intro readable when Start would overflow the Date range', async () => {
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, null);
  await start(exam, store).ready;
  const restored = await restore(exam, store, 'first', { now: () => 8_640_000_000_000_000 });
  await restored.ready;

  expect(await restored.dispatch({ type: 'begin' })).toBe(false);
  expect(restored.getState().phase.kind).toBe('intro');
  expect((await store.open(exam, 'first')).initial.deadline).toBeNull();
});

it('requires clock headroom for the longest remaining timed slot on import', async () => {
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, null);
  const first = exam.manifest.plan.modules[0];
  first.minutes = 1;
  const longer = exam.manifest.plan.modules[2];
  longer.minutes = 90;
  await start(exam, store).ready;
  const snapshot = parsePlanFile(store.export(exam, 'first'));
  snapshot.id = 'clock-boundary';
  const latest = 8_640_000_000_000_000 - longer.minutes * 60_000;

  snapshot.state.now = latest + 1;
  await expect(store.import(exam, snapshot)).rejects.toThrow('Invalid attempt file');
  snapshot.state.now = latest;
  await expect(store.import(exam, snapshot)).resolves.toBeUndefined();
});

it('budgets the normalized error flag at the import byte boundary', async () => {
  const exam = fixture();
  const store = createPlanAttempts(snapshotValidation, null);
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  const snapshot = parsePlanFile(store.export(exam, 'first'));
  snapshot.id = 'byte-boundary';
  snapshot.state.error = true;
  const padding = Array(6).fill('\0'.repeat(58_000)).concat('');
  snapshot.state.tools = { calculator: paddedCalculator(padding) };
  const fits = () => fitsPlanSnapshot(snapshot, maxPlanFileBytes - Buffer.byteLength(serializePlanAttempt(snapshot)), exam);
  let low = 0;
  let high = 64_000;
  while (low < high) {
    const size = Math.ceil((low + high) / 2);
    padding[6] = 'x'.repeat(size);
    if (fits()) low = size;
    else high = size - 1;
  }
  expect(low).toBeGreaterThan(0);
  expect(low).toBeLessThan(64_000);
  padding[6] = 'x'.repeat(low);
  expect(fits()).toBe(true);
  await expect(store.import(exam, snapshot)).rejects.toThrow('Invalid attempt file');
  padding[6] = 'x'.repeat(low - 1);
  await store.import(exam, snapshot);
  await store.open(exam, snapshot.id);
  const fresh = createPlanAttempts(snapshotValidation, null);
  await expect(fresh.import(exam, parsePlanFile(store.export(exam, snapshot.id)))).resolves.toBeUndefined();
});

it.each(['Export', 'an oversized paste'])('preserves typing across %s while the edit lock is held', async trigger => {
  let held: ReturnType<typeof deferred<void>> | undefined;
  const store = createPlanAttempts(snapshotValidation, local(), operation =>
    held ? held.promise.then(operation) : operation());
  const exam = fixture('fx-paper4');
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  await finish(session);
  await session.dispatch({ type: 'begin' });
  const id = exam.manifest.plan.modules[1].items[0].id;
  const host = document.createElement('div');
  let exported = false;
  const onExport = async () => { const done = !!await session.stateAfterEdits(); exported = true; return done; };
  document.body.append(host);
  act(() => render(h(PlanSittingScreen, { session, title: 'Synthetic Paper Four', onExport, onLeave: vi.fn() }), host));
  const input = host.querySelector('textarea')!;
  const button = (name: string) => Array.from(host.querySelectorAll('button')).find(item => item.textContent === name)!;
  const gate = held = deferred<void>();
  const first = 'First sentence.';
  const second = ' Second sentence.';
  function append(value: string) {
    act(() => {
      input.value += value;
      input.dispatchEvent(new Event('input', { bubbles: true }));
    });
  }

  try {
    append(first);
    if (trigger === 'Export') {
      // Export is in the frame's More menu; it waits for the held edit before it writes the file.
      act(() => button(text.more).click());
      act(() => button(text.planMoreExport).click());
      expect(exported).toBe(false);
    } else {
      const paste = new Event('paste', { bubbles: true, cancelable: true });
      Object.defineProperty(paste, 'clipboardData', { value: { getData: () => 'x'.repeat(maxTypedResponseLength + 1) } });
      act(() => { input.dispatchEvent(paste); });
      expect(paste.defaultPrevented).toBe(true);
      expect(host.querySelector('[role="alert"]')?.textContent).toBe(text.planEditRejected);
    }
    append(second);
    expect(session.getState().items[id].response).toBeNull();
    held = undefined;
    gate.resolve();
    await act(async () => { await session.stateAfterEdits(); });
    await session.dispatch({ type: 'leave' });
    const resumed = await restore(exam, store);
    expect(resumed.getState().items[id].response).toEqual(response(first + second));
  } finally {
    held = undefined;
    gate.resolve();
    act(() => render(null, host));
    host.remove();
  }
});

it.each(['import', 'local restore'])('rejects impossible SAT correct counts on %s without keys', async mode => {
  const exam = fixture('fx-sat-routing');
  const slot = exam.manifest.plan.slots[1];
  if (slot.type !== 'route') throw new Error('Missing fixture route');
  const keys = await exam.routeKeys('r1');
  vi.mocked(exam.routeKeys).mockResolvedValue({ ...keys, rule: slot.rule });
  const source = local();
  const store = createPlanAttempts(snapshotValidation, source);
  const session = start(exam, store);
  await session.ready;
  await session.dispatch({ type: 'begin' });
  vi.mocked(exam.questions).mockRejectedValueOnce(new Error('offline'));
  expect(await finish(session)).toBe(false);
  const checkpoint = parsePlanFile(store.export(exam, 'first'));
  expect(checkpoint.state.routes.r1.counts).toEqual({ correct: 0, scorable: 25 });
  checkpoint.state.routes.r1 = {
    ...checkpoint.state.routes.r1, branch: 'upper', counts: { correct: 15, scorable: 25 }
  };

  vi.mocked(exam.routeKeys).mockClear();
  if (mode === 'import') {
    const destination = createPlanAttempts(snapshotValidation, null);
    await expect(destination.import(exam, parsePlanFile(serializePlanAttempt(checkpoint)))).rejects.toThrow('Invalid attempt file');
    expect(destination.list()).toEqual([]);
  } else {
    const key = 'apcy:v2:attempt:first';
    const stored = JSON.parse(source.getItem(key)!);
    source.setItem(key, JSON.stringify({ ...stored, snapshot: checkpoint }));
    await expect(restore(exam, createPlanAttempts(snapshotValidation, source))).rejects.toThrow('Invalid attempt file');
  }
  expect(exam.routeKeys).not.toHaveBeenCalled();
});
