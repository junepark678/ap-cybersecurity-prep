import { describe, expect, it } from 'vitest';
import type { AttemptSnapshot, PracticeOptions } from '../../engine';
import { formTitle } from '../../content/exam-catalogue';
import { entryFor, readRepoJson } from '../../content/test-support';
import { t, text } from '../../text/catalogue';
import { FakeClock, FIXTURE_EPOCH, practice } from '../../testing/session-fixtures';
import { full, harness, mini } from '../../testing/session-support';
import { formatClock, homeModel, previewAttempt, resolveSelection, type AttemptEntry } from './model';

const minute = 60_000;
const fullEntry = { ...entryFor(readRepoJson('exams/fixtures/fx-full/package.json')), order: 2 };
const miniEntry = { ...entryFor(readRepoJson('exams/fixtures/fx-mini/package.json')), order: 1 };
const packages = (id: string) => (id === 'fx-full' ? full.pack : id === 'fx-mini' ? mini.pack : undefined);
const formatDate = (epoch: number) => `at ${epoch}`;

type Step = (h: ReturnType<typeof harness>) => void;
/** A record as the engine saves it on exit: started with `options`, then `steps`, then exited home. */
function record(id: string, steps: Step[] = [], options: PracticeOptions = practice, pack = full.pack, start = FIXTURE_EPOCH): AttemptSnapshot {
  const h = harness(pack, new FakeClock(start));
  h.deps.newId = () => id;
  h.setup(options);
  for (const step of steps) step(h);
  const phase = h.phase().kind;
  if (phase !== 'finished' && phase !== 'home') h.send({ type: 'exitToHome', confirmed: true });
  if (phase === 'finished') h.send({ type: 'exitToHome' });
  return h.engine.snapshot() as AttemptSnapshot;
}
const begin: Step = h => h.send({ type: 'beginSection' });
const wait = (ms: number): Step => h => h.advance(ms);
const endSection: Step = h => h.end();
const skip: Step = h => h.send({ type: 'skipBreak' });
const ready = (snapshot: AttemptSnapshot): AttemptEntry => ({ id: snapshot.attempt.id, status: 'ready', snapshot });
const preview = (snapshot: AttemptSnapshot, at: number) => previewAttempt(snapshot, at, packages(snapshot.attempt.examId)!);

describe('where a stored attempt stands (DEC-29 and the B3.1 exit ruling)', () => {
  it('counts a running section down while the attempt is closed, to the second', () => {
    const away = record('a', [begin, wait(10 * minute + 500)]);
    const exitAt = away.attempt.lastObservedNow;
    const left = away.attempt.sections.I.remainingSeconds!;
    expect(preview(away, exitAt)).toEqual({ kind: 'section', section: 'I', remainingSeconds: left });
    expect(preview(away, exitAt + 3 * minute)).toEqual({ kind: 'section', section: 'I', remainingSeconds: left - 180 });
    // A clock moved backwards never adds time (ADR 0001 section 6).
    expect(preview(away, exitAt - 10 * minute)).toEqual({ kind: 'section', section: 'I', remainingSeconds: left });
  });

  it('applies Section I expiry while closed: the break counts from the deadline, then waits at zero', () => {
    const away = record('b', [begin]);
    const deadline = FIXTURE_EPOCH + full.pack.section1.minutes * minute;
    expect(preview(away, deadline + 4 * minute)).toEqual({ kind: 'break', remainingSeconds: 6 * 60 });
    expect(preview(away, deadline + 12 * minute)).toEqual({ kind: 'breakOver' });
    expect(away.phase).toEqual({ kind: 'question', section: 'I', index: 0 });
  });

  it('reports a Section II that expired while closed as time up, and a finished sitting as finished', () => {
    const second = record('c', [begin, endSection, skip]);
    const start = second.attempt.lastObservedNow;
    expect(preview(second, start + full.pack.section2.minutes * minute)).toEqual({ kind: 'timeUp' });
    const done = record('d', [begin, endSection, skip, endSection]);
    expect(preview(done, done.attempt.lastObservedNow + 5 * minute)).toEqual({ kind: 'finished' });
  });

  it('shows the intro as not started and an untimed section without a clock', () => {
    expect(preview(record('e'), FIXTURE_EPOCH + 30 * minute)).toEqual({ kind: 'intro' });
    const untimed = record('f', [begin], { ...practice, timing: 'untimed' });
    expect(preview(untimed, FIXTURE_EPOCH + 500 * minute)).toEqual({ kind: 'section', section: 'I', remainingSeconds: null });
  });

  it('warns only for clocks still running after reconciliation, including a newly started break', () => {
    const entries = [record('first', [begin]), record('second', [begin, endSection, skip])].map(ready);
    const deadline = FIXTURE_EPOCH + full.pack.section1.minutes * minute;
    const warnings = (now: number) => homeModel({ exams: [fullEntry], entries, packages, now })
      .unfinished.filter(row => row.clockRunning).map(row => row.id);
    expect(warnings(FIXTURE_EPOCH)).toEqual(['first', 'second']);
    expect(warnings(deadline + 4 * minute)).toEqual(['first']);
    expect(warnings(deadline + 10 * minute)).toEqual([]);
  });

  it('formats clocks as DEC-22 does', () => {
    expect([formatClock(5400), formatClock(3600), formatClock(3599), formatClock(7), formatClock(0)]).toEqual(['90:00', '60:00', '59:59', '0:07', '0:00']);
  });
});

