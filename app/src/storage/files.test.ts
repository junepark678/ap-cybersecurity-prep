import { readFileSync } from 'node:fs';
import { expect, it, vi } from 'vitest';
import { local } from '../testing/local-storage';
import { full, harness } from '../testing/session-support';
import { FakeClock, practice, response } from '../testing/session-fixtures';
import type { AttemptSnapshot, PracticeOptions } from '../engine';
import { attachStorage, createLocalStorage, createMemoryStorage } from './index';

function example() {
  const h = harness();
  const store = createMemoryStorage();
  const saves = attachStorage(h.engine, store);
  h.start('II');
  h.send({ type: 'setResponse', part: 'A', doc: response('unsaved example') });
  const snapshot = h.engine.snapshot();
  const json = saves.exportAttempt('test')!;
  return { ...h, store, saves, json, snapshot };
}

it('exports pending work with its base revision and restores the identical snapshot after reset', () => {
  const { saves, send, json, snapshot, store } = example();
  expect(JSON.parse(json)).toEqual({
    format: 'apcy-attempt', version: 1, revision: store.revision('test'),
    examId: full.pack.exam, examHash: full.pack.exam_hash, snapshot
  });
  expect(store.read('test')).not.toEqual(snapshot);
  expect(saves.reset('test').ok).toBe(false);
  send({ type: 'exitToHome', confirmed: true });
  expect(saves.reset('test')).toEqual({ ok: true });
  expect(saves.read('test')).toBeNull();
  expect(saves.importAttempt(json)).toEqual({ ok: true, id: 'test', status: 'saved' });
  expect(saves.read('test')).toEqual(snapshot);
  expect(saves.resume('test')).toEqual({ ok: true });
});

it('exports only judgments even on Results and recomputes the whole report on entry', () => {
  const h = example();
  h.end();
  const ungraded = h.saves.exportAttempt('test')!;
  expect(JSON.parse(ungraded).results).toEqual({ decisions: {} });
  h.send({ type: 'openResults', answers: full.answers });
  h.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
  const file = JSON.parse(h.saves.exportAttempt('test')!);
  const scores = h.attempt().results;
  expect(file.results).toEqual({ decisions: { 'A.a-r1': 1 } });
  expect(file.snapshot.attempt).not.toHaveProperty('results');
  expect(JSON.stringify(file)).not.toContain('"keys"');
  h.send({ type: 'exitToHome' });
  expect(h.saves.importAttempt(ungraded)).toEqual({ ok: false, message: 'attemptLocked' });
  const other = harness();
  const saves = attachStorage(other.engine, createMemoryStorage());
  const forged = { ...file, results: { ...file.results, scores } };
  expect(saves.importAttempt(JSON.stringify(forged))).toEqual({ ok: false, message: 'attemptInvalid' });
  expect(saves.importAttempt(JSON.stringify(file)).ok).toBe(true);
  expect(saves.resume('test').ok).toBe(true);
  expect(other.attempt().results).toBeNull();
  other.send({ type: 'openResults', answers: full.answers });
  expect(other.attempt().results).toEqual(scores);
});

it.each([
  ['format', 'attemptInvalid'], ['version', 'attemptVersion'], ['snapshot', 'attemptVersion'],
  ['exam', 'attemptUnknownExam'], ['hash', 'attemptExamChanged'], ['envelope', 'attemptInvalid'],
  ['extra', 'attemptInvalid'], ['forged results', 'attemptInvalid'], ['locked score', 'attemptInvalid']
])('refuses an invalid %s with a catalogue message and no writes', (change, message) => {
  const h = example();
  h.saves.dispose();
  const file = JSON.parse(h.json);
  switch (change) {
    case 'format': file.format = 'other'; break;
    case 'version': file.version = 2; break;
    case 'snapshot': file.snapshot.version = 2; break;
    case 'exam': file.examId = file.snapshot.attempt.examId = 'unknown'; break;
    case 'hash': file.examHash = file.snapshot.attempt.examHash = 'later'; break;
    case 'envelope': file.examId = 'different'; break;
    case 'extra': file.snapshot.attempt.answers = {}; break;
    case 'forged results': file.results = {}; break;
    case 'locked score': file.snapshot.attempt.decisions['A.a-r1'] = 1; break;
  }
  const saves = attachStorage(harness().engine, createMemoryStorage());
  expect(saves.importAttempt(JSON.stringify(file))).toEqual({ ok: false, message });
  expect(saves.list()).toEqual([]);
});

