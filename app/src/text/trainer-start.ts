/** The words of the Trainer's Start screen. `screens/trainer/start/plan.ts` chooses among them. */
export const startText = {
  start: 'Start {minutes} minutes',
  due: '{count} due',
  weak: '{count} weak',
  fresh: 'new skills',
  stretch: 'harder questions',

  resume: 'Continue',
  /** On Continue while its question is waited for. */
  resuming: 'Opening…',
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
  /** The same for one program, or for some skills. */
  firstSetIn: 'Every skill of {program} is new. Your first sets show which ones need work.',
  firstSetChosen: 'The skills you chose are new. Your first sets show which ones need work.',
  nothingDueIn: 'Nothing is due in {of}.',
  nothingDueOrWeakIn: 'Nothing is due or weak in {of}.',
  chosenSkills: 'the skills you chose',
  nextLater: 'The next review is later today.',
  nextTomorrow: 'The next review is tomorrow.',
  nextDays: 'The next review is in {days} days.',

  noProgram: 'No program is switched on.',
  nothingToAsk: 'There are no questions for the programs that are switched on.',
  openSettings: 'Open Settings',

  /** Once, after another device's progress came to a device that had none. */
  arrived: 'This device now has your progress from {names}.',
  arrivedSeen: 'OK',

  /** To a learner who has answered nothing of a program that came later. At first up to two questions in three are of it. */
  added: 'Your sets now include {program}, more often until it has caught up.',
  addedOff: 'Turn it off',

  changeFailed: 'This change is not saved yet.',
  startFailed: 'The set did not start, because it could not be saved.',
  packMissing: 'The pack with your last question has not loaded yet. Try Continue later, or start a new set.',
  lengthFailed: 'The set length could not be saved.',
} as const;
