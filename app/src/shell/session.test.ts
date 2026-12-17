import { describe, expect, it } from 'vitest';
import { createEngine, type Snapshot } from '../engine';
import { createMemoryStorage, browserDependencies } from '../storage';
import { entryFor, readRepoJson } from '../content/test-support';
import type { ExamDataLoader } from '../content/loader';
import { FakeClock, practice } from '../testing/session-fixtures';
import { full, harness, mini } from '../testing/session-support';
import { chooseRecord, openSitting } from './session';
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
  it.each(['runs', 'freezes'] as const)('saves the restored phase and timer immediately when the clock %s', async clockOnExit => {
    const h = harness();
    h.start('I', { ...practice, clockOnExit });
    h.advance(240_000);
    h.send({ type: 'exitToHome', confirmed: true });
    const store = storeWith(h.engine.snapshot());
    h.clock.advance(87 * 60_000);
    const opened = (await openSitting([fullEntry], { store, loader: loaderOf(), dependencies: () => h.deps }))!;
    const saved = store.read('test') as Snapshot;
    expect(saved).toEqual(opened.engine.snapshot());
    if (clockOnExit === 'runs') expect(saved.phase.kind).toBe('break');
    else {
      expect(saved.attempt!.sections.I.timer.mode).toBe('deadline');
      expect(saved.attempt!.sections.I.remainingSeconds).toBe(86 * 60);
    }
    opened.dispose();
  });

  it('chooses the framed record that observed the clock last, among exams in the catalogue', () => {
    const early = sitting('early', 3, new FakeClock(1_000));
    const late = sitting('late', 7, new FakeClock(5_000));
    const store = storeWith(early, late);
    expect(chooseRecord(store, [fullEntry])?.record.attempt?.id).toBe('late');
    expect(chooseRecord(store, [miniEntry])).toBeNull();
    // #81 draws the Section I intro too, so a later intro record is chosen.
    expect(chooseRecord(storeWith(early, late, sitting('intro', 'intro', new FakeClock(9_000))), [fullEntry])?.record.phase).toEqual({ kind: 'sectionIntro', section: 'I' });
    expect(chooseRecord(storeWith(sitting('review', 'review')), [fullEntry])?.record.phase).toEqual({ kind: 'review', section: 'I' });
  });

  it('reopens a Section II sitting too, so its timer survives a reload (#82)', () => {
    const clock = new FakeClock(7_000);
    const engine = createEngine({ clock, newId: () => 'two', getQuestions: exam => (exam === full.pack.exam ? full.pack : undefined) });
    for (const command of [{ type: 'openSetup', examId: full.pack.exam }, { type: 'startAttempt', studentName: 'Robin', options: practice },
      { type: 'beginSection' }, { type: 'openReview' }, { type: 'endSection', confirmed: true }, { type: 'skipBreak' }] as const)
      expect(engine.dispatch(command)).toEqual({ ok: true });
    const chosen = chooseRecord(storeWith(sitting('one', 3, new FakeClock(1_000)), engine.snapshot()), [fullEntry]);
    expect(chosen?.record.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
  });

  it('reopens a sitting on the scheduled break, running or held at 0:00, and saves the reconciled break (#91)', async () => {
    const clock = new FakeClock(3_000);
    const engine = createEngine({ clock, newId: () => 'rest', getQuestions: exam => (exam === full.pack.exam ? full.pack : undefined) });
    for (const command of [{ type: 'openSetup', examId: full.pack.exam }, { type: 'startAttempt', studentName: 'Robin', options: practice },
      { type: 'beginSection' }, { type: 'openReview' }, { type: 'endSection', confirmed: true }] as const)
      expect(engine.dispatch(command)).toEqual({ ok: true });
    const store = storeWith(sitting('one', 3, new FakeClock(1_000)), engine.snapshot());
    expect(chooseRecord(store, [fullEntry])?.record.phase).toEqual({ kind: 'break', ended: false });
    clock.advance(4 * 60_000);
    const running = (await openSitting([fullEntry], { store, loader: loaderOf(), dependencies: get => ({ ...browserDependencies(get), clock }) }))!;
    expect(running.engine.getState().attempt!.break.remainingSeconds).toBe(6 * 60);
    running.dispose();
    clock.advance(8 * 60_000);
    const waiting = (await openSitting([fullEntry], { store, loader: loaderOf(), dependencies: get => ({ ...browserDependencies(get), clock }) }))!;
    expect(waiting.engine.getState().phase).toEqual({ kind: 'break', ended: true });
    expect((store.read('rest') as Snapshot).phase).toEqual({ kind: 'break', ended: true });
    expect(waiting.engine.getState().attempt!.sections.II.status).toBe('notStarted');
    waiting.dispose();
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
