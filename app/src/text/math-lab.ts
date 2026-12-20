/**
 * Strings of the formula lab (dist/gallery-math.html, development builds only, #342). Every sentence is ours. Nothing
 * here ships in a release build.
 */
export const mathLabText = {
  windowTitle: 'Formula lab',
  title: 'Formula lab',
  devNote: 'Development build only',
  intro: 'The synthetic formula exam, loaded by the versioned loader and drawn by the v2 renderer with its formulas as MathML. Select text in a question, a choice or the directions and highlight it; formulas are taken whole. Answers load only when the results open.',
  loading: 'Loading the formula exam…',
  failed: 'The formula exam could not be loaded: {reason}',

  layoutLabel: 'Layout',
  layoutColumn: 'One column',
  layoutSplit: 'Split panes',
  attemptLabel: 'Attempt',
  attempt: 'Attempt {n}',
  highlight: 'Highlight selection',
  removeHighlight: 'Remove highlight under selection',
  highlightCount: 'Highlights in this attempt: {count}',
  leave: 'Leave the question screen',
  reopen: 'Reopen the question screen',
  left: 'The question screen is closed. Its responses and highlights are kept for this attempt.',
  results: 'Show results',
  questions: 'Back to questions',

  part: 'Part {n}',
  position: 'Question {n} of {total}',
  back: 'Back',
  next: 'Next',
  questionPane: 'Question',
  answerPane: 'Answer',
  directions: 'Directions',
  choices: 'Answer choices',
  response: 'Your response',

  resultsTitle: 'Results',
  resultsLoading: 'Loading answers…',
  resultItem: 'Question {n}',
  key: 'Correct answer: {key}',
  chosen: 'Your answer: {choice}',
  unanswered: 'Your answer: none',
  explanation: 'Explanation',
  rubric: 'Rubric',
  points: '{points} pt',
} as const;

export type MathLabKey = keyof typeof mathLabText;
export const mt = (key: MathLabKey, values: Record<string, string | number> = {}): string =>
  mathLabText[key].replace(/\{(\w+)\}/g, (_, name: string) => String(values[name] ?? ''));
