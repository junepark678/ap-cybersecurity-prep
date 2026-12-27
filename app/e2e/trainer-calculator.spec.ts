import { join } from 'node:path';
import { build } from 'esbuild';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-boundary.ts';
import { calculatorText } from '../src/text/calculator.ts';
import { wt } from '../src/text/calculator-workspace.ts';
import { fill } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';

/**
 * The calculator beside a practice question (#719), on the harness of the question screen (trainer-set.spec.ts): the
 * real host, log, model and packs in the browser's storage, so a reload is a restart. The test names the questions.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

/** SAT Math with a number to type and with choices; BC with and without a tolerance; Cybersecurity; Reading and Writing. */
const SAT = 'x-fxtrainer-046', SAT_CHOICE = 'x-fxtrainer-052', BC_ROUNDED = 'x-fxtrainer-021', BC_EXACT = 'x-fxtrainer-019', CYBER = 'x-fxtrainer-001', READING = 'x-fxset-001';
const KEY = 'apcy:calculator';
const SETTLE = 450;

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-set-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
    plugins: [{ name: 'test-picker', setup: ({ onResolve }) => {
      onResolve({ filter: /^\.\/picker$/ }, ({ importer }) => importer.endsWith('/trainer/set.ts') ? { path: join(appRoot, 'e2e/support/trainer-set-picker.ts') } : null);
    } }],
  });
  harness = script.text;
});

const heading = (page: Page, n: number) => page.getByRole('heading', { level: 1, name: fill(setText.question, { n }), exact: true });
const opener = (page: Page) => page.getByRole('button', { name: setText.calculator, exact: true });
const panel = (page: Page) => page.getByRole('dialog', { name: calculatorText.calculator });
const row = (page: Page, number: number) => panel(page).getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
const result = (page: Page, number: number) => panel(page).locator('.WkRow').nth(number - 1).locator('.WkResult');
const option = (page: Page, id: string) => page.locator(`[data-option="${id}"]`);
const chosen = (page: Page) => page.locator('.TrainerQuestion [aria-checked="true"]');
const box = async (locator: Locator) => (await locator.boundingBox())!;

