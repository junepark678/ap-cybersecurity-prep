import type { Browser, Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow, measure } from './harness.ts';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { calculatorText as words, ct } from '../src/text/calculator.ts';
import { calculatorLabText as lab } from '../src/text/calculator-lab.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The calculator workspace of #347 (ADR 0004) in the built app, over HTTP in Chromium and WebKit. It runs on the
 * calculator lab (dist/gallery-calculator.html, development builds): the shipped workspace alone, and mounted in the
 * real exam frame through the same tool hook the sitting uses, under a policy the lab chooses. Each lab attempt keeps
 * its ADR 0004 state in local storage under its own key, standing in for the attempt's `tools.calculator` (#350 stores
 * it with the attempt). Every test starts from an empty browser profile and types its own expressions, so the data
 * is the same on every run. The last test opens a real Cybersecurity sitting, which must not change.
 */
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const DESKTOP: Viewport = { width: 1280, height: 900 };
const NARROW: Viewport = { width: 360, height: 740 };
/** A 1280×768 window at 200% zoom: half the CSS pixels at twice the device scale. */
const ZOOMED: Viewport = { width: 640, height: 384 };
const STATE_KEYS = ['angle', 'expressions', 'mode', 'tables', 'v', 'viewport'];

async function openLab(page: Page, appUrl: string, query = '', viewport: Viewport = DESKTOP) {
  await page.setViewportSize(viewport);
  await page.goto(new URL(`gallery-calculator.html${query}`, appUrl).href);
  await expect(page.locator('.Calc, #lab-off, .ExamFrame').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

const workspace = (page: Page, attempt = 'A') => page.locator(`#lab-${attempt}`);
const field = (scope: Locator, number: number) => scope.getByRole('textbox', { name: ct('expressionLabel', { number }), exact: true });
const row = (scope: Locator, number: number) => scope.locator('.CalcRow').nth(number - 1);
const result = (scope: Locator, number: number) => row(scope, number).locator('.CalcRow__result');
const status = (scope: Locator) => scope.getByRole('status');
const button = (scope: Locator, name: string) => scope.getByRole('button', { name, exact: true });
const key = (scope: Locator, name: string) => scope.getByRole('group', { name: /^Keypad, typing into/ }).getByRole('button', { name, exact: true });
/** A choice in the lab's own masthead (attempt, policy, view), not one of the workspace's. */
const labChoice = (page: Page, label: string) => page.locator('.CalcLab__controls .Segmented__option').filter({ hasText: new RegExp(`^${label}$`) });
const texts = (scope: Locator) => scope.locator('.CalcRow__input').evaluateAll(inputs => inputs.map(input => (input as HTMLInputElement).value));

/** What the lab stored for an attempt: the raw local storage value, parsed. */
async function stored(page: Page, attempt = 'A'): Promise<Record<string, unknown> | null> {
  return JSON.parse(await page.evaluate(key => localStorage.getItem(key), `apcy-calculator-lab:${attempt}`) ?? 'null');
}

/** Types into expression `number` and presses Enter, which records the result and moves on. */
async function commit(scope: Locator, number: number, source: string) {
  await field(scope, number).fill(source);
  await field(scope, number).press('Enter');
}

/** The name of whatever has focus, as a screen reader would start it. */
const focused = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement | null;
  if (!element) return '';
  if (element instanceof HTMLInputElement && element.type === 'radio') return `radio ${element.labels?.[0]?.textContent?.trim()}`;
  return element.getAttribute('aria-label') ?? element.textContent?.trim() ?? '';
});

/** Every control the workspace draws: buttons, expression fields and the segmented choices (their labels are the target). */
const controls = (scope: Locator) => scope.locator('button:visible, .CalcRow__input:visible, .Segmented__option:visible');

async function expectUsable(scope: Locator, viewport: Viewport) {
  const boxes = await controls(scope).evaluateAll(elements => elements.map(element => {
    const box = element.getBoundingClientRect();
    return { name: element.getAttribute('aria-label') ?? element.textContent?.trim() ?? element.className, x: box.x, width: box.width, height: box.height };
  }));
  expect(boxes.length).toBeGreaterThan(20);
  // WCAG 2.5.8: every target at least 24 by 24 CSS px; and every control inside the window, so none is cut off sideways.
  expect(boxes.filter(box => box.width < 24 || box.height < 24)).toEqual([]);
  expect(boxes.filter(box => box.x < -0.5 || box.x + box.width > viewport.width + 0.5)).toEqual([]);
}

