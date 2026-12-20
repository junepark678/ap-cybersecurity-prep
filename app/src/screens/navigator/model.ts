import { legacySubject, type SubjectItem, type SubjectPart, type SubjectView } from '../../content/subject';
import { isAnswered, type EngineState, type QuestionPackage } from '../../engine';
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
  /** A plan item's semantic id (#341): numbers may repeat, so a plan host navigates by this. */
  id?: string;
  /** A prompt of an earlier part, shown to read and never changed here (ADR 0003 section 5). */
  readOnly?: boolean;
}

/** The read-only cells of one earlier part a plan part includes, drawn as their own grid under the part's own. */
export interface GridGroup { title: string; cells: GridCell[] }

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
  /** A plan part's included earlier parts, one read-only grid each; empty for a legacy section. */
  groups?: GridGroup[];
}

/** Cells per grid row (UI-NAV-07, DEC-43): ten, in question order, with no set grouping. */
export const ROW_LENGTH = 10;

/** How a host reads an item's work for the grid: answered by its kind's rule, and marked for review. */
export interface ItemWork { answered(item: SubjectItem): boolean; marked(item: SubjectItem): boolean }

/**
 * The grid of one part from its profile and plan (#341): a cell per item in order, lettered for the legacy typed
 * section (DEC-60) and numbered otherwise, with marks only where the part has them (DEC-61). The title names the part
 * by its own label, "Section I Questions" or "Section 2 Questions".
 */
export function partGrid(part: SubjectPart, work: ItemWork, currentIndex: number | null): NavigatorModel {
  const parts = part.cells === 'letter';
  const section = t('sectionTitle', { label: part.label });
  const cells = part.items.map((item, index) => ({
    number: item.number, ...(item.letter ? { letter: item.letter } : {}), index,
    answered: work.answered(item), marked: part.marks && work.marked(item), current: index === currentIndex,
  }));
  return { title: t(parts ? 'sectionParts' : 'sectionQuestions', { section }), parts, cells, currentIndex };
}

/** One prompt a plan part's policy makes visible, as #339's `modulePolicy` lists it. */
export interface VisibleEntry { id: string; module: string; writable: boolean }

/**
 * The grid of the prompts a plan part's policy makes visible (#341, from #339's `modulePolicy`): its own items as the
 * part's grid, then each included earlier part's items as a read-only grid of their own, titled by that part. Cells
 * carry the authored number and the semantic id; `current` names the prompt open on screen, or null on review.
 */
export function visibleGrid(subject: SubjectView, part: SubjectPart, visible: readonly VisibleEntry[], work: ItemWork, current: string | null): NavigatorModel {
  const itemOf = (entry: VisibleEntry) => {
    const owner = subject.parts.get(entry.module)!;
    return { owner, item: owner.items.find(item => item.id === entry.id)! };
  };
  const cellsOf = (entries: readonly VisibleEntry[]): GridCell[] => entries.map((entry, index) => {
    const { owner, item } = itemOf(entry);
    return {
      number: item.number, index, id: entry.id, answered: work.answered(item), marked: owner.marks && work.marked(item),
      current: entry.id === current, ...(entry.writable ? {} : { readOnly: true }),
    };
  });
  const cells = cellsOf(visible.filter(entry => entry.writable));
  const included = [...new Set(visible.filter(entry => !entry.writable).map(entry => entry.module))];
  const at = cells.findIndex(cell => cell.current);
  return {
    title: t('sectionQuestions', { section: t('sectionTitle', { label: part.label }) }), parts: false, cells,
    currentIndex: at < 0 ? null : at,
    groups: included.map(module => ({
      title: t('includedFrom', { section: t('sectionTitle', { label: subject.parts.get(module)!.label }) }),
      cells: cellsOf(visible.filter(entry => entry.module === module && !entry.writable)),
    })),
  };
}

/**
 * The grid for the working screens and review page of either section, or null elsewhere. In Section I answered means
 * a choice is selected and a mark counts whatever the answer (DEC-37). Section II lists its lettered parts
 * (DEC-59 to DEC-61): a part counts as answered only when its response holds a non-whitespace character, by the
 * engine's own rule, and there are no Section II marks.
 */
export function navigatorModel(state: Readonly<EngineState>, questions: QuestionPackage): NavigatorModel | null {
  const { phase, attempt } = state;
  if (!attempt || (phase.kind !== 'question' && phase.kind !== 'review')) return null;
  const currentIndex = phase.kind === 'question' ? phase.index : null;
  const part = legacySubject(questions).parts.get(phase.section)!;
  return partGrid(part, {
    answered: item => item.letter ? isAnswered(attempt.responses[item.letter]) : attempt.questions[item.number]?.selected != null,
    marked: item => attempt.questions[item.number]?.marked === true,
  }, currentIndex);
}

/** Equal when the same cells show the same states, so the 250 ms ticker does not redraw the grid. */
export function sameNavigator(a: NavigatorModel | null, b: NavigatorModel | null): boolean {
  if (a === b) return true;
  if (!a || !b || a.title !== b.title || a.parts !== b.parts || a.currentIndex !== b.currentIndex || a.cells.length !== b.cells.length) return false;
  // A legacy section has no included groups; a plan grid with them is always drawn afresh.
  if (a.groups?.length || b.groups?.length) return false;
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
  if (cell.readOnly) states.push(text.cellReadOnly);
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
