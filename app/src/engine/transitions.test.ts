// Every row of the transition and guard tables in docs/app/session.md, by id. session-doc.test.ts
// fails if a row of the document has no test here.
import { describe, expect, it } from 'vitest';
import { MINUTE, SECOND, harness } from '../testing/engine-harness';
import type { Command, ResponseDoc } from './types';

const doc = (text: string): ResponseDoc => ({ v: 1, paragraphs: [{ indent: 0, runs: [{ text, marks: [] }] }] });
const refused = (result: { ok: boolean; reason?: string }) => (result.ok ? 'accepted' : result.reason);

describe('transitions', () => {
  it('T01 home → setup on openSetup', () => {
    const h = harness();
    h.ok({ type: 'openSetup', examId: 'fx-full' });
    expect(h.engine.getState().phase).toEqual({ kind: 'setup', examId: 'fx-full' });
  });

  it('T02 setup → home on cancelSetup', () => {
    const h = harness().toSetup();
    h.ok({ type: 'cancelSetup' });
    expect(h.phase()).toBe('home');
  });

  it('T03 setup → sectionIntro on startAttempt, with a trimmed name and merged options', () => {
    const h = harness().toSetup();
    h.ok({ type: 'startAttempt', studentName: '  Ada  ', options: { breakMinutes: 5 } });
    const a = h.engine.getState().attempt!;
    expect(h.phase()).toBe('sectionIntro');
    expect(a.studentName).toBe('Ada');
    expect(a.options).toEqual({ timing: 'standard', extendedFactor: 1.5, allowEarlyEnd: true, breakMinutes: 5, clockOnExit: 'runs' });
    expect(a.sections.I.status).toBe('notStarted');
    expect(a.sections.I.remainingSeconds).toBe(90 * 60);
  });

  it('T04 sectionIntro → question I 0 on beginSection; the clock starts now with its full duration', () => {
    const h = harness().toIntro();
    h.clock.advance(7 * MINUTE); // time on the intro is not counted
    h.ok({ type: 'beginSection' });
    const s = h.engine.getState().attempt!.sections.I;
    expect(h.phase()).toBe('question I 0');
    expect(s.timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + 90 * MINUTE });
    expect(h.remaining('I')).toBe(5400);
    expect(h.seen('sectionStarted')).toEqual([{ type: 'sectionStarted', section: 'I', deadline: h.clock.now() + 90 * MINUTE }]);
  });

  it('T05 question s i → question s i+1 on next, in both sections', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'next' });
    expect(h.phase()).toBe('question I 1');
    expect(h.last('positionChanged')).toEqual({ type: 'positionChanged', section: 'I', index: 1 });
    const two = harness().toSectionTwo();
    two.ok({ type: 'next' });
    expect(two.phase()).toBe('question II 1');
  });

  it('T06 last question → review on next, in both sections, with the clock still running', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'goToQuestion', index: 59 });
    h.ok({ type: 'next' });
    expect(h.phase()).toBe('review I');
    expect(h.engine.getState().attempt!.sections.I.status).toBe('running');
    const two = harness().toSectionTwo();
    two.ok({ type: 'goToQuestion', index: 4 });
    two.ok({ type: 'next' });
    expect(two.phase()).toBe('review II');
  });

  it('T07 question s i → question s i-1 on back', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'goToQuestion', index: 5 });
    h.ok({ type: 'back' });
    expect(h.phase()).toBe('question I 4');
  });

  it('T08 review → last question on back', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    h.ok({ type: 'back' });
    expect(h.phase()).toBe('question I 59');
    const two = harness().toSectionTwo();
    two.ok({ type: 'openReview' });
    two.ok({ type: 'back' });
    expect(two.phase()).toBe('question II 4');
  });

  it('T09 goToQuestion jumps from a question or from review, and repeating it changes nothing', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'goToQuestion', index: 30 });
    expect(h.phase()).toBe('question I 30');
    expect(h.ok({ type: 'goToQuestion', index: 30 })).toEqual({ ok: true, changed: false });
    h.ok({ type: 'openReview' });
    h.ok({ type: 'goToQuestion', index: 2 });
    expect(h.phase()).toBe('question I 2');
    expect(h.engine.getState().attempt!.sections.I.index).toBe(2);
  });

  it('T10 question → review on openReview; repeated on review it changes nothing', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    expect(h.phase()).toBe('review I');
    expect(h.ok({ type: 'openReview' })).toEqual({ ok: true, changed: false });
  });

  it('T11 review I → break on a confirmed early end, anchored at the confirmation instant', () => {
    const h = harness().toSectionOne();
    h.clock.advance(20 * MINUTE);
    h.ok({ type: 'openReview' });
    h.clock.advance(MINUTE);
    const at = h.clock.now();
    h.ok({ type: 'endSection', confirmed: true });
    const a = h.engine.getState().attempt!;
    expect(h.phase()).toBe('break');
    expect(a.sections.I).toMatchObject({ status: 'ended', endedBy: 'student', endedAt: at });
    expect(a.break).toMatchObject({ anchor: at, deadline: at + 10 * MINUTE, ended: false, remainingSeconds: 600 });
  });

  it('T12 review II → finished on a confirmed early end', () => {
    const h = harness().toSectionTwo();
    h.ok({ type: 'openReview' });
    h.ok({ type: 'endSection', confirmed: true });
    expect(h.phase()).toBe('finished');
    expect(h.engine.getState().attempt!.sections.II).toMatchObject({ status: 'ended', endedBy: 'student' });
  });

  it('T13 question or review → unscheduledBreak, remembering the screen', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'startUnscheduledBreak' });
    expect(h.phase()).toBe('unscheduledBreak I question');
    const r = harness().toSectionTwo();
    r.ok({ type: 'openReview' });
    r.ok({ type: 'startUnscheduledBreak' });
    expect(r.phase()).toBe('unscheduledBreak II review');
  });

  it('T14 unscheduledBreak → the same question, part or review page; the clock ran throughout', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'goToQuestion', index: 17 });
    h.ok({ type: 'startUnscheduledBreak' });
    h.clock.advance(4 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.remaining('I')).toBe(86 * 60);
    h.ok({ type: 'endUnscheduledBreak' });
    expect(h.phase()).toBe('question I 17');
    const r = harness().toSectionTwo();
    r.ok({ type: 'openReview' });
    r.ok({ type: 'startUnscheduledBreak' });
    r.ok({ type: 'endUnscheduledBreak' });
    expect(r.phase()).toBe('review II');
  });

  it('T15 Section I deadline → break from a question, the review page and an unscheduled break, anchored at the deadline', () => {
    for (const setup of ['question', 'review', 'unscheduledBreak'] as const) {
      const h = harness().toSectionOne();
      const deadline = h.clock.now() + 90 * MINUTE;
      if (setup !== 'question') h.ok({ type: 'openReview' });
      if (setup === 'unscheduledBreak') h.ok({ type: 'startUnscheduledBreak' });
      h.clock.set(deadline + 42 * SECOND); // observed late
      h.ok({ type: 'tick' });
      const a = h.engine.getState().attempt!;
      expect(h.phase()).toBe('break');
      expect(a.sections.I).toMatchObject({ status: 'ended', endedBy: 'timeUp', endedAt: deadline });
      expect(a.break).toMatchObject({ anchor: deadline, deadline: deadline + 10 * MINUTE, remainingSeconds: 600 - 42 });
      expect(h.seen('timeUp')).toEqual([{ type: 'timeUp', section: 'I' }]);
      expect(h.last('phaseChanged')).toMatchObject({ cause: 'timeUp', to: { kind: 'break', ended: false } });
    }
  });

  it('T16 break clock reaches zero → break ended; Section II does not start', () => {
    const h = harness().toBreakByTimeUp();
    h.clock.advance(10 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('break ended');
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(0);
    expect(h.seen('breakEnded')).toHaveLength(1);
    h.clock.advance(30 * MINUTE);
    h.ok({ type: 'tick' });
    expect(h.phase()).toBe('break ended');
    expect(h.engine.getState().attempt!.sections.II.status).toBe('notStarted');
  });

  it('T17 skipBreak → question II 0 at once, while the break runs and after it ended', () => {
    for (const late of [false, true]) {
      const h = harness().toBreakByTimeUp();
      h.clock.advance(late ? 15 * MINUTE : 30 * SECOND);
      h.ok({ type: 'skipBreak' });
      const a = h.engine.getState().attempt!;
      expect(h.phase()).toBe('question II 0');
      expect(a.sections.II.timer).toEqual({ mode: 'deadline', deadline: h.clock.now() + 60 * MINUTE });
      expect(a.break.resolution).toBe('skipped');
      expect(h.remaining('II')).toBe(3600);
    }
  });

  it('T18 resumeAfterBreak after the break ended → question II 0 with the full clock', () => {
    const h = harness().toBreakByTimeUp();
    h.clock.advance(12 * MINUTE);
    h.ok({ type: 'resumeAfterBreak' });
    expect(h.phase()).toBe('question II 0');
    expect(h.engine.getState().attempt!.break.resolution).toBe('resumed');
    expect(h.remaining('II')).toBe(3600);
  });

  it('T19 Section II deadline → finished from a part, the review page and an unscheduled break', () => {
    for (const setup of ['question', 'review', 'unscheduledBreak'] as const) {
      const h = harness().toSectionTwo();
      const deadline = h.clock.now() + 60 * MINUTE;
      if (setup !== 'question') h.ok({ type: 'openReview' });
      if (setup === 'unscheduledBreak') h.ok({ type: 'startUnscheduledBreak' });
      h.clock.set(deadline);
      h.ok({ type: 'tick' });
      expect(h.phase()).toBe('finished');
      expect(h.engine.getState().attempt!.sections.II).toMatchObject({ status: 'ended', endedBy: 'timeUp', endedAt: deadline });
      expect(h.last('timeUp')).toEqual({ type: 'timeUp', section: 'II' });
    }
  });

  it('T20 exitToHome from the intro, a question or review saves and closes; the clock keeps running', () => {
    for (const where of ['intro', 'question', 'review'] as const) {
      const h = where === 'intro' ? harness().toIntro() : harness().toSectionOne();
      if (where === 'review') h.ok({ type: 'openReview' });
      const before = h.engine.snapshot()!;
      h.ok({ type: 'exitToHome' });
      expect(h.phase()).toBe('home');
      expect(h.engine.getState().attempt).toBeNull();
      const flush = h.last('flushRequired')!;
      expect(flush.reason).toBe('exit');
      expect(flush.snapshot.sections.I.timer).toEqual(before.sections.I.timer);
      expect(flush.snapshot.phase).toEqual(before.phase);
    }
  });

  it('T20 exitToHome with clockOnExit freezes stores the remaining time and resumes it later', () => {
    const h = harness().toSectionOne({ clockOnExit: 'freezes' });
    h.clock.advance(30 * MINUTE);
    h.ok({ type: 'exitToHome' });
    const saved = h.last('flushRequired')!.snapshot;
    expect(saved.sections.I.timer).toEqual({ mode: 'frozen', remainingMs: 60 * MINUTE });
    h.clock.advance(3 * 60 * MINUTE);
    expect(h.engine.restore(saved)).toEqual({ ok: true, changed: true });
    expect(h.phase()).toBe('question I 0');
    expect(h.remaining('I')).toBe(3600);
  });

  it('T21 exitToHome from finished or results saves and closes, dropping the answers', () => {
    const h = harness().toFinished();
    h.ok({ type: 'exitToHome' });
    expect(h.phase()).toBe('home');
    expect(h.last('flushRequired')!.snapshot.phase).toEqual({ kind: 'finished' });
    const r = harness().toFinished();
    r.ok({ type: 'openResults', answers: r.answers });
    r.ok({ type: 'exitToHome' });
    const saved = r.last('flushRequired')!.snapshot;
    expect(saved.phase).toEqual({ kind: 'finished' });
    expect(JSON.stringify(saved)).not.toContain('"key"');
    expect(r.engine.getState().attempt).toBeNull();
  });

  it('T22 finished → results on openResults', () => {
    const h = harness().toFinished();
    h.ok({ type: 'openResults', answers: h.answers });
    expect(h.phase()).toBe('results');
    expect(h.engine.getState().attempt!.results!.mcq.total).toBe(60);
  });

  it('T23 restore opens the stored phase from home or setup, and an unscheduled break reopens its screen', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'goToQuestion', index: 8 });
    h.ok({ type: 'startUnscheduledBreak' });
    const saved = h.engine.snapshot()!;
    const fromHome = h.twin();
    expect(fromHome.engine.restore(saved)).toEqual({ ok: true, changed: true });
    expect(fromHome.phase()).toBe('question I 8');
    expect(fromHome.seen('phaseChanged')[0]).toMatchObject({ cause: 'restore', from: { kind: 'home' } });
    const fromSetup = h.twin().toSetup();
    fromSetup.engine.restore(saved);
    expect(fromSetup.phase()).toBe('question I 8');
  });

  it('T24 continueHere restores the newest record and clears read-only', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'selectOption', question: 1, option: 'C' });
    const newest = h.engine.snapshot()!;
    const other = h.twin().toSectionOne();
    other.ok({ type: 'setReadOnly', readOnly: true });
    other.ok({ type: 'continueHere', snapshot: newest });
    expect(other.engine.getState().readOnly).toBe(false);
    expect(other.engine.getState().attempt!.questions['1'].selected).toBe('C');
    expect(other.seen('readOnlyChanged').map((e) => e.readOnly)).toEqual([true, false]);
  });

  it('T25 setReadOnly keeps the phase and refuses other commands', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'setReadOnly', readOnly: true });
    expect(h.phase()).toBe('question I 0');
    expect(refused(h.send({ type: 'next' }))).toBe('readOnly');
    expect(h.ok({ type: 'setReadOnly', readOnly: true })).toEqual({ ok: true, changed: false });
  });
});