it('preserves revision order across transfers and checks for changes at confirmation', () => {
  const h = example();
  const source = local();
  const saves = attachStorage(harness().engine, createLocalStorage(source));
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const modified = JSON.parse(h.json);
  modified.revision += 10;
  modified.snapshot.attempt.responses.A = response('replacement');
  const prompt = saves.importAttempt(JSON.stringify(modified));
  expect(prompt).toMatchObject({ ok: false, message: 'attemptConfirm', id: 'test' });
  expect(saves.read('test')).toEqual(h.snapshot);
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  expect(prompt.replace().ok).toBe(true);
  expect(saves.read('test')).toEqual(modified.snapshot);
  expect(JSON.parse(source.getItem('apcy:v1:attempt:test')!).revision).toBe(modified.revision);
  expect(JSON.parse(saves.exportAttempt('test')!).revision).toBe(modified.revision);
  modified.revision++;
  const stale = saves.importAttempt(JSON.stringify(modified));
  if (!('replace' in stale)) throw new Error('expected confirmation');
  const b = harness();
  const other = attachStorage(b.engine, createLocalStorage(source));
  expect(other.resume('test').ok).toBe(true);
  b.end();
  expect(stale.replace()).toEqual({ ok: false, message: 'attemptConflict' });
  expect(saves.read('test')).toEqual(b.engine.snapshot());
  expect(saves.importAttempt(h.json)).toEqual({ ok: false, message: 'attemptLocked' });
  h.saves.dispose();
});

it('checks already locked work in a different engine before offering to replace', () => {
  const h = example();
  const saves = attachStorage(harness().engine, createMemoryStorage());
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const altered = JSON.parse(h.json);
  altered.snapshot.attempt.questions[1].selected = 'B';
  expect(saves.importAttempt(JSON.stringify(altered))).toEqual({ ok: false, message: 'attemptLocked' });
  expect(saves.read('test')).toEqual(h.snapshot);
  h.saves.dispose();
});

it('does not import a stale file that the current engine would refuse after reset', () => {
  const h = example();
  h.end();
  h.send({ type: 'exitToHome' });
  expect(h.saves.reset('test').ok).toBe(true);
  expect(h.saves.importAttempt(h.json)).toEqual({ ok: false, message: 'attemptLocked' });
  expect(h.saves.list()).toEqual([]);
});

it('resets only the selected key and drops a failed exit so disposal cannot resurrect it', () => {
  const source = local();
  const h = harness();
  const store = createLocalStorage(source);
  const saves = attachStorage(h.engine, store);
  h.start();
  const other = h.engine.snapshot();
  other.attempt!.id = 'other';
  store.write(other);
  const original = source.getItem('apcy:v1:attempt:other');
  source.setItem.mockImplementationOnce(() => { throw new Error('quota'); });
  h.send({ type: 'exitToHome', confirmed: true });
  expect(saves.reset('test').ok).toBe(true);
  saves.dispose();
  expect(source.raw).toEqual(new Map([
    ['other', 'untouched'], ['apcy:v1:attempt:other', original], ['apcy:v1:index', '["other"]']
  ]));
});

it('imports to memory when storage is blocked and can export and reset that copy', () => {
  const h = example();
  const saves = attachStorage(harness().engine, createLocalStorage(null));
  expect(saves.importAttempt(h.json)).toEqual({ ok: true, id: 'test', status: 'unavailable' });
  expect(saves.exportAttempt('test')).toBe(h.json);
  expect(saves.reset('test').ok).toBe(true);
  expect(saves.list()).toEqual([]);
  h.saves.dispose();
});

