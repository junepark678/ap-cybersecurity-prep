import { describe, expect, it } from 'vitest';
import { LIMITS } from '../limits';
import type { CalculatorState } from './state';
import { CalculatorStore, TYPING_BURST_MS } from './store';

function setup(stored?: unknown, modes: ('scientific' | 'graphing')[] = ['scientific', 'graphing']) {
  let time = 0;
  const saved: CalculatorState[] = [];
  const store = new CalculatorStore({ stored, modes, onChange: state => { saved.push(state); }, now: () => time });
  return { store, saved, advance: (ms: number) => { time += ms; } };
}
const texts = (store: CalculatorStore) => store.state.expressions.map(item => item.text);
const ids = (store: CalculatorStore) => store.state.expressions.map(item => item.id);

describe('the calculator store (#347, #719)', () => {
  it('adds, edits, moves, hides and deletes rows', () => {
    const { store } = setup();
    store.edit('e1', '1+1');
    expect(store.insert('e1', 'a=2')).toBe('e2');
    expect(store.insert(null)).toBe('e3');
    expect(texts(store)).toEqual(['1+1', 'a=2', '']);
    expect(store.reorder('e3', 1)).toBe(true);
    expect(ids(store)).toEqual(['e1', 'e3', 'e2']);
    expect(store.reorder('e1', 0)).toBe(false);
    expect(store.reorder('e2', 9)).toBe(false);
    expect(store.toggleVisible('e2')).toBe(false);
    expect(store.state.expressions[2]).toEqual({ id: 'e2', text: 'a=2', visible: false });
    expect(store.removeItem('e3')).toBe('e2');
    expect(store.removeItem('e2')).toBe('e1');
    expect(ids(store)).toEqual(['e1']);
  });

  it('leaves one empty row under a new id when the last one is deleted or all are cleared', () => {
    const { store } = setup();
    store.edit('e1', '5');
    expect(store.removeItem('e1')).toBe('e2');
    expect(store.state.expressions).toEqual([{ id: 'e2', text: '', visible: true }]);
    store.edit('e2', '6');
    store.insert('e2', '7');
    store.setAngle('degrees');
    expect(store.clear()).toBe('e4');
    expect(store.state.expressions).toEqual([{ id: 'e4', text: '', visible: true }]);
    expect(store.state.angle).toBe('degrees');
  });

  it('gives every added row a new id after a stored e999999999, the undo and redo steps included', () => {
    const { store } = setup({ v: 1, angle: 'radians', mode: 'scientific', viewport: null, tables: [], expressions: [{ id: 'e999999999', text: '1', visible: true }] });
    const first = store.insert('e999999999');
    const second = store.insert(first);
    expect(ids(store)).toEqual(['e999999999', 'e1000000000', 'e1000000001']);
    expect(new Set([first, second]).size).toBe(2);
    // Delete the newest and undo back past both additions: a new row still takes an id no step holds.
    store.removeItem(second!);
    store.undo();
    store.undo();
    store.undo();
    expect(ids(store)).toEqual(['e999999999']);
    expect(store.insert('e999999999')).toBe('e1000000002');
    // A redo step holds its ids too: the cleared calculator's new row takes one no undo can bring back.
    store.undo();
    const cleared = store.clear();
    expect(['e999999999', 'e1000000000', 'e1000000001', 'e1000000002']).not.toContain(cleared);
  });

  it('stops at the row limit', () => {
    const { store } = setup();
    for (let index = 1; index < LIMITS.maxRows; index += 1) expect(store.insert(null)).not.toBeNull();
    expect(store.state.expressions).toHaveLength(LIMITS.maxRows);
    expect(store.canInsert).toBe(false);
    expect(store.insert(null)).toBeNull();
  });

  it('opens used sheets in an unpersisted trailing row and keeps it out of undo until typing', () => {
    const { store, saved } = setup({ v: 1, angle: 'radians', mode: 'scientific', viewport: null, tables: [], expressions: [{ id: 'e1', text: '3', visible: true }] });
    expect(store.ensureTrailingRow()).toBe('e2');
    expect(texts(store)).toEqual(['3', '']);
    expect(saved).toEqual([]);
    expect(store.undo()).toBeNull();

    store.edit('e2', '4');
    expect(saved).toHaveLength(1);
    expect(saved[0]?.expressions).toEqual([{ id: 'e1', text: '3', visible: true }, { id: 'e2', text: '4', visible: true }]);
    expect(store.undo()).toMatchObject({ id: 'e2' });
    expect(texts(store)).toEqual(['3', '']);
  });

  it('returns the last row as the typing target when all 32 slots are already used', () => {
    const { store } = setup();
    for (let row = 1; row < LIMITS.maxRows; row += 1) store.insert(null, String(row));
    expect(store.room).toBe(0);
    expect(store.ensureTrailingRow()).toBe('e32');
    expect(texts(store)).toHaveLength(LIMITS.maxRows);
  });

  it('undoes a burst of typing in one step, and redoes it, with focus and caret for each', () => {
    const { store, advance } = setup();
    for (const text of ['s', 'si', 'sin', 'sin(', 'sin(1', 'sin(1)']) { store.edit('e1', text); advance(100); }
    advance(TYPING_BURST_MS);
    store.edit('e1', 'sin(1)+2');
    expect(store.undo()).toEqual({ id: 'e1', caret: 6 });
    expect(texts(store)).toEqual(['sin(1)']);
    expect(store.undo()).toEqual({ id: 'e1', caret: 0 });
    expect(texts(store)).toEqual(['']);
    expect(store.undo()).toBeNull();
    expect(store.redo()).toEqual({ id: 'e1', caret: 6 });
    expect(store.redo()).toEqual({ id: 'e1', caret: 8 });
    expect(store.redo()).toBeNull();
  });

  it('takes a pasted page back in one step: the first line in its row and a row for each of the others', () => {
    const { store, advance } = setup();
    store.edit('e1', '7*8');
    advance(TYPING_BURST_MS);
    // The field puts the first line into the row, then hands on the others.
    store.edit('e1', '7*8+y=x^2');
    const last = store.insertLines('e1', ['a=3', '2*a']);
    expect(texts(store)).toEqual(['7*8+y=x^2', 'a=3', '2*a']);
    expect(ids(store)[2]).toBe(last);
    expect(store.undo()).toMatchObject({ id: 'e1' });
    expect(texts(store)).toEqual(['7*8']);
    store.redo();
    expect(texts(store)).toEqual(['7*8+y=x^2', 'a=3', '2*a']);
    // Lines that come long after anything was typed in the row are a step of their own, and one.
    advance(TYPING_BURST_MS);
    store.insertLines('e1', ['1', '2', '3']);
    expect(texts(store)).toEqual(['7*8+y=x^2', '1', '2', '3', 'a=3', '2*a']);
    store.undo();
    expect(texts(store)).toEqual(['7*8+y=x^2', 'a=3', '2*a']);
  });

  it('takes nothing of pasted lines that do not all fit, and no step for a row that is as it was (#720 T7)', () => {
    const full = setup();
    for (let index = 1; index < LIMITS.maxRows - 2; index += 1) full.store.insert();
    expect(full.store.room).toBe(2);
    full.store.edit('e1', '7*8');
    full.advance(TYPING_BURST_MS);
    const before = full.store.state;
    // The field puts the first line into the row; the others do not fit, and the field takes its line back.
    full.store.edit('e1', '7*8+1');
    expect(full.store.insertLines('e1', ['2', '3', '4'])).toBeNull();
    full.store.edit('e1', '7*8');
    expect(full.store.state).toEqual(before);
    full.store.undo();
    expect(texts(full.store)[0]).toBe('');
    full.store.redo();
    // Lines that fit are taken, to the last row there is.
    expect(full.store.insertLines('e1', ['2', '3'])).not.toBeNull();
    expect(texts(full.store).filter(text => text)).toEqual(['7*8', '2', '3']);
    expect(full.store.room).toBe(0);
    expect(full.store.insertLines('e1', ['4'])).toBeNull();
  });

  it('uses the empty row after a pasted first line when the sheet is near its limit (#720 T7)', () => {
    const { store, advance } = setup();
    for (let index = 0; index < LIMITS.maxRows - 4; index += 1) store.insert(null, '2');
    const last = store.state.expressions[store.state.expressions.length - 1]!.id;
    store.edit(last, '7*8');
    advance(TYPING_BURST_MS);
    const trailing = store.ensureTrailingRow();
    expect(trailing).toBe('e30');
    store.edit(last, '7*8+1');
    expect(store.insertLines(last, ['40', '41', '42'])).toBe('e32');
    expect(store.room).toBe(0);
    expect(texts(store).slice(-4)).toEqual(['7*8+1', '40', '41', '42']);
    store.undo();
    expect(texts(store).slice(-2)).toEqual(['7*8', '']);
  });

  it('starts a new undo step when typing moves to another row or after a checkpoint', () => {
    const { store } = setup();
    store.edit('e1', '1');
    store.insert('e1');
    store.edit('e2', '2');
    store.edit('e1', '12');
    store.checkpoint();
    store.edit('e1', '123');
    store.undo();
    expect(texts(store)).toEqual(['12', '2']);
    store.undo();
    expect(texts(store)).toEqual(['1', '2']);
  });

  it('undoes deletes, moves, hiding, clearing and the angle unit, and brings ids back unchanged', () => {
    const { store } = setup();
    store.edit('e1', 'a=2');
    store.insert('e1', 'a^2');
    store.setAngle('degrees');
    store.toggleVisible('e2');
    store.reorder('e2', 0);
    store.removeItem('e1');
    store.clear();
    for (let step = 0; step < 4; step += 1) store.undo();
    expect(store.state.expressions).toEqual([{ id: 'e1', text: 'a=2', visible: true }, { id: 'e2', text: 'a^2', visible: true }]);
    expect(store.state.angle).toBe('degrees');
    store.undo();
    expect(store.state.angle).toBe('radians');
  });

  it('says that a row or a table went last, until anything else is done to the rows', () => {
    const { store } = setup();
    store.edit('e1', 'y=2x+1');
    const second = store.insert('e1', 'y=x^2')!;
    store.insert(second, '7*8');
    expect(store.removedLast).toBe(false);
    store.removeItem(second);
    expect(store.removedLast).toBe(true);
    // The view and what the eye chose are no change of the rows.
    store.setView({ xMin: -1, xMax: 1, yMin: -1, yMax: 1 });
    store.setSplit(0.4);
    expect(store.removedLast).toBe(true);
    // The first undo is the one that brings the row back.
    expect(store.undo()).toMatchObject({ id: second });
    expect(texts(store)).toEqual(['y=2x+1', 'y=x^2', '7*8']);
    expect(store.removedLast).toBe(false);
    store.removeItem(second);
    store.edit('e1', 'y=2x');
    expect(store.removedLast).toBe(false);
    store.clear();
    expect(store.removedLast).toBe(true);
    store.undo();
    store.redo();
    expect(store.removedLast).toBe(false);
  });

  it('a new change after an undo drops the redo steps', () => {
    const { store } = setup();
    store.edit('e1', '1');
    store.undo();
    store.insert(null);
    expect(store.redo()).toBeNull();
  });

  it('keeps the mode it was stored with, where the policy allows it, and never changes it', () => {
    const stored = { v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [], expressions: [{ id: 'e1', text: 'x', visible: true }] };
    const { store } = setup(stored);
    store.edit('e1', 'x^2');
    store.clear();
    store.undo();
    expect(store.state.mode).toBe('graphing');
    // Where the policy allows no graphing, what was stored opens in the mode it allows, with its rows.
    const single = setup(stored, ['scientific']).store;
    expect(single.state.mode).toBe('scientific');
    expect(texts(single)).toEqual(['x']);
  });

  it('saves the graph view as a view change, not an undo step, and keeps it through undo and redo', () => {
    const { store, saved, advance } = setup();
    store.edit('e1', 'x^2');
    const view = { xMin: -2, xMax: 2, yMin: -1, yMax: 3 };
    store.setView(view);
    expect(store.state.viewport).toEqual(view);
    expect(saved[saved.length - 1]!.viewport).toEqual(view);
    // The same view again is no change.
    const count = saved.length;
    store.setView({ ...view });
    expect(saved.length).toBe(count);
    // Undo takes back the edit and leaves the view where it is; so does redo.
    advance(TYPING_BURST_MS);
    store.edit('e1', 'x^3');
    store.undo();
    expect(texts(store)).toEqual(['x^2']);
    expect(store.state.viewport).toEqual(view);
    const other = { xMin: 0, xMax: 1, yMin: 0, yMax: 1 };
    store.setView(other);
    store.redo();
    expect(texts(store)).toEqual(['x^3']);
    expect(store.state.viewport).toEqual(other);
    // Clear goes home, and undo brings the view back with the rows.
    store.clear();
    expect(store.state.viewport).toBeNull();
    store.undo();
    expect(store.state.viewport).toEqual(other);
  });

  it('hands every change to onChange as the ADR state shape and nothing else', () => {
    const { store, saved } = setup();
    store.edit('e1', '2+2');
    store.setAngle('degrees');
    store.undo();
    expect(saved.length).toBe(3);
    for (const state of saved) {
      expect(Object.keys(state).sort()).toEqual(['angle', 'expressions', 'mode', 'tables', 'v', 'viewport']);
      for (const expression of state.expressions) expect(Object.keys(expression).sort()).toEqual(['id', 'text', 'visible']);
    }
  });

  it('keeps the graph view and entries it does not know when undoing a table', () => {
    const other = { kind: 'other-table' };
    const graphTable = { start: 2000, step: 1 };
    const { store, saved } = setup({
      v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [graphTable, other],
      expressions: [{ id: 'e1', text: '', visible: true }]
    }, ['graphing']);
    const table = store.addTable(null)!;
    store.setCell(table, 0, 0, '2000');
    store.setCell(table, 0, 1, '1e6');
    const viewport = { xMin: 1999, xMax: 2003, yMin: 900_000, yMax: 1_200_000 };
    store.setView(viewport);
    expect(store.state.tables[0]).toEqual(graphTable);
    expect(store.state.tables).toContainEqual(other);
    expect(store.sheet.tables).toMatchObject([{ id: table, rows: [['2000', '1e6']] }]);
    store.undo();
    store.undo();
    store.undo();
    expect(store.sheet.tables).toEqual([]);
    expect(store.state).toMatchObject({ viewport });
    expect(store.state.tables[0]).toEqual(graphTable);
    expect(store.state.tables).toContainEqual(other);
    for (let step = 0; step < 3; step += 1) store.redo();
    const restored = setup(JSON.parse(JSON.stringify(saved[saved.length - 1])), ['graphing']).store;
    expect(restored.state).toMatchObject({ viewport });
    expect(restored.sheet.tables).toMatchObject([{ id: table, rows: [['2000', '1e6']] }]);
  });

  it('keeps a slider\'s ends across an undo (#363)', () => {
    const { store, saved } = setup({
      v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [null],
      expressions: [{ id: 'e1', text: 'a = 2', visible: true }, { id: 'e2', text: 'y = a x', visible: true }]
    }, ['graphing']);
    const range = { name: 'a', min: 0, max: 4, step: 0.5 };
    const ranges = { kind: 'parameters', list: [range] };
    store.setRange(range);
    expect(store.state.tables).toEqual([null, ranges]);
    // Moving the slider rewrites the row; undo brings the old value back and keeps the range as it now is.
    store.edit('e1', 'a = 2.5');
    store.undo();
    expect(texts(store)).toEqual(['a = 2', 'y = a x']);
    expect(store.state.tables).toEqual([null, ranges]);
    // Ends that cannot be used are not kept.
    store.setRange({ name: 'a', min: 4, max: 0, step: 0.5 });
    expect(store.state.tables).toEqual([null, ranges]);
    // They survive being written out and read back.
    const restored = setup(JSON.parse(JSON.stringify(saved[saved.length - 1])), ['graphing']).store;
    expect(restored.state.tables).toEqual([null, ranges]);
  });

  it('keeps a slider drag in one undo step however long it rests', () => {
    const { store, advance } = setup({
      v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [null],
      expressions: [{ id: 'e1', text: 'a = 1', visible: true }, { id: 'e2', text: 'y = a x', visible: true }]
    }, ['graphing']);
    store.edit('e1', 'a = 1.1');
    advance(500);
    store.edit('e1', 'a = 1.2');
    store.beginSliderDrag('e1');
    store.edit('e1', 'a = 2');
    advance(TYPING_BURST_MS + 500);
    store.edit('e1', 'a = 3');
    store.endSliderDrag('e1');
    expect(store.undo()).toEqual({ id: 'e1', caret: 7 });
    expect(texts(store)).toEqual(['a = 1.2', 'y = a x']);
    expect(store.undo()).toEqual({ id: 'e1', caret: 5 });
    expect(texts(store)).toEqual(['a = 1', 'y = a x']);
    expect(store.undo()).toBeNull();
  });

  it('reports an unreadable stored value until dismissed', () => {
    const { store } = setup({ v: 2, anything: true });
    expect(store.resetNotice).toBe(true);
    expect(store.state.expressions).toEqual([{ id: 'e1', text: '', visible: true }]);
    store.dismissNotice();
    expect(store.resetNotice).toBe(false);
  });

  it('notifies subscribers until they unsubscribe', () => {
    const { store } = setup();
    let calls = 0;
    const stop = store.subscribe(() => { calls += 1; });
    store.edit('e1', '1');
    stop();
    store.edit('e1', '12');
    expect(calls).toBe(1);
  });
});
