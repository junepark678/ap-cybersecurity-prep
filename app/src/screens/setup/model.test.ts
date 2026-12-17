import { describe, expect, it } from 'vitest';
import { createEngine, type QuestionPackage } from '../../engine';
import { full, mini } from '../../testing/session-support';
import { chooseTiming, DEFAULT_CHOICES, extendedMinutes, partCount, practiceOptions, sectionMinutes } from './model';

/** A full form at the exam format's 80 and 50 minutes (specs/exam-format.md). */
const form: QuestionPackage = { ...full.pack, section1: { ...full.pack.section1, minutes: 80 }, section2: { ...full.pack.section2, minutes: 50 } };

describe('setup options (B3.1 setup table)', () => {
  it('defaults to standard timing with Practice mode on, the package break and a running clock', () => {
    expect(DEFAULT_CHOICES).toEqual({ timing: 'standard', practice: true });
    expect(practiceOptions(form, DEFAULT_CHOICES)).toEqual({ timing: 'standard', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' });
    expect(practiceOptions(form, { timing: 'standard', practice: false }).allowEarlyEnd).toBe(false);
  });

  it('rounds time and a half up to whole minutes: 120 and 75 on a full form', () => {
    expect(extendedMinutes(form)).toEqual({ I: 120, II: 75 });
    expect(extendedMinutes(mini.pack)).toEqual({ I: 12, II: 15 });
    expect(practiceOptions(form, { timing: 'extended', practice: false })).toEqual({
      timing: 'extended', extendedMinutes: { I: 120, II: 75 }, allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs'
    });
    expect(sectionMinutes(form, 'standard')).toEqual({ I: 80, II: 50 });
    expect(sectionMinutes(form, 'untimed')).toBeNull();
  });

  it('forces early end on for Untimed and restores the timed setting on leaving it', () => {
    const off = { timing: 'standard' as const, practice: false, timedPractice: false };
    const untimed = chooseTiming(off, 'untimed');
    expect(untimed).toEqual({ timing: 'untimed', practice: true, timedPractice: false });
    expect(practiceOptions(form, { timing: 'untimed', practice: false }).allowEarlyEnd).toBe(true);
    expect(chooseTiming(untimed, 'extended')).toEqual({ timing: 'extended', practice: false, timedPractice: false });
    expect(chooseTiming(chooseTiming({ timing: 'extended', practice: true, timedPractice: true }, 'untimed'), 'standard').practice).toBe(true);
  });

  it('produces options the engine accepts and an import of the sitting would accept', () => {
    for (const pack of [full.pack, mini.pack]) {
      for (const timing of ['standard', 'extended', 'untimed'] as const) for (const practice of [true, false]) {
        const engine = createEngine({ clock: { now: () => 1 }, newId: () => 'x', getQuestions: id => (id === pack.exam ? pack : undefined) });
        engine.dispatch({ type: 'openSetup', examId: pack.exam });
        const options = practiceOptions(pack, { timing, practice });
        expect(engine.dispatch({ type: 'startAttempt', studentName: 'Robin', options })).toEqual({ ok: true });
        expect(engine.getState().attempt!.options).toEqual(options);
        expect(engine.inspectSnapshot(engine.snapshot(), 'import').status).toBe('ready');
      }
    }
  });

  it('counts written parts by letter', () => {
    expect([partCount(full.pack), partCount(mini.pack)]).toEqual([5, 2]);
  });
});
