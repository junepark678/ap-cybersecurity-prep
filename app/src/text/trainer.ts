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
  progress: 'Progress',
  settings: 'Settings',
  tryAgain: 'Try again',

  opening: 'Opening…',
  openFailed: 'Your progress could not be opened. Nothing was deleted.',
  noQuestions: 'This copy of the app has no Trainer questions.',

  /** On the exam Home. */
  homeOpen: 'Open the Trainer',
} as const;

export const programNames = { cy: 'Cybersecurity', bc: 'Calculus BC', 'sat-rw': 'Reading and Writing', 'sat-math': 'Math' } as const;
/** Where there is room for ten letters, as under a shortcut of the phone's launcher. */
export const programShortNames = { cy: 'Cyber', bc: 'Calculus', 'sat-rw': 'Reading', 'sat-math': 'Math' } as const;

/** Fills the `{name}` places of a sentence. */
export const fill = (sentence: string, values: Record<string, string | number>): string =>
  sentence.replace(/\{(\w+)\}/g, (place, name: string) => String(values[name] ?? place));
