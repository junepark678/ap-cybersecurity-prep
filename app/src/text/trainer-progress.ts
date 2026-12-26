/** The words of Progress, and of the numbers on a skill's page (#677). `docs/trainer.md` says what each number means. */
export const numbersText = {
  title: 'Your numbers',
  empty: 'Your numbers show here after your first answers.',
  noneRecent: 'You have not answered a question here in the last 8 weeks.',
  toStart: 'Go to Start',

  // One count or share. A share is never shown without its count.
  share: '{share}%',
  count: '{right} of {total}',
  shareCount: '{share}%, {right} of {total}',
  noAnswers: 'no answers',
  now: 'Now',
  before: 'Before',

  // Better or not.
  more: 'You get more right than before',
  same: 'You get about as many right as before',
  fewer: 'You get fewer right than before',
  few: 'Too few answers to tell yet',
  like: 'With questions of the same skills and levels, {now}% are right now. Before, it was {before}%.',
  likeSkill: 'With questions of the same level, {now}% are right now. Before, it was {before}%.',
  fewHelp: 'You have answered {now} new questions now and {before} before. A change shows after about 100 in each period, a large one sooner.',
  firstDay: 'From tomorrow on, your latest answers are set against the ones before them.',
  periods: 'Now is since {now}. Before is {from} to {to}. Only questions that were new to you are counted.',
  periodsOneDay: 'Now is since {now}. Before is {from}. Only questions that were new to you are counted.',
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
  gives: 'The test gives about {seconds}.',
  timeBefore: 'Before, it was {seconds}.',
  timeFew: 'Too few answers to tell.',
  slow: 'These take longer than the test gives:',
  slowRow: '{seconds} seconds, not {gives}',
  timeAbout: 'Half of your answers were faster than this and half slower.',

  // Mistakes.
  mistakes: 'Mistakes that come back',
  mistake: 'The mistake you make most',
  mistakesLooking: 'Looking at your wrong answers…',
  mistakesNone: 'No mistake stands out in the last 8 weeks.',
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
  skillsAbout: 'Your answers of the last 8 weeks. “Answers” are all you have ever given.',
  sortBy: 'Sort by',
  skill: 'Skill',
  columns: { share: 'Right', change: 'Change', answers: 'Answers', time: 'Time', level: 'Level' },
  up: 'Up {points} points',
  down: 'Down {points} points',
  about: 'About the same',
  tooFew: 'Too few to tell',
  noneNew: 'None new',
  missing: 'None',
  showAll: 'Show all {count}',

  // The days.
  days: 'Your days',
} as const;