it('refuses older, equal and unordered duplicates even when the device clock is unchanged', () => {
  const source = local();
  const h = harness();
  const saves = attachStorage(h.engine, createLocalStorage(source));
  h.start();
  h.send({ type: 'selectOption', question: 1, option: 'A' });
  saves.flush();
  const first = JSON.parse(saves.exportAttempt('test')!);
  h.send({ type: 'selectOption', question: 1, option: 'D' });
  h.send({ type: 'exitToHome', confirmed: true });
  const last = JSON.parse(saves.exportAttempt('test')!);
  expect(first.revision).toBeLessThan(last.revision);
  expect(last.snapshot.attempt.lastObservedNow).toBe(first.snapshot.attempt.lastObservedNow);
  const before = new Map(source.raw);
  for (const revision of [first.revision, last.revision, undefined, null]) {
    expect(saves.importAttempt(JSON.stringify({ ...first, revision }))).toEqual({ ok: false, message: 'attemptRevision' });
  }
  for (const revision of ['7', 0, -1, 5.5, Number.MAX_SAFE_INTEGER, 1e24]) {
    expect(saves.importAttempt(JSON.stringify({ ...first, revision }))).toEqual({ ok: false, message: 'attemptInvalid' });
  }
  expect(source.raw).toEqual(before);
  const other = local();
  other.raw.set('apcy:v1:attempt:test', JSON.stringify(first.snapshot));
  const legacy = attachStorage(harness().engine, createLocalStorage(other));
  expect(legacy.importAttempt(JSON.stringify(last))).toEqual({ ok: false, message: 'attemptRevision' });
  expect(legacy.read('test')).toEqual(first.snapshot);
});

it('never confirms across reset and reimport with a matching writer and revision', () => {
  const h = example();
  h.end();
  const incoming = JSON.parse(h.saves.exportAttempt('test')!);
  const source = local();
  const saves = attachStorage(harness().engine, createLocalStorage(source));
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const prompt = saves.importAttempt(JSON.stringify(incoming));
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  const key = 'apcy:v1:attempt:test';
  const first = JSON.parse(source.getItem(key)!);
  expect(saves.reset('test').ok).toBe(true);
  incoming.revision = first.revision;
  incoming.snapshot.attempt.responses.A = response('locked in the second file');
  expect(saves.importAttempt(JSON.stringify(incoming)).ok).toBe(true);
  const before = source.getItem(key)!;
  expect(JSON.parse(before)).toMatchObject({ writerId: first.writerId, revision: first.revision });
  expect(prompt.replace()).toEqual({ ok: false, message: 'attemptConflict' });
  expect(source.getItem(key)).toBe(before);
  expect(saves.read('test')).toEqual(incoming.snapshot);
});

it.each(['before confirmation', 'during write'])('rejects an identical reimport %s before storage events arrive', when => {
  const h = example();
  h.end();
  const source = local();
  const owner = attachStorage(harness().engine, createLocalStorage(source));
  const store = createLocalStorage(source);
  const other = attachStorage(harness().engine, store);
  const key = 'apcy:v1:attempt:test';
  expect(owner.importAttempt(h.json).ok).toBe(true);
  const original = JSON.parse(source.getItem(key)!);
  const prompt = other.importAttempt(h.saves.exportAttempt('test')!);
  if (!('replace' in prompt)) throw new Error('expected confirmation');

  function reimport() {
    expect(owner.reset('test')).toEqual({ ok: true });
    expect(owner.importAttempt(h.json).ok).toBe(true);
  }
  const write = store.write;
  const writes = vi.spyOn(store, 'write');
  if (when === 'before confirmation') reimport();
  else writes.mockImplementationOnce((...args) => { reimport(); return write(...args); });
  expect(prompt.replace()).toEqual({ ok: false, message: 'attemptConflict' });
  expect(writes).toHaveBeenCalledTimes(when === 'before confirmation' ? 0 : 1);
  const current = JSON.parse(source.getItem(key)!);
  expect(current.recordId).toMatch(/^[a-f0-9]{32}$/);
  expect(current.recordId).not.toBe(original.recordId);
  expect(current).toEqual({ ...original, recordId: current.recordId });
  expect(owner.exportAttempt('test')).toBe(h.json);
});

