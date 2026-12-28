// The contract between the engine in the web view and the phone's native screens (#706). Its other side is
// `Contract.kt` (src-tauri/gen/android, package `shell`). Everything here is plain JSON. `fixtures/snapshot.json` and
// `fixtures/intents.json` are read by `contract.test.ts` and by `ContractTest.kt`, so that the two sides cannot drift
// apart: change this file, the Kotlin file and the fixtures together. docs/android-ui.md says how a page uses them.
//
// A field is here because a native page shows it or acts on it. Names of skills and programs come from the engine:
// the phone holds no list of its own.
import type { Band, Program } from '../../trainer/types';

export type { Band, Program };

/** Raised when a field changes its meaning or goes away. A new optional field needs no new version. */
export const CONTRACT_VERSION = 1;

/** The lengths of the button group on Practice, in minutes. 0 is Next up: one question after another, with no set to see. */
export const LENGTHS = [0, 5, 10, 20] as const;
export type Length = typeof LENGTHS[number];

/** The pages of the phone. The native side owns where the learner is, and says so with `at`. */
export const PAGES = [
  'practice', 'skills', 'progress', 'question', 'summary', 'skill', 'sheet', 'settings', 'onboarding', 'level',
  // Settings (#710): Sync, and the pages behind the other rows. `read` shows a document: how sync is set up, or a licence.
  'sync', 'packs', 'stars', 'flags', 'reset', 'licences', 'read',
] as const;
export type PhonePage = typeof PAGES[number];

export interface ProgramRef { id: Program; title: string }
/** A skill as a row or a tile shows it: its name, and its strength as a shape. */
export interface SkillRef { id: string; title: string; band: Band }

// ---- Snapshot: engine to phone ------------------------------------------------------------------------------------

export interface PracticePart {
  /** What Start begins with. Null when there is nothing to ask. */
  next: (SkillRef & { program: ProgramRef }) | null;
  /** A timed set was left open, and Start goes on with it. */
  open: boolean;
  length: Length;
  /**
   * What is practised, where that is not everything in use: one program, or so many skills that were chosen on Skills.
   * Practice says so on a chip, whose cross sends `practise` with neither.
   */
  choice: { program: ProgramRef | null; skills: number } | null;
  /** The answers of today, on every device. */
  today: { answers: number; right: number };
  /** Monday to Sunday of this week: whether a question was answered that day. `weekday` is today's place in it. */
  week: boolean[];
  weekday: number;
  /** The programs in use, with how many of their skills are due. `short` is the name for a shortcut of the launcher, of ten letters at most: the only label it has. */
  programs: (ProgramRef & { due: number; short: string })[];
  /**
   * When each skill in use becomes due, in epoch milliseconds, earliest first. 0: it is due. The widget and the reminder
   * (#711) count with it what is due by then, while no engine runs.
   */
  dates: number[];
}

export interface QuestionPart {
  /** The skill of the question in the document: its name is the bar's title. */
  skill: SkillRef;
  /** Whether "I don't know" can be said now: a question is on screen and has no answer yet. */
  canPass: boolean;
  /** Whether the question on screen can be flagged, and whether it is. */
  canFlag: boolean;
  flagged: boolean;
  /** Whether the skill has a sheet to read. */
  sheet: boolean;
  /** The answer on screen is not saved yet, and leaving would lose it. */
  unsaved: boolean;
  /**
   * The page shows a set of its own, as a skill's page, a focus session and the set that finds the level begin one, and
   * not the question of Next up. The phone does not lead away from it after a long time out of sight.
   */
  own: boolean;
  /** Which question it is and of how many, in a set that finds the level: it ends by their number. Null in any other. */
  count: { n: number; of: number } | null;
  /** The trap that the wrong answer on screen ran into, where the sheet names it: "Read about it" then opens the sheet there. */
  trap?: string | null;
  /**
   * Strikeout in the menu (#714): whether each choice has its button for striking it out. Null where there is nothing to
   * strike: the question has no choices, or has its answer.
   */
  strikeout?: boolean | null;
  /**
   * The clock of a focus session, or null where there is none. `left`: the milliseconds left when this was sent, from
   * which the phone counts down while it `runs`. `shown`: the learner wants to see it.
   */
  clock?: { left: number; runs: boolean; shown: boolean } | null;
  /**
   * How much lies over the question in the document (#721): the scratch paper, the whole question read from it, the
   * calculator. While it is more than none, Back is the document's: the phone sends `back`, and one of them goes.
   * Open key bounds are sent through `PhoneShell.gestureExclusion` so Android can reserve their edge area.
   */
  layers?: number;
}

