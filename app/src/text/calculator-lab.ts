/**
 * Strings of the calculator lab (dist/gallery-calculator.html, development builds only). Nothing here ships in a
 * release build.
 */
export const calculatorLabText = {
  windowTitle: 'Calculator lab',
  frameTitle: 'Lab Module',
  frameStudent: 'Lab',
  frameQuestion: 'Question {number} of {total}',
  frameContent: 'A stand-in for a module whose policy allows the calculator. Open Calculator in the header; Escape or Close returns focus to it.'
} as const;

/** The bench (#717), `gallery-calculator.html`: the calculator alone, at any size, in both looks. */
export const calculatorBenchText = {
  windowTitle: 'Calculator',
  look: 'Look',
  exam: 'Exam',
  phone: 'Phone',
  theme: 'Theme',
  light: 'Light',
  dark: 'Dark',
  keys: 'Keyboard',
  own: 'Ours',
  system: 'System',
  rule: 'Rule',
  graphing: 'Graphing',
  scientific: 'Scientific',
  type: 'Type',
  normal: '1.0',
  large: '2.0',
  size: 'Size',
  sizes: 'Sizes',
  start: 'Start again'
} as const;
