import { afterEach, expect, it, vi } from 'vitest';
import { harness, full } from '../testing/session-support';
import { local } from '../testing/local-storage';
import { sessionFixtures, response } from '../testing/session-fixtures';
import { attachStorage, browserDependencies, createLocalStorage, createMemoryStorage, probeLocalStorage } from './index';

afterEach(() => vi.useRealTimers());

it.each(['memory', 'local'])('round trips snapshots through the %s adapter', mode => {
  const store = mode === 'memory' ? createMemoryStorage() : createLocalStorage(local());
  const h = harness();
  expect(store.read('test')).toBeNull();
  h.start();
  h.send({ type: 'selectOption', question: 1, option: 'D' });
  const record = h.engine.snapshot();
  store.write(record);
  record.attempt!.id = 'other';
  store.write(record);
  expect(store.list()).toEqual(['other', 'test']);
  expect(store.read('test')).toEqual(h.engine.snapshot());
  expect(harness().engine.restore(store.read('test'))).toEqual({ ok: true });
});

it('writes record before index and reconstructs the latter without touching unrelated or broken data', () => {
  const source = local();
  const store = createLocalStorage(source);
  source.setItem.mockClear();
  store.write(sessionFixtures(full.pack).sectionI);
  expect(source.setItem.mock.calls.map(([key]) => key)).toEqual(['apcy:v1:attempt:demo', 'apcy:v1:index']);
  source.raw.delete('apcy:v1:index');
  source.raw.set('apcy:v1:attempt:corrupt', '{');
  const reopened = createLocalStorage(source);
  expect(source.getItem('apcy:v1:index')).toBe('["corrupt","demo"]');
  expect(source.getItem('other')).toBe('untouched');
  expect(reopened.read('corrupt')).toBeNull();
  expect(source.getItem('apcy:v1:attempt:corrupt')).toBe('{');
});

it('coalesces from the first edit and forces a write on navigation, blur, visibility loss, lock and exit', () => {
  vi.useFakeTimers();
  const h = harness();
  const store = createMemoryStorage();
  const write = vi.spyOn(store, 'write');
  const status = vi.fn();
  const saves = attachStorage(h.engine, store, status);
  h.start('II');
  expect(store.read('test')).toEqual(h.engine.snapshot());
  write.mockClear();
  const edit = (text: string) => h.send({ type: 'setResponse', part: 'A', doc: response(text) });
  edit('one');
  vi.advanceTimersByTime(175);
  edit('two');
  vi.advanceTimersByTime(74);
  expect(write).not.toHaveBeenCalled();
  expect(status).toHaveBeenLastCalledWith('pending');
  vi.advanceTimersByTime(1);
  expect(write).toHaveBeenCalledTimes(1);
  expect(status).toHaveBeenLastCalledWith('saved');
  edit('three');
  h.send({ type: 'next' });
  expect(write).toHaveBeenCalledTimes(2);
  edit('four');
  saves.flush();
  expect(write).toHaveBeenCalledTimes(3);
  edit('five');
  saves.visibilityLost();
  expect(write).toHaveBeenCalledTimes(4);
  edit('last');
  h.clock.advance(3_600_000);
  saves.visibilityLost();
  expect(write).toHaveBeenCalledTimes(5);
  expect(store.read('test')).toMatchObject({ phase: { kind: 'finished' }, attempt: { responses: { A: response('last') } } });
  h.send({ type: 'exitToHome' });
  expect(write).toHaveBeenCalledTimes(6);
  saves.dispose();
  vi.runAllTimers();
  expect(write).toHaveBeenCalledTimes(6);
});

it('persists the live attempt synchronously on exit and cancels buffered writes after takeover', () => {
  vi.useFakeTimers();
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start();
  h.send({ type: 'setMarked', question: 1, marked: true });
  h.send({ type: 'exitToHome', confirmed: true });
  expect(store.read('test')).toMatchObject({ phase: { kind: 'question' }, attempt: { questions: { 1: { marked: true } } } });
  h.engine.restore(store.read('test'));
  h.send({ type: 'setMarked', question: 1, marked: false });
  h.send({ type: 'setReadOnly', readOnly: true });
  vi.runAllTimers();
  saves.dispose();
  expect(store.read('test')).toMatchObject({ attempt: { questions: { 1: { marked: true } } } });
});

it('reports a failed write and preserves edits for retry', () => {
  const h = harness();
  const source = local();
  const store = createLocalStorage(source);
  const report = vi.fn();
  const saves = attachStorage(h.engine, store, report);
  h.start();
  const before = h.engine.snapshot();
  source.setItem.mockImplementationOnce(() => { throw new Error('quota'); });
  h.send({ type: 'next' });
  expect(report).toHaveBeenLastCalledWith('failed');
  expect(store.read('test')).toEqual(before);
  saves.flush();
  expect(report).toHaveBeenLastCalledWith('saved');
  expect(store.read('test')).toEqual(h.engine.snapshot());
  saves.dispose();
});

