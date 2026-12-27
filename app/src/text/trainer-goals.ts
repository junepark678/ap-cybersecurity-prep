/**
 * The words of the first run, placement and the goals in Settings (#534). A set that finds out where to begin is a
 * placement. None of these words claims how an exam would go. What a page is for is in `docs/trainer.md`.
 */
export const goalsText = {
  // First run
  elsewhere: 'I use it on another device',
  waitingTitle: 'Nothing has arrived yet',
  waitingFolder: 'Sync folder',
  noneOn: 'Switch on a program to start.',

  // Placement
  placement: 'Placement',
  placementHolds: '{count} questions',
  placementHoldsAny: 'Up to {count} questions',
  placementStart: 'Start placement',
  placementResume: 'Continue placement',
  placementOf: 'for {program}',
  placementProgress: '{count} of {of} done',
  placementLast: '{when}: {count} of {of} questions',
  placementView: 'Results',
  placementNone: 'No program is on',
  questionOf: 'Question {n} of {of}',

  // Its end
  placementDone: 'Placement done',
  placementLeft: 'Placement ended early',
  units: 'By unit',
  unitRight: '{right} of {count} right',
  unitNone: 'Not asked',

  // Stars
  stars: 'Starred skills',
  starsNone: 'None',
  starFailed: 'The star could not be saved.',

  // Finished mock exams
  mocks: 'Finished mock exams',
  mocksReading: 'Reading…',
  mocksFailed: 'The mock exams could not be read. Nothing was changed.',
  mocksNone: 'None yet',
  mocksUnread: 'Not listed: {count} that this copy of the app cannot read.',
  mocksAnswers: '{count} questions',
  mocksOneAnswer: '1 question',
  mocksNew: 'Not added',
  mocksUsed: 'Added',
  mocksUse: 'Add to progress',
  mocksUsing: 'Saving…',
  mocksUnsaved: 'Not every question could be saved.',
  mocksDone: 'Added',

  // Reset
  reset: 'Reset progress',
  resetNone: 'No answers',
  everything: 'Everything',
  resetAll: 'Reset everything',
  oneSkill: 'One skill',
  resetAskAll: 'Reset everything?',
  resetAsk: 'Reset {skill}?',
  resetWill: '{what} will stop counting, here and on every device you sync with. This cannot be undone.',
  resetYes: 'Reset',
  resetNo: 'Keep',
  resetDone: '{what} reset',
  resetFailed: 'The reset could not be saved. Everything still counts.',
  answer: '1 answer',
  answers: '{count} answers',
  mockQuestion: '1 question from a mock exam',
  mockQuestions: '{count} questions from mock exams',
  and: '{one} and {other}',
} as const;
