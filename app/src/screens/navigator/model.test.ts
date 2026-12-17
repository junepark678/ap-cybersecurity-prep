import { describe, expect, it } from 'vitest';
import { full, harness, mini } from '../../testing/session-support';
import { text } from '../../text/catalogue';
import { cellLabel, gridRows, moveInGrid, navigatorModel, sameNavigator } from './model';

describe('the navigator model (#80)', () => {
  it('has no grid before Section I opens or in Section II', () => {
    const h = harness();
    expect(navigatorModel(h.engine.getState(), full.pack)).toBeNull();
    h.setup();
    expect(navigatorModel(h.engine.getState(), full.pack)).toBeNull();
    const two = harness();
    two.start('II');
    expect(navigatorModel(two.engine.getState(), full.pack)).toBeNull();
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