it('keeps clock and id providers at the host boundary', () => {
  const deps = browserDependencies(() => full.pack);
  expect(deps.clock).toBe(Date);
  expect(deps.newId()).toMatch(/^[a-f0-9]{32}$/);
});

it('probes throwing getters, null storage and denied writes without throwing', () => {
  expect(probeLocalStorage(() => { throw new Error('blocked'); })).toBeNull();
  expect(probeLocalStorage(() => null)).toBeNull();
  const storage = local();
  expect(probeLocalStorage(() => storage)).toBe(storage);
  expect([...storage.raw.keys()]).toEqual(['other']);
  storage.setItem.mockImplementation(() => { throw new Error('full'); });
  expect(probeLocalStorage(() => storage)).toBeNull();
  const unavailable = createLocalStorage(null);
  expect(unavailable.list()).toEqual([]);
  expect(unavailable.read('demo')).toBeNull();
  expect(unavailable.write(sessionFixtures(full.pack).fresh)).toEqual({ ok: false, error: 'unavailable' });
  const report = vi.fn();
  const h = harness();
  const saves = attachStorage(h.engine, unavailable, report);
  h.start();
  expect(report).toHaveBeenLastCalledWith('unavailable');
  expect(saves.list()).toEqual(['test']);
  expect(saves.read('test')).toEqual(h.engine.snapshot());
  saves.dispose();
});

it('reports quota, access and record failures and tolerates a missing or stale index', () => {
  const source = local();
  const snapshot = sessionFixtures(full.pack).fresh;
  const set = source.setItem.getMockImplementation()!;
  source.setItem.mockImplementation((key, value) => {
    if (key.endsWith(':index')) throw new Error('index blocked');
    set(key, value);
  });
  const store = createLocalStorage(source);
  expect(store.write(snapshot)).toEqual({ ok: true });
  expect(store.list()).toEqual(['demo']);
  source.setItem.mockImplementation(set);
  source.raw.set('apcy:v1:index', '["missing"]');
  const reopened = createLocalStorage(source);
  expect(source.getItem('apcy:v1:index')).toEqual('["demo"]');
  expect(reopened.read('demo')).toEqual(snapshot);
  source.raw.set('apcy:v1:attempt:wrong-id', JSON.stringify(snapshot));
  expect(reopened.read('wrong-id')).toBeNull();
  for (const [name, error] of [['QuotaExceededError', 'quota'], ['SecurityError', 'unavailable'], ['Error', 'failed']]) {
    source.setItem.mockImplementationOnce(() => { throw { name }; });
    expect(reopened.write(snapshot)).toEqual({ ok: false, error });
    expect(reopened.read('demo')).toEqual(snapshot);
  }
  const denied = createLocalStorage({
    ...source,
    get length(): number { throw new Error('blocked'); },
    getItem(): string | null { throw new Error('blocked'); }
  });
  expect(denied.list()).toEqual([]);
  expect(denied.read('demo')).toBeNull();
});

it('does not write on 40 idle ticks, but visibility loss saves the latest clock for rollback', () => {
  vi.useFakeTimers();
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start();
  const write = vi.spyOn(store, 'write');
  for (let i = 0; i < 40; i++) {
    h.advance(250);
    vi.advanceTimersByTime(250);
  }
  expect(write).not.toHaveBeenCalled();
  h.clock.advance(1_190_000);
  saves.visibilityLost();
  expect(write).toHaveBeenCalledTimes(1);
  const earlier = harness();
  expect(earlier.engine.restore(store.read('test'))).toEqual({ ok: true });
  expect(earlier.attempt().sections.I.remainingSeconds).toBe(4200);
  saves.dispose();
  expect(write).toHaveBeenCalledTimes(1);
});

it('coalesces timer settings, the five-minute warning and dismissal while preserving forced navigation', () => {
  vi.useFakeTimers();
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start();
  const write = vi.spyOn(store, 'write');
  h.send({ type: 'setTimerHidden', hidden: true });
  vi.advanceTimersByTime(250);
  expect(store.read('test')).toEqual(h.engine.snapshot());
  h.advance(5_100_000);
  vi.advanceTimersByTime(250);
  expect(store.read('test')).toEqual(h.engine.snapshot());
  h.send({ type: 'dismissFiveMinuteNotice' });
  vi.advanceTimersByTime(250);
  expect(store.read('test')).toEqual(h.engine.snapshot());
  expect(write).toHaveBeenCalledTimes(3);
  saves.dispose();
});

