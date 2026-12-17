export const text = {
  windowTitle: 'Practice Exam',
  heading: 'Available practice exams',
  loading: 'Loading exam catalogue…',
  loadError: 'The exam catalogue could not be loaded.',
  questionCount: '{count} questions',
  fixtureNote: 'Development fixtures',
  close: 'Close',

  attemptInvalid: 'This file does not contain a readable practice attempt.',
  attemptVersion: 'This version of the attempt file is unsupported.',
  attemptUnknownExam: 'Load the exam for this attempt before importing it.',
  attemptExamChanged: 'This attempt belongs to a different version of the exam.',
  attemptRevision: 'This file does not have a newer revision than the saved attempt.',
  attemptLocked: 'Import would undo a section lock or other progress.',
  attemptConflict: 'The saved attempt changed or could not be read. Check it before importing.',
  attemptInUse: 'Return home before importing an attempt.',
  attemptConfirm: 'Replace the saved attempt with this file?',
  attemptBudget: 'Storage is filling up. Export completed attempts for safekeeping.',

  // The exam frame (#76): header, footer and the labels a student operates (UI-HEAD, UI-FOOT, DEC-07, DEC-09).
  sectionI: 'Section I',
  smallWindow: 'Enlarge the window or zoom out to see the full exam.',
  sectionII: 'Section II',
  directions: 'Directions',
  hideTimer: 'Hide',
  annotate: 'Annotate',
  more: 'More',
  questionPosition: 'Question {number} of {total}',
  back: 'Back',
  next: 'Next',
  examHeader: 'Exam header',
  examContent: 'Exam content',
  examFooter: 'Exam footer',
  timeRemaining: 'Time remaining',
  // The timer (#82): Hide and Show (DEC-23), the five-minute notice (DEC-24) and the time-up hand-off (UI-TIMER-20).
  showTimer: 'Show',
  timerHidden: 'Timer hidden',
  fiveMinuteNotice: 'Five minutes or less remain. The timer will stay visible.',
  timeUp: 'Time is up. {section} has ended.',
  screenPending: 'This screen of the sitting is not part of this build yet.',

  // The question view (#78): the question bar and the answer choices (UI-QBAR, UI-CHOICE).
  questionLabel: 'Question {number}',
  markForReview: 'Mark for Review',
  optionEliminator: 'Option Eliminator',
  answerChoices: 'Answer choices',

  // The split layout (#79): the divider between the panes, and the set label over a shared stimulus (DEC-38, DEC-39).
  resizePanes: 'Resize panes',
  paneShares: 'Left pane {left} percent, right pane {right} percent',
  setLabel: 'Questions {first}–{last} refer to this material.',
  stimulusPane: 'Material for this question',
  questionArea: 'Question area',

  // The option eliminator (#83): UI-CHOICE-09, UI-ELM-02, UI-ELM-03, DEC-12. Undo is the label a student operates; the
  // other names are our own words for controls that show only an icon or a state.
  eliminateChoice: 'Eliminate choice {letter}',
  undo: 'Undo',
  undoElimination: 'Undo: restore choice {letter}',
  choiceEliminated: 'Eliminated',

  // The question navigator and the review page (#80): UI-NAV, UI-REVIEW, DEC-42 to DEC-46. Legend captions and the
  // guidance are our own words (UI-NAV-06, UI-REVIEW-03, DEC-44, DEC-45).
  sectionQuestions: '{section} Questions',
  legendLabel: 'Key to the question cells',
  legendCurrent: 'Open now',
  legendUnanswered: 'No answer',
  legendMarked: 'Marked',
  goToReview: 'Go to Review Page',
  reviewTitle: 'Check Your Work',
  reviewGuidance: 'Use your remaining time to check the questions you marked or left blank. Choose a number to return to that question.',
  cellQuestion: 'Question {number}',
  cellAnswered: 'answered',
  cellUnanswered: 'no answer',
  cellMarked: 'marked for review',
  cellCurrent: 'open now',

  // Directions (#81): the panel under the header toggle, the Section I intro (S2, DEC-20) and the Section II lead.
  directionsPanel: '{section} directions',
  directionsText: '{section} directions text',
  introTime: 'Time for this section: {time}',
  introUntimed: 'Time for this section: untimed',
  introClockNote: 'The clock for this section starts when you select Start.',
  introStart: 'Start',
  leadHint: 'The full directions stay under Directions at the top left while you work.',
  partsPending: 'The parts of this section are not part of this build yet.',

  // The early-end confirmation (#91, S5): R10, DEC-25, UI-DLG-09, UI-DLG-12, UI-DLG-14. Our own words. The untimed
  // body leaves out the warning about lost time (practice-and-results, Start and end).
  earlyEndTitle: 'End {section} now?',
  earlyEndBodyTimed: 'If you end {section} now, any time still on its clock is given up. The break starts right away.',
  earlyEndBodyUntimed: 'If you end {section} now, the break starts right away.',
  earlyEndLock: 'Once it ends you cannot go back to its questions or change any answer in it.',
  earlyEndCheckbox: 'I understand that I cannot return to {section} after it ends.',
  returnToSection: 'Return to section',
  endSection: 'End Section',

  // The scheduled break (#91, S6): UI-BRK-01 to UI-BRK-09, R17, DEC-26. The caption, heading, sentence and guidance
  // are our own words (UI-BRK-03, UI-BRK-04); the two control labels are DEC-26's.
  breakCaption: 'Break time left',
  breakHeadingFirst: 'Section I is over.',
  breakHeadingSecond: 'Take a short break.',
  breakResumeNote: 'At 0:00, select Resume Testing Now to start Section II.',
  breakLeadIn: 'Some ways to use the break:',
  breakTip1: 'Stand up, stretch and look away from the screen for a while.',
  breakTip2: 'Drink some water or have a small snack if you need one.',
  breakTip3: 'Section I is closed. You can no longer change your answers.',
  breakTip4: 'Section II starts with its full time, whether you wait or skip.',
  breakTip5: 'Settle back at your screen before starting Section II.',
  skipBreak: 'Skip Break',
  resumeTestingNow: 'Resume Testing Now',
  breakEnded: 'The break is over. Select Resume Testing Now to start Section II.',

  // Our own default directions (#81), used when an exam package carries none. Each states the number of questions,
  // the time, how answers are recorded, free movement within the section and the five-minute timer change.
  defaultLeadI: 'Section I has {count} multiple-choice questions and {minutes} minutes. Answer as many as you can before the clock reaches zero.',
  defaultAnswerI: 'Select one choice for each question. Your selection is saved as soon as you make it, and selecting it again clears it.',
  defaultMoveI: 'Move freely among the questions of this section with Back, Next and the question menu in the footer.',
  defaultMarkI: 'Mark any question for review to find it again on the review page before the section ends.',
  defaultScratch: 'Work on scratch paper if it helps. Only what you enter on screen is scored.',
  defaultTimer: 'When five minutes or less remain, the timer turns red and stays visible until the section ends.',
  defaultLeadII: 'Section II has one free-response question in {count} parts and {minutes} minutes. Respond to every part before the clock reaches zero.',
  defaultAnswerII: 'Type each response in the box under its part. Your typing is saved as you go.',
  defaultMoveII: 'Move freely among the parts and the sources of this section, and return to any part to revise it.',
  defaultSourcesII: 'Read the sources on the left and keep them open while you write on the right.',

  // The exam catalogue (exams/catalog.js): what is shown when it is present but not usable.
  catalogueInvalid: 'The exam catalogue is invalid at {path}: {reason}.',
  catalogueDuplicateId: 'the exam id {id} is listed more than once',
  catalogueVersion: 'the catalogue version {version} is not supported; expected {expected}',
  cataloguePathsSame: 'the questions file and the answers file must be different files',

  // Exam data loading: one message per way a data file can be refused (ADR 0001 section 4).
  invalidMetadata: '(invalid value)',
  schemaVersion: 'Unsupported schema version {version}; expected {expected}.',
  dataScriptFailed: 'The exam data file {path} could not be loaded.',
  dataNotRegistered: 'The exam data file {path} loaded but did not register {key}.',
  dataDuplicate: 'Exam data {key} was registered more than once.',
  dataSuperseded: 'The request for exam data {key} was replaced or released before it finished.',
  envelopeShape: 'Exam data {key} is not a valid data envelope.',
  envelopeFormat: 'Exam data {key} uses data format {found}; expected {expected}.',
  envelopeKind: 'Exam data {key} is a {found} file; expected {expected}.',
  envelopeExam: 'Exam data {key} belongs to exam {found}; expected {expected}.',
  envelopeHash: 'Exam data {key} carries hash {found}; expected {expected}.',
  envelopeDisagrees: 'Exam data {key} disagrees with its own envelope about the {field}.',
  fieldSchemaVersion: 'schema version',
  fieldExamId: 'exam id',
  fieldExamHash: 'exam hash',
  answersBeforeQuestions: 'The answers for {exam} cannot be checked until its questions are loaded.',
  answersFromOtherBuild: 'The answers for {exam} come from a different build of the exam than its questions.',
  catalogueCount: 'The catalogue lists {expected} questions for {exam}, but the exam holds {found}.',
  payloadInvalid: 'Exam data {key} is invalid at {path}: {reason}.',
  duplicateKey: 'The file repeats the key {key} at {path}.',
  pathRoot: '(whole file)',

  // Reasons a payload is refused: what the schema found.
  reasonRequired: 'the field {field} is missing',
  reasonUnexpected: 'the field {field} is not allowed here',
  reasonType: 'the value must have type {type}',
  reasonValue: 'the value is not one of the allowed values',
  reasonFormat: 'the value is not in the expected format',
  reasonSize: 'the value is outside the allowed size or range',
  reasonUnique: 'the list repeats a value',
  reasonOther: 'the value does not match the schema',

  // Reasons a payload is refused: what the referential checks found.
  rowWidth: 'The row has {found} cells but the header has {expected}.',
  firstRowNeedsNumbers: 'A first row number needs row numbering to be switched on.',
  rowsIncrease: 'Row numbers must increase within a log.',
  rowRepeat: 'Row number {number} appears more than once in this source.',
  questionNumber: 'Expected question number {expected}, found {found}.',
  questionId: 'The question id should be {expected}.',
  stimulusDangling: 'There is no stimulus {id} in section 1.',
  stimulusDuplicate: 'The stimulus id {id} is used more than once.',
  stimulusUnused: 'The stimulus {id} is not used by any question.',
  layoutSplit: 'The layout should be split, found {found}.',
  layoutSingle: 'The layout should be single, found {found}.',
  layoutEither: 'The layout should be single or split, found {found}.',
  sourceDuplicate: 'The source id {id} is used more than once.',
  partDuplicate: 'The part {part} appears more than once.',
  numbersMismatch: 'The question numbers {found} do not match {expected}.',
  alignTopic: 'The topic {topic} is not in unit {unit}.',
  alignLo: 'The learning objective {lo} does not belong to topic {topic}.',
  alignEk: 'The knowledge statement {ek} does not belong to objective {lo}.',
  alignSkill: 'The skill {skill} is not in skill category {category}.',
  scoringParts: 'The scored parts and points must match the parts shown in section 2.',
  pointsTotal: 'The part is worth {points} points but its earn rules total {earned}.',
  ruleIdsRepeat: 'Rule ids must be unique within a part.',
  evidenceSource: 'The source {source} does not exist.',
  evidenceRow: 'The row {row} does not exist in source {source}.',
  assessedLo: 'The assessed learning objectives must equal the union of the parts’ objectives.',
  assessedSkills: 'The assessed skills must equal the set of the parts’ skills.',

  // Content blocks (#77): names a screen reader gives the parts that carry no visible words of their own.
  blockRowNumber: 'Row',
  blockTable: 'Table',
  blockLog: 'Log',
  blockFigureUnavailable: 'Figure: {alt}'
} as const;

export function t<K extends keyof typeof text>(id: K, values: Record<string, string | number> = {}): string {
  return text[id].replace(/\{(\w+)\}/g, (_, key: string) => String(values[key] ?? `{${key}}`));
}
