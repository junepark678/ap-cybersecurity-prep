/** The words of the Trainer's Start screen. `screens/trainer/start/plan.ts` chooses among them. */
export const startText = {
  start: 'Start {minutes} minutes',
  due: '{count} due',
  weak: '{count} weak',
  // More skills wait than a set of this length can hold.
  from: 'from {list}',
  fresh: 'new skills',
  stretch: 'harder questions',

  resume: 'Continue',
  done: '{count} done',
  noneDone: 'none done yet',

  length: 'Set length',
  minutes: '{minutes} min',

  dueAndWeak: 'Due and weak skills',
  dueOnly: 'Due for review',
  weakOnly: 'Weak skills',
  rowDue: 'Due',
  rowWeak: 'Weak',
  more: 'and {count} more',

  firstSet: 'Every skill is new. Your first sets show which ones need work.',
  nothingDue: 'Nothing is due.',
  nothingDueOrWeak: 'Nothing is due or weak.',
  nextLater: 'The next review is later today.',
  nextTomorrow: 'The next review is tomorrow.',
  nextDays: 'The next review is in {days} days.',

  nothingToAsk: 'There are no questions for the programs that are switched on.',
  openSettings: 'Open Settings',

  startFailed: 'The set did not start, because it could not be saved.',
  lengthFailed: 'The set length could not be saved.',
} as const;
