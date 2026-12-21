import type { Locator, Page } from '@playwright/test';

/**
 * Pointer gestures that select text in an answer choice (#447, ADR 0005 section 5), shared by the question screen,
 * plan lab and formula lab specs. Each one is how a student selects words for Annotate; none may change the answer or
 * its strike. Coordinates are whole pixels, since WebKit rounds pointer positions.
 */
export interface Point { x: number; y: number }

/** The document selection's text: empty when nothing is selected. */
export const selectedText = (page: Page) => page.evaluate(() => document.getSelection()!.toString());

/** Whether the selection holds text and reaches into the element. */
export const selectionReaches = (target: Locator) => target.evaluate(element => {
  const selection = document.getSelection()!;
  return !selection.isCollapsed && selection.rangeCount > 0 && selection.getRangeAt(0).intersectsNode(element);
});

/** Whether the point is outside every element matching `selector`: the release of a gesture that left its choice. */
export const outside = (page: Page, point: Point, selector: string) =>
  page.evaluate(({ x, y, selector }) => !document.elementFromPoint(x, y)?.closest(selector), { ...point, selector });

/** The middle of the character at `index` in the first text inside `text`. */
export const characterMiddle = (text: Locator, index: number) => text.evaluate((element, at) => {
  const node = document.createTreeWalker(element, NodeFilter.SHOW_TEXT).nextNode()!;
  const range = document.createRange();
  range.setStart(node, at);
  range.setEnd(node, at + 1);
  const rect = range.getBoundingClientRect();
  return { x: rect.x + rect.width / 2, y: Math.round(rect.y + rect.height / 2) };
}, index);

/**
 * R19: a double click whose second press selects a word and is dragged off the choice, to be released at `release`
 * (the gap below it): the click that ends the gesture lands on a common ancestor, not on the choice.
 */
export async function doubleClickReleasedAt(page: Page, at: Point, release: Point) {
  await page.mouse.click(at.x, at.y);
  await page.mouse.down({ clickCount: 2 });
  await page.mouse.move(release.x, release.y, { steps: 5 });
  await page.mouse.up({ clickCount: 2 });
}

/** R20: a 1 px drag across the middle of the character at `index` in `text`, which selects that character. */
export async function onePixelDrag(page: Page, text: Locator, index: number) {
  const middle = await characterMiddle(text, index);
  const x = Math.floor(middle.x);
  await page.mouse.move(x, middle.y);
  await page.mouse.down();
  await page.mouse.move(x + 1, middle.y);
  await page.mouse.up();
}

/** A click with Shift held, which extends the selection to the point. */
export async function shiftClick(page: Page, point: Point) {
  await page.keyboard.down('Shift');
  await page.mouse.click(point.x, point.y);
  await page.keyboard.up('Shift');
}

/** A drag from one point to another, in steps, as a student selects words. */
export async function drag(page: Page, from: Point, to: Point) {
  await page.mouse.move(from.x, from.y);
  await page.mouse.down();
  await page.mouse.move(to.x, to.y, { steps: 6 });
  await page.mouse.up();
}

/** The `count`th press and release of a double or triple click where the mouse is: it selects a word or a line. */
export async function countedClick(page: Page, count: number) {
  await page.mouse.down({ clickCount: count });
  await page.mouse.up({ clickCount: count });
}

/** R22: the activation assistive technology sends, a click that counts no press and has no pointer position. */
export const assistiveClick = (target: Locator) => target.dispatchEvent('click', { detail: 0 });

/**
 * R29: a script that, inside the dispatch of the next trusted click on an element matching `trigger` (after every
 * handler on the way there has run), clicks the element matching `then` synchronously, once.
 */
export const scriptedClickInside = (page: Page, trigger: string, then: string) => page.evaluate(({ trigger, then }) => {
  const once = (event: MouseEvent) => {
    if (!event.isTrusted || !(event.target as Element).closest(trigger)) return;
    document.removeEventListener('click', once);
    document.querySelector<HTMLElement>(then)!.click();
  };
  document.addEventListener('click', once);
}, { trigger, then });

/** Activate a control from the keyboard, as a student who tabbed to it does: Enter sends it a click with no count. */
export async function pressEnterOn(target: Locator) {
  await target.focus();
  await target.press('Enter');
}

/** The browser's WeakRef (ES2021), which the app's ES2020 library does not declare. */
declare class WeakRef<T extends object> { constructor(target: T); deref(): T | undefined }
type Weak = Window & { apcyWeak?: Record<string, WeakRef<Element>> };

/** Keep a weak reference to the element, under `key`, to check later that nothing keeps it alive. */
export const holdWeakly = (target: Locator, key: string) => target.evaluate((element, key) => {
  const view = window as Weak;
  view.apcyWeak = { ...view.apcyWeak, [key]: new WeakRef(element) };
}, key);

/** Collect garbage: through the DevTools protocol in Chromium, and Playwright's request elsewhere. */
export async function collectGarbage(page: Page, browserName: string) {
  if (browserName !== 'chromium') {
    await page.requestGC();
    return;
  }
  const session = await page.context().newCDPSession(page);
  await session.send('HeapProfiler.collectGarbage');
  await session.detach();
}

/** Whether the element held under `key` is gone after collecting garbage (R26, R31, R32): retried a few times. */
export const collected = (page: Page, browserName: string, key: string) => async () => {
  await collectGarbage(page, browserName);
  return page.evaluate(key => (window as Weak).apcyWeak![key].deref() === undefined, key);
};