/** What the set that has just ended came to. There while its end is the latest thing that happened. */
export interface SummaryPart {
  answers: number;
  right: number;
  /**
   * The skills that were asked, in the order asked. `band` is the strength after the set, `before` the one it began
   * with. `answers` of the set were on this skill, and `right` of those were right.
   */
  skills: (SkillRef & { before: Band; answers: number; right: number })[];
}

export interface SkillsPart {
  /** The programs in use, for the chips. */
  programs: ProgramRef[];
  /** The skills by unit, in the order of the curriculum. A unit that the bank only numbers is named by what it is about. */
  units: { id: string; title: string; program: Program; skills: SkillTile[] }[];
  /** What is practised now. Empty: everything. */
  chosen: string[];
}
/** A skill on the grid. `due`: it is due now. `star`: the learner starred it. `askable`: it has a question, and can be chosen. */
export interface SkillTile extends SkillRef { due: boolean; star: boolean; askable: boolean }

/** The skill that is open. */
export interface SkillPart extends SkillRef {
  program: ProgramRef;
  /** Counted answers, and how many of them were right. */
  answers: number;
  right: number;
  /** The latest answers, oldest first: right or not. At most ten. */
  last: boolean[];
  /** When it is due, in epoch milliseconds. Null when it has no date yet. */
  dueAt: number | null;
  /** Whether it has a sheet, which the document then shows. */
  sheet: boolean;
  /** Whether it has a question to ask. */
  askable: boolean;
  /** The unit it belongs to. */
  unit: string;
  /** It is due now. */
  due: boolean;
  /** The learner starred it. */
  star: boolean;
  /** The lengths of a focus session on it, in minutes. Empty where it has no sheet or no question. */
  focus: number[];
  /** A focus session on it was left open, and can be gone on with. */
  open: boolean;
}

export interface ProgressView {
  /** Null: every program in use. */
  program: Program | null;
  /** The answers to questions that were new, by week, oldest first and this week last. `from` is the Monday as YYYY-MM-DD. `percent` is null under `enough` answers. */
  weeks: { from: string; right: number; answers: number; percent: number | null }[];
  /** The last `days` days against as many before them, in percent, by questions of the same skills and levels. Null: too few answers to tell. */
  change: { verdict: 'more' | 'fewer' | 'same'; now: number; before: number; days: number } | null;
  /** The skills to work on, the weakest first. `askable`: there is a question to ask. Null while no skill has a strength. */
  weakest: (SkillRef & { right: number; answers: number; askable: boolean })[] | null;
  /**
   * The middle time of a question by program, in seconds: now, in the days before, and as the exam gives. Null under
   * `enough` answers. While the later days have too few, `seconds` is of them and the days before together, and
   * `before` is null. `slow`: the skills that take longest over what the exam gives.
   */
  pace: (ProgramRef & { seconds: number | null; answers: number; before: number | null; exam: number; slow: { id: string; title: string; seconds: number }[] })[];
  /** The mistakes made more than once, the most often first. `words` is the trap's name on the sheet of its skill. Null while they are looked for. */
  mistakes: { id: string; title: string; trap: string; words: string; times: number; chances: number }[] | null;
  /** Some questions did not open, so a mistake may be missing. */
  incomplete: boolean;
}
export interface ProgressPart {
  programs: ProgramRef[];
  /** How many answers a share or a middle time takes. */
  enough: number;
  views: ProgressView[];
  /** Each day from the Monday of the first week to today, as YYYY-MM-DD, of every program. */
  days: { day: string; questions: number; minutes: number }[];
}

// Settings (#710). The part is sent while Settings or a page under it is where the learner is. Its lists are for
// the page that shows them and come only while that page is open.

/** The states of the sync folder, as `screens/trainer/sync/messages.ts` finds them. The phone words them. */
export const SYNC_STATES = [
  'unsaved', 'review', 'checking', 'off', 'withdrawn', 'denied', 'missing', 'ownStorage', 'unwritten', 'clock',
  'unsynced', 'gap', 'newer', 'waiting', 'lacks', 'ready',
] as const;
export type SyncState = typeof SYNC_STATES[number];

