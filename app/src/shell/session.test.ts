import { describe, expect, it } from 'vitest';
import { createEngine, type Snapshot } from '../engine';
import { createMemoryStorage, browserDependencies } from '../storage';
import { entryFor, readRepoJson } from '../content/test-support';
import type { ExamDataLoader } from '../content/loader';
import { FakeClock, practice } from '../testing/session-fixtures';
import { full, mini } from '../testing/session-support';
import { chooseRecord, finishedAttempts, openSitting, saveState } from './session';
import { startTicker, TICK_MS, type TickerHost } from './ticker';

const fullEntry = entryFor(readRepoJson('exams/fixtures/fx-full/package.json'));
const miniEntry = entryFor(readRepoJson('exams/fixtures/fx-mini/package.json'));

/** A stored record of a sitting at `index` (or on the review page, or still at the intro), written by the engine. */
function sitting(id: string, at: number | 'review' | 'intro', clock = new FakeClock(), pack = full.pack): Snapshot {
  const engine = createEngine({ clock, newId: () => id, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  const send = (command: Parameters<typeof engine.dispatch>[0]) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(result.reason); };
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: 'Robin', options: practice });
  if (at !== 'intro') send({ type: 'beginSection' });
  if (typeof at === 'number' && at) send({ type: 'goToQuestion', index: at });
  if (at === 'review') send({ type: 'openReview' });
  return engine.snapshot();
}
function storeWith(...records: Snapshot[]) {
  const store = createMemoryStorage();
  for (const record of records) store.write(record);
  return store;
}
const loaderOf = (log: string[] = []): ExamDataLoader => ({
  questions: async entry => { log.push(entry.id); return entry.id === full.pack.exam ? full.pack : mini.pack; },
  answers: async () => { throw new Error('answers must not load'); },
  releaseAnswers: () => {},
});

describe('reopening a stored sitting', () => {
  it('chooses the framed record that observed the clock last, among exams in the catalogue', () => {
    const early = sitting('early', 3, new FakeClock(1_000));
    const late = sitting('late', 7, new FakeClock(5_000));
    const store = storeWith(early, late, sitting('intro', 'intro', new FakeClock(9_000)));
    expect(chooseRecord(store, [fullEntry])?.record.attempt?.id).toBe('late');
    expect(chooseRecord(store, [miniEntry])).toBeNull();
    expect(chooseRecord(storeWith(sitting('review', 'review')), [fullEntry])?.record.phase).toEqual({ kind: 'review', section: 'I' });
  });

  it('ignores another build of the exam and records that are not sittings', () => {
    const store = createMemoryStorage();
    store.write(sitting('built', 2));
    expect(chooseRecord(store, [{ ...fullEntry, hash: 'f'.repeat(64) }])).toBeNull();
    const junk = { list: () => ['a', 'b', 'c'], read: (id: string) => ({ a: null, b: { version: 2 }, c: { version: 1, phase: { kind: 'question', section: 'I', index: 0 }, attempt: 'x' } })[id] };
    expect(chooseRecord(junk, [fullEntry])).toBeNull();
  });

  it('restores the engine at the stored question and saves later changes', async () => {
    const clock = new FakeClock();
    const store = storeWith(sitting('kept', 4, clock));
    const log: string[] = [];
    const opened = (await openSitting([miniEntry, fullEntry], { store, loader: loaderOf(log), dependencies: get => ({ ...browserDependencies(get), clock }) }))!;
    expect(log).toEqual(['fx-full']);
    expect(opened.engine.getState().phase).toEqual({ kind: 'question', section: 'I', index: 4 });
    expect(opened.engine.dispatch({ type: 'next' })).toEqual({ ok: true });
    expect((store.read('kept') as Snapshot).phase).toEqual({ kind: 'question', section: 'I', index: 5 });
    opened.dispose();
  });

  it('opens nothing when storage holds no framed sitting, or the engine refuses the record', async () => {
    expect(await openSitting([fullEntry], { store: createMemoryStorage(), loader: loaderOf() })).toBeNull();
    const record = sitting('odd', 1);
    const store = { list: () => ['odd'], read: () => ({ ...record, extra: true }), write: () => ({ ok: true as const }) };
    expect(await openSitting([fullEntry], { store, loader: loaderOf() })).toBeNull();
  });
});

/** A record of `id` with Section I ended and Section II running (`end` true: ended too, so the attempt is finished). */
function sectionTwo(id: string, clock = new FakeClock(), end = false, name = 'Robin'): Snapshot {
  const engine = createEngine({ clock, newId: () => id, getQuestions: exam => (exam === full.pack.exam ? full.pack : undefined) });
  const send = (command: Parameters<typeof engine.dispatch>[0]) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(`${command.type}: ${result.reason}`); };
  send({ type: 'openSetup', examId: full.pack.exam });
  send({ type: 'startAttempt', studentName: name, options: practice });
  send({ type: 'beginSection' });
  send({ type: 'openReview' });
  send({ type: 'endSection', confirmed: true });
  send({ type: 'skipBreak' });
  if (end) { send({ type: 'openReview' }); send({ type: 'endSection', confirmed: true }); }
  return engine.snapshot();
}

