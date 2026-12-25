/** The words of the Trainer's question screen (#532). Feedback and explanations come from the question itself. */
export const setText = {
  question: 'Question {n}',
  leave: 'Leave',
  passage: 'Passage',
  choices: 'Answer choices',
  answer: 'Your answer',

  check: 'Check',
  dontKnow: 'I don’t know',
  next: 'Next',
  finish: 'Finish',
  saving: 'Saving…',
  loading: 'Loading the question…',
  loadFailed: 'This question could not be loaded. Your progress is safe.',

  missing: 'This question is not in this version of the app. Leave, and start a new set.',

  formatPlain: 'A whole number, a decimal or a fraction, such as 12, -0.5 or 3/4. If a decimal does not end, give a fraction.',
  /** For a key that three places come close enough to. */
  formatPlaces: 'A whole number, a decimal or a fraction, such as 12, -0.5 or 3/4. If a decimal does not end, give three places or a fraction.',
  formatSat: 'A whole number, a decimal or a fraction, such as 12, -0.5 or 3/4. Up to 5 characters, or 6 with a minus sign. If a decimal does not end, use them all or give a fraction.',
  chooseFirst: 'Choose an answer first.',
  typeFirst: 'Type an answer first.',
  notANumber: 'This cannot be read as a number. Use only digits and one point or slash, with a minus sign in front if you need it.',
  tooLong: 'This number is too long. Use at most {limit} characters.',

  right: 'Right',
  wrong: 'Wrong',
  notKnown: 'Not known yet',
  rightChoice: 'Right answer',
  rightAnswer: 'Right answer: {answer}',
  explanation: 'Explanation',
  skill: 'Skill: {skill}',
  trap: 'Read about this trap',

  unsaved: 'This answer is not saved yet. Do not close the app.',
  unsavedEnd: 'The end of this set is not saved yet.',
  leaveUnsaved: 'Leave without saving?',
  leaveUnsavedWhy: 'Your last answer is not saved. If the app closes before it is, that answer is lost.',
  stay: 'Stay',

  flag: 'Flag this question',
  flagWhy: 'Why do you want to flag it?',
  flagReasons: { wrong: 'The answer is wrong', unclear: 'It is unclear', hide: 'I do not want it again' },
  flagged: 'Flagged. You will not be asked this question again.',
  flagUndo: 'Undo',
  flagFailed: 'The flag could not be saved.',

  keys: 'Keys: 1 to 4 choose, Enter checks and goes on, D for “I don’t know”, F to flag.',
  keysTyped: 'Keys: Enter checks and goes on. Outside the field, D for “I don’t know” and F to flag.',
} as const;

/** Why a question was picked, in two or three words. */
export const reasonText = {
  due: 'Due for review', weak: 'Weak spot', new: 'New skill', retry: 'Same skill again', stretch: 'Stretch', chosen: 'Your choice', placement: 'Placement',
} as const;
