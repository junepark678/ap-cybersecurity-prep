import { afterEach, expect, it, vi } from 'vitest';
import { local } from '../testing/local-storage';
import { full, harness, mini } from '../testing/session-support';
import { FakeClock, practice, response, sessionFixtures } from '../testing/session-fixtures';
import { attachStorage, createLocalStorage, probeLocalStorage } from './index';

const key = 'apcy:v1:attempt:test';
const index = 'apcy:v1:index';
const quota = () => { throw new DOMException('full', 'QuotaExceededError'); };
function sitting(source = local(), clock = new FakeClock()) {
  const h = harness(full.pack, clock);
  const store = createLocalStorage(source);
  const report = vi.fn();
  const saves = attachStorage(h.engine, store, report);
  return { ...h, source, store, saves, report };
}

afterEach(() => vi.useRealTimers());

it.each(['unreadable', 'legacy', 'saved', 'failed'])('checks the exact %s record again at removal', kind => {
  const a = sitting();
  const record = sessionFixtures(full.pack).sectionI;
  record.attempt!.id = 'test';
  if (kind === 'unreadable') a.source.raw.set(key, '{');
  if (kind === 'legacy') a.source.raw.set(key, JSON.stringify(record));
  if (kind === 'saved') a.store.write(record);
  if (kind === 'failed') {
    a.source.setItem.mockImplementation(quota);
    a.start();
    a.send({ type: 'exitToHome', confirmed: true });
    expect(a.saves.hasFailures()).toBe(true);
    expect(a.saves.hasFailures('test')).toBe(true);
    expect(a.saves.hasFailures('another-attempt')).toBe(false);
  }
  const { identity } = a.saves.record('test');
  const replacement = JSON.stringify({ revision: 1, writerId: 'new', recordId: 'c'.repeat(32), snapshot: record });
  const remove = a.store.reset;
  a.store.reset = (...args) => {
    a.source.raw.set(key, replacement);
    return remove(...args);
  };
  expect(a.saves.reset('test', identity)).toEqual({ ok: false, error: 'superseded' });
  expect(a.source.getItem(key)).toBe(replacement);
  expect(a.saves.hasFailures()).toBe(kind === 'failed');
});

it('refuses takeover after an identical reset and import with a new record id', () => {
  const a = sitting();
  a.start();
  const other = sitting(a.source);
  const file = other.saves.exportAttempt('test')!;
  expect(other.saves.reset('test').ok).toBe(true);
  expect(other.saves.importAttempt(file).ok).toBe(true);
  const replacement = a.source.getItem(key);
  a.saves.visibilityLost();
  expect(a.saves.continueHere().ok).toBe(false);
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.source.getItem(key)).toBe(replacement);
});

it('rejects missing readback and failed cleanup before the first attempt', () => {
  const source = local();
  expect(probeLocalStorage(() => ({ ...source, getItem: () => null }))).toBeNull();
  expect([...source.raw.keys()]).toEqual(['other']);
  source.removeItem = () => { throw new Error('denied'); };
  const { report, saves } = sitting(source);
  expect(report).toHaveBeenCalledWith('unavailable');
  expect(saves.list()).toEqual([]);
});

it.each(['json', 'newer', 'hash', 'missing exam', 'shape', 'revision', 'record id'])(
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
      revision: kind === 'revision' ? -1 : 3, writerId: 'previous', snapshot,
      ...(kind === 'record id' && { recordId: null })
    });
    const name = 'apcy:v1:attempt:demo';
    source.raw.set(name, raw);
    source.raw.set(index, '["stale"]');
    const { engine, saves } = sitting(source);
    expect(source.getItem(index)).toBe('["demo"]');
    expect(saves.entries()).toEqual([{ id: 'demo', status }]);
    expect(saves.read('demo')).toBeNull();
    const file = saves.exportAttempt('demo');
    if (status === 'unreadable') expect(file).toBeNull();
    else expect(JSON.parse(file!)).toMatchObject({ revision: 3, snapshot });
    expect(saves.resume('demo').ok).toBe(false);
    expect(engine.getState().phase.kind).toBe('home');
    saves.dispose();
    expect(source.getItem(name)).toBe(raw);
  });

