import { describe, expect, it } from 'vitest';
import { readFitTable } from '../fit/state';
import { curveLook } from '../graph/colours';
import { readParameters } from '../plot/parameters';
import { evaluateRows } from '..';
import { readRows, shownOf, valuesAt } from './reading';
import { colourOf, readSheet, withSheet } from './sheet';
import { readCalculatorState, type CalculatorState } from './state';
import { CalculatorStore } from './store';

function setup(stored?: unknown, modes: ('scientific' | 'graphing')[] = ['graphing']) {
  let time = 0;
  const saved: CalculatorState[] = [];
  const store = new CalculatorStore({ stored, modes, onChange: state => { saved.push(state); }, now: () => time });
  return { store, saved, advance: (ms: number) => { time += ms; } };
}
const last = (saved: readonly CalculatorState[]): CalculatorState => saved[saved.length - 1]!;
const order = (store: CalculatorStore) => store.sheet.items.map(item => item.id);
const FIELDS = ['angle', 'expressions', 'mode', 'tables', 'v', 'viewport'];

describe('the workspace kept inside the stored shape of version 1 (#717)', () => {
  it('stores nothing of its own for rows alone, and exactly the six fields always', () => {
    const { store, saved } = setup();
    store.edit('e1', 'y=x^2');
    store.insert('e1', '2+3');
    expect(last(saved).tables).toEqual([]);
    const table = store.addTable(null)!;
    store.setCell(table, 0, 0, '1');
    store.setModel(table, 'linear');
    store.toggleFraction('e2');
    store.setSplit(0.4);
    store.setKeypad(true);
    for (const state of saved) expect(Object.keys(state).sort()).toEqual(FIELDS);
    expect(last(saved).v).toBe(1);
    expect(last(saved).tables).toEqual([
      null,
      { kind: 'paired-data', id: 't1', rows: [['1', '']], model: 'linear', prediction: '', fit: true, visible: true },
      { kind: 'workspace', order: ['e1', 'e2', 't1'], colours: { t1: 2 }, fractions: ['e2'], split: 0.4, keypad: true }
    ]);
  });

  it('is read back as it was written, by this reader and by the one of the old interface', () => {
    const { store, saved } = setup();
    store.edit('e1', 'y=a*x');
    store.insert('e1', 'a = 2');
    const table = store.addTable('e1')!;
    store.setCell(table, 0, 0, '1');
    store.setCell(table, 0, 1, '2');
    store.setValues('e1');
    store.setRange({ name: 'a', min: 0, max: 5, step: 0.05 });
    const stored = JSON.parse(JSON.stringify(last(saved)));
    const again = setup(stored).store;
    expect(order(again)).toEqual(['e1', 't1', 'e2']);
    expect(again.sheet).toEqual(store.sheet);
    expect(again.state).toEqual(store.state);
    // The old interface opens it: its rows, and the first table as its one table of data.
    expect(readCalculatorState(stored, ['graphing']).state.expressions.map(row => row.text)).toEqual(['y=a*x', 'a = 2']);
    expect(readFitTable(stored.tables).rows).toEqual([['1', '2']]);
    expect(readParameters(stored.tables)).toEqual([{ name: 'a', min: 0, max: 5, step: 0.05 }]);
  });

  it('opens what the old interface stored: its table is the first table, fitted as it was drawn', () => {
    const old = { v: 1, angle: 'degrees', mode: 'graphing', viewport: null, expressions: [{ id: 'e1', text: 'x', visible: true }],
      tables: [{ rows: [] }, { kind: 'paired-data', rows: [['1', '2'], ['2', '4']], model: 'quadratic', prediction: '3' }, { kind: 'parameters', list: [] }] };
    const { store } = setup(old);
    expect(order(store)).toEqual(['e1', 't1']);
    expect(store.sheet.tables).toEqual([{ id: 't1', rows: [['1', '2'], ['2', '4']], model: 'quadratic', visible: true }]);
    // What it does not know stays where it was.
    store.edit('e1', 'x+1');
    expect(store.state.tables[0]).toEqual({ rows: [] });
    expect(store.state.tables).toContainEqual({ kind: 'parameters', list: [] });
  });

  it('leaves out what cannot be used and still opens', () => {
    const state = readCalculatorState({ v: 1, angle: 'radians', mode: 'graphing', viewport: null,
      expressions: [{ id: 'e1', text: '1', visible: true }, { id: 'e2', text: '2', visible: true }],
      tables: [null, { kind: 'workspace', order: ['e9', 'e2', 7, 'e2'], colours: { e1: 99, e2: 3, zz: 'red' }, values: { e1: ['1', 5], e7: ['1'] }, fractions: 'e1', split: 7, keypad: 'yes' },
        { kind: 'paired-data', id: 'e1', rows: [['1', '2']] }, { kind: 'paired-data', id: 't4', rows: 'no' }] }, ['graphing']).state;
    const sheet = readSheet(state);
    // The rows stand as `expressions` has them, so that an older app and this one show one order.
    expect(sheet.items).toEqual([{ kind: 'row', id: 'e1' }, { kind: 'row', id: 'e2' }, { kind: 'table', id: 't1' }]);
    expect(colourOf(sheet, 'e2')).toBe(3);
    expect(colourOf(sheet, 'e1')).toBe(0);
    expect(sheet).toMatchObject({ values: {}, fractions: [], split: null, keypad: null });
    expect(withSheet(state, sheet).expressions.map(row => row.id)).toEqual(['e1', 'e2']);
  });

  it('gives a new row the colour the fewest have, and keeps a row its colour when others go', () => {
    const { store } = setup();
    const ids = ['e1', store.insert()!, store.insert()!, store.insert()!];
    expect(ids.map(id => colourOf(store.sheet, id))).toEqual([0, 1, 2, 3]);
    store.removeItem('e2');
    const next = store.insert()!;
    expect(next).toBe('e5');
    expect(colourOf(store.sheet, next)).toBe(1);
    expect(colourOf(store.sheet, 'e3')).toBe(2);
  });

  it('goes on past the sixth colour with a number that has a line style, and takes a freed colour first', () => {
    const { store, saved } = setup();
    const ids = ['e1', ...Array.from({ length: 9 }, () => store.insert()!)];
    expect(ids.map(id => colourOf(store.sheet, id))).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    // The seventh has the first colour again and is told from the first by its dashes.
    expect(curveLook(6, 'light').colour).toBe(curveLook(0, 'light').colour);
    expect(curveLook(0, 'light').dash).toEqual([]);
    expect(curveLook(6, 'light').dash.length).toBeGreaterThan(0);
    // It is read back as it was written.
    const again = new CalculatorStore({ stored: last(saved), modes: ['graphing'] });
    expect(ids.map(id => colourOf(again.sheet, id))).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    expect(readRows(again.state, again.sheet, 'radians', true).graphRows.map(row => row.colour)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8, 9]);
    // A plain line that went is taken before another dashed one, and a dashed one before a second kind of dashes.
    const taken = (id: string): number => colourOf(store.sheet, id);
    store.removeItem(ids[2]!);
    expect(taken(store.insert()!)).toBe(2);
    store.removeItem(ids[7]!);
    expect(taken(store.insert()!)).toBe(7);
    expect(taken(store.insert()!)).toBe(10);
    // A table has a number of the same row.
    expect(taken(store.addTable()!)).toBe(11);
    // A number that no line style is written for is not kept.
    const odd = { ...last(saved), tables: [null, { kind: 'workspace', colours: { e1: 36, e2: 35, e3: -1, e4: 2.5 } }] };
    const read = readSheet(readCalculatorState(odd, ['graphing']).state);
    expect([colourOf(read, 'e1'), colourOf(read, 'e2'), colourOf(read, 'e3'), colourOf(read, 'e4')]).toEqual([0, 35, 2, 3]);
  });

  it('tells the rows of an old sheet apart that have one colour: the later ones get dashes (#720 K7)', () => {
    const old = {
      v: 1, angle: 'radians', mode: 'graphing', viewport: null,
      expressions: ['e1', 'e7', 'e2', 'e13'].map(id => ({ id, text: 'y=x', visible: true })),
      tables: [null, { kind: 'paired-data', rows: [['1', '2'], ['2', '3']], model: 'linear', prediction: '' }]
    };
    const { store, saved } = setup(old);
    expect(order(store)).toEqual(['e1', 'e7', 'e2', 'e13', 't1']);
    expect(order(store).map(id => colourOf(store.sheet, id))).toEqual([0, 6, 1, 12, 18]);
    // Nothing is written for it until something changes, and then it is read back the same.
    expect(saved).toEqual([]);
    store.edit('e2', 'y=2x');
    const again = setup(JSON.parse(JSON.stringify(last(saved)))).store;
    expect(order(again).map(id => colourOf(again.sheet, id))).toEqual([0, 6, 1, 12, 18]);
    // A colour that is written stays, and the row without one goes round it.
    const written = { ...old, tables: [null, { kind: 'workspace', colours: { e7: 0 } }] };
    const read = readSheet(readCalculatorState(written, ['graphing']).state);
    expect(['e1', 'e7', 'e2', 'e13'].map(id => colourOf(read, id))).toEqual([6, 0, 1, 12]);
  });

  it('puts the first table in the place of the one empty row, and undo brings the row back', () => {
    const { store } = setup();
    const table = store.addTable(null)!;
    expect(order(store)).toEqual([table]);
    expect(store.state.expressions).toEqual([]);
    expect(colourOf(store.sheet, table)).toBe(0);
    store.undo();
    expect(order(store)).toEqual(['e1']);
    // A row with something in it stays, and so does an empty one among others.
    store.edit('e1', '2+3');
    const kept = store.addTable(null)!;
    expect(order(store)).toEqual(['e1', kept]);
    const { store: other } = setup();
    const second = other.insert('e1')!;
    const third = other.addTable(null)!;
    expect(order(other)).toEqual(['e1', second, third]);
  });

  it('undoes deleting, clearing and reordering, and keeps what the eye chose', () => {
    const { store } = setup();
    store.edit('e1', 'y=x');
    store.insert('e1', '1/2');
    const table = store.addTable(null)!;
    store.setCell(table, 0, 0, '3');
    store.setView({ xMin: -1, xMax: 1, yMin: -1, yMax: 1 });
    const before = JSON.stringify(store.state);
    expect(store.reorder(table, 0)).toBe(true);
    expect(order(store)).toEqual(['t1', 'e1', 'e2']);
    store.undo();
    expect(JSON.stringify(store.state)).toBe(before);
    expect(store.removeItem('e1')).toBe('e2');
    expect(store.state.expressions.map(row => row.id)).toEqual(['e2']);
    store.undo();
    expect(JSON.stringify(store.state)).toBe(before);
    expect(store.removeItem(table)).toBe('e2');
    store.undo();
    expect(JSON.stringify(store.state)).toBe(before);
    expect(store.clearable).toBe(true);
    const fresh = store.clear();
    expect(store.state).toMatchObject({ expressions: [{ id: fresh, text: '', visible: true }], viewport: null });
    expect(store.sheet.tables).toEqual([]);
    expect(store.clearable).toBe(false);
    store.undo();
    expect(JSON.stringify(store.state)).toBe(before);
    // A fraction, the divider and the keypad are not steps: undo leaves them as they are now.
    store.insert(null, '3');
    store.toggleFraction('e2');
    store.setSplit(0.3);
    store.undo();
    expect(store.sheet).toMatchObject({ fractions: ['e2'], split: 0.3 });
    expect(order(store)).toEqual(['e1', 'e2', 't1']);
  });

  it('counts rows, tables and fitted curves against the 32 of the engine', () => {
    const { store } = setup();
    const table = store.addTable(null)!;
    store.setModel(table, 'linear');
    let added = 0;
    while (store.insert() !== null) added += 1;
    // The table stands where the empty row stood, so it and its curve leave thirty.
    expect(added).toBe(30);
    expect(store.canInsert).toBe(false);
    expect(store.addTable(null)).toBeNull();
    store.setModel(table, null);
    expect(store.canInsert).toBe(true);
  });

  it('types a table like a sheet: it grows to the cell and lets empty lines at its end go', () => {
    const { store, advance } = setup();
    const table = store.addTable(null)!;
    store.setCell(table, 2, 1, '5');
    expect(store.sheet.tables[0]!.rows).toEqual([['', ''], ['', ''], ['', '5']]);
    advance(5000);
    store.setCell(table, 2, 1, '');
    expect(store.sheet.tables[0]!.rows).toEqual([['', '']]);
    store.undo();
    expect(store.sheet.tables[0]!.rows).toEqual([['', ''], ['', ''], ['', '5']]);
    const row = store.insert(null, 'y=x')!;
    store.setValues(row);
    store.setValueCell(row, 6, '9');
    expect(store.sheet.values[row]).toEqual(['-2', '-1', '0', '1', '2', '', '9']);
    store.setValues(row, null);
    expect(store.sheet.values).toEqual({});
  });
});

