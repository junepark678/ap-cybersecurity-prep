// What the phone does to a question or a sheet once the exam's renderers have drawn it (#706). The renderers are the
// desktop's too, and stay as they are: this reads what they drew and marks it for `phone.css`. A table, a block of
// code or a log that is wider than the page says at which side it goes on, as a formula's box does, and a table
// whose words can go on in the next line of their cell does that before it scrolls. A figure's caption that says
// nothing new is marked as one, and its description is laid open for a screen reader. A bracket in a formula that
// has nothing tall to stand beside is kept from taking the room of a tall one.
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

const ECHO = 'data-echo';
const FIGURE = '.PlanFigure', CAPTION = '.PlanFigure__caption', DESCRIPTION = '.PlanFigure__description', SCOPE = '[data-apcy-scope]';
/** Words that say nothing of what a figure shows. */
const LITTLE = new Set(['a', 'an', 'the', 'of', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'is', 'are', 'its', 'it', 'with', 'by', 'as', 'that', 'this', 'from', 'against']);

/**
 * The words and numbers of a sentence that say something, each once in one form: `Graphs` as `graph`, `f'` as `f′`.
 * A single letter is a name and keeps its case, so `F` is not `f`. The article that opens a sentence is no name.
 */
export function wordsOf(text: string): string[] {
  const found = text.normalize('NFKC').replace(/\s+(?=[′'’])/g, '').replace(/['’]/g, '′').replace(/(?:^|[.:;]\s+)A(?=\s+\p{Ll})/gu, ' ').match(/\p{L}+′*|\p{N}+(?:[.,]\p{N}+)*/gu) ?? [];
  return found.map(word => /^\p{L}′*$/u.test(word) ? word : word.toLowerCase().replace(/(?<=\p{L}{3})s$/u, '')).filter(word => !LITTLE.has(word));
}

/**
 * Whether a caption says only what the question says in words: every word of it is one of `around`, the sentences
 * that stand with its figure. "Not drawn to scale" is never said elsewhere for it: exams print it, and so does the
 * phone.
 */
export function echoes(caption: string, around: readonly string[]): boolean {
  if (/\bscale\b/i.test(caption)) return false;
  const said = new Set(around.flatMap(wordsOf)), words = wordsOf(caption);
  return words.length > 0 && words.every(word => said.has(word));
}

/** The text of an element as it is read: what a formula is made of stands apart, so that `f` and `(x)` are two words. */
function textOf(element: Element): string {
  const parts: string[] = [];
  const walker = element.ownerDocument.createTreeWalker(element, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) parts.push(walker.currentNode.nodeValue ?? '');
  return parts.join(' ');
}

/**
 * A figure on the phone. Its description is for a screen reader, which finds it open; `phone.css` keeps it from the
 * eye. Its caption is kept from the eye too where it only repeats the words of the question that it stands in. What
 * the figure's alternative text and description say does not count: they are not seen, and a caption is often the
 * only place that names the curve (`r = 3 cos 2θ`). The page cannot read what is written in a drawing, so a caption
 * that repeats a drawing's own title stays. Where a question has several figures, each caption says which one it is
 * under, and stays.
 */
function figure(drawn: Element): void {
  const description = drawn.querySelector<HTMLDetailsElement>(DESCRIPTION), caption = drawn.querySelector(CAPTION), scope = drawn.closest(SCOPE);
  if (description) description.open = true;
  if (!caption || !scope) return;
  const alone = scope.querySelectorAll(FIGURE).length === 1;
  caption.toggleAttribute(ECHO, alone && echoes(caption.textContent ?? '', [...scope.children].filter(block => block !== drawn).map(textOf)));
}

const FENCE = 'mo[fence][stretchy="true"]', STRETCHY = 'stretchy';
/** A bracket is tall enough for what is this much taller than itself, as in print: an exponent, a root over a letter. */
const REACH = 1.25;

/**
 * A bracket that may stretch is given room for the widest shape it could take by the phone's engine, also when it does
 * not stretch at all: `( 0.9 )` for `(0.9)`. One that stands beside nothing taller than a line is told not to stretch,
 * and then takes the room of its own sign. Beside a fraction or the rows of a table it stretches as before.
 */
function fences(page: Element, seen: WeakSet<Element>): void {
  const fresh = [...page.querySelectorAll(FENCE)].filter(sign => !seen.has(sign));
  // All are written, then all are read: the page is laid out once for them.
  for (const sign of fresh) { seen.add(sign); sign.setAttribute(STRETCHY, 'false'); }
  const tall = fresh.filter(sign => (sign.parentElement?.getBoundingClientRect().height ?? 0) > sign.getBoundingClientRect().height * REACH);
  for (const sign of tall) sign.setAttribute(STRETCHY, 'true');
}

const ZOOM = '--phone-zoom';

/** A letter that nobody sees, as wide as it is written to be and as tall as the phone sets it. */
function letter(): HTMLElement {
  const probe = document.createElement('span');
  probe.textContent = '0';
  probe.setAttribute('aria-hidden', 'true');
  Object.assign(probe.style, { position: 'absolute', top: '0', left: '0', visibility: 'hidden', pointerEvents: 'none', fontSize: '20px', width: '1em', overflow: 'hidden' });
  return probe;
}

/**
 * How much larger than written the phone sets its letters. Its web view enlarges the letters alone: a length written
 * in em stays what it is at the size of 1.0. The page is told, for the room that is to grow with the letters.
 */
function zoom(page: HTMLElement, probe: HTMLElement): void {
  const { fontSize, width } = getComputedStyle(probe), by = Math.round(100 * parseFloat(fontSize) / parseFloat(width)) / 100;
  const told = by > 0 && Number.isFinite(by) && by !== 1 ? String(by) : '';
  if (page.style.getPropertyValue(ZOOM) !== told) page.style.setProperty(ZOOM, told);
}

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
    const watched = new Map<Element, () => void>(), figures = new WeakSet<Element>(), signs = new WeakSet<Element>();
    // The letter stands beside the page, where nothing that looks at the page finds it.
    const probe = letter();
    document.body.append(probe);
    const sizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(entries => {
      zoom(page, probe);
      for (const { target } of entries) (watched.get(target) ?? watched.get(target.parentElement!))?.();
    });
    // Another text size makes the letter taller.
    sizes?.observe(probe);
    const pass = () => {
      zoom(page, probe);
      fences(page, signs);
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
      for (const drawn of page.querySelectorAll(FIGURE)) if (!figures.has(drawn)) { figures.add(drawn); figure(drawn); }
      for (const [box, mark] of watched) if (!box.isConnected) { box.removeEventListener('scroll', mark); sizes?.unobserve(box); watched.delete(box); }
    };
    pass();
    const changes = new MutationObserver(pass);
    changes.observe(page, { childList: true, subtree: true });
    return () => {
      changes.disconnect();
      sizes?.disconnect();
      probe.remove();
      for (const [box, mark] of watched) box.removeEventListener('scroll', mark);
    };
  }, []);
}
