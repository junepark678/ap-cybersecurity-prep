// Snapshot, reload and restore, and the five UI fixtures.
import { describe, expect, it } from 'vitest';
import { MINUTE, SECOND, harness } from '../testing/engine-harness';
import { fixturePackage } from '../testing/exam-packages';
import { FIXTURE_NAMES, buildSnapshotFixtures, longResponse } from '../testing/fixtures';
import { snapshotProblem } from './validate';

/** A reload: the snapshot goes through JSON text, as storage keeps it. */
const reload = <T>(value: T): unknown => JSON.parse(JSON.stringify(value));

describe('snapshot and restore', () => {
  it('reproduces answers, marks, eliminations, annotations, responses, position and remaining time to the second', () => {
    const h = harness().toSectionOne();
    h.clock.advance(12 * MINUTE + 345);
    h.ok({ type: 'selectOption', question: 1, option: 'D' });
    h.ok({ type: 'setEliminated', question: 1, option: 'A', eliminated: true });
    h.ok({ type: 'setMarked', question: 2, marked: true });
    h.ok({ type: 'setEliminated', question: 3, option: 'C', eliminated: true });
    h.ok({ type: 'setAnnotations', scope: 'q:2:stem', payload: { items: [{ start: 1, end: 5, note: 'n' }] } });
    h.ok({ type: 'setPref', key: 'lineReader', value: true });
    h.ok({ type: 'setTimerHidden', hidden: true });
    h.ok({ type: 'goToQuestion', index: 41 });
    const before = h.engine.getState().attempt!;
    const twin = h.twin();
    expect(twin.engine.restore(reload(h.engine.snapshot()))).toEqual({ ok: true, changed: true });
    const after = twin.engine.getState().attempt!;
    expect(twin.phase()).toBe('question I 41');
    expect(after.questions).toEqual(before.questions);
    expect(after.annotations).toEqual(before.annotations);
    expect(after.prefs).toEqual(before.prefs);
    expect(after.sections.I).toEqual(before.sections.I);
    // 4679.655 s left rounds up to 4680.
    expect(after.sections.I.remainingSeconds).toBe(90 * 60 - 12 * 60);
    expect(twin.engine.snapshot()).toEqual(h.engine.snapshot());
  });

  it('reproduces Section II responses, part position and remaining time', () => {
    const h = harness().toSectionTwo();
    h.clock.advance(7 * MINUTE + 999);
    h.ok({ type: 'goToQuestion', index: 3 });
    h.ok({ type: 'setResponse', part: 'D', doc: longResponse(30) });
    h.ok({ type: 'setResponse', part: 'A', doc: longResponse(1) });
    const twin = h.twin();
    twin.engine.restore(reload(h.engine.snapshot()));
    expect(twin.phase()).toBe('question II 3');
    expect(twin.engine.getState().attempt!.responses).toEqual(h.engine.getState().attempt!.responses);
    expect(twin.remaining('II')).toBe(h.remaining('II'));
    expect(twin.remaining('II')).toBe(60 * 60 - 7 * 60);
  });

  it('holds no answer key and no results', () => {
    const h = harness().toFinished();
    h.ok({ type: 'openResults', answers: h.answers });
    h.ok({ type: 'scoreCriterion', criterion: 'A/a-r1', value: 1 });
    const text = JSON.stringify(h.engine.snapshot());
    expect(text).not.toMatch(/"key"|"keys"|"explanation"|"results"|"earn_rules"/);
    expect(h.engine.snapshot()!.phase).toEqual({ kind: 'finished' });
    expect(h.engine.snapshot()!.frqScores).toEqual({ 'A/a-r1': 1 });
  });

  it('returns null with no attempt and a deep copy otherwise', () => {
    const h = harness();
    expect(h.engine.snapshot()).toBeNull();
    h.toSectionOne();
    const s = h.engine.snapshot()!;
    s.questions['1'] = { selected: 'A', eliminated: [], marked: true };
    expect(h.engine.getState().attempt!.questions['1']).toBeUndefined();
  });
});