describe('one-way rule', () => {
  const every: Command[] = [
    { type: 'openSetup', examId: 'fx-full' }, { type: 'cancelSetup' }, { type: 'startAttempt', studentName: 'X' },
    { type: 'beginSection' }, { type: 'goToQuestion', index: 0 }, { type: 'goToQuestion', index: 59 }, { type: 'next' },
    { type: 'back' }, { type: 'openReview' }, { type: 'endSection', confirmed: true }, { type: 'selectOption', question: 1, option: 'A' },
    { type: 'clearOption', question: 1 }, { type: 'setEliminated', question: 1, option: 'A', eliminated: true },
    { type: 'setMarked', question: 1, marked: true }, { type: 'setAnnotations', scope: 'q:1', payload: {} },
    { type: 'setResponse', part: 'A', doc: doc('x') }, { type: 'setTimerHidden', hidden: true }, { type: 'dismissFiveMinuteNotice' },
    { type: 'setPref', key: 'eliminatorMode', value: true }, { type: 'startUnscheduledBreak' }, { type: 'endUnscheduledBreak' },
    { type: 'skipBreak' }, { type: 'resumeAfterBreak' }, { type: 'tick' }
  ];

  it('no command from any Section II phase, finished or results reaches a Section I phase', () => {
    const starts: [string, (h: ReturnType<typeof harness>) => void][] = [
      ['question II', (h) => h.toSectionTwo()],
      ['review II', (h) => { h.toSectionTwo().ok({ type: 'openReview' }); }],
      ['unscheduledBreak II', (h) => { h.toSectionTwo().ok({ type: 'startUnscheduledBreak' }); }],
      ['finished', (h) => h.toFinished()],
      ['results', (h) => { h.toFinished().ok({ type: 'openResults', answers: h.answers }); }]
    ];
    for (const [, start] of starts) {
      for (const command of every) {
        const h = harness();
        start(h);
        h.send(command);
        const p = h.engine.getState().phase;
        expect(p.kind === 'sectionIntro' || ('section' in p && p.section === 'I') || p.kind === 'break').toBe(false);
        expect(h.engine.getState().attempt!.sections.I.status).toBe('ended');
      }
    }
  });
});

