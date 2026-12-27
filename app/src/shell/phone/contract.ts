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
export const PAGES = ['practice', 'skills', 'progress', 'question', 'summary', 'skill', 'sheet', 'settings', 'onboarding'] as const;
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
  /** The programs in use, with how many of their skills are due. */
  programs: (ProgramRef & { due: number })[];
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
  /** The trap that the wrong answer on screen ran into, where the sheet names it: "Read about it" then opens the sheet there. */
  trap?: string | null;
  /**
   * The clock of a focus session, or null where there is none. `left`: the milliseconds left when this was sent, from
   * which the phone counts down while it `runs`. `shown`: the learner wants to see it.
   */
  clock?: { left: number; runs: boolean; shown: boolean } | null;
}

/** What the set that has just ended came to. There while its end is the latest thing that happened. */
export interface SummaryPart {
  answers: number;
  right: number;
  /** The skills that were asked, in the order asked. `band` is the strength after the set, `before` the one it began with. */
  skills: (SkillRef & { before: Band })[];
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
  /** Right at the first try, in percent, by week, oldest first. `from` is the Monday as YYYY-MM-DD. Null: nothing was answered. */
  weeks: { from: string; percent: number | null }[];
  /** The skills with the lowest strength among those answered. */
  weakest: (SkillRef & { right: number; answers: number })[];
  /** Seconds for one question, by program, beside the pace of the exam. */
  pace: (ProgramRef & { seconds: number; exam: number | null })[];
}
export interface ProgressPart { programs: ProgramRef[]; views: ProgressView[] }

export interface SettingsPart {
  /** Every program of this build, with its exam date as YYYY-MM-DD. */
  programs: (ProgramRef & { on: boolean; exam: string | null })[];
  /** The synced folder: not chosen, in use, waiting to be agreed to, or failing. `at`: the last pass that worked. */
  sync: { state: 'off' | 'on' | 'review' | 'fault'; at: number | null };
  version: string;
}

/** There while the learner has not begun. */
export interface OnboardingPart {
  programs: ProgramRef[];
  /** How many questions find the level. */
  placement: number;
}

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
  document: DocumentPart;
}
export const PARTS = ['practice', 'question', 'summary', 'skills', 'skill', 'progress', 'settings', 'onboarding', 'document'] as const satisfies readonly (keyof Parts)[];

/**
 * What the engine sends. It holds only the parts that changed since the last one: a part that is left out stays as it
 * was, and null takes it away. So an answer does not send the list of skills again.
 */
export interface Snapshot { v: typeof CONTRACT_VERSION; parts: { [Name in keyof Parts]?: Parts[Name] | null } }

