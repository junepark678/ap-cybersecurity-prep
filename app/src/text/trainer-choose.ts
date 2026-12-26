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

  /** For a screen reader, after each tap. */
  oneChosen: '1 skill chosen',
  chosen: '{count} skills chosen',
} as const;
