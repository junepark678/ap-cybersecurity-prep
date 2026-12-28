import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { wt } from '../src/text/calculator-workspace.ts';

/** Secants, unknown names and infinity in the whole calculator (#720: N2 and K3 of the second look), typed with real keys. */
async function type(page: Page, appUrl: string, ...rows: string[]) {
  await page.setViewportSize({ width: 960, height: 540 });
  await page.goto(new URL('gallery-calculator.html?bare&fresh', appUrl).href);
  await page.getByRole('textbox', { name: wt('rowLabel', { number: 1 }), exact: true }).focus();
  for (const [index, text] of rows.entries()) {
    if (index) await page.keyboard.press('Enter');
    await page.keyboard.type(text);
  }
  await page.keyboard.press('Enter');
}
const line = (page: Page, number: number) => page.locator('.WkRow').nth(number - 1);
const result = (page: Page, number: number) => line(page, number).locator('.WkResult');
const chips = (page: Page) => page.locator('.WkChip[data-offer]');

test('sec, csc and cot have their values, and no letter of theirs asks for one', async ({ page, appUrl }) => {
  await type(page, appUrl, 'sec(pi/3)', 'csc(1)', 'cot(pi/4)');
  await expect(result(page, 1)).toContainText('2');
  await expect(result(page, 2)).toContainText('1.188395106');
  await expect(result(page, 3)).toContainText('1');
  await expect(chips(page)).toHaveCount(0);
});

test('a name the calculator does not know has no value and offers none for its letters', async ({ page, appUrl }) => {
  await type(page, appUrl, 'sgn(3)', 'a(3+1)');
  await expect(line(page, 1)).toContainText(wt('unknownName', { name: 'sgn' }));
  await expect(result(page, 1)).toHaveCount(0);
  await expect(chips(page)).toHaveCount(1);
  await expect(line(page, 2).locator('.WkChip[data-offer="a"]')).toBeVisible();
});

test('infinity is a sign, and an integral up to it has a value only where it has one', async ({ page, appUrl }) => {
  await type(page, appUrl);
  const integral = async (integrand: string) => {
    await page.keyboard.type('int1');
    await page.keyboard.press('Tab');
    await page.keyboard.type('infinity');
    await page.keyboard.press('Tab');
    await page.keyboard.type(integrand);
    await page.keyboard.press('Enter');
  };
  await integral('1/x^2');
  await integral('1/x');
  await expect(line(page, 1)).toContainText('∞');
  await expect(result(page, 1)).toContainText('1');
  await expect(line(page, 2)).toContainText(wt('noAnswer'));
  await expect(result(page, 2)).toHaveCount(0);
  await expect(chips(page)).toHaveCount(0);
});

test('an arc length written with the derivative has its value, and a slope beside its zero the digits that are known', async ({ page, appUrl }) => {
  await type(page, appUrl, 'f(x)=x^3-3x', "f'(1.000001)");
  await page.keyboard.type('int0');
  await page.keyboard.press('Tab');
  await page.keyboard.type('1');
  await page.keyboard.press('Tab');
  await page.keyboard.type("sqrt(1+f'(x)^2)");
  await page.keyboard.press('Enter');
  await expect(result(page, 2)).toContainText('0.000006000003');
  await expect(result(page, 3)).toContainText('2.296011208');
});

test('log10( is the logarithm to the base 10', async ({ page, appUrl }) => {
  await type(page, appUrl, 'log10(100)', 'cot(pi/2)');
  await expect(result(page, 1)).toContainText('2');
  await expect(line(page, 1).locator('msub > :nth-child(2)')).toHaveText('10');
  await expect(result(page, 2)).toContainText('0');
});

test('the length of a path over x(t) and y(t) is drawn with dt, typed and pasted', async ({ page, appUrl }) => {
  await type(page, appUrl, 'x(t)=t^2', 'y(t)=t^3-3t');
  await page.locator(':focus').evaluate(element => {
    const data = new DataTransfer();
    data.setData('text/plain', "integral(sqrt(x'(t)^2+y'(t)^2),0,2)");
    element.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
  });
  await page.keyboard.press('Enter');
  await page.keyboard.type('int0');
  await page.keyboard.press('Tab');
  await page.keyboard.type('2');
  await page.keyboard.press('Tab');
  await page.keyboard.type("sqrt(x'(t)^2+y'(t)^2)");
  await page.keyboard.press('Enter');
  for (const row of [3, 4]) {
    await expect(result(page, row)).toContainText('7.604605314');
    await expect(line(page, row).locator('math')).toContainText(/dt$/);
  }
});

test('a name that two rows define is there twice', async ({ page, appUrl }) => {
  await type(page, appUrl, 'f(x)=x^2', 'f(x)=x^3', "f'(3)");
  await expect(line(page, 3)).toContainText('f is there twice');
});