it.each(['unknownExam', 'examChanged'])('recovers a readable %s file without authorizing resume or import', status => {
  const a = sitting();
  a.start('II');
  a.send({ type: 'setResponse', part: 'A', doc: response('recover this response') });
  a.end();
  a.send({ type: 'openResults', answers: full.answers });
  a.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
  a.send({ type: 'exitToHome' });
  const json = a.saves.exportAttempt('test')!;
  const original = a.source.getItem(key)!;
  const pack = status === 'unknownExam' ? mini.pack : { ...mini.pack, exam: full.pack.exam };
  const b = harness(pack);
  const saves = attachStorage(b.engine, createLocalStorage(a.source));
  expect(saves.entries()).toEqual([{ id: 'test', status }]);
  expect(saves.exportAttempt('test')).toBe(json);
  expect(saves.read('test')).toBeNull();
  expect(saves.resume('test')).toEqual({ ok: false, reason: 'invalidPayload' });
  expect(saves.importAttempt(json)).toEqual({
    ok: false, message: status === 'unknownExam' ? 'attemptUnknownExam' : 'attemptExamChanged'
  });
  expect(b.phase().kind).toBe('home');
  expect(a.source.getItem(key)).toBe(original);
  const recovered = sitting();
  expect(recovered.saves.importAttempt(json).ok).toBe(true);
  expect(recovered.saves.read('test')).toEqual(a.engine.snapshot());
});

it.each(['extra', 'answer', 'response', 'decision', 'phase', 'clock', 'marker'])(
  'does not export malformed %s data when the exam is missing', kind => {
    const a = sitting();
    a.start('II');
    const record = JSON.parse(a.source.getItem(key)!);
    const { snapshot } = record;
    const { attempt } = snapshot;
    if (kind === 'extra') attempt.answers = {};
    if (kind === 'answer') attempt.questions[1].selected = 'X';
    if (kind === 'response') attempt.responses.A.paragraphs = [];
    if (kind === 'decision') attempt.decisions['A.a-r1'] = 1;
    if (kind === 'phase') snapshot.phase.kind = 'results';
    if (kind === 'clock') attempt.sections.II.timer.deadline = -1;
    if (kind === 'marker') record.unordered = false;
    const raw = JSON.stringify(record);
    a.source.raw.set(key, raw);
    const saves = attachStorage(harness(mini.pack).engine, createLocalStorage(a.source));
    expect(saves.entries()).toEqual([{ id: 'test', status: 'unreadable' }]);
    expect(saves.exportAttempt('test')).toBeNull();
    expect(a.source.getItem(key)).toBe(raw);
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
  expect(JSON.parse(saves.exportAttempt('demo')!).revision).toBeNull();
});

it('assigns an older envelope a stable local identity on its next save', () => {
  const source = local();
  const snapshot = sessionFixtures(full.pack).sectionI;
  const name = 'apcy:v1:attempt:demo';
  const raw = JSON.stringify({ revision: 3, writerId: 'previous', snapshot });
  source.raw.set(name, raw);
  const a = sitting(source);
  expect(a.saves.read('demo')).toEqual(snapshot);
  expect(source.getItem(name)).toBe(raw);
  expect(a.saves.resume('demo')).toEqual({ ok: true });
  const { recordId } = JSON.parse(source.getItem(name)!);
  expect(recordId).toMatch(/^[a-f0-9]{32}$/);
  const b = sitting(source);
  expect(b.saves.resume('demo')).toEqual({ ok: true });
  expect(JSON.parse(source.getItem(name)!)).toMatchObject({ recordId, revision: 5 });
  expect(JSON.parse(b.saves.exportAttempt('demo')!)).not.toHaveProperty('recordId');
});

