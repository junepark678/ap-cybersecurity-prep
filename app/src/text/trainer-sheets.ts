/** The words of the focus sheets and focus sessions (#533). What a sheet says comes from the sheet itself. */
export const sheetText = {
  // The list.
  search: 'Find a sheet',
  minutes: '{minutes} min',
  found: '{count} found',
  noMatch: 'No sheet matches “{query}”.',
  none: 'There are no sheets for the programs that are switched on.',
  needs: { weak: 'Weak', due: 'Due', new: 'New' },

  // One sheet.
  about: '{minutes} minutes. {group}, {program}.',
  loading: 'Loading the sheet…',
  loadFailed: 'This sheet could not be loaded.',
  missing: 'This sheet is not in this version of the app.',
  keyIdea: 'Key idea',
  example: 'Example',
  exampleOf: 'Example {n}',
  tryFirst: 'Try it yourself, then go through the steps.',
  firstStep: 'Show the first step',
  nextStep: 'Show step {n} of {count}',
  allSteps: 'Show all',
  answer: 'Answer',
  hideSteps: 'Hide the steps',
  traps: 'Traps',
  trap: 'Trap',
  instead: 'Instead',
  yourTrap: 'This is the one your answer ran into.',
  checks: 'Quick checks',
  checksAbout: 'They count like any other answer.',
  answerChecks: 'Answer {count} quick checks',
  answerCheck: 'Answer 1 quick check',
  checksDone: 'You have answered them. They come back at {time}. Until then, try other questions on this skill.',
  moreExamples: 'More worked examples',
  moreAbout: 'These are extra. The sheet is complete without them.',
  toQuestion: 'Back to the question',
  startFailed: 'The questions did not start.',

  // Setting up a session.
  session: 'Focus session',
  sessionAbout: 'Read a sheet, answer its quick checks, then go on with questions. Nothing else is shown until you finish.',
  start: 'Start {minutes} minutes',
  starting: 'Starting…',
  length: 'Session length',
  skills: 'One or two skills',
  findSkill: 'Find a skill',
  chooseSkill: 'Choose a skill',
  more: 'and {count} more',
  noSkill: 'No skill matches “{query}”.',

  // During one.
  goToChecks: 'Go on to {count} quick checks',
  goToCheck: 'Go on to 1 quick check',
  goToSheet: 'Go on to the next sheet',
  goToQuestions: 'Go on to the questions',
  timeLeft: 'Time left',
  hideClock: 'Hide the clock',
  showClock: 'Show the clock',
  pause: 'Pause',
  paused: 'Paused',
  pausedAbout: 'The clock stands still. If you leave, you can continue from Start within 12 hours.',
  goOn: 'Continue',
  leave: 'Leave',

  // When its questions are done before its time is up.
  spare: 'The questions are done',
  spareAbout: 'There is time left. Go on with more worked examples, or finish here.',

  // When its time is up.
  timeUp: 'The time is up',
  soFar: '{right} of {count} right so far. Stop here, or go on for a little longer.',
  addMinutes: 'Add {minutes} minutes',
  stop: 'Stop here',
} as const;
