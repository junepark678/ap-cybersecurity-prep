import type { RefObject } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { revealShift } from '../../../components';
import type { SetController, SetView } from '../../../trainer/set';

export function useSetView(sets: SetController): SetView {
  const [view, setView] = useState(sets.view);
  useLayoutEffect(() => {
    const read = () => setView(sets.view());
    read();
    return sets.subscribe(read);
  }, [sets]);
  return view;
}

/** True once `active` has lasted a while: what usually takes a few milliseconds shows no sign of waiting. */
export function useLate(active: boolean, after = 400): boolean {
  const [late, setLate] = useState(false);
  useEffect(() => {
    if (!active) return undefined;
    const timer = setTimeout(() => setLate(true), after);
    return () => { clearTimeout(timer); setLate(false); };
  }, [active, after]);
  return active && late;
}

/** A second tap or key press so soon after the page changed was meant for the page before. */
const SETTLE_MS = 350;
/** Says whether `page` became what it is only a moment ago. */
export function useEarly(page: unknown): () => boolean {
  const changed = useRef(0);
  useLayoutEffect(() => { changed.current = performance.now(); }, [page]);
  return () => performance.now() - changed.current < SETTLE_MS;
}

/** The set's clock runs only while the set is on screen and `runs` is true. With null, someone else keeps it. */
export function useSetClock(sets: SetController, runs: boolean | null = true): void {
  useEffect(() => {
    if (runs === null) return undefined;
    const read = () => { void sets.setHidden(document.hidden || !runs); };
    read();
    document.addEventListener('visibilitychange', read);
    return () => {
      document.removeEventListener('visibilitychange', read);
      void sets.setHidden(true);
    };
  }, [sets, runs]);
}

const pageOf = (inside: Element | null | undefined): HTMLElement | null => inside?.closest<HTMLElement>('.TrainerPage') ?? null;

/**
 * Keeps the page in the part of the window that an on-screen keyboard leaves free, and the field in view. Some hosts
 * shrink the window for the keyboard. Others only lay it over the page, and then the button would be under it.
 */
export function useKeyboardRoom(inside: RefObject<HTMLElement | null>): void {
  useLayoutEffect(() => {
    const seen = window.visualViewport;
    if (!seen) return undefined;
    const fit = (event?: Event) => {
      const page = pageOf(inside.current);
      if (!page) return;
      const covered = window.innerHeight - seen.height;
      // Zooming in with two fingers also makes the visible part smaller.
      const open = seen.scale <= 1.01 && covered > 80;
      page.style.setProperty('--room-above', open ? `${seen.offsetTop}px` : '0px');
      page.style.setProperty('--room-below', open ? `${Math.max(0, covered - seen.offsetTop)}px` : '0px');
      const field = document.activeElement;
      if (event?.type === 'resize' && seen.scale <= 1.01 && field instanceof HTMLInputElement && page.contains(field)) revealEntry(field, false);
    };
    fit();
    seen.addEventListener('resize', fit);
    seen.addEventListener('scroll', fit);
    return () => { seen.removeEventListener('resize', fit); seen.removeEventListener('scroll', fit); };
  }, [inside]);
}

/** Beside the question a long passage scrolls by itself, so the keyboard has to reach it. */
export function useScrollStop(box: RefObject<HTMLElement | null>, content: unknown): void {
  useLayoutEffect(() => {
    const element = box.current;
    if (!element) return undefined;
    const read = () => {
      if (element.scrollHeight > element.clientHeight + 1) element.tabIndex = 0;
      else element.removeAttribute('tabindex');
    };
    const sizes = new ResizeObserver(read);
    sizes.observe(element);
    if (element.firstElementChild) sizes.observe(element.firstElementChild);
    read();
    return () => sizes.disconnect();
  }, [box, content]);
}

const MARGIN = 16;

/** Scrolls the page by the least that shows everything from the first of `starts` to the end of `last`, or from the next one where that is too tall. */
export function reveal(starts: readonly Element[], last: Element, smooth = true): void {
  const page = pageOf(last);
  if (!page) return;
  const action = page.querySelector('.TrainerPage__action');
  const view = page.getBoundingClientRect();
  const header = page.querySelector('.TrainerPage__header');
  // The buttons stay at the bottom, over what scrolls by, and on some pages the heading at the top.
  const [roof, floor] = [header, action].map(bar => bar && getComputedStyle(bar).position === 'sticky' ? bar.getBoundingClientRect().height : 0);
  const end = last.getBoundingClientRect().bottom + MARGIN;
  const room = view.height - roof - floor;
  const tops = [...starts, last].map(element => element.getBoundingClientRect().top - MARGIN);
  const top = tops.find(start => end - start <= room) ?? tops[tops.length - 1];
  const shift = revealShift(top, end - top, view.top + roof, view.top + roof + room);
  if (!shift) return;
  const still = !smooth || matchMedia('(prefers-reduced-motion: reduce)').matches;
  page.scrollBy({ top: shift, behavior: still ? 'instant' : 'smooth' });
}

/** Shows the field down to what is said about it: the correction, or else the line on what can be typed. */
export function revealEntry(field: HTMLElement, smooth = true): void {
  const form = field.closest('form');
  const words = form?.querySelector('.TrainerSet__problem:not(:empty)') ?? form?.querySelector('.TrainerEntry__help');
  reveal([form ?? field, field], words ?? field, smooth);
}

/**
 * Leaving while the last answer is not saved asks once. The answer being written just now is waited for. `leave` leaves
 * whatever is not saved.
 */
export function useLeaveGuard(saved: 'saving' | 'saved' | 'failed', intercept: (handler: () => boolean) => () => void, onLeave: () => void) {
  const [asking, setAsking] = useState(false);
  const wanted = useRef(false);
  const stop = useRef<(() => void) | undefined>(undefined);
  useLayoutEffect(() => {
    if (saved === 'saved') {
      setAsking(false);
      if (wanted.current) onLeave();
      return undefined;
    }
    if (saved === 'failed' && wanted.current) setAsking(true);
    wanted.current = false;
    stop.current = intercept(() => {
      // Back closes the question it opened.
      if (saved === 'failed') setAsking(open => !open);
      else wanted.current = true;
      return true;
    });
    return stop.current;
  }, [saved]);
  return { asking, stay: () => setAsking(false), leave: () => { stop.current?.(); onLeave(); } };
}