describe('what the rows are read as (#717)', () => {
  const read = (texts: readonly string[], tables: unknown[] = [], graph = true) => {
    const { store } = setup({ v: 1, angle: 'radians', mode: 'graphing', viewport: null, tables,
      expressions: texts.map((text, index) => ({ id: `e${index + 1}`, text, visible: true })) });
    return { store, reading: readRows(store.state, store.sheet, 'radians', graph) };
  };

  it('draws a row in x, shows a number as a number, and has no graph for numbers alone', () => {
    const { reading } = read(['y=x^2-4x+1', '2/3+1/6', 'sin(30)']);
    expect([...reading.curves]).toEqual(['e1']);
    expect(reading.drawable).toBe(true);
    expect(reading.graphRows.map(row => [row.id, row.visible])).toEqual([['e1', true], ['e2', false], ['e3', false]]);
    expect(read(['2+3', 'sqrt(2)']).reading.drawable).toBe(false);
    expect(read(['y=x'], [], false).reading.drawable).toBe(false);
  });

  it('calls what only a graph shows no fault where there is no graph', () => {
    const shown = (text: string, graph: boolean) => {
      const { store, reading } = read([text], [], graph);
      const row = store.state.expressions[0]!;
      return shownOf(row, evaluateRows(reading.engine)[0], reading.curves.has('e1'), reading.stated.has('e1'), false, graph).kind;
    };
    expect(['y = 2x', 'x^2+y^2=4', 'x<3', '(cos(t), sin(t))'].map(text => shown(text, false))).toEqual(['graphless', 'graphless', 'graphless', 'graphless']);
    expect(['x = 3', 'x^2+y^2=4'].map(text => shown(text, true))).toEqual(['none', 'none']);
    // A number is a number with or without a graph, and a row that cannot be read is a fault in both.
    expect([shown('2+3', false), shown('2+', false), shown('2+', true)]).toEqual(['value', 'problem', 'problem']);
  });

  it('gives x and y a value where there is no graph, and leaves a curve a curve (#720 T5)', () => {
    const shownAll = (texts: readonly string[], graph: boolean) => {
      const { store, reading } = read(texts, [], graph);
      const outputs = evaluateRows(reading.engine);
      return store.state.expressions.map((row, index) => {
        const shown = shownOf(row, outputs[index], reading.curves.has(row.id), reading.stated.has(row.id), false, graph);
        return shown.kind === 'value' ? shown.value : shown.kind === 'problem' ? shown.failure.code : shown.kind;
      });
    };
    expect(shownAll(['x = 3', '2x+1', 'y = 2', 'x^2+y', 'f(x) = x^2', 'f(4)+x', 'integral(x^2, 0, x)'], false)).toEqual(['none', 7, 'none', 11, 'none', 19, 9]);
    // A curve and a region still need a graph, and x without a row for it has no value, as before.
    expect(shownAll(['y = 2x+1', 'x^2+y^2 = 4', 'x < 3', '2x+1'], false)).toEqual(['graphless', 'graphless', 'graphless', 'unknownName']);
    expect(shownAll(['x = 3', 'y = 2x+1', 'x = y'], false)).toEqual(['none', 'graphless', 'graphless']);
    // The rows as they are written stay as they are: only the engine has another letter, of the same length.
    const { store, reading } = read(['x = 3', '2x+1'], [], false);
    expect(store.state.expressions.map(row => row.text)).toEqual(['x = 3', '2x+1']);
    expect(reading.engine.map(row => row.text.length)).toEqual([5, 4]);
    expect(reading.engine[0]!.text).not.toBe('x = 3');
    expect(reading.sliders.get('e1')?.row.name).toBe('x');
    expect([...reading.stated]).toEqual(['e1']);
    // With a graph x = 3 is a line, and nothing is another letter.
    expect(read(['x = 3', '2x+1']).reading.engine.map(row => row.text)).toEqual(['x = 3', '2x+1']);
    expect(shownAll(['x = 3', '2x+1'], true)).toEqual(['none', 'none']);
  });

  it('says the range a path is drawn over while none is written (#720 T3)', () => {
    const paths = (texts: readonly string[], angle: 'radians' | 'degrees' = 'radians', graph = true) => {
      const { store } = read(texts);
      return [...readRows(store.state, store.sheet, angle, graph).paths].map(([id, path]) => [id, path.name, path.to]);
    };
    expect(paths(['(t^2, t^3-t)', 'r = 2cos(theta)', 'y = x', '(cos(t), sin(t)): -2<=t<=2', 'r = theta: 0<=theta<=6']))
      .toEqual([['e1', 't', '2pi'], ['e2', 'theta', '2pi']]);
    expect(paths(['(t^2, t^3-t)', 'r = 1+cos(theta)'], 'degrees')).toEqual([['e1', 't', '360'], ['e2', 'theta', '360']]);
    // A path that is not drawn has no range to say: one with a letter that has no value, and any where there is no graph.
    expect(paths(['(a*t, t)'])).toEqual([]);
    expect(paths(['(t^2, t^3-t)'], 'radians', false)).toEqual([]);
    // As it is written, it is the range the engine reads.
    const { store } = read(['(t^2, t^3-t):0<=t<=2pi']);
    expect(readRows(store.state, store.sheet, 'radians', true).curves.has('e1')).toBe(true);
  });

  it('offers a slider for each letter without a value, and gives the row that states one a slider', () => {
    const { reading } = read(['y=a*x+b', 'a = 1']);
    expect(reading.offers.get('e1')).toEqual([{ name: 'b' }]);
    expect(reading.sliders.get('e2')?.row).toMatchObject({ name: 'a', value: 1 });
    expect([...reading.stated]).toEqual(['e2']);
    expect([...reading.curves]).toEqual([]);
    expect(read(['y=a*x+b', 'a = 1', 'b = 2']).reading.curves.has('e1')).toBe(true);
  });

  it('gives a slider to a letter only once another row uses it: a constant alone is one line', () => {
    expect([...read(['a = 2', 'y=ax+b', 'P = 1200']).reading.sliders.keys()]).toEqual(['e1']);
    expect([...read(['P = 1200', 'a = 5', '7*8']).reading.sliders.keys()]).toEqual([]);
    // A letter before a bracket is a factor when it has a value.
    expect([...read(['f = 2', 'f(3)']).reading.sliders.keys()]).toEqual(['e1']);
  });

  it('offers each letter of a product written without signs', () => {
    expect(read(['y=ax+b']).reading.offers.get('e1')).toEqual([{ name: 'a' }, { name: 'b' }]);
    expect(read(['y=ax+b', 'a = 2']).reading.offers.get('e1')).toEqual([{ name: 'b' }]);
    expect(read(['rate = 3', 'y=rate x']).reading.curves.has('e2')).toBe(true);
  });

  it('fits a table under the first free name, as a function the rows can call', () => {
    const tables = [null, { kind: 'paired-data', id: 't1', rows: [['1', '2'], ['2', '4'], ['3', '6']], model: 'linear', prediction: '', fit: true, visible: true }];
    const { reading, store } = read(['f(x)=x', 'g(10)'], tables);
    const fit = reading.fits.get('t1')!;
    expect(fit.name).toBe('g');
    expect(fit.result.status).toBe('fit');
    // No colour is stored here: the table has the first row's, with dashes.
    expect(reading.graphPoints).toEqual([{ id: 't1', colour: 6, visible: true, points: [{ x: 1, y: 2 }, { x: 2, y: 4 }, { x: 3, y: 6 }] }]);
    expect(reading.graphRows.filter(row => row.kind === 'fit').map(row => row.id)).toEqual(['t1-fit']);
    expect(reading.drawable).toBe(true);
    expect(valuesAt(reading.engine, 'radians', 'e1', ['2', '', 'x'])).toEqual([2, null, null]);
    expect(store.sheet.tables[0]!.model).toBe('linear');
  });
});

it('has 0 in a table where a row has 0: a sine at a whole number of half turns (#720)', () => {
  const at = (texts: readonly string[], xs: readonly string[]) => valuesAt(texts.map((text, index) => ({ id: `e${index}`, text, visible: true })), 'radians', 'e0', xs);
  expect(at(['f(x)=sin(pi x)'], ['1', '2', '0.5'])).toEqual([0, 0, 1]);
  expect(at(['f(x)=x+sin(pi)'], ['0'])).toEqual([0]);
  expect(at(['f(x)=g(x)', 'g(x)=cos(pi x/2)'], ['1'])).toEqual([0]);
  expect(at(['f(x)=a x', 'a=cos(pi/2)'], ['1'])).toEqual([0]);
  // A function with the parameter of another as a row of its own is called by name.
  expect(at(['f(x)=g(x)', 'g(t)=sin(pi t)', 't=5'], ['1'])).toEqual([0]);
  expect(at(['g(t)=sin(pi t)', 't=5'], ['1'])).toEqual([0]);
});
