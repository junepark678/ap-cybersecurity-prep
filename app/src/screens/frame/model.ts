import type { EngineState, QuestionPackage, SectionId } from '../../engine';
import { t, text } from '../../text/catalogue';
import { timerModel, type TimerModel } from './timer-model';

/**
 * What the exam frame (#76) shows, read from the engine state alone. The frame draws this and nothing else; every
 * change it asks for goes back to the engine as a command.
 */
export interface FrameModel {
  section: SectionId;
  /** The full section title, "Section I" (UI-HEAD-03, DEC-07). */
  title: string;
  /** The section timer (#82): the engine's rounded seconds and its hide and five-minute state; null when untimed. */
  timer: TimerModel | null;
  /** The student's name as entered at setup (UI-FOOT-02). */
  studentName: string;
  /**
   * "Question N of M" on a Section I working screen, "Part A of E" on the Section II working screen (DEC-59); null on
   * a review page, which has no centre pill (DEC-46).
   */
  position: { number: number; total: number; label: string } | null;
  /** A review page (S4, S9): its Next is the early-end control, never a move (DEC-25, DEC-46). */
  review: boolean;
  /** Back is drawn only where there is a previous destination (UI-FOOT-06, DEC-13): never on question 1. */
  back: boolean;
  /**
   * Next on every question; on the last one the engine opens the review page (UI-FOOT-04, T08). On the review page
   * Next opens the early-end confirmation (S5, #91), so it is drawn only where the practice options allow that:
   * Practice mode on, or untimed (DEC-25, B3.1). A strict timed sitting has no review Next until expiry.
   */
  next: boolean;
}

const TITLES: Record<SectionId, string> = { I: text.sectionI, II: text.sectionII };

/**
 * The frame for the current phase, or null when the phase has no frame in this build. Both sections' working screens
 * and review pages are framed, so the same timer runs in each (#82). Section II's footer names the current part of
 * the lettered parts (DEC-59, #92), and both review pages offer Next where the practice options allow an early end
 * (DEC-25, DEC-60).
 */
export function frameModel(state: EngineState, questions: QuestionPackage): FrameModel | null {
  const { phase, attempt } = state;
  if (!attempt || (phase.kind !== 'question' && phase.kind !== 'review')) return null;
  const id = phase.section;
  const base = { section: id, title: TITLES[id], timer: timerModel(attempt.sections[id]), studentName: attempt.studentName };
  if (phase.kind === 'review') {
    const { timing, allowEarlyEnd } = attempt.options;
    return { ...base, position: null, review: true, back: true, next: timing === 'untimed' || allowEarlyEnd };
  }
  if (id === 'II') {
    // The engine keeps one response per part letter, in package order; its working index is the current part.
    const letters = Object.keys(attempt.responses);
    const part = letters[phase.index] ?? letters[0];
    const position = { number: phase.index + 1, total: letters.length, label: t('partPosition', { part, last: letters[letters.length - 1] }) };
    return { ...base, position, review: false, back: phase.index > 0, next: true };
  }
  const total = questions.section1.questions.length;
  const number = phase.index + 1;
  return { ...base, position: { number, total, label: t('questionPosition', { number, total }) }, review: false, back: phase.index > 0, next: true };
}

/**
 * DEC-22: total minutes, unpadded, then two digits of seconds ("80:00", "60:00", "59:59", "0:07"). The engine has
 * already rounded positive time up to a whole second and floored it at zero.
 */
export function formatClock(seconds: number): string {
  const whole = Math.max(0, Math.ceil(seconds));
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`;
}