it('retains failed exits by id across setup, cancellation and switching attempts', () => {
  const h = harness();
  const source = local();
  const store = createLocalStorage(source);
  const status = vi.fn();
  const saves = attachStorage(h.engine, store, status);
  h.start();
  h.send({ type: 'selectOption', question: 1, option: 'B' });
  const write = source.setItem.getMockImplementation()!;
  source.setItem.mockImplementation(() => { throw new Error('full'); });
  h.send({ type: 'exitToHome', confirmed: true });
  const expected = h.engine.snapshot();
  h.send({ type: 'openSetup', examId: full.pack.exam });
  h.send({ type: 'cancelSetup' });
  expect(status).toHaveBeenLastCalledWith('failed');
  expect(store.read('test')).not.toEqual(expected);
  expect(saves.read('test')).toEqual(expected);
  const copy = saves.read('test') as typeof expected;
  copy.attempt!.questions[1].selected = 'D';
  expect(saves.read('test')).toEqual(expected);
  const another = structuredClone(expected);
  another.attempt!.id = 'other';
  expect(h.engine.restore(another)).toEqual({ ok: true });
  h.send({ type: 'setMarked', question: 1, marked: true });
  h.send({ type: 'exitToHome', confirmed: true });
  expect(saves.list()).toEqual(['other', 'test']);
  source.setItem.mockImplementation(write);
  saves.flush();
  expect(store.read('test')).toEqual(expected);
  expect(store.read('other')).toEqual(h.engine.snapshot());
  expect(status).toHaveBeenLastCalledWith('saved');
  saves.dispose();
});

it('retries a thrown save on the next tick and replaces it with the latest edit of the same attempt', () => {
  vi.useFakeTimers();
  const h = harness();
  const store = createMemoryStorage();
  const report = vi.fn();
  const saves = attachStorage(h.engine, store, report);
  h.start();
  vi.spyOn(store, 'write').mockImplementationOnce(() => { throw new Error('quota'); });
  h.send({ type: 'setMarked', question: 1, marked: true });
  vi.advanceTimersByTime(250);
  expect(report).toHaveBeenLastCalledWith('failed');
  h.advance(250);
  h.send({ type: 'selectOption', question: 1, option: 'C' });
  expect(report).toHaveBeenLastCalledWith('failed');
  vi.advanceTimersByTime(250);
  expect(report).toHaveBeenLastCalledWith('saved');
  expect(store.read('test')).toEqual(h.engine.snapshot());
  saves.dispose();
});

it.each(['I', 'II'] as const)('DEC-29 reopens the working index after a saved exit from %s review', section => {
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start(section);
  h.send({ type: 'goToQuestion', index: 2 });
  h.send({ type: 'openReview' });
  expect(store.read('test')).toMatchObject({ phase: { kind: 'review', section } });
  h.send({ type: 'exitToHome', confirmed: true });
  const other = harness();
  expect(other.engine.restore(store.read('test'))).toEqual({ ok: true });
  expect(other.phase()).toEqual({ kind: 'question', section, index: 2 });
  saves.dispose();
});

it.each(['openSetup', 'cancelSetup'])('retries a failed exit on %s without an attached attempt', transition => {
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start();
  h.send({ type: 'selectOption', question: 1, option: 'B' });
  const write = vi.spyOn(store, 'write').mockImplementation(() => { throw new Error('quota'); });
  h.send({ type: 'exitToHome', confirmed: true });
  const expected = h.engine.snapshot();
  if (transition === 'openSetup') write.mockRestore();
  h.send({ type: 'openSetup', examId: full.pack.exam });
  if (transition === 'cancelSetup') {
    write.mockRestore();
    h.send({ type: 'cancelSetup' });
  }
  expect(store.read('test')).toEqual(expected);
  saves.dispose();
});

it('reopens a route checkpoint and commits it without changing the legacy record', () => {
  const source = local();
  const first = createLocalStorage(source);
  const legacy = sessionFixtures(full.pack).sectionI;
  expect(first.write(legacy).ok).toBe(true);
  const raw = source.getItem('apcy:v1:attempt:demo');
  const id = { attempt: 'planned-attempt', examHash: 'plan-hash', source: 'r1' };
  const pending = { routePending: true, responses: { 'form-r1-q01': 'A' } } as const;
  const committed = { branch: 'upper', rule: { kind: 'min-correct', v: 1, threshold: 2 } } as const;
  first.routes.write(id, null, pending);
  const reopened = createLocalStorage(source);
  expect(reopened.routes.read(id)).toEqual(pending);
  reopened.routes.write(id, pending, committed);
  expect(first.routes.read(id)).toEqual(committed);
  expect(() => first.routes.write(id, pending, committed)).toThrow('Route checkpoint changed');
  expect(first.routes.read({ ...id, attempt: 'different-attempt' })).toBeNull();
  expect(source.getItem('apcy:v1:attempt:demo')).toBe(raw);
});
