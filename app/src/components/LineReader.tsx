import type { RefObject } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { isKey } from './focus';
import { ARROW_ROLES, centredTop, clampTop, pointerTop, stepBand, type ReaderMetrics } from './line-reader';
import { revealShift } from './reveal';
import './LineReader.css';

/** A length token read from the page's style sheet, so the tokens stay the one source of the band and the step. */
function tokenPx(element: HTMLElement, name: '--line-reader-band' | '--line-reader-step', fallback: number): number {
  const value = Number.parseFloat(getComputedStyle(element).getPropertyValue(name));
  return Number.isFinite(value) && value > 0 ? value : fallback;
}

/**
 * Pointer moves that did not move the pointer. Engines send a pointer move when content scrolls or the layout changes
 * under a pointer at rest (WebKit does so after every scroll), so a pane scrolled by the keyboard, or a frame scrolled
 * to bring focus into view, would otherwise count as pointed at. One window listener, in the capture phase so it runs
 * before any pane's, records each move that repeats the last move's position.
 */
const stillMoves = new WeakSet<Event>();
let pointerWatched = false;
function watchPointer() {
  if (pointerWatched || typeof window === 'undefined') return;
  pointerWatched = true;
  let last: { x: number; y: number } | null = null;
  window.addEventListener('pointermove', event => {
    if (last && last.x === event.clientX && last.y === event.clientY) stillMoves.add(event);
    last = { x: event.clientX, y: event.clientY };
  }, true);
}

/** A response, including its toolbar and picker, never takes the band or moves it (UI-FRQ-15, DEC-53). */
export const outsideReading = (event: Event) => !!(event.target as Element | null)?.closest('[data-reader-exclude]');

/**
 * Whether a pointer move is the student pointing at reading text (DEC-53): a mouse or pen whose position changed. Touch is not
 * supported (ADR 0001 section 13), and a move sent for a pointer at rest is not pointing.
 */
export function pointed(event: PointerEvent): boolean {
  return event.pointerType !== 'touch' && !stillMoves.has(event) && !outsideReading(event);
}

/** Dialogs keep every key pressed in them: the band never moves for a key that a dialog, modal or not, receives. */
const DIALOG = 'dialog, [role="dialog"], [role="alertdialog"]';
const modalOpen = () => document.querySelector('[aria-modal="true"]') !== null;

/**
 * Whether a key press at `target` belongs to a widget that uses the arrow keys itself (DEC-53: fields, tabs, dividers
 * and other controls keep them): a typing field, an element with one of `ARROW_ROLES`, a dialog, or a nested box that
 * scrolls vertically, looked for from the target up to the pane.
 */
function usesArrows(target: EventTarget | null, pane: HTMLElement): boolean {
  for (let node = target instanceof Element ? target : null; node && node !== pane; node = node.parentElement) {
    const role = node.getAttribute('role');
    if (role && ARROW_ROLES.has(role)) return true;
    if (node.matches(DIALOG)) return true;
    if (!(node instanceof HTMLElement)) continue;
    if (node.isContentEditable || node.matches('input, textarea, select')) return true;
    if (node.scrollHeight > node.clientHeight && /^(auto|scroll)$/.test(getComputedStyle(node).overflowY)) return true;
  }
  return false;
}

/**
 * Brings the band into view in every box outside the pane that scrolls it, as `scrollIntoView` with `block: nearest`
 * would: below the 960 × 540 floor the whole frame scrolls (DEC-02, ADR 0001 section 13), and a band moved by the
 * keyboard must not leave the window. Boxes that only clip (`overflow: hidden`) are left alone.
 */
function revealBand(pane: HTMLElement, top: number, band: number) {
  let y = pane.getBoundingClientRect().top + top;
  for (let node = pane.parentElement; node; node = node.parentElement) {
    if (node.scrollHeight <= node.clientHeight || !/^(auto|scroll)$/.test(getComputedStyle(node).overflowY)) continue;
    const viewTop = node.getBoundingClientRect().top + node.clientTop;
    const shift = revealShift(y, band, viewTop, viewTop + node.clientHeight);
    if (!shift) continue;
    const before = node.scrollTop;
    node.scrollTop += shift;
    y -= node.scrollTop - before;
  }
}

/**
 * How a pane made active starts its band, a new object for each activation: on the pointer's client y, or, when an Up
 * or Down pressed with focus in the pane made it active, centred and then moved one step that way at once.
 */
export type ReaderStart = { readonly y: number } | { readonly step: -1 | 1 };

/**
 * The direction a key press moves the band of `pane`, or 0 when the band leaves it alone: Up or Down with no
 * modifier, not already handled, no modal dialog open, and not pressed in a field, tab, divider, dialog or other
 * control that uses the arrow keys (DEC-53). A pane that is not the active one asks this before taking the band back.
 */