/** One thing that is true of the folder now. */
export interface SyncLine {
  state: SyncState;
  /** The learner has to know: a fault, which gets a sentence. */
  attention: boolean;
  /** What its button does: save again what was not saved, or open the folder chooser. */
  act?: 'retry' | 'choose';
  /** The other device it is about, where it has a name. `gap`, `lacks` and a `ready` with `at` are about one that may have none. */
  name?: string;
  /** `gap`: the records that have not arrived. `lacks`: the devices whose records the folder lacks. */
  count?: number;
  /** `ready`: when `name` last answered, in epoch milliseconds. */
  at?: number;
  /** `unwritten` and `ownStorage`: what stood in the way. */
  cause?: 'read-only' | 'no-space' | 'io';
}

export interface SyncDevice { name: string | null; own: boolean; lastAnswer: number | null }

export interface SyncPart {
  /** For the row in Settings: not chosen, in use, waiting to be agreed to, or failing. `at`: the last pass that worked. */
  state: 'off' | 'on' | 'review' | 'fault';
  at: number | null;
  /** What is true now, the most pressing first. Never empty. */
  lines: SyncLine[];
  /** From the tap until it is done. `opening` is the look at launch. */
  busy: 'opening' | 'choosing' | 'writing' | 'stopping' | null;
  /** The last tap that led to nothing. */
  failed: 'choose' | 'stop' | 'rename' | null;
  /**
   * A folder was chosen and is not in use yet. `holds`: it has progress, which `devices` made. The other kinds are the
   * wrong folder: `instead` names the one to choose for `above` and `own`.
   */
  review: { kind: 'holds' | 'inside' | 'above' | 'own' | 'unreadable'; label: string | null; instead: string | null; devices: (SyncDevice & { answers: number })[] } | null;
  /** The folder in use: where it is, and how many answers this device holds. */
  label: string | null;
  answers: number;
  /** This device first, then the others that have written to the folder. */
  devices: SyncDevice[];
  /** How "Write everything again" ended: with everything in the folder, or not. Null: not asked on this visit. */
  wrote: boolean | null;
}

/** A dropped pack: loaded with so many questions, refused for a reason, or still arriving. */
export interface PackRow {
  name: string;
  questions: number | null;
  refused: 'size' | 'count' | 'unfinished' | 'unreadable' | null;
  /** Why the app's check refused it, in its own words. */
  reason: string | null;
  arriving: boolean;
}

/** Answers that count, and questions taken from mock exams on another device. */
export interface Standing { answers: number; mocks: number }

export interface SettingsPart {
  /** Every program of this build, with its exam date as YYYY-MM-DD. */
  programs: (ProgramRef & { on: boolean; exam: string | null })[];
  /** Today as YYYY-MM-DD: an exam is on that day or later. */
  today: string;
  /** Finding the level, for each program in use: how many questions, and how many of an open one are answered. */
  placement: (ProgramRef & { questions: number; done: number | null })[];
  sync: SyncPart;
  /** The packs of the sync folder. */
  packs: PackRow[];
  /** How many skills are starred, and how many questions are flagged. */
  stars: number;
  flags: number;
  version: string;
  /** On `stars`: the skills of the programs in use, by unit. */
  starred?: { id: string; title: string; program: ProgramRef; skills: { id: string; title: string; on: boolean }[] }[];
  /** On `flags`: the flagged questions, the latest first. */
  flagged?: { item: string; skill: string; reason: typeof FLAG_REASONS[number]; at: number }[];
  /** On `reset`: what would stop counting, in all and by skill. */
  reset?: { all: Standing; skills: ({ id: string; title: string; program: ProgramRef } & Standing)[] };
  /** On `licences`, once their list was read: every package in the app. `key` is what `read` opens. `failed`: the list did not open. */
  licences?: { failed: boolean; groups: { id: 'web' | 'fonts' | 'rust' | 'java'; packages: { key: string; name: string; version: string; licence: string }[] }[] };
}