describe('guards', () => {
  it('G01 openSetup off home → wrongPhase', () => {
    expect(refused(harness().toSetup().send({ type: 'openSetup', examId: 'fx-full' }))).toBe('wrongPhase');
  });
  it('G02 openSetup for an exam that is not loaded → invalidPayload', () => {
    expect(refused(harness().send({ type: 'openSetup', examId: 'nope' }))).toBe('invalidPayload');
  });
  it('G03 cancelSetup off setup → wrongPhase', () => {
    expect(refused(harness().send({ type: 'cancelSetup' }))).toBe('wrongPhase');
    expect(refused(harness().toIntro().send({ type: 'cancelSetup' }))).toBe('wrongPhase');
  });
  it('G04 startAttempt off setup → wrongPhase', () => {
    expect(refused(harness().send({ type: 'startAttempt', studentName: 'X' }))).toBe('wrongPhase');
    expect(refused(harness().toIntro().send({ type: 'startAttempt', studentName: 'X' }))).toBe('wrongPhase');
  });
  it('G05 startAttempt with a blank name → invalidPayload', () => {
    for (const studentName of ['', '   ', '\t\n']) expect(refused(harness().toSetup().send({ type: 'startAttempt', studentName }))).toBe('invalidPayload');
  });
  it('G06 startAttempt with an option out of range → invalidPayload', () => {
    const bad = [{ breakMinutes: -1 }, { breakMinutes: 61 }, { breakMinutes: 2.5 }, { timing: 'slow' }, { extendedFactor: 1 },
      { extendedFactor: 4 }, { allowEarlyEnd: 'yes' }, { clockOnExit: 'stops' }, { colour: 'red' }];
    for (const options of bad) {
      expect(refused(harness().toSetup().send({ type: 'startAttempt', studentName: 'X', options } as unknown as Command))).toBe('invalidPayload');
    }
  });
  it('G07 beginSection off sectionIntro → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'beginSection' }))).toBe('wrongPhase');
    expect(refused(harness().toBreakByTimeUp().send({ type: 'beginSection' }))).toBe('wrongPhase');
  });
  it('G08 next off a question → wrongPhase', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'next' }))).toBe('wrongPhase');
    expect(refused(harness().toIntro().send({ type: 'next' }))).toBe('wrongPhase');
  });
  it('G09 back on the first question or part → outOfRange', () => {
    expect(refused(harness().toSectionOne().send({ type: 'back' }))).toBe('outOfRange');
    expect(refused(harness().toSectionTwo().send({ type: 'back' }))).toBe('outOfRange');
  });
  it('G10 back off a question or review → wrongPhase', () => {
    expect(refused(harness().toBreakByTimeUp().send({ type: 'back' }))).toBe('wrongPhase');
  });
  it('G11 goToQuestion off a question or review → wrongPhase', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'startUnscheduledBreak' });
    expect(refused(h.send({ type: 'goToQuestion', index: 1 }))).toBe('wrongPhase');
  });
  it('G12 goToQuestion outside the section → outOfRange', () => {
    expect(refused(harness().toSectionOne().send({ type: 'goToQuestion', index: 60 }))).toBe('outOfRange');
    expect(refused(harness().toSectionOne().send({ type: 'goToQuestion', index: -1 }))).toBe('outOfRange');
    expect(refused(harness().toSectionTwo().send({ type: 'goToQuestion', index: 5 }))).toBe('outOfRange');
  });
  it('G13 goToQuestion with a fractional index → invalidPayload', () => {
    expect(refused(harness().toSectionOne().send({ type: 'goToQuestion', index: 1.5 }))).toBe('invalidPayload');
  });
  it('G14 openReview off a question or review → wrongPhase', () => {
    expect(refused(harness().toIntro().send({ type: 'openReview' }))).toBe('wrongPhase');
  });
  it('G15 endSection off review → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'endSection', confirmed: true }))).toBe('wrongPhase');
    expect(refused(harness().toSectionTwo().send({ type: 'endSection', confirmed: true }))).toBe('wrongPhase');
  });
  it('G16 endSection when practice mode is off on a timed sitting → notAllowedByOptions; untimed always allows it', () => {
    const h = harness().toSectionOne({ allowEarlyEnd: false });
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'endSection', confirmed: true }))).toBe('notAllowedByOptions');
    const u = harness().toSectionOne({ allowEarlyEnd: false, timing: 'untimed' });
    u.ok({ type: 'openReview' });
    u.ok({ type: 'endSection', confirmed: true });
    expect(u.phase()).toBe('break');
  });
  it('G17 endSection without confirmation → needsConfirmation', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'endSection', confirmed: false }))).toBe('needsConfirmation');
    expect(refused(h.send({ type: 'endSection' } as unknown as Command))).toBe('needsConfirmation');
  });
  it('G18 startUnscheduledBreak off a question or review → wrongPhase', () => {
    expect(refused(harness().toBreakByTimeUp().send({ type: 'startUnscheduledBreak' }))).toBe('wrongPhase');
    expect(refused(harness().toIntro().send({ type: 'startUnscheduledBreak' }))).toBe('wrongPhase');
  });
  it('G19 endUnscheduledBreak off an unscheduled break → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'endUnscheduledBreak' }))).toBe('wrongPhase');
  });
  it('G20 resumeAfterBreak while the break clock runs → wrongPhase', () => {
    const h = harness().toBreakByTimeUp();
    h.clock.advance(10 * MINUTE - 1);
    expect(refused(h.send({ type: 'resumeAfterBreak' }))).toBe('wrongPhase');
    expect(h.phase()).toBe('break');
  });
  it('G21 skipBreak and resumeAfterBreak before the break → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'skipBreak' }))).toBe('wrongPhase');
    expect(refused(harness().toSectionOne().send({ type: 'resumeAfterBreak' }))).toBe('wrongPhase');
    expect(refused(harness().send({ type: 'skipBreak' }))).toBe('wrongPhase');
  });
  it('G22 exitToHome from home, setup, the break or an unscheduled break → wrongPhase', () => {
    expect(refused(harness().send({ type: 'exitToHome' }))).toBe('wrongPhase');
    expect(refused(harness().toSetup().send({ type: 'exitToHome' }))).toBe('wrongPhase');
    expect(refused(harness().toBreakByTimeUp().send({ type: 'exitToHome' }))).toBe('wrongPhase');
    const u = harness().toSectionOne();
    u.ok({ type: 'startUnscheduledBreak' });
    expect(refused(u.send({ type: 'exitToHome' }))).toBe('wrongPhase');
  });
  it('G23 openResults off finished → wrongPhase', () => {
    const h = harness().toSectionTwo();
    expect(refused(h.send({ type: 'openResults', answers: h.answers }))).toBe('wrongPhase');
  });
  it('G24 openResults with answers of another exam → invalidPayload', () => {
    const h = harness().toFinished();
    const mini = harness('fx-mini');
    expect(refused(h.send({ type: 'openResults', answers: mini.answers }))).toBe('invalidPayload');
    expect(refused(h.send({ type: 'openResults', answers: null as never }))).toBe('invalidPayload');
  });
  it('G25 Section I answer tools after Section I ended → sectionLocked', () => {
    const h = harness().toBreakByTimeUp();
    for (const command of [{ type: 'selectOption', question: 1, option: 'A' }, { type: 'clearOption', question: 1 },
      { type: 'setEliminated', question: 1, option: 'A', eliminated: true }, { type: 'setMarked', question: 1, marked: true }] as Command[]) {
      expect(refused(h.send(command))).toBe('sectionLocked');
    }
  });
  it('G26 Section I answer tools off question I → wrongPhase', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'selectOption', question: 1, option: 'A' }))).toBe('wrongPhase');
    expect(refused(harness().toIntro().send({ type: 'setMarked', question: 1, marked: true }))).toBe('wrongPhase');
  });
  it('G27 a question number outside the exam → outOfRange', () => {
    const h = harness().toSectionOne();
    expect(refused(h.send({ type: 'selectOption', question: 61, option: 'A' }))).toBe('outOfRange');
    expect(refused(h.send({ type: 'setMarked', question: 0, marked: true }))).toBe('outOfRange');
  });
  it('G28 an option outside A to D, or a flag that is not boolean → invalidPayload', () => {
    const h = harness().toSectionOne();
    expect(refused(h.send({ type: 'selectOption', question: 1, option: 'E' } as unknown as Command))).toBe('invalidPayload');
    expect(refused(h.send({ type: 'setEliminated', question: 1, option: 'A', eliminated: 1 } as unknown as Command))).toBe('invalidPayload');
    expect(refused(h.send({ type: 'setMarked', question: 1, marked: 'yes' } as unknown as Command))).toBe('invalidPayload');
  });
  it('G29 setAnnotations off a question or part → wrongPhase', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'setAnnotations', scope: 'q:1', payload: {} }))).toBe('wrongPhase');
  });
  it('G30 setAnnotations with a bad scope or a payload that is not plain JSON → invalidPayload', () => {
    const h = harness().toSectionOne();
    const cyclic: Record<string, unknown> = {};
    cyclic.self = cyclic;
    for (const [scope, payload] of [['', {}], ['x'.repeat(257), {}], ['q:1', { f: () => 1 }], ['q:1', { n: Number.NaN }],
      ['q:1', cyclic], ['q:1', new Map()], ['q:1', undefined]] as [string, unknown][]) {
      expect(refused(h.send({ type: 'setAnnotations', scope, payload }))).toBe('invalidPayload');
    }
  });
  it('G31 setResponse after Section II ended → sectionLocked', () => {
    expect(refused(harness().toFinished().send({ type: 'setResponse', part: 'A', doc: doc('late') }))).toBe('sectionLocked');
  });
  it('G32 setResponse off question II → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'setResponse', part: 'A', doc: doc('x') }))).toBe('wrongPhase');
    const h = harness().toSectionTwo();
    h.ok({ type: 'openReview' });
    expect(refused(h.send({ type: 'setResponse', part: 'A', doc: doc('x') }))).toBe('wrongPhase');
  });
  it('G33 setResponse for a part letter not in the exam → outOfRange', () => {
    expect(refused(harness().toSectionTwo().send({ type: 'setResponse', part: 'F', doc: doc('x') }))).toBe('outOfRange');
  });
  it('G34 setResponse with an invalid or oversized document → invalidPayload', () => {
    const h = harness().toSectionTwo();
    const bad: unknown[] = [null, { v: 2, paragraphs: [] }, { v: 1, paragraphs: [{ indent: -1, runs: [] }] },
      { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'a', marks: ['bold', 'bold'] }] }] },
      { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'a', marks: ['strike'] }] }] },
      { v: 1, paragraphs: [{ indent: 0, runs: [{ text: 'a', marks: [], colour: 'red' }] }] },
      doc('x'.repeat(20_001))];
    for (const value of bad) expect(refused(h.send({ type: 'setResponse', part: 'A', doc: value as ResponseDoc }))).toBe('invalidPayload');
    expect(h.ok({ type: 'setResponse', part: 'A', doc: doc('x'.repeat(20_000)) }).ok).toBe(true);
  });
  it('G35 setTimerHidden off a question or review → wrongPhase', () => {
    expect(refused(harness().toIntro().send({ type: 'setTimerHidden', hidden: true }))).toBe('wrongPhase');
  });
  it('G36 setTimerHidden on an untimed sitting → notAllowedByOptions', () => {
    expect(refused(harness().toSectionOne({ timing: 'untimed' }).send({ type: 'setTimerHidden', hidden: true }))).toBe('notAllowedByOptions');
  });
  it('G37 hiding the timer in the five-minute state → timerForcedVisible', () => {
    const h = harness().toSectionOne();
    h.clock.advance(85 * MINUTE);
    expect(refused(h.send({ type: 'setTimerHidden', hidden: true }))).toBe('timerForcedVisible');
    expect(h.ok({ type: 'setTimerHidden', hidden: false })).toEqual({ ok: true, changed: false });
  });
  it('G38 dismissFiveMinuteNotice before the five-minute state → wrongPhase', () => {
    expect(refused(harness().toSectionOne().send({ type: 'dismissFiveMinuteNotice' }))).toBe('wrongPhase');
  });
  it('G39 setPref with no attempt, or on finished or results → wrongPhase', () => {
    expect(refused(harness().send({ type: 'setPref', key: 'lineReader', value: true }))).toBe('wrongPhase');
    expect(refused(harness().toFinished().send({ type: 'setPref', key: 'lineReader', value: true }))).toBe('wrongPhase');
  });
  it('G40 setPref eliminatorMode after Section I ended → sectionLocked', () => {
    expect(refused(harness().toSectionTwo().send({ type: 'setPref', key: 'eliminatorMode', value: true }))).toBe('sectionLocked');
  });
  it('G41 setPref with a value of the wrong type or a divider out of range → invalidPayload', () => {
    const h = harness().toSectionOne();
    for (const command of [{ key: 'lineReader', value: 1 }, { key: 'dividerRatio', value: 0.29 }, { key: 'dividerRatio', value: 0.71 },
      { key: 'dividerRatio', value: true }, { key: 'zoom', value: 1 }]) {
      expect(refused(h.send({ type: 'setPref', ...command } as unknown as Command))).toBe('invalidPayload');
    }
    expect(h.ok({ type: 'setPref', key: 'dividerRatio', value: 0.3 }).ok).toBe(true);
  });
  it('G42 scoreCriterion off results → wrongPhase', () => {
    expect(refused(harness().toFinished().send({ type: 'scoreCriterion', criterion: 'A/a-r1', value: 1 }))).toBe('wrongPhase');
  });
  it('G43 scoreCriterion for a criterion not in the answers → outOfRange', () => {
    const h = harness().toFinished();
    h.ok({ type: 'openResults', answers: h.answers });
    expect(refused(h.send({ type: 'scoreCriterion', criterion: 'A/zz', value: 1 }))).toBe('outOfRange');
  });
  it('G44 scoreCriterion with a value other than 0, 1 or null → invalidPayload', () => {
    const h = harness().toFinished();
    h.ok({ type: 'openResults', answers: h.answers });
    expect(refused(h.send({ type: 'scoreCriterion', criterion: 'A/a-r1', value: 2 } as unknown as Command))).toBe('invalidPayload');
  });
  it('G45 a time-sensitive command in the dispatch that crosses the deadline → timeExpired; earlier work is kept', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'selectOption', question: 1, option: 'B' });
    h.clock.advance(90 * MINUTE);
    expect(refused(h.send({ type: 'selectOption', question: 2, option: 'B' }))).toBe('timeExpired');
    expect(h.phase()).toBe('break');
    expect(h.engine.getState().attempt!.questions['1'].selected).toBe('B');
    expect(h.engine.getState().attempt!.questions['2']).toBeUndefined();
    const two = harness().toSectionTwo();
    two.ok({ type: 'setResponse', part: 'A', doc: doc('in time') });
    two.clock.advance(60 * MINUTE);
    expect(refused(two.send({ type: 'setResponse', part: 'A', doc: doc('too late') }))).toBe('timeExpired');
    expect(two.engine.getState().attempt!.responses.A).toEqual(doc('in time'));
    const review = harness().toSectionOne();
    review.ok({ type: 'openReview' });
    review.clock.advance(90 * MINUTE);
    expect(refused(review.send({ type: 'endSection', confirmed: true }))).toBe('timeExpired');
    expect(review.engine.getState().attempt!.sections.I.endedBy).toBe('timeUp');
  });
  it('G46 every command but tick, setReadOnly and continueHere while read-only → readOnly; restore too', () => {
    const h = harness().toSectionOne();
    h.ok({ type: 'setReadOnly', readOnly: true });
    for (const command of [{ type: 'selectOption', question: 1, option: 'A' }, { type: 'exitToHome' }, { type: 'next' }] as Command[]) {
      expect(refused(h.send(command))).toBe('readOnly');
    }
    expect(h.ok({ type: 'tick' }).ok).toBe(true);
    const home = harness();
    home.ok({ type: 'setReadOnly', readOnly: true });
    expect(refused(home.engine.restore(h.engine.snapshot()))).toBe('readOnly');
  });
  it('G47 continueHere when not read-only → wrongPhase', () => {
    const h = harness().toSectionOne();
    expect(refused(h.send({ type: 'continueHere', snapshot: h.engine.snapshot() }))).toBe('wrongPhase');
  });
  it('G48 restore of a malformed, other-version, unloaded or other-hash snapshot → invalidPayload', () => {
    const h = harness().toSectionOne();
    const good = h.engine.snapshot()!;
    const variants: unknown[] = [
      null, 'text', { ...good, version: 2 }, { ...good, format: 'other' }, { ...good, examId: 'nope' },
      { ...good, examHash: 'f'.repeat(64) }, { ...good, extra: 1 }, { ...good, studentName: ' ' },
      { ...good, questions: { 61: { selected: 'A', eliminated: [], marked: false } } },
      { ...good, questions: { 1: { selected: 'A', eliminated: ['A'], marked: false } } },
      { ...good, phase: { kind: 'question', section: 'I', index: 60 } },
      { ...good, phase: { kind: 'question', section: 'II', index: 0 } },
      { ...good, phase: { kind: 'results' } },
      { ...good, responses: { Z: doc('x') } },
      { ...good, sections: { ...good.sections, I: { ...good.sections.I, timer: null } } }
    ];
    for (const value of variants) expect(refused(h.twin().engine.restore(value))).toBe('invalidPayload');
    const onBreak = harness().toBreakByTimeUp().engine.snapshot()!;
    for (const value of [{ ...onBreak, phase: { kind: 'break', ended: true } }, { ...onBreak, break: { ...onBreak.break, resolution: 'skipped' } }]) {
      expect(refused(h.twin().engine.restore(value))).toBe('invalidPayload');
    }
    const ro = h.twin().toSectionOne();
    ro.ok({ type: 'setReadOnly', readOnly: true });
    expect(refused(ro.send({ type: 'continueHere', snapshot: { ...good, version: 9 } }))).toBe('invalidPayload');
    expect(ro.engine.getState().readOnly).toBe(true);
  });
  it('G49 restore while an attempt is open → wrongPhase', () => {
    const h = harness().toSectionOne();
    expect(refused(h.engine.restore(h.engine.snapshot()))).toBe('wrongPhase');
  });

  it('emits commandRejected for each refusal', () => {
    const h = harness();
    h.send({ type: 'next' });
    h.engine.restore(null);
    expect(h.seen('commandRejected')).toEqual([
      { type: 'commandRejected', command: 'next', reason: 'wrongPhase' },
      { type: 'commandRejected', command: 'restore', reason: 'invalidPayload' }
    ]);
  });
});
