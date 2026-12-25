/**
 * The words of the first run, placement and the goals in Settings (#534). A set that finds out where to begin is a
 * placement. None of these words claims how an exam would go.
 */
export const goalsText = {
  // First run
  lead: 'Short sets of questions. Every answer is explained, and each set follows from the ones before.',
  elsewhere: 'I already use Trainer on another device',
  elsewhereWhy: 'Bring your progress and goals here first.',
  waitingTitle: 'Nothing has arrived yet',
  waiting: 'The sync folder holds no progress from another device so far. If you use Trainer on one, Syncthing may still be copying. What arrives shows up here by itself.',
  waitingGoOn: 'You can start now. Your answers here are added to the ones that arrive.',
  waitingFolder: 'Look at the sync folder',
  noneOn: 'Switch on at least one program to start.',

  // Placement
  placement: 'Placement',
  placementHolds: '{count} questions over all units, no time limit',
  placementHoldsAny: 'Up to {count} questions, no time limit',
  placementLead: 'A few questions from every unit, to see where to begin. There is no time limit, and you can stop and go on later.',
  placementCounts: 'Every question is explained, and your answers count like any others.',
  placementStart: 'Start placement',
  placementResume: 'Continue placement',
  placementOf: 'for {program}',
  placementProgress: '{count} of {of} done',
  placementLast: '{when}: {count} of {of} questions',
  placementView: 'See what it found',
  placementNone: 'No program is switched on.',
  questionOf: 'Question {n} of {of}',

  // Its end
  placementDone: 'Placement done',
  placementLeft: 'Placement ended early',
  placementMeans: 'A first look at each unit from a few questions. It does not say how an exam would go. Your next sets begin with what you missed.',
  placementMeansNoMiss: 'A first look at each unit from a few questions. It does not say how an exam would go. Your next sets go on from here.',
  units: 'By unit',
  unitRight: '{right} of {count} right',
  unitNone: 'Not asked',

  // Stars
  stars: 'Starred skills',
  starsLead: 'Among skills that are new to you, the starred ones come first.',
  starsNone: 'None',
  starFailed: 'The star could not be saved.',

  // Finished mock exams
  mocks: 'Finished mock exams',
  mocksWhy: 'Use them as a starting point.',
  mocksLead: 'What you got right and wrong in a mock exam can show the Trainer where to begin. Each question counts half as much as one answered here, and questions you left blank are left out.',
  mocksSafe: 'The mock exams stay as they are, and their questions never appear in the Trainer.',
  mocksFor: 'Used for {programs}.',
  mocksReading: 'Reading the mock exams…',
  mocksFailed: 'The mock exams could not be read. Nothing was changed.',
  mocksNone: 'There is no finished mock exam with answers for {programs} on this computer.',
  mocksUnread: 'Not listed: {count} that this copy of the app cannot read.',
  mocksAnswers: '{count} questions',
  mocksOneAnswer: '1 question',
  mocksNew: 'Not used yet',
  mocksUsed: 'Used',
  mocksUse: 'Use them',
  mocksUsing: 'Saving…',
  mocksUnsaved: 'Not every question could be saved.',
  mocksDone: 'Done. They count now.',

  // Reset
  reset: 'Reset progress',
  resetLead: 'Answers that you reset stop counting, here and on every device you sync with. Strengths and review dates then start again.',
  resetKeeps: 'Nothing is deleted. The answers stay in your record, mock exams stay as they are, and so do goals, stars and flags.',
  resetMocks: 'Questions from mock exams that you reset cannot be added again.',
  resetNone: 'No answer counts now, so there is nothing to reset.',
  everything: 'Everything',
  resetAll: 'Reset everything',
  oneSkill: 'One skill',
  resetAskAll: 'Reset everything?',
  resetAsk: 'Reset {skill}?',
  resetWill: '{what} will stop counting. Every skill becomes new.',
  resetWillSkill: '{what} will stop counting. The skill becomes new.',
  resetYes: 'Reset',
  resetNo: 'Keep',
  resetDone: '{what} no longer count.',
  resetDoneOne: '{what} no longer counts.',
  resetFailed: 'The reset could not be saved. Everything still counts.',
  answer: '1 answer',
  answers: '{count} answers',
  mockQuestion: '1 question from a mock exam',
  mockQuestions: '{count} questions from mock exams',
  and: '{one} and {other}',
} as const;
