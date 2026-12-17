// The two adapters and the coalescing writer.
import { describe, expect, it } from 'vitest';
import { FakeTimers } from '../testing/clock';
import { MINUTE, harness, type Harness } from '../testing/engine-harness';
import { MemoryStorage } from '../testing/memory-storage';
import { ATTEMPT_PREFIX, INDEX_KEY, createLocalStore, probeLocalStorage } from './local';
import { createMemoryStore } from './memory';
import { COALESCE_MS, attachPersistence } from './persistence';
import type { AttemptStore } from './types';

function snapshotAt(h: Harness) {
  return h.engine.snapshot()!;
}

describe.each([
  ['memory', (now: () => number) => createMemoryStore(now)],
  ['local', (now: () => number) => createLocalStore(now, new MemoryStorage())]
] as const)('%s store', (_, make) => {
  it('writes, lists newest first, reads and removes', () => {
    const h = harness().toSectionOne();
    const store: AttemptStore = make(() => h.clock.now());
    expect(store.available).toBe(true);
    expect(store.write(snapshotAt(h))).toEqual({ ok: true, revision: 1 });
    h.clock.advance(1000);
    expect(store.write(snapshotAt(h))).toEqual({ ok: true, revision: 2 });
    const other = harness().toFinished();
    const finished = { ...snapshotAt(other), id: 'attempt-other' };
    h.clock.advance(5000); // the store stamps savedAt from its own clock
    store.write(finished);
    expect(store.list().map((s) => [s.id, s.status, s.phase, s.revision])).toEqual([
      ['attempt-other', 'finished', 'finished', 1], ['attempt-1', 'inProgress', 'question', 2]
    ]);
    expect(store.read('attempt-1')).toMatchObject({ v: 1, revision: 2, snapshot: snapshotAt(h) });
    expect(store.read('missing')).toBeNull();
    expect(store.remove('attempt-1')).toBe(true);
    expect(store.remove('attempt-1')).toBe(false);
    expect(store.list().map((s) => s.id)).toEqual(['attempt-other']);
  });

  it('round-trips a stored attempt into a fresh engine', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'selectOption', question: 3, option: 'D' });
    const store = make(() => h.clock.now());
    store.write(snapshotAt(h));
    const twin = h.twin();
    expect(twin.engine.restore(store.read('attempt-1')!.snapshot)).toEqual({ ok: true, changed: true });
    expect(twin.engine.getState().attempt!.questions['3'].selected).toBe('D');
  });
});

describe('local store', () => {
  it('uses only its prefixed keys, writes the record before the index and never clears', () => {
    const storage = new MemoryStorage();
    storage.setItem('someone-else', 'keep');
    const order: string[] = [];
    const set = storage.setItem.bind(storage);
    storage.setItem = (key, value) => { order.push(key); set(key, value); };
    storage.clear = () => { throw new Error('clear() must not be called'); };
    const h = harness().toSectionOne();
    createLocalStore(() => h.clock.now(), storage).write(snapshotAt(h));
    expect(order).toEqual([`${ATTEMPT_PREFIX}attempt-1`, INDEX_KEY]);
    expect(storage.getItem('someone-else')).toBe('keep');
  });

  it('rebuilds a missing or corrupt index from the prefixed keys', () => {
    const storage = new MemoryStorage();
    const h = harness().toSectionOne();
    const store = createLocalStore(() => h.clock.now(), storage);
    store.write(snapshotAt(h));
    for (const broken of [null, '{not json', JSON.stringify({ v: 9 })]) {
      if (broken === null) storage.removeItem(INDEX_KEY); else storage.setItem(INDEX_KEY, broken);
      expect(store.list().map((s) => s.id)).toEqual(['attempt-1']);
    }
    storage.setItem(`${ATTEMPT_PREFIX}junk`, '{"v":1}');
    storage.removeItem(INDEX_KEY);
    expect(store.list().map((s) => s.id)).toEqual(['attempt-1']);
  });

  it('reports a refused write as quota and leaves the earlier record readable', () => {
    const storage = new MemoryStorage();
    const h = harness().toSectionOne();
    const store = createLocalStore(() => h.clock.now(), storage);
    store.write(snapshotAt(h));
    storage.failWrites = true;
    h.ok({ type: 'selectOption', question: 1, option: 'A' });
    expect(store.write(snapshotAt(h))).toEqual({ ok: false, error: 'quota' });
    expect(store.read('attempt-1')!.revision).toBe(1);
  });

  it('is unavailable when the property throws, is null, or refuses the probe write', () => {
    expect(probeLocalStorage(() => { throw new Error('SecurityError'); })).toBeNull();
    expect(probeLocalStorage(() => null)).toBeNull();
    const refusing = new MemoryStorage();
    refusing.failWrites = true;
    expect(probeLocalStorage(() => refusing)).toBeNull();
    expect(probeLocalStorage(() => new MemoryStorage())).not.toBeNull();
    const store = createLocalStore(() => 0, null);
    const h = harness().toSectionOne();
    expect(store.available).toBe(false);
    expect(store.write(snapshotAt(h))).toEqual({ ok: false, error: 'unavailable' });
    expect(store.list()).toEqual([]);
    expect(store.read('attempt-1')).toBeNull();
  });
});