describe('the home model', () => {
  const intro = record('intro', [], practice, mini.pack, FIXTURE_EPOCH + 1000);
  const running = record('running', [begin, wait(5 * minute)], practice, full.pack, FIXTURE_EPOCH + 2000);
  const untimed = record('untimed', [begin], { ...practice, timing: 'untimed' }, full.pack, FIXTURE_EPOCH + 3000);
  const old = record('old', [begin, endSection, skip, endSection], practice, mini.pack, FIXTURE_EPOCH);
  const late = record('late', [begin, endSection, skip, endSection], { ...practice, timing: 'extended', extendedMinutes: { I: 12, II: 15 } }, mini.pack, FIXTURE_EPOCH + 9000);
  const now = FIXTURE_EPOCH + 6 * minute;

  it('lists unfinished attempts latest first with Resume facts, the clock warning and no score', () => {
    const model = homeModel({ exams: [fullEntry, miniEntry], entries: [intro, running, untimed, old, late].map(ready), packages, now, formatDate });
    expect(model.unfinished.map(row => row.id)).toEqual(['running', 'untimed', 'intro']);
    const [first, second, third] = model.unfinished;
    expect(first).toEqual({
      id: 'running', examId: 'fx-full', form: fullEntry.title, name: 'Robin', timing: text.timingStandard,
      status: `${text.sectionI}, ${formatClock(running.attempt.sections.I.remainingSeconds! - (now - running.attempt.lastObservedNow) / 1000)} left`,
      lastObserved: running.attempt.lastObservedNow, lastActive: `at ${running.attempt.lastObservedNow}`,
      finished: false, clockRunning: true, conflicts: 0
    });
    expect([second.status, second.timing, second.clockRunning]).toEqual([`${text.sectionI}, untimed`, text.timingUntimed, false]);
    expect([third.status, third.clockRunning]).toEqual([text.attemptIntro, false]);
    expect(JSON.stringify(model)).not.toMatch(/composite|score|%/i);
  });

  it('gives each exam a card in catalogue order with its status and its finished attempts', () => {
    const model = homeModel({ exams: [fullEntry, miniEntry], entries: [intro, running, old, late].map(ready), packages, now, formatDate });
    expect(model.exams.map(card => [card.id, card.status, card.statusText])).toEqual([
      ['fx-mini', 'inProgress', `In progress: ${text.attemptIntro}`],
      ['fx-full', 'inProgress', `In progress: ${model.unfinished[0].status}`],
    ]);
    expect(model.exams[0].finished.map(row => [row.id, row.status, row.timing])).toEqual([['late', text.attemptFinished, text.timingExtended], ['old', text.attemptFinished, text.timingStandard]]);
    const completed = homeModel({ exams: [fullEntry, miniEntry], entries: [old, late].map(ready), packages, now, formatDate });
    expect(completed.exams.map(card => [card.status, card.statusText])).toEqual([
      ['completed', `Completed, last active at ${late.attempt.lastObservedNow}`], ['notStarted', text.examNotStarted]
    ]);
    expect(completed.unfinished).toEqual([]);
  });

  it('lists records that cannot be opened with their status and never previews them', () => {
    const entries: AttemptEntry[] = [
      { id: 'broken', status: 'unreadable' },
      { id: 'changed', status: 'examChanged', examId: 'fx-full' },
      { id: 'stranger', status: 'unknownExam', examId: 'exam-9', conflicts: 2 },
      { id: 'failed', status: 'unknownExam', examId: 'fx-mini' },
      { id: 'copied', status: 'unreadable', conflicts: 1 },
    ];
    const model = homeModel({ exams: [fullEntry, miniEntry], entries, packages, failedExams: new Set(['fx-mini']), now, formatDate });
    // Readable records of another build keep a recovery export, and so does a superseded copy whose record is gone.
    expect(model.problems).toEqual([
      { id: 'broken', form: text.recordUnknownForm, reason: text.recordUnreadable, conflicts: 0, exportable: false },
      { id: 'changed', form: fullEntry.title, reason: `This attempt was made with a different version of ${fullEntry.title}.`, conflicts: 0, exportable: true },
      { id: 'stranger', form: text.recordUnknownForm, reason: text.recordUnknownExam, conflicts: 2, exportable: true },
      { id: 'failed', form: miniEntry.title, reason: text.recordExamFailed, conflicts: 0, exportable: true },
      { id: 'copied', form: text.recordUnknownForm, reason: text.recordUnreadable, conflicts: 1, exportable: true },
    ]);
    expect(model.unfinished).toEqual([]);
    expect(model.exams.every(card => card.status === 'notStarted')).toBe(true);
  });

  it('names released forms Practice Exam N and keeps fixture names (R14)', () => {
    const released = [1, 2, 3, 4, 5].map(number => ({ ...fullEntry, id: `exam-${number}`, title: 'Anything at all', order: number }));
    expect(released.map(formTitle)).toEqual(['Practice Exam 1', 'Practice Exam 2', 'Practice Exam 3', 'Practice Exam 4', 'Practice Exam 5']);
    expect([formTitle(fullEntry), formTitle(miniEntry)]).toEqual(['Fixture exam, full', 'Fixture exam, mini']);
    const model = homeModel({ exams: [...released].reverse(), entries: [], packages, now, formatDate });
    expect(model.exams.map(card => card.title)).toEqual(released.map(formTitle));
  });
});