describe('finishing a sitting (#94)', () => {
  it('reopens a Section II sitting and reconciles an expired deadline into the finished phase', async () => {
    const clock = new FakeClock();
    const record = sectionTwo('two', clock);
    expect(record.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
    expect(chooseRecord(storeWith(record), [fullEntry])?.record.attempt?.id).toBe('two');
    clock.advance(full.pack.section2.minutes * 60_000 + 1);
    const store = storeWith(record);
    const opened = (await openSitting([fullEntry], { store, loader: loaderOf(), dependencies: get => ({ ...browserDependencies(get), clock }) }))!;
    expect(opened.engine.getState().phase).toEqual({ kind: 'finished' });
    opened.dispose();
  });

  it('never reopens a finished record on load, and lists it as finished instead', () => {
    const store = storeWith(sectionTwo('done', new FakeClock(2_000), true, 'Sam'), sectionTwo('later', new FakeClock(5_000), true), sitting('open', 2));
    expect(chooseRecord(store, [fullEntry])?.record.attempt?.id).toBe('open');
    expect(finishedAttempts(store, [fullEntry]).map(({ id, studentName }) => [id, studentName])).toEqual([['later', 'Robin'], ['done', 'Sam']]);
    expect(finishedAttempts(store, [miniEntry])).toEqual([]);
    expect(finishedAttempts(store, [{ ...fullEntry, hash: 'f'.repeat(64) }])).toEqual([]);
    const junk = { list: () => ['a', 'b', 'c'], read: (id: string) => ({ a: null, b: { version: 1, phase: { kind: 'finished' }, attempt: { id: 'other' } }, c: { version: 1, phase: { kind: 'finished' }, attempt: 'x' } })[id] };
    expect(finishedAttempts(junk, [fullEntry])).toEqual([]);
  });

  it('reports what storage did: saved only after a write was accepted, failed while it is refused', async () => {
    const clock = new FakeClock();
    let refuse = false;
    const inner = storeWith(sectionTwo('s', clock));
    const store = { list: inner.list, read: inner.read, write: (snapshot: Snapshot) => (refuse ? { ok: false as const, error: 'quota' as const } : inner.write(snapshot)) };
    const opened = (await openSitting([fullEntry], { store, loader: loaderOf(), dependencies: get => ({ ...browserDependencies(get), clock }) }))!;
    const seen: (string | null)[] = [];
    opened.save.subscribe(() => seen.push(opened.save.status));
    expect(opened.save.status).toBeNull();
    refuse = true;
    clock.advance(full.pack.section2.minutes * 60_000);
    opened.engine.dispatch({ type: 'tick' });
    expect(opened.engine.getState().phase).toEqual({ kind: 'finished' });
    expect(opened.save.status).toBe('failed');
    expect((inner.read('s') as Snapshot).phase.kind).toBe('question');
    // The refused record is still held in memory and readable.
    expect((opened.storage.read('s') as Snapshot).phase).toEqual({ kind: 'finished' });
    opened.storage.flush();
    expect(opened.save.status).toBe('failed');
    refuse = false;
    opened.storage.flush();
    expect(opened.save.status).toBe('saved');
    expect((inner.read('s') as Snapshot).phase).toEqual({ kind: 'finished' });
    expect(seen).toEqual(['failed', 'failed', 'saved']);
    // Home after the completion screen keeps the attempt finished in storage.
    expect(opened.engine.dispatch({ type: 'exitToHome' })).toEqual({ ok: true });
    expect((inner.read('s') as Snapshot).phase).toEqual({ kind: 'finished' });
    expect(finishedAttempts(opened.storage, [fullEntry]).map(attempt => attempt.id)).toEqual(['s']);
    opened.dispose();
  });

  it('notifies subscribers until they unsubscribe', () => {
    const state = saveState();
    const seen: unknown[] = [];
    const off = state.subscribe(() => seen.push(state.status));
    state.report('pending');
    state.report('saved');
    off();
    state.report('failed');
    expect(seen).toEqual(['pending', 'saved']);
    expect(state.status).toBe('failed');
  });
});

describe('the ticker', () => {
  function fakeHost() {
    const listeners = new Map<string, () => void>();
    const intervals: { callback: () => void; ms: number }[] = [];
    let hidden = false;
    const host: TickerHost = {
      setInterval: (callback, ms) => intervals.push({ callback, ms }),
      clearInterval: () => { intervals.length = 0; },
      addEventListener: (type, listener) => { listeners.set(type, listener); },
      removeEventListener: type => { listeners.delete(type); },
      hidden: () => hidden,
    };
    return { host, listeners, intervals, hide: (value: boolean) => { hidden = value; } };
  }

  it('ticks every 250 ms and on show, flushes on hide and pagehide, and stops cleanly', () => {
    const clock = new FakeClock();
    const engine = createEngine({ clock, newId: () => 't', getQuestions: () => full.pack });
    const calls: string[] = [];
    engine.restore(sitting('t', 0, clock));
    const fake = fakeHost();
    const stop = startTicker(engine, { flush: () => calls.push('flush'), visibilityLost: () => calls.push('lost') }, fake.host);
    expect(fake.intervals.map(i => i.ms)).toEqual([TICK_MS]);
    const before = engine.getState().attempt!.sections.I.remainingSeconds!;
    clock.advance(2_000);
    fake.intervals[0].callback();
    expect(engine.getState().attempt!.sections.I.remainingSeconds).toBe(before - 2);
    fake.hide(true);
    fake.listeners.get('visibilitychange')!();
    fake.listeners.get('pagehide')!();
    expect(calls).toEqual(['lost', 'flush']);
    fake.hide(false);
    clock.advance(1_000);
    fake.listeners.get('visibilitychange')!();
    fake.listeners.get('pageshow')!();
    expect(engine.getState().attempt!.sections.I.remainingSeconds).toBe(before - 3);
    stop();
    expect(fake.intervals).toEqual([]);
    expect([...fake.listeners.keys()]).toEqual([]);
  });
});
