import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { annotationsFor, type AnnotationStore } from '../../annotations';
import { ResponseEditor, revealIn, SplitPanes, type SaveState } from '../../components';
import { isKey } from '../../components/focus';
import type { Engine, QuestionPackage } from '../../engine';
import { Blocks } from '../../render';
import { beneathBreak, useAnnotationView, useDispatch, useEngine, useEngineState } from '../../shell/hooks';
import { useResponseEditor } from '../../shell/hooks/response-editor';
import { t, text } from '../../text/catalogue';
import { ALL_SOURCES, knownTab, moveTab, partAtScroll, sourceTabs, workspaceContent, workspaceState,
  type PartView, type WorkspaceContent } from './model';
import type { WorkspaceView } from './view-state';
import './workspace.css';

const SPLIT_ID = 'workspace-split';
/** Keys that scroll a focused scroll region: a press on the right pane itself counts as the student scrolling it. */
const SCROLL_KEYS = new Set(['ArrowUp', 'ArrowDown', 'PageUp', 'PageDown', 'Home', 'End', ' ', 'Spacebar']);
/** Marks the response boxes as outside annotation and the line reader (DEC-53, UI-FRQ-15); read by #85 and #88. */
const RESPONSE = { 'data-apcy-no-annotate': '', 'data-reader-exclude': '' };
/** The reading regions the line reader dims and annotate reads (DEC-53, UI-FRQ-15); response boxes are excluded. */
const READING = { sources: { 'data-reading': 'sources' }, prompts: { 'data-reading': 'prompts' } } as const;
/**
 * The split's identities (SplitContent): each left view is its own scroll element, so a tab opens where it was left;
 * the right pane is one element for the whole visit. `controls` ties the tabs to the left pane.
 */
const panes = (tab: string) => ({ leftKey: `sources-${tab}`, rightKey: 'parts' });
const TAB_CONTROLS = { controls: `${SPLIT_ID}-panel` };
const tabId = (id: string) => `source-tab-${id}`;

const scrollerOf = (root: HTMLElement | null, side: 'left' | 'right') =>
  root?.querySelector<HTMLElement>(`.SplitPanes__scroll--${side}`) ?? null;
const wideBlocks = (scroller: HTMLElement) => [...scroller.querySelectorAll<HTMLElement>('.Blocks__scroll')];

/**
 * The tab strip fixed above the left scroll region (DEC-55): All Sources, then one tab per source. Exactly one tab is
 * selected; a click or Left, Right, Home and End select, and the selected tab is scrolled into view along the strip.
 * The strip is one Tab stop (a roving tabindex).
 */
