import { join } from 'node:path';
import { build } from 'esbuild';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-boundary.ts';
import { calculatorText } from '../src/text/calculator.ts';
import { workspaceText as words, wt } from '../src/text/calculator-workspace.ts';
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

test('with reduced motion a menu of the calculator has the keys: Escape puts the menu away, not the calculator (#720 T1)', async ({ page, appUrl }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await open(page, appUrl, [SAT_CHOICE]);
  await opener(page).click();
  await page.keyboard.type('x^2');
  const calc = panel(page);
  for (const button of [calc.locator('.WkBar [data-part="add"]'), calc.locator('.WkBar [data-part="menu"]'), calc.locator('.WkRow [data-part="menu"]')]) {
    for (const way of ['pointer', 'key'] as const) {
      if (way === 'pointer') await button.click();
      else { await button.focus(); await page.keyboard.press('Enter'); }
      await expect(calc.locator('.WkPopup')).toBeVisible();
      expect(await page.evaluate(() => !!document.activeElement?.closest('.WkPopup'))).toBe(true);
      await page.keyboard.type('nb');
      await page.keyboard.press('Escape');
      await expect(calc.locator('.WkPopup')).toHaveCount(0);
      await expect(calc).toBeVisible();
      await expect(chosen(page)).toHaveCount(0);
      await expect(page.getByText(setText.notKnown)).toHaveCount(0);
      await row(page, 1).focus();
    }
  }
});

