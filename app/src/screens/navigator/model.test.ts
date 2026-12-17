import { describe, expect, it } from 'vitest';
import { full, harness, mini } from '../../testing/session-support';
import { text } from '../../text/catalogue';
import { cellLabel, gridRows, moveInGrid, navigatorModel, sameNavigator } from './model';

describe('the navigator model (#80)', () => {
  it('has no grid before Section I opens or during the break', () => {
    const h = harness();
    expect(navigatorModel(h.engine.getState(), full.pack)).toBeNull();
    h.setup();
    expect(navigatorModel(h.engine.getState(), full.pack)).toBeNull();
    h.send({ type: 'beginSection' });
    h.end();
    expect(h.phase().kind).toBe('break');
    expect(navigatorModel(h.engine.getState(), full.pack)).toBeNull();
  });

  it('lists Section II\'s five parts by letter, "Section II Parts", with no marks (#92, DEC-59 to DEC-61)', () => {
    const two = harness();
    two.start('II');
    const model = navigatorModel(two.engine.getState(), full.pack)!;
    expect(model.title).toBe('Section II Parts');
    expect(model.parts).toBe(true);
    expect(model.cells.map(cell => cell.letter)).toEqual(['A', 'B', 'C', 'D', 'E']);
    expect(model.cells.map(cell => cell.index)).toEqual([0, 1, 2, 3, 4]);
    expect(model.cells.every(cell => !cell.answered && !cell.marked)).toBe(true);
    expect(model.currentIndex).toBe(0);
    expect(model.cells.filter(cell => cell.current).map(cell => cell.letter)).toEqual(['A']);
    expect(gridRows(model.cells)).toHaveLength(1);
  });

  it('counts a part answered only when its response holds a non-whitespace character (DEC-60)', () => {
    const two = harness();
    two.start('II');
    const doc = (...lines: string[]) => ({ v: 1 as const, paragraphs: lines.map(line => ({ indent: 0, runs: line ? [{ text: line, marks: [] }] : [] })) });
    const answered = () => navigatorModel(two.engine.getState(), full.pack)!.cells.map(cell => cell.answered);
    two.send({ type: 'setResponse', part: 'C', doc: doc('  ', '\t', ' ') });
    expect(answered()).toEqual([false, false, false, false, false]);
    two.send({ type: 'setResponse', part: 'C', doc: doc('', ' x ') });
    two.send({ type: 'setResponse', part: 'E', doc: doc('answer') });
    expect(answered()).toEqual([false, false, true, false, true]);
    two.send({ type: 'goToQuestion', index: 2 });
    expect(navigatorModel(two.engine.getState(), full.pack)!.cells[2]).toMatchObject({ letter: 'C', answered: true, current: true });
    // On S9 no part is current (DEC-45, DEC-60).
    two.send({ type: 'openReview' });
    const review = navigatorModel(two.engine.getState(), full.pack)!;
    expect(review.currentIndex).toBeNull();
    expect(review.cells.some(cell => cell.current)).toBe(false);
  });

  it('names a part cell by its letter and states (DEC-42, DEC-60)', () => {
    const cell = { number: 3, letter: 'C', index: 2, answered: false, marked: false, current: true };
    expect(cellLabel(cell, true)).toBe(`Part C, ${text.cellUnanswered}, ${text.cellCurrent}`);
    expect(cellLabel({ ...cell, answered: true }, false)).toBe(`Part C, ${text.cellAnswered}`);
  });

  it('lists 60 cells for fx-full in six rows of ten, titled "Section I Questions" (UI-NAV-03, UI-NAV-07, DEC-43)', () => {
    const h = harness();
    h.start();
    const model = navigatorModel(h.engine.getState(), full.pack)!;
    expect(model.title).toBe('Section I Questions');
    expect(model.cells.map(cell => cell.number)).toEqual(Array.from({ length: 60 }, (_, i) => i + 1));
    const rows = gridRows(model.cells);
    expect(rows.map(row => row.length)).toEqual([10, 10, 10, 10, 10, 10]);
    expect(rows[3][6].number).toBe(37);
    expect(gridRows(navigatorModel(harness(mini.pack).engine.getState(), mini.pack)?.cells ?? [])).toEqual([]);
  });

  it('reads answered, marked and current from the engine, combined on one cell (DEC-37, DEC-42)', () => {
    const h = harness();
    h.start();
    h.send({ type: 'selectOption', question: 3, option: 'B' });
    h.send({ type: 'selectOption', question: 5, option: 'A' });
    h.send({ type: 'setMarked', question: 5, marked: true });
    h.send({ type: 'setMarked', question: 8, marked: true });
    h.send({ type: 'goToQuestion', index: 4 });
    const cells = navigatorModel(h.engine.getState(), full.pack)!.cells;
    const states = (n: number) => { const { answered, marked, current } = cells[n - 1]; return { answered, marked, current }; };
    expect(states(1)).toEqual({ answered: false, marked: false, current: false });
    expect(states(3)).toEqual({ answered: true, marked: false, current: false });
    expect(states(5)).toEqual({ answered: true, marked: true, current: true });
    expect(states(8)).toEqual({ answered: false, marked: true, current: false });
    expect(cells.filter(cell => cell.current)).toHaveLength(1);
    // Clearing an answer makes the cell blank again; the mark stays.
    h.send({ type: 'clearOption', question: 5 });
    expect(navigatorModel(h.engine.getState(), full.pack)!.cells[4]).toMatchObject({ answered: false, marked: true, current: true });
  });

  it('has no current cell on the review page (DEC-45)', () => {
    const h = harness();
    h.start();
    h.send({ type: 'openReview' });
    const model = navigatorModel(h.engine.getState(), full.pack)!;
    expect(model.currentIndex).toBeNull();
    expect(model.cells.some(cell => cell.current)).toBe(false);
  });

  it('is unchanged by a clock tick, so the grid is not redrawn', () => {
    const h = harness();
    h.start();
    const before = navigatorModel(h.engine.getState(), full.pack);
    h.advance(1_000);
    expect(sameNavigator(before, navigatorModel(h.engine.getState(), full.pack))).toBe(true);
    h.send({ type: 'setMarked', question: 2, marked: true });
    expect(sameNavigator(before, navigatorModel(h.engine.getState(), full.pack))).toBe(false);
  });

  it('announces the number and every active state (DEC-42)', () => {
    const cell = { number: 37, index: 36, answered: true, marked: true, current: true };
    expect(cellLabel(cell, true)).toBe(`Question 37, ${text.cellAnswered}, ${text.cellMarked}, ${text.cellCurrent}`);
    expect(cellLabel(cell, false)).toBe(`Question 37, ${text.cellAnswered}, ${text.cellMarked}`);
    expect(cellLabel({ ...cell, answered: false, marked: false, current: false }, true)).toBe(`Question 37, ${text.cellUnanswered}`);
  });

  it('moves through the grid by keyboard and stays on it at the edges', () => {
    expect(moveInGrid(0, 60, 'ArrowLeft')).toBe(0);
    expect(moveInGrid(0, 60, 'ArrowRight')).toBe(1);
    expect(moveInGrid(9, 60, 'ArrowRight')).toBe(10);
    expect(moveInGrid(36, 60, 'ArrowUp')).toBe(26);
    expect(moveInGrid(36, 60, 'ArrowDown')).toBe(46);
    expect(moveInGrid(56, 60, 'ArrowDown')).toBe(56);
    expect(moveInGrid(36, 60, 'Home')).toBe(30);
    expect(moveInGrid(36, 60, 'End')).toBe(39);
    expect(moveInGrid(36, 60, 'Home', true)).toBe(0);
    expect(moveInGrid(36, 60, 'End', true)).toBe(59);
    expect(moveInGrid(3, 8, 'End')).toBe(7);
    expect(moveInGrid(3, 8, 'ArrowDown')).toBe(3);
  });
});
