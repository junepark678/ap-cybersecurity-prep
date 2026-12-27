/** The words of the Trainer's Start screen. `screens/trainer/start/plan.ts` chooses among them. */
export const startText = {
  start: 'Start',
  /** The button's name, with what it starts: the length and the skills stand beside it. */
  startNamed: 'Start {minutes} minutes',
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
  /** After the lengths, which are numbers alone to see. */
  unit: 'min',

  dueAndWeak: 'Due and weak',
  rowDue: 'Due',
  rowWeak: 'Weak',
  more: 'and {count} more',

  /** When nothing is due yet. */
  nextLater: 'Next review: later today',
  nextTomorrow: 'Next review: tomorrow',
  nextDays: 'Next review: in {days} days',

  noProgram: 'No program is on',
  nothingToAsk: 'No questions for your programs',
  openSettings: 'Open Settings',

  /** Once, after another device's progress came to a device that had none. */
  arrived: 'Progress added from {names}',
  arrivedSeen: 'OK',

  /** To a learner who has answered nothing of a program that came later. */
  added: '{program} was added',
  addedOff: 'Turn it off',

  changeFailed: 'This change is not saved yet.',
  startFailed: 'The set did not start, because it could not be saved.',
  packMissing: 'The pack with your last question has not loaded yet. Try Continue later, or start a new set.',
  lengthFailed: 'The set length could not be saved.',
} as const;
