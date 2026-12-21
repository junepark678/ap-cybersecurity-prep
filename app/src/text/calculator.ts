/**
 * Every word the calculator workspace (#347, ADR 0004) shows or speaks, in our own words. Key names are what a screen
 * reader says for a keypad key; the key faces themselves are symbols and the ASCII the key types.
 */
export const calculatorText = {
  calculator: 'Calculator',
  closeCalculator: 'Close calculator',
  // The panel in the exam frame (#350): docked at the right until it is moved or resized, then floating.
  movePanel: 'Move calculator',
  resizePanel: 'Resize calculator',
  dockPanel: 'Dock calculator at the right',
  moveHint: 'Arrow keys move the calculator; Shift with an arrow key moves it farther. Its title bar can also be dragged.',
  resizeHint: 'Arrow keys make the calculator wider, narrower, taller or shorter; Shift takes larger steps. Its corner and edges can also be dragged.',
  workspace: 'Calculator workspace',
  controls: 'Calculator controls',

  // Modes and angle unit (ADR 0003 section 5, ADR 0004 section 2).
  mode: 'Mode',
  modeScientific: 'Scientific',
  modeGraphing: 'Graphing',
  angle: 'Angle unit',
  radians: 'Radians',
  degrees: 'Degrees',

  // Whole-workspace actions.
  undo: 'Undo',
  redo: 'Redo',
  clearAll: 'Clear all',
  addExpression: 'Add expression',

  // One expression row. Rows are numbered from 1 in the order shown.
  expressions: 'Expressions',
  expressionLabel: 'Expression {number}',
  showExpression: 'Show expression {number}',
  moveUp: 'Move expression {number} up',
  moveDown: 'Move expression {number} down',
  deleteExpression: 'Delete expression {number}',
  selectProblem: 'Select the problem in expression {number}',
  selectProblemShort: 'Select',
  resultHidden: 'Hidden. Its result is not shown.',
  resultPending: 'Working…',
  // The inputs shown could not be computed (an internal failure, not a problem in the expression). Also announced.
  resultFailed: 'Could not compute this. Edit to try again.',
  resultDefinesFunction: 'Defines {name}({parameter})',
  // Graphing mode: a row in x that the graph draws (x^2-2), which has no single value (#349).
  resultGraphed: 'Graphed as {name}',
  resultVariable: '{name} = {value}',
  resultValue: '= {value}',
  resultEmpty: 'Empty',
  problemAt: 'Problem at characters {start} to {end}.',
  problemAtEnd: 'Problem at the end of the expression.',
  problemAtCharacter: 'Problem at character {start}.',
  rowLimit: 'A calculator holds at most {limit} expressions.',
  keysHint: 'Enter moves to the next expression. Alt with Up or Down moves an expression.',

  // Diagnostic titles by code (ADR 0004 section 3). The evaluator adds a sentence about the particular problem.
  errorSyntax: 'Check the syntax',
  errorUnknownName: 'Unknown name',
  errorArity: 'Wrong number of inputs',
  errorLimitExceeded: 'Too long',
  errorInvalidDomain: 'Outside the domain',
  errorDivisionByZero: 'Division by zero',
  errorOverflow: 'Too large',
  errorBudgetExceeded: 'Too much work',
  errorCycle: 'Circular definition',
  errorNumeric: 'No result',

  // Announcements in the polite status region.
  announceValue: 'Expression {number}: {result}',
  // A committed expression deleted or edited before its result arrived is named by its committed text. (A definition's
  // result, such as `r = 2`, already names it and is said alone.)
  announceValueOf: '{text} {result}',
  announceAdded: 'Expression {number} added.',
  announceDeleted: 'Expression {number} deleted. Undo brings it back.',
  announceMoved: 'Expression moved to position {number}.',
  announceHidden: 'Expression {number} hidden.',
  announceShown: 'Expression {number} shown.',
  announceCleared: 'All expressions cleared. Undo brings them back.',
  announceUndo: 'Last change undone.',
  announceRedo: 'Change redone.',
  announceNothingToUndo: 'Nothing to undo.',
  announceNothingToRedo: 'Nothing to redo.',
  announceNothingToDelete: 'Nothing to delete.',
  announceAngle: 'Angle unit set to {unit}. Results are recalculated.',
  announceMode: '{mode} mode. Your expressions are kept.',
  announceTyped: 'Expression {number} now reads {text}',
  announceEmpty: 'Expression {number} is now empty.',
  announceHistoryAdded: 'Added as expression {number}.',
  announceHistoryCleared: 'History cleared.',
  announceCaret: 'Expression {number}: cursor after character {position} of {length}.',
  announceCaretStart: 'Expression {number}: cursor at the start.',
  announceCaretEnd: 'Expression {number}: cursor at the end.',
  announceLimit: 'A calculator holds at most {limit} expressions.',
  // #350, from #437: more Enters waited than the calculator keeps, so the oldest is skipped, unsaid and unrecorded.
  announceSkipped: 'Too many results were waiting: the result of {text} was skipped and not added to History.',

  // Keypad.
  keypad: 'Keypad',
  keypadTarget: 'Keypad, typing into expression {number}',
  keypadHint: 'Arrow keys move between keys. Each key types into the expression shown on the keypad label.',
  keypadFunctions: 'Functions',
  keypadNumbers: 'Numbers',
  keySin: 'sine',
  keyCos: 'cosine',
  keyTan: 'tangent',
  keyAsin: 'inverse sine',
  keyAcos: 'inverse cosine',
  keyAtan: 'inverse tangent',
  keyLn: 'natural logarithm',
  keyLog: 'base 10 logarithm',
  keyExp: 'e to the power',
  keySqrt: 'square root',
  keyNthroot: 'nth root',
  keySquare: 'squared',
  keyPower: 'to the power',
  keyAbs: 'absolute value',
  keyFloor: 'round down',
  keyFactorial: 'factorial',
  keyTenPower: '10 to the power',
  keyMin: 'minimum',
  keyMax: 'maximum',
  keyComma: 'comma',
  keyEquals: 'equals',
  keyPi: 'pi',
  keyE: 'e',
  keyX: 'x',
  keyOpen: 'open parenthesis',
  keyClose: 'close parenthesis',
  keyBackspace: 'delete back',
  keyDivide: 'divide',
  keyTimes: 'times',
  keyMinus: 'minus',
  keyPlus: 'plus',
  keyPoint: 'decimal point',
  keyLeft: 'move left',
  keyRight: 'move right',
  keyEnter: 'next expression',
  keyDigit: '{digit}',

  // History of committed results, kept for this calculator while the window is open.
  history: 'History',
  historyCount: 'History, {count} entries',
  historyCountOne: 'History, 1 entry',
  historyEmpty: 'Results appear here when you press Enter in an expression.',
  historyReuse: 'Reuse {text}, {result}',
  historyClear: 'Clear history',
  historyNote: 'History is kept only while this window is open.',

  // A stored calculator of another version or shape (ADR 0004 section 5).
  resetNotice: 'The saved calculator could not be read by this version, so it starts empty.',
  dismiss: 'Dismiss',

  // The graph slot (#348 draws the graph; until then graphing mode shows the expressions alone).
  graph: 'Graph'
} as const;

export type CalculatorTextKey = keyof typeof calculatorText;

export function ct(id: CalculatorTextKey, values: Record<string, string | number> = {}): string {
  return calculatorText[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}
