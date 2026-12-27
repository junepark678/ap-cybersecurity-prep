/** The words of Next up (#674): one question after another, without set lengths. `screens/trainer/next/` shows them. */
export const nextText = {
  /** The switch, and the button that brings the next question. */
  name: 'Next up',
  /** The name of the button that goes on, which itself says "Next". The skill and why stand beside it. */
  coming: 'Next: {skill}',

  choose: 'What is asked: {choice}',
  /** The way back to a set that was begun from a skill, a sheet or placement. */
  goOn: 'Continue: {what}',
  other: { focus: 'focus session', placement: 'placement', skills: '{count} skills' },

  /** Beside "Try again", for a question that does not load. */
  another: 'Another question',
  /** On the piece to read that can come between two questions, and the way past it. */
  toRead: 'Read first',
  skip: 'Skip',
  /** The button that goes on from it, to a question on the same skill. */
  ask: 'Next question',

  /** Under an explanation. Without a right answer it only counts. */
  today: '{count} today, {right} right',
  todayCount: '{count} today',

  /** In place of a question, when the choice has none left. */
  noneLeft: 'No questions left',
  packMissing: 'The pack with your last question has not loaded yet. This is another question.',
  missing: 'This question is not in this version of the app.',
  unsavedSwitch: 'Next up stays on until your answer is saved.',
} as const;

/** Why the next question comes, beside the button. */
export const comingText = {
  due: 'due for review', weak: 'weak spot', new: 'new', retry: 'once more', stretch: 'harder', chosen: '', placement: '',
  /** Something to read about it, before a question on it. */
  read: 'read first',
} as const;
