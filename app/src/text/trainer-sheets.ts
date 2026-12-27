/** The words of the focus sheets and focus sessions (#533). What a sheet says comes from the sheet itself. */
export const sheetText = {
  // The list.
  search: 'Find a sheet',
  minutes: '{minutes} min',
  found: '{count} found',
  noMatch: 'None found',
  none: 'No sheets for your programs',
  needs: { weak: 'Weak', due: 'Due', new: 'New' },

  // One sheet.
  about: '{group}, {program} · {minutes} min',
  loading: 'Loading…',
  loadFailed: 'This sheet could not be loaded.',
  missing: 'This sheet is not in this version of the app.',
  keyIdea: 'Key idea',
  example: 'Example',
  exampleOf: 'Example {n}',
  firstStep: 'Show the first step',
  nextStep: 'Show step {n} of {count}',
  allSteps: 'Show all',
  answer: 'Answer',
  hideSteps: 'Hide the steps',
  traps: 'Traps',
  trap: 'Trap',
  instead: 'Instead',
  yourTrap: 'Your mistake',
  checks: 'Quick checks',
  answerChecks: 'Answer {count} quick checks',
  answerCheck: 'Answer 1 quick check',
  checksDone: 'Back at {time}',
  moreExamples: 'More worked examples',
  toQuestion: 'Back to the question',
  startFailed: 'The questions did not start.',

  // Setting up a session.
  session: 'Focus session',
  start: 'Start',
  startNamed: 'Start {minutes} minutes',
  starting: 'Starting…',
  length: 'Session length',
  skills: 'One or two skills',
  findSkill: 'Find a skill',
  chooseSkill: 'Choose a skill',
  more: 'and {count} more',
  noSkill: 'None found',

  // During one.
  goToChecks: '{count} quick checks',
  goToCheck: '1 quick check',
  goToSheet: 'Next sheet',
  goToQuestions: 'Questions',
  timeLeft: 'Time left',
  hideClock: 'Hide the clock',
  showClock: 'Show the clock',
  pause: 'Pause',
  paused: 'Paused',
  goOn: 'Continue',
  leave: 'Leave',

  // When its questions are done before its time is up.
  spare: 'No questions left',

  // When its time is up.
  timeUp: 'Time is up',
  soFar: '{right} of {count} right',
  addMinutes: 'Add {minutes} minutes',
  stop: 'Stop',
} as const;
