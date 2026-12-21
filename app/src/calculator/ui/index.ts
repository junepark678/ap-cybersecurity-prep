/**
 * The calculator workspace (#347): the view over the evaluator core in `../` (ADR 0004). It draws with the shared
 * primitives, takes its words from `text/calculator.ts`, and stores only the ADR 0004 state shape.
 *
 *   state.ts       the stored shape, reading and resetting it      store.ts       undo, redo, history, persistence hook
 *   editing.ts     keypad editing of a native input                keys.ts        the keypad's keys and grid
 *   evaluation.ts  one CalculatorSession per mounted workspace     format.ts      values and diagnostics in words
 *   Workspace.tsx  rows, toolbar, keypad, history, announcements   tool.tsx       the exam frame's tool and panel
 *   graph.tsx      the graph panel bound to the store (rows, angle, saved view)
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
