/**
 * Words the Trainer's screens share (ADR 0010 section 2.1). The area is the Trainer and one sitting is a set; it is
 * never called by the name of the mock exams' early-finish switch. Each screen's own words are in `trainer-<screen>.ts`.
 */
export const trainerText = {
  area: 'Trainer',
  sections: 'Trainer sections',
  home: 'Home',
  start: 'Start',
  skills: 'Skills',
  sheets: 'Sheets',
  settings: 'Settings',
  tryAgain: 'Try again',

  opening: 'Opening your progress…',
  openFailed: 'Your progress could not be opened. Nothing was deleted.',
  noQuestions: 'This copy of the app has no Trainer questions.',

  skillsEmpty: 'Your skills will be listed here, weakest first, with the day each one is due.',
  sheetsEmpty: 'Focus sheets will be listed here. Each one explains a single skill, with an example and the usual traps.',
  settingsEmpty: 'Programs, exam dates and the sync folder will be set here.',

  // The stand-in for the question screen, until #532 replaces it.
  setTitle: '{minutes}-minute set',
  setPending: 'The questions of this set will appear here.',
  leaveSet: 'Leave set',

  // On the exam Home.
  homeOpen: 'Open the Trainer',
  homeLead: 'Short sets on the skills that need work.',
} as const;

/** Fills the `{name}` places of a sentence. */
export const fill = (sentence: string, values: Record<string, string | number>): string =>
  sentence.replace(/\{(\w+)\}/g, (place, name: string) => String(values[name] ?? place));
