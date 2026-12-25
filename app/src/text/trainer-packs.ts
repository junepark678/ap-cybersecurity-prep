/**
 * The words about dropped content packs (#539): why `content/dropped-pack.ts` refused one, and the list under Settings.
 * Text between backticks is drawn as a name to look for. `{where}` is a question, as `question` or `thePack` words it.
 */
export const refusalText = {
  notAscii: 'It holds letters or symbols that are not plain ASCII. Build it with `apcy trainer pack`, or write them as `\\u` escapes.',
  notJson: 'It is not valid JSON. The first mistake is on line {line}.',
  duplicateKey: 'The name “{key}” appears twice in one place.',
  notPack: 'It is not a question pack that this version of the app reads.',
  wrongName: 'The pack calls itself “{id}” and the file is named “{name}”. The two must match.',
  tooMany: 'It holds {count} questions. A pack holds 500 at most.',
  noQuestions: 'It holds no questions.',
  sheets: 'It holds focus sheets. A pack holds questions only.',
  figure: '{where} has a figure. Packs cannot hold figures.',
  unknownSkill: '{where} is for the skill “{skill}”, which this app does not have.',
  badId: '{where} needs an id of the form “x-{pack}-001”.',
  twiceId: 'Two questions have the id “{id}”.',
  missing: '{where} has no “{field}”.',
  extra: '{where} has “{field}”, which packs do not have.',
  wrong: '{where}: “{field}” is not filled in the way the app expects.',
  oneRight: '{where} needs exactly one correct option.',
  letters: '{where}: feedback names an option by its letter. The order of the options changes, so say what the option says.',
  row: '{where} has a table row with more or fewer cells than the table has columns.',
  rowNumbers: '{where} has line numbers that do not go up, or a first number for a table without them.',
  diagram: '{where} has a diagram with a step that is missing or named twice.',
  formula: '{where} has a formula the app cannot draw: {detail}.',
  unreadable: 'The app could not read it.',
  question: 'Question {n}',
  questionWithId: 'Question {n} ({id})',
  thePack: 'The pack',
} as const;

export const packsText = {
  title: 'Question packs',
  lead: 'A pack adds questions written for you. Put its file in `packs` inside your sync folder.',
  noFolder: 'Packs arrive through your sync folder, and none is chosen yet.',
  chooseFolder: 'Set up sync',
  none: 'No packs yet.',
  loaded: 'Loaded',
  refused: 'Not loaded',
  questions: '{count} questions',
  oneQuestion: '1 question',
  /** Settings' row. */
  rowNone: 'None',
  rowLoaded: '{count} loaded',
  rowRefused: '{count} not loaded',
  tooBig: 'It is larger than 1 MB.',
  overCount: 'Only 20 packs load at once. Remove one to make room.',
  cutShort: 'The file stops part way through. Copy it again.',
  cannotRead: 'The file could not be read from the folder.',
  /** Above a question from a pack. */
  extra: 'Extra question',
} as const;
