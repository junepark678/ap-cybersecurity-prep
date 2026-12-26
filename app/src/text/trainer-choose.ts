/** The words of what is practised: for the control that shows it, and for the page that changes it (#675). */
export const chooseText = {
  /** The page, and the buttons that open it. */
  title: 'Choose skills',
  all: 'All skills',
  many: '{count} skills',
  /** Chooses a whole unit or program. Beside its name the first word is enough to see. */
  whole: 'All',
  allOf: 'All of {name}',

  goAll: 'Practise all skills',
  goOne: 'Practise 1 skill',
  go: 'Practise {count} skills',

  search: 'Find a skill',
  found: '{count} found',
  noMatch: 'No skill matches “{query}”.',

  /** What a program's filter button is called while some of its skills are chosen. The button shows the number alone. */
  chosenIn: '{program}, {count} chosen',
  /** For a screen reader, after each tap. */
  oneChosen: '1 skill chosen',
  chosen: '{count} skills chosen',
} as const;

/** What a unit is about, where the bank has only its number: as our own study plan names it (`study-bc/plan.md`). */
export const unitNames: Readonly<Record<string, string>> = {
  'bc-u1': 'Limits and continuity',
  'bc-u2': 'Differentiation',
  'bc-u3': 'Composite and implicit differentiation',
  'bc-u4': 'Contextual differentiation',
  'bc-u5': 'Analytical applications of differentiation',
  'bc-u6': 'Integration and accumulation',
  'bc-u7': 'Differential equations',
  'bc-u8': 'Applications of integration',
  'bc-u9': 'Parametric, vector and polar functions',
  'bc-u10': 'Infinite sequences and series',
};
