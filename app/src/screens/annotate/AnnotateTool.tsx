import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { ANNOTATION_LIMIT, captureSelection, type AnnotationStore } from '../../annotations';
import { ANNOTATIONS_ATTRIBUTE, MARK_ATTRIBUTE, START_ATTRIBUTE } from '../../render';
import { useDispatch, useEngineState, type AnnotationView } from '../../shell/hooks';
import { t, text } from '../../text/catalogue';
import { AnnotateHint, AnnotationSheet } from './AnnotationSheet';
import { deleteDraft, draftView, openSaved, openSelection, saveDraft, type Draft } from './model';

/** DEC-47: how long the selection hint stays, unless a new selection clears it first. */
export const HINT_MS = 4000;
const EMPTY: AnnotationStore = Object.freeze({});

export interface AnnotateTool {
  /** A sheet is open: Annotate reads mid-grey with no underline (UI-ANN-18) and the footer is covered. */
  open: boolean;
  /** The header tool (UI-ANN-01, DEC-47): opens the sheet for the selection, or closes an open one (DEC-14). */
  activate: () => void;
  /** Discards an open draft (DEC-52): for another panel opening over it (DEC-14). */
  close: () => void;
  /** Provide this to the reading views through `AnnotationViewContext`. */
  view: AnnotationView;
  /** The sheet and the hint, for the frame's overlay slot. */
  overlay: ComponentChildren;
}

const isActivateKey = (event: KeyboardEvent) =>
  event.key === 'Enter' || event.key === ' ' || event.code === 'Enter' || event.code === 'NumpadEnter' || event.code === 'Space';

/** The nearest ancestor that scrolls vertically: a pane of the split layout or the frame's content band. */
function scrollParent(element: Element): HTMLElement | null {
  for (let node = element.parentElement; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if ((overflowY === 'auto' || overflowY === 'scroll') && node.scrollHeight > node.clientHeight) return node;
  }
  return null;
}

/** Scrolls the passage's first mark into view above the sheet, without moving its top out of its scroll region. */
function revealAbove(mark: Element, sheet: Element) {
  const scroller = scrollParent(mark);
  if (!scroller) return;
  const box = mark.getBoundingClientRect();
  const limit = Math.min(sheet.getBoundingClientRect().top, scroller.getBoundingClientRect().bottom) - 16;
  if (box.bottom <= limit) return;
  scroller.scrollTop += Math.max(0, Math.min(box.bottom - limit, box.top - scroller.getBoundingClientRect().top - 16));
}

/**
 * The annotate tool for one sitting (#85). It reads and writes the attempt's annotations through the engine and is
 * not tied to a section: Section I's question view and the Section II screen draw `view` and place `overlay`.
 *
 * - Annotate with usable selected text opens a provisional highlight and the sheet; a selection over a saved
 *   highlight opens the earliest one it touches instead (DEC-47, DEC-50). Without one it shows the hint (DEC-47).
 * - A click on a saved highlight, or Enter or Space on the mark where one starts, reopens it (DEC-50). Hover and focus
 *   alone do nothing (UI-ANN-16). Ending a drag that selects text on a highlight is not a click on it.
 * - Only Save writes to the engine. Cancel, CLOSE, Escape, Annotate again, another highlight and moving to another
 *   screen discard the draft: a new highlight disappears and a saved one keeps its saved settings (DEC-52, DEC-14).
 * - Focus moves into the sheet when it opens and back to what opened it when it closes.
 */
