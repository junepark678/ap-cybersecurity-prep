// The subject view (#341): what the catalogue, the exam frame, the review grid, setup and results read about a form,
// taken from its profile and plan instead of from fixed Cybersecurity numbers.
//
// ADR 0003 section 3: the profile owns option counts, taxonomy, counts, scoring and permitted policies. A legacy
// package is read through the same lens the ADR describes for v1 (section 1): two parts, `I` (choice) and `II`
// (typed), a skippable break between them, and the `cyber/1` profile. A v2 manifest is read from its plan and its
// resolved profile. Nothing here formats a sentence: screens put these values into the text catalogue's words.
import { PROFILE_CYBER_1 } from './generated/profiles';
import type { VersionedManifest } from './generated/versioned-manifest';
import type { ExamQuestions } from './types';

type Plan = VersionedManifest['plan'];
type Module = Plan['modules'][number];
export type Profile = VersionedManifest['profile'];
export type ResponseKind = Module['items'][number]['kind'];
export type Scoring = Profile['scoring'];
export type ReviewScope = Module['review'];
export type CalculatorMode = Module['tools']['calculator']['mode'];

/** The profile every legacy package is read under (ADR 0003 sections 1 and 2: `cyber/1` is the legacy lens). */
export const LEGACY_PROFILE = 'cyber/1';
/** The program and edition of the legacy lens. */
export const LEGACY_PROGRAM = 'cyber';
export const LEGACY_EDITION = '1';

export interface SubjectItem {
  /** The semantic item id (ADR 0003 section 2), or a legacy part letter for the typed section. */
  id: string;
  kind: ResponseKind;
  /** The display number: a presentation value that may repeat across parts and branches. */
  number: number;
  /** A legacy typed part's letter, shown in place of the number. */
  letter?: string;
  pretest: boolean;
  subject: string | null;
  /** The profile domain and skill the item practises (#373), or null where it names none. */
  domain: string | null;
  skill: string | null;
  /** A handwritten question's written parts by letter (#360), from the manifest; absent for an item without parts. */
  parts?: readonly string[];
}

/** A profile's domains with their skills, in the profile's order (#373). */
export type SubjectDomain = NonNullable<Profile['domains']>[number];

export interface SubjectPart {
  /** `I` or `II` under the legacy lens; the module id of a plan. */
  id: string;
  /** What follows "Section" in the part's title: `I`, `II`, or the plan position `1`, `2`, ... */
  label: string;
  minutes: number;
  items: SubjectItem[];
  /** The distinct response kinds in item order. */
  kinds: ResponseKind[];
  /** Cells are numbered questions, or lettered parts (the legacy typed section, DEC-60). */
  cells: 'number' | 'letter';
  /** Whether items carry Mark for Review (DEC-61 leaves it out of the legacy typed section). */
  marks: boolean;
  review: ReviewScope;
  calculator: CalculatorMode;
  reference: boolean;
  /** Earlier parts shown read-only inside this one (ADR 0003 section 5). */
  includes: string[];
  /** A plan module's own directions; null for a legacy section, whose directions are package blocks. */
  directions: readonly string[] | null;
}

export type SubjectStep =
  | { kind: 'part'; label: string; parts: SubjectPart[] }
  | { kind: 'break'; minutes: number };

export interface SubjectView {
  profile: string;
  scoring: Scoring;
  /** The profile's option count as letters: A, B, C and D for four. */
  letters: string[];
  /** The profile's subject taxonomy. */
  subjects: readonly string[];
  /** The profile's domains and skills (#373); none for a profile that defines none. */
  domains: readonly SubjectDomain[];
  /** The path in order. A route step lists both alternatives, which share minutes, item count and tools. */
  steps: SubjectStep[];
  /** Every part by id, alternatives included. */
  parts: ReadonlyMap<string, SubjectPart>;
}

/** The first `count` capital letters. */
export function optionLetters(count: number): string[] {
  return Array.from({ length: count }, (_, index) => String.fromCharCode(65 + index));
}

/**
 * The legacy lens's profile, imported by its own name so this module needs no other profile. `EXAM_PROFILES` selects
 * the development map when the build flag is false or undefined, and the release map when it is true (#434).
 */
const LEGACY: Profile = PROFILE_CYBER_1;

/** The legacy lens's option letters, from the `cyber/1` profile's option count (A to D). */
export const LEGACY_LETTERS: readonly string[] = optionLetters(LEGACY.option_count);

const distinct = <T>(values: readonly T[]) => [...new Set(values)];