it.each(['failed exit', 'superseded edit'])('keeps a %s unordered across profiles, retries and writes', mode => {
  const a = sitting();
  a.start();
  a.send({ type: 'selectOption', question: 1, option: 'A' });
  a.saves.flush();
  const older = a.saves.exportAttempt('test')!;
  expect(JSON.parse(older).revision).toBe(3);
  a.send({ type: 'selectOption', question: 1, option: 'D' });
  if (mode === 'failed exit') {
    a.source.setItem.mockImplementationOnce(quota);
    a.send({ type: 'exitToHome', confirmed: true });
  } else {
    expect(sitting(a.source).saves.resume('test').ok).toBe(true);
    a.saves.visibilityLost();
  }
  const file = a.saves.exportAttempt('test')!;
  expect(JSON.parse(file).revision).toBeNull();
  const b = sitting();
  if (mode === 'failed exit') b.source.setItem.mockImplementationOnce(quota);
  expect(b.saves.importAttempt(file).ok).toBe(true);
  b.saves.flush();
  const c = sitting(b.source);
  expect(c.saves.exportAttempt('test')).toBe(file);
  expect(c.saves.importAttempt(older)).toEqual({ ok: false, message: 'attemptRevision' });
  expect(c.saves.resume('test').ok).toBe(true);
  expect(JSON.parse(c.saves.exportAttempt('test')!).revision).toBeNull();
  c.send({ type: 'setMarked', question: 1, marked: true });
  c.send({ type: 'exitToHome', confirmed: true });
  const saved = b.source.getItem(key)!;
  expect(JSON.parse(saved).revision).toBe(3);
  const d = sitting(b.source);
  const exported = JSON.parse(d.saves.exportAttempt('test')!);
  expect(exported).toMatchObject({ revision: null, snapshot: {
    attempt: { questions: { 1: { selected: 'D', marked: true } } }
  } });
  const high = JSON.stringify({ ...JSON.parse(older), revision: 999 });
  expect(d.saves.importAttempt(high)).toEqual({ ok: false, message: 'attemptRevision' });
  expect(b.source.getItem(key)).toBe(saved);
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

it('reconciles the owner’s last edit when a first resume crosses expiry and loses its claim', () => {
  const owner = sitting();
  owner.start();
  const late = sitting(owner.source);
  late.clock.advance(5_400_000);
  const write = late.store.write;
  late.store.write = (...args) => {
    late.store.write = write;
    owner.send({ type: 'selectOption', question: 1, option: 'C' });
    owner.saves.flush();
    return write(...args);
  };
  expect(late.saves.resume('test')).toEqual({ ok: false, reason: 'readOnly' });
  expect(late.saves.exportConflicts('test')).toEqual([]);
  late.clock.advance(-5_400_000);
  expect(late.saves.continueHere()).toEqual({ ok: true });
  expect(late.phase()).toEqual({ kind: 'break', ended: false });
  expect(late.attempt().questions[1].selected).toBe('C');
  expect(owner.store.read('test')).toEqual(late.engine.snapshot());
});

it('protects a retried start against a later deadline from the same intro', () => {
  const a = sitting();
  a.setup();
  const intro = a.saves.exportAttempt('test')!;
  a.source.setItem.mockImplementationOnce(quota);
  a.send({ type: 'beginSection' });
  expect(a.report).toHaveBeenLastCalledWith('failed');
  a.saves.flush();
  expect(a.report).toHaveBeenLastCalledWith('saved');
  const b = sitting(a.source, a.clock);
  expect(b.saves.reset('test')).toEqual({ ok: true });
  expect(b.saves.importAttempt(intro).ok).toBe(true);
  b.clock.advance(1);
  expect(b.saves.resume('test')).toEqual({ ok: true });
  b.send({ type: 'beginSection' });
  const before = a.source.getItem(key);
  a.saves.visibilityLost();
  expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(a.source.getItem(key)).toBe(before);
});

it('cannot reclaim more frozen time than the last observation of a saved running clock', () => {
  const a = sitting();
  a.start('I', { ...practice, clockOnExit: 'freezes' });
  const b = sitting(a.source);
  expect(b.saves.resume('test')).toEqual({ ok: true });
  b.send({ type: 'exitToHome', confirmed: true });
  const before = a.source.getItem(key);
  a.advance(1);
  a.saves.visibilityLost();
  expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(a.source.getItem(key)).toBe(before);
});

for (const mode of ['immediate', 'quota'] as const) {
  it.each(['beginSection', 'skipBreak', 'resumeAfterBreak'] as const)(
    'takes over the winning %s deadline when a competing start loses ownership (' + mode + ')', type => {
      const a = sitting();
      const section = type === 'beginSection' ? 'I' : 'II';
      if (section === 'I') a.setup();
      else {
        a.start();
        a.end();
        if (type === 'resumeAfterBreak') a.advance(600_000);
      }
      if (mode === 'quota') {
        a.source.setItem.mockImplementationOnce(quota);
        a.send({ type });
        expect(a.report).toHaveBeenLastCalledWith('failed');
        a.clock.advance(1);
      }
      const b = sitting(a.source, a.clock);
      expect(b.saves.resume('test')).toEqual({ ok: true });
      b.send({ type });
      if (section === 'I') b.send({ type: 'selectOption', question: 1, option: 'B' });
      else b.send({ type: 'setResponse', part: 'B', doc: response('owner work') });
      b.saves.flush();
      const owner = a.source.getItem(key)!;
      if (mode === 'quota') a.saves.flush();
      else {
        a.clock.advance(1);
        a.send({ type });
      }
      expect(a.engine.getState().readOnly).toBe(true);
      expect(a.source.getItem(key)).toBe(owner);
      const provisional = a.attempt().sections[section].timer;
      expect(provisional).not.toEqual(b.attempt().sections[section].timer);
      expect(a.saves.continueHere()).toEqual({ ok: true });
      expect(a.attempt().sections[section].timer).toEqual(b.attempt().sections[section].timer);
      expect(a.attempt().lastObservedNow).toBe(a.clock.now());
      expect(a.attempt().questions).toEqual(b.attempt().questions);
      expect(a.attempt().responses).toEqual(b.attempt().responses);
      expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'wrongPhase' });
      expect(JSON.parse(a.source.getItem(key)!)).toMatchObject({
        revision: JSON.parse(owner).revision + 1, snapshot: a.engine.snapshot()
      });
      const copies = a.saves.exportConflicts('test');
      expect(copies).toHaveLength(1);
      expect(JSON.parse(copies[0]).snapshot.attempt.sections[section].timer).toEqual(provisional);
    });
}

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

