// What the phone does to a question or a sheet once the exam's renderers have drawn it (#706). The renderers are the
// desktop's too, and stay as they are: this reads what they drew and marks it for `phone.css`. A table, a block of
// code or a log that is wider than the page says at which side it goes on, as a formula's box does, and a table
// whose words can go on in the next line of their cell does that before it scrolls.
import type { RefObject } from 'preact';
import { useLayoutEffect } from 'preact/hooks';

// Attribute names and values, held in constants: none of them is a word that is shown.
const OVERFLOW = 'data-overflow';
const START = 'start', END = 'end';
const WRAP = 'data-wrap', PROSE = 'data-prose';
/** The boxes of the renderers that scroll sideways and do not say so themselves. */
const WIDE = '.Blocks__scroll';
const TABLE = 'Table__scroll';

/**
 * Whether the text of a cell is words, two of them at least, which may go on in the next line. A number, a range, an
 * address, a date or a single word with its number stays in one line: broken, it reads as two values.
 */
export const isProse = (text: string): boolean => /\p{L}{2,}.*\s.*\p{L}{2,}/u.test(text);

/** The sides of a box at which more of its content waits, as `data-overflow` names them. */
export function hiddenSides({ scrollLeft, clientWidth, scrollWidth }: { scrollLeft: number; clientWidth: number; scrollWidth: number }): string {
  return [scrollLeft > 1 ? START : '', scrollLeft + clientWidth < scrollWidth - 1 ? END : ''].filter(Boolean).join(' ');
}

/**
 * Lets the words of a table that is wider than its box go on in the next line, where that makes the table fit. One
 * that still does not fit keeps its lines whole and scrolls: broken cells would make it taller and no easier to read.
 */
function fit(box: HTMLElement): void {
  box.removeAttribute(WRAP);
  if (box.scrollWidth <= box.clientWidth + 1) return;
  for (const cell of box.querySelectorAll('th, td')) cell.toggleAttribute(PROSE, isProse(cell.textContent ?? ''));
  box.setAttribute(WRAP, '');
  if (box.scrollWidth > box.clientWidth + 1) box.removeAttribute(WRAP);
}

/**
 * Keeps what is drawn under `root` finished while it is on the page: now, and after every change in it, before that
 * change is painted. The verdict brings an explanation, and a sheet opens its steps one by one.
 */
export function useFinish(root: RefObject<HTMLElement | null>): void {
  useLayoutEffect(() => {
    const page = root.current;
    if (!page) return undefined;
    const watched = new Map<Element, () => void>();
    const sizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(entries => {
      for (const { target } of entries) (watched.get(target) ?? watched.get(target.parentElement!))?.();
    });
    const pass = () => {
      for (const box of page.querySelectorAll<HTMLElement>(WIDE)) {
        if (watched.has(box)) continue;
        let width = -1;
        const mark = () => {
          // A table is fitted anew when its room changes: the phone was turned, or the text size is another.
          if (box.classList.contains(TABLE) && box.clientWidth !== width) { width = box.clientWidth; fit(box); }
          const sides = hiddenSides(box);
          if (sides) box.setAttribute(OVERFLOW, sides);
          else box.removeAttribute(OVERFLOW);
        };
        watched.set(box, mark);
        box.addEventListener('scroll', mark, { passive: true });
        // What it holds grows when a face arrives late: a table is the only child of its box.
        sizes?.observe(box);
        if (box.firstElementChild) sizes?.observe(box.firstElementChild);
        mark();
      }
      for (const [box, mark] of watched) if (!box.isConnected) { box.removeEventListener('scroll', mark); sizes?.unobserve(box); watched.delete(box); }
    };
    pass();
    const changes = new MutationObserver(pass);
    changes.observe(page, { childList: true, subtree: true });
    return () => {
      changes.disconnect();
      sizes?.disconnect();
      for (const [box, mark] of watched) box.removeEventListener('scroll', mark);
    };
  }, []);
}
