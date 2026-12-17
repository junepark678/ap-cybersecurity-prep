import type { ContentBlock } from '../../content/types';
import type { EngineState, QuestionPackage, SectionId } from '../../engine';
import { t, text } from '../../text/catalogue';
import { formatClock } from './model';

/**
 * Directions (#81). Each section's directions are blocks in the exam package (the manifest's `directions`, A5), drawn
 * verbatim by the block renderer. A package that carries none falls back to our own default below, built from the
 * text catalogue: it states the number of questions, the time, how answers are recorded, free movement within the
 * section and the five-minute timer change (UI-DIR-03: a lead then five blocks; DEC-24 for the timer).
 */
export function defaultDirections(section: SectionId, pack: QuestionPackage): ContentBlock[] {
  const paragraph = (value: string): ContentBlock => ({ type: 'paragraph', text: value });
  if (section === 'I') {
    const values = { count: pack.section1.questions.length, minutes: pack.section1.minutes };
    return [t('defaultLeadI', values), text.defaultAnswerI, text.defaultMoveI, text.defaultMarkI, text.defaultScratch, text.defaultTimer].map(paragraph);
  }
  const values = { count: pack.section2.parts.length, minutes: pack.section2.minutes };
  return [t('defaultLeadII', values), text.defaultAnswerII, text.defaultMoveII, text.defaultSourcesII, text.defaultScratch, text.defaultTimer].map(paragraph);
}

/** The directions shown for a section: the package's own blocks, or our default when it has none. */
export function sectionDirections(pack: QuestionPackage, section: SectionId): readonly ContentBlock[] {
  // The generated package types restate the block schema under their own names; the shapes are the same.
  const blocks = (section === 'I' ? pack.section1.directions : pack.section2.directions) as unknown as readonly ContentBlock[] | undefined;
  return blocks && blocks.length ? blocks : defaultDirections(section, pack);
}

/** Block scope ids (#77, DEC-51): unique on the page, one per place directions are drawn. */
export const directionsScope = (place: 'panel' | 'intro' | 'lead', section: SectionId) => [place, section].join('-');

/** What the untimed Section I intro (S2, DEC-20) shows: the title, the full time, the directions and Start. */
export interface IntroModel {
  section: 'I';
  title: string;
  /** "Time for this section: 80:00" from the engine's full allowance (DEC-22), or the untimed line. */
  time: string;
  timed: boolean;
  exam: string;
  directions: readonly ContentBlock[];
}

/** The intro model while the engine is in the Section I intro phase; null in any other phase. */
export function introModel(state: EngineState, pack: QuestionPackage): IntroModel | null {
  const { phase, attempt } = state;
  if (!attempt || phase.kind !== 'sectionIntro') return null;
  const seconds = attempt.sections.I.remainingSeconds;
  return {
    section: 'I', title: text.sectionI, exam: pack.exam, directions: sectionDirections(pack, 'I'),
    timed: seconds !== null,
    time: seconds === null ? text.introUntimed : t('introTime', { time: formatClock(seconds) }),
  };
}

/** The platform the directions chord follows: macOS uses its own column, Linux follows Windows (ADR 0002 section 5). */
export type ShortcutPlatform = 'mac' | 'other';
export const shortcutPlatform = (platform: string): ShortcutPlatform => (/^mac/i.test(platform) ? 'mac' : 'other');

/**
 * UI-KEY-04 and UI-HEAD-04: Ctrl+Alt+Shift+D (Windows and Linux) or Cmd+Ctrl+Shift+D (macOS) opens and closes the
 * directions panel. Matched by physical key with exact modifiers; never during composition or with AltGraph held.
 */
export function isDirectionsChord(event: Pick<KeyboardEvent, 'code' | 'ctrlKey' | 'altKey' | 'shiftKey' | 'metaKey' | 'isComposing'> & { getModifierState?: (key: string) => boolean },
  platform: ShortcutPlatform): boolean {
  if (event.code !== 'KeyD' || event.isComposing || !event.shiftKey || !event.ctrlKey) return false;
  if (event.getModifierState?.('AltGraph')) return false;
  return platform === 'mac' ? event.metaKey && !event.altKey : event.altKey && !event.metaKey;
}