async function zoomedPage(browser: Browser, appUrl: string, query: string) {
  const context = await browser.newContext({ viewport: ZOOMED, deviceScaleFactor: 2 });
  const page = await context.newPage();
  await page.goto(new URL(`gallery-calculator.html${query}`, appUrl).href);
  await expect(page.locator('.Calc, .ExamFrame').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => [window.innerWidth, window.devicePixelRatio])).toEqual([ZOOMED.width, 2]);
  return { page, context };
}

test.describe('the calculator workspace (#347)', () => {
  test('adds, edits, reorders, hides and deletes expressions, and stores their source text only', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await expect(calc).toHaveAttribute('aria-label', words.workspace);

    // Enter commits a row, says its result and moves on, adding a row after a filled last one.
    await commit(calc, 1, 'a=2');
    await expect(field(calc, 2)).toBeFocused();
    await expect(result(calc, 1)).toHaveText('a = 2');
    await expect(status(calc)).toHaveText('Expression 1: a = 2');
    await commit(calc, 2, 'f(x)=x^2+a');
    await commit(calc, 3, 'f(3)');
    await expect(result(calc, 3)).toHaveText('= 11');
    await expect(field(calc, 3)).toHaveAccessibleDescription('= 11');
    await expect(result(calc, 2)).toHaveText(ct('resultDefinesFunction', { name: 'f', parameter: 'x' }));

    // Add expression puts focus in the new last row.
    await button(calc, words.addExpression).click();
    await expect(field(calc, 5)).toBeFocused();
    await expect(status(calc)).toHaveText(ct('announceAdded', { number: 5 }));
    await field(calc, 5).fill('a*10');
    await expect(result(calc, 5)).toHaveText('= 20');

    // Hide keeps the definition working but hides the result.
    const toggle = button(calc, ct('showExpression', { number: 1 }));
    await expect(toggle).toHaveAttribute('aria-pressed', 'true');
    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-pressed', 'false');
    await expect(toggle).toBeFocused();
    await expect(status(calc)).toHaveText(ct('announceHidden', { number: 1 }));
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'hidden');
    await expect(result(calc, 1)).toHaveText(words.resultHidden);
    await expect(result(calc, 5)).toHaveText('= 20');
    await expect(row(calc, 4)).toHaveAttribute('data-state', 'blank');

    // An error row, then each row state together in one picture.
    await field(calc, 4).fill('2+*3');
    await expect(row(calc, 4)).toHaveAttribute('data-state', 'error');
    await field(calc, 4).blur();
    await expect(row(calc, 4).locator('.CalcRow__select')).toBeVisible();
    await shot('rows-in-each-state', calc.locator('.Calc__rows'));
    await expect(texts(calc)).resolves.toEqual(['a=2', 'f(x)=x^2+a', 'f(3)', '2+*3', 'a*10']);

    // Reorder with the buttons (focus follows the moved row's control) and with Alt+Up/Down in the field.
    await button(calc, ct('moveUp', { number: 5 })).click();
    await expect(texts(calc)).resolves.toEqual(['a=2', 'f(x)=x^2+a', 'f(3)', 'a*10', '2+*3']);
    await expect(button(calc, ct('moveUp', { number: 4 }))).toBeFocused();
    await expect(status(calc)).toHaveText(ct('announceMoved', { number: 4 }));
    await field(calc, 4).press('Alt+ArrowDown');
    await expect(texts(calc)).resolves.toEqual(['a=2', 'f(x)=x^2+a', 'f(3)', '2+*3', 'a*10']);
    await expect(field(calc, 5)).toBeFocused();
    await expect(button(calc, ct('moveUp', { number: 1 }))).toHaveAttribute('aria-disabled', 'true');
    await expect(button(calc, ct('moveDown', { number: 5 }))).toHaveAttribute('aria-disabled', 'true');

    // Edit in place: the result follows the source.
    await field(calc, 1).fill('a=5');
    await expect(result(calc, 5)).toHaveText('= 50');
    await expect(result(calc, 3)).toHaveText('= 14');

    // Delete with the button, and with Backspace in an empty row; undo brings a deleted row back.
    await button(calc, ct('deleteExpression', { number: 5 })).click();
    await expect(status(calc)).toHaveText(ct('announceDeleted', { number: 5 }));
    await expect(texts(calc)).resolves.toEqual(['a=5', 'f(x)=x^2+a', 'f(3)', '2+*3']);
    await expect(button(calc, ct('deleteExpression', { number: 4 }))).toBeFocused();
    await button(calc, words.undo).click();
    await expect(texts(calc)).resolves.toEqual(['a=5', 'f(x)=x^2+a', 'f(3)', '2+*3', 'a*10']);
    await field(calc, 5).fill('');
    await field(calc, 5).press('Backspace');
    await expect(texts(calc)).resolves.toEqual(['a=5', 'f(x)=x^2+a', 'f(3)', '2+*3']);
    await expect(field(calc, 4)).toBeFocused();

    // Only the ADR 0004 shape is stored: source text, ids and visibility, never a result or the history.
    const state = await stored(page);
    expect(Object.keys(state!).sort()).toEqual(STATE_KEYS);
    expect(state).toEqual({
      v: 1, angle: 'radians', mode: 'scientific', viewport: null, tables: [],
      expressions: [
        { id: 'e1', text: 'a=5', visible: false }, { id: 'e2', text: 'f(x)=x^2+a', visible: true },
        { id: 'e3', text: 'f(3)', visible: true }, { id: 'e4', text: '2+*3', visible: true }
      ]
    });
    expect(JSON.stringify(state)).not.toContain('14');
  });

  test('marks an error span, selects it for correction and recovers', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await field(calc, 1).fill('2+*3');
    const input = field(calc, 1);
    await expect(input).toHaveAttribute('aria-invalid', 'true');
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'error');
    await expect(result(calc, 1)).toContainText(words.errorSyntax);
    await expect(input).toHaveAccessibleDescription(`${words.errorSyntax}. Unexpected '*'. ${ct('problemAtCharacter', { start: 3 })}`);
    await expect(row(calc, 1).locator('.CalcRow__mark')).toHaveText('*');
    await expect(calc).toHaveAttribute('data-failures', '1');
    await shot('error-row', row(calc, 1));

    // Select puts the span in the field, selected; typing over it fixes the row.
    await button(calc, ct('selectProblem', { number: 1 })).click();
    await expect(input).toBeFocused();
    expect(await input.evaluate(element => [(element as HTMLInputElement).selectionStart, (element as HTMLInputElement).selectionEnd])).toEqual([2, 3]);
    await page.keyboard.type('-');
    await expect(input).toHaveValue('2+-3');
    await expect(input).not.toHaveAttribute('aria-invalid', 'true');
    await expect(result(calc, 1)).toHaveText('= -1');
    await expect(calc).toHaveAttribute('data-failures', '0');

    // A domain error and an unfinished expression recover the same way.
    await input.fill('sqrt(-4)');
    await expect(result(calc, 1)).toContainText(words.errorInvalidDomain);
    await input.fill('sqrt(4)');
    await expect(result(calc, 1)).toHaveText('= 2');
    await input.fill('1+(');
    await expect(row(calc, 1).locator('.CalcRow__mark--point')).toBeAttached();
    await expect(input).toHaveAccessibleDescription(new RegExp(words.problemAtEnd.replace('.', '\\.')));
    await input.press('End');
    await page.keyboard.type('2)');
    await expect(result(calc, 1)).toHaveText('= 3');
  });

  test('switches the angle unit and the allowed modes, keeping every expression; the graph slot mounts in graphing mode', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, 'sin(30)');
    await commit(calc, 2, 'asin(1)');
    await expect(result(calc, 1)).toHaveText('= -0.988031624093');
    await expect(result(calc, 2)).toHaveText('= 1.57079632679');

    const degrees = calc.getByRole('radio', { name: words.degrees, exact: true });
    await expect(calc.getByRole('radio', { name: words.radians, exact: true })).toBeChecked();
    await calc.locator('.Segmented__option', { hasText: words.degrees }).click();
    await expect(degrees).toBeChecked();
    await expect(result(calc, 1)).toHaveText('= 0.5');
    await expect(result(calc, 2)).toHaveText('= 90');
    await expect(status(calc)).toHaveText(ct('announceAngle', { unit: words.degrees }));
    await expect(calc).toHaveAttribute('data-angle', 'degrees');
    expect((await stored(page))!.angle).toBe('degrees');
    await shot('angle-toggle-degrees', calc.locator('.Calc__toolbar'));

    // The angle change is an undo step.
    await button(calc, words.undo).click();
    await expect(result(calc, 1)).toHaveText('= -0.988031624093');
    await button(calc, words.redo).click();
    await expect(result(calc, 1)).toHaveText('= 0.5');

    // Switchable: scientific and graphing, the expressions kept; the graph slot only in graphing mode.
    const before = await texts(calc);
    await expect(calc.locator('.Calc__graph')).toHaveCount(0);
    await calc.locator('.Segmented__option', { hasText: words.modeGraphing }).click();
    await expect(calc).toHaveAttribute('data-mode', 'graphing');
    await expect(status(calc)).toHaveText(ct('announceMode', { mode: words.modeGraphing }));
    await expect(calc.getByRole('region', { name: words.graph })).toContainText(lab.graphSlot);
    await expect(texts(calc)).resolves.toEqual(before);
    await expect(result(calc, 1)).toHaveText('= 0.5');
    await shot('graphing-mode-slot', calc);
    await calc.locator('.Segmented__option', { hasText: words.modeScientific }).click();
    await expect(calc.locator('.Calc__graph')).toHaveCount(0);
    await expect(texts(calc)).resolves.toEqual(before);

    // A module that allows one mode has no mode choice; the expressions and the angle unit survive the policy change.
    for (const [policy, mode] of [[lab.policyScientific, 'scientific'], [lab.policyGraphing, 'graphing'], [lab.policySwitchable, 'graphing']] as const) {
      await labChoice(page, policy).click();
      await expect(workspace(page)).toHaveAttribute('data-mode', mode);
      await expect(texts(workspace(page))).resolves.toEqual(before);
      await expect(workspace(page)).toHaveAttribute('data-angle', 'degrees');
      await expect(workspace(page).getByRole('radio', { name: words.modeGraphing })).toHaveCount(policy === lab.policySwitchable ? 1 : 0);
    }

    // Clear all leaves one empty row, keeps the angle unit, and undo brings everything back.
    await button(workspace(page), words.clearAll).click();
    await expect(texts(workspace(page))).resolves.toEqual(['']);
    await expect(field(workspace(page), 1)).toBeFocused();
    await expect(status(workspace(page))).toHaveText(words.announceCleared);
    await field(workspace(page), 1).press('Control+z');
    await expect(texts(workspace(page))).resolves.toEqual(before);
    await expect(status(workspace(page))).toHaveText(words.announceUndo);
    await field(workspace(page), 1).press('Control+Shift+z');
    await expect(texts(workspace(page))).resolves.toEqual(['']);
    await expect(status(workspace(page))).toHaveText(words.announceRedo);
  });

  test('the keypad types at the caret by pointer and by keyboard, and names the expression it types into', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    const keypad = calc.getByRole('group', { name: ct('keypadTarget', { number: 1 }) });
    await expect(keypad).toHaveAccessibleDescription(words.keypadHint);
    await expect(keypad.getByRole('button')).toHaveCount(45);
    for (const name of ['sine', 'square root', 'nth root', 'pi', 'divide', 'times', 'delete back', 'next expression', '7']) {
      await expect(key(calc, name)).toBeVisible();
    }
    await shot('keypad', calc.locator('.Calc__keypadArea'));

    // Pointer presses leave focus in the field and type at its caret.
    const input = field(calc, 1);
    await input.fill('23');
    await input.press('ArrowLeft');
    await key(calc, 'plus').click();
    await expect(input).toBeFocused();
    await expect(input).toHaveValue('2+3');
    expect(await input.evaluate(element => (element as HTMLInputElement).selectionStart)).toBe(2);
    await key(calc, 'move right').click();
    await key(calc, 'times').click();
    await key(calc, 'square root').click();
    await key(calc, '9').click();
    await key(calc, 'move right').click();
    await expect(input).toHaveValue('2+3*sqrt(9)');
    await expect(result(calc, 1)).toHaveText('= 11');
    // Selecting text and pressing a function wraps it.
    await input.evaluate(element => (element as HTMLInputElement).setSelectionRange(0, 3));
    await key(calc, 'absolute value').click();
    await expect(input).toHaveValue('abs(2+3)*sqrt(9)');
    await key(calc, 'delete back').click();
    await expect(input).toHaveValue('abs(2+3*sqrt(9)');
    await key(calc, 'next expression').click();
    await expect(field(calc, 2)).toBeFocused();
    await expect(calc.getByRole('group', { name: ct('keypadTarget', { number: 2 }) })).toBeVisible();

    // From the keyboard the keypad is one Tab stop; arrows move, Enter types and focus stays on the key.
    await field(calc, 2).fill('1');
    await field(calc, 2).press('End');
    await key(calc, '7').focus();
    await page.keyboard.press('ArrowRight');
    await expect(key(calc, '8')).toBeFocused();
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('ArrowRight');
    await expect(key(calc, 'times')).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(key(calc, 'times')).toBeFocused();
    await expect(field(calc, 2)).toHaveValue('1*');
    await expect(status(calc)).toHaveText(ct('announceTyped', { number: 2, text: '1*' }));
    await page.keyboard.press('ArrowUp');
    await expect(key(calc, 'divide')).toBeFocused();
    await page.keyboard.press('Home');
    await expect(key(calc, 'sine')).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await page.keyboard.press('ArrowDown');
    await expect(key(calc, 'natural logarithm')).toBeFocused();
    for (let step = 0; step < 3; step += 1) await page.keyboard.press('ArrowRight');
    await expect(key(calc, 'x')).toBeFocused();
    // Right from the function block's last column goes on into the number block.
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('ArrowRight');
    await expect(key(calc, '5')).toBeFocused();
    await page.keyboard.press(' ');
    await expect(field(calc, 2)).toHaveValue('1*5');
    expect(await calc.locator('.Key[tabindex="0"]').count()).toBe(1);
    // The keypad can be folded away.
    await button(calc, words.keypad).click();
    await expect(button(calc, words.keypad)).toHaveAttribute('aria-expanded', 'false');
    await expect(calc.locator('.Keypad')).toHaveCount(0);
  });

  test('history records committed results, adds one back as an expression and clears', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, '6*7');
    await commit(calc, 2, 'r=2');
    await commit(calc, 3, 'pi r^2');
    await commit(calc, 4, '1/0');
    const disclosure = calc.getByRole('button', { name: ct('historyCount', { count: 3 }) });
    await expect(disclosure).toHaveAttribute('aria-expanded', 'false');
    await disclosure.click();
    await expect(disclosure).toHaveAttribute('aria-expanded', 'true');
    const entries = calc.locator('#lab-A-history').getByRole('button', { name: /^Reuse / });
    await expect(entries).toHaveCount(3);
    await expect(entries.nth(0)).toHaveAccessibleName(ct('historyReuse', { text: 'pi r^2', result: '= 12.5663706144' }));
    await expect(entries.nth(2)).toHaveAccessibleName(ct('historyReuse', { text: '6*7', result: '= 42' }));
    await shot('history', calc.locator('.CalcHistory'));

    await field(calc, 1).focus();
    await entries.nth(2).click();
    await expect(texts(calc)).resolves.toEqual(['6*7', '6*7', 'r=2', 'pi r^2', '1/0', '']);
    await expect(status(calc)).toHaveText(ct('announceHistoryAdded', { number: 2 }));
    await button(calc, words.historyClear).click();
    await expect(calc.getByRole('button', { name: ct('historyCount', { count: 0 }) })).toBeVisible();
    await expect(calc.locator('#lab-A-history')).toContainText(words.historyEmpty);
    await expect(texts(calc)).resolves.toEqual(['6*7', '6*7', 'r=2', 'pi r^2', '1/0', '']);
    // History never reaches the stored state.
    expect(JSON.stringify(await stored(page))).not.toContain('12.566');
  });

  test('screen-reader names, keyboard focus order and row keys', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, '1+1');
    await expect(calc.getByRole('group', { name: words.controls })).toBeVisible();
    await expect(calc.getByRole('list', { name: words.expressions })).toBeVisible();
    await expect(calc.getByRole('group', { name: words.mode, exact: true })).toBeVisible();
    await expect(calc.getByRole('group', { name: words.angle, exact: true })).toBeVisible();

    // Tab walks the workspace in visual order: toolbar, each row's field then its actions, Add, keypad, history.
    await page.getByRole('button', { name: lab.leave }).focus();
    const order: string[] = [];
    for (let step = 0; step < 18; step += 1) { await page.keyboard.press('Tab'); order.push(await focused(page)); }
    expect(order).toEqual([
      `radio ${words.modeScientific}`, `radio ${words.radians}`, words.undo, words.redo, words.clearAll,
      ct('expressionLabel', { number: 1 }), ct('showExpression', { number: 1 }), ct('moveUp', { number: 1 }), ct('moveDown', { number: 1 }), ct('deleteExpression', { number: 1 }),
      ct('expressionLabel', { number: 2 }), ct('showExpression', { number: 2 }), ct('moveUp', { number: 2 }), ct('moveDown', { number: 2 }), ct('deleteExpression', { number: 2 }),
      words.addExpression, words.keypad, '7'
    ]);
    await page.keyboard.press('Tab');
    expect(await focused(page)).toBe(words.historyCountOne);
    await page.keyboard.press('Shift+Tab');
    expect(await focused(page)).toBe('7');

    // Up and Down move between rows; Enter in the last filled row adds the next one.
    await field(calc, 2).focus();
    await page.keyboard.press('ArrowUp');
    await expect(field(calc, 1)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(field(calc, 2)).toBeFocused();
    await page.keyboard.type('3^3');
    await page.keyboard.press('Enter');
    await expect(field(calc, 3)).toBeFocused();
    await expect(status(calc)).toHaveText('Expression 2: = 27');

    // Undo from the keyboard covers typing as one step per burst and gives focus back to the changed row.
    await field(calc, 2).focus();
    await page.keyboard.press('Control+z');
    await expect(texts(calc)).resolves.toEqual(['1+1', '3^3']);
    await page.keyboard.press('Control+z');
    await expect(field(calc, 2)).toHaveValue('');
    await expect(field(calc, 2)).toBeFocused();
    await page.keyboard.press('Control+y');
    await expect(field(calc, 2)).toHaveValue('3^3');
  });

  test('every control stays usable at minimum size, in a narrow window and at 200% zoom', async ({ page, appUrl, browser, shot }) => {
    // The desktop window: all targets at least 24 by 24 px.
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, '2+*3');
    await commit(calc, 2, 'sqrt(2)');
    await expectUsable(calc, DESKTOP);
    await shot('desktop-workspace');

    // A 360 px window: no sideways scrolling; every control inside the window and still operable.
    await page.setViewportSize(NARROW);
    await expectNoHorizontalOverflow(page);
    await expectUsable(calc, NARROW);
    await button(calc, ct('moveDown', { number: 1 })).click();
    await expect(texts(calc)).resolves.toEqual(['sqrt(2)', '2+*3', '']);
    await key(calc, '4').click();
    await expect(field(calc, 3)).toHaveValue('4');
    await shot('narrow-360', 'viewport');
    await calc.locator('.Calc__keypadArea').scrollIntoViewIfNeeded();
    await shot('narrow-360-keypad', 'viewport');

    // 200% zoom of a 1280×768 window, with the state just typed (the lab attempt is per browser profile, so retype).
    const zoomed = await zoomedPage(browser, appUrl, '');
    const z = workspace(zoomed.page);
    await commit(z, 1, '2+*3');
    await commit(z, 2, 'sqrt(2)');
    await expectNoHorizontalOverflow(zoomed.page);
    await expectUsable(z, ZOOMED);
    await shot('zoom-200', zoomed.page.locator('.CalcLab'));
    // Keyboard reaches the keypad and History at 200%.
    await field(z, 3).focus();
    await key(z, '7').focus();
    await zoomed.page.keyboard.press('Enter');
    await expect(field(z, 3)).toHaveValue('7');
    await zoomed.context.close();
  });

  test('leaving and reopening keeps each attempt as it was, and attempts never share a state', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    let calc = workspace(page, 'A');
    await commit(calc, 1, 'k=3');
    await commit(calc, 2, 'k^2');
    await calc.locator('.Segmented__option', { hasText: words.degrees }).click();
    await button(calc, ct('showExpression', { number: 1 })).click();
    const rowsA = await texts(calc);
    const storedA = await stored(page, 'A');
    expect(storedA).toMatchObject({ angle: 'degrees', expressions: [{ text: 'k=3', visible: false }, { text: 'k^2', visible: true }, { text: '' }] });

    // Leave: the workspace unmounts, nothing is written; reopen: the same rows, angle, visibility and history.
    await page.getByRole('button', { name: lab.leave }).click();
    await expect(page.locator('#lab-left')).toHaveText(lab.left);
    await expect(page.locator('.Calc')).toHaveCount(0);
    expect(await stored(page, 'A')).toEqual(storedA);
    await page.getByRole('button', { name: lab.reopen }).click();
    calc = workspace(page, 'A');
    await expect(texts(calc)).resolves.toEqual(rowsA);
    await expect(result(calc, 2)).toHaveText('= 9');
    await expect(calc).toHaveAttribute('data-angle', 'degrees');
    await expect(button(calc, ct('showExpression', { number: 1 }))).toHaveAttribute('aria-pressed', 'false');
    await expect(calc.getByRole('button', { name: ct('historyCount', { count: 2 }) })).toBeVisible();
    expect(await stored(page, 'A')).toEqual(storedA);

    // Attempt B starts empty and its typing never reaches A.
    await labChoice(page, lab.attemptB).click();
    const calcB = workspace(page, 'B');
    await expect(texts(calcB)).resolves.toEqual(['']);
    await expect(calcB).toHaveAttribute('data-angle', 'radians');
    await expect(page.locator('#lab-stored')).toHaveText(lab.nothingStored);
    await commit(calcB, 1, 'k=100');
    expect((await stored(page, 'B'))!.expressions).toEqual([{ id: 'e1', text: 'k=100', visible: true }, { id: 'e2', text: '', visible: true }]);
    expect(await stored(page, 'A')).toEqual(storedA);
    await labChoice(page, lab.attemptA).click();
    await expect(texts(workspace(page, 'A'))).resolves.toEqual(rowsA);
    await expect(result(workspace(page, 'A'), 2)).toHaveText('= 9');

    // A reload rebuilds A from its stored source text alone; history was never stored, so it starts empty.
    await page.reload();
    await page.evaluate(() => document.fonts.ready);
    calc = workspace(page, 'A');
    await expect(texts(calc)).resolves.toEqual(rowsA);
    await expect(result(calc, 2)).toHaveText('= 9');
    await expect(calc).toHaveAttribute('data-angle', 'degrees');
    await expect(calc.getByRole('button', { name: ct('historyCount', { count: 0 }) })).toBeVisible();
    expect(await stored(page, 'A')).toEqual(storedA);
    expect((await stored(page, 'B'))!.expressions).toEqual([{ id: 'e1', text: 'k=100', visible: true }, { id: 'e2', text: '', visible: true }]);
    await shot('reopened-attempt-a', calc);
  });

  test('a stored state of another version opens empty with a notice', async ({ page, appUrl, shot }) => {
    await page.addInitScript(() => {
      if (sessionStorage.getItem('seeded')) return;
      localStorage.setItem('apcy-calculator-lab:A', JSON.stringify({ v: 2, angle: 'degrees', expressions: [{ id: 'e1', text: 'old', visible: true }] }));
      sessionStorage.setItem('seeded', '1');
    });
    await openLab(page, appUrl);
    const calc = workspace(page);
    const notice = calc.getByRole('note');
    await expect(notice).toContainText(words.resetNotice);
    await expect(texts(calc)).resolves.toEqual(['']);
    await shot('reset-notice', calc.locator('.Calc__notice'));
    await notice.getByRole('button', { name: words.dismiss }).click();
    await expect(calc.getByRole('note')).toHaveCount(0);
  });
});

