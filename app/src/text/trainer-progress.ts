/** The words of Progress, and of the numbers on a skill's page (#677). `docs/trainer.md` says what each number means. */
export const numbersText = {
  title: 'Numbers',
  empty: 'No answers yet',
  noneRecent: 'No answers in the last 8 weeks',
  toStart: 'Go to Start',

  // One count or share. A share is never shown without its count, but for the two that sum up.
  count: '{right} of {total}',
  share: '{share}%',
  shareCount: '{share}%, {right} of {total}',
  noAnswers: 'no answers',
  now: 'Now',
  before: 'Before',

  // Better or not.
  more: 'More right than before',
  same: 'No clear change',
  fewer: 'Fewer right than before',
  few: 'Too few answers',
  // The days of a period.
  since: 'since {day}',
  range: '{from} – {to}',

  // Weak.
  weak: 'Weak',
  weakCount: '{right} of {total} right',
  weakNone: 'None',
  weakUnknown: 'Too few answers',
  practiseOne: 'Practise',
  practise: 'Practise these {count}',

  // Time.
  time: 'Time per question',
  seconds: '{seconds} s',
  gives: 'Test {seconds} s',
  timeBefore: 'Before {seconds} s',
  timeFew: 'Too few answers',
  slow: 'Slow',
  slowRow: '{seconds} s, test {gives} s',

  // Mistakes.
  mistakes: 'Repeated mistakes',
  mistakesLooking: 'Looking…',
  mistakesNone: 'None',
  mistakesFailed: 'Some questions could not be opened, so a mistake may be missing here.',
  fell: '{fell} of {chances} times, last {day}',
  sheet: 'Sheet: {skill}',

  // Kept.
  kept: 'After a 7-day break',
  keptNone: 'None yet',

  // Every skill.
  skills: 'Every skill',
  sortBy: 'Sort by',
  skill: 'Skill',
  columns: { share: 'Right', strength: 'Strength', answers: 'Answers', time: 'Time', level: 'Level' },
  tooFew: 'Too few',
  noneNew: 'None new',
  missing: 'None',
  showAll: 'Show all {count}',

  // The days.
  days: 'Days',
} as const;
