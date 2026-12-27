import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';

/** The calculator's field (#715) on its lab page, dist/gallery-field.html: typing, the pointer, the clipboard and the keypad. */
async function openLab(page: Page, appUrl: string, rows: readonly string[], more = '', viewport = { width: 460, height: 420 }) {
  await page.setViewportSize(viewport);
  const query = rows.map(row => `row=${encodeURIComponent(row)}`).join('&');
  await page.goto(new URL(`gallery-field.html?bare&size=22&${query}${more}`, appUrl).href);
  await expect(page.getByRole('textbox').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
const line = (page: Page, row = 0) => page.locator('.FieldLab__text').nth(row);
const box = (page: Page, row = 0) => page.getByRole('textbox').nth(row);
/** A place in one drawn sign: `name` is its row in the formula and its number there. */
async function at(page: Page, name: string, across: number, row = 0) {
  const area = (await page.locator('.FieldLab__row').nth(row).locator(`[data-atom="${name}"]`).boundingBox())!;
  return { x: area.x + area.width * across, y: area.y + area.height / 2 };
}

test.describe('calculator field', () => {
  test('makes structures out of what is typed and takes them back', async ({ page, appUrl }) => {
    await openLab(page, appUrl, ['']);
    await box(page).focus();
    await page.keyboard.type('y=x^2/3');
    await expect(line(page)).toHaveText('y=x^2/3');
    await expect(page.locator('.MathField mfrac')).toHaveCount(1);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('+sqrt5');
    await expect(line(page)).toHaveText('y=x^2/3+sqrt(5)');
    await expect(page.locator('.MathField msqrt')).toHaveCount(1);
    await expect(box(page)).toHaveValue('y equals the fraction x squared, over 3, end fraction plus the square root of 5, end root');
    await page.keyboard.press('Backspace');
    await page.keyboard.press('Backspace');
    await expect(page.locator('.MathField msqrt')).toHaveCount(0);
  });

  test('draws letters as a product until a row makes them a name', async ({ page, appUrl }) => {
    await openLab(page, appUrl, ['2ratex', 'x', 'x (1/2)', 'x(x-3)']);
    await expect(box(page)).toHaveValue('2 r a t e x');
    await box(page, 1).focus();
    await page.keyboard.press('Control+a');
    await page.keyboard.type('rate=3');
    await expect(box(page)).toHaveValue('2 rate x');
    await page.keyboard.press('Control+a');
    await page.keyboard.type('xe^x');
    await expect(box(page)).toHaveValue('2 r a t e x');
    await expect(line(page, 1)).toHaveText('xe^x');
    // x and y are never one name: this is a hyperbola.
    await page.keyboard.press('Control+a');
    await page.keyboard.type('xy=1');
    await expect(box(page, 1)).toHaveValue('x y equals 1');
    await expect(page.locator('.FieldLab__row').nth(1).locator('mi')).toHaveCount(2);
    // A fraction after a letter has no dot and no parentheses, and keeps its text.
    await expect(page.locator('.FieldLab__row').nth(2).locator('mo')).toHaveCount(0);
    await expect(line(page, 2)).toHaveText('x (1/2)');
    await expect(box(page, 3)).toHaveValue('x open paren x minus 3 close paren');
  });

  test('puts the caret where the pointer goes and selects by dragging', async ({ page, appUrl }) => {
    await openLab(page, appUrl, ['(x^2+1)/(2x-3)+sqrt(x)', 'y = x + 1']);
    const top = await at(page, '0.0:3', 0.9);
    await page.mouse.click(top.x, top.y);
    await page.keyboard.type('5');
    await expect(line(page)).toHaveText('(x^2+15)/(2x-3)+sqrt(x)');
    await page.keyboard.press('Control+z');
    await expect(line(page)).toHaveText('(x^2+1)/(2x-3)+sqrt(x)');

    const from = await at(page, '0.1:0', 0);
    const to = await at(page, '0.1:3', 1);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(to.x, to.y, { steps: 5 });
    await page.mouse.up();
    await expect(page.locator('.MathField__chosen').first()).toBeVisible();
    await page.keyboard.type('7');
    await expect(line(page)).toHaveText('(x^2+1)/7+sqrt(x)');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('End');
    await page.keyboard.press('ArrowDown');
    await expect(box(page, 1)).toBeFocused();
  });

  test('copies, cuts and pastes the line as text', async ({ page, appUrl, context, browserName }) => {
    if (browserName === 'chromium') await context.grantPermissions(['clipboard-read', 'clipboard-write']);
    await openLab(page, appUrl, ['(x+1)/2', '']);
    await box(page).focus();
    await page.keyboard.press('Control+a');
    await page.keyboard.press('Control+x');
    await expect(line(page)).toHaveText('');
    await box(page, 1).focus();
    await page.keyboard.press('Control+v');
    await expect(line(page, 1)).toHaveText('(x+1)/2');
    await expect(page.locator('.FieldLab__row').nth(1).locator('mfrac')).toHaveCount(1);
  });

  test('keeps the caret of a long line in sight', async ({ page, appUrl }) => {
    await openLab(page, appUrl, ['y = x^5 - 3x^4 + 2x^3 - 7x^2 + 11x - 13 + sin(x)/x'], '', { width: 330, height: 200 });
    const inSight = () => page.evaluate(() => {
      const caret = document.querySelector('.MathField__caret')!.getBoundingClientRect();
      const field = document.querySelector('.MathField__line')!.getBoundingClientRect();
      return caret.height > 0 && caret.left >= field.left && caret.right <= field.right;
    });
    await box(page).focus();
    for (const key of ['End', 'Home', ...Array<string>(20).fill('ArrowRight')]) {
      await page.keyboard.press(key);
      expect(await inSight(), key).toBe(true);
    }
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth)).toBe(true);
  });

  test('takes a keypad and leaves the keyboard of the phone away', async ({ page, appUrl }) => {
    await openLab(page, appUrl, ['y = (x+1)/(x-2)'], '&look=phone&keypad');
    await expect(box(page)).toHaveAttribute('inputmode', 'none');
    const bottom = await at(page, '2.1:0', 1);
    await page.mouse.click(bottom.x + 1, bottom.y);
    for (const key of ['^2', '+', 'sqrt', '5']) await page.locator(`[data-key="${key}"]`).click();
    await expect(line(page)).toHaveText('y=(x+1)/(x^2+sqrt(5)-2)');
    await expect(box(page)).toBeFocused();
  });

  test.describe('with a finger', () => {
    test.use({ hasTouch: true });
    test('puts the caret where it is lifted, with a grip', async ({ page, appUrl }) => {
      await openLab(page, appUrl, ['y = (x+1)/(x-2)'], '&look=phone&keypad');
      const bottom = await at(page, '2.1:0', 1);
      await page.touchscreen.tap(bottom.x + 1, bottom.y);
      await expect(box(page)).toBeFocused();
      await expect(page.locator('.MathField__grip')).toBeVisible();
      for (const key of ['^2', '+', 'x']) await page.locator(`[data-key="${key}"]`).tap();
      await expect(line(page)).toHaveText('y=(x+1)/(x^2+x-2)');
    });
  });
});
