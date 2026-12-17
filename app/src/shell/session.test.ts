import { describe, expect, it } from 'vitest';
import { createEngine, type Snapshot } from '../engine';
import { attachStorage, createLocalStorage, createMemoryStorage, browserDependencies } from '../storage';
import { local } from '../testing/local-storage';
import { entryFor, readRepoJson } from '../content/test-support';
import type { ExamDataLoader } from '../content/loader';
import type { CatalogueEntry } from '../content/types';
import { FakeClock, practice } from '../testing/session-fixtures';
import { full, harness, mini } from '../testing/session-support';
import { createWindowSession, type SessionHost } from './session';
import { startTicker, TICK_MS, type TickerHost } from './ticker';

const fullEntry = { ...entryFor(readRepoJson('exams/fixtures/fx-full/package.json')), order: 1 };
const miniEntry = entryFor(readRepoJson('exams/fixtures/fx-mini/package.json'));

/** A stored record of a sitting at `index` (or on the review page, or still at the intro), written by the engine. */
function sitting(id: string, at: number | 'review' | 'intro', clock = new FakeClock(), pack = full.pack, exit = false): Snapshot {
  const engine = createEngine({ clock, newId: () => id, getQuestions: exam => (exam === pack.exam ? pack : undefined) });
  const send = (command: Parameters<typeof engine.dispatch>[0]) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(result.reason); };
  send({ type: 'openSetup', examId: pack.exam });
  send({ type: 'startAttempt', studentName: 'Robin', options: practice });
  if (at !== 'intro') send({ type: 'beginSection' });
  if (typeof at === 'number' && at) send({ type: 'goToQuestion', index: at });
  if (at === 'review') send({ type: 'openReview' });
  if (exit) send({ type: 'exitToHome', confirmed: true });
  return engine.snapshot();
}

/** A finished fx-full sitting with two explicit judgments, saved as the engine saves Results (finished). */
function finished(clock = new FakeClock()) {
  const h = harness(full.pack, clock);
  h.start('II');
  h.end();
  h.send({ type: 'openResults', answers: full.answers });
  const criteria = Object.keys(h.engine.getState().attempt!.results!.criteria);
  h.send({ type: 'scoreCriterion', criterion: criteria[0], value: 1 });
  h.send({ type: 'scoreCriterion', criterion: criteria[1], value: 0 });
  h.send({ type: 'exitToHome' });
  return { record: h.engine.snapshot(), criteria };
}

function storeWith(...records: Snapshot[]) {
  const store = createMemoryStorage();
  for (const record of records) expect(store.write(record)).toEqual({ ok: true });
  return store;
}

function loaderOf(log: string[] = []) {
  const released: string[] = [];
  const loader: ExamDataLoader = {
    questions: async entry => { log.push(entry.id); return entry.id === full.pack.exam ? full.pack : mini.pack; },
    answers: async entry => { log.push(`${entry.id}/answers`); return full.answers; },
    releaseAnswers: entry => { released.push(entry.id); },
  };
  return { loader, log, released };
}

function open(store = createMemoryStorage(), clock = new FakeClock(), host: Partial<SessionHost> = {}, exams: CatalogueEntry[] = [miniEntry, fullEntry]) {
  const { loader, log, released } = loaderOf();
  const downloads: string[] = [];
  const session = createWindowSession(exams, {
    store, loader, download: json => downloads.push(json), dependencies: get => ({ ...browserDependencies(get), clock }), ...host
  });
  return { session, store, clock, log, released, downloads };
}