describe('persistence', () => {
  function setup(storage = new MemoryStorage()) {
    const h = harness();
    const timers = new FakeTimers(h.clock);
    const store = createLocalStore(() => h.clock.now(), storage);
    const p = attachPersistence(h.engine, store, timers);
    const statuses: string[] = [];
    p.onStatus((s) => statuses.push(s));
    return { h, timers, store, storage, p, statuses };
  }

  it('flushes at once on every phase change, including the attempt start', () => {
    const { h, storage } = setup();
    h.toSectionOne();
    expect(storage.writes).toBe(4); // sectionIntro and question I each write record then index
    h.ok({ type: 'openReview' });
    expect(storage.writes).toBe(6);
  });

  it('coalesces ordinary edits to at most one write per 250 ms', () => {
    const { h, timers, storage, p } = setup();
    h.toSectionOne();
    const base = storage.writes;
    for (let n = 1; n <= 10; n++) {
      h.ok({ type: 'selectOption', question: n, option: 'A' });
      h.clock.advance(20);
      timers.runDue();
    }
    // Ten edits over 200 ms: nothing written yet, one write scheduled.
    expect(storage.writes).toBe(base);
    expect(p.status()).toBe('pending');
    expect(timers.size).toBe(1);
    h.clock.advance(COALESCE_MS);
    timers.runDue();
    expect(storage.writes - base).toBe(2); // one record and one index write
    expect(p.status()).toBe('saved');
    const stored = h.twin();
    stored.engine.restore(createLocalStore(() => h.clock.now(), storage).read('attempt-1')!.snapshot);
    expect(Object.keys(stored.engine.getState().attempt!.questions)).toHaveLength(10);
  });

  it('does not write for a tick that only moved the clock', () => {
    const { h, timers, storage } = setup();
    h.toSectionOne();
    const base = storage.writes;
    for (let i = 0; i < 20; i++) {
      h.clock.advance(250);
      h.ok({ type: 'tick' });
      timers.runDue();
    }
    expect(storage.writes).toBe(base);
  });

  it('writes a time-up at once, and the exit snapshot on exit', () => {
    const { h, storage, store } = setup();
    h.toSectionOne();
    h.ok({ type: 'selectOption', question: 2, option: 'C' });
    h.ok({ type: 'exitToHome' });
    const saved = store.read('attempt-1')!.snapshot as { questions: Record<string, unknown>; phase: { kind: string } };
    expect(saved.questions['2']).toEqual({ selected: 'C', eliminated: [], marked: false });
    expect(saved.phase.kind).toBe('question');
    expect(store.list()[0]).toMatchObject({ status: 'inProgress' });
    h.engine.restore(saved);
    const before = storage.writes;
    h.clock.advance(90 * MINUTE);
    h.ok({ type: 'tick' });
    expect(storage.writes).toBe(before + 2);
    expect((store.read('attempt-1')!.snapshot as { phase: { kind: string } }).phase.kind).toBe('break');
  });

  it('keeps the latest state after a failed write, reports failed, and retries on the next change', () => {
    const storage = new MemoryStorage();
    const { h, timers, p, statuses, store } = setup(storage);
    h.toSectionOne();
    storage.failWrites = true;
    h.ok({ type: 'selectOption', question: 1, option: 'B' });
    h.clock.advance(COALESCE_MS);
    timers.runDue();
    expect(p.status()).toBe('failed');
    expect(h.engine.getState().attempt!.questions['1'].selected).toBe('B');
    storage.failWrites = false;
    expect(p.flush()).toBe('saved');
    expect(statuses).toContain('failed');
    expect((store.read('attempt-1')!.snapshot as { questions: Record<string, { selected: string }> }).questions['1'].selected).toBe('B');
  });

  it('flush() writes a pending edit at once (visibility loss)', () => {
    const { h, p, store } = setup();
    h.toSectionOne();
    h.ok({ type: 'setMarked', question: 5, marked: true });
    expect(p.status()).toBe('pending');
    expect(p.flush()).toBe('saved');
    expect((store.read('attempt-1')!.snapshot as { questions: Record<string, { marked: boolean }> }).questions['5'].marked).toBe(true);
  });

  it('reports unavailable and never writes without storage', () => {
    const h = harness();
    const timers = new FakeTimers(h.clock);
    const p = attachPersistence(h.engine, createLocalStore(() => 0, null), timers);
    h.toSectionOne();
    expect(p.status()).toBe('unavailable');
  });

  it('does not write while read-only, and stops after detach', () => {
    const { h, timers, storage, p } = setup();
    h.toSectionOne();
    h.ok({ type: 'setReadOnly', readOnly: true });
    const base = storage.writes;
    h.clock.advance(90 * MINUTE);
    h.ok({ type: 'tick' });
    timers.runDue();
    expect(storage.writes).toBe(base);
    h.ok({ type: 'setReadOnly', readOnly: false });
    p.detach();
    h.ok({ type: 'skipBreak' });
    expect(storage.writes).toBe(base);
  });
});
