import type { ComponentChildren } from 'preact';
import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import {
  ANNOTATION_LIMIT, blockTargets, captureSelection, watchSelectingPress, type AnnotationCommand, type AnnotationStore,
  type AnnotationTarget, type BlockTarget,
} from '../../annotations';
import { Menu, type MenuItem } from '../../components';
import { ANNOTATIONS_ATTRIBUTE, CONTROLS_ATTRIBUTE, MARK_ATTRIBUTE, START_ATTRIBUTE } from '../../render';
import type { AnnotationView } from '../../shell/hooks';
import { t, text } from '../../text/catalogue';
import { AnnotateHint, AnnotationSheet } from './AnnotationSheet';
import { deleteDraft, draftView, openSaved, openSelection, quoteOf, saveDraft, type Draft } from './model';

/** DEC-47: how long the selection hint stays, unless a new selection clears it first. */
export const HINT_MS = 4000;
/** The longest quotation a whole-block offer shows, in characters, before it is cut with an ellipsis (#452). */
const OFFER_QUOTE = 60;

/**
 * The offer of whole blocks (#452, ADR 0007): with nothing selected, Annotate lists the annotatable blocks drawn in
 * `region`, and choosing one opens a highlight over all of its text. `label` names a block in the list.
 */
export interface WholeBlocks {
  region: () => Element | null;
  label: (target: AnnotationTarget, quote: string) => string;
}

export interface AnnotateToolOptions {
  /** A different screen or question discards the draft. */
  resetKey: unknown;
  /** The attempt's highlights, as the store of DEC-51 keys them. */
  store: AnnotationStore;
  /** The window may not change them: a superseded window, or a prompt shown to read. Nothing opens. */
  readOnly: boolean;
  /**
   * Apply Save or Delete. The legacy engine applies a command at once and the sheet closes. A plan sitting answers with
   * a promise (#452): until it settles the draft stays painted and Save shows it is pending, and `false` keeps the sheet
   * open with a Retry.
   */
  write: (command: AnnotationCommand) => unknown;
  /** Offer whole blocks when nothing is selected (#452). Without it Annotate shows the selection hint (DEC-47). */
  wholeBlocks?: WholeBlocks;
  /** Say so when Annotate is used read-only, rather than doing nothing (a plan's prompt shown to read, #452). */
  readOnlyHint?: string;
}

