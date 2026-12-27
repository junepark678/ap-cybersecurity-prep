/**
 * Strings of the calculator lab (dist/gallery-calculator.html, development builds only): a test bench for the
 * calculator workspace of #347, alone and in the exam frame, with each attempt's state kept in local storage. Nothing
 * here ships in a release build.
 */
export const calculatorLabText = {
  windowTitle: 'Calculator lab',
  title: 'Calculator lab',
  devNote: 'Development build only',
  intro: 'The calculator workspace on its own, with the stored state of each lab attempt kept in this browser. Switch attempts to see that each keeps its own expressions; leave and reopen the workspace, or reload, to see what is kept.',
  attempt: 'Lab attempt',
  attemptA: 'Attempt A',
  attemptB: 'Attempt B',
  policy: 'Module calculator policy',
  policyOff: 'Off',
  policyScientific: 'Scientific',
  policyGraphing: 'Graphing',
  policySwitchable: 'Switchable',
  view: 'View',
  viewWorkspace: 'Workspace',
  viewFrame: 'In the exam frame',
  leave: 'Leave the workspace',
  reopen: 'Reopen the workspace',
  left: 'The workspace is closed. Its state is kept.',
  off: 'This module allows no calculator.',
  stored: 'Stored state of this attempt',
  nothingStored: 'Nothing stored yet.',
  frameTitle: 'Lab Module',
  frameStudent: 'Lab',
  frameQuestion: 'Question {number} of {total}',
  frameContent: 'A stand-in for a module whose policy allows the calculator. Open Calculator in the header; Escape or Close returns focus to it.'
} as const;

/** The bench of the new calculator (#717), `gallery-calculator.html?new`: the calculator alone, at any size, in both looks. */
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
