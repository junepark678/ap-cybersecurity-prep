import { afterEach, expect, it, vi } from 'vitest';
import { local } from '../testing/local-storage';
import { full, harness } from '../testing/session-support';
import { response, sessionFixtures } from '../testing/session-fixtures';
import { attachStorage, createLocalStorage, probeLocalStorage } from './index';

const key = 'apcy:v1:attempt:test';
const index = 'apcy:v1:index';
const quota = () => { throw new DOMException('full', 'QuotaExceededError'); };
function sitting(source = local()) {
  const h = harness();
  const store = createLocalStorage(source);
  const report = vi.fn();
  const saves = attachStorage(h.engine, store, report);
  return { ...h, source, store, saves, report };
}

afterEach(() => vi.useRealTimers());

it('rejects missing readback and failed cleanup before the first attempt', () => {
  const source = local();
  expect(probeLocalStorage(() => ({ ...source, getItem: () => null }))).toBeNull();
  expect([...source.raw.keys()]).toEqual(['other']);
  source.removeItem = () => { throw new Error('denied'); };
  const { report, saves } = sitting(source);
  expect(report).toHaveBeenCalledWith('unavailable');
  expect(saves.list()).toEqual([]);
});

it.each(['json', 'newer', 'hash', 'missing exam', 'shape', 'revision'])(
  'retains and lists a refused record (%s) even with a stale index', kind => {
    const source = local();
    const snapshot = sessionFixtures(full.pack).sectionI;
    let status = 'unreadable';
    if (kind === 'hash') {
      snapshot.attempt!.examHash = 'a'.repeat(64);
      status = 'examChanged';
    }
    if (kind === 'missing exam') {
      snapshot.attempt!.examId = 'other';
      status = 'unknownExam';
    }
    if (kind === 'newer') Object.assign(snapshot, { version: 2 });
    if (kind === 'shape') Object.assign(snapshot.attempt!.questions[1], { selected: 'X' });
    const raw = kind === 'json' ? '{' : JSON.stringify({
      revision: kind === 'revision' ? -1 : 3, writerId: 'previous', snapshot
    });
    const name = 'apcy:v1:attempt:demo';
    source.raw.set(name, raw);
    source.raw.set(index, '["stale"]');
    const { engine, saves } = sitting(source);
    expect(source.getItem(index)).toBe('["demo"]');
    expect(saves.entries()).toEqual([{ id: 'demo', status }]);
    expect(saves.read('demo')).toBeNull();
    expect(saves.resume('demo').ok).toBe(false);
    expect(engine.getState().phase.kind).toBe('home');
    saves.dispose();
    expect(source.getItem(name)).toBe(raw);
  });

it('reads a bare B0.5 record and upgrades only on a successful resume', () => {
  const source = local();
  const raw = JSON.stringify(sessionFixtures(full.pack).fresh);
  const name = 'apcy:v1:attempt:demo';
  source.raw.set(name, raw);
  const { saves } = sitting(source);
  expect(saves.entries()).toEqual([{ id: 'demo', status: 'ready' }]);
  expect(source.getItem(name)).toBe(raw);
  expect(saves.resume('demo')).toEqual({ ok: true });
  expect(JSON.parse(source.getItem(name)!)).toMatchObject({ revision: 1, snapshot: JSON.parse(raw) });
});

it('recovers the last response when a deadline locks it inside the coalescing window', () => {
  vi.useFakeTimers();
  const a = sitting();
  a.start('II');
  a.advance(3_599_900);
  a.send({ type: 'setResponse', part: 'A', doc: response('last edit') });
  vi.advanceTimersByTime(100);
  a.advance(100);
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  expect(b.phase().kind).toBe('finished');
  expect(b.attempt().responses.A).toEqual(response('last edit'));
});