describe('program, edition and form as separate choices (#341)', () => {
  const second = { ...miniEntry, order: 3, program: 'second', program_title: 'Second Program', number: 1 };
  const first = { ...fullEntry, number: 1 };

  it('groups the cards by program and edition, each program with its own Practice Exam 1', () => {
    const model = homeModel({ exams: [first, second], entries: [], packages, now: FIXTURE_EPOCH });
    expect(model.programs.map(program => [program.id, program.title, program.editions.map(edition => edition.exams.map(exam => [exam.id, exam.title, exam.name]))]))
      .toEqual([
        ['cyber', text.programLegacy, [[['fx-full', 'Practice Exam 1', 'Cybersecurity: Practice Exam 1']]]],
        ['second', 'Second Program', [[['fx-mini', 'Practice Exam 1', 'Second Program: Practice Exam 1']]]],
      ]);
  });

  it('names each attempt with its own program\'s form', () => {
    const done = record('done', [begin, endSection, skip, endSection], practice, mini.pack);
    const model = homeModel({ exams: [first, second], entries: [ready(done)], packages, now: FIXTURE_EPOCH });
    const card = model.programs[1].editions[0].exams[0];
    expect(card.finished.map(row => row.form)).toEqual(['Second Program: Practice Exam 1']);
  });

  it('keeps a one-program catalogue\'s names as they were', () => {
    const model = homeModel({ exams: [fullEntry, miniEntry], entries: [], packages, now: FIXTURE_EPOCH });
    expect(model.programs).toHaveLength(1);
    expect(model.exams.map(exam => exam.name)).toEqual(model.exams.map(exam => exam.title));
  });

  it('lists versioned forms after the legacy forms of their program, with their saved attempts to resume (#435)', () => {
    const plans = [
      { id: 'plan-a', title: 'Versioned A', program: 'cyber', edition: '1', sections: 4, attempts: [{ id: 'a2', number: 2 }, { id: 'a1', number: 1 }] },
      { id: 'plan-b', title: 'Versioned B', program: 'cyber', edition: '1', number: 7, sections: 1, attempts: [] },
      { id: 'plan-c', title: 'Versioned C', program: 'cyber', edition: '1', attempts: [{ id: 'c1', number: 1 }] },
    ];
    const model = homeModel({ exams: [fullEntry, miniEntry], entries: [], packages, now: FIXTURE_EPOCH, plans });
    expect(model.programs).toHaveLength(1);
    expect(model.programs[0].editions[0].exams.map(exam => exam.id)).toEqual(['fx-mini', 'fx-full', 'plan-a', 'plan-b', 'plan-c']);
    const [a, b, c] = model.exams.slice(2);
    expect([a, b, c].map(card => [card.title, card.name, card.questions, card.status, card.statusText])).toEqual([
      ['Versioned A', 'Versioned A', 'Versioned form in 4 sections', 'inProgress', '2 attempts saved on this device'],
      ['Practice Exam 7', 'Practice Exam 7', 'Versioned form in 1 section', 'notStarted', text.examNotStarted],
      ['Versioned C', 'Versioned C', text.planCardKind, 'inProgress', '1 attempt saved on this device'],
    ]);
    expect(a.plan!.attempts).toEqual([{ id: 'a2', label: 'Resume Versioned A (2)' }, { id: 'a1', label: 'Resume Versioned A (1)' }]);
    expect([a, b, c].every(card => card.finished.length === 0)).toBe(true);
    expect(fullEntry.title).toBe(model.exams.find(exam => exam.id === 'fx-full')!.name);
  });

  it('says a memory-only window keeps a versioned form\'s attempts only while it is open, never on this device (#435)', () => {
    const plans = [
      { id: 'plan-a', title: 'Versioned A', program: 'cyber', edition: '1', attempts: [{ id: 'a1', number: 1 }], memoryOnly: true },
      { id: 'plan-b', title: 'Versioned B', program: 'cyber', edition: '1', attempts: [{ id: 'b1', number: 2 }, { id: 'b2', number: 3 }], memoryOnly: true },
      { id: 'plan-c', title: 'Versioned C', program: 'cyber', edition: '1', attempts: [], memoryOnly: true },
    ];
    const model = homeModel({ exams: [fullEntry], entries: [], packages, now: FIXTURE_EPOCH, plans });
    const [a, b, c] = model.exams.slice(1);
    expect([a.statusText, b.statusText, c.statusText]).toEqual([text.planCardMemoryOne, t('planCardMemorySome', { count: 2 }), text.examNotStarted]);
    for (const card of [a, b]) expect(card.statusText).not.toMatch(/on this device/);
    const saved = homeModel({ exams: [fullEntry], entries: [], packages, now: FIXTURE_EPOCH, plans: plans.map(plan => ({ ...plan, memoryOnly: false })) });
    expect(saved.exams.slice(1, 3).map(card => card.statusText)).toEqual([text.planCardOne, t('planCardSome', { count: 2 })]);
  });

  it('puts a versioned form of a new program or edition last, named by its program and edition there (#435)', () => {
    const plans = [
      { id: 'plan-new', title: 'Form N', program: 'newer', edition: '2026', edition_title: 'Edition 2026', attempts: [] },
      { id: 'plan-titled', title: 'Form T', program: 'titled', program_title: 'Titled Program', edition: '1', attempts: [] },
      { id: 'plan-cyber-2', title: 'Form 2', program: 'cyber', edition: '2', attempts: [] },
    ];
    const model = homeModel({ exams: [fullEntry], entries: [], packages, now: FIXTURE_EPOCH, plans });
    expect(model.programs.map(program => [program.id, program.title, program.editions.map(edition => [edition.id, edition.title, edition.exams.map(exam => exam.name)])]))
      .toEqual([
        ['cyber', text.programLegacy, [['1', 'Edition 1', ['Fixture exam, full']], ['2', 'Edition 2', ['Cybersecurity, Edition 2: Form 2']]]],
        ['newer', 'newer', [['2026', 'Edition 2026', ['newer: Form N']]]],
        ['titled', 'Titled Program', [['1', 'Edition 1', ['Titled Program: Form T']]]],
      ]);
  });

  it('resolves the selection: the one asked for, the program of a focused exam, else the first', () => {
    const { programs } = homeModel({ exams: [first, second], entries: [], packages, now: FIXTURE_EPOCH });
    expect(resolveSelection(programs, null)).toEqual({ program: 'cyber', edition: '1' });
    expect(resolveSelection(programs, { program: 'second', edition: '1' })).toEqual({ program: 'second', edition: '1' });
    expect(resolveSelection(programs, { program: 'gone', edition: '9' })).toEqual({ program: 'cyber', edition: '1' });
    expect(resolveSelection(programs, { program: 'cyber', edition: '1' }, 'fx-mini')).toEqual({ program: 'second', edition: '1' });
    expect(resolveSelection([], null)).toBeNull();
  });
});