/** There while the learner has not begun. */
export interface OnboardingPart {
  /** `questions`: how many of its questions finding the level can ask. */
  programs: (ProgramRef & { questions: number })[];
  /** How many questions find the level at most, over all programs that are chosen. */
  placement: number;
  /** The first question is being put on its page: `begun` or a `fault` follows. */
  beginning: boolean;
  /** The synced folder, which brings the progress of a computer. Null where this build has none. */
  join: Join | null;
}
export interface Join {
  /**
   * Not chosen; being chosen or read; it holds progress and nobody has agreed to it yet; it is not the right one; it is
   * in use and nothing has arrived; or something is wrong.
   */
  state: 'off' | 'busy' | 'holds' | 'wrong' | 'empty' | 'fault';
  /** What it holds, by the device it is from. */
  devices: { name: string; answers: number }[];
  /** For `wrong` and `fault`: what it is, and what to do. */
  title: string | null;
  words: string | null;
}

/** What the last set that was to find the level found: each question by its unit, right or not, in the order asked. */
export interface LevelPart { programs: (ProgramRef & { units: { id: string; title: string; answers: boolean[] }[] })[] }

/** Which place the document in the web view is drawn for: the `serial` of that `at`. The phone shows the document then. */
export interface DocumentPart {
  serial: number;
  /** For a sheet: its skill and its title, which the bar of its page shows. Null for a question. */
  skill: string | null;
  title: string | null;
}

export interface Parts {
  practice: PracticePart;
  question: QuestionPart;
  summary: SummaryPart;
  skills: SkillsPart;
  skill: SkillPart;
  progress: ProgressPart;
  settings: SettingsPart;
  onboarding: OnboardingPart;
  level: LevelPart;
  document: DocumentPart;
}
export const PARTS = ['practice', 'question', 'summary', 'skills', 'skill', 'progress', 'settings', 'onboarding', 'level', 'document'] as const satisfies readonly (keyof Parts)[];

/**
 * What the engine sends. It holds only the parts that changed since the last one: a part that is left out stays as it
 * was, and null takes it away. So an answer does not send the list of skills again.
 */
export interface Snapshot { v: typeof CONTRACT_VERSION; parts: { [Name in keyof Parts]?: Parts[Name] | null } }

/** What happens once and is no state: a touch to feel, the first page being drawn, the document's page being over. */
export type Signal =
  /** `key`: a key of the scratch paper or of the calculator, as a key of the system's keyboard ticks. */
  | { type: 'haptic'; kind: 'choose' | 'right' | 'wrong' | 'key' }
  /** The first page can be used: Android logs the cold start as "Fully drawn". */
  | { type: 'drawn' }
  /** The page of the document has nothing left to show, as when a set is over. The phone goes back. */
  | { type: 'leave' }
  /** The first run is over and its question is there: the phone goes to `question`, with Practice under it. */
  | { type: 'begun' }
  /** The set that finds the level is over: `level` takes the place of `question`. */
  | { type: 'placed' }
  /** The set on the question page is over, and `summary` says what it came to. The phone shows that page in its place. */
  | { type: 'ended' }
  /** What a tap could not do: open the learner's record, start a set, save an answer. The phone says so, with "Try again", which sends `retry`. */
  | { type: 'fault'; kind: 'open' | 'start' | 'save' }
  /** The document leads on to another page, as a sheet does to its quick checks. The phone opens it over the one on screen. */
  | { type: 'open'; page: 'question' };

// ---- Intents: phone to engine -------------------------------------------------------------------------------------

export const FLAG_REASONS = ['wrong', 'unclear', 'hide'] as const;

/**
 * How the document is to look: the phone's colours as `#rrggbb` by role, and the bars around it in CSS pixels. The size
 * of its words is the system's: the phone sets the web view's text zoom.
 */
export interface Look {
  dark: boolean;
  colors: Record<string, string>;
  insets: { top: number; right: number; bottom: number; left: number };
}

