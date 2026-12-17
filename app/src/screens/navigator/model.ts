import type { EngineState, QuestionPackage } from '../../engine';
import { t, text } from '../../text/catalogue';

/** One numbered cell of the question grid (UI-NAV-07, DEC-42). The states combine freely on one cell. */
export interface GridCell {
  /** The printed question number. */
  number: number;
  /** The zero-based position the engine's `goToQuestion` takes. */
  index: number;
  /** A choice is selected (DEC-42: solid fill). */
  answered: boolean;
  /** Marked for review (DEC-37, DEC-42: the corner triangle). */
  marked: boolean;
  /** The question open on screen (UI-NAV-07: the marker above and the underline); never on the review page (DEC-45). */
  current: boolean;
}

/** What the navigator popover (B1.5) and the Section I review page show, read from the engine state alone. */
export interface NavigatorModel {
  /** "Section I Questions" (UI-NAV-03, DEC-45). */
  title: string;
  cells: GridCell[];
  /** The open question's index on a working screen; null on the review page. */
  currentIndex: number | null;
}

/** Cells per grid row (UI-NAV-07, DEC-43): ten, in question order, with no set grouping. */
export const ROW_LENGTH = 10;

/**
 * The grid for Section I's working screens and its review page, or null elsewhere. Answered means a choice is
 * selected; a mark counts whatever the answer (DEC-37).
 */
export function navigatorModel(state: Readonly<EngineState>, questions: QuestionPackage): NavigatorModel | null {
  const { phase, attempt } = state;
  if (!attempt || (phase.kind !== 'question' && phase.kind !== 'review') || phase.section !== 'I') return null;
  const currentIndex = phase.kind === 'question' ? phase.index : null;
  const cells = questions.section1.questions.map((question, index) => {
    const saved = attempt.questions[question.number];
    return { number: question.number, index, answered: saved?.selected != null, marked: saved?.marked === true, current: index === currentIndex };
  });
  return { title: t('sectionQuestions', { section: text.sectionI }), cells, currentIndex };
}

/** Equal when the same cells show the same states, so the 250 ms ticker does not redraw the grid. */
export function sameNavigator(a: NavigatorModel | null, b: NavigatorModel | null): boolean {
  if (a === b) return true;
  if (!a || !b || a.title !== b.title || a.currentIndex !== b.currentIndex || a.cells.length !== b.cells.length) return false;
  return a.cells.every((cell, i) => {
    const other = b.cells[i];
    return cell.number === other.number && cell.answered === other.answered && cell.marked === other.marked && cell.current === other.current;
  });
}

/** The cells in rows of ten (UI-NAV-07, DEC-43). */
export function gridRows<T>(cells: T[]): T[][] {
  const rows: T[][] = [];
  for (let start = 0; start < cells.length; start += ROW_LENGTH) rows.push(cells.slice(start, start + ROW_LENGTH));
  return rows;
}

/** What a screen reader hears for a cell: its number and every active state (DEC-42). */
export function cellLabel(cell: GridCell, showCurrent: boolean): string {
  const states: string[] = [cell.answered ? text.cellAnswered : text.cellUnanswered];
  if (cell.marked) states.push(text.cellMarked);
  if (showCurrent && cell.current) states.push(text.cellCurrent);
  return [t('cellQuestion', { number: cell.number }), ...states].join(', ');
}

export type GridKey = 'ArrowLeft' | 'ArrowRight' | 'ArrowUp' | 'ArrowDown' | 'Home' | 'End';

/**
 * Keyboard movement in the grid: Left and Right step through the questions in order, Up and Down move a row, Home
 * and End go to the ends of the row, or with Control to the first and last question. A move off the grid stays put.
 */
export function moveInGrid(index: number, total: number, key: GridKey, control = false): number {
  const rowStart = index - (index % ROW_LENGTH);
  let next = index;
  switch (key) {
    case 'ArrowLeft': next = index - 1; break;
    case 'ArrowRight': next = index + 1; break;
    case 'ArrowUp': next = index - ROW_LENGTH; break;
    case 'ArrowDown': next = index + ROW_LENGTH; break;
    case 'Home': next = control ? 0 : rowStart; break;
    case 'End': next = control ? total - 1 : Math.min(rowStart + ROW_LENGTH, total) - 1; break;
  }
  return next >= 0 && next < total ? next : index;
}