export interface AnnotateTool {
  /** A sheet is open: Annotate reads mid-grey with no underline (UI-ANN-18) and the footer is covered. */
  open: boolean;
  /** The whole-block offer is open (#452). */
  offering: boolean;
  /** The header tool (UI-ANN-01, DEC-47). Returns true if it opened a sheet, so the shell can close other panels. */
  activate: () => boolean;
  /** Discards an open draft (DEC-52): for another panel opening over it (DEC-14). */
  close: () => void;
  /** Provide this to the reading views through `AnnotationViewContext`. */
  view: AnnotationView;
  /** The sheet and the hint, for the frame's overlay slot. */
  overlay: ComponentChildren;
  /** The whole-block offer while it is open (#452), for the frame to drop from the Annotate control. */
  menu: ComponentChildren;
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

const isThenable = (value: unknown): value is PromiseLike<unknown> =>
  !!value && typeof (value as { then?: unknown }).then === 'function';

/** A quotation short enough for one row of the offer, cut at a whole character. */
function shorten(quote: string): string {
  const characters = Array.from(quote);
  return characters.length <= OFFER_QUOTE ? quote : t('annotateBlockQuote', { quote: characters.slice(0, OFFER_QUOTE - 1).join('').trimEnd() });
}

/**
 * Whether a block shows any part of itself inside the region's box and the window. The frame keeps a floor size, so
 * in a narrow or zoomed window the region can reach past the window's edges.
 */
function inView(block: Element, region: Element): boolean {
  const box = block.getBoundingClientRect();
  const view = region.getBoundingClientRect();
  const { clientWidth, clientHeight } = block.ownerDocument.documentElement;
  const top = Math.max(view.top, 0), left = Math.max(view.left, 0);
  const bottom = clientHeight ? Math.min(view.bottom, clientHeight) : view.bottom;
  const right = clientWidth ? Math.min(view.right, clientWidth) : view.right;
  return box.width > 0 && box.height > 0 && box.bottom > top && box.top < bottom && box.right > left && box.left < right;
}

/**
 * The annotate tool for one sitting (#85). It reads the attempt's annotations from `store` and writes through `write`,
 * and is not tied to a section: Section I's question view and the Section II screen draw `view` and place `overlay`.
 * The legacy sitting passes its engine's; a plan sitting passes its session's (#452, ADR 0007).
 *
 * - Annotate with usable selected text opens a provisional highlight and the sheet; a selection over a saved
 *   highlight opens the earliest one it touches instead (DEC-47, DEC-50). Without one it shows the hint (DEC-47).
 * - A click on a saved highlight, or Enter or Space on its keyboard stop, reopens it (DEC-50). Hover and focus
 *   alone do nothing (UI-ANN-16). Ending a drag that selects text on a highlight is not a click on it.
 * - Only Save writes to the engine. Cancel, CLOSE, Escape, Annotate again, another highlight and moving to another
 *   screen discard the draft: a new highlight disappears and a saved one keeps its saved settings (DEC-52, DEC-14).
 * - Focus moves into the sheet when it opens and back to what opened it when it closes.
 */
export function useAnnotateTool({ resetKey, store, readOnly, write, wholeBlocks, readOnlyHint }: AnnotateToolOptions): AnnotateTool {
  const [draft, setDraft] = useState<Draft | null>(null);
  const [hint, setHint] = useState<{ message: string } | null>(null);
  // An outstanding or refused write of the open draft (#452): what it was, so Retry can send it again.
  const [status, setStatus] = useState<{ kind: 'saving' | 'refused'; operation: 'save' | 'delete' } | null>(null);
  const [offer, setOffer] = useState<{ targets: BlockTarget[]; labels: string[]; from: HTMLElement | null } | null>(null);
  const sheet = useRef<HTMLElement>(null);
  const opener = useRef<{ element: HTMLElement | null; order: number; scope: Element } | null>(null);
  const restore = useRef<typeof opener.current>(null);
  // Bumped whenever a draft opens or closes, so a write that settles later knows whether its draft is still open.
  const generation = useRef(0);
  // Writes not yet settled. Nothing new opens meanwhile, so every draft is read from a store that holds them (#452).
  const inflight = useRef(0);
  const latest = useRef({ store, draft, readOnly, write, offer });
  latest.current = { store, draft, readOnly, write, offer };

  const begin = (next: Draft, from: HTMLElement | null) => {
    generation.current++;
    opener.current = { element: from, order: next.order, scope: next.element };
    setHint(null);
    setOffer(null);
    setStatus(null);
    setDraft(next);
  };
  const finish = () => {
    generation.current++;
    restore.current = opener.current;
    opener.current = null;
    setStatus(null);
    setDraft(null);
  };
  // A replacement panel takes focus itself. Leave no queued focus return, draft or offer behind.
  const close = useCallback(() => {
    generation.current++;
    restore.current = null;
    opener.current = null;
    setStatus(null);
    setDraft(null);
    setOffer(null);
    setHint(null);
  }, []);
  /** Open a draft for a target: a new highlight, or the earliest saved one it touches (DEC-47, DEC-50). */
  const open = (target: AnnotationTarget | null, from: Element | null): boolean => {
    const result = openSelection(latest.current.store, target);
    if ('refused' in result) {
      setHint({ message: result.refused === 'limit' ? t('annotateLimit', { limit: ANNOTATION_LIMIT }) : text.annotateNeedsSelection });
      return false;
    }
    // The provisional highlight replaces the browser's selection colour (DEC-48).
    document.getSelection()?.removeAllRanges();
    begin(result.draft, from instanceof HTMLElement && from !== document.body ? from : result.draft.element.closest<HTMLElement>('[tabindex]'));
    return true;
  };
  /** The whole blocks drawn in the offer's region, or null when there is no offer or nothing to offer. */
  const offered = () => {
    const region = wholeBlocks?.region();
    if (!wholeBlocks || !region) return null;
    const targets = [...region.querySelectorAll(`[${ANNOTATIONS_ATTRIBUTE}]`)].flatMap(blockTargets).filter(target => inView(target.block, region));
    return targets.length ? { targets, labels: targets.map(target => wholeBlocks.label(target, shorten(quoteOf(target.element, target.anchor)))) } : null;
  };
  const activate = () => {
    if (inflight.current) return false;
    if (latest.current.readOnly) {
      if (readOnlyHint) setHint({ message: readOnlyHint });
      return false;
    }
    if (latest.current.draft) { finish(); return false; }
    if (latest.current.offer) { dismissOffer(); return false; }
    const selection = document.getSelection();
    const active = document.activeElement;
    // Nothing selected: with an offer of whole blocks, list the ones in view (#452).
    if (wholeBlocks && (!selection || selection.rangeCount === 0 || selection.isCollapsed)) {
      const blocks = offered();
      if (blocks) {
        setHint(null);
        setOffer({ ...blocks, from: active instanceof HTMLElement && active !== document.body ? active : null });
        return true;
      }
    }
    return open(captureSelection(selection), active);
  };
  /** Close the offer and give focus back to what opened it. */
  const dismissOffer = () => {
    const from = latest.current.offer?.from;
    setOffer(null);
    from?.focus();
  };
  const reopen = (element: Element, order: number) => {
    if (latest.current.readOnly || inflight.current || latest.current.draft?.order === order) return;
    const next = openSaved(latest.current.store, element, order);
    // Even a click on a later fragment should return to this record's keyboard stop.
    if (next) begin(next, null);
  };

  // Saved highlights: click, Enter and Space (DEC-50). Capture runs first, so a click on a highlight inside an answer
  // choice opens the highlight and does not also choose the answer.
  useEffect(() => {
    // A click that ends a drag selecting text over a highlight is a selection, not a click on it. A click that does not
    // move, inside text already selected, is a click, by the choice gesture rule (#452): it opens the highlight, and
    // inside a choice it never chooses.
    const presses = watchSelectingPress(document, `mark[${MARK_ATTRIBUTE}]`);
    const onClick = (event: MouseEvent) => {
      const target = (event.target as Element | null)?.closest?.(`mark[${MARK_ATTRIBUTE}], [${START_ATTRIBUTE}]`);
      if (!target) return;
      const painted = target.getAttribute(MARK_ATTRIBUTE);
      if (painted && presses.selecting(event)) return;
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
      presses.detach();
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

  // A press outside the offer closes it, as one outside the More menu does.
  useEffect(() => {
    if (!offer) return undefined;
    const outside = (event: PointerEvent) => {
      const target = event.target as Element | null;
      if (!target?.closest?.('.AnnotateBlocks, .ExamFrame__tool--annotate')) setOffer(null);
    };
    document.addEventListener('pointerdown', outside, true);
    return () => document.removeEventListener('pointerdown', outside, true);
  }, [offer]);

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
  /**
   * Send Save or Delete for the open draft. A write applied at once closes the sheet. One that answers later keeps the
   * draft painted and Save pending until it settles: accepted, the sheet closes; refused, it stays open and says so,
   * with Retry (#452). A draft closed meanwhile (Cancel, another question, a takeover) takes no notice of the answer.
   */
  const commit = (operation: 'save' | 'delete') => {
    const { draft: current, store: now } = latest.current;
    if (!current) return;
    const command = operation === 'save' ? saveDraft(now, current) : deleteDraft(now, current);
    if (!command) { finish(); return; }
    const result = latest.current.write(command);
    if (!isThenable(result)) { finish(); return; }
    const mine = generation.current;
    inflight.current++;
    setStatus({ kind: 'saving', operation });
    const settle = (accepted: boolean) => {
      inflight.current--;
      if (generation.current !== mine) return;
      if (accepted) finish();
      else setStatus({ kind: 'refused', operation });
    };
    result.then(accepted => settle(accepted !== false), () => settle(false));
  };
  const overlay = <>
    {draft ? <AnnotationSheet key={draft.order} sheetRef={sheet} mode={draft.mode} quote={draft.quote} style={draft.style} note={draft.note}
      status={status?.kind} onRetry={status?.kind === 'refused' ? () => commit(status.operation) : undefined}
      onStyle={style => update({ style })} onNote={note => update({ note })}
      onSave={() => commit('save')}
      onCancel={finish}
      onDelete={() => commit('delete')} /> : null}
    <AnnotateHint message={hint?.message ?? null} />
  </>;
  const items: MenuItem[] = offer ? offer.targets.map((target, index) => ({
    id: `${target.anchor.scope} ${target.anchor.startBlock}`, icon: 'pencil', label: offer.labels[index],
    onSelect: () => { open(target, offer.from); },
  })) : [];
  const menu = offer ? <div class="AnnotateBlocks">
    <Menu items={items} label={text.annotateBlocks} autoFocus onDismiss={dismissOffer} />
  </div> : null;
  return { open: isOpen, offering: offer !== null, activate, close, view, overlay, menu };
}
