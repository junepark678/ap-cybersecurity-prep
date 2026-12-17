import { annotationScope, type AnnotationStore } from '../../annotations';
import { ratioOf } from '../../components/split';
import type { ContentBlock } from '../../content/types';
import type { EngineState, QuestionPackage } from '../../engine';
import { t } from '../../text/catalogue';

/** The tab that stacks every source in package order (DEC-55). Source ids are `S<n>`, so this never collides. */
export const ALL_SOURCES = 'all';

/** One source of the device question (UI-FRQ-02): drawn alone in its tab and in order under All Sources (DEC-55). */
export interface SourceView {
  id: string;
  /** One-based, in package order. */
  number: number;
  /** "Source 1: Firewall rules": the tab label and the heading over its blocks (DEC-55: number and title). */
  name: string;
  blocks: readonly ContentBlock[];
  /** Shared by its tab and All Sources (DEC-51). */
  annotationKey: string;
  /** Block scope id: unique on the page, since only one view of the left pane is drawn at a time. */
  scope: string;
}

/** One prompt of a part: the whole part, or one of its subparts (B(i), B(ii)). */
export interface PromptView {
  sub: string | null;
  blocks: readonly ContentBlock[];
  annotationKey: string;
  scope: string;
}

/** A lettered part: its prompts in package order, answered in one response box (DEC-56). */
export interface PartView {
  letter: string;
  /** The engine's Section II working index for this part. */
  index: number;
  prompts: PromptView[];
}

/** Everything the workspace draws from the package; it never changes during a sitting. */
export interface WorkspaceContent {
  exam: string;
  sources: SourceView[];
  parts: PartView[];
}

const blocksOf = (list: unknown) => list as readonly ContentBlock[];

/**
 * The sources and lettered parts of Section II, from the question package alone. Parts are grouped by letter in the
 * order the package lists them, which is the order the engine keys its responses in, so a part's position is the
 * engine's working index (`goToQuestion`).
 */
export function workspaceContent(questions: QuestionPackage): WorkspaceContent {
  const sources = questions.section2.sources.map((source, index): SourceView => ({
    id: source.id, number: index + 1, name: t('sourceName', { number: index + 1, title: source.title }),
    blocks: blocksOf(source.blocks), annotationKey: annotationScope.source(source.id), scope: `source-${source.id}`,
  }));
  const parts: PartView[] = [];
  for (const prompt of questions.section2.parts) {
    let part = parts.find(entry => entry.letter === prompt.part);
    if (!part) parts.push(part = { letter: prompt.part, index: parts.length, prompts: [] });
    part.prompts.push({
      sub: prompt.sub, blocks: blocksOf(prompt.prompt), annotationKey: annotationScope.prompt(prompt.part, prompt.sub),
      scope: `prompt-${prompt.part}${prompt.sub ? `-${prompt.sub}` : ''}`,
    });
  }
  return { exam: questions.exam, sources, parts };
}

/** The tabs of the left pane in order: All Sources, then one per source (DEC-55). */
export function sourceTabs(content: WorkspaceContent): { id: string; label: string }[] {
  return [{ id: ALL_SOURCES, label: t('allSources') }, ...content.sources.map(source => ({ id: source.id, label: source.name }))];
}

/** A stored tab, or All Sources when it names no source of this package. */
export const knownTab = (tab: string, content: WorkspaceContent): string =>
  tab === ALL_SOURCES || content.sources.some(source => source.id === tab) ? tab : ALL_SOURCES;

/**
 * What changes while the workspace is open, read from the engine alone: the current part (the working index), the
 * divider and the annotations drawn into sources and prompts. Plain values, so the 250 ms ticker redraws nothing.
 */
export interface WorkspaceState {
  index: number;
  dividerRatio: number;
  annotations: AnnotationStore;
}

/** The workspace state on the Section II working screen (S8), or null on any other phase. */
export function workspaceState(state: Readonly<EngineState>): WorkspaceState | null {
  const { phase, attempt } = state;
  if (!attempt || phase.kind !== 'question' || phase.section !== 'II') return null;
  return { index: phase.index, dividerRatio: ratioOf(attempt.prefs.dividerRatio), annotations: attempt.annotations };
}

/**
 * DEC-59's reading rule: while the student scrolls the right pane, the current part is the last part whose heading is
 * at or above the pane's top edge, A when none is, and the last part once the pane is scrolled to its end. `tops` are
 * the headings' top edges in part order, in the same coordinates as `paneTop`; one pixel of slack absorbs rounding.
 */
export function partAtScroll(tops: readonly number[], paneTop: number, atEnd: boolean): number {
  if (!tops.length) return 0;
  if (atEnd) return tops.length - 1;
  let index = 0;
  tops.forEach((top, i) => { if (top <= paneTop + 1) index = i; });
  return index;
}

/** Tab keys (DEC-55): Left and Right move one tab and wrap; Home and End reach the ends. Null for any other key. */
export function moveTab(key: string, index: number, count: number): number | null {
  switch (key) {
    case 'ArrowLeft': return (index - 1 + count) % count;
    case 'ArrowRight': return (index + 1) % count;
    case 'Home': return 0;
    case 'End': return count - 1;
    default: return null;
  }
}