it.each(['reset', 'delayed', 'clear', 'unrelated'])('handles a %s storage event during confirmation', event => {
  const h = example();
  h.end();
  const source = local();
  const owner = attachStorage(harness().engine, createLocalStorage(source));
  expect(owner.importAttempt(h.json).ok).toBe(true);
  const key = 'apcy:v1:attempt:test';
  const original = source.getItem(key)!;
  const store = createLocalStorage(source);
  let notify: (id: string | null) => void;
  store.watch = listener => { notify = listener; return () => {}; };
  const other = attachStorage(harness().engine, store);
  const prompt = other.importAttempt(h.saves.exportAttempt('test')!);
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  if (event === 'unrelated') {
    notify!('other');
    other.visibilityLost();
    expect(prompt.replace().ok).toBe(true);
    return;
  }
  expect(owner.reset('test').ok).toBe(true);
  if (event === 'reset') notify!('test');
  // Simulate a literal restoration of the key outside the adapter. Even
  // when no fresh identity was generated, the event must void consent.
  source.raw.set(key, original);
  notify!(event === 'clear' ? null : 'test');
  expect(prompt.replace()).toEqual({ ok: false, message: 'attemptConflict' });
  expect(source.getItem(key)).toBe(original);
});

it('pins the exact record through the final write even if the stamp is reused after confirmation', () => {
  const h = example();
  const source = local();
  const store = createLocalStorage(source);
  const saves = attachStorage(harness().engine, store);
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const incoming = JSON.parse(h.json);
  incoming.revision++;
  const prompt = saves.importAttempt(JSON.stringify(incoming));
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  const key = 'apcy:v1:attempt:test';
  const rival = JSON.parse(source.getItem(key)!);
  rival.snapshot.attempt.responses.B = response('competing work');
  const write = store.write;
  store.write = (...args) => {
    source.raw.set(key, JSON.stringify(rival));
    return write(...args);
  };
  expect(prompt.replace()).toEqual({ ok: false, message: 'attemptConflict' });
  expect(saves.read('test')).toEqual(rival.snapshot);
  h.saves.dispose();
});

it('rechecks the installed package while a replacement waits for confirmation', () => {
  const h = example();
  const pack = structuredClone(full.pack);
  const saves = attachStorage(harness(pack).engine, createMemoryStorage());
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const incoming = JSON.parse(h.json);
  incoming.revision++;
  const prompt = saves.importAttempt(JSON.stringify(incoming));
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  pack.exam_hash = 'changed';
  expect(prompt.replace()).toEqual({ ok: false, message: 'attemptExamChanged' });
  pack.exam_hash = full.pack.exam_hash;
  expect(saves.exportAttempt('test')).toBe(h.json);
  h.saves.dispose();
});

const timingCases: [PracticeOptions, boolean][] = [
  [{ ...practice, clockOnExit: 'freezes' }, false],
  [{ ...practice, breakMinutes: 60 }, false],
  [{ ...practice, timing: 'untimed', allowEarlyEnd: false }, false],
  [{ ...practice, timing: 'extended', extendedMinutes: { I: 900, II: 90 } }, false],
  [{ ...practice, timing: 'extended', extendedMinutes: { I: 135, II: 900 } }, false],
  [{ ...practice, timing: 'extended', allowEarlyEnd: false, extendedMinutes: { I: 135, II: 90 } }, true],
  [{ ...practice, timing: 'untimed' }, true],
  [{ ...practice, allowEarlyEnd: false }, true]
];
it.each(timingCases)('checks portable practice options %j against the loaded form', (options, valid) => {
  const h = harness();
  const saves = attachStorage(h.engine, createMemoryStorage());
  h.start('I', options);
  h.send({ type: 'exitToHome', confirmed: true });
  const target = attachStorage(harness().engine, createMemoryStorage());
  const result = target.importAttempt(saves.exportAttempt('test')!);
  expect(result.ok).toBe(valid);
  if (!valid) {
    expect(result).toEqual({ ok: false, message: 'attemptInvalid' });
    expect(target.list()).toEqual([]);
  }
});

