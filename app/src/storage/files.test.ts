import { expect, it } from 'vitest';
import { local } from '../testing/local-storage';
import { full, harness } from '../testing/session-support';
import { response } from '../testing/session-fixtures';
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

it('exports pending work without revisions or answers and restores the identical snapshot after reset', () => {
  const { saves, send, json, snapshot, store } = example();
  expect(JSON.parse(json)).toEqual({
    format: 'apcy-attempt', version: 1, examId: full.pack.exam, examHash: full.pack.exam_hash, snapshot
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

it('includes finished decisions and any opened results, then recomputes scores without trusting the file', () => {
  const h = example();
  h.end();
  const ungraded = h.saves.exportAttempt('test')!;
  expect(JSON.parse(ungraded).results).toEqual({ decisions: {}, scores: null });
  h.send({ type: 'openResults', answers: full.answers });
  h.send({ type: 'scoreCriterion', criterion: 'A.a-r1', value: 1 });
  const file = JSON.parse(h.saves.exportAttempt('test')!);
  const scores = h.attempt().results;
  expect(file.results).toEqual({ decisions: { 'A.a-r1': 1 }, scores });
  expect(file.snapshot.attempt).not.toHaveProperty('results');
  expect(JSON.stringify(file)).not.toContain('"keys"');
  h.send({ type: 'exitToHome' });
  expect(h.saves.importAttempt(ungraded)).toEqual({ ok: false, message: 'attemptLocked' });
  file.results.scores.mcq.correct = 1;
  const other = harness();
  const saves = attachStorage(other.engine, createMemoryStorage());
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

it('waits for confirmation, compares again at replacement and gives a new local revision', () => {
  const h = example();
  const source = local();
  const saves = attachStorage(harness().engine, createLocalStorage(source));
  expect(saves.importAttempt(h.json).ok).toBe(true);
  const modified = JSON.parse(h.json);
  modified.snapshot.attempt.responses.A = response('replacement');
  const prompt = saves.importAttempt(JSON.stringify(modified));
  expect(prompt).toMatchObject({ ok: false, message: 'attemptConfirm', id: 'test' });
  expect(saves.read('test')).toEqual(h.snapshot);
  if (!('replace' in prompt)) throw new Error('expected confirmation');
  expect(prompt.replace().ok).toBe(true);
  expect(saves.read('test')).toEqual(modified.snapshot);
  expect(JSON.parse(source.getItem('apcy:v1:attempt:test')!).revision).toBe(2);
  const stale = saves.importAttempt(h.json);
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