it('keeps quota failures exportable, retries on the next edit and saves the latest response', () => {
  vi.useFakeTimers();
  const a = sitting();
  a.start('II');
  const before = a.source.getItem(key);
  a.source.setItem.mockImplementationOnce(quota);
  a.send({ type: 'setResponse', part: 'A', doc: response('recover me') });
  vi.advanceTimersByTime(250);
  expect(a.report).toHaveBeenLastCalledWith('failed');
  expect(a.source.getItem(key)).toBe(before);
  expect(JSON.parse(a.saves.exportAttempt('test')!).snapshot).toEqual(a.engine.snapshot());
  a.send({ type: 'setResponse', part: 'B', doc: response('and me') });
  vi.advanceTimersByTime(250);
  expect(a.report).toHaveBeenLastCalledWith('saved');
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

it('warns without truncating 20,000 alternating marked runs or deleting earlier records', () => {
  const a = sitting();
  a.start('II');
  const doc = response('');
  doc.paragraphs[0].runs = Array.from({ length: 20_000 }, (_, i) =>
    ({ text: 'x', marks: i % 2 ? ['italic'] : ['bold'] }));
  a.send({ type: 'setResponse', part: 'A', doc });
  a.saves.flush();
  expect(a.saves.usage()).toMatchObject({ largeAttempts: ['test'], overBudget: false });
  expect(a.store.read('test')?.attempt?.responses.A).toEqual(doc);
  a.source.raw.set('apcy:v1:attempt:old', 'x'.repeat(2_500_000));
  expect(a.saves.usage()?.overBudget).toBe(true);
  expect(a.saves.list()).toEqual(['old', 'test']);
});

it('never rebases a buffered edit by listing or reading, even without a storage event', () => {
  vi.useFakeTimers();
  const a = sitting();
  a.start();
  a.send({ type: 'selectOption', question: 1, option: 'A' });
  const before = JSON.parse(a.source.getItem(key)!);
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'selectOption', question: 1, option: 'D' });
  b.saves.flush();
  const latest = JSON.parse(a.source.getItem(key)!);
  expect(latest.revision).toBe(before.revision + 2);
  expect(latest.writerId).not.toBe(before.writerId);
  expect(a.saves.entries()).toEqual([{ id: 'test', status: 'ready' }]);
  expect(a.saves.read('test')).toEqual(b.engine.snapshot());
  vi.advanceTimersByTime(250);
  expect(a.report).toHaveBeenLastCalledWith('superseded');
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.engine.dispatch({ type: 'next' })).toEqual({ ok: false, reason: 'readOnly' });
  b.send({ type: 'next' });
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.engine.snapshot()).toEqual(b.engine.snapshot());
  expect(JSON.parse(a.source.getItem(key)!)).toMatchObject({ writerId: before.writerId, revision: latest.revision + 2 });
  b.saves.visibilityLost();
  expect(b.engine.getState().readOnly).toBe(true);
});

it('leaves the first window read-only when takeover cannot claim a revision', () => {
  const a = sitting();
  a.start();
  const b = sitting(a.source);
  b.saves.resume('test');
  a.saves.visibilityLost();
  const before = a.source.getItem(key);
  a.source.setItem.mockImplementationOnce(quota);
  expect(a.saves.continueHere().ok).toBe(false);
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.source.getItem(key)).toBe(before);
  expect(a.saves.continueHere().ok).toBe(true);
});

it('does not replay a failed stale write over a finished and scored sitting', () => {
  const a = sitting();
  a.start('II');
  const stale = a.engine.snapshot();
  a.source.setItem.mockImplementationOnce(quota);
  a.send({ type: 'next' });
  const b = sitting(a.source);
  b.saves.resume('test');
  b.end();
  b.send({ type: 'openResults', answers: full.answers });
  b.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
  b.saves.flush();
  const finished = a.source.getItem(key);
  a.saves.flush();
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.store.write(stale)).toEqual({ ok: false, error: 'superseded' });
  expect(a.source.getItem(key)).toBe(finished);
  expect(a.saves.continueHere().ok).toBe(true);
  expect(a.engine.snapshot()).toEqual(b.engine.snapshot());
  expect(a.phase().kind).toBe('finished');
  expect(a.attempt().results).toBeNull();
});

it('does not recreate a reset record or overwrite an equal revision from a competing writer', () => {
  for (const reset of [true, false]) {
    const a = sitting();
    a.start();
    if (reset) sitting(a.source).saves.reset('test');
    else a.source.raw.set(key, JSON.stringify({ ...JSON.parse(a.source.getItem(key)!), writerId: 'tie' }));
    const before = a.source.getItem(key);
    a.send({ type: 'next' });
    expect(a.engine.getState().readOnly).toBe(true);
    a.saves.dispose();
    expect(a.source.getItem(key)).toBe(before);
  }
});

