/** The words of Progress, and of the numbers on a skill's page (#677). `docs/trainer.md` says what each number means. */
export const numbersText = {
  title: 'Your numbers',
  empty: 'Your numbers show here after your first answers.',
  noneRecent: 'You have not answered a question here in the last 8 weeks.',
  toStart: 'Go to Start',

  // One count or share. A share is never shown without its count.
  count: '{right} of {total}',
  shareCount: '{share}%, {right} of {total}',
  noAnswers: 'no answers',
  now: 'Now',
  before: 'Before',

  // Better or not.
  more: 'You get more right than before',
  same: 'No clear change from before',
  fewer: 'You get fewer right than before',
  few: 'Too few answers to tell yet',
  like: 'With questions of the same skills and levels, {now}% are right now. Before, it was {before}%.',
  answered: 'New questions answered: {now} now and {before} before.',
  fewHelp: 'A change shows after about 100 new questions in Now and in Before. A big change shows sooner.',
  // The questions at the levels that fit the learner run out before the rest do.
  fewNew: 'Most questions you get now are ones you have seen before, so there is little new to compare.',
  firstDay: 'From tomorrow on, your latest answers are set against the ones before them.',
  periods: 'Now is {now}. Before is {before}. Only questions that were new to you are counted.',
  since: 'since {day}',
  range: '{from} to {to}',
  period: 'Only questions that were new to you are counted.',

  // Still weak.
  weak: 'Still weak',
  weakCount: '{right} of {total} right',
  weakNone: 'None of your skills is weak now.',
  weakUnknown: 'A skill gets a strength after 3 answers. None has one yet.',
  practiseOne: 'Practise this one',
  practise: 'Practise these {count}',

  // Time.
  time: 'Time for a question',
  seconds: '{seconds} seconds',
  gives: 'The test gives about {seconds} seconds.',
  timeBefore: 'Before, you took {seconds} seconds.',
  timeFew: 'Too few answers to tell.',
  slow: 'These take longer than the test gives:',
  slowRow: '{seconds} seconds, not {gives}',
  timeAbout: 'Half of your answers were faster than this and half slower.',

  // Mistakes.
  mistakes: 'Mistakes you made more than once',
  mistakesLooking: 'Looking at your wrong answers…',
  mistakesNone: 'No mistake twice in the last 8 weeks.',
  mistakesFailed: 'Some questions could not be opened, so a mistake may be missing here.',
  fell: 'You made it {fell} of the {chances} times it could happen, last on {day}.',
  fellRecent: 'You made it {fell} of the {chances} times it could happen, last {day}.',
  sheet: 'Read the sheet: {skill}',

  // Kept.
  kept: 'After a break of a week',
  keptAbout: 'How often you were right when a skill came back after 7 days or more.',
  keptNone: 'No skill has come back after 7 days yet.',

  // Every skill.
  skills: 'Every skill',
  skillsAbout: 'From questions that were new to you in the last 8 weeks. “All answers” counts every answer, old ones too.',
  sortBy: 'Sort by',
  skill: 'Skill',
  columns: { share: 'Right', strength: 'Strength', answers: 'All answers', time: 'Time', level: 'Level' },
  tooFew: 'Too few to tell',
  noneNew: 'None new',
  missing: 'None',
  showAll: 'Show all {count}',

  // The days.
  days: 'Your days',
} as const;