test.describe('the Calculator tool in the exam frame (#347)', () => {
  test('appears only where the module policy allows it, opens a labelled panel and returns focus on close', async ({ page, appUrl, browser, shot }) => {
    await openLab(page, appUrl, '?view=frame&policy=off');
    const tools = page.locator('.ExamFrame__zone--right .ToolButton');
    await expect(tools).toHaveText([text.annotate, text.more]);
    await expect(page.getByRole('button', { name: words.calculator })).toHaveCount(0);

    await openLab(page, appUrl, '?view=frame&policy=scientific');
    await expect(tools).toHaveText([words.calculator, text.annotate, text.more]);
    const opener = page.getByRole('button', { name: words.calculator, exact: true });
    await expect(opener).toHaveAttribute('aria-haspopup', 'dialog');
    await expect(opener).toHaveAttribute('aria-expanded', 'false');
    // The label sits left of Annotate without touching it.
    const [calculatorBox, annotateBox] = [await measure(opener.locator('.ToolButton__label')), await measure(page.locator('.ExamFrame__tool--annotate .ToolButton__label'))];
    expect(calculatorBox.x + calculatorBox.width).toBeLessThan(annotateBox.x - 4);

    await opener.click();
    const panel = page.getByRole('dialog', { name: words.calculator });
    await expect(panel).toBeVisible();
    await expect(opener).toHaveAttribute('aria-expanded', 'true');
    await expect(page.locator('.ExamFrame__toolPanel')).toHaveAttribute('data-region', 'calculator');
    const inside = field(panel, 1);
    await expect(inside).toBeFocused();
    await commit(panel, 1, '2^10');
    await expect(result(panel, 1)).toHaveText('= 1024');
    // The content band narrows instead of being covered.
    const [content, dock] = [await measure(page.locator('.ExamFrame__content')), await measure(page.locator('.ExamFrame__toolPanel'))];
    expect(content.x + content.width).toBeLessThanOrEqual(dock.x + 0.5);
    await expectNoHorizontalOverflow(page);
    await shot('frame-panel-open', 'viewport');

    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    await expect(opener).toBeFocused();
    await opener.click();
    await expect(texts(page.getByRole('dialog', { name: words.calculator }))).resolves.toEqual(['2^10', '']);
    await page.getByRole('button', { name: words.closeCalculator }).click();
    await expect(opener).toBeFocused();
    await expect(page.locator('.ExamFrame__toolPanel')).toHaveCount(0);

    // 200% zoom: the panel fits beside the header tools and its controls stay usable.
    const zoomed = await zoomedPage(browser, appUrl, '?view=frame&policy=scientific');
    await zoomed.page.getByRole('button', { name: words.calculator, exact: true }).click();
    const zoomedPanel = zoomed.page.getByRole('dialog', { name: words.calculator });
    await expect(field(zoomedPanel, 1)).toBeFocused();
    await expectNoHorizontalOverflow(zoomed.page);
    await expectUsable(zoomedPanel, ZOOMED);
    await shot('frame-zoom-200', zoomed.page.locator('.ExamFrame'));
    await zoomed.context.close();
  });
});