export type Intent =
  /**
   * Where the learner is now. `serial` counts up, and `document.serial` answers it. `skill`: the one that is open. `trap`:
   * the trap a sheet opens at. `over`: the question page lies under this one, as under a sheet that is read over a
   * question. The phone says it from its stack, which the system keeps when it closes the app.
   */
  | { type: 'at'; page: PhonePage; skill: string | null; serial: number; trap?: string | null; over?: boolean }
  | ({ type: 'look' } & Look)
  /** The system had closed the app, and it is open again where it was: the question page shows the set it showed. Sent before the first `at`. */
  | { type: 'restored' }
  | { type: 'length'; length: Length }
  /** Start on Practice: the next question, or the open set. The phone then goes to `question`. */
  | { type: 'start' }
  /** The launcher shortcut of a program (#711): practise it from now on, and start. What was entered in an open question stays. */
  | { type: 'start-in'; program: Program }
  /** "Try again" after a `fault`. */
  | { type: 'retry' }
  /** Practise these skills, or this program, from now on. Neither: everything that is on. `now`: begin at once, in place of a set left open. */
  | { type: 'practise'; program: Program | null; skills: string[]; now?: boolean }
  /** A set on this one skill, begun on its page. It changes nothing about what is practised otherwise. The phone then goes to `question`. */
  | { type: 'drill'; skill: string }
  /** A focus session on this skill, of so many minutes, or with null the one that was left open. The phone then goes to `question`. */
  | { type: 'focus'; skill: string; minutes: number | null }
  /** Show the clock of the focus session, or put it away. */
  | { type: 'clock'; shown: boolean }
  /** "I don't know." */
  | { type: 'pass' }
  /** Strikeout in the menu: each choice shows its button for striking it out, or no longer does. Kept on this phone. */
  | { type: 'strikeout'; on: boolean }
  | { type: 'flag'; reason: typeof FLAG_REASONS[number]; on: boolean }
  | { type: 'program'; program: Program; on: boolean }
  | { type: 'exam'; program: Program; date: string | null }
  /** Finds the level in this program, or in those that are on: begins it, or goes on with its open one. The phone then goes to `question`. */
  | { type: 'placement'; program: Program | null }
  /** The end of the first run. `begun` answers it, or a `fault`. */
  | { type: 'begin'; programs: Program[]; exams: { program: Program; date: string }[]; placement: boolean }
  // Settings (#710).
  /**
   * The sync folder: choose one, use the one that waits, stop, write everything again, save again what was not saved.
   * The first run sends it too.
   */
  | { type: 'sync'; act: typeof SYNC_ACTS[number] }
  /** Another name for this device. */
  | { type: 'rename'; name: string }
  /** Star a skill, or take the star away: on its own page and in Settings' list. */
  | { type: 'star'; skill: string; on: boolean }
  /** Takes back the flag of a question. */
  | { type: 'unflag'; item: string }
  /**
   * Back while something lies over the question (`QuestionPart.layers`). `pull`: the gesture is held, `by` so much of
   * its way from 0 to 1. `done`: it was let go, or Back was pressed: what lies on top goes. `stop`: it was taken back.
   */
  | { type: 'back'; move: 'pull' | 'done' | 'stop'; by: number }
  /** What was answered stops counting: `all`, or the id of one skill. */
  | { type: 'reset'; scope: string }
  /** What the `read` page shows: `sync`, or the `key` of a licence. `licences` reads their list again. */
  | { type: 'read'; what: string };

export const SYNC_ACTS = ['choose', 'accept', 'stop', 'write', 'retry'] as const;
/** The longest name of a device, as the desktop's field has it. */
export const NAME_LENGTH = 64;