for (const action of ['conflict resume', 'takeover']) {
  it.each(['I', 'II'] as const)(`retains the owner’s section %s lock after a failed ${action} write`, section => {
    const stale = sitting();
    stale.start(section);
    const earlier = stale.saves.exportAttempt('test')!;
    const owner = sitting(stale.source, stale.clock);
    expect(owner.saves.resume('test')).toEqual({ ok: true });
    if (section === 'I') owner.send({ type: 'selectOption', question: 1, option: 'B' });
    else owner.send({ type: 'setResponse', part: 'A', doc: response('owner final') });
    owner.end();

    if (action === 'takeover') stale.saves.visibilityLost();
    else stale.send({ type: 'exitToHome', confirmed: true });
    stale.source.setItem.mockImplementationOnce(quota);
    if (action === 'takeover') {
      expect(stale.saves.continueHere()).toEqual({ ok: false, reason: 'readOnly' });
    } else {
      expect(stale.saves.resume('test')).toEqual({ ok: true });
      expect(stale.report).toHaveBeenLastCalledWith('failed');
    }
    expect(stale.engine.snapshot()).toEqual(owner.engine.snapshot());

    const third = sitting(stale.source, stale.clock);
    expect(third.saves.reset('test')).toEqual({ ok: true });
    expect(third.saves.importAttempt(earlier)).toMatchObject({ ok: true, status: 'saved' });
    const restored = stale.source.getItem(key);
    stale.saves.visibilityLost();
    expect(stale.saves.continueHere()).toEqual({ ok: false, reason: 'sectionLocked' });
    expect(stale.source.getItem(key)).toBe(restored);
    expect(stale.engine.snapshot()).toEqual(owner.engine.snapshot());
  });
}

it('keeps the owner’s exact finish one millisecond before a stale warning', () => {
  const a = sitting();
  a.start('II');
  a.clock.advance(3_299_999);
  const b = sitting(a.source, a.clock);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'setResponse', part: 'A', doc: response('final edit') });
  b.end();
  const finished = b.engine.snapshot();
  expect(b.attempt().sections.II).toMatchObject({ remainingSeconds: 301, fiveMinuteReached: false });
  a.advance(1);
  expect(a.attempt().sections.II.fiveMinuteReached).toBe(true);
  a.saves.visibilityLost();
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.engine.snapshot()).toEqual(finished);
  expect(a.store.read('test')).toEqual(finished);
});