test('a Cybersecurity sitting draws no Calculator tool and keeps its stored record unchanged (DEC-15)', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await seedSitting(page, sittingRecord({ id: 'e2e-calc' }));
  await page.goto(appUrl);
  await resumeFromHome(page, 'e2e-calc');
  await expect(page.locator('.ExamFrame')).toBeVisible();
  const tools = page.locator('.ExamFrame__zone--right .ToolButton');
  await expect(tools).toHaveText([text.annotate, text.more]);
  await expect(page.getByRole('button', { name: words.calculator })).toHaveCount(0);
  await expect(page.locator('.ExamFrame__toolPanel, .Calc, [data-region="calculator"]')).toHaveCount(0);
  // The header tools keep their axes: More 56 px and Annotate 112 px from the right edge.
  const width = await page.evaluate(() => document.documentElement.clientWidth);
  const centre = async (selector: string) => { const box = await measure(page.locator(selector)); return width - (box.x + box.width / 2); };
  expect(Math.abs(await centre('.ExamFrame__tool--annotate .ToolButton__label') - 112)).toBeLessThan(1);
  expect(Math.abs(await centre('.ExamFrame__tool--more .ToolButton__label') - 56)).toBeLessThan(1);
  // Ordinary navigation still works and the stored record carries no calculator state.
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
  const record = JSON.stringify(await storedRecord(page, 'e2e-calc'));
  expect(record).not.toMatch(/calculator|"tools"/);
  await shot('cybersecurity-sitting-header', page.locator('.ExamFrame__header'));
});
