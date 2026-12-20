import { annotationScope, type AnnotationStore } from '../../annotations';
import type { EngineState, OptionId, QuestionPackage } from '../../engine';
import { LEGACY_LETTERS } from '../../content/subject';
import type { ContentBlock } from '../../content/types';
import { ratioOf } from '../../components/split';

export type Question = QuestionPackage['section1']['questions'][number];

/**
 * The choices in the order they are drawn and read (UI-CHOICE-01, DEC-33: no fifth choice): the legacy lens's profile
 * (`cyber/1`) sets four options.
 */
export const OPTION_IDS = LEGACY_LETTERS as readonly OptionId[];

/**
 * A block list of the package as the renderer types it. The package types are generated from the package schema,
 * whose blocks are the same schema as blocks.schema.json but generated as their own type (#77 does the same).
 */
export const blocksOf = (list: unknown): readonly ContentBlock[] => list as readonly ContentBlock[];

/** The id of one content scope of question `number` ("q12-stem", "q12-option-B"): unique on the page (DEC-51). */
export const scopeId = (number: number, part: string): string => `q${number}-${part}`;

/** The numbers of the questions a shared stimulus serves, first and last: a set is consecutive (docs/contracts.md). */
export interface SetSpan { first: number; last: number }

/**
 * A question's stimulus, resolved: its blocks and the scope their text is anchored to (DEC-51). A shared stimulus is
 * one scope for its whole set (`stimulus-<set id>`), so the set's questions show the same text at the same offsets;
 * an inline stimulus is its question's own scope (`q<n>-stimulus`). A shared stimulus also carries its title and the
 * span of its set.
 */
export interface StimulusView { scope: string; blocks: readonly ContentBlock[]; title: string | null; set: SetSpan | null }

export function stimulusKey(question: Question) {
  return question.stimulus && 'ref' in question.stimulus
    ? annotationScope.stimulus(question.stimulus.ref) : annotationScope.inlineStimulus(question.number);
}

/**
 * What the question view (#78, #79) shows for the open Section I question, read from the engine state alone. Every
 * change it asks for goes back to the engine as a command; the view keeps no answer of its own.
 */
export interface QuestionModel {
  exam: string;
  /** Zero-based position in the section, which keys the question pane so each question opens fresh. */
  index: number;
  question: Question;
  annotations: AnnotationStore;
  /** The stored answer, or null for a blank (DEC-33). */
  selected: OptionId | null;
  /** Mark for Review (UI-QBAR-04, DEC-37); the navigator and the review page draw the same mark (#80). */
  marked: boolean;
  /** Option Eliminator mode (UI-QBAR-06, DEC-36): one switch for Section I, kept across questions. */
  eliminatorMode: boolean;
  /** This question's struck choices (UI-QBAR-07, UI-CHOICE-09, DEC-35), in the order A to D. */
  eliminated: readonly OptionId[];
  /**
   * How the question is drawn: `split` puts the stimulus in a pane beside the question (UI-SPLIT-01, DEC-38), `single`
   * stacks any stimulus above the stem (docs/contracts.md). A split question whose stimulus cannot be resolved is
   * drawn single.
   */
  layout: 'single' | 'split';
  stimulus: StimulusView | null;
  /** The left pane's share for the split layout, from the engine's `dividerRatio` preference (DEC-39, DEC-40). */
  dividerRatio: number;
}

/** The span of the questions that use shared stimulus `id`, or null when none does. */
export function setSpan(id: string, questions: QuestionPackage): SetSpan | null {
  const numbers = questions.section1.questions
    .filter(question => question.stimulus !== null && 'ref' in question.stimulus && question.stimulus.ref === id)
    .map(question => question.number);
  return numbers.length ? { first: Math.min(...numbers), last: Math.max(...numbers) } : null;
}

/** The stimulus of `question`: inline, or the shared one it names; null for none or an unknown id. */
export function resolveStimulus(question: Question, questions: QuestionPackage): StimulusView | null {
  const slot = question.stimulus;
  if (!slot) return null;
  if ('blocks' in slot) return { scope: scopeId(question.number, 'stimulus'), blocks: blocksOf(slot.blocks), title: null, set: null };
  const shared = questions.section1.stimuli.find(stimulus => stimulus.id === slot.ref);
  return shared ? { scope: `stimulus-${shared.id}`, blocks: blocksOf(shared.blocks), title: shared.title, set: setSpan(shared.id, questions) } : null;
}

/** The open Section I question, or null on any other phase (the review page and the other screens draw no question). */
export function questionModel(state: Readonly<EngineState>, questions: QuestionPackage): QuestionModel | null {
  const { phase, attempt } = state;
  if (!attempt || phase.kind !== 'question' || phase.section !== 'I') return null;
  const question = questions.section1.questions[phase.index];
  if (!question) return null;
  const answer = attempt.questions[question.number];
  const stimulus = resolveStimulus(question, questions);
  return {
    exam: questions.exam,
    index: phase.index,
    question,
    annotations: attempt.annotations,
    selected: answer?.selected ?? null,
    marked: answer?.marked ?? false,
    eliminatorMode: attempt.prefs.eliminatorMode,
    eliminated: OPTION_IDS.filter(option => answer?.eliminated.includes(option)),
    layout: question.layout === 'split' && stimulus ? 'split' : 'single',
    stimulus,
    dividerRatio: ratioOf(attempt.prefs.dividerRatio),
  };
}

/** Keys that move focus inside the choice group, and the keys that choose the focused choice (DEC-33). */
export type GroupKey = 'ArrowDown' | 'ArrowRight' | 'ArrowUp' | 'ArrowLeft' | 'Home' | 'End';
const MOVES: Record<GroupKey, (index: number, count: number) => number> = {
  ArrowDown: (index, count) => (index + 1) % count,
  ArrowRight: (index, count) => (index + 1) % count,
  ArrowUp: (index, count) => (index - 1 + count) % count,
  ArrowLeft: (index, count) => (index - 1 + count) % count,
  Home: () => 0,
  End: (_, count) => count - 1,
};

/**
 * Where a key moves focus in the choice group, wrapping at either end, or null when the key does not move it. Moving
 * never changes the answer: Space or Enter chooses, so reading the choices with the arrow keys cannot change a
 * stored answer by accident.
 */
export function moveFocus(key: string, index: number, count: number): number | null {
  return Object.prototype.hasOwnProperty.call(MOVES, key) ? MOVES[key as GroupKey](index, count) : null;
}

/** Space and Enter choose the focused choice; a second press on the selected choice clears it (DEC-33). */
export const isChooseKey = (event: Pick<KeyboardEvent, 'key' | 'code'>): boolean =>
  event.key === ' ' || event.key === 'Enter' || event.code === 'Space' || event.code === 'Enter' || event.code === 'NumpadEnter';