describe('restoring after deadlines (DEC-29)', () => {
  it('Section I left and resumed four minutes after its deadline shows the break at 6:00', () => {
    const h = harness().toSectionOne();
    const deadline = h.clock.now() + 90 * MINUTE;
    h.ok({ type: 'exitToHome' });
    const saved = h.last('flushRequired')!.snapshot;
    h.clock.set(deadline + 4 * MINUTE);
    h.engine.restore(reload(saved));
    expect(h.phase()).toBe('break');
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(360);
    expect(h.seen('phaseChanged').slice(-2).map((e) => e.cause)).toEqual(['restore', 'timeUp']);
  });

  it('resumed twelve minutes after the deadline it waits at 0:00, and Section II has its full time on activation', () => {
    const h = harness().toSectionOne();
    const deadline = h.clock.now() + 90 * MINUTE;
    h.ok({ type: 'exitToHome' });
    const saved = h.last('flushRequired')!.snapshot;
    h.clock.set(deadline + 12 * MINUTE);
    h.engine.restore(reload(saved));
    expect(h.phase()).toBe('break ended');
    expect(h.engine.getState().attempt!.break.remainingSeconds).toBe(0);
    h.clock.advance(3 * MINUTE);
    h.ok({ type: 'resumeAfterBreak' });
    expect(h.remaining('II')).toBe(3600);
  });

  it('a stored break restored after its end waits for the student', () => {
    const h = harness().toBreakByTimeUp();
    const saved = h.engine.snapshot()!;
    h.clock.advance(60 * MINUTE);
    const twin = h.twin();
    twin.engine.restore(reload(saved));
    expect(twin.phase()).toBe('break ended');
  });

  it('Section II past its deadline restores to finished, from a part, review or an unscheduled break', () => {
    for (const setup of ['question', 'review', 'unscheduledBreak'] as const) {
      const h = harness().toSectionTwo();
      if (setup !== 'question') h.ok({ type: 'openReview' });
      if (setup === 'unscheduledBreak') h.ok({ type: 'startUnscheduledBreak' });
      const saved = h.engine.snapshot()!;
      h.clock.advance(61 * MINUTE);
      const twin = h.twin();
      twin.engine.restore(reload(saved));
      expect(twin.phase()).toBe('finished');
      expect(twin.engine.getState().attempt!.sections.II.endedAt).toBe(saved.sections.II.timer!.mode === 'deadline' ? saved.sections.II.timer!.deadline : -1);
    }
  });

  it('an unscheduled break in Section I past the deadline restores to the break anchored at that deadline', () => {
    const h = harness().toSectionOne();
    const deadline = h.clock.now() + 90 * MINUTE;
    h.ok({ type: 'startUnscheduledBreak' });
    const saved = h.engine.snapshot()!;
    h.clock.set(deadline + 2 * MINUTE + 15 * SECOND);
    const twin = h.twin();
    twin.engine.restore(reload(saved));
    expect(twin.phase()).toBe('break');
    expect(twin.engine.getState().attempt!.break).toMatchObject({ anchor: deadline, remainingSeconds: 465 });
  });

  it('a restore emits a flush so the reconciled state is saved', () => {
    const h = harness().toSectionOne();
    const saved = h.engine.snapshot()!;
    h.clock.advance(95 * MINUTE);
    const twin = h.twin();
    twin.engine.restore(reload(saved));
    expect(twin.last('flushRequired')).toMatchObject({ reason: 'restore', snapshot: { phase: { kind: 'break', ended: false } } });
  });
});

describe('snapshot fixtures', () => {
  const { questions, full } = fixturePackage('fx-full');
  const fixtures = buildSnapshotFixtures(questions);

  it('has the five named fixtures for the fixture exam', () => {
    expect(Object.keys(fixtures)).toEqual([...FIXTURE_NAMES]);
    for (const fixture of Object.values(fixtures)) expect(fixture.snapshot.examHash).toBe(full.exam_hash);
  });

  for (const name of FIXTURE_NAMES) {
    it(`${name} validates, survives JSON and restores without error at its own time`, () => {
      const fixture = fixtures[name];
      expect(snapshotProblem(reload(fixture.snapshot))).toBeNull();
      const h = harness();
      h.clock.set(fixture.now);
      expect(h.engine.restore(reload(fixture.snapshot))).toEqual({ ok: true, changed: true });
      expect(h.seen('commandRejected')).toEqual([]);
      expect(h.engine.snapshot()).toEqual(fixture.snapshot);
    });
  }

  it('show what each one promises', () => {
    const states = Object.fromEntries(FIXTURE_NAMES.map((name) => {
      const h = harness();
      h.clock.set(fixtures[name].now);
      h.engine.restore(fixtures[name].snapshot);
      return [name, { phase: h.phase(), attempt: h.engine.getState().attempt! }];
    }));
    expect(states.fresh.phase).toBe('sectionIntro');
    const mid1 = states.midSectionOne.attempt;
    expect(states.midSectionOne.phase).toBe('question I 11');
    expect(Object.values(mid1.questions).filter((q) => q.selected).length).toBeGreaterThan(5);
    expect(Object.values(mid1.questions).some((q) => q.marked)).toBe(true);
    expect(Object.values(mid1.questions).some((q) => q.eliminated.length)).toBe(true);
    expect(Object.keys(mid1.annotations).length).toBe(2);
    expect(mid1.sections.I.remainingSeconds).toBe(65 * 60);
    expect(states.onBreak.phase).toBe('break');
    expect(states.onBreak.attempt.break.remainingSeconds).toBe(7 * 60);
    expect(states.midSectionTwo.phase).toBe('question II 2');
    expect(JSON.stringify(states.midSectionTwo.attempt.responses.C).length).toBeGreaterThan(10_000);
    expect(states.midSectionTwo.attempt.sections.II.remainingSeconds).toBe(40 * 60);
    expect(states.finished.phase).toBe('finished');
    expect(Object.keys(states.finished.attempt.responses)).toEqual(['A', 'B', 'C', 'D', 'E']);
  });

  it('build for the eight-question fixture exam too', () => {
    const mini = fixturePackage('fx-mini');
    const built = buildSnapshotFixtures(mini.questions);
    for (const name of FIXTURE_NAMES) {
      const h = harness('fx-mini');
      h.clock.set(built[name].now);
      expect(h.engine.restore(built[name].snapshot).ok).toBe(true);
    }
  });
});
