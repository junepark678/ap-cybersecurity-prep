/**
 * The calculator workspace (#347): the view over the evaluator core in `../` (ADR 0004). It draws with the shared
 * primitives, takes its words from `text/calculator.ts`, and stores only the ADR 0004 state shape.
 *
 *   state.ts       the stored shape, reading and resetting it      store.ts       undo, redo, history, persistence hook
 *   editing.ts     keypad editing of a native input                keys.ts        the keypad's keys and grid
 *   evaluation.ts  one CalculatorSession per mounted workspace     format.ts      values and diagnostics in words
 *   Workspace.tsx  rows, toolbar, keypad, history, announcements   tool.tsx       the exam frame's tool and panel
 *   graph.tsx      the graph panel bound to the store (rows, angle, saved view)
 *
 * The workspace made again (#717) stands beside it until the old one is taken out (#719): `Calculator` in
 * Calculator.tsx, over the field (`../field`) and the graph (`../graph`), on the same store and the same stored shape.
 * It is not exported here yet, so that the app does not carry both: import it from `./Calculator`.
 *
 *   Calculator.tsx rows, bar, menus, keypad, layout, undo          sheet.ts       its part of the stored shape (in `tables`)
 *   reading.ts     which rows are curves, sliders, numbers, fits   layout.ts      where the parts stand, by the box's size
 *   Row.tsx, Table.tsx, Slider.tsx, Result.tsx, Cell.tsx, Pad.tsx, Popup.tsx, MainMenu.tsx: the parts
 *   numbers.ts     a number as it is read                          pad-keys.ts    the keypad's three pages
 *   line.tsx       the rows' parts for a page that is no calculator: a line's number, and what the graph draws of it
 */
export { CalculatorWorkspace, type CalculatorWorkspaceProps } from './Workspace';
export { CalculatorPanel, CalculatorStores, useCalculatorTool, type CalculatorPersistence, type CalculatorTool, type CalculatorToolOptions } from './tool';
export { CalculatorStore, type HistoryEntry, type StoreOptions } from './store';
export { WorkspaceGraph, type WorkspaceGraphProps } from './graph';
export {
  freshState, policyModes, readCalculatorState, STATE_VERSION,
  type CalculatorExpression, type CalculatorMode, type CalculatorPolicy, type CalculatorState, type StateReading
} from './state';
export { applyKey, field, type EditKey, type Field } from './editing';
export { formatValue } from './format';