describe('the window session', () => {
  it('opens at home with nothing reopened, and loads only the questions stored attempts name', async () => {
    const clock = new FakeClock();
    const { session, log } = open(storeWith(sitting('kept', 4, clock)), clock);
    expect(session.engine.getState()).toMatchObject({ phase: { kind: 'home' }, attempt: null });
    expect(session.exams.map(exam => exam.id)).toEqual(['fx-mini', 'fx-full']);
    expect(session.attempts()).toMatchObject([{ id: 'kept', status: 'unknownExam', examId: 'fx-full', snapshot: undefined }]);
    await session.prepare();
    expect(log).toEqual(['fx-full']);
    const [row] = session.attempts();
    expect(row.status).toBe('ready');
    expect(row.snapshot?.phase).toEqual({ kind: 'question', section: 'I', index: 4 });
    expect(session.engine.getState().phase.kind).toBe('home');
    session.dispose();
  });

  it('resumes only on request, at the stored question, with the time that ran while it was closed (DEC-29)', async () => {
    const clock = new FakeClock();
    const record = sitting('away', 6, clock, full.pack, true);
    const left = record.attempt!.sections.I.remainingSeconds!;
    const { session, store } = open(storeWith(record), clock);
    await session.prepare();
    clock.advance(3 * 60_000);
    expect(session.resume('away')).toEqual({ ok: true });
    const { phase, attempt } = session.engine.getState();
    expect(phase).toEqual({ kind: 'question', section: 'I', index: 6 });
    expect(attempt!.sections.I.remainingSeconds).toBe(left - 180);
    expect((store.read('away') as Snapshot).attempt!.lastObservedNow).toBe(clock.time);
    session.dispose();
  });

  it('starts a new attempt from setup with the chosen options and keeps the earlier one', async () => {
    const clock = new FakeClock();
    const { session, store } = open(storeWith(sitting('earlier', 2, clock, full.pack, true)), clock, { dependencies: get => ({ ...browserDependencies(get), clock, newId: () => 'fresh' }) });
    await session.ensureQuestions(fullEntry);
    expect(session.engine.dispatch({ type: 'openSetup', examId: 'fx-full' })).toEqual({ ok: true });
    const options = { timing: 'extended', extendedMinutes: { I: 135, II: 90 }, allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' } as const;
    expect(session.engine.dispatch({ type: 'startAttempt', studentName: 'Sam', options })).toEqual({ ok: true });
    expect((store.read('fresh') as Snapshot).attempt).toMatchObject({ studentName: 'Sam', options });
    expect(store.list()).toEqual(['earlier', 'fresh']);
    session.dispose();
  });

  it('remembers what home should focus after setup or a sitting returns there', async () => {
    const clock = new FakeClock();
    const { session } = open(storeWith(sitting('back', 1, clock)), clock);
    await session.prepare();
    session.engine.dispatch({ type: 'openSetup', examId: 'fx-full' });
    session.engine.dispatch({ type: 'cancelSetup' });
    expect(session.returnFocus()).toEqual({ kind: 'choose', id: 'fx-full' });
    session.resume('back');
    session.engine.dispatch({ type: 'exitToHome', confirmed: true });
    expect(session.returnFocus()).toEqual({ kind: 'attempt', id: 'back' });
    session.dispose();
  });

  it('resumes a Section II sitting into the frame phase it left (#82)', async () => {
    const clock = new FakeClock(7_000);
    const h = harness(full.pack, clock);
    h.start('II');
    h.send({ type: 'exitToHome', confirmed: true });
    const { session } = open(storeWith(h.engine.snapshot()), clock);
    await session.prepare();
    expect(session.resume('test', { examId: 'fx-full', examHash: fullEntry.hash, record: session.attempts()[0].identity })).toEqual({ ok: true });
    expect(session.engine.getState().phase).toEqual({ kind: 'question', section: 'II', index: 0 });
    session.dispose();
  });

  it('opens only the exact attempt and exam build Home listed', async () => {
    const clock = new FakeClock();
    const { session } = open(storeWith(sitting('exact', 2, clock, full.pack, true)), clock);
    await session.prepare();
    const record = session.attempts()[0].identity;
    expect(session.resume('exact', { examId: 'fx-full', examHash: 'f'.repeat(64), record })).toEqual({ ok: false, reason: 'wrongPhase' });
    expect(session.resume('exact', { examId: 'fx-mini', examHash: fullEntry.hash, record })).toEqual({ ok: false, reason: 'wrongPhase' });
    expect(session.engine.getState().phase.kind).toBe('home');
    expect(session.resume('exact', { examId: 'fx-full', examHash: fullEntry.hash, record })).toEqual({ ok: true });
    expect(session.engine.getState().attempt?.id).toBe('exact');
    session.dispose();
  });

  it.each(['legacy', 'saved'])('rejects a replaced %s row before Resume and Delete, even without a storage event', async kind => {
    const source = local();
    const key = 'apcy:v1:attempt:test';
    const wrap = (snapshot: Snapshot, digit: string) => JSON.stringify(kind === 'legacy' ? snapshot :
      { revision: 5, writerId: 'same', recordId: digit.repeat(32), snapshot });
    source.raw.set(key, wrap(sitting('test', 1), 'a'));
    const { session } = open(createLocalStorage(source));
    await session.prepare();
    const [row] = session.attempts();
    const replacement = wrap(sitting('test', kind === 'legacy' ? 2 : 1), 'b');
    source.raw.set(key, replacement);
    expect(session.resume('test', { examId: fullEntry.id, examHash: fullEntry.hash, record: row.identity }).ok).toBe(false);
    expect(session.deleteAttempt(row.identity)).toBe(false);
    expect(session.engine.getState().phase.kind).toBe('home');
    expect(source.getItem(key)).toBe(replacement);
    session.dispose();
  });

  it('follows newer progress within one lifetime for Resume but requires fresh consent to delete', async () => {
    const store = storeWith(sitting('test', 1));
    const { session, downloads } = open(store);
    await session.prepare();
    const [row] = session.attempts();
    expect(store.write(sitting('test', 2))).toEqual({ ok: true });
    row.file!.download();
    expect(JSON.parse(downloads[0])).toMatchObject({ revision: 1, snapshot: { phase: { index: 1 } } });
    expect(session.deleteAttempt(row.identity)).toBe(false);
    expect(session.resume('test', { examId: fullEntry.id, examHash: fullEntry.hash, record: row.identity }).ok).toBe(true);
    expect(session.engine.getState().phase).toMatchObject({ kind: 'question', index: 2 });
    session.dispose();
  });

  it.each(['before request', 'while loading'])('checks Results identity %s and leaves a replacement untouched', async when => {
    const { record } = finished();
    const store = storeWith(record);
    const { loader, log, released } = loaderOf();
    const { session } = open(store, new FakeClock(), { loader });
    await session.prepare();
    const [row] = session.attempts();
    const replace = () => {
      expect(store.reset('test', row.identity.raw!)).toEqual({ ok: true });
      expect(store.write(when === 'before request' ? sitting('test', 1) : record)).toEqual({ ok: true });
    };
    const load = loader.answers;
    if (when === 'before request') replace();
    else loader.answers = exam => { replace(); return load(exam); };
    expect(await session.openResults('test', { examId: fullEntry.id, examHash: fullEntry.hash, record: row.identity }))
      .toMatchObject({ ok: false });
    expect(log).toEqual(when === 'before request' ? ['fx-full'] : ['fx-full', 'fx-full/answers']);
    expect(released).toEqual(when === 'before request' ? [] : ['fx-full']);
    expect(store.inspect('test')).toMatchObject({ stamp: { revision: 1 } });
    expect(session.engine.getState().phase.kind).toBe('home');
    session.dispose();
  });

  it.each(['finished', 'Results'])('leaves the owner alone when the listed attempt became %s in its window', async state => {
    const source = local();
    const owner = harness();
    const saves = attachStorage(owner.engine, createLocalStorage(source));
    owner.start();
    const clock = owner.clock;
    const { session } = open(createLocalStorage(source), clock as FakeClock);
    await session.prepare();
    const [listed] = session.attempts();
    expect(listed.snapshot?.phase.kind).toBe('question');
    owner.end();
    owner.send({ type: 'skipBreak' });
    owner.end();
    if (state === 'Results') owner.send({ type: 'openResults', answers: full.answers });
    saves.flush();
    const saved = source.getItem('apcy:v1:attempt:test');
    expect(session.resume('test', { examId: 'fx-full', examHash: fullEntry.hash, record: listed.identity })).toEqual({ ok: false, reason: 'wrongPhase' });
    expect(source.getItem('apcy:v1:attempt:test')).toBe(saved);
    saves.visibilityLost();
    expect(owner.engine.getState().readOnly).toBe(false);
    saves.dispose();
    session.dispose();
  });

  it('reports a five-minute warning only when the resume itself crossed it (DEC-24)', async () => {
    const clock = new FakeClock();
    const record = sitting('late', 3, clock, full.pack, true);
    const left = record.attempt!.sections.I.remainingSeconds!;
    const { session } = open(storeWith(record), clock);
    await session.prepare();
    clock.advance((left - 290) * 1000);
    expect(session.resume('late', { examId: 'fx-full', examHash: fullEntry.hash, record: session.attempts()[0].identity })).toEqual({ ok: true });
    expect(session.engine.getState().attempt!.sections.I.remainingSeconds).toBe(290);
    expect(session.takeRestoreWarning()).toBe(true);
    expect(session.takeRestoreWarning()).toBe(false);
    session.engine.dispatch({ type: 'exitToHome', confirmed: true });
    clock.advance(5_000);
    expect(session.resume('late', { examId: 'fx-full', examHash: fullEntry.hash, record: session.attempts()[0].identity })).toEqual({ ok: true });
    expect(session.takeRestoreWarning()).toBe(false);
    session.dispose();
  });

  it('exports a readable record of a changed or missing exam with its original identity, for recovery', async () => {
    const clock = new FakeClock();
    const changed = sitting('changed', 1, clock);
    changed.attempt!.examHash = 'f'.repeat(64);
    const stranger = sitting('stranger', 2, clock, { ...full.pack, exam: 'exam-9' });
    const { session, downloads } = open(storeWith(changed, stranger), clock);
    await session.prepare();
    for (const row of session.attempts()) row.file!.download();
    const [first, second] = downloads.map(json => JSON.parse(json));
    expect(first).toMatchObject({ examId: 'fx-full', examHash: 'f'.repeat(64), snapshot: { attempt: { id: 'changed' } } });
    expect(second).toMatchObject({ examId: 'exam-9', snapshot: { attempt: { id: 'stranger', studentName: 'Robin' } } });
    expect(session.resume('changed')).toMatchObject({ ok: false });
    session.dispose();
  });

  it('keeps a superseded copy exportable after another window takes the attempt and deletes it', async () => {
    const source = local();
    const clock = new FakeClock();
    const kept: string[] = [];
    const ids = () => ({ dependencies: (get: Parameters<typeof browserDependencies>[0]) => ({ ...browserDependencies(get), clock, newId: () => 'copy' }) });
    const first = open(createLocalStorage(source), clock, { ...ids(), download: json => kept.push(json) }).session;
    await first.ensureQuestions(fullEntry);
    first.engine.dispatch({ type: 'openSetup', examId: 'fx-full' });
    first.engine.dispatch({ type: 'startAttempt', studentName: 'Kim', options: practice });
    first.engine.dispatch({ type: 'beginSection' });
    first.saves.flush();
    const second = open(createLocalStorage(source), clock, ids()).session;
    await second.prepare();
    expect(second.resume('copy', { examId: 'fx-full', examHash: fullEntry.hash, record: second.attempts()[0].identity })).toEqual({ ok: true });
    first.engine.dispatch({ type: 'goToQuestion', index: 3 });
    first.saves.flush();
    expect(first.engine.getState().readOnly).toBe(true);
    second.engine.dispatch({ type: 'exitToHome', confirmed: true });
    expect(second.deleteAttempt(second.attempts()[0].identity)).toBe(true);
    first.engine.dispatch({ type: 'exitToHome', confirmed: true });
    expect(first.attempts()).toEqual([expect.objectContaining({ id: 'copy', status: 'unreadable', conflicts: 1, examId: 'fx-full' })]);
    expect(first.attempts()[0].file).toBeUndefined();
    first.attempts()[0].copies[0].download();
    expect(JSON.parse(kept[0]).snapshot.phase).toMatchObject({ section: 'I', index: 3 });
    first.dispose();
    second.dispose();
  });

  it('offers all preserved copies in order after repeated takeovers, separately from the owner', async () => {
    const source = local();
    const store = createLocalStorage(source);
    expect(store.write(sitting('test', 0)).ok).toBe(true);
    const { session, downloads } = open(store);
    const other = open(createLocalStorage(source)).session;
    await Promise.all([session.prepare(), other.prepare()]);
    expect(session.resume('test').ok).toBe(true);
    for (const option of ['A', 'B'] as const) {
      expect(session.engine.dispatch({ type: 'selectOption', question: 1, option }).ok).toBe(true);
      expect(other.resume('test').ok).toBe(true);
      expect(other.engine.dispatch({ type: 'exitToHome', confirmed: true }).ok).toBe(true);
      session.saves.visibilityLost();
      expect(session.engine.getState().readOnly).toBe(true);
      expect(session.continueHere().ok).toBe(true);
    }
    expect(session.engine.dispatch({ type: 'exitToHome', confirmed: true }).ok).toBe(true);
    const [row] = session.attempts();
    expect(row.copies.map(copy => copy.copy)).toEqual([1, 2]);
    for (const copy of row.copies) copy.download();
    expect(downloads).toEqual(session.saves.exportConflicts('test'));
    row.file!.download();
    expect(downloads.map(json => JSON.parse(json).snapshot.attempt.questions[1].selected)).toEqual(['A', 'B', null]);
    session.dispose();
    other.dispose();
  });

  it('lists unreadable, changed and unmatched records and refuses to open them', async () => {
    const clock = new FakeClock();
    const changed = sitting('changed', 1, clock);
    changed.attempt!.examHash = 'f'.repeat(64);
    const stranger = sitting('stranger', 1, clock, { ...full.pack, exam: 'exam-9' });
    const store = storeWith(changed, stranger);
    const raw = new Map<string, string>([['apcy:v1:attempt:broken', '{not json']]);
    const original = store.list.bind(store);
    store.list = () => [...original(), 'broken'].sort();
    store.inspect = (inspect => (id: string) => raw.has('apcy:v1:attempt:' + id)
      ? { status: 'unreadable' as const, raw: raw.get('apcy:v1:attempt:' + id)! } : inspect(id))(store.inspect.bind(store));
    const { session } = open(store, clock);
    await session.prepare();
    const rows = Object.fromEntries(session.attempts().map(row => [row.id, [row.status, row.examId]]));
    expect(rows).toEqual({ broken: ['unreadable', undefined], changed: ['examChanged', 'fx-full'], stranger: ['unknownExam', 'exam-9'] });
    for (const id of ['broken', 'changed', 'stranger']) expect(session.resume(id).ok).toBe(false);
    expect(session.engine.getState().phase.kind).toBe('home');
    session.dispose();
  });

  it('reports a saved completion independently of another failed attempt and keeps the Home warning', async () => {
    const clock = new FakeClock();
    const h = harness(full.pack, clock);
    h.start('II');
    const store = storeWith(sitting('earlier', 0, clock), h.engine.snapshot());
    const { session, log } = open(store, clock);
    await session.prepare();
    const write = store.write;
    store.write = (snapshot, ...rest) => snapshot.attempt?.id === 'earlier'
      ? { ok: false, error: 'quota' } : write(snapshot, ...rest);
    expect(session.resume('earlier').ok).toBe(true);
    expect(session.engine.dispatch({ type: 'exitToHome', confirmed: true }).ok).toBe(true);
    clock.advance(full.pack.section2.minutes * 60_000);
    expect(session.resume('test').ok).toBe(true);
    expect(session.saveStatus('test')).toBe('saved');
    expect(session.completionFile()).toBeUndefined();
    expect(store.read('test')?.phase.kind).toBe('finished');
    expect(session.engine.dispatch({ type: 'exitToHome' }).ok).toBe(true);
    expect(session.returnFocus()).toEqual({ kind: 'attempt', id: 'test' });
    expect(session.saveStatus()).toBe('failed');
    expect(session.saveStatus('earlier')).toBe('failed');
    expect(log).toEqual(['fx-full']);
    session.dispose();
  });

  it('pins recovery export to the failed completion and releases it after a successful retry', async () => {
    const clock = new FakeClock();
    const h = harness(full.pack, clock);
    h.start('II');
    const { session, store, downloads } = open(storeWith(h.engine.snapshot()), clock);
    await session.prepare();
    expect(session.resume('test').ok).toBe(true);
    expect(session.engine.dispatch({ type: 'openReview' }).ok).toBe(true);
    const write = store.write;
    store.write = () => ({ ok: false, error: 'quota' });
    expect(session.engine.dispatch({ type: 'endSection', confirmed: true }).ok).toBe(true);
    const locked = session.engine.snapshot();
    const file = session.completionFile();
    expect(file).toMatchObject({ id: 'test', name: 'Robin', examId: 'fx-full' });
    expect(session.saveStatus('test')).toBe('failed');
    expect(store.read('test')?.phase.kind).toBe('review');
    store.write = write;
    session.saves.flush();
    expect(session.saveStatus('test')).toBe('saved');
    expect(session.completionFile()).toBeUndefined();
    expect(store.read('test')).toEqual(locked);
    expect(session.engine.dispatch({ type: 'exitToHome' }).ok).toBe(true);
    file!.download();
    expect(JSON.parse(downloads[0])).toMatchObject({ revision: null, snapshot: locked, results: { decisions: {} } });
    session.dispose();
  });

  it('opens Results with answers loaded only then, and releases them on leaving', async () => {
    const clock = new FakeClock();
    const { record } = finished(clock);
    const { session, log, released } = open(storeWith(record), clock);
    await session.prepare();
    expect(log).toEqual(['fx-full']);
    expect(await session.openResults('test')).toEqual({ ok: true });
    expect(log).toEqual(['fx-full', 'fx-full/answers']);
    expect(session.engine.getState().phase.kind).toBe('results');
    expect(session.engine.dispatch({ type: 'exitToHome' })).toEqual({ ok: true });
    expect(released).toEqual(['fx-full']);
    session.dispose();
  });

  it('hands Results the checked answers only while it is open, and saves each judgment with the attempt (#95)', async () => {
    const clock = new FakeClock();
    const { record, criteria } = finished(clock);
    const { session, store } = open(storeWith(record), clock);
    await session.prepare();
    expect(session.resultsAnswers()).toBeNull();
    expect(await session.openResults('test')).toEqual({ ok: true });
    expect(session.resultsAnswers()).toBe(full.answers);
    expect(session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[2], value: 1 })).toEqual({ ok: true });
    session.saves.flush();
    expect(store.read('test')?.attempt?.decisions).toEqual({ [criteria[0]]: 1, [criteria[1]]: 0, [criteria[2]]: 1 });
    expect(store.read('test')?.phase).toEqual({ kind: 'finished' });
    expect(session.saveStatus('test')).toBe('saved');
    session.engine.dispatch({ type: 'exitToHome' });
    expect(session.resultsAnswers()).toBeNull();
    session.dispose();
  });

  it('keeps a judgment in memory when its save fails, and saves it on retry (#95, DEC-30)', async () => {
    const source = local();
    const clock = new FakeClock();
    const { record, criteria } = finished(clock);
    expect(createLocalStorage(source).write(record).ok).toBe(true);
    const { session } = open(createLocalStorage(source), clock);
    await session.prepare();
    expect(await session.openResults('test')).toEqual({ ok: true });
    const write = source.setItem.getMockImplementation()!;
    source.setItem.mockImplementation(() => { throw new DOMException('full', 'QuotaExceededError'); });
    session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[3], value: 0 });
    session.saves.flush();
    expect(session.saveStatus('test')).toBe('failed');
    expect(session.engine.getState().attempt!.decisions[criteria[3]]).toBe(0);
    const stored = () => JSON.parse(source.getItem('apcy:v1:attempt:test')!).snapshot.attempt.decisions;
    expect(stored()[criteria[3]]).toBeUndefined();
    const file = session.attempts()[0].file!;
    expect(file.id).toBe('test');
    source.setItem.mockImplementation(write);
    session.saves.flush();
    expect(session.saveStatus('test')).toBe('saved');
    expect(stored()[criteria[3]]).toBe(0);
    session.dispose();
  });

  it('exports the open Results with pending judgments even if the same ID now lists a different student (#95)', async () => {
    const clock = new FakeClock();
    const { record, criteria } = finished(clock);
    const source = local();
    const key = 'apcy:v1:attempt:test';
    expect(createLocalStorage(source).write(record).ok).toBe(true);
    const { session, downloads } = open(createLocalStorage(source), clock);
    await session.prepare();
    expect(await session.openResults('test')).toEqual({ ok: true });
    source.setItem.mockImplementationOnce(() => { throw new DOMException('full', 'QuotaExceededError'); });
    session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[2], value: 1 });
    session.saves.flush();
    expect(session.saveStatus('test')).toBe('failed');

    const replacement = finished(clock).record;
    replacement.attempt!.studentName = 'Morgan';
    source.raw.set(key, JSON.stringify(replacement));
    expect(session.attempts()[0].file?.name).toBe('Morgan');
    session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[1], value: null });
    const file = session.completionFile()!;
    const locked = session.engine.snapshot();
    expect(file.name).toBe('Robin');
    expect(locked.attempt?.decisions).toEqual({ [criteria[0]]: 1, [criteria[2]]: 1 });
    session.saves.checkOwnership();
    expect(session.engine.getState().readOnly).toBe(true);
    file.download();
    const exported = JSON.parse(downloads[0]);
    expect(exported.snapshot).toEqual(locked);
    expect(exported.results).toEqual({ decisions: locked.attempt!.decisions });
    expect(exported.revision).toBeNull();
    expect(source.getItem(key)).toBe(JSON.stringify(replacement));
    session.dispose();
  });

  it('keeps the checked answers and read-only Results through a refused claim and a successful retry (#95)', async () => {
    const source = local();
    const clock = new FakeClock();
    const { record, criteria } = finished(clock);
    expect(createLocalStorage(source).write(record).ok).toBe(true);
    const first = open(createLocalStorage(source), clock);
    const second = open(createLocalStorage(source), clock);
    await Promise.all([first.session.prepare(), second.session.prepare()]);
    expect(await first.session.openResults('test')).toEqual({ ok: true });
    expect(await second.session.openResults('test')).toEqual({ ok: true });
    expect(second.session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[5], value: 1 }).ok).toBe(true);
    second.session.saves.flush();
    first.session.saves.visibilityLost();
    expect(first.session.engine.getState().readOnly).toBe(true);
    expect(first.session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[6], value: 1 })).toEqual({ ok: false, reason: 'readOnly' });
    const stored = source.getItem('apcy:v1:attempt:test');
    source.setItem.mockImplementationOnce(() => { throw new DOMException('full', 'QuotaExceededError'); });
    expect(first.session.continueHere()).toEqual({ ok: false, reason: 'readOnly' });
    expect(first.session.engine.getState()).toMatchObject({ phase: { kind: 'results' }, readOnly: true });
    expect(first.session.resultsAnswers()).toBe(full.answers);
    expect(first.released).toEqual([]);
    expect(source.getItem('apcy:v1:attempt:test')).toBe(stored);
    expect(second.session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[1], value: null }).ok).toBe(true);
    second.session.saves.flush();
    expect(first.session.continueHere()).toEqual({ ok: true });
    const state = first.session.engine.getState();
    expect(state.phase.kind).toBe('results');
    expect(state.readOnly).toBe(false);
    expect(state.attempt!.results!.criteria[criteria[5]]).toBe(1);
    expect(state.attempt!.results!.criteria[criteria[1]]).toBeNull();
    expect(state.attempt!.results).toEqual(second.session.engine.getState().attempt!.results);
    expect(first.session.resultsAnswers()).toBe(full.answers);
    expect(first.released).toEqual([]);
    expect(first.session.engine.dispatch({ type: 'scoreCriterion', criterion: criteria[6], value: 0 }).ok).toBe(true);
    first.session.engine.dispatch({ type: 'exitToHome' });
    expect(first.released).toEqual(['fx-full']);
    first.session.dispose();
    second.session.dispose();
  });

  it('keeps the locked work and stays home when the answers cannot be used', async () => {
    const clock = new FakeClock();
    const { record } = finished(clock);
    const failing = loaderOf();
    failing.loader.answers = async () => { throw new Error('The answers could not be checked.'); };
    const { session, store } = open(storeWith(record), clock, { loader: failing.loader });
    await session.prepare();
    expect(await session.openResults('test')).toEqual({ ok: false, detail: 'The answers could not be checked.' });
    expect(session.engine.getState().phase.kind).toBe('home');
    expect(store.read('test')).toEqual(record);
    const wrong = loaderOf();
    wrong.loader.answers = async () => ({ ...full.answers, keys: [] }) as unknown as typeof full.answers;
    const second = open(storeWith(record), clock, { loader: wrong.loader });
    await second.session.prepare();
    expect(await second.session.openResults('test')).toMatchObject({ ok: false });
    expect(second.session.engine.getState().phase.kind).toBe('home');
    expect(wrong.released).toEqual(['fx-full']);
    session.dispose();
    second.session.dispose();
  });

  it('exports, deletes and imports a finished attempt back with its judgments', async () => {
    const clock = new FakeClock();
    const { record } = finished(clock);
    const { session, store, downloads } = open(storeWith(record), clock);
    await session.prepare();
    const [listed] = session.attempts();
    listed.file!.download();
    expect(session.deleteAttempt(listed.identity)).toBe(true);
    expect(store.list()).toEqual([]);
    expect(session.attempts()).toEqual([]);
    expect(await session.importAttempt(downloads[0])).toEqual({ kind: 'done', id: 'test', memoryOnly: false });
    expect(store.read('test')).toEqual(record);
    expect(Object.keys(record.attempt!.decisions)).toHaveLength(2);
    expect(await session.openResults('test')).toEqual({ ok: true });
    session.dispose();
  });

  it('asks before replacing a saved attempt with a newer file and refuses an older one', async () => {
    const clock = new FakeClock();
    const { session, store, downloads } = open(storeWith(sitting('same', 1, clock, full.pack, true)), clock);
    await session.prepare();
    session.attempts()[0].file!.download();
    expect(await session.importAttempt(downloads[0])).toEqual({ kind: 'error', message: 'This file does not have a newer revision than the saved attempt.' });
    const file = JSON.parse(downloads[0]);
    file.revision += 1;
    const asked = await session.importAttempt(JSON.stringify(file));
    expect(asked).toMatchObject({ kind: 'confirm', message: 'Replace the saved attempt with this file?' });
    expect(asked.kind === 'confirm' && await asked.replace()).toEqual({ kind: 'done', id: 'same', memoryOnly: false });
    expect(store.revision('same')).toBe(file.revision);
    expect(await session.importAttempt('{not json')).toEqual({ kind: 'error', message: 'This file does not contain a readable practice attempt.' });
    session.dispose();
  });

  it('runs a sitting in memory when storage is unavailable', async () => {
    const clock = new FakeClock();
    const blocked = createMemoryStorage();
    Object.assign(blocked, { available: false, write: () => ({ ok: false, error: 'unavailable' }) });
    const { session } = open(blocked, clock, { dependencies: get => ({ ...browserDependencies(get), clock, newId: () => 'memory' }) });
    expect(session.storageAvailable).toBe(false);
    expect(session.saveStatus()).toBe('unavailable');
    await session.ensureQuestions(miniEntry);
    session.engine.dispatch({ type: 'openSetup', examId: 'fx-mini' });
    session.engine.dispatch({ type: 'startAttempt', studentName: 'Kim', options: practice });
    session.engine.dispatch({ type: 'beginSection' });
    session.engine.dispatch({ type: 'exitToHome', confirmed: true });
    expect(session.attempts().map(row => [row.id, row.status])).toEqual([['memory', 'ready']]);
    expect(session.resume('memory')).toEqual({ ok: true });
    expect(session.engine.getState().attempt?.studentName).toBe('Kim');
    session.dispose();
  });
});

describe('the ticker', () => {
  function fakeHost() {
    const intervals: { callback: () => void; ms: number }[] = [];
    const host: TickerHost = {
      setInterval: (callback, ms) => intervals.push({ callback, ms }),
      clearInterval: () => { intervals.length = 0; },
    };
    return { host, intervals };
  }

  it('ticks every 250 ms and stops cleanly', () => {
    const clock = new FakeClock();
    const engine = createEngine({ clock, newId: () => 't', getQuestions: () => full.pack });
    engine.restore(sitting('t', 0, clock));
    const fake = fakeHost();
    const stop = startTicker(engine, fake.host);
    expect(fake.intervals.map(i => i.ms)).toEqual([TICK_MS]);
    const before = engine.getState().attempt!.sections.I.remainingSeconds!;
    clock.advance(2_000);
    fake.intervals[0].callback();
    expect(engine.getState().attempt!.sections.I.remainingSeconds).toBe(before - 2);
    stop();
    expect(fake.intervals).toEqual([]);
  });
});
