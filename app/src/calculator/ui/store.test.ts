import { describe, expect, it } from 'vitest';
import { readFitTable } from '../fit/state';
import { LIMITS } from '../limits';
import type { CalculatorState } from './state';
import { CalculatorStore, HISTORY_LIMIT, TYPING_BURST_MS } from './store';

function setup(stored?: unknown, modes: ('scientific' | 'graphing')[] = ['scientific', 'graphing']) {
  let time = 0;
  const saved: CalculatorState[] = [];
  const store = new CalculatorStore({ stored, modes, onChange: state => { saved.push(state); }, now: () => time });
  return { store, saved, advance: (ms: number) => { time += ms; } };
}
const texts = (store: CalculatorStore) => store.state.expressions.map(item => item.text);
const ids = (store: CalculatorStore) => store.state.expressions.map(item => item.id);

describe('the calculator store (#347)', () => {
  it('adds, edits, moves, hides and deletes expressions', () => {
    const { store } = setup();
    store.edit('e1', '1+1');
    expect(store.add('e1', 'a=2')).toBe('e2');
    expect(store.add(null)).toBe('e3');
    expect(texts(store)).toEqual(['1+1', 'a=2', '']);
    expect(store.move('e3', -1)).toBe(2);
    expect(ids(store)).toEqual(['e1', 'e3', 'e2']);
    expect(store.move('e1', -1)).toBeNull();
    expect(store.move('e2', 1)).toBeNull();
    expect(store.toggleVisible('e2')).toBe(false);
    expect(store.state.expressions[2]).toEqual({ id: 'e2', text: 'a=2', visible: false });
    expect(store.remove('e3')).toBe('e2');
    expect(store.remove('e2')).toBe('e1');
    expect(ids(store)).toEqual(['e1']);
  });

  it('leaves one empty expression under a new id when the last one is deleted or all are cleared', () => {
    const { store } = setup();
    store.edit('e1', '5');
    expect(store.remove('e1')).toBe('e2');
    expect(store.state.expressions).toEqual([{ id: 'e2', text: '', visible: true }]);
    store.edit('e2', '6');
    store.add('e2', '7');
    store.setAngle('degrees');
    expect(store.clearAll()).toBe('e4');
    expect(store.state.expressions).toEqual([{ id: 'e4', text: '', visible: true }]);
    expect(store.state.angle).toBe('degrees');
  });

  it('gives every added expression a new id after a stored e999999999, the undo and redo steps included', () => {
    const { store } = setup({ v: 1, angle: 'radians', mode: 'scientific', viewport: null, tables: [], expressions: [{ id: 'e999999999', text: '1', visible: true }] });
    const first = store.add('e999999999');
    const second = store.add(first);
    expect(ids(store)).toEqual(['e999999999', 'e1000000000', 'e1000000001']);
    expect(new Set([first, second]).size).toBe(2);
    // Delete the newest and undo back past both additions: a new expression still takes an id no step holds.
    store.remove(second!);
    store.undo();
    store.undo();
    store.undo();
    expect(ids(store)).toEqual(['e999999999']);
    expect(store.add('e999999999')).toBe('e1000000002');
    // A redo step holds its ids too: the cleared calculator's new row takes one no undo can bring back.
    store.undo();
    expect(store.canRedo).toBe(true);
    const cleared = store.clearAll();
    expect(['e999999999', 'e1000000000', 'e1000000001', 'e1000000002']).not.toContain(cleared);
  });

  it('stops at the row limit', () => {
    const { store } = setup();
    for (let index = 1; index < LIMITS.maxRows; index += 1) expect(store.add(null)).not.toBeNull();
    expect(store.state.expressions).toHaveLength(LIMITS.maxRows);
    expect(store.add(null)).toBeNull();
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
    expect(store.canUndo).toBe(false);
    expect(store.undo()).toBeNull();
    expect(store.redo()).toEqual({ id: 'e1', caret: 6 });
    expect(store.redo()).toEqual({ id: 'e1', caret: 8 });
    expect(store.canRedo).toBe(false);
  });

  it('starts a new undo step when typing moves to another expression or after a checkpoint', () => {
    const { store } = setup();
    store.edit('e1', '1');
    store.add('e1');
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
    store.add('e1', 'a^2');
    store.setAngle('degrees');
    store.toggleVisible('e2');
    store.move('e2', -1);
    store.remove('e1');
    store.clearAll();
    for (let step = 0; step < 4; step += 1) store.undo();
    expect(store.state.expressions).toEqual([{ id: 'e1', text: 'a=2', visible: true }, { id: 'e2', text: 'a^2', visible: true }]);
    expect(store.state.angle).toBe('degrees');
    store.undo();
    expect(store.state.angle).toBe('radians');
  });

  it('a new change after an undo drops the redo steps', () => {
    const { store } = setup();
    store.edit('e1', '1');
    store.undo();
    store.add(null);
    expect(store.canRedo).toBe(false);
  });

  it('switches mode only among the allowed modes, keeping every expression, and not as an undo step', () => {
    const { store } = setup();
    store.edit('e1', 'f(x)=x^2');
    store.add('e1', 'f(3)');
    store.setMode('graphing');
    expect(store.state.mode).toBe('graphing');
    expect(texts(store)).toEqual(['f(x)=x^2', 'f(3)']);
    store.undo();
    expect(store.state.mode).toBe('graphing');
    expect(texts(store)).toEqual(['f(x)=x^2']);
    const single = setup(undefined, ['scientific']).store;
    single.setMode('graphing');
    expect(single.state.mode).toBe('scientific');
  });

  it('saves the graph view and tables (#349) as a view change, not an undo step, and keeps them through undo and redo', () => {
    const { store, saved, advance } = setup();
    store.edit('e1', 'x^2');
    const view = { xMin: -2, xMax: 2, yMin: -1, yMax: 3 };
    // Only the graph's own table, the first, is taken from it: the entries after it are the store's paired data.
    const tables = [{ start: -2, step: 0.5 }, { stale: 'copy of the paired data' }];
    store.setPlotState(view, tables);
    expect(store.state.viewport).toEqual(view);
    expect(store.state.tables).toEqual([tables[0]]);
    expect(saved[saved.length - 1]!.viewport).toEqual(view);
    // The same view again is no change.
    const count = saved.length;
    store.setPlotState({ ...view }, [...tables]);
    expect(saved.length).toBe(count);
    // Undo takes back the edit and leaves the view where it is; so does redo.
    advance(TYPING_BURST_MS);
    store.edit('e1', 'x^3');
    store.undo();
    expect(texts(store)).toEqual(['x^2']);
    expect(store.state.viewport).toEqual(view);
    store.setPlotState({ xMin: 0, xMax: 1, yMin: 0, yMax: 1 }, tables);
    store.redo();
    expect(texts(store)).toEqual(['x^3']);
    expect(store.state.viewport).toEqual({ xMin: 0, xMax: 1, yMin: 0, yMax: 1 });
    // Clearing every expression keeps the view.
    store.clearAll();
    expect(store.state.viewport).toEqual({ xMin: 0, xMax: 1, yMin: 0, yMax: 1 });
  });

  it('hands every change to onChange as the ADR state shape and nothing else', () => {
    const { store, saved } = setup();
    store.edit('e1', '2+2');
    store.record('2+2', '= 4');
    store.setMode('graphing');
    store.undo();
    expect(saved.length).toBe(3);
    for (const state of saved) {
      expect(Object.keys(state).sort()).toEqual(['angle', 'expressions', 'mode', 'tables', 'v', 'viewport']);
      for (const expression of state.expressions) expect(Object.keys(expression).sort()).toEqual(['id', 'text', 'visible']);
    }
    expect(JSON.stringify(saved)).not.toContain('= 4');
  });

  it('keeps the graph view and other tables when undoing paired-data edits', () => {
    const other = { kind: 'other-table' };
    const { store, saved } = setup({
      v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [null, other],
      expressions: [{ id: 'e1', text: '', visible: true }]
    }, ['graphing']);
    const empty = readFitTable(store.state.tables);
    const data = { ...empty, rows: [['2000', '1e6'], ['2001', '1.01e6']] as const, prediction: '2002' };
    store.setFitTable(data);
    const viewport = { xMin: 1999, xMax: 2003, yMin: 900_000, yMax: 1_200_000 };
    const graphTable = { start: 2000, step: 1 };
    store.setPlotState(viewport, [graphTable, other]);
    expect(store.state.tables).toEqual([graphTable, other, data]);
    store.undo();
    expect(store.state).toMatchObject({ viewport, tables: [graphTable, other] });
    store.redo();
    const restored = setup(JSON.parse(JSON.stringify(saved[saved.length - 1])), ['graphing']).store;
    expect(restored.state).toMatchObject({ viewport, tables: [graphTable, other, data] });
    expect(readFitTable(restored.state.tables)).toEqual(data);
  });

  it('keeps the graph-owned parameter ranges across a save of the view and an undo (#363)', () => {
    const { store, saved } = setup({
      v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables: [null],
      expressions: [{ id: 'e1', text: 'a = 2', visible: true }, { id: 'e2', text: 'y = a x', visible: true }]
    }, ['graphing']);
    const ranges = { kind: 'parameters', list: [{ name: 'a', min: 0, max: 4, step: 0.5 }] };
    store.setPlotState({ xMin: -5, xMax: 5, yMin: -5, yMax: 5 }, [null, ranges]);
    expect(store.state.tables).toEqual([null, ranges]);
    // Moving the slider rewrites the row; undo brings the old value back and keeps the range as it now is.
    store.edit('e1', 'a = 2.5');
    store.undo();
    expect(texts(store)).toEqual(['a = 2', 'y = a x']);
    expect(store.state.tables).toEqual([null, ranges]);
    // A save of the view without ranges leaves the saved ones alone.
    store.setPlotState({ xMin: -4, xMax: 4, yMin: -4, yMax: 4 }, [null]);
    expect(store.state.tables).toEqual([null, ranges]);
    // They survive being written out and read back.
    const restored = setup(JSON.parse(JSON.stringify(saved[saved.length - 1])), ['graphing']).store;
    expect(restored.state.tables).toEqual([null, ranges]);
  });

  it('keeps history newest first, once for a repeat, capped, and clears it without touching the expressions', () => {
    const { store } = setup();
    store.edit('e1', '1+1');
    store.record('1+1', '= 2');
    store.record('1+1', '= 2');
    store.record('  ', '');
    store.record('2+2', '= 4');
    expect(store.history.map(entry => entry.text)).toEqual(['2+2', '1+1']);
    for (let index = 0; index < HISTORY_LIMIT + 5; index += 1) store.record(`${index}`, `= ${index}`);
    expect(store.history).toHaveLength(HISTORY_LIMIT);
    expect(store.history[0]!.text).toBe(`${HISTORY_LIMIT + 4}`);
    store.clearHistory();
    expect(store.history).toEqual([]);
    expect(texts(store)).toEqual(['1+1']);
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
