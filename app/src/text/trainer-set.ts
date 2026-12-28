/** The words of the Trainer's question screen (#532). Feedback and explanations come from the question itself. */
export const setText = {
  question: 'Question {n}',
  leave: 'Leave',
  calculator: 'Calculator',
  passage: 'Passage',
  choices: 'Answer choices',
  answer: 'Your answer',

  check: 'Check',
  dontKnow: 'I don’t know',
  next: 'Next',
  finish: 'Finish',
  saving: 'Saving…',
  loading: 'Loading…',
  loadFailed: 'This question could not be loaded. Your progress is safe.',

  missing: 'This question is not in this version of the app. Leave, and start a new set.',

  formatPlain: 'Exact: 12, -0.5 or 3/4',
  /** For a key that three places come close enough to. */
  formatPlaces: 'Exact or to 3 places: 12, -0.5, 3/4 or .667',
  formatSat: 'Up to 5 characters, 6 with a minus sign: 12, -0.5, 3/4 or .6667',
  chooseFirst: 'Choose an answer first.',
  typeFirst: 'Type an answer first.',
  notANumber: 'Not a number. Use digits, one point or slash, and a minus sign in front.',
  tooLong: 'Too long. Use at most {limit} characters.',

  right: 'Right',
  wrong: 'Wrong',
  notKnown: 'Not known yet',
  rightChoice: 'Right answer',
  rightAnswer: 'Right answer: {answer}',
  explanation: 'Explanation',
  skill: 'Skill: {skill}',
  trap: 'About this trap',

  unsaved: 'This answer is not saved yet. Do not close the app.',
  unsavedEnd: 'The end of this set is not saved yet.',
  leaveUnsaved: 'Leave without saving?',
  leaveUnsavedWhy: 'If the app closes before your last answer is saved, that answer is lost.',
  stay: 'Stay',

  /** For a screen reader: the switch for the buttons, the button of a choice while it is on, and what is said of a struck choice. */
  strikeout: 'Strikeout',
  strikeOut: 'Strike out {letter}',
  bringBack: 'Bring back {letter}',
  struck: 'Struck out',
  strikeUndo: 'Undo',

  flag: 'Flag this question',
  flagWhy: 'Why?',
  flagReasons: { wrong: 'Wrong answer', unclear: 'Unclear', hide: 'Do not ask again' },
  flagged: 'Flagged',
  flagUndo: 'Undo',
  flagFailed: 'The flag could not be saved.',

} as const;

/** Why a question was picked, in two or three words. */
export const reasonText = {
  due: 'Due for review', weak: 'Weak spot', new: 'New skill', retry: 'Same skill again', stretch: 'Stretch', chosen: 'Your choice', placement: 'Placement',
} as const;
