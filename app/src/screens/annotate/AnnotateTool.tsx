import type { ComponentChildren } from 'preact';
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { ANNOTATION_LIMIT, captureSelection, type AnnotationStore } from '../../annotations';
import { ANNOTATIONS_ATTRIBUTE, CONTROLS_ATTRIBUTE, MARK_ATTRIBUTE, START_ATTRIBUTE } from '../../render';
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
  /** The header tool (UI-ANN-01, DEC-47). Returns true if it opened a sheet, so the shell can close other panels. */
  activate: () => boolean;
  /** Discards an open draft (DEC-52): for another panel opening over it (DEC-14). */
  close: () => void;
  /** Provide this to the reading views through `AnnotationViewContext`. */
  view: AnnotationView;
  /** The sheet and the hint, for the frame's overlay slot. */
  overlay: ComponentChildren;
}

const isActivateKey = (event: KeyboardEvent) =>
  event.key === 'Enter' || event.key === ' ' || event.code === 'Enter' || event.code === 'NumpadEnter' || event.code === 'Space';

function scopeFor(control: Element, order: number) {
  if (control.closest('[inert]')) return null;
  // A choice button follows the entire group. Match the exact order token, including in overlapping marks.
  return control.closest(`[${ANNOTATIONS_ATTRIBUTE}]`) ??
    control.closest(`[${CONTROLS_ATTRIBUTE}]`)?.querySelector(`[${MARK_ATTRIBUTE}~="${order}"]`)?.closest(`[${ANNOTATIONS_ATTRIBUTE}]`);
}

function stopFor(scope: Element, order: number) {
  const root = scope.closest(`[${CONTROLS_ATTRIBUTE}]`) ?? scope;
  return root.querySelector<HTMLElement>(`[${START_ATTRIBUTE}="${order}"]`);
}

/** The nearest ancestor that scrolls vertically: a pane of the split layout or the frame's content band. */
function scrollParent(element: Element): HTMLElement | null {
  for (let node = element.parentElement; node; node = node.parentElement) {
    const { overflowY } = getComputedStyle(node);
    if ((overflowY === 'auto' || overflowY === 'scroll') && node.scrollHeight > node.clientHeight) return node;
  }
  return null;
}

/** Fit all the painted lines, including later runs and rows. For a passage taller than the pane show its start. */
function revealPassage({ element, order }: Draft) {
  const marks = element.querySelectorAll(`[${MARK_ATTRIBUTE}~="${order}"]`);
  if (!marks.length) return;
  const scroller = scrollParent(marks[0]);
  if (!scroller) return;
  const pane = scroller.getBoundingClientRect();
  let top = Infinity, bottom = -Infinity;
  for (const mark of marks) {
    const box = mark.getBoundingClientRect();
    top = Math.min(top, box.top);
    bottom = Math.max(bottom, box.bottom);
  }
  const spare = pane.height - (bottom - top);
  const margin = Math.max(0, Math.min(16, spare / 2));
  if (spare < 0 || top < pane.top + margin) scroller.scrollTop += top - pane.top - margin;
  else if (bottom > pane.bottom - margin) scroller.scrollTop += bottom - pane.bottom + margin;
}

/**
 * The annotate tool for one sitting (#85). It reads and writes the attempt's annotations through the engine and is
 * not tied to a section: Section I's question view and the Section II screen draw `view` and place `overlay`.
 *
 * - Annotate with usable selected text opens a provisional highlight and the sheet; a selection over a saved
 *   highlight opens the earliest one it touches instead (DEC-47, DEC-50). Without one it shows the hint (DEC-47).
 * - A click on a saved highlight, or Enter or Space on its keyboard stop, reopens it (DEC-50). Hover and focus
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
  const readOnly = useEngineState(state => state.readOnly);
  const latest = useRef({ store, draft, readOnly });
  latest.current = { store, draft, readOnly };

  const begin = (next: Draft, from: HTMLElement | null) => {
    opener.current = { element: from, order: next.order, scope: next.element };
    setHint(null);
    setDraft(next);
  };
  const finish = () => {
    restore.current = opener.current;
    opener.current = null;
    setDraft(null);
  };
  // A replacement panel takes focus itself. Leave no queued focus return or draft behind.
  const close = useCallback(() => {
    restore.current = null;
    opener.current = null;
    setDraft(null);
    setHint(null);
  }, []);
  const activate = () => {
    if (latest.current.readOnly) return false;
    if (latest.current.draft) { finish(); return false; }
    const result = openSelection(latest.current.store, captureSelection(document.getSelection()));
    if ('refused' in result) {
      setHint({ message: result.refused === 'limit' ? t('annotateLimit', { limit: ANNOTATION_LIMIT }) : text.annotateNeedsSelection });
      return false;
    }
    // The provisional highlight replaces the browser's selection colour (DEC-48).
    document.getSelection()?.removeAllRanges();
    const active = document.activeElement;
    begin(result.draft, active instanceof HTMLElement && active !== document.body ? active : result.draft.element.closest<HTMLElement>('[tabindex]'));
    return true;
  };
  const reopen = (element: Element, order: number) => {
    if (latest.current.readOnly || latest.current.draft?.order === order) return;
    const next = openSaved(latest.current.store, element, order);
    // Even a click on a later fragment should return to this record's keyboard stop.
    if (next) begin(next, null);
  };

  // Saved highlights: click, Enter and Space (DEC-50). Capture runs first, so a click on a highlight inside an answer
  // choice opens the highlight and does not also choose the answer.
  useEffect(() => {
    const onClick = (event: MouseEvent) => {
      const target = (event.target as Element | null)?.closest?.(`mark[${MARK_ATTRIBUTE}], [${START_ATTRIBUTE}]`);
      if (!target) return;
      const painted = target.getAttribute(MARK_ATTRIBUTE);
      if (painted && document.getSelection()?.isCollapsed === false) return;
      const order = Number(painted?.split(' ')[0] ?? target.getAttribute(START_ATTRIBUTE));
      const element = scopeFor(target, order);
      if (!element) return;
      event.preventDefault();
      event.stopPropagation();
      reopen(element, order);
    };
    const onKeyDown = (event: KeyboardEvent) => {
      const target = event.target as Element | null;
      const order = Number(target?.getAttribute?.(START_ATTRIBUTE));
      const element = order ? scopeFor(target!, order) : null;
      if (!element || !isActivateKey(event) || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      event.preventDefault();
      event.stopPropagation();
      if (!event.repeat) reopen(element, order);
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
    close();
  }, [resetKey, close]);

  // Resolve a saved highlight's stop after repainting. A deleted record falls back to its reading region or choice.
  const order = draft?.order;
  useLayoutEffect(() => {
    if (draft && sheet.current) {
      revealPassage(draft);
      return;
    }
    const back = restore.current;
    restore.current = null;
    if (!back?.scope.isConnected) return;
    const target = back.element?.isConnected ? back.element
      : stopFor(back.scope, back.order) ?? back.scope.closest<HTMLElement>('[tabindex]');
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
  return { open: isOpen, activate, close, view, overlay };
}
