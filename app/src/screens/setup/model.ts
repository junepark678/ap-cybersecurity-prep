import { kindCounts, type ResponseKind, type SubjectPart } from '../../content/subject';
import type { PracticeOptions, QuestionPackage, SectionId } from '../../engine';
import { listOf, t, text } from '../../text/catalogue';

export type Timing = PracticeOptions['timing'];
export const TIMINGS: readonly Timing[] = ['standard', 'extended', 'untimed'];

/** Setup's choices. `practice` is the one Practice mode switch (DEC-19); Untimed forces it on (B3.1). */
export interface SetupChoices { timing: Timing; practice: boolean }
export const DEFAULT_CHOICES: SetupChoices = { timing: 'standard', practice: true };

/** B3.1: each section's package minutes times 1.5, rounded up to a whole minute (120 and 75 on a full form). */
export function extendedMinutes(pack: QuestionPackage): Record<SectionId, number> {
  return { I: Math.ceil(pack.section1.minutes * 1.5), II: Math.ceil(pack.section2.minutes * 1.5) };
}

/** The minutes each section gets under a timing, or null when untimed. */
export function sectionMinutes(pack: QuestionPackage, timing: Timing): Record<SectionId, number> | null {
  if (timing === 'untimed') return null;
  return timing === 'extended' ? extendedMinutes(pack) : { I: pack.section1.minutes, II: pack.section2.minutes };
}

const KIND_WORDS: Record<ResponseKind, [one: keyof typeof text, many: keyof typeof text]> = {
  choice: ['kindChoiceOne', 'kindChoice'], numeric: ['kindNumericOne', 'kindNumeric'],
  paper: ['kindPaperOne', 'kindPaper'], typed: ['kindTypedOne', 'kindTyped'],
};

/**
 * What a part holds, by response kind and count from its profile and plan (#341): "60 multiple-choice questions",
 * "5 written parts" for the lettered legacy section, "2 multiple-choice questions and 1 numeric-entry question".
 */
export function partContents(part: SubjectPart): string {
  if (part.cells === 'letter') return t('kindParts', { count: part.items.length });
  return listOf(kindCounts(part).map(({ kind, count }) => count === 1 ? text[KIND_WORDS[kind][0]] : t(KIND_WORDS[kind][1], { count })));
}

/** The distinct part letters of Section II, which is how the sitting counts its written parts. */
export function partCount(pack: QuestionPackage): number {
  return new Set(pack.section2.parts.map(part => part.part)).size;
}

/**
 * The options Begin fixes for the attempt (B3.1 setup table): package break minutes in every mode, the clock running
 * on exit, early end from the Practice mode switch, always on when untimed, and extended minutes only for Extended.
 */
export function practiceOptions(pack: QuestionPackage, { timing, practice }: SetupChoices): PracticeOptions {
  const common = { breakMinutes: pack.break_minutes, clockOnExit: 'runs' as const };
  if (timing === 'extended') return { timing, extendedMinutes: extendedMinutes(pack), allowEarlyEnd: practice, ...common };
  return { timing, allowEarlyEnd: timing === 'untimed' ? true : practice, ...common };
}

/**
 * Moving between timings: entering Untimed forces Practice mode on and remembers the timed setting; leaving it restores
 * that setting (B3.1 setup table).
 */
export function chooseTiming(current: SetupChoices & { timedPractice: boolean }, timing: Timing): SetupChoices & { timedPractice: boolean } {
  if (timing === current.timing) return current;
  if (timing === 'untimed') return { timing, practice: true, timedPractice: current.timing === 'untimed' ? current.timedPractice : current.practice };
  return { timing, practice: current.timing === 'untimed' ? current.timedPractice : current.practice, timedPractice: current.timedPractice };
}
