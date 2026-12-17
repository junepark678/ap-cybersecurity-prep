import { afterEach, expect, it, vi } from 'vitest';
import { harness, full } from '../testing/session-support';
import { sessionFixtures, response } from '../testing/session-fixtures';
import { attachStorage, createLocalStorage, createMemoryStorage } from './index';

function local() {
  const raw = new Map<string, string>([['other', 'untouched']]);
  return {
    raw, get length() { return raw.size; },
    key: (i: number) => Array.from(raw.keys())[i] ?? null,
    getItem: (k: string) => raw.get(k) ?? null,
    setItem: vi.fn((k: string, value: string) => { raw.set(k, value); })
  };
}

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
  expect(() => reopened.read('corrupt')).toThrow();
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