function SourceTabs({ tabs, selected, controls, onSelect }: {
  tabs: { id: string; label: string }[]; selected: string; controls: string; onSelect: (id: string) => void;
}) {
  const strip = useRef<HTMLDivElement>(null);
  useLayoutEffect(() => {
    const box = strip.current;
    const tab = box?.querySelector<HTMLElement>('[aria-selected="true"]');
    if (!box || !tab) return;
    const reveal = () => {
      const [view, own] = [box.getBoundingClientRect(), tab.getBoundingClientRect()];
      if (own.left < view.left || own.width > view.width) box.scrollLeft += own.left - view.left;
      else if (own.right > view.right) box.scrollLeft += Math.ceil(own.right - view.right);
    };
    reveal();
    const observer = new ResizeObserver(reveal);
    observer.observe(box);
    observer.observe(tab);
    return () => observer.disconnect();
  }, [selected]);
  const onKeyDown = (event: KeyboardEvent) => {
    const key = (['ArrowLeft', 'ArrowRight', 'Home', 'End'] as const).find(name => isKey(event, name));
    if (!key || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
    const next = moveTab(key, tabs.findIndex(tab => tab.id === selected), tabs.length);
    if (next === null) return;
    event.preventDefault();
    onSelect(tabs[next].id);
    strip.current?.querySelector<HTMLElement>(`[data-tab="${tabs[next].id}"]`)?.focus();
  };
  return <div class="SourceTabs" role="tablist" aria-label={text.sourceTabs} ref={strip} onKeyDown={onKeyDown}>
    {tabs.map(tab => <button type="button" role="tab" class="SourceTab" key={tab.id} id={tabId(tab.id)} data-tab={tab.id}
      aria-selected={tab.id === selected} aria-controls={controls} tabIndex={tab.id === selected ? 0 : -1}
      onClick={() => onSelect(tab.id)}>{tab.label}</button>)}
  </div>;
}

/** The left pane's content for one tab: every source in package order, or the one source (DEC-55). */
function SourcesColumn({ content, tab, annotations }: { content: WorkspaceContent; tab: string; annotations: AnnotationStore }) {
  const shown = tab === ALL_SOURCES ? content.sources : content.sources.filter(source => source.id === tab);
  const { store, editing } = useAnnotationView(annotations);
  return <div class="SourcesColumn" {...READING.sources} data-view={tab}>
    {shown.map(source => <section class="SourceBlock" key={source.id} data-source={source.id} aria-labelledby={`${source.scope}-title`}>
      <h2 class="SourceBlock__title" id={`${source.scope}-title`}>{source.name}</h2>
      <Blocks blocks={source.blocks} scope={source.scope} exam={content.exam} class="SourceBlock__blocks"
        annotations={annotationsFor(store, source.annotationKey, editing)} />
    </section>)}
  </div>;
}

/**
 * One lettered part (DEC-56): its heading, each prompt (a subpart's label beside its prompt), then its own response
 * box labelled "Part A response" with the autosave caption and the toolbar. The box is the B3.5 editor, bound to the
 * engine's response for this letter; every edit is a `setResponse` (DEC-58).
 */
function PartSection({ part, exam, annotations, engine, positions, flush, saveStatus }: {
  part: PartView; exam: string; annotations: AnnotationStore; engine: Engine; flush?: () => void; saveStatus: SaveState;
  positions: WorkspaceView['positions'];
}) {
  const mount = useResponseEditor({ engine, part: part.letter, positions, flush });
  const { store, editing } = useAnnotationView(annotations);
  const heading = `part-${part.letter}-heading`;
  return <section class="PartSection" data-part-section={part.letter} aria-labelledby={heading}>
    <h2 class="PartSection__heading" id={heading}>{t('partHeading', { part: part.letter })}</h2>
    {part.prompts.map(prompt => <div class={prompt.sub ? 'PartSection__prompt PartSection__prompt--sub' : 'PartSection__prompt'} key={prompt.scope}>
      {prompt.sub ? <span class="PartSection__sub">{t('subpartLabel', { sub: prompt.sub })}</span> : null}
      <Blocks blocks={prompt.blocks} scope={prompt.scope} exam={exam} class="PartSection__blocks"
        annotations={annotationsFor(store, prompt.annotationKey, editing)} />
    </div>)}
    <div class="PartSection__response" {...RESPONSE}>
      <ResponseEditor id={`part-${part.letter}`} label={t('partResponse', { part: part.letter })} mount={mount} saveStatus={saveStatus} />
    </div>
  </section>;
}

export interface WorkspaceProps {
  questions: QuestionPackage;
  /** The sitting window's view state: tab, scroll offsets and focus requests (DEC-54, DEC-55, DEC-59). */
  view: WorkspaceView;
  /** The same attempt switch used on Section I reading panes (DEC-53). */
  lineReader?: boolean;
  /** Drawn above part A: the brief directions lead (DEC-20). */
  lead?: ComponentChildren;
  /** The storage adapter's flush, run when a response box loses focus (DEC-58). */
  flush?: () => void;
  /** The storage adapter's last status, for each box's caption (DEC-58). */
  saveStatus?: SaveState;
}

/**
 * The Section II working screen (S8; DEC-54 to DEC-59, UI-FRQ-12 to UI-FRQ-17), in the frame's content band. The split
 * layout of B1.4 holds the sources on the left, under their tab strip, and on the right the directions lead and the
 * five lettered parts, each with its prompts and its own response box. The divider starts at equal halves, moves from
 * 30% to 70% and is kept for the section by the engine's `dividerRatio` preference. Each pane scrolls on its own; the
 * selected tab, both views' offsets and the right pane's offset live in `view`, so they survive tab changes, the review
 * page and anything else that takes the workspace away.
 *
 * The current part is the engine's working index (DEC-59): focus in a part's editor makes it current, and so does the
 * student scrolling the right pane (the last heading at or above its top, A by default, E at the end of the range).
 * A deliberate jump (Back, Next, the parts menu or a review letter) scrolls the part's heading to the top and focuses
 * its editor, and the part stays current until another part takes focus or the student scrolls.
 */
export function Workspace({ questions, view, lead, lineReader, flush, saveStatus = null }: WorkspaceProps) {
  const engine = useEngine();
  const dispatch = useDispatch();
  const content = useMemo(() => workspaceContent(questions), [questions]);
  const state = useEngineState(state => workspaceState(beneathBreak(state)));
  const [tab, setTab] = useState(() => knownTab(view.tab, content));
  const root = useRef<HTMLDivElement>(null);
  /** The student has scrolled the right pane since the last focus or jump (DEC-59). */
  const scrolling = useRef(false);
  const ready = state !== null;

  const goTo = (index: number) => {
    const phase = engine.getState().phase;
    if (index >= 0 && phase.kind === 'question' && phase.section === 'II' && phase.index !== index) dispatch({ type: 'goToQuestion', index });
  };

  // The left pane: each view opens where it was left (DEC-55), the pane and every wide block in it.
  useLayoutEffect(() => {
    const scroller = scrollerOf(root.current, 'left');
    if (!scroller) return undefined;
    const saved = view.offsets.get(tab);
    if (saved) {
      scroller.scrollTop = saved.top;
      scroller.scrollLeft = saved.left;
      wideBlocks(scroller).forEach((block, i) => { block.scrollLeft = saved.wide[i] ?? 0; });
    }
    const save = () => view.offsets.set(tab, { top: scroller.scrollTop, left: scroller.scrollLeft, wide: wideBlocks(scroller).map(block => block.scrollLeft) });
    scroller.addEventListener('scroll', save, { capture: true, passive: true });
    return () => scroller.removeEventListener('scroll', save, { capture: true });
  }, [tab, view, ready]);

  // The right pane: its offset, the reading rule while the student scrolls, and focus requests (DEC-59).
  useLayoutEffect(() => {
    const scroller = scrollerOf(root.current, 'right');
    if (!scroller) return undefined;
    scroller.scrollTop = view.right;
    const jump = (mounting = false) => {
      const requested = view.takeFocus();
      // A reload has no window offsets. Reveal the stored part without taking focus, leaving A's lead visible.
      const letter = requested ?? (mounting && !view.rightPart && state?.index ? content.parts[state.index].letter : null);
      if (!letter) return;
      scrolling.current = false;
      // Returning to the same part from review keeps the precise offset, including deep inside a long response.
      if (!mounting || view.rightPart !== letter) {
        const heading = scroller.querySelector<HTMLElement>(`#part-${letter}-heading`);
        if (heading) scroller.scrollTop += heading.getBoundingClientRect().top - scroller.getBoundingClientRect().top;
      }
      if (requested) {
        view.positions.get(letter)?.focus?.();
        // A long response may extend several screens below its heading. Reveal the restored
        // selection before the next keystroke can replace it, preserving an already visible range.
        const selection = window.getSelection();
        if (selection?.rangeCount && scroller.querySelector(`#part-${letter}-box`)?.contains(selection.focusNode)) {
          const range = selection.getRangeAt(0).cloneRange();
          if (range.getBoundingClientRect().height > scroller.clientHeight && selection.focusNode) {
            range.setStart(selection.focusNode, selection.focusOffset);
            range.collapse(true);
          }
          const rect = range.getBoundingClientRect();
          if (rect.height) revealIn(scroller, rect, { x: false, y: true });
        }
      }
      view.right = scroller.scrollTop;
    };
    const onScroll = () => {
      view.right = scroller.scrollTop;
      if (!scrolling.current) return;
      const headings = [...scroller.querySelectorAll<HTMLElement>('.PartSection__heading')];
      const atEnd = scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 1;
      goTo(partAtScroll(headings.map(heading => heading.getBoundingClientRect().top), scroller.getBoundingClientRect().top, atEnd));
    };
    const student = () => { scrolling.current = true; };
    const onKeyDown = (event: KeyboardEvent) => { if (event.target === scroller && SCROLL_KEYS.has(event.key)) student(); };
    // A press on the region itself, not on its content, is a press on its scrollbar.
    const onPointerDown = (event: PointerEvent) => { if (event.target === scroller) student(); };
    scroller.addEventListener('scroll', onScroll, { passive: true });
    scroller.addEventListener('wheel', student, { passive: true });
    scroller.addEventListener('touchstart', student, { passive: true });
    scroller.addEventListener('keydown', onKeyDown);
    scroller.addEventListener('pointerdown', onPointerDown);
    jump(true);
    const off = view.subscribe(jump);
    return () => {
      off();
      scroller.removeEventListener('scroll', onScroll);
      scroller.removeEventListener('wheel', student);
      scroller.removeEventListener('touchstart', student);
      scroller.removeEventListener('keydown', onKeyDown);
      scroller.removeEventListener('pointerdown', onPointerDown);
    };
  }, [view, content, ready]);

  useLayoutEffect(() => {
    if (state) view.rightPart = content.parts[state.index].letter;
  }, [view, content, state?.index]);

  if (!state) return null;
  const select = (id: string) => { view.tab = id; setTab(id); };
  const tabs = sourceTabs(content);
  const tabLabel = tabs.find(entry => entry.id === tab)?.label ?? text.allSources;
  // Reading can change the current part while focus stays in a box. A click or renewed typing in that box
  // has to reclaim the part even when the browser sends no new focus event (DEC-59). Use click so a new
  // box receives focus before the navigation command flushes its selection.
  const engage = (event: Event) => {
    const target = event.target as Element | null;
    if (!target?.closest('.ResponseEditor')) return;
    scrolling.current = false;
    const letter = target.closest('[data-part-section]')?.getAttribute('data-part-section');
    goTo(content.parts.findIndex(part => part.letter === letter));
  };
  const current = { 'data-current': content.parts[state.index]?.letter };
  return <div class="Workspace" ref={root} {...current}>
    <SplitPanes id={SPLIT_ID} lineReader={lineReader} ratio={state.dividerRatio} onRatio={value => { dispatch({ type: 'setPref', key: 'dividerRatio', value }); }}
      {...panes(tab)} leftLabel={tabLabel} leftTabId={tabId(tab)} rightLabel={text.partsArea}
      leftHeader={<SourceTabs tabs={tabs} selected={tab} {...TAB_CONTROLS} onSelect={select} />}
      left={<SourcesColumn content={content} tab={tab} annotations={state.annotations} />}
      right={<div class="PartsColumn" {...READING.prompts} onFocusIn={engage} onClick={engage}
        onKeyDownCapture={engage} onBeforeInput={engage}>
        {lead}
        {content.parts.map(part => <PartSection key={part.letter} part={part} exam={content.exam} annotations={state.annotations}
          engine={engine} positions={view.positions} flush={flush} saveStatus={saveStatus} />)}
      </div>} />
  </div>;
}
