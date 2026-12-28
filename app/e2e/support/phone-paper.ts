import type { Page } from '@playwright/test';
import { expect } from '../fixtures.ts';
import { asked, at, part, phone, send } from './trainer-phone.ts';

/** The scratch paper and the calculator on the phone (#721, #718) as a finger works them: the test's mouse is the finger. */

/** A question of that skill is on the page. */
export async function drill(page: Page, appUrl: string, skill: string) {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'drill', skill });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
}
export async function openPaper(page: Page) {
  await page.locator('.PaperRow__open').click();
  await expect(page.locator('.Paper')).toBeVisible();
  await page.waitForTimeout(320);
}
export const center = async (page: Page, selector: string) => {
  const box = (await page.locator(selector).first().boundingBox())!;
  return [box.x + box.width / 2, box.y + box.height / 2] as const;
};
/** A finger on a key and off it. `keys` is the paper's, the calculator's or the number's. */
export async function tap(page: Page, id: string, keys = '.PaperKeys') {
  await page.mouse.move(...await center(page, `${keys} [data-key="${id}"]`));
  await page.mouse.down();
  await page.mouse.up();
}
export const type = async (page: Page, ids: string, keys = '.PaperKeys') => { for (const id of ids.split(' ')) await tap(page, id, keys); };
/** A finger on a key and away from it. */
export async function flick(page: Page, id: string, dx: number, dy: number, keys = '.PaperKeys') {
  const [x, y] = await center(page, `${keys} [data-key="${id}"]`);
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + dx, y + dy, { steps: 3 });
  await page.mouse.up();
}
/** The strip that a held key puts in the place of the question's line. */
export const more = (page: Page) => page.locator('.PaperGiven--more');
/** A finger rests on a key until it shows what it holds, and is lifted where it was. */
export async function hold(page: Page, id: string, keys = '.PaperKeys') {
  await page.mouse.move(...await center(page, `${keys} [data-key="${id}"]`));
  await page.mouse.down();
  await page.clock.runFor(500);
  await expect(more(page)).toBeVisible();
  await page.mouse.up();
}
export const chosen = (page: Page, name: string) => more(page).getByRole('button', { name, exact: true }).click();

/** The lines of the paper as they are kept on the device: the keys' signs, ✎ for what a finger wrote, and [ ] around what a slot holds. */
export async function kept(page: Page): Promise<string[]> {
  await page.clock.runFor(300);
  return page.evaluate(() => {
    const notes = JSON.parse(localStorage.getItem('apcy:trainer-notes') ?? '[]') as [string, { paper?: (string | object)[][] }][];
    const paper = notes.reverse().find(([, note]) => note.paper)?.[1].paper ?? [];
    return paper.map(line => line.map(token => typeof token === 'string' ? token.replace('⟮', '[').replace('⟯', ']') : '✎').join(' '));
  });
}
/** Where a sign of a line stands: the `nth` that reads so, at its left or its right end. */
export async function sign(page: Page, line: number, text: string, nth = 0): Promise<{ left: number; right: number; middle: number; size: number }> {
  return page.locator('.PaperLine').nth(line).evaluate((row, [text, nth]) => {
    const leaf = [...row.querySelectorAll('mi, mn, mo, svg')].filter(one => (one.localName === 'svg' ? '✎' : one.textContent) === text)[nth as number];
    const range = document.createRange();
    if (leaf.firstChild?.nodeType === Node.TEXT_NODE) range.selectNodeContents(leaf.firstChild); else range.selectNode(leaf);
    const box = range.getBoundingClientRect();
    return { left: box.left, right: box.right, middle: box.top + box.height / 2, size: parseFloat(getComputedStyle(leaf).fontSize) };
  }, [text, nth] as const);
}
export const caret = (page: Page) => page.locator('.PaperLine--live .PaperCaret').evaluate(bar => { const box = bar.getBoundingClientRect(); return { left: box.left, middle: box.top + box.height / 2, height: box.height }; });
/** A finger on the line, at the left or the right end of a sign. */
export async function touch(page: Page, line: number, text: string, side: 'left' | 'right', nth = 0) {
  const at = await sign(page, line, text, nth);
  await page.mouse.click(side === 'left' ? at.left + 1 : at.right - 1, at.middle);
}
