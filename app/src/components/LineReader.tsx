import type { RefObject } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { isKey } from './focus';
import { ARROW_ROLES, centredTop, clampTop, pointerTop, stepBand, type ReaderMetrics } from './line-reader';
import './LineReader.css';

/** A length token read from the page's style sheet, so the tokens stay the one source of the band and the step. */
function tokenPx(element: HTMLElement, name: '--line-reader-band' | '--line-reader-step', fallback: number): number {
  const value = Number.parseFloat(getComputedStyle(element).getPropertyValue(name));
  return Number.isFinite(value) && value > 0 ? value : fallback;
}

/**
 * Whether a key press at `target` belongs to a widget that uses the arrow keys itself (DEC-53: fields, tabs, dividers
 * and other controls keep them): a typing field, an element with one of `ARROW_ROLES`, or a nested box that scrolls
 * vertically, looked for from the target up to the pane.
 */
function usesArrows(target: EventTarget | null, pane: HTMLElement): boolean {
  for (let node = target instanceof Element ? target : null; node && node !== pane; node = node.parentElement) {
    const role = node.getAttribute('role');
    if (role && ARROW_ROLES.has(role)) return true;
    if (!(node instanceof HTMLElement)) continue;
    if (node.isContentEditable || node.matches('input, textarea, select')) return true;
    if (node.scrollHeight > node.clientHeight && /^(auto|scroll)$/.test(getComputedStyle(node).overflowY)) return true;
  }
  return false;
}

/**
 * The line reader over one reading pane (DEC-53, UI-LNR-04). `pane` is the element that scrolls the reading text and
 * takes focus: the frame's content band for the single column, and each scrolling pane of the split layout (B1.4) or
 * of Section II's sources and prompts (B3.x). While `on`, the band starts centred, follows a mouse or pen over the
 * pane, and moves 22 px per Up or Down pressed with focus in the pane, scrolling the pane at its edges; keys that a
 * field, tab, divider or other arrow-key control uses are left to it. Returns the band's top in px from the pane's
 * top edge, or null while off; draw it with `LineReaderMask` in a box laid exactly over the pane. A screen with more
 * than one pane passes `on` only for the active one, so one mask is drawn at a time.
 *
 * The pane must be the same element for as long as the reader is on. Nothing here is stored: the switch lives in the
 * attempt's preferences, and the band's place is a property of the window that a reload starts again at the centre.
 */
export function useLineReader(pane: RefObject<HTMLElement | null>, on: boolean): number | null {
  const [top, setTop] = useState<number | null>(null);
  const current = useRef<number | null>(null);
  useLayoutEffect(() => {
    const element = pane.current;
    const move = (next: number | null) => {
      if (next === current.current) return;
      current.current = next;
      setTop(next);
    };
    if (!on || !element) { move(null); return undefined; }
    const metrics = (): ReaderMetrics => ({ paneHeight: element.getBoundingClientRect().height, band: tokenPx(element, '--line-reader-band', 66) });
    move(centredTop(metrics()));

    const onPointerMove = (event: PointerEvent) => {
      if (event.pointerType === 'touch') return; // touch layouts are not supported (ADR 0001 section 13)
      move(pointerTop(event.clientY - element.getBoundingClientRect().top, metrics()));
    };
    const onKeyDown = (event: KeyboardEvent) => {
      const direction = isKey(event, 'ArrowUp') ? -1 : isKey(event, 'ArrowDown') ? 1 : 0;
      if (!direction || event.defaultPrevented || event.isComposing || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
      if (usesArrows(event.target, element)) return;
      event.preventDefault();
      const size = metrics();
      const step = stepBand(current.current ?? centredTop(size), direction, tokenPx(element, '--line-reader-step', 22), size,
        { scrollTop: element.scrollTop, scrollMax: element.scrollHeight - element.clientHeight });
      if (step.scrollBy) element.scrollTop += step.scrollBy;
      move(step.top);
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
  }, [on, pane]);
  return on ? top : null;
}

/**
 * The mask (DEC-53, UI-LNR-03): 30% black over the whole box it is placed in, except a clear band 66 px tall whose
 * top is `top` px down. It fills its positioned container, takes no pointer events, so clicks, selection and hover
 * reach the text under it, and is hidden from assistive technology. The container decides what it covers: a reading
 * pane, never the header, the footer or a panel (DEC-53: below panels).
 */
export function LineReaderMask({ top }: { top: number }) {
  return <div class="LineReader" aria-hidden="true" style={{ '--reader-top': `${top}px` }}>
    <div class="LineReader__dim" />
    <div class="LineReader__band" />
    <div class="LineReader__dim" />
  </div>;
}