function view(profile: Profile, steps: SubjectStep[]): SubjectView {
  const parts = new Map<string, SubjectPart>();
  for (const step of steps) if (step.kind === 'part') for (const part of step.parts) parts.set(part.id, part);
  return {
    profile: profile.id, scoring: profile.scoring, letters: optionLetters(profile.option_count), subjects: profile.subjects,
    domains: profile.domains ?? [], steps, parts
  };
}

const legacyViews = new WeakMap<ExamQuestions, SubjectView>();

/**
 * A legacy package through the v1 lens: Section I of choice questions, the skippable break, and Section II of lettered
 * typed parts. Review is per section, and neither section offers a calculator or reference (DEC-15).
 */
export function legacySubject(pack: ExamQuestions): SubjectView {
  const known = legacyViews.get(pack);
  if (known) return known;
  const profile = LEGACY;
  const policy = { review: 'module' as const, calculator: 'off' as const, reference: false, includes: [], directions: null };
  const questions: SubjectItem[] = pack.section1.questions.map(question =>
    ({ id: question.id, kind: 'choice', number: question.number, pretest: false, subject: null, domain: null, skill: null }));
  const letters = distinct(pack.section2.parts.map(part => part.part));
  const responses: SubjectItem[] = letters.map((letter, index) =>
    ({ id: letter, kind: 'typed', number: index + 1, letter, pretest: false, subject: null, domain: null, skill: null }));
  const one: SubjectPart = { id: 'I', label: 'I', minutes: pack.section1.minutes, items: questions, kinds: ['choice'], cells: 'number', marks: true, ...policy };
  const two: SubjectPart = { id: 'II', label: 'II', minutes: pack.section2.minutes, items: responses, kinds: ['typed'], cells: 'letter', marks: false, ...policy };
  const result = view(profile, [
    { kind: 'part', label: one.label, parts: [one] },
    { kind: 'break', minutes: pack.break_minutes },
    { kind: 'part', label: two.label, parts: [two] },
  ]);
  legacyViews.set(pack, result);
  return result;
}

/** A plan item's display number, read from its loaded question asset (the manifest carries none). */
export interface QuestionNumber { id: string; number: number }

function planPart(module: Module, label: string, numbers: ReadonlyMap<string, number>): SubjectPart {
  const items: SubjectItem[] = module.items.map(item => {
    const number = numbers.get(item.id);
    if (number === undefined) throw new RangeError(`No question asset gives a number for item ${item.id}`);
    return {
      id: item.id, kind: item.kind, number, pretest: item.pretest === true, subject: item.subject ?? null,
      domain: item.domain ?? null, skill: item.skill ?? null, ...(item.parts ? { parts: item.parts } : {}),
    };
  });
  return {
    id: module.id, label, minutes: module.minutes, items, kinds: distinct(items.map(item => item.kind)),
    cells: 'number', marks: true, review: module.review, calculator: module.tools.calculator.mode,
    reference: module.tools.reference, includes: [...module.includes], directions: module.directions,
  };
}

/**
 * A v2 manifest's plan in slot order, with each item's display number from its loaded question asset, as #339's
 * sitting shows it. Parts are numbered by their position on the path, so both alternatives of a route share a label.
 * Item numbers are the author's and may repeat across parts and branches (ADR 0003 section 2); items are told apart by
 * their semantic ids. Every item on the plan needs its question: the manifest has no numbers to fall back on.
 */
export function planSubject(manifest: Pick<VersionedManifest, 'plan' | 'profile'>, questions: Iterable<QuestionNumber>): SubjectView {
  const { plan, profile } = manifest;
  const numbers = new Map([...questions].map(question => [question.id, question.number]));
  const modules = new Map(plan.modules.map(module => [module.id, module]));
  const steps: SubjectStep[] = [];
  let position = 0;
  for (const slot of plan.slots) {
    if (slot.type === 'break') { steps.push({ kind: 'break', minutes: slot.minutes }); continue; }
    const ids = slot.type === 'module' ? [slot.module] : [slot.lower, slot.upper];
    const label = String(++position);
    steps.push({ kind: 'part', label, parts: ids.map(id => planPart(modules.get(id)!, label, numbers)) });
  }
  return view(profile, steps);
}

/** The parts in path order, one per step: a route step's first alternative stands for both. */
export function pathParts(subject: SubjectView): SubjectPart[] {
  return subject.steps.flatMap(step => step.kind === 'part' ? [step.parts[0]] : []);
}

/** How many items of each kind a part holds, in first-appearance order. */
export function kindCounts(part: SubjectPart): { kind: ResponseKind; count: number }[] {
  return part.kinds.map(kind => ({ kind, count: part.items.filter(item => item.kind === kind).length }));
}
