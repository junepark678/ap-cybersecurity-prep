import type { Browser, Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow, measure, pressCode } from './harness.ts';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { calculatorText as words, ct } from '../src/text/calculator.ts';
import { calculatorLabText as lab } from '../src/text/calculator-lab.ts';
import { graphText as graphWords } from '../src/text/graph.ts';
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
/** The workspace's own announcer, not the graph's status lines inside it. */
const status = (scope: Locator) => scope.locator(':scope > [role="status"]');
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

/** What the held message channels report (see `holdEvaluation`). */
type Held = { hold: boolean; failNext: boolean; ran: number; closed: number; readonly held: number; release(): number };
declare global { interface Window { calculatorHold?: Held } }

/**
 * Lets a test hold the workspace's evaluation: the workspace runs each slice of a job through a message channel
 * (calculator/ui/evaluation.ts), and in this page, while `hold` is on, channels keep their messages until `release`
 * sends them. The page also counts slices that ran and schedulers closed, so a test can see that closing the workspace
 * stops a queued job at once. With `failNext` on, the next slice throws (its first clock reading does, inside the
 * slice), as a bug in the evaluator would, and `failNext` turns off. Test side only: nothing enters the bundle.
 */
async function holdEvaluation(page: Page) {
  await page.addInitScript(() => {
    type Handler = ((event: MessageEvent) => void) | null;
    const Native = window.MessageChannel;
    const waiting: (() => void)[] = [];
    const control: Held = {
      hold: false, failNext: false, ran: 0, closed: 0,
      get held() { return waiting.length; },
      release() { control.hold = false; const sends = waiting.splice(0); for (const send of sends) send(); return sends.length; }
    };
    window.calculatorHold = control;
    let inSlice = false;
    const clock = performance.now.bind(performance);
    performance.now = () => {
      if (inSlice && control.failNext) { control.failNext = false; throw new Error('simulated slice failure'); }
      return clock();
    };
    window.MessageChannel = class {
      readonly port1: { onmessage: Handler; close(): void };
      readonly port2: { postMessage(message: unknown): void; close(): void };
      constructor() {
        const channel = new Native();
        let handler: Handler = null;
        this.port1 = {
          get onmessage() { return handler; },
          set onmessage(value: Handler) {
            handler = value;
            channel.port1.onmessage = value ? event => {
              control.ran += 1;
              inSlice = true;
              try { value(event); } finally { inSlice = false; }
            } : null;
          },
          close() { control.closed += 1; channel.port1.close(); }
        };
        this.port2 = {
          postMessage(message: unknown) {
            if (control.hold) waiting.push(() => channel.port2.postMessage(message)); else channel.port2.postMessage(message);
          },
          close() { channel.port2.close(); }
        };
      }
    } as unknown as typeof MessageChannel;
  });
}
const hold = (page: Page) => page.evaluate(() => { window.calculatorHold!.hold = true; });
const release = (page: Page) => page.evaluate(() => window.calculatorHold!.release());
const held = (page: Page) => page.evaluate(() => window.calculatorHold!.held);
const failNextSlice = (page: Page) => page.evaluate(() => { window.calculatorHold!.failNext = true; });

/** How a test takes the workspace away: the lab's Leave, the lab's policy Off, or Escape in the frame's panel. */
type Removal = 'leave' | 'policy-off' | 'escape';

/**
 * Removes the workspace while a job is queued and nothing of it has run, then sends every held slice before Preact's
 * after-paint work can run (Preact renders in a microtask after the event). Returns whether a job was queued, how many
 * schedulers had closed by then, how many slices ran after the removal, and how many workspaces are left.
 */