it.each(['warning', 'expiry', 'dismissed'])('checks the owner’s running deadline after a stale %s', mode => {
  const a = sitting();
  a.start();
  a.clock.advance(5_099_999);
  const b = sitting(a.source, a.clock);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'selectOption', question: 1, option: 'D' });
  b.saves.flush();
  const owner = a.source.getItem(key);
  a.advance(1);
  if (mode === 'dismissed') a.send({ type: 'dismissFiveMinuteNotice' });
  a.saves.flush();
  expect(a.engine.getState().readOnly).toBe(true);
  a.clock.advance(mode === 'expiry' ? 300_000 : -1);
  if (mode === 'dismissed') {
    expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'sectionLocked' });
    expect(a.source.getItem(key)).toBe(owner);
    return;
  }
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.attempt().questions[1].selected).toBe('D');
  if (mode === 'expiry') {
    expect(a.phase()).toEqual({ kind: 'break', ended: false });
    expect(a.attempt().sections.I.endedBy).toBe('timeUp');
  } else {
    expect(a.attempt().sections.I).toMatchObject({ remainingSeconds: 300, fiveMinuteReached: true, timerHidden: false });
  }
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

it.each(['I', 'II'] as const)('discards a competing early end of %s when its immediate write loses ownership', section => {
  const a = sitting();
  a.start(section);
  a.send({ type: 'openReview' });
  const b = sitting(a.source, a.clock);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'goToQuestion', index: 0 });
  if (section === 'I') b.send({ type: 'selectOption', question: 1, option: 'D' });
  else b.send({ type: 'setResponse', part: 'A', doc: response('owner edit') });
  b.end();
  a.clock.advance(1100);
  a.send({ type: 'endSection', confirmed: true });
  expect(a.engine.getState().readOnly).toBe(true);
  expect(a.saves.continueHere()).toEqual({ ok: true });
  expect(a.saves.continueHere()).toEqual({ ok: false, reason: 'wrongPhase' });
  expect(a.attempt().sections[section]).toEqual(b.attempt().sections[section]);
  expect(a.attempt().questions).toEqual(b.attempt().questions);
  expect(a.attempt().responses).toEqual(b.attempt().responses);
  expect(a.attempt().break.deadline).toBe(b.attempt().break.deadline);
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

it.each(['immediate', 'quota'])('resumes the exact owner finish after a superseded exit (%s)', mode => {
  const a = sitting();
  a.start('II');
  a.clock.advance(1);
  a.send({ type: 'setResponse', part: 'A', doc: response('recoverable edit') });
  if (mode === 'quota') {
    a.source.setItem.mockImplementationOnce(quota);
    a.send({ type: 'exitToHome', confirmed: true });
  }
  const b = sitting(a.source);
  expect(b.saves.resume('test').ok).toBe(true);
  b.send({ type: 'setResponse', part: 'A', doc: response('owner edit') });
  b.end();
  if (mode === 'immediate') a.send({ type: 'exitToHome', confirmed: true });
  else a.saves.flush();
  const [conflict] = a.saves.exportConflicts('test');
  expect(JSON.parse(conflict).snapshot.attempt.responses.A).toEqual(response('recoverable edit'));
  a.send({ type: 'openSetup', examId: full.pack.exam });
  a.send({ type: 'cancelSetup' });
  expect(a.saves.resume('test')).toEqual({ ok: true });
  expect(a.engine.snapshot()).toEqual(b.engine.snapshot());
  expect(a.store.read('test')).toEqual(b.engine.snapshot());
  expect(a.saves.exportConflicts('test')).toEqual([conflict]);
});