/** What happens once and is no state: a touch to feel, the first page being drawn, the document's page being over. */
export type Signal =
  | { type: 'haptic'; kind: 'choose' | 'right' | 'wrong' }
  /** The first page can be used: Android logs the cold start as "Fully drawn". */
  | { type: 'drawn' }
  /** The page of the document has nothing left to show, as when a set is over. The phone goes back. */
  | { type: 'leave' }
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
  /** Where the learner is now. `serial` counts up, and `document.serial` answers it. `skill`: the one that is open. `trap`: the trap a sheet opens at. */
  | { type: 'at'; page: PhonePage; skill: string | null; serial: number; trap?: string | null }
  | ({ type: 'look' } & Look)
  | { type: 'length'; length: Length }
  /** Start on Practice: the next question, or the open set. The phone then goes to `question`. */
  | { type: 'start' }
  /** The launcher shortcut of a program (#711): practise it from now on, and start. What was entered in an open question stays. */
  | { type: 'start-in'; program: Program }
  /** "Try again" after a `fault`. */
  | { type: 'retry' }
  /** Practise these skills, or this program, from now on. Neither: everything that is on. `now`: begin at once, in place of a set left open. */
  | { type: 'practise'; program: Program | null; skills: string[]; now?: boolean }
  /** Star a skill, or take the star away. */
  | { type: 'star'; skill: string; on: boolean }
  /** A set on this one skill, begun on its page. It changes nothing about what is practised otherwise. The phone then goes to `question`. */
  | { type: 'drill'; skill: string }
  /** A focus session on this skill, of so many minutes, or with null the one that was left open. The phone then goes to `question`. */
  | { type: 'focus'; skill: string; minutes: number | null }
  /** Show the clock of the focus session, or put it away. */
  | { type: 'clock'; shown: boolean }
  /** "I don't know." */
  | { type: 'pass' }
  | { type: 'flag'; reason: typeof FLAG_REASONS[number]; on: boolean }
  | { type: 'program'; program: Program; on: boolean }
  | { type: 'exam'; program: Program; date: string | null }
  /** The end of the first run. */
  | { type: 'begin'; programs: Program[]; exams: { program: Program; date: string }[]; placement: boolean };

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
      const { page, skill = null, serial, trap = null } = given;
      return (PAGES as readonly unknown[]).includes(page) && (skill === null || isText(skill)) && Number.isSafeInteger(serial) && (trap === null || isText(trap))
        ? { type: 'at', page: page as PhonePage, skill, serial: serial as number, trap } : null;
    }
    case 'look': {
      const { dark, colors, insets } = given as Partial<Look>;
      const sides = (['top', 'right', 'bottom', 'left'] as const).map(side => insets?.[side]);
      return typeof dark === 'boolean' && typeof colors === 'object' && colors !== null && Object.values(colors).every(colour => /^#[0-9a-f]{6}$/.test(colour))
        && sides.every(isSize)
        ? { type: 'look', dark, colors, insets: { top: sides[0], right: sides[1], bottom: sides[2], left: sides[3] } } : null;
    }
    case 'length': return (LENGTHS as readonly unknown[]).includes(given.length) ? { type: 'length', length: given.length as Length } : null;
    case 'start': case 'retry': case 'pass': return { type: given.type };
    case 'start-in': return isProgram(given.program) ? { type: 'start-in', program: given.program } : null;
    case 'practise': {
      const { program = null, skills, now = false } = given;
      return (program === null || isProgram(program)) && Array.isArray(skills) && skills.every(isText) && typeof now === 'boolean'
        ? { type: 'practise', program, skills, now } : null;
    }
    case 'star': return isText(given.skill) && typeof given.on === 'boolean' ? { type: 'star', skill: given.skill, on: given.on } : null;
    case 'drill': return isText(given.skill) ? { type: 'drill', skill: given.skill } : null;
    case 'focus': return isText(given.skill) && (given.minutes === null || (isSize(given.minutes) && given.minutes > 0)) ? { type: 'focus', skill: given.skill, minutes: given.minutes } : null;
    case 'clock': return typeof given.shown === 'boolean' ? { type: 'clock', shown: given.shown } : null;
    case 'flag': return (FLAG_REASONS as readonly unknown[]).includes(given.reason) && typeof given.on === 'boolean'
      ? { type: 'flag', reason: given.reason as typeof FLAG_REASONS[number], on: given.on } : null;
    case 'program': return isProgram(given.program) && typeof given.on === 'boolean' ? { type: 'program', program: given.program, on: given.on } : null;
    case 'exam': return isProgram(given.program) && (given.date === null || isDate(given.date)) ? { type: 'exam', program: given.program, date: given.date } : null;
    case 'begin': {
      const { programs, exams, placement } = given;
      const dates = Array.isArray(exams) ? exams as { program?: unknown; date?: unknown }[] : null;
      return Array.isArray(programs) && programs.every(isProgram) && !!dates && dates.every(exam => isProgram(exam.program) && isDate(exam.date)) && typeof placement === 'boolean'
        ? { type: 'begin', programs, exams: dates.map(({ program, date }) => ({ program: program as Program, date: date as string })), placement } : null;
    }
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
}
/** What the phone calls: `window.phoneEngine`. */
export interface PhoneEngine { receive(message: string): void }

declare global {
  interface Window { PhoneShell?: PhoneShell; phoneEngine?: PhoneEngine }
}