const removeWhileQueued = (page: Page, removal: Removal) => page.evaluate(async ({ removal, leave }) => {
  const control = window.calculatorHold!;
  const before = { ran: control.ran, closed: control.closed, held: control.held };
  if (removal === 'leave') Array.from(document.querySelectorAll('button')).find(button => button.textContent?.trim() === leave)!.click();
  else if (removal === 'policy-off') document.querySelector<HTMLInputElement>('input[name="lab-policy"][value="off"]')!.click();
  else document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }));
  await Promise.resolve();
  const closed = control.closed - before.closed;
  control.release();
  await new Promise(resolve => setTimeout(resolve, 100));
  return { queued: before.held > 0, closed, ran: control.ran - before.ran, workspaces: document.querySelectorAll('.Calc').length };
}, { removal, leave: lab.leave });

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

  test('switches the angle unit and the allowed modes, keeping every expression; the graph mounts in graphing mode', async ({ page, appUrl, shot }) => {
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

    // Switchable: scientific and graphing, the expressions kept; the graph only in graphing mode.
    const before = await texts(calc);
    await expect(calc.locator('.Calc__graph')).toHaveCount(0);
    await calc.locator('.Segmented__option', { hasText: words.modeGraphing }).click();
    await expect(calc).toHaveAttribute('data-mode', 'graphing');
    await expect(status(calc)).toHaveText(ct('announceMode', { mode: words.modeGraphing }));
    // The real graph of the workspace's rows (#349, G5): each row a level line, y = 0.5 and y = 90 in degrees.
    const graph = calc.getByRole('region', { name: words.graph });
    await expect(graph.locator('canvas.Graph__canvas')).toBeVisible();
    await expect(graph.locator('.Graph__function')).toHaveCount(2);
    await expect(graph.locator('.Graph__pointsStatus')).toHaveText(graphWords.pointsEmptyAll);
    await expect(texts(calc)).resolves.toEqual(before);
    await expect(result(calc, 1)).toHaveText('= 0.5');
    await shot('graphing-mode-graph', calc);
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
    // Caret keys from the keyboard move the field's own caret and say where it is, with focus kept on the key; focus
    // coming back to the field finds the caret where the keys left it.
    const caret = () => field(calc, 2).evaluate(element => [(element as HTMLInputElement).selectionStart, (element as HTMLInputElement).selectionEnd]);
    const moveLeft = key(calc, 'move left');
    await moveLeft.focus();
    await page.keyboard.press('Enter');
    await expect(moveLeft).toBeFocused();
    await expect(status(calc)).toHaveText(ct('announceCaret', { number: 2, position: 2, length: 3 }));
    expect(await caret()).toEqual([2, 2]);
    await page.keyboard.press('Enter');
    await expect(status(calc)).toHaveText(ct('announceCaret', { number: 2, position: 1, length: 3 }));
    expect(await caret()).toEqual([1, 1]);
    await page.keyboard.press('Enter');
    await expect(status(calc)).toHaveText(ct('announceCaretStart', { number: 2 }));
    await page.keyboard.press('ArrowRight');
    await expect(key(calc, 'move right')).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(status(calc)).toHaveText(ct('announceCaret', { number: 2, position: 1, length: 3 }));
    await expect(key(calc, 'move right')).toBeFocused();
    await field(calc, 2).focus();
    expect(await caret()).toEqual([1, 1]);
    await page.keyboard.type('0');
    await expect(field(calc, 2)).toHaveValue('10*5');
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
    // Clear history from the keyboard: the button goes with the entries, so focus moves to the History disclosure.
    await button(calc, words.historyClear).focus();
    await page.keyboard.press('Enter');
    const cleared = calc.getByRole('button', { name: ct('historyCount', { count: 0 }) });
    await expect(cleared).toBeFocused();
    await expect(cleared).toHaveAttribute('aria-expanded', 'true');
    await expect(status(calc)).toHaveText(words.announceHistoryCleared);
    await expect(calc.locator('#lab-A-history')).toContainText(words.historyEmpty);
    await shot('history-cleared-focus', calc.locator('.CalcHistory'));
    await expect(texts(calc)).resolves.toEqual(['6*7', '6*7', 'r=2', 'pi r^2', '1/0', '']);
    // History never reaches the stored state.
    expect(JSON.stringify(await stored(page))).not.toContain('12.566');
  });

  test('the e key types the constant: after a number a sign key never turns it into an exponent', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    const input = field(calc, 1);
    await input.focus();
    for (const name of ['2', 'e', 'plus', '3']) await key(calc, name).click();
    await expect(input).toHaveValue('2 e+3');
    await expect(result(calc, 1)).toHaveText('= 8.43656365692');
    await input.fill('');
    for (const name of ['2', 'e', 'minus', '3']) await key(calc, name).click();
    await expect(input).toHaveValue('2 e-3');
    await expect(result(calc, 1)).toHaveText('= 2.43656365692');
    // Typed on the keyboard, 2e+3 and 2e-3 are scientific notation, as the evaluator reads them, and 2e is two times e.
    await input.fill('2e+3');
    await expect(result(calc, 1)).toHaveText('= 2000');
    await input.fill('2e-3');
    await expect(result(calc, 1)).toHaveText('= 0.002');
    await input.fill('2e');
    await expect(result(calc, 1)).toHaveText('= 5.43656365692');
    // A sign key after a typed 2e keeps the product it showed.
    await key(calc, 'plus').click();
    await key(calc, '3').click();
    await expect(input).toHaveValue('2e +3');
    await expect(result(calc, 1)).toHaveText('= 8.43656365692');
  });

  test('a changed expression shows as pending, never beside an older result or error, until its own result arrives', async ({ page, appUrl, shot }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, 'a=42');
    await field(calc, 2).fill('2+*3');
    await expect(result(calc, 1)).toHaveText('a = 42');
    await expect(field(calc, 2)).toHaveAttribute('aria-invalid', 'true');

    await hold(page);
    await field(calc, 1).fill('b=2');
    await field(calc, 2).fill('2+3');
    expect(await held(page)).toBeGreaterThan(0);
    for (const number of [1, 2]) {
      await expect(row(calc, number)).toHaveAttribute('data-state', 'pending');
      await expect(result(calc, number)).toHaveText(words.resultPending);
      await expect(result(calc, number)).toHaveAttribute('aria-busy', 'true');
    }
    await expect(calc.locator('.Calc__rows')).not.toContainText('42');
    await expect(field(calc, 2)).not.toHaveAttribute('aria-invalid', 'true');
    await expect(row(calc, 2).locator('.CalcRow__problem')).toHaveCount(0);
    await shot('pending-results', calc.locator('.Calc__rows'));

    await release(page);
    await expect(result(calc, 1)).toHaveText('b = 2');
    await expect(result(calc, 2)).toHaveText('= 5');
    await expect(result(calc, 1)).not.toHaveAttribute('aria-busy', 'true');
    await expect(field(calc, 1)).toHaveAccessibleDescription('b = 2');
  });

  test('Enter says and records the committed text with its own result, even when the row changes before it arrives', async ({ page, appUrl }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await hold(page);
    await commit(calc, 1, '3+4');
    await field(calc, 1).fill('3+5');
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'pending');
    await release(page);
    await expect(result(calc, 1)).toHaveText('= 8');
    // Its row reads 3+5 now, so the answer is said with the committed text, never as "Expression 1" beside 3+5.
    await expect(status(calc)).toHaveText(ct('announceValueOf', { text: '3+4', result: '= 7' }));
    const disclosure = calc.getByRole('button', { name: words.historyCountOne });
    await disclosure.click();
    await expect(calc.locator('#lab-A-history').getByRole('button', { name: /^Reuse / })).toHaveAccessibleName(ct('historyReuse', { text: '3+4', result: '= 7' }));
  });

  test('held commits settle in Enter order: History and the announcements follow the Enters, both said (#350)', async ({ page, appUrl, shot }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await hold(page);
    await commit(calc, 1, '3+4');
    await commit(calc, 2, '3+5');
    expect(await held(page)).toBeGreaterThan(0);
    await release(page);
    await expect(result(calc, 2)).toHaveText('= 8');
    // Both settle in the same turn: both are said, in Enter order, neither replacing the other (#350, from #437).
    await expect(status(calc)).toHaveText(`${ct('announceValue', { number: 1, result: '= 7' })} ${ct('announceValue', { number: 2, result: '= 8' })}`);
    const disclosure = calc.getByRole('button', { name: ct('historyCount', { count: 2 }) });
    await disclosure.click();
    const entries = calc.locator('#lab-A-history').getByRole('button', { name: /^Reuse / });
    await expect(entries).toHaveCount(2);
    await expect(entries.nth(0)).toHaveAccessibleName(ct('historyReuse', { text: '3+5', result: '= 8' }));
    await expect(entries.nth(1)).toHaveAccessibleName(ct('historyReuse', { text: '3+4', result: '= 7' }));
    await shot('history-held-commits', calc.locator('.CalcHistory'));
  });

  test('a held commit is named by where its row is when the answer arrives, or by its text once the row is gone', async ({ page, appUrl }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await hold(page);
    await commit(calc, 1, '7*8');
    await field(calc, 1).press('Alt+ArrowDown');
    await expect(status(calc)).toHaveText(ct('announceMoved', { number: 2 }));
    await expect(texts(calc)).resolves.toEqual(['', '7*8']);
    await release(page);
    await expect(result(calc, 2)).toHaveText('= 56');
    await expect(status(calc)).toHaveText(ct('announceValue', { number: 2, result: '= 56' }));

    await hold(page);
    await commit(calc, 1, '6*9');
    await button(calc, ct('deleteExpression', { number: 1 })).click();
    await expect(status(calc)).toHaveText(ct('announceDeleted', { number: 1 }));
    await release(page);
    await expect(status(calc)).toHaveText(ct('announceValueOf', { text: '6*9', result: '= 54' }));
    await expect(texts(calc)).resolves.toEqual(['7*8']);

    // A definition's result names it already: it is said once, not after its text.
    await hold(page);
    await commit(calc, 1, 'r=2');
    await button(calc, ct('deleteExpression', { number: 1 })).click();
    await expect(status(calc)).toHaveText(ct('announceDeleted', { number: 1 }));
    await release(page);
    await expect(status(calc)).toHaveText('r = 2');
  });

  test('inputs that cannot be computed say so on their rows and in the status region, and are tried again once edited away and back', async ({ page, appUrl, shot }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, 'a=2');
    await expect(status(calc)).toHaveText(ct('announceValue', { number: 1, result: 'a = 2' }));
    await failNextSlice(page);
    await field(calc, 2).fill('3+4');
    // The whole job failed: every row with text says so, none is left pending or keeps an older result.
    for (const number of [1, 2]) {
      await expect(row(calc, number)).toHaveAttribute('data-state', 'failed');
      await expect(result(calc, number)).toHaveText(words.resultFailed);
      await expect(result(calc, number)).not.toHaveAttribute('aria-busy', 'true');
    }
    await expect(calc.locator('.Calc__rows')).not.toContainText('a = 2');
    await expect(field(calc, 2)).toHaveAccessibleDescription(words.resultFailed);
    await expect(status(calc)).toHaveText(words.resultFailed);
    await shot('could-not-compute', calc.locator('.Calc__rows'));

    await field(calc, 2).fill('3+5');
    await expect(result(calc, 2)).toHaveText('= 8');
    await field(calc, 2).fill('3+4');
    await expect(result(calc, 2)).toHaveText('= 7');
    await expect(result(calc, 1)).toHaveText('a = 2');
  });

  test('a pending error row keeps its height, with nothing of the older error shown', async ({ page, appUrl, shot }) => {
    await holdEvaluation(page);
    await openLab(page, appUrl);
    const calc = workspace(page);
    await commit(calc, 1, '2+*3');
    await field(calc, 2).fill('1+1');
    await expect(result(calc, 2)).toHaveText('= 2');
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'error');
    await expect(row(calc, 1).locator('.CalcRow__problem')).toBeVisible();
    const layout = () => calc.locator('.CalcRow').evaluateAll(rows => rows.map(item => {
      const box = item.getBoundingClientRect();
      return { top: box.top, height: box.height };
    }));
    const answered = await layout();

    await hold(page);
    await field(calc, 1).fill('2+3');
    expect(await held(page)).toBeGreaterThan(0);
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'pending');
    await expect(result(calc, 1)).toHaveText(words.resultPending);
    await expect(field(calc, 1)).not.toHaveAttribute('aria-invalid', 'true');
    await expect(row(calc, 1).locator('.CalcRow__problem')).toHaveCount(0);
    await expect(row(calc, 1)).not.toContainText(words.errorSyntax);
    // The row keeps its height, so the expression under it stays where it was.
    const pending = await layout();
    expect(Math.abs(pending[0]!.height - answered[0]!.height)).toBeLessThan(0.5);
    expect(Math.abs(pending[1]!.top - answered[1]!.top)).toBeLessThan(0.5);
    await shot('pending-error-row', calc.locator('.Calc__rows'));

    await release(page);
    await expect(result(calc, 1)).toHaveText('= 5');
    await expect(row(calc, 1)).toHaveAttribute('data-state', 'value');
  });

  test('closing the workspace or losing access stops a queued evaluation at once', async ({ page, appUrl }) => {
    await holdEvaluation(page);
    for (const removal of ['leave', 'policy-off'] as const) {
      await openLab(page, appUrl, '?policy=switchable');
      const calc = workspace(page);
      await field(calc, 1).fill('2^10');
      await expect(result(calc, 1)).toHaveText('= 1024');
      await hold(page);
      await field(calc, 1).fill('2^11');
      // The scheduler closes while Preact unmounts the workspace, so not one held slice runs after it is gone.
      expect(await removeWhileQueued(page, removal), removal).toEqual({ queued: true, closed: 1, ran: 0, workspaces: 0 });
    }
    // The frame's panel: Escape closes it while a job is queued.
    await openLab(page, appUrl, '?view=frame&policy=scientific');
    await page.getByRole('button', { name: words.calculator, exact: true }).click();
    const panel = page.getByRole('dialog', { name: words.calculator });
    await field(panel, 1).fill('3^3');
    await expect(result(panel, 1)).toHaveText('= 27');
    await hold(page);
    await field(panel, 1).fill('3^4');
    expect(await removeWhileQueued(page, 'escape')).toEqual({ queued: true, closed: 1, ran: 0, workspaces: 0 });
  });

  test('keypad delete back from the keyboard at the start of an expression says there is nothing to delete', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const calc = workspace(page);
    await field(calc, 1).fill('23');
    const moveLeft = key(calc, 'move left');
    await moveLeft.focus();
    await page.keyboard.press('Enter');
    await page.keyboard.press('Enter');
    await expect(status(calc)).toHaveText(ct('announceCaretStart', { number: 1 }));
    const backspace = key(calc, 'delete back');
    await backspace.focus();
    await page.keyboard.press('Enter');
    await expect(backspace).toBeFocused();
    await expect(field(calc, 1)).toHaveValue('23');
    await expect(status(calc)).toHaveText(words.announceNothingToDelete);
  });

  test('arrow keys follow the keypad as drawn: stacked in four columns in a narrow window and in the frame dock', async ({ page, appUrl, shot }) => {
    const stacked = async (scope: Locator) => {
      const [functions, numbers] = [await measure(scope.locator('.Keypad__block--functions')), await measure(scope.locator('.Keypad__block--numbers'))];
      return numbers.y >= functions.y + functions.height - 1 && Math.abs(numbers.x - functions.x) < 1;
    };
    const walk = async (scope: Locator, steps: readonly (readonly [string, string])[]) => {
      for (const [press, name] of steps) {
        await page.keyboard.press(press);
        await expect(key(scope, name), `${press} → ${name}`).toBeFocused();
      }
    };
    const columnSteps = [
      // Down from the function block's last row goes on into the number block under it, and Up comes back.
      ['ArrowDown', 'open parenthesis'], ['ArrowUp', 'minimum'],
      ['End', 'equals'], ['ArrowDown', 'divide'], ['ArrowDown', 'times'], ['Home', '7'],
      // Left at the start of a row stays put: there is no key to its left.
      ['ArrowLeft', '7'], ['ArrowRight', '8'], ['ArrowDown', '5'], ['ArrowDown', '2'], ['ArrowDown', 'decimal point'], ['ArrowDown', 'next expression']
    ] as const;

    await openLab(page, appUrl, '', NARROW);
    const calc = workspace(page);
    expect(await stacked(calc)).toBe(true);
    await key(calc, 'minimum').focus();
    await walk(calc, columnSteps);
    await key(calc, '7').focus();
    await walk(calc, [['ArrowUp', 'open parenthesis'], ['ArrowRight', 'close parenthesis'], ['ArrowLeft', 'open parenthesis'], ['ArrowLeft', 'open parenthesis']]);
    await calc.locator('.Calc__keypadArea').scrollIntoViewIfNeeded();
    await shot('keypad-narrow-arrow-focus', calc.locator('.Calc__keypadArea'));

    // The 400 px dock of the exam frame stacks the keypad the same way, in a desktop window.
    await openLab(page, appUrl, '?view=frame&policy=scientific');
    await page.getByRole('button', { name: words.calculator, exact: true }).click();
    const panel = page.getByRole('dialog', { name: words.calculator });
    expect(await stacked(panel)).toBe(true);
    await key(panel, 'minimum').focus();
    await walk(panel, columnSteps);
    await shot('keypad-dock-arrow-focus', panel.locator('.Calc__keypadArea'));

    // A wide workspace keeps the blocks side by side: Right from the function block goes on into the numbers.
    await openLab(page, appUrl);
    expect(await stacked(workspace(page))).toBe(false);
    await key(workspace(page), 'minimum').focus();
    await walk(workspace(page), [['ArrowDown', 'minimum'], ['ArrowRight', 'maximum'], ['End', 'next expression'], ['ArrowUp', '0'],
      ['ArrowLeft', '10 to the power'], ['Home', 'absolute value'], ['ArrowLeft', 'absolute value']]);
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
    const inside = field(panel, 1);
    await expect(inside).toBeFocused();
    // F6 and Shift+F6, through the shell's own key dispatcher, visit the panel as a region of its own, between the
    // content band and the footer; arriving there focuses its first control, the handle that moves it (#350).
    const region = () => page.evaluate(() => document.activeElement?.closest('[data-region]')?.getAttribute('data-region') ?? null);
    const cycle = async (steps: readonly (readonly [string, boolean])[]) => {
      for (const [name, back] of steps) {
        await pressCode(page, 'F6', back ? ['Shift'] : []);
        expect(await region(), `${back ? 'Shift+F6' : 'F6'} → ${name}`).toBe(name);
      }
    };
    await cycle([['footer', false], ['header', false], ['content', false], ['calculator', false],
      ['content', true], ['header', true], ['footer', true], ['calculator', true]]);
    await expect(page.getByRole('button', { name: words.movePanel })).toBeFocused();
    await inside.focus();
    await commit(panel, 1, '2^10');
    await expect(result(panel, 1)).toHaveText('= 1024');
    // Docked, as it opens, the content band narrows instead of being covered.
    await expect(panel).toHaveAttribute('data-placement', 'docked');
    const [content, dock] = [await measure(page.locator('.ExamFrame__content')), await measure(panel)];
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
    await expect(page.locator('.ExamFrame__toolLayer, .CalcPanel')).toHaveCount(0);
    // With the panel gone, the regions are the header, content band and footer again.
    await cycle([['content', false], ['footer', false], ['header', false], ['footer', true], ['content', true]]);
    await expect(page.locator('[data-region="calculator"]')).toHaveCount(0);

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
  await expect(page.locator('.ExamFrame__toolLayer, .CalcPanel, .Calc, [data-region="calculator"]')).toHaveCount(0);
  await shot('cybersecurity-sitting', 'viewport');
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