it('rejects invented and wrong-subpart decisions before writing or prompting, preserving Results', () => {
  const h = example();
  h.end();
  const good = h.saves.exportAttempt('test')!;
  const target = harness();
  const saves = attachStorage(target.engine, createMemoryStorage());
  for (const key of ['A.fake', 'B.i.bii-r1']) {
    const bad = JSON.parse(good);
    bad.revision++;
    bad.results.decisions[key] = bad.snapshot.attempt.decisions[key] = 1;
    expect(saves.importAttempt(JSON.stringify(bad))).toEqual({ ok: false, message: 'attemptInvalid' });
    expect(saves.list()).toEqual([]);
    expect(saves.importAttempt(good).ok).toBe(true);
    expect(saves.importAttempt(JSON.stringify(bad))).toEqual({ ok: false, message: 'attemptInvalid' });
    expect(saves.exportAttempt('test')).toBe(good);
    expect(saves.reset('test').ok).toBe(true);
  }
  expect(saves.importAttempt(good).ok).toBe(true);
  expect(saves.resume('test').ok).toBe(true);
  target.send({ type: 'openResults', answers: full.answers });
  expect(target.attempt().results!.criteria['A.a-r1']).toBeNull();
});

it('does not manufacture newer revisions while an imported attempt is waiting for storage', () => {
  const h = example();
  const source = local();
  const target = harness();
  const saves = attachStorage(target.engine, createLocalStorage(source));
  const write = source.setItem.getMockImplementation()!;
  source.setItem.mockImplementation(() => { throw new Error('full'); });
  expect(saves.importAttempt(h.json)).toMatchObject({ ok: true, status: 'failed' });
  expect(saves.exportAttempt('test')).toBe(h.json);
  const revision = JSON.parse(h.json).revision;
  expect(saves.resume('test').ok).toBe(true);
  target.send({ type: 'setResponse', part: 'B', doc: response('still here') });
  saves.flush();
  target.send({ type: 'exitToHome', confirmed: true });
  expect(JSON.parse(saves.exportAttempt('test')!)).toMatchObject({
    revision: null, snapshot: target.engine.snapshot()
  });
  const candidate = { ...JSON.parse(h.json), revision: revision + 20 };
  expect(saves.importAttempt(JSON.stringify(candidate))).toEqual({ ok: false, message: 'attemptRevision' });
  source.setItem.mockImplementation(write);
  saves.flush();
  expect(JSON.parse(saves.exportAttempt('test')!)).toMatchObject({
    revision: revision + 1, snapshot: target.engine.snapshot()
  });
  h.saves.dispose();
});


it.each(['fresh', 'sectionI', 'onBreak', 'sectionII', 'finished'] as const)(
  'reopens legacy %s bytes from snapshots and portable exports, keeping clocks and work', phase => {
    const read = (kind: 'snapshot' | 'export') => readFileSync(
      new URL(`./fixtures/legacy-85bd3ebb/${phase}.${kind}.json`, import.meta.url), 'utf8');
    const raw = read('snapshot');
    const json = read('export');
    const fixture = JSON.parse(raw) as AttemptSnapshot;
    const key = 'apcy:v1:attempt:demo';
    const source = local();
    source.raw.set(key, raw);
    const fromDisk = harness(full.pack, new FakeClock(fixture.attempt.lastObservedNow));
    const disk = attachStorage(fromDisk.engine, createLocalStorage(source));
    expect(disk.resume('demo').ok).toBe(true);
    expect(fromDisk.engine.snapshot()).toEqual(fixture);
    expect(JSON.parse(source.getItem(key)!).snapshot).toEqual(fixture);

    expect(disk.exportAttempt('demo')).toBe(json);
    expect(JSON.parse(json)).toMatchObject({ version: 1, examHash: full.pack.exam_hash, snapshot: fixture });
    const fromFile = harness(full.pack, new FakeClock(fixture.attempt.lastObservedNow));
    const portable = attachStorage(fromFile.engine, createMemoryStorage());
    expect(portable.importAttempt(json).ok).toBe(true);
    expect(portable.resume('demo').ok).toBe(true);
    expect(fromFile.engine.snapshot()).toEqual(fixture);
    expect(portable.exportAttempt('demo')).toBe(json);
  });