test('after every action in the calculator the next key is still the calculator\'s (#720 N1)', async ({ page, appUrl }) => {
  test.slow();
  await open(page, appUrl, [SAT_CHOICE]);
  await opener(page).click();
  const calc = panel(page);
  const wk = (name: string, scope: Locator = calc) => scope.locator(`[data-part="${name}"]`);
  const line = (number: number) => calc.locator('.WkRow').nth(number - 1);
  const choice = (name: string) => calc.getByRole('menu').getByText(name, { exact: true });
  const byKey = async (target: Locator, key = 'Enter') => { await target.focus(); await page.keyboard.press(key); };
  const at = () => page.evaluate(() => {
    const active = document.activeElement;
    return { inside: !!active?.closest('.CalcPanel'), field: !!active?.closest('.MathField'), cell: active instanceof HTMLInputElement && active.matches('.WkCell') ? active.value : null };
  });
  /** The keys of "I don't know" and of choice B, pressed at once after an action: they answer nothing, and the focus is in the calculator. */
  const untouched = async (after: string) => {
    await page.keyboard.type('nb');
    await expect(chosen(page), after).toHaveCount(0);
    await expect(page.locator('.TrainerVerdict'), after).toHaveCount(0);
    await expect(page.getByText(setText.notKnown), after).toHaveCount(0);
    const now = await at();
    expect(now.inside, after).toBe(true);
    // The letters went into a row or a cell: they come out again.
    if (now.field || now.cell?.endsWith('nb')) for (const key of ['Backspace', 'Backspace']) await page.keyboard.press(key);
  };
  /** A new row at the end with `text` in it. */
  const write = async (text: string) => {
    await calc.locator('.MathField__box').last().focus();
    await page.keyboard.press('End');
    await page.keyboard.press('Enter');
    await page.keyboard.type(text);
  };
  const rowMenu = wk('menu', calc.locator('.WkRow'));
  const mainMenu = wk('menu', calc.locator('.WkBar'));
  const outsidePopup = calc.locator('.Wk__graph canvas');

  // A row's menu: its table of values on and off, and put away with Escape and with a press beside it.
  await page.keyboard.type('x^2');
  await untouched('typing');
  await rowMenu.click();
  await choice(words.table).click();
  await untouched('Table, pointer');
  await expect(calc.locator('.WkValues')).toHaveCount(1);
  await byKey(rowMenu);
  await page.keyboard.press('Enter');
  await untouched('Table, keys');
  await expect(calc.locator('.WkValues')).toHaveCount(0);
  await rowMenu.click();
  await page.keyboard.press('Escape');
  await untouched('row menu, Escape');
  await byKey(rowMenu);
  await page.keyboard.press('Escape');
  await untouched('row menu by key, Escape');
  await rowMenu.click();
  await outsidePopup.click({ position: { x: 10, y: 10 } });
  await untouched('row menu, a press beside it');
  await expect(calc.getByRole('menu')).toHaveCount(0);

  // The letters a row lacks, one and all.
  await write('2a+1');
  await calc.locator('.WkChip[data-offer="a"]').click();
  await untouched('a chip, pointer');
  await write('3c+d');
  await byKey(wk('all'));
  await untouched('all chips, key');
  await write('u+v');
  await byKey(calc.locator('.WkChip[data-offer="u"]'));
  await untouched('a chip, key');
  await wk('all').or(calc.locator('.WkChip[data-offer="v"]')).first().click();
  await untouched('the last chip, pointer');
  await expect(calc.locator('.WkChip')).toHaveCount(0);

  // A slider: moved, and an end of it typed.
  const slider = calc.getByRole('slider', { name: 'a', exact: true });
  await byKey(slider, 'ArrowRight');
  await untouched('slider, key');
  await slider.click({ position: { x: 12, y: 8 } });
  await untouched('slider, pointer');
  await calc.getByRole('button', { name: wt('sliderTo', { name: 'a' }), exact: true }).click();
  await page.keyboard.type('20');
  await page.keyboard.press('Enter');
  await untouched('slider end, Enter');
  await byKey(calc.getByRole('button', { name: wt('sliderFrom', { name: 'a' }), exact: true }));
  await page.keyboard.type('-20');
  await page.keyboard.press('Enter');
  await untouched('slider end by key, Enter');

  // A curve hidden and shown, a number as a fraction, the range of a path.
  await wk('dot', line(1)).click();
  await untouched('dot, pointer');
  await byKey(wk('dot', line(1)));
  await untouched('dot, key');
  await write('3*0.25');
  await calc.locator('.WkResult').last().click();
  await untouched('fraction, pointer');
  await byKey(calc.locator('.WkResult').last());
  await untouched('fraction, key');
  await write('(cos(t), sin(t))');
  await wk('range').click();
  await untouched('range, pointer');
  await write('(t, t^2)');
  await byKey(wk('range'));
  await untouched('range, key');
  await expect(wk('range')).toHaveCount(0);

  // A row taken away: with its cross, from its menu, with Backspace; and brought back with Undo and with Ctrl+Z.
  const rows = () => calc.locator('.WkRow').count();
  let count = await rows();
  await wk('delete').click();
  await untouched('cross, pointer');
  expect(await rows()).toBe(count -= 1);
  await wk('delete').click();
  await wk('undo').click();
  await untouched('Undo, pointer');
  expect(await rows()).toBe(count);
  await byKey(wk('delete'));
  await untouched('cross, key');
  expect(await rows()).toBe(count -= 1);
  await wk('delete').click();
  await byKey(wk('undo'));
  await untouched('Undo, key');
  expect(await rows()).toBe(count);
  await wk('delete').click();
  await page.keyboard.press('Control+z');
  await untouched('Ctrl+Z');
  expect(await rows()).toBe(count);
  await calc.locator('.MathField__box').first().focus();
  await rowMenu.click();
  await choice(words.remove).click();
  await untouched('Delete, pointer');
  expect(await rows()).toBe(count -= 1);
  await write('x^3');
  await byKey(rowMenu);
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await untouched('Delete, keys');
  expect(await rows()).toBe(count);
  await write('');
  await page.keyboard.press('Backspace');
  await untouched('Backspace in an empty row');
  expect(await rows()).toBe(count);

  // The plus: a row, a table, and put away.
  // Keep a curve on screen for the clicks beside the menus. The last deleted curve's graph goes away on a timer.
  await write('y=x');
  await expect(outsidePopup).toBeVisible();
  await wk('add').click();
  await choice(words.expression).click();
  await untouched('Expression, pointer');
  await byKey(wk('add'));
  await page.keyboard.press('Enter');
  await untouched('Expression, keys');
  await wk('add').click();
  await page.keyboard.press('Escape');
  await untouched('plus, Escape');
  await byKey(wk('add'));
  await page.keyboard.press('Escape');
  await untouched('plus by key, Escape');
  await wk('add').click();
  await outsidePopup.click({ position: { x: 10, y: 10 } });
  await untouched('plus, a press beside it');
  await expect(calc.getByRole('menu')).toHaveCount(0);
  await wk('add').click();
  await choice(words.table).click();
  await untouched('Table, pointer');
  for (const cell of ['1', '2', '2', '4', '3', '7']) { await page.keyboard.type(cell); await page.keyboard.press('Enter'); }
  await untouched('table, Enter');
  await byKey(wk('add'));
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await untouched('Table, keys');

  // A table: its fit chosen and taken away, its points hidden, the table itself deleted.
  const table = calc.locator('.WkRow--table').first();
  await wk('fit', table).click();
  await choice(words.linear).click();
  await untouched('Line, pointer');
  await expect(wk('equation', table)).toBeVisible();
  await byKey(wk('fit', table));
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await untouched('Parabola, keys');
  await wk('fit', table).click();
  await choice(words.noFit).click();
  await untouched('None, pointer');
  await wk('fit', table).click();
  await page.keyboard.press('Escape');
  await untouched('fit menu, Escape');
  await byKey(wk('fit', table));
  await page.keyboard.press('Escape');
  await untouched('fit menu by key, Escape');
  await wk('fit', table).click();
  await outsidePopup.click({ position: { x: 10, y: 10 } });
  await untouched('fit menu, a press beside it');
  await wk('dot', table).click();
  await untouched('points, pointer');
  await byKey(wk('dot', table));
  await untouched('points, key');
  const empty = calc.locator('.WkRow--table').last();
  await empty.locator('.WkTable__cell').first().focus();
  await byKey(wk('delete', empty));
  await untouched('table cross, key');
  await expect(calc.locator('.WkRow--table')).toHaveCount(1);
  await table.locator('.WkTable__cell').first().focus();
  await wk('delete', table).click();
  await wk('undo').click();
  await untouched('table back, pointer');
  await expect(calc.locator('.WkRow--table')).toHaveCount(1);
  await table.locator('.WkTable__cell').first().focus();
  await wk('delete', table).click();
  await untouched('table cross, pointer');
  await expect(calc.locator('.WkRow--table')).toHaveCount(0);
  await write('y=x');

  // The keypad: shown, a key of it, another page of it, put away.
  await wk('keypad').click();
  await untouched('keypad, pointer');
  await calc.locator('.WkKey[data-key="digit-7"]').click();
  await untouched('a key of the keypad');
  await calc.locator('.WkKey[data-key="page-functions"]').click();
  await untouched('functions page');
  await calc.locator('.WkKey[data-key="page-letters"]').click();
  await untouched('letters page');
  await byKey(wk('keypad'));
  await untouched('keypad, key');
  await expect(calc.locator('.WkPad')).toHaveCount(0);

  // The menu: the angle, the view that shows all, put away, and Clear.
  await mainMenu.click();
  await calc.getByRole('radio', { name: words.degrees, exact: true }).click();
  await untouched('Degrees, pointer');
  await byKey(calc.getByRole('radio', { name: words.radians, exact: true }));
  await untouched('Radians, key');
  await page.keyboard.press('Escape');
  await untouched('menu, Escape');
  await byKey(mainMenu);
  await page.keyboard.press('Escape');
  await untouched('menu by key, Escape');
  await mainMenu.click();
  await outsidePopup.click({ position: { x: 10, y: 10 } });
  await untouched('menu, a press beside it');
  await mainMenu.click();
  await wk('zoom').click();
  await untouched('Zoom to fit, pointer');
  await byKey(mainMenu);
  await byKey(wk('zoom'));
  await untouched('Zoom to fit, key');
  await mainMenu.click();
  await wk('clear').click();
  await untouched('Clear, pointer');
  await expect(calc.locator('.WkRow')).toHaveCount(1);
  await page.keyboard.type('y=x');
  await byKey(mainMenu);
  await byKey(wk('clear'));
  await untouched('Clear, key');
  await expect(calc.locator('.WkRow')).toHaveCount(1);
  await page.keyboard.type('y=x');
  await mainMenu.click();
  await wk('clear').click();
  await wk('undo').click();
  await untouched('Clear undone');
  await expect(row(page, 1)).toBeFocused();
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
  await expect(row(page, 2)).toBeFocused();
  await page.keyboard.type('1+1');
  await expect(result(page, 2)).toHaveAttribute('data-value', '2');
  await expect(result(page, 1)).toHaveAttribute('data-value', '42');

  // It is under one key of this device, and in no record of the log.
  const kept = JSON.parse(await page.evaluate(key => localStorage.getItem(key), KEY) ?? 'null') as { expressions: { text: string }[] };
  expect(kept.expressions.map(({ text }) => text)).toEqual(['7*6', '1+1']);
  const records = await log(page);
  expect(records).not.toBe('');
  expect(records).not.toContain('7*6');
  expect(records).not.toMatch(/calculator/i);
});

