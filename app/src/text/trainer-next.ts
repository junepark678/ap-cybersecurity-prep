/** The words of Next up (#674): one question after another, without set lengths. `screens/trainer/next/` shows them. */
export const nextText = {
  /** The switch, and the button that brings the next question. */
  name: 'Next up',
  /** Under the switch on Start, where it is off. */
  about: 'One question after another, without sets.',
  coming: 'Next up: {skill}',

  /** Once, to a learner whose app now opens with a question. */
  news: 'Next up is on. The next question is here whenever you open the app.',
  newsOff: 'Switch it off',

  choose: 'What is asked: {choice}',
  /** The way back to a set that was begun from a skill, a sheet or placement. */
  other: { focus: 'Your focus session is still open.', placement: 'Your placement is still open.', skill: 'Your set on {skill} is still open.', skills: 'Your set on {count} skills is still open.' },

  /** The first page of a new learner. */
  lead: 'One question after another. Every answer is explained, and what comes next follows from the ones before.',
  start: 'Start',
  startHolds: 'with new skills',

  /** Beside "Try again", for a question that does not load. */
  another: 'Another question',
  /** On the piece to read that can come between two questions, and the way past it. */
  toRead: 'Something to read',
  skip: 'Skip',
  /** The button that goes on from it, to a question on the same skill. */
  ask: 'Next question',
  onIt: 'on this skill',

  /** Under an explanation. Without a right answer it only counts. */
  today: '{count} today, {right} right',
  todayCount: '{count} today',

  /** In place of a question, when the choice has none left. */
  noneLeft: 'Nothing is left of the skills you chose.',
  packMissing: 'The pack with your last question has not loaded yet. This is another question.',
  missing: 'This question is not in this version of the app.',
  unsavedSwitch: 'Next up stays on until your answer is saved.',
} as const;

/** Why the next question comes, under its name on the button. */
export const comingText = {
  due: 'due for review', weak: 'weak spot', new: 'new', retry: 'once more', stretch: 'harder', chosen: '', placement: '',
  /** Something to read about it, before a question on it. */
  read: 'a short read first',
} as const;