it('retains ownership if the verification read alone is denied after an accepted write', () => {
  const a = sitting();
  a.start();
  const set = a.source.setItem.getMockImplementation()!;
  a.source.setItem.mockImplementationOnce((name, value) => {
    set(name, value);
    vi.spyOn(a.source, 'getItem').mockImplementationOnce(() => { throw new Error('denied'); });
  });
  a.send({ type: 'next' });
  a.send({ type: 'next' });
  expect(a.engine.getState().readOnly).toBe(false);
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

it('still flushes a different active attempt when an older failed exit was superseded', () => {
  const a = sitting();
  a.start();
  a.source.setItem.mockImplementationOnce(quota);
  a.send({ type: 'exitToHome', confirmed: true });
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  const next = sessionFixtures(full.pack).fresh;
  expect(a.engine.restore(next).ok).toBe(true);
  expect(a.engine.getState().readOnly).toBe(false);
  expect(a.store.read('demo')).toEqual(a.engine.snapshot());
  expect(a.store.read('test')).toEqual(b.engine.snapshot());
});

it.each(['idle', 'ticked'])('takes over a newer finish when the %s window observes one more millisecond', mode => {
  const a = sitting();
  a.start('II');
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'setResponse', part: 'A', doc: response('authoritative work') });
  b.end();
  b.send({ type: 'openResults', answers: full.answers });
  b.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
  b.saves.flush();
  const finished = b.engine.snapshot();
  if (mode === 'idle') a.clock.advance(1);
  else a.advance(1);
  a.saves.visibilityLost();
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.engine.snapshot()).toEqual(finished);
  expect(a.store.read('test')).toEqual(finished);
  expect(a.attempt().results).toBeNull();
  a.send({ type: 'openResults', answers: full.answers });
  expect(a.attempt().results).toEqual(b.attempt().results);
});

it.each(['I', 'II'] as const)('retries a failed claim across %s expiry without reopening the section', section => {
  const a = sitting();
  a.start(section);
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  a.saves.visibilityLost();
  const before = a.source.getItem(key);
  const duration = a.attempt().sections[section].remainingSeconds! * 1000;
  a.clock.advance(duration + 1);
  a.source.setItem.mockImplementationOnce(quota);
  expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'readOnly' });
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.source.getItem(key)).toBe(before);
  a.clock.advance(-duration);
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.phase().kind).toBe(section === 'I' ? 'break' : 'finished');
  expect(a.attempt().sections[section].endedBy).toBe('timeUp');
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
  expect(a.saves.exportConflicts('test')).toEqual([]);
});

it.each(['notification', 'tick'])('locks the owner’s last timely answer when a stale %s crosses expiry', detected => {
  const a = sitting();
  a.start();
  a.clock.advance(5_399_999);
  const b = sitting(a.source);
  b.clock.time = a.clock.now();
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'selectOption', question: 1, option: 'C' });
  b.saves.flush();
  a.clock.advance(1);
  if (detected === 'notification') a.saves.visibilityLost();
  else a.send({ type: 'tick' });
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.phase()).toEqual({ kind: 'break', ended: false });
  expect(a.attempt().questions[1].selected).toBe('C');
  expect(a.attempt().break.remainingSeconds).toBe(600);
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

it.each(['exit', 'editing', 'buffered'])('keeps a superseded %s copy for export only', mode => {
  const a = sitting();
  a.start();
  a.send({ type: 'selectOption', question: 1, option: 'B' });
  if (mode !== 'buffered') {
    a.source.setItem.mockImplementationOnce(quota);
    if (mode === 'exit') a.send({ type: 'exitToHome', confirmed: true });
    else a.saves.flush();
    expect(a.report).toHaveBeenLastCalledWith('failed');
  }
  const unsaved = a.engine.snapshot();
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'selectOption', question: 1, option: 'D' });
  b.saves.flush();
  const owner = a.source.getItem(key);
  if (mode === 'buffered') a.saves.visibilityLost();
  else a.saves.flush();
  expect(a.report).toHaveBeenLastCalledWith('superseded');
  expect(JSON.parse(a.saves.exportAttempt('test')!)).toMatchObject({ snapshot: unsaved, revision: null });
  expect(a.saves.entries()).toEqual([{ id: 'test', status: 'ready', conflicts: 1 }]);
  expect(a.saves.read('test')).toEqual(b.engine.snapshot());
  a.saves.flush();
  expect(a.source.getItem(key)).toBe(owner);
  const recovered = a.saves.exportConflicts('test')[0];
  expect(b.engine.dispatch({ type: 'exitToHome', confirmed: true }).ok).toBe(true);
  expect(b.saves.importAttempt(recovered)).toEqual({ ok: false, message: 'attemptRevision' });
  expect((mode === 'exit' ? a.saves.resume('test') : a.saves.continueHere()).ok).toBe(true);
  expect(a.attempt().questions[1].selected).toBe('D');
  expect(JSON.parse(a.saves.exportAttempt('test')!).snapshot).toEqual(a.engine.snapshot());
  expect(a.saves.exportConflicts('test')).toEqual([recovered]);
  const rescue = sitting();
  expect(rescue.saves.importAttempt(recovered).ok).toBe(true);
  expect(rescue.saves.read('test')).toEqual(unsaved);
  a.send({ type: 'exitToHome', confirmed: true });
  expect(a.saves.reset('test').ok).toBe(true);
  expect(a.saves.exportConflicts('test')).toEqual([]);
});
