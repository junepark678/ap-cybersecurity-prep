/** The words of Skills, a skill's page, an old question, the end of a set and Activity (#535). */
export const programNames = {
  cy: 'Cybersecurity', bc: 'Calculus BC', 'sat-rw': 'Reading and Writing', 'sat-math': 'Math',
} as const;
export const bandNames = { shaky: 'Shaky', building: 'Building', solid: 'Solid', new: 'New' } as const;
export const levelNames = { e: 'Easy', m: 'Medium', h: 'Hard' } as const;

export const skillsText = {
  back: 'Back',
  activity: 'Activity',

  // The list.
  program: 'Program',
  allPrograms: 'All',
  overview: 'Skills by strength',
  allNew: 'Every skill is new. Each one gets a strength after 3 answers.',
  starred: 'Starred',

  // When a skill is due.
  due: 'Due',
  today: 'Today',
  tomorrow: 'Tomorrow',
  inDays: 'In {days} days',

  // One skill.
  place: '{group}, {program}',
  star: 'Star',
  starFailed: 'The star could not be saved.',
  noAnswers: 'You have not answered a question on this skill yet.',
  fewAnswers: 'It has {answers} so far and gets a strength after 3.',
  basis: 'Based on {answers}: {right} right and {wrong} wrong, with the latest counting most.',
  basisGroup: 'Based on {answers}: {right} right and {wrong} wrong, with the latest counting most and other answers in {group} counting a little.',
  oneAnswer: '1 answer',
  answers: '{count} answers',
  dueMissed: 'It is due now because the last answer was wrong.',
  dueBreak: 'It is due now because its break of {interval} is over.',
  dueClock: 'It is due now because its last answer has a date in the future.',
  nextToday: 'The next review is later today.',
  nextTomorrow: 'The next review is tomorrow.',
  nextDays: 'The next review is in {days} days.',
  oneDay: '1 day',
  days: '{count} days',
  sheet: 'Read the focus sheet',
  practise: 'Practise this skill',
  noQuestions: 'There are no questions for this skill yet.',
  startFailed: 'The set did not start, because it could not be saved.',
  lastAnswers: 'Last answers',
  earlier: 'and {count} earlier',
  right: 'Right',
  wrong: 'Wrong',
  mock: 'In a mock exam',
  withdrawn: 'Withdrawn, does not count',

  // An old question.
  opening: 'Opening the question…',
  openFailed: 'The question could not be opened.',
  gone: 'This question has been withdrawn or is not in this copy of the app. Your answer still counts.',
  voided: 'This question was withdrawn because it had a mistake. Your answer to it does not count.',
  changed: 'This question has changed since you answered it.',
  youAnswered: 'Your answer',
  youChoseRight: 'Your answer, right',
  rightAnswer: 'Right answer',
  dontKnow: 'I don’t know',
  explanation: 'Explanation',

  // The end of a set.
  result: '{right} of {count} right',
  noResult: 'Set ended',
  noneAnswered: 'You did not answer a question in this set.',
  moved: 'Skills that moved',
  upTo: 'Up to {band}',
  downTo: 'Down to {band}',
  stillUp: 'Up, still {band}',
  stillDown: 'Down, still {band}',
  now: 'Now {band}',
  stillNew: 'New skills get a strength after 3 answers.',
  missed: 'Look at these again',
  question: 'Question {n}',
  done: 'Done',
  again: 'Another {minutes} minutes',

  // Activity.
  activityEmpty: 'Nothing in the last 4 weeks. The days you use the Trainer will show here.',
  day: 'Day',
  questions: 'Questions',
  minutes: 'Minutes',
  yesterday: 'Yesterday',
  thisWeek: 'This week',
  lastWeek: 'Last week',
  weekOf: 'Week of {day}',
  exportTitle: 'Your answers as a file',
  exportAbout: 'The file holds everything the Trainer has recorded. Anyone who has it can read it.',
  exportAction: 'Save to Downloads',
  exportSent: 'Check your Downloads folder. This page cannot see when the file has arrived.',
} as const;