test('a fresh question starts typing after the saved rows when the Trainer calculator is reopened by key', async ({ page, appUrl }) => {
  await open(page, appUrl, [SAT, SAT_CHOICE]);
  await page.keyboard.press('k');
  await expect(row(page, 1)).toBeFocused();
  await page.keyboard.type('k');
  await page.keyboard.press('Enter');
  await page.keyboard.type('(17-5)/3');
  await page.keyboard.press('Enter');
  await page.keyboard.type('7*8');
  await expect(result(page, 2)).toHaveAttribute('data-value', '4');
  await expect(result(page, 3)).toHaveAttribute('data-value', '56');
  await page.keyboard.press('Escape');
  await expect(panel(page)).toHaveCount(0);

  await page.getByLabel(setText.answer, { exact: true }).fill('4');
  await page.waitForTimeout(SETTLE);
  await page.getByRole('button', { name: setText.check, exact: true }).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  await page.waitForTimeout(SETTLE);
  await page.locator('.TrainerButton--primary').click();
  await expect(heading(page, 2)).toBeFocused();

  await opener(page).click();
  await expect(row(page, 4)).toBeFocused();
  await page.keyboard.type('k');
  await page.keyboard.press('Enter');
  await page.keyboard.type('(37-2)/5');
  await expect(result(page, 5)).toHaveAttribute('data-value', '7');
});

test('Escape in a Trainer slider end cancels the edit and keeps the next key in the row', async ({ page, appUrl, shot }) => {
  await open(page, appUrl, [SAT_CHOICE]);
  await opener(page).click();
  await page.keyboard.type('y=ax');
  await panel(page).locator('.WkRow').first().locator('[data-offer="a"]').click();
  await panel(page).getByRole('button', { name: /from/ }).click();
  await page.keyboard.press('Control+a');
  await page.keyboard.type('9');
  await page.keyboard.press('Escape');
  await expect(panel(page)).toBeVisible();
  await expect(row(page, 2)).toBeFocused();
  await shot('trainer-slider-cancelled', 'viewport');
  await page.keyboard.press('n');
  await expect(panel(page)).toBeVisible();
  await expect(chosen(page)).toHaveCount(0);
  await expect(page.locator('.TrainerVerdict')).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(panel(page)).toHaveCount(0);
});