export function readerDirection(event: KeyboardEvent, pane: HTMLElement): -1 | 0 | 1 {
  const direction = isKey(event, 'ArrowUp') ? -1 : isKey(event, 'ArrowDown') ? 1 : 0;
  if (!direction || event.defaultPrevented || event.isComposing || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return 0;
  return modalOpen() || outsideReading(event) || usesArrows(event.target, pane) ? 0 : direction;
}

export interface LineReaderOptions {
  /**
   * The identity of the pane's element. A pane whose scroll element is keyed by what it shows (the split layout's
   * panes) passes that key, so the reader moves to the new element; the band keeps its place there.
   */
  identity?: unknown;
  /**
   * Given when the pointer, or an Up or Down pressed in it, made this pane the active one: the band starts on the
   * pointer, or centred and moved one step, rather than centred. Only a new object counts; one seen before (for
   * instance while the reader was off) leaves the band centred.
   */
  start?: ReaderStart | null;
}

/**
 * The line reader over one reading pane (DEC-53, UI-LNR-04). `pane` is the element that scrolls the reading text and
 * takes focus: the frame's content band for the single column, and each scrolling pane of the split layout (#79) or
 * of Section II's sources and prompts (B3.x). While `on`, the band starts centred, follows a mouse or pen over the
 * pane, and moves 22 px per Up or Down pressed with focus in the pane, scrolling the pane at its edges; keys that a
 * field, tab, divider, dialog or other arrow-key control uses are left to it, and nothing moves while a modal dialog
 * is open. Returns the band's top in px from the pane's top edge, or null while off; draw it with `LineReaderMask` in
 * a box laid exactly over the pane. A screen with more than one pane passes `on` only for the active one, so one mask
 * is drawn at a time.
 *
 * Nothing here is stored: the switch lives in the attempt's preferences, and the band's place is a property of the
 * window that a reload starts again at the centre.
 */
export function useLineReader(pane: RefObject<HTMLElement | null>, on: boolean, { identity, start = null }: LineReaderOptions = {}): number | null {
  const [top, setTop] = useState<number | null>(null);
  const current = useRef<number | null>(null);
  const seen = useRef<ReaderStart | null>(null);
  useLayoutEffect(() => {
    watchPointer();
    const element = pane.current;
    const move = (next: number | null) => {
      if (next === current.current) return;
      current.current = next;
      setTop(next);
    };
    const fresh = start !== null && start !== seen.current;
    seen.current = start;
    if (!on || !element) { move(null); return undefined; }
    const metrics = (): ReaderMetrics => ({ paneHeight: element.getBoundingClientRect().height, band: tokenPx(element, '--line-reader-band', 66) });
    const stepFrom = (top: number, direction: -1 | 1) => {
      const size = metrics();
      const step = stepBand(top, direction, tokenPx(element, '--line-reader-step', 22), size,
        { scrollTop: element.scrollTop, scrollMax: element.scrollHeight - element.clientHeight });
      if (step.scrollBy) element.scrollTop += step.scrollBy;
      move(step.top);
      revealBand(element, step.top, size.band);
    };
    const size = metrics();
    if (fresh && 'step' in start) stepFrom(centredTop(size), start.step);
    else if (fresh && 'y' in start) move(pointerTop(start.y - element.getBoundingClientRect().top, size));
    else move(current.current !== null ? clampTop(current.current, size) : centredTop(size));

    const onPointerMove = (event: PointerEvent) => {
      if (!pointed(event)) return;
      move(pointerTop(event.clientY - element.getBoundingClientRect().top, metrics()));
    };
    const onKeyDown = (event: KeyboardEvent) => {
      const direction = readerDirection(event, element);
      if (!direction) return;
      event.preventDefault();
      stepFrom(current.current ?? centredTop(metrics()), direction);
    };
    const resize = new ResizeObserver(() => { if (current.current !== null) move(clampTop(current.current, metrics())); });
    element.addEventListener('pointermove', onPointerMove);
    element.addEventListener('keydown', onKeyDown);
    resize.observe(element);
    return () => {
      element.removeEventListener('pointermove', onPointerMove);
      element.removeEventListener('keydown', onKeyDown);
      resize.disconnect();
    };
  }, [on, pane, identity, start]);
  return on ? top : null;
}

/**
 * The mask (DEC-53, UI-LNR-03): 30% black over the whole box it is placed in, except a clear band 66 px tall whose
 * top is `top` px down. It fills its positioned container, takes no pointer events, so clicks, selection and hover
 * reach the text under it, and is hidden from assistive technology. The container decides what it covers: a reading
 * pane, never the header, the footer, a pane's fixed header, the split divider or a panel (DEC-53: below panels).
 */
export function LineReaderMask({ top }: { top: number }) {
  return <div class="LineReader" aria-hidden="true" style={{ '--reader-top': `${top}px` }}>
    <div class="LineReader__dim" />
    <div class="LineReader__band" />
    <div class="LineReader__dim" />
  </div>;
}
