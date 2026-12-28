/**
 * The calculator (#717, #719): the view over the evaluator core in `../` (ADR 0004), over the field (`../field`) and
 * the graph (`../graph`). It takes its words from `text/calculator-workspace.ts` and stores only the ADR 0004 shape.
 *
 *   Calculator.tsx rows, bar, menus, keypad, layout, undo          tool.tsx       the exam frame's tool and panel
 *   state.ts       the stored shape, reading and resetting it      store.ts       changes, undo, redo, persistence hook
 *   sheet.ts       its part of the stored shape (in `tables`)      evaluation.ts  one CalculatorSession per calculator
 *   reading.ts     which rows are curves, sliders, numbers, fits   layout.ts      where the parts stand, by the box's size
 *   Row.tsx, Table.tsx, Slider.tsx, Result.tsx, Cell.tsx, Pad.tsx, Popup.tsx, MainMenu.tsx: the parts
 *   numbers.ts     a number as it is read                          pad-keys.ts    the keypad's three pages
 *   line.tsx       the rows' parts for a page that is no calculator: a line's number, and what the graph draws of it
 */
export { Calculator, type CalculatorProps } from './Calculator';
export { CalculatorPanel, CalculatorStores, useCalculatorTool, type CalculatorPersistence, type CalculatorTool, type CalculatorToolOptions } from './tool';
export { CalculatorStore, type StoreOptions } from './store';
export {
  freshState, policyModes, readCalculatorState, STATE_VERSION,
  type CalculatorExpression, type CalculatorMode, type CalculatorPolicy, type CalculatorState, type StateReading
} from './state';