async function open(page: Page, appUrl: string, ask: string[], size: readonly [number, number] = [1280, 800]) {
  await page.setViewportSize({ width: size[0], height: size[1] });
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?ask=${ask}&why=weak`);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(heading(page, 1)).toBeFocused();
  await expect(page.locator('.TrainerQuestion .Blocks').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

/** Every record of the log, as text. */
const log = (page: Page) => page.evaluate(() => Object.entries(localStorage).filter(([key]) => key.includes('trainer/')).map(([, value]) => value).join('\n'));

test('SAT Math and a BC answer that is rounded have the calculator; an exact BC answer, Cybersecurity and Reading and Writing have none', async ({ page, appUrl, shot }) => {
  for (const [item, has] of [[SAT, true], [SAT_CHOICE, true], [BC_ROUNDED, true], [BC_EXACT, false], [CYBER, false], [READING, false]] as const) {
    await open(page, appUrl, [item]);
    await expect(opener(page), item).toHaveCount(has ? 1 : 0);
    // The key does as the button does, and nothing where there is no button.
    await page.keyboard.press('k');
    await expect(panel(page), item).toHaveCount(has ? 1 : 0);
    if (!has) continue;
    await expect(opener(page)).toHaveAttribute('aria-pressed', 'true');
    await expect(row(page, 1)).toBeFocused();
    if (item === BC_ROUNDED) await shot('bc-rounded-answer', 'viewport');
    // Escape closes it and gives the focus back to where it was.
    await page.keyboard.press('Escape');
    await expect(panel(page)).toHaveCount(0);
    await expect(opener(page)).toHaveAttribute('aria-pressed', 'false');
    await expect(heading(page, 1)).toBeFocused();
    await opener(page).click();
    await expect(row(page, 1)).toBeFocused();
    await page.getByRole('button', { name: calculatorText.closeCalculator, exact: true }).click();
    await expect(panel(page)).toHaveCount(0);
    await expect(opener(page)).toBeFocused();
  }
});

test('what is typed in the calculator answers nothing, and the question\'s keys work again outside it', async ({ page, appUrl }) => {
  await open(page, appUrl, [SAT_CHOICE]);
  await opener(page).click();
  // Digits, the letters of the page's own keys, and Enter.
  await page.keyboard.type('12+d+c+f');
  await page.keyboard.press('Enter');
  await page.keyboard.type('3*4');
  await expect(result(page, 2)).toHaveAttribute('data-value', '12');
  await expect(chosen(page)).toHaveCount(0);
  await expect(panel(page)).toBeVisible();
  await expect(page.locator('.TrainerVerdict')).toHaveCount(0);
  await expect(page.getByRole('dialog')).toHaveCount(1);
  expect((JSON.parse(await page.evaluate(key => localStorage.getItem(key), KEY) ?? 'null') as { expressions: { text: string }[] }).expressions.map(({ text }) => text)).toEqual(['12+d+c+f', '3*4']);

  // With the calculator still open, a key pressed on the question is the question's.
  await heading(page, 1).focus();
  await page.keyboard.press('2');
  await expect(chosen(page)).toHaveCount(1);
  await expect(panel(page)).toBeVisible();
  await page.keyboard.press('k');
  await expect(panel(page)).toHaveCount(0);
});

test('Tab stays in the calculator, and no key pressed in it answers the question (#719 M1)', async ({ page, appUrl, shot }) => {
  await open(page, appUrl, [SAT_CHOICE]);
  await opener(page).click();
  // The keys of the review: the n of "sin" is the key of "I don't know".
  await page.keyboard.type('integral');
  await page.keyboard.type('0');
  await page.keyboard.press('Tab');
  await page.keyboard.type('pi');
  await page.keyboard.press('Tab');
  await page.keyboard.type('sin(x)');
  await expect(chosen(page)).toHaveCount(0);
  await expect(page.locator('.TrainerVerdict')).toHaveCount(0);
  await expect(page.getByText(setText.notKnown)).toHaveCount(0);
  await expect(page.getByRole('button', { name: setText.dontKnow, exact: true })).toBeEnabled();
  await expect(row(page, 1)).toBeFocused();
  const typed = () => page.evaluate(key => (JSON.parse(localStorage.getItem(key) ?? 'null') as { expressions: { text: string }[] }).expressions.map(({ text }) => text), KEY);
  // Tab went from one place of the integral to the next: all of it is in the row.
  await expect.poll(async () => (await typed())[0]).toBe('integral(sin(x),0,pi)');
  await shot('m1-tab-stays', 'viewport');

  // Tab goes round inside the panel, both ways.
  const inside = () => page.evaluate(() => !!document.activeElement?.closest('.CalcPanel'));
  const seen = new Set<string>();
  for (const key of [...Array<string>(24).fill('Tab'), ...Array<string>(12).fill('Shift+Tab')]) {
    await page.keyboard.press(key);
    expect(await inside(), key).toBe(true);
    seen.add(await page.evaluate(() => document.activeElement!.getAttribute('aria-label') ?? ''));
  }
  expect([...seen]).toEqual(expect.arrayContaining([calculatorText.closeCalculator, wt('rowLabel', { number: 1 }), wt('add')]));

  // A digit typed on the row's cross goes into the row, and Enter there deletes nothing.
  await row(page, 1).focus();
  await page.keyboard.press('End');
  const cross = panel(page).getByRole('button', { name: wt('deleteRow', { number: 1 }), exact: true });
  for (let step = 0; step < 6 && !(await cross.evaluate(element => element === document.activeElement)); step += 1) await page.keyboard.press('Tab');
  await expect(cross).toBeFocused();
  await page.keyboard.type('2');
  await expect(row(page, 1)).toBeFocused();
  await page.keyboard.press('Enter');
  expect(await typed()).toHaveLength(2);
  expect((await typed())[0]).toMatch(/2$/);

  // On a button of the panel, the question's letters do nothing and the calculator's own key closes it.
  await panel(page).getByRole('button', { name: calculatorText.closeCalculator, exact: true }).focus();
  await page.keyboard.type('nf2d');
  await expect(chosen(page)).toHaveCount(0);
  await expect(page.getByText(setText.notKnown)).toHaveCount(0);
  await expect(panel(page)).toBeVisible();
  await page.keyboard.press('k');
  await expect(panel(page)).toHaveCount(0);
  await expect(opener(page)).toHaveAttribute('aria-pressed', 'false');
  // Outside it the keys are the question's again.
  await heading(page, 1).focus();
  await page.keyboard.press('2');
  await expect(chosen(page)).toHaveCount(1);
});

for (const [width, height] of [[1440, 900], [1280, 800], [960, 540], [720, 900], [412, 915]] as const) {
  test(`the panel never lies over the question at ${width}x${height}`, async ({ page, appUrl, shot }) => {
    await open(page, appUrl, [SAT_CHOICE], [width, height]);
    const [before, pressed] = [await box(heading(page, 1)), await box(opener(page))];
    await opener(page).click();
    await expect(row(page, 1)).toBeFocused();
    await page.keyboard.type('y=2x+1');
    await expect(panel(page).locator('.Wk__graph')).toBeVisible();
    await expectNoHorizontalOverflow(page);
    const [calc, main] = [await box(panel(page)), await box(page.locator('.TrainerPage'))];
    const beside = calc.x >= main.x + main.width - 0.5;
    expect(beside || calc.y >= main.y + main.height - 0.5, 'beside the page or under it').toBe(true);
    expect(beside, 'beside it where there is room').toBe(width >= 900);
    expect(calc.x + calc.width).toBeLessThanOrEqual(width + 0.5);
    expect(calc.y + calc.height).toBeLessThanOrEqual(height + 0.5);
    // Every choice and the buttons can be reached: in sight, or the page scrolls to them, and nothing is over them there.
    for (const control of [option(page, 'a'), option(page, 'd'), page.getByRole('button', { name: setText.check, exact: true })]) {
      await control.scrollIntoViewIfNeeded();
      const place = await box(control);
      expect(place.x + place.width, 'left of the panel').toBeLessThanOrEqual((beside ? calc.x : width) + 0.5);
      expect(place.y + place.height, 'above the panel').toBeLessThanOrEqual((beside ? height : calc.y) + 0.5);
      expect(await control.evaluate(element => {
        const rect = element.getBoundingClientRect();
        const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
        return !!hit && (element.contains(hit) || hit.contains(element));
      }), 'nothing lies over it').toBe(true);
    }
    await page.locator('.TrainerPage').evaluate(element => { element.scrollTop = 0; });
    // Where the panel has room beside the question, the question does not move at all; the panel is then as wide as
    // that room. Where the question has to move, the pointer that opened the panel is over nothing that leaves.
    const after = await box(heading(page, 1));
    if (width >= 1280) expect(Math.abs(after.x - before.x)).toBeLessThan(0.5);
    expect(Math.abs(after.y - before.y)).toBeLessThan(0.5);
    if (beside) {
      expect(calc.width).toBeGreaterThanOrEqual(320);
      expect(calc.width).toBeLessThanOrEqual(400.5);
      expect(await page.evaluate(([x, y]) => document.elementFromPoint(x!, y!)?.closest('button')?.textContent ?? '', [pressed.x + pressed.width / 2, pressed.y + pressed.height / 2]))
        .not.toContain(setText.leave);
    }
    await shot(`open-${width}x${height}`, 'viewport');
    await option(page, 'b').click();
    await expect(chosen(page)).toHaveCount(1);
  });
}

test('it stays open from question to question without taking the focus, goes where a question has none, and comes back', async ({ page, appUrl }) => {
  await open(page, appUrl, [SAT, BC_EXACT, BC_ROUNDED]);
  await opener(page).click();
  await page.keyboard.type('2^10');
  const onward = async (n: number) => {
    await page.waitForTimeout(SETTLE);
    await page.getByRole('button', { name: setText.dontKnow, exact: true }).click();
    await expect(page.locator('.TrainerVerdict')).toBeVisible();
    await page.waitForTimeout(SETTLE);
    await page.locator('.TrainerButton--primary').click();
    await expect(heading(page, n)).toBeFocused();
  };
  // A question of the part without a calculator: no button, no panel.
  await onward(2);
  await expect(opener(page)).toHaveCount(0);
  await expect(panel(page)).toHaveCount(0);
  // The next one has it again, open as it was left, and the focus is the question's.
  await onward(3);
  await expect(opener(page)).toHaveAttribute('aria-pressed', 'true');
  await expect(result(page, 1)).toHaveAttribute('data-value', '1024');
  await expect(heading(page, 3)).toBeFocused();
});

test('what is typed stays for the next question and after a restart, on this device only', async ({ page, appUrl, shot }) => {
  await open(page, appUrl, [SAT, SAT_CHOICE]);
  await opener(page).click();
  await page.keyboard.type('7*6');
  await expect(result(page, 1)).toHaveAttribute('data-value', '42');

  // The next question: the panel is still open, with the same row.
  await page.getByLabel(setText.answer, { exact: true }).fill('4');
  // A press just after a page has come does nothing, so that one meant for the page before is not taken.
  await page.waitForTimeout(SETTLE);
  await page.getByRole('button', { name: setText.check, exact: true }).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  await page.waitForTimeout(SETTLE);
  await page.locator('.TrainerButton--primary').click();
  await expect(heading(page, 2)).toBeFocused();
  await expect(panel(page)).toBeVisible();
  await expect(result(page, 1)).toHaveAttribute('data-value', '42');
  await shot('next-question', 'viewport');

  // A restart: the question is taken up again, and the calculator opens with what was typed.
  await page.reload();
  await page.getByRole('button', { name: /^Continue/ }).click();
  await expect(page.locator('.TrainerQuestion .Blocks').first()).toBeVisible();
  await expect(panel(page)).toHaveCount(0);
  await opener(page).click();
  await expect(result(page, 1)).toHaveAttribute('data-value', '42');

  // It is under one key of this device, and in no record of the log.
  const kept = JSON.parse(await page.evaluate(key => localStorage.getItem(key), KEY) ?? 'null') as { expressions: { text: string }[] };
  expect(kept.expressions.map(({ text }) => text)).toEqual(['7*6']);
  const records = await log(page);
  expect(records).not.toBe('');
  expect(records).not.toContain('7*6');
  expect(records).not.toMatch(/calculator/i);
});
