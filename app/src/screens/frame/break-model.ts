import { canFinishEarly } from '../../engine/plan';
import type { Command, EngineState } from '../../engine';
import { t, text } from '../../text/catalogue';
import { formatClock } from './model';

/**
 * What the scheduled break (S6; UI-BRK-01 to UI-BRK-09, DEC-26) shows, read from the engine state alone: the
 * countdown, whether it has reached zero, and the student's name. The engine owns the break clock: it counts down
 * from Section I's deadline, or from the instant of a confirmed early end, and keeps running while the app is closed.
 */
export interface BreakModel {
  /** Whole seconds left, held at 0 once the break has ended (DEC-26: hold 0:00). */
  remainingSeconds: number;
  /** "10:00" to "0:00" (DEC-22's format). */
  clock: string;
  /** The countdown reached zero: Resume Testing Now replaces Skip Break in place (UI-BRK-05, UI-BRK-07). */
  ended: boolean;
  /** Shown at the bottom left (UI-BRK-01, practice-and-results: Student name). */
  studentName: string;
  /**
   * A plan's break (#435) names its own parts: "Section 2 is over." and the part that follows. Left out, the legacy
   * break's words stand, unchanged.
   */
  over?: string;
  note?: string;
  /** The five lines of break guidance, for a plan whose sections are not Sections I and II (#435). */
  tips?: readonly string[];
}

export function breakModel(state: EngineState): BreakModel | null {
  const { phase, attempt } = state;
  if (phase.kind !== 'break' || !attempt) return null;
  const remainingSeconds = phase.ended ? 0 : attempt.break.remainingSeconds ?? attempt.options.breakMinutes * 60;
  return { remainingSeconds, clock: formatClock(remainingSeconds), ended: phase.ended, studentName: attempt.studentName };
}

/**
 * The one command the break control sends (R17, DEC-26): Skip Break while the countdown runs, Resume Testing Now at
 * zero. Either opens Section II at part A with its full time; the engine ignores any repeat once Section II has begun.
 */
export const breakCommand = (model: Pick<BreakModel, 'ended'>): Command => ({ type: model.ended ? 'resumeAfterBreak' : 'skipBreak' });

/**
 * The early-end confirmation (S5; DEC-25, UI-DLG-09): which section it ends and whether time is at stake. Both review
 * pages offer it (S4 and S9, R10, DEC-60), and only where the practice options allow an early end (Practice mode on,
 * or untimed). Ending Section I starts the break; ending Section II ends the exam (S10).
 */
export interface EarlyEndModel {
  title: string;
  /** What ending costs: the time given up (timed only) and what follows, the break or the end of the exam. */
  body: string;
  /** That the section cannot be reopened (UI-DLG-09). */
  lock: string;
  /** The acknowledgment that enables End Section (UI-DLG-06, UI-DLG-14). */
  acknowledgment: string;
}

export function earlyEndModel(state: EngineState): EarlyEndModel | null {
  const { phase, attempt } = state;
  if (!attempt || phase.kind !== 'review') return null;
  if (!canFinishEarly(attempt.options)) return null;
  const untimed = attempt.options.timing === 'untimed';
  if (phase.section === 'II') {
    const section = text.sectionII;
    return {
      title: t('earlyEndTitle', { section }),
      body: t(untimed ? 'earlyEndBodyUntimedII' : 'earlyEndBodyTimedII', { section }),
      lock: text.earlyEndLockII,
      acknowledgment: t('earlyEndCheckbox', { section }),
    };
  }
  const section = text.sectionI;
  return {
    title: t('earlyEndTitle', { section }),
    body: t(untimed ? 'earlyEndBodyUntimed' : 'earlyEndBodyTimed', { section }),
    lock: text.earlyEndLock,
    acknowledgment: t('earlyEndCheckbox', { section }),
  };
}