export function useAnnotateTool({ resetKey }: { resetKey: unknown }): AnnotateTool {
  const store = useEngineState(state => state.attempt?.annotations ?? EMPTY, Object.is);
  const dispatch = useDispatch();
  const [draft, setDraft] = useState<Draft | null>(null);
  const [hint, setHint] = useState<{ message: string } | null>(null);
  const sheet = useRef<HTMLElement>(null);
  const opener = useRef<{ element: HTMLElement | null; order: number; scope: Element } | null>(null);
  const restore = useRef<typeof opener.current>(null);
  const latest = useRef({ store, draft });
  latest.current = { store, draft };

  const begin = (next: Draft, from: Element | null) => {
    opener.current = { element: from instanceof HTMLElement && from !== from.ownerDocument.body ? from : null, order: next.order, scope: next.element };
    setHint(null);
    setDraft(next);
  };
  const finish = () => {
    restore.current = opener.current;
    opener.current = null;
    setDraft(null);
  };
  const activate = () => {
    if (latest.current.draft) { finish(); return; }
    const result = openSelection(latest.current.store, captureSelection(document.getSelection()));
    if ('refused' in result) {
      setHint({ message: result.refused === 'limit' ? t('annotateLimit', { limit: ANNOTATION_LIMIT }) : text.annotateNeedsSelection });
      return;
    }
    // The provisional highlight replaces the browser's selection colour (DEC-48).
    document.getSelection()?.removeAllRanges();
    begin(result.draft, document.activeElement);
  };
  const reopen = (element: Element, order: number, from: Element) => {
    if (latest.current.draft?.order === order) return;
    const next = openSaved(latest.current.store, element, order);
    if (next) begin(next, from);
  };

  // Saved highlights: click, Enter and Space (DEC-50). Capture runs first, so a click on a highlight inside an answer
  // choice opens the highlight and does not also choose the answer.
  useEffect(() => {
    const onClick = (event: MouseEvent) => {
      const mark = (event.target as Element | null)?.closest?.(`mark[${MARK_ATTRIBUTE}]`);
      const element = mark?.closest(`[${ANNOTATIONS_ATTRIBUTE}]`);
      if (!mark || !element) return;
      if (document.getSelection()?.isCollapsed === false) return;
      event.preventDefault();
      event.stopPropagation();
      reopen(element, Number(mark.getAttribute(MARK_ATTRIBUTE)!.split(' ')[0]), mark);
    };
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as Element | null;
      const order = Number(target?.getAttribute?.(START_ATTRIBUTE));
      const element = order ? target!.closest(`[${ANNOTATIONS_ATTRIBUTE}]`) : null;
      if (!element || !isActivateKey(event) || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) reopen(element, order, target!);
    };
    document.addEventListener('click', onClick, true);
    document.addEventListener('keydown', onKeyDown, true);
    return () => {
      document.removeEventListener('click', onClick, true);
      document.removeEventListener('keydown', onKeyDown, true);
    };
  }, []);

  // Escape outside the sheet discards too; inside it the sheet handles it first (DEC-52).
  const isOpen = draft !== null;
  useEffect(() => {
    if (!isOpen) return undefined;
    const onKeyDown = (event: KeyboardEvent) => {
      if (!event.defaultPrevented && (event.key === 'Escape' || event.code === 'Escape')) { event.preventDefault(); finish(); }
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [isOpen]);

  // DEC-47: the hint lasts four seconds or until the next selection.
  useEffect(() => {
    if (!hint) return undefined;
    const timer = setTimeout(() => setHint(null), HINT_MS);
    const onSelection = () => { if (document.getSelection()?.isCollapsed === false) setHint(null); };
    document.addEventListener('selectionchange', onSelection);
    return () => { clearTimeout(timer); document.removeEventListener('selectionchange', onSelection); };
  }, [hint]);

  // A different screen or question discards the draft without moving focus.
  const firstKey = useRef(resetKey);
  useEffect(() => {
    if (Object.is(firstKey.current, resetKey)) return;
    firstKey.current = resetKey;
    opener.current = null;
    setDraft(null);
    setHint(null);
  }, [resetKey]);

  // After the sheet opens: bring the passage above it. After it closes: focus what opened it, or the mark where the
  // record starts if that element was redrawn.
  const order = draft?.order;
  useLayoutEffect(() => {
    if (draft && sheet.current) {
      const mark = draft.element.querySelector(`[${MARK_ATTRIBUTE}~="${draft.order}"]`);
      if (mark) revealAbove(mark, sheet.current);
      return;
    }
    const back = restore.current;
    restore.current = null;
    if (!back) return;
    const target = back.element?.isConnected ? back.element
      : back.element?.hasAttribute(START_ATTRIBUTE) && back.scope.isConnected
        ? back.scope.querySelector<HTMLElement>(`[${START_ATTRIBUTE}="${back.order}"]`) : null;
    target?.focus();
  }, [order]);

  const view = useMemo(() => draftView(store, draft), [store, draft]);
  const update = (change: Partial<Pick<Draft, 'style' | 'note'>>) => setDraft(current => current && { ...current, ...change });
  const commit = (command: ReturnType<typeof saveDraft>) => {
    if (command) dispatch(command);
    finish();
  };
  const overlay = <>
    {draft ? <AnnotationSheet key={draft.order} sheetRef={sheet} mode={draft.mode} quote={draft.quote} style={draft.style} note={draft.note}
      onStyle={style => update({ style })} onNote={note => update({ note })}
      onSave={() => commit(saveDraft(latest.current.store, latest.current.draft!))}
      onCancel={finish}
      onDelete={() => commit(deleteDraft(latest.current.store, latest.current.draft!))} /> : null}
    <AnnotateHint message={hint?.message ?? null} />
  </>;
  return { open: isOpen, activate, close: finish, view, overlay };
}
