import { legacySubject, type CalculatorMode, type SubjectPart } from '../../content/subject';
import { partLetters, type EngineState, type QuestionPackage, type SectionId } from '../../engine';
import { canFinishEarly } from '../../engine/plan';
import { t, text } from '../../text/catalogue';
import { timerModel, type TimerModel } from './timer-model';

/** A header tool the active part's policy allows (#341, ADR 0003 section 5). */
export type FrameTool = { id: 'calculator'; mode: Exclude<CalculatorMode, 'off'> } | { id: 'reference' };

const MODES = { scientific: text.calculatorScientific, graphing: text.calculatorGraphing, switchable: text.calculatorSwitchable } as const;

/** The words for a calculator mode the policy allows ("graphing", "scientific or graphing"). */
export const calculatorMode = (mode: Extract<FrameTool, { id: 'calculator' }>['mode']) => MODES[mode];

/** The tools a part allows, calculator first. A legacy section allows neither (DEC-15). */
export function partTools(part: Pick<SubjectPart, 'calculator' | 'reference'>): FrameTool[] {
  const tools: FrameTool[] = [];
  if (part.calculator !== 'off') tools.push({ id: 'calculator', mode: part.calculator });
  if (part.reference) tools.push({ id: 'reference' });
  return tools;
}

/**
 * The footer pill's words for a question (#341): "Question 3 of 4" when the authored number is the question's place
 * in its part, and "Question 17 (1 of 4)" when an authored number differs, so the count is always a real position.
 */
export function questionPosition(number: number, ordinal: number, total: number): string {
  return number === ordinal ? t('questionPosition', { number, total }) : t('questionPositionAuthored', { number, ordinal, total });
}

/** The full title of a part from its profile label: "Section I" (UI-HEAD-03, DEC-07) or "Section 2". */
export const partTitle = (part: Pick<SubjectPart, 'label'>) => t('sectionTitle', { label: part.label });

/**
 * What the exam frame draws for the active part, whatever plan it comes from (#341). The frame draws this and nothing
 * else; every change it asks for goes back to its host as a command.
 */
export interface FrameView {
  /** The active part's id: `I` or `II` under the legacy lens, a module id in a plan. */
  section: string;
  /** The full part title, "Section I" (UI-HEAD-03, DEC-07). */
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
  /** The footer pill opens a menu of lettered parts that covers the workspace (DEC-59), not a question grid. */
  partsMenu: boolean;
  /** Tools beside Annotate and More, from the active part's policy; none in a legacy section (DEC-15). */
  tools: FrameTool[];
}

/** The frame of a legacy sitting, read from the engine state alone. */
export interface FrameModel extends FrameView { section: SectionId }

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
  const part = legacySubject(questions).parts.get(id)!;
  const base = {
    section: id, title: partTitle(part), timer: timerModel(attempt.sections[id]), studentName: attempt.studentName,
    partsMenu: part.cells === 'letter', tools: partTools(part)
  };
  if (phase.kind === 'review') {
    return { ...base, position: null, review: true, back: true, next: canFinishEarly(attempt.options) };
  }
  if (id === 'II') {
    const letters = partLetters(questions);
    const part = letters[phase.index] ?? letters[0];
    const position = { number: phase.index + 1, total: letters.length, label: t('partPosition', { part, last: letters[letters.length - 1] }) };
    return { ...base, position, review: false, back: phase.index > 0, next: true };
  }
  const total = questions.section1.questions.length;
  const number = phase.index + 1;
  return { ...base, position: { number, total, label: questionPosition(number, number, total) }, review: false, back: phase.index > 0, next: true };
}

export { formatClock } from '../../engine/time';
