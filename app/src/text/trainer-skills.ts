/** The words of Skills, a skill's page, an old question, the end of a set and the days (#535). */
export const bandNames = { shaky: 'Shaky', building: 'Building', solid: 'Solid', new: 'New' } as const;
export const levelNames = { e: 'Easy', m: 'Medium', h: 'Hard' } as const;

export const skillsText = {
  back: 'Back',

  // The list.
  program: 'Program',
  allPrograms: 'All',
  overview: 'Skills by strength',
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
  noAnswers: 'No answers yet',
  basis: '{right} right, {wrong} wrong',
  dueNow: 'Due now',
  nextToday: 'Due later today',
  nextTomorrow: 'Due tomorrow',
  nextDays: 'Due in {days} days',
  sheet: 'Read the sheet',
  practise: 'Practise',
  noQuestions: 'No questions yet',
  startFailed: 'The set did not start, because it could not be saved.',
  lastAnswers: 'Last answers',
  earlier: 'and {count} earlier',
  right: 'Right',
  wrong: 'Wrong',
  mock: 'In a mock exam',
  withdrawn: 'Withdrawn, does not count',

  // An old question.
  opening: 'Opening…',
  openFailed: 'The question could not be opened.',
  gone: 'Withdrawn, or not in this copy of the app',
  changed: 'Changed since your answer',
  optionGone: 'Your option is gone',
  typed: 'Your answer: {answer}',

  // The end of a set.
  result: '{right} of {count} right',
  noResult: 'Set ended',
  noneAnswered: 'No answers',
  moved: 'Skills that moved',
  upTo: 'Up to {band}',
  downTo: 'Down to {band}',
  stillUp: 'Up, still {band}',
  stillDown: 'Down, still {band}',
  now: 'Now {band}',
  missed: 'Missed',
  question: 'Question {n}',
  done: 'Done',
  again: 'Another {minutes} minutes',

  // The days, on Progress.
  activityEmpty: 'None yet',
  day: 'Day',
  questions: 'Questions',
  minutes: 'Minutes',
  yesterday: 'Yesterday',
  thisWeek: 'This week',
  lastWeek: 'Last week',
  weekOf: 'Week of {day}',
  exportTitle: 'Your answers',
  exportAction: 'Save to Downloads',
  exportSent: 'Look in Downloads',
} as const;