it.each(['I', 'II'] as const)('locks the owner’s work when a superseded exit crosses %s expiry', section => {
  const a = sitting();
  a.start(section);
  const b = sitting(a.source, a.clock);
  expect(b.saves.resume('test').ok).toBe(true);
  if (section === 'I') b.send({ type: 'selectOption', question: 1, option: 'B' });
  else b.send({ type: 'setResponse', part: 'A', doc: response('last timely edit') });
  b.saves.flush();
  const duration = a.attempt().sections[section].remainingSeconds! * 1000;
  a.clock.advance(duration);
  a.send({ type: 'exitToHome', confirmed: true });
  expect(a.phase().kind).toBe('home');
  expect(a.saves.exportConflicts('test')).toHaveLength(1);
  a.clock.advance(-duration);
  expect(a.saves.resume('test')).toEqual({ ok: true });
  expect(a.attempt().sections[section].endedBy).toBe('timeUp');
  expect(a.attempt().questions).toEqual(b.attempt().questions);
  expect(a.attempt().responses).toEqual(b.attempt().responses);
  expect(a.store.read('test')).toEqual(a.engine.snapshot());
});

for (const mode of ['immediate', 'retry'] as const) {
  it.each(['I', 'II'] as const)(
    'keeps the saved %s expiry on exit across a failed import and remote rollback (' + mode + ')', section => {
      const a = sitting();
      a.start(section);
      const earlier = a.saves.exportAttempt('test')!;
      if (section === 'I') a.send({ type: 'selectOption', question: 1, option: 'D' });
      else a.send({ type: 'setResponse', part: 'A', doc: response('last timely response') });
      a.saves.flush();
      a.clock.advance(a.attempt().sections[section].remainingSeconds! * 1000);
      if (mode === 'retry') a.source.setItem.mockImplementationOnce(quota);
      a.send({ type: 'exitToHome', confirmed: true });
      if (mode === 'retry') {
        expect(a.report).toHaveBeenLastCalledWith('failed');
        a.send({ type: 'openSetup', examId: full.pack.exam });
        a.send({ type: 'cancelSetup' });
      }
      expect(a.report).toHaveBeenLastCalledWith('saved');
      expect(a.store.read('test')!.attempt!.sections[section].status).toBe('ended');

      const newer = sitting();
      expect(newer.saves.importAttempt(a.saves.exportAttempt('test')!).ok).toBe(true);
      expect(newer.saves.resume('test')).toEqual({ ok: true });
      if (section === 'I') newer.send({ type: 'skipBreak' });
      else {
        newer.send({ type: 'openResults', answers: full.answers });
        newer.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
      }
      newer.send({ type: 'exitToHome', confirmed: true });
      const prompt = a.saves.importAttempt(newer.saves.exportAttempt('test')!);
      if (!('replace' in prompt)) throw new Error('expected confirmation');
      a.source.setItem.mockImplementationOnce(quota);
      expect(prompt.replace()).toMatchObject({ ok: true, status: 'failed' });

      const rival = sitting(a.source);
      expect(rival.saves.reset('test')).toEqual({ ok: true });
      expect(rival.saves.importAttempt(earlier).ok).toBe(true);
      const before = a.source.getItem(key);
      expect(a.saves.resume('test')).toEqual({ ok: false, reason: 'sectionLocked' });
      expect(a.phase().kind).toBe('home');
      expect(JSON.parse(a.saves.exportConflicts('test')[0]).snapshot).toEqual(newer.engine.snapshot());
      a.saves.dispose();
      expect(a.source.getItem(key)).toBe(before);
    });
}

it.each(['prior lock', 'dismissal'])('still guards the %s recorded before a superseded exit at expiry', change => {
  const a = sitting();
  a.start('II');
  a.advance(3_300_000);
  a.send({ type: 'dismissFiveMinuteNotice' });
  a.saves.flush();
  const rival = JSON.parse(a.source.getItem(key)!);
  rival.writerId = 'other';
  rival.revision++;
  if (change === 'prior lock') rival.snapshot.attempt.questions[1].selected = 'B';
  else rival.snapshot.attempt.sections.II.fiveMinuteNoticeDismissed = false;
  const raw = JSON.stringify(rival);
  a.source.raw.set(key, raw);
  a.clock.advance(300_000);
  a.send({ type: 'exitToHome', confirmed: true });
  expect(a.saves.entries()).toEqual([{ id: 'test', status: 'ready', conflicts: 1 }]);
  expect(a.saves.resume('test')).toEqual({ ok: false, reason: 'sectionLocked' });
  expect(a.source.getItem(key)).toBe(raw);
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