const PROGRAMS: readonly string[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
const isText = (value: unknown): value is string => typeof value === 'string';
const isProgram = (value: unknown): value is Program => isText(value) && PROGRAMS.includes(value);
const isDate = (value: unknown): value is string => isText(value) && /^\d{4}-\d{2}-\d{2}$/.test(value);
const isSize = (value: unknown): value is number => typeof value === 'number' && Number.isFinite(value) && value >= 0;

/** The intent in a message from the phone. Null for anything else: the engine acts on nothing it does not know. */
export function readIntent(message: string): Intent | null {
  let read: unknown;
  try { read = JSON.parse(message); } catch { return null; }
  if (typeof read !== 'object' || read === null) return null;
  const given = read as Record<string, unknown>;
  switch (given.type) {
    case 'at': {
      const { page, skill = null, serial, trap = null, over = false } = given;
      return (PAGES as readonly unknown[]).includes(page) && (skill === null || isText(skill)) && Number.isSafeInteger(serial) && (trap === null || isText(trap))
        && typeof over === 'boolean' ? { type: 'at', page: page as PhonePage, skill, serial: serial as number, trap, over } : null;
    }
    case 'look': {
      const { dark, colors, insets } = given as Partial<Look>;
      const sides = (['top', 'right', 'bottom', 'left'] as const).map(side => insets?.[side]);
      return typeof dark === 'boolean' && typeof colors === 'object' && colors !== null && Object.values(colors).every(colour => /^#[0-9a-f]{6}$/.test(colour))
        && sides.every(isSize)
        ? { type: 'look', dark, colors, insets: { top: sides[0], right: sides[1], bottom: sides[2], left: sides[3] } } : null;
    }
    case 'length': return (LENGTHS as readonly unknown[]).includes(given.length) ? { type: 'length', length: given.length as Length } : null;
    case 'start': case 'retry': case 'pass': case 'restored': return { type: given.type };
    case 'start-in': return isProgram(given.program) ? { type: 'start-in', program: given.program } : null;
    case 'practise': {
      const { program = null, skills, now = false } = given;
      return (program === null || isProgram(program)) && Array.isArray(skills) && skills.every(isText) && typeof now === 'boolean'
        ? { type: 'practise', program, skills, now } : null;
    }
    case 'drill': return isText(given.skill) ? { type: 'drill', skill: given.skill } : null;
    case 'focus': return isText(given.skill) && (given.minutes === null || (isSize(given.minutes) && given.minutes > 0)) ? { type: 'focus', skill: given.skill, minutes: given.minutes } : null;
    case 'clock': return typeof given.shown === 'boolean' ? { type: 'clock', shown: given.shown } : null;
    case 'strikeout': return typeof given.on === 'boolean' ? { type: 'strikeout', on: given.on } : null;
    case 'flag': return (FLAG_REASONS as readonly unknown[]).includes(given.reason) && typeof given.on === 'boolean'
      ? { type: 'flag', reason: given.reason as typeof FLAG_REASONS[number], on: given.on } : null;
    case 'program': return isProgram(given.program) && typeof given.on === 'boolean' ? { type: 'program', program: given.program, on: given.on } : null;
    case 'exam': return isProgram(given.program) && (given.date === null || isDate(given.date)) ? { type: 'exam', program: given.program, date: given.date } : null;
    case 'placement': {
      const { program = null } = given;
      return program === null || isProgram(program) ? { type: 'placement', program } : null;
    }
    case 'begin': {
      const { programs, exams, placement } = given;
      const dates = Array.isArray(exams) ? exams as { program?: unknown; date?: unknown }[] : null;
      return Array.isArray(programs) && programs.every(isProgram) && !!dates && dates.every(exam => isProgram(exam.program) && isDate(exam.date)) && typeof placement === 'boolean'
        ? { type: 'begin', programs, exams: dates.map(({ program, date }) => ({ program: program as Program, date: date as string })), placement } : null;
    }
    // Settings (#710).
    case 'sync': return (SYNC_ACTS as readonly unknown[]).includes(given.act) ? { type: 'sync', act: given.act as typeof SYNC_ACTS[number] } : null;
    case 'rename': return isText(given.name) && given.name.trim() !== '' && given.name.length <= NAME_LENGTH ? { type: 'rename', name: given.name } : null;
    case 'star': return isText(given.skill) && typeof given.on === 'boolean' ? { type: 'star', skill: given.skill, on: given.on } : null;
    case 'unflag': return isText(given.item) ? { type: 'unflag', item: given.item } : null;
    case 'back': return (['pull', 'done', 'stop'] as readonly unknown[]).includes(given.move) && isSize(given.by) && given.by <= 1
      ? { type: 'back', move: given.move as 'pull' | 'done' | 'stop', by: given.by } : null;
    case 'reset': return isText(given.scope) && given.scope !== '' ? { type: 'reset', scope: given.scope } : null;
    case 'read': return isText(given.what) && given.what !== '' ? { type: 'read', what: given.what } : null;
    default: return null;
  }
}

/** What `MainActivity.kt` gives the page before it loads: `window.PhoneShell`. Its calls return at once. */
export interface PhoneShell {
  /** The engine listens from now on. Returns the intents that were sent before, as a JSON list of their messages. */
  hello(): string;
  /** A `Snapshot` as JSON. */
  snapshot(message: string): void;
  /** A `Signal` as JSON. */
  signal(message: string): void;
  /** The top and bottom of the open key rows in web-view pixels, for Android's edge gesture exclusion. */
  gestureExclusion(top: number, bottom: number): void;
  /** Clears the edge gesture exclusion when no key rows are open. */
  clearGestureExclusion(): void;
}
/** What the phone calls: `window.phoneEngine`. */
export interface PhoneEngine { receive(message: string): void }

declare global {
  interface Window { PhoneShell?: PhoneShell; phoneEngine?: PhoneEngine }
}
