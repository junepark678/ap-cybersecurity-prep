// Where annotations live (#84, DEC-51). Each annotatable scope of content has an owner and a part, and its id is
// `<owner>.<part>`. Records are stored per owner in the engine's `annotations` map under `<section>:<owner>`:
//
//   question stem         <question id>.stem           owner: the question
//   question option       <question id>.option-A ... D owner: the question
//   inline stimulus       <question id>.stimulus       owner: the question
//   shared set stimulus   <set id>.stimulus            owner: the set, so every question of the set shows them
//   Section II source     <owner>.source               owner: chosen by the Section II screens, e.g. `<exam>-S1`
//   Section II prompt     <owner>.prompt               owner: likewise
//
// A source drawn in its own tab and in All Sources keeps one scope id, so both views show the same records. Scope ids
// are unique on a page because question and set ids carry the exam id.
import { readAnnotations, toPayload, type Annotation } from './model';

export type SectionId = 'I' | 'II';
export type OptionLetter = 'A' | 'B' | 'C' | 'D';
export const OPTION_LETTERS: readonly OptionLetter[] = ['A', 'B', 'C', 'D'];

/** The parts DEC-47 lets a student annotate: stems, choices, stimuli, sources and prompts. */
const ANNOTATABLE = /^[A-Za-z0-9][A-Za-z0-9_-]*\.(stem|stimulus|option-[A-D]|source|prompt)$/;

export const contentScope = (owner: string, part: string) => `${owner}.${part}`;
export const isAnnotatableScope = (scope: string) => ANNOTATABLE.test(scope);
/** The owner of an annotatable scope id, or null for any other id. */
export const ownerOf = (scope: string): string | null => (isAnnotatableScope(scope) ? scope.slice(0, scope.lastIndexOf('.')) : null);
/** The engine's key for an owner's records (`setAnnotations` scope). */
export const annotationKey = (section: SectionId, owner: string) => `${section}:${owner}`;

/** A Section I question as the package holds it; only the fields this needs. */
export interface QuestionRef { id: string; stimulus: null | { ref: string } | { blocks: unknown } }

export interface QuestionScopes {
  stem: string;
  options: Record<OptionLetter, string>;
  /** The stimulus scope, null when the question has none. A set's questions share their stimulus's scope. */
  stimulus: string | null;
  /** The owners whose records the question shows: the question, then its set when it has one. */
  owners: string[];
}

export function questionScopes(question: QuestionRef): QuestionScopes {
  const set = question.stimulus && 'ref' in question.stimulus ? question.stimulus.ref : null;
  const options = Object.fromEntries(OPTION_LETTERS.map((letter) => [letter, contentScope(question.id, `option-${letter}`)])) as Record<OptionLetter, string>;
  return {
    stem: contentScope(question.id, 'stem'),
    options,
    stimulus: question.stimulus ? contentScope(set ?? question.id, 'stimulus') : null,
    owners: set ? [question.id, set] : [question.id],
  };
}

/** The records of some owners, read from an attempt's `annotations` map. */
export function annotationsOf(all: Readonly<Record<string, unknown>>, section: SectionId, owners: readonly string[]): Annotation[] {
  return owners.flatMap((owner) => readAnnotations(all[annotationKey(section, owner)]));
}

/** The engine command that stores an owner's list (ADR 0001 section 11). */
export function annotationCommand(section: SectionId, owner: string, list: readonly Annotation[]) {
  return { type: 'setAnnotations' as const, scope: annotationKey(section, owner), payload: toPayload(list) };
}
