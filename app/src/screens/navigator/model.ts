import { isAnswered, partLetters, type EngineState, type QuestionPackage } from '../../engine';
import { t, text } from '../../text/catalogue';

/** One numbered cell of the question grid (UI-NAV-07, DEC-42). The states combine freely on one cell. */
export interface GridCell {
  /** The printed question number; for a Section II part, its position (1 for A). */
  number: number;
  /** A Section II part's letter, printed in place of the number (DEC-60). */
  letter?: string;
  /** The zero-based position the engine's `goToQuestion` takes. */
  index: number;
  /** A choice is selected (DEC-42: solid fill). */
  answered: boolean;
  /** Marked for review (DEC-37, DEC-42: the corner triangle). */
  marked: boolean;
  /** The question open on screen (UI-NAV-07: the marker above and the underline); never on the review page (DEC-45). */
  current: boolean;
}

/**
 * What the navigator popover (B1.5) and the review pages show, read from the engine state alone: Section I's
 * question grid, or Section II's parts menu and review card (#92).
 */
export interface NavigatorModel {
  /** "Section I Questions" (UI-NAV-03, DEC-45) or "Section II Parts" (DEC-60). */
  title: string;
  /** Section II: lettered parts, with no marks (DEC-61). */
  parts: boolean;
  cells: GridCell[];
  /** The open question's or part's index on a working screen; null on the review page. */
  currentIndex: number | null;
}

/** Cells per grid row (UI-NAV-07, DEC-43): ten, in question order, with no set grouping. */
export const ROW_LENGTH = 10;

/**
 * Section II's lettered parts (DEC-59 to DEC-61): one cell per response the engine keeps, in package order. A part
 * counts as answered only when its response holds a non-whitespace character, by the engine's own rule; there are no
 * Section II marks.
 */
function partsModel(state: Readonly<EngineState>, questions: QuestionPackage): NavigatorModel | null {
  const { phase, attempt } = state;
  if (!attempt || (phase.kind !== 'question' && phase.kind !== 'review') || phase.section !== 'II') return null;
  const currentIndex = phase.kind === 'question' ? phase.index : null;
  const cells = partLetters(questions).map((letter, index) =>
    ({ number: index + 1, letter, index, answered: isAnswered(attempt.responses[letter]), marked: false, current: index === currentIndex }));
  return { title: t('sectionParts', { section: text.sectionII }), parts: true, cells, currentIndex };
}

/**
 * The grid for the working screens and review page of either section, or null elsewhere. In Section I answered means
 * a choice is selected and a mark counts whatever the answer (DEC-37); Section II lists its parts.
 */
export function navigatorModel(state: Readonly<EngineState>, questions: QuestionPackage): NavigatorModel | null {
  const { phase, attempt } = state;
  if (!attempt || (phase.kind !== 'question' && phase.kind !== 'review')) return null;
  if (phase.section === 'II') return partsModel(state, questions);
  const currentIndex = phase.kind === 'question' ? phase.index : null;
  const cells = questions.section1.questions.map((question, index) => {
    const saved = attempt.questions[question.number];
    return { number: question.number, index, answered: saved?.selected != null, marked: saved?.marked === true, current: index === currentIndex };
  });
  return { title: t('sectionQuestions', { section: text.sectionI }), parts: false, cells, currentIndex };
}

/** Equal when the same cells show the same states, so the 250 ms ticker does not redraw the grid. */
export function sameNavigator(a: NavigatorModel | null, b: NavigatorModel | null): boolean {
  if (a === b) return true;
  if (!a || !b || a.title !== b.title || a.parts !== b.parts || a.currentIndex !== b.currentIndex || a.cells.length !== b.cells.length) return false;
  return a.cells.every((cell, i) => {
    const other = b.cells[i];
    return cell.number === other.number && cell.letter === other.letter && cell.answered === other.answered &&
      cell.marked === other.marked && cell.current === other.current;
  });
}

/** The cells in rows of ten (UI-NAV-07, DEC-43). */
export function gridRows<T>(cells: T[]): T[][] {
  const rows: T[][] = [];
  for (let start = 0; start < cells.length; start += ROW_LENGTH) rows.push(cells.slice(start, start + ROW_LENGTH));
  return rows;
}

/** What a screen reader hears for a cell: its number or part letter and every active state (DEC-42, DEC-60). */
export function cellLabel(cell: GridCell, showCurrent: boolean): string {
  const states: string[] = [cell.answered ? text.cellAnswered : text.cellUnanswered];
  if (cell.marked) states.push(text.cellMarked);
  if (showCurrent && cell.current) states.push(text.cellCurrent);
  const name = cell.letter ? t('cellPart', { part: cell.letter }) : t('cellQuestion', { number: cell.number });
  return [name, ...states].join(', ');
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
