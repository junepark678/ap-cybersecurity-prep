import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { PHONE, restart } from './support/trainer-phone.ts';
import { drill, flick, hold, kept, more, openPaper, tap, type } from './support/phone-paper.ts';
import { paperText } from '../src/text/trainer-paper.ts';

/**
 * The calculator on the phone (#718) by its own keys: the unit of its angles, the number of the row above, the integral and
 * the derivative, and the question's formulas. On the built page, as `trainer-phone-paper.spec.ts` is.
 */
test.use(PHONE);
test.beforeEach(restart);

const SAT = 'sat-m-a-02', FORMULA = 'sat-m-am-01', BC = 'bc-u3-implicit', CALC = '.CalcKeys';
const end = (page: Page, row: number) => page.locator('.PaperCalc__row').nth(row).locator('.PaperCalc__end');
async function desk(page: Page, from = '.PaperRow__tool') {
  await page.locator(from).click();
  await expect(page.locator('.PaperCalc')).toBeVisible();
  await page.waitForTimeout(320);
}
async function worked(page: Page) {
  await page.clock.runFor(700);
  await page.waitForTimeout(250);
  await page.clock.runFor(700);
}
const angle = (page: Page) => page.locator('.PaperCalc__angle');

test('the unit of an angle stands in the row, a tap changes it for all rows, and it is kept', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await desk(page);
  await expect(angle(page)).toHaveCount(1);
  await expect(angle(page)).toHaveText(paperText.rad);
  await type(page, 'sin 3 0 enter 1', CALC);
  await worked(page);
  await expect(end(page, 0)).toContainText('−0.988');
  await angle(page).click();
  await worked(page);
  await expect(angle(page)).toHaveText(paperText.deg);
  await expect(end(page, 0)).toHaveText('=0.5');
  // It is a word at the row's end, tall enough for a thumb, and the row stays as low as it was.
  const [word, row] = await Promise.all([angle(page).boundingBox(), page.locator('.PaperCalc__row--here').boundingBox()]);
  expect(word!.height).toBeGreaterThanOrEqual(40);
  expect(row!.height).toBeLessThanOrEqual(46);
  await page.reload();
  await page.waitForFunction(() => localStorage.getItem('apcy:calculator:sat-math')?.includes('degrees'));
});

test('ans is all of the number of the row above, and shows how much of it there is to see', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await desk(page);
  await type(page, '1 over 3 enter ans', CALC);
  await flick(page, 'minus', 0, -30, CALC);
  await tap(page, '3', CALC);
  await worked(page);
  await expect(page.locator('.PaperCalc__row').nth(1).locator('.PaperCalc__field')).toContainText('0.333333…');
  await expect(end(page, 1).locator('.PaperCalc__angle')).toHaveCount(1);
  await expect(end(page, 1)).toContainText(/^=1(?!\d|\.)/);
  // One delete takes all of it.
  await type(page, 'back back back', CALC);
  await expect(page.locator('.PaperCalc__row').nth(1).locator('.PaperCalc__field')).not.toContainText('0.333');
});

test('Calculus has the integral and the derivative at a point one flick away, and |x|, any letter and the inverse functions', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await desk(page);
  await flick(page, 'ln', 30, 0, CALC);
  await type(page, '0', CALC);
  await flick(page, 'raise', 30, 0, CALC);
  await type(page, '3', CALC);
  await flick(page, 'raise', 30, 0, CALC);
  await flick(page, 'x', 0, -30, CALC);
  await worked(page);
  await expect(end(page, 0)).toContainText(/^=9(?!\d|\.)/);
  await tap(page, 'enter', CALC);
  await flick(page, 'x', 0, 30, CALC);
  await expect(page.locator('.PaperCalc__row').nth(1).locator('.PaperCalc__field')).toContainText('d');
  await type(page, 'enter', CALC);
  await flick(page, 'bracket', 0, -30, CALC);
  await type(page, 'minus 4', CALC);
  await worked(page);
  await expect(page.locator('.PaperCalc__row--here .PaperCalc__end')).toContainText(/^=4(?!\d|\.)/);
  await hold(page, 'sin', CALC);
  const functions = await more(page).getByRole('button').evaluateAll(all => all.length);
  expect(functions).toBeGreaterThanOrEqual(3);
  await tap(page, '1', CALC);
  await expect(more(page), 'any key puts them away').toHaveCount(0);
});

test('a letter of a row is a number in the next', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await desk(page);
  await hold(page, 'x', CALC);
  await more(page).getByRole('button').nth(1).click();
  await type(page, 'equals 3 enter 5', CALC);
  await hold(page, 'x', CALC);
  // The letter that has a meaning stands first.
  await more(page).getByRole('button').nth(1).click();
  await worked(page);
  await expect(end(page, 1)).toContainText(/^=15/);
});

test('with the calculator on the paper the question’s formulas go into it, and nothing of them on the paper', async ({ page, appUrl }) => {
  await drill(page, appUrl, FORMULA);
  await openPaper(page);
  const chips = page.locator('.PaperGiven__chip');
  await expect(page.locator('.PaperGiven__chip[aria-disabled="true"]')).toHaveCount(0);
  await desk(page, '.Paper__tool');
  const last = chips.last();
  await expect(last).not.toHaveAttribute('aria-disabled', 'true');
  await last.click();
  await worked(page);
  await expect(page.locator('.PaperCalc__row--here .PaperCalc__field')).toContainText('x');
  expect((await kept(page)).join('')).toBe('');
});
