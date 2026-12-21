import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { pressCode } from './harness';
import {
  beginPlan, endSection, leavePlan, planEntry, promptPane, resumeButton, routePlans, savedPlans, startSection,
} from './support/plan-flow';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';
import { calculatorText as words, ct } from '../src/text/calculator';
import { text } from '../src/text/catalogue';
import { referenceText } from '../src/text/reference';

/**
 * #377 in the browser: the Math reference sheet and the calculator's mode switch in an SAT sitting, over the synthetic
 * routed form fx-sat-routing (exams/fixtures/fx-sat-routing). Its Reading and Writing modules allow no calculator and
 * no sheet; its Math modules allow the sheet and a `switchable` calculator cleared on entry (`onEnter: clear`), the
 * SAT blueprint's tool rule. The sheet opens docked at the left of the content band and the calculator at its right,
 * so the question stays whole between them; the calculator's title bar holds the one Scientific/Graphing switch.
 * Every test starts from an empty profile and types its own answers and expressions, so the data is the same on every
 * run. Refresh the compiled form with
 * `uv run apcy compile-plan exams/fixtures/fx-sat-routing -o app/e2e/fixtures/plans/fx-sat-routing`.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FORM = 'fx-sat-routing';
const TITLE = 'Synthetic Adaptive Routing';

const button = (scope: Page | Locator, name: string) => scope.getByRole('button', { name, exact: true });
const heading = (page: Page, name: string) => page.getByRole('heading', { name, exact: true });
const timer = (page: Page) => page.getByRole('timer', { name: 'Time remaining' });
/** The seconds the timer shows. The page clock also runs on its own, so a check allows the seconds the test takes. */
const remaining = async (page: Page) => { const [, m, s] = /(\d+):(\d\d)/.exec(await timer(page).innerText())!; return Number(m) * 60 + Number(s); };
const opener = (page: Page) => button(page, text.toolReference);
const calculatorButton = (page: Page) => button(page, text.toolCalculator);
const sheetOf = (page: Page) => page.getByRole('dialog', { name: referenceText.title });
const sheetBody = (page: Page) => sheetOf(page).getByRole('region', { name: referenceText.contents });
const calculatorOf = (page: Page) => page.getByRole('dialog', { name: words.calculator });
const mode = (panel: Locator, name: string) => panel.locator('.CalcPanel__bar').getByRole('radio', { name, exact: true });
const field = (scope: Locator, number: number) => scope.getByRole('textbox', { name: ct('expressionLabel', { number }), exact: true });
const texts = (scope: Locator) => scope.locator('.CalcRow__input').evaluateAll(inputs => inputs.map(input => (input as HTMLInputElement).value));
const answerBox = (page: Page) => promptPane(page).getByRole('textbox');
const choice = (page: Page, letter: string) => promptPane(page).locator(`[role="radio"][data-option="${letter}"]`);
const item = (mid: string, number: number) => `${FORM}-${mid}-q${String(number).padStart(2, '0')}`;
/** Everything that would be an entry point to either tool: a button, a panel, its layer or its F6 region. */
const TOOL_PARTS = '.ExamFrame__tool--reference, .ExamFrame__tool--calculator, .RefPanel, .CalcPanel, .ExamFrame__referenceLayer, '
  + '.ExamFrame__toolLayer, [data-region="reference"], [data-region="calculator"]';

async function attempt(page: Page, id?: string): Promise<PlanSnapshot> {
  const rows = await savedPlans(page) as { snapshot: PlanSnapshot }[];
  return (id ? rows.find(row => row.snapshot.id === id) : rows[0])!.snapshot;
}
/** What leaving and coming back must not change: the answers and marks, and the saved tools. */
const kept = async (page: Page, id?: string) => { const { state } = await attempt(page, id); return { items: state.items, tools: state.tools }; };

type Box = { x: number; y: number; width: number; height: number };
const box = async (locator: Locator): Promise<Box> => (await locator.boundingBox())!;

/** Presses on `handle`, moves the pointer to (x, y) in the window in steps, as a hand would, and lets go. */
async function dragTo(page: Page, handle: Locator, x: number, y: number) {
  const start = await box(handle);
  const [fromX, fromY] = [start.x + start.width / 2, start.y + start.height / 2];
  await page.mouse.move(fromX, fromY);
  await page.mouse.down();
  await page.mouse.move((fromX + x) / 2, (fromY + y) / 2, { steps: 4 });
  await page.mouse.move(x, y, { steps: 4 });
  await page.mouse.up();
}

/** The calculator lies wholly right of the open sheet: nothing of it covers the sheet. */
async function expectClearOfSheet(page: Page) {
  const [sheet, calculator] = [await box(sheetOf(page)), await box(calculatorOf(page))];
  expect(calculator.x).toBeGreaterThanOrEqual(sheet.x + sheet.width - 0.5);
}

/** What a pointer would hit at the middle of `locator` is `locator` itself or inside it: nothing covers it. */
async function expectOnTop(locator: Locator) {
  expect(await locator.evaluate(element => {
    const rect = element.getBoundingClientRect();
    const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
    return !!hit && (hit === element || element.contains(hit));
  })).toBe(true);
}

/** The system's own ink and page, as the engine resolves `CanvasText` and `Canvas` in `scope`. */
const systemColours = (scope: Locator) => scope.evaluate(element => {
  const probe = element.appendChild(document.createElement('span'));
  probe.style.color = 'CanvasText';
  probe.style.backgroundColor = 'Canvas';
  const style = getComputedStyle(probe);
  const colours = { ink: style.color, canvas: style.backgroundColor };
  probe.remove();
  return colours;
});

/** A timed sitting (standard timing, ending a section early allowed) on the page's installed clock. */
async function beginTimed(page: Page) {
  await page.getByRole('button', { name: `Choose ${TITLE}` }).press('Enter');
  await page.getByRole('radio', { name: 'Standard', exact: true }).check();
  await page.getByRole('switch', { name: 'Allow ending a section early' }).check();
  await button(page, 'Begin').press('Enter');
}

/**
 * The frame's F6 regions in document order, the order F6 visits them where the sitting binds it (shell/regions.ts).
 * The legacy sitting below is cycled for real here; plan sittings are cycled in plan-regions.spec.ts (#481).
 */
const regions = (page: Page) => page.locator('[data-region]').evaluateAll(list => list.map(element => element.getAttribute('data-region')));
/** The F6 region focus is in. */
const region = (page: Page) => page.evaluate(() => document.activeElement?.closest('[data-region]')?.getAttribute('data-region') ?? null);
/** The regions F6 visits from where focus is, in order, until it comes back round. */
async function regionCycle(page: Page): Promise<string[]> {
  const seen: string[] = [];
  for (let step = 0; step < 8; step += 1) {
    await pressCode(page, 'F6');
    const name = await region(page);
    if (name === null || seen.includes(name)) break;
    seen.push(name);
  }
  return seen;
}

async function open(page: Page, appUrl: string) {
  await routePlans(page, [await planEntry(FORM)]);
  await page.goto(appUrl);
}

/** Through both Reading and Writing modules (each checked to offer neither tool) and the break, into Math module 1. */
async function throughToMath(page: Page) {
  for (const label of ['Section 1', 'Section 2']) {
    await expect(heading(page, label)).toBeFocused();
    await startSection(page);
    await expect(promptPane(page)).toBeVisible();
    await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
    await endSection(page);
  }
  await expect(heading(page, 'Section 2 is over. Take a short break.')).toBeFocused();
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await button(page, 'Skip Break').press('Enter');
  await expect(heading(page, 'Section 3')).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
}

/** Opens the sheet from Reference: it opens with focus on the sheet itself. */
async function openSheet(page: Page): Promise<Locator> {
  await opener(page).click();
  await expect(sheetBody(page)).toBeFocused();
  return sheetOf(page);
}

/** Opens the calculator: it opens with focus in the expression it types into. */
async function openCalculator(page: Page): Promise<Locator> {
  await calculatorButton(page).click();
  const panel = calculatorOf(page);
  await expect(panel.locator('.CalcRow__input:focus')).toHaveCount(1);
  return panel;
}

test('Reading and Writing, the break and an unscheduled break offer no way to the sheet or the calculator', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  // No button, panel, layer or region; the header holds Annotate and More alone, and the regions are the three bands.
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await expect(page.locator('.ExamFrame__zone--right .ToolButton')).toHaveText([text.annotate, text.more]);
  expect(await regions(page)).toEqual(['header', 'content', 'footer']);
  await shot('rw-no-tools', 'viewport');
  await endSection(page);
  await startSection(page);
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await endSection(page);

  // The break between the sections: a page of its own with no frame, so no tools and no regions to cycle.
  await expect(heading(page, 'Section 2 is over. Take a short break.')).toBeFocused();
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await expect(page.locator('[data-region]')).toHaveCount(0);
  await shot('break-no-tools', 'viewport');
  await button(page, 'Skip Break').press('Enter');
  await startSection(page);

  // In Math both are there; an unscheduled break takes them away, and the screen it returns to has them closed.
  const sheet = await openSheet(page);
  await openCalculator(page);
  await button(page, text.more).click();
  await page.getByRole('menuitem', { name: text.moreUnscheduledBreak }).click();
  const confirm = page.getByRole('dialog', { name: text.ubkTitleUntimed });
  // Under the confirmation the panels are out of reach.
  await expect(page.locator('.ExamFrame__referenceLayer')).toHaveAttribute('aria-hidden', 'true');
  await confirm.getByRole('checkbox').check();
  await button(confirm, text.ubkConfirm).click();
  await expect(heading(page, text.breakHeading)).toBeVisible();
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await expect(page.locator('[data-region]')).toHaveCount(0);
  await shot('unscheduled-break-no-tools', 'viewport');
  await button(page, text.breakResume).click();
  await expect(promptPane(page)).toBeVisible();
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(sheet).toHaveCount(0);
  await expect(calculatorOf(page)).toHaveCount(0);
});

test('in Math the sheet sits beside the work and the calculator: answers kept, the clock running, the switch kept, and a new module cleared', async ({ page, appUrl, shot }) => {
  await page.clock.install();
  await open(page, appUrl);
  await beginTimed(page);
  await throughToMath(page);
  await expect(timer(page)).toContainText('35:00');
  await answerBox(page).fill('1/2');
  await expect.poll(async () => (await attempt(page)).state.items[item('m1', 1)]?.response).toBe('1/2');

  // Header order: Calculator, then Reference, then Annotate. Reference opens the sheet at the band's left.
  await expect(page.locator('.ExamFrame__zone--right .ToolButton')).toHaveText([text.toolCalculator, text.toolReference, text.annotate, text.more]);
  const sheet = await openSheet(page);
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'true');
  await expect(sheet.locator('[data-entry]')).toHaveCount(13);
  await expect(sheet.locator('img, image, object, iframe, embed')).toHaveCount(0);
  await expect(sheet.locator('[data-entry="pythagorean"] [role="img"]')).toHaveAccessibleName(referenceText.pythagoreanFigure);
  const content = page.locator('.ExamFrame__content');
  const [sheetBox, contentBox] = [await box(sheet), await box(content)];
  expect(sheetBox.width).toBeCloseTo(320, 0);
  expect(contentBox.x).toBeGreaterThanOrEqual(sheetBox.x + sheetBox.width - 0.5);
  await shot('m1-sheet', 'viewport');

  // The clock keeps running while it is open.
  const opened = await remaining(page);
  await page.clock.fastForward(60_000);
  await expect.poll(() => remaining(page)).toBeLessThanOrEqual(opened - 60);

  // It stays open from prompt to prompt, and the answers stay as they were.
  await button(page, text.next).click();
  await expect(promptPane(page)).toHaveAccessibleName('Question 2');
  await expect(sheet).toBeVisible();
  await choice(page, 'B').click();
  await button(page, text.back).click();
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(answerBox(page)).toHaveValue('1/2');
  await expect(sheet).toBeVisible();

  // Beside the calculator, docked at the right: nothing overlaps, and the question keeps the band between them.
  const calculator = await openCalculator(page);
  await field(calculator, 1).fill('2^10');
  await field(calculator, 1).press('Enter');
  await expect(calculator.locator('.CalcRow').first().locator('.CalcRow__result')).toHaveText('= 1024');
  const [both, band, calcBox] = [await box(sheet), await box(content), await box(calculator)];
  expect(both.x + both.width).toBeLessThanOrEqual(band.x + 0.5);
  expect(band.x + band.width).toBeLessThanOrEqual(calcBox.x + 0.5);
  expect(band.width).toBeGreaterThan(400);
  await expect(answerBox(page)).toBeInViewport({ ratio: 1 });
  await shot('m1-sheet-and-calculator', 'viewport');

  // The switch in the calculator's title bar: scientific as it opens, then graphing, kept with the attempt.
  await expect(mode(calculator, words.modeScientific)).toBeChecked();
  await expect(calculator.locator('.Calc__toolbar').getByRole('radio', { name: words.modeGraphing })).toHaveCount(0);
  await shot('toggle-scientific', calculator);
  await mode(calculator, words.modeScientific).focus();
  await page.keyboard.press('ArrowRight');
  await expect(mode(calculator, words.modeGraphing)).toBeChecked();
  await expect(calculator).toHaveAttribute('data-mode', 'graphing');
  await expect(calculator.locator('.Calc__graph')).toBeVisible();
  await expect(page.locator('[role="status"]').filter({ hasText: ct('announceMode', { mode: words.modeGraphing }) })).toHaveCount(1);
  await expect.poll(async () => (await attempt(page)).state.tools.calculator?.mode).toBe('graphing');
  await shot('toggle-graphing', 'viewport');

  // Each panel is a region of its own, the sheet before the calculator.
  expect(await regions(page)).toEqual(['header', 'content', 'reference', 'calculator', 'footer']);

  // A smaller window, and back: both stay open, and nothing typed changes.
  const before = await kept(page);
  await page.setViewportSize({ width: 1024, height: 640 });
  await expect(sheet).toBeVisible();
  await expect(calculator).toBeVisible();
  await page.setViewportSize({ width: 1280, height: 800 });
  expect(await kept(page)).toEqual(before);
  await expect(answerBox(page)).toHaveValue('1/2');
  expect((await attempt(page)).state.items[item('m1', 2)]?.response).toBe('B');

  // Escape in the sheet closes it and hands focus back to Reference; the calculator stays as it was.
  await sheetBody(page).focus();
  await page.keyboard.press('Escape');
  await expect(sheet).toHaveCount(0);
  await expect(opener(page)).toBeFocused();
  await expect(calculator).toBeVisible();
  await opener(page).press('Enter');
  await expect(sheetBody(page)).toBeFocused();
  await button(sheet, referenceText.close).click();
  await expect(opener(page)).toBeFocused();
  await opener(page).press('Enter');
  // Reopened, the clock still runs: what it shows now goes down as time moves on.
  await expect(sheetBody(page)).toBeFocused();
  const reopened = await remaining(page);
  await page.clock.fastForward(5_000);
  await expect.poll(() => remaining(page)).toBeLessThan(reopened);

  // The next module clears the calculator on entry (`onEnter: clear`) and opens with the sheet closed.
  const m1Tools = (await attempt(page)).state.tools.calculator;
  expect(m1Tools?.expressions?.map(expression => expression.text)).toEqual(['2^10', '']);
  await endSection(page);
  await expect(heading(page, 'Section 4')).toBeFocused();
  await expect.poll(async () => (await attempt(page)).state.phase).toMatchObject({ kind: 'intro', module: expect.stringMatching(/^m2-/) });
  expect((await attempt(page)).state.tools.calculator).toBeUndefined();
  await startSection(page);
  await expect(timer(page)).toContainText('35:00');
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(sheetOf(page)).toHaveCount(0);
  const fresh = await openCalculator(page);
  await expect(mode(fresh, words.modeScientific)).toBeChecked();
  await expect(texts(fresh)).resolves.toEqual(['']);
  await openSheet(page);
});

test('a floating calculator never lies over the open sheet, whichever opens first, and one clear of it keeps its place', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await throughToMath(page);
  const band = await box(page.locator('.ExamFrame__content'));

  // The calculator first, floated to the band's left edge; then the sheet, which pushes it just right of itself.
  const calculator = await openCalculator(page);
  await dragTo(page, calculator.locator('.CalcPanel__title'), 0, 400);
  await expect(calculator).toHaveAttribute('data-placement', 'floating');
  expect((await box(calculator)).x).toBeCloseTo(band.x, 0);
  const sheet = await openSheet(page);
  await expectClearOfSheet(page);
  await expectOnTop(sheetBody(page));
  // Focus is on the sheet, which nothing covers, and Shift+Tab reaches its Close, which nothing covers either.
  await page.keyboard.press('Shift+Tab');
  const close = button(sheet, referenceText.close);
  await expect(close).toBeFocused();
  await expectOnTop(close);
  await shot('floating-calculator-beside-sheet', 'viewport');
  // Closed, the sheet gives the calculator the place it was kept at.
  await page.keyboard.press('Enter');
  await expect(opener(page)).toBeFocused();
  await expect.poll(async () => (await box(calculator)).x).toBeCloseTo(band.x, 0);

  // The sheet first, then the calculator, still kept at the band's left edge: it opens just right of the sheet.
  await button(calculator, words.closeCalculator).click();
  await openSheet(page);
  const again = await openCalculator(page);
  await expect(again).toHaveAttribute('data-placement', 'floating');
  await expectClearOfSheet(page);
  await expectOnTop(button(sheetOf(page), referenceText.close));
  await expectOnTop(sheetBody(page));
  // Neither a drag nor the arrow keys take it over the sheet.
  await dragTo(page, again.locator('.CalcPanel__title'), 0, 400);
  await expectClearOfSheet(page);
  await button(again, words.movePanel).focus();
  for (let step = 0; step < 4; step += 1) await page.keyboard.press('Shift+ArrowLeft');
  await expectClearOfSheet(page);
  await expectOnTop(sheetBody(page));

  // A box clear of the sheet stays where it is as the sheet opens and closes.
  await button(sheetOf(page), referenceText.close).click();
  await dragTo(page, again.locator('.CalcPanel__title'), 900, 400);
  const clear = await box(again);
  expect(clear.x).toBeGreaterThan(band.x + 320);
  await openSheet(page);
  expect((await box(again)).x).toBeCloseTo(clear.x, 0);
});

for (const [name, viewport] of [
  ['960', { width: 960, height: 540 }],
  ['1024', { width: 1024, height: 768 }],
  ['1280', { width: 1280, height: 800 }],
] as const) {
  test.describe(`a ${name} px window`, () => {
    test.use({ viewport });

    test('with both panels open every header, footer and panel control stays in the window; the calculator floats where both cannot dock', async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      await throughToMath(page);
      // Both dock beside the question only where it keeps the band the calculator alone leaves it at the 960 px floor.
      const roomy = viewport.width >= 1280;
      const content = page.locator('.ExamFrame__content');
      for (const first of ['calculator', 'reference'] as const) {
        if (first === 'calculator') {
          await openCalculator(page);
          await openSheet(page);
        } else {
          await openSheet(page);
          await openCalculator(page);
        }
        const calculator = calculatorOf(page);
        await expect(calculator).toHaveAttribute('data-placement', roomy ? 'docked' : 'floating');
        await expect(button(calculator, words.dockPanel)).toHaveCount(0);
        await expectClearOfSheet(page);
        await expectOnTop(button(sheetOf(page), referenceText.close));
        // The frame keeps its floor: nothing scrolls sideways, and every control of the header, the footer and both
        // panels' title bars is wholly in the window.
        expect(await page.locator('.ExamFrame').evaluate(frame => frame.scrollWidth <= frame.clientWidth)).toBe(true);
        const controls = page.locator('.ExamFrame__header button:visible, .ExamFrame__footer button:visible, '
          + '.RefPanel__bar button, .CalcPanel__bar button, .CalcPanel__bar .Segmented__option');
        expect(await controls.count()).toBeGreaterThan(8);
        for (const control of await controls.all()) await expect(control).toBeInViewport({ ratio: 1 });
        for (const control of [button(page, text.next), button(page, text.more), opener(page), calculatorButton(page)]) await expectOnTop(control);
        const calculatorBox = await box(calculator);
        expect(calculatorBox.x + calculatorBox.width).toBeLessThanOrEqual(viewport.width + 0.5);
        if (roomy) expect((await box(content)).width).toBeGreaterThanOrEqual(559.5);
        await shot(`both-${name}-${first}-first`, 'viewport');
        await button(calculator, words.closeCalculator).click();
        await button(sheetOf(page), referenceText.close).click();
        await expect(page.locator('.CalcPanel, .RefPanel')).toHaveCount(0);
      }
      // Alone, the calculator docks again: the floating was the sheet's doing, never kept.
      const alone = await openCalculator(page);
      await expect(alone).toHaveAttribute('data-placement', 'docked');
    });
  });
}

test('at expiry with a failed save, the sheet and the calculator are withdrawn while Retry waits, and Retry moves on', async ({ page, appUrl, shot }) => {
  await page.clock.install();
  await open(page, appUrl);
  await beginTimed(page);
  await throughToMath(page);
  await openSheet(page);
  await openCalculator(page);
  // Storage refuses the attempt's record (quota full), as plan-transitions.spec.ts simulates it.
  await page.evaluate(() => {
    const quota = Object.assign(window, { quotaFull: true }) as Window & { quotaFull: boolean };
    const setItem = Storage.prototype.setItem;
    Storage.prototype.setItem = function (key, value) {
      if (quota.quotaFull && key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
      setItem.call(this, key, value);
    };
  });
  await page.clock.fastForward(35 * 60_000);
  await expect(page.getByRole('alert')).toContainText('Could not save this attempt');
  await expect(button(page, 'Retry')).toBeVisible();
  // The part is over: neither tool, panel, layer nor region is left, however long Retry waits.
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await shot('expiry-save-failed', 'viewport');
  await page.clock.fastForward(5_000);
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await expect(opener(page)).toHaveCount(0);
  await page.evaluate(() => { (window as Window & { quotaFull?: boolean }).quotaFull = false; });
  await button(page, 'Retry').press('Enter');
  await expect(heading(page, 'Section 4')).toBeFocused();
});

test('leaving and resuming keeps the attempt as it was, with both closed; a second attempt starts with neither changed', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await throughToMath(page);
  await answerBox(page).fill('0.5');
  await openSheet(page);
  const calculator = await openCalculator(page);
  await field(calculator, 1).fill('k=3');
  await field(calculator, 1).press('Enter');
  await mode(calculator, words.modeGraphing).check();
  await expect.poll(async () => (await attempt(page)).state.tools.calculator?.mode).toBe('graphing');
  await expect.poll(async () => (await attempt(page)).state.items[item('m1', 1)]?.response).toBe('0.5');
  const first = (await attempt(page)).id;
  const before = await kept(page);

  // Leave with both open, in a new window, and resume: the same answers and calculator, the sheet and panel closed.
  await leavePlan(page);
  await page.reload();
  await resumeButton(page, TITLE, 1).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(sheetOf(page)).toHaveCount(0);
  await expect(calculatorOf(page)).toHaveCount(0);
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  expect(await kept(page, first)).toEqual(before);
  await expect(answerBox(page)).toHaveValue('0.5');
  await openSheet(page);
  const again = await openCalculator(page);
  await expect(mode(again, words.modeGraphing)).toBeChecked();
  await expect(texts(again)).resolves.toEqual(['k=3', '']);
  expect(await kept(page, first)).toEqual(before);
  await leavePlan(page);

  // A second attempt: the sheet closed, a fresh scientific calculator, and nothing it does reaches the first.
  await beginPlan(page, TITLE);
  await throughToMath(page);
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(sheetOf(page)).toHaveCount(0);
  const second = await openCalculator(page);
  await expect(mode(second, words.modeScientific)).toBeChecked();
  await expect(texts(second)).resolves.toEqual(['']);
  await field(second, 1).fill('z=1');
  await field(second, 1).press('Enter');
  await openSheet(page);
  const rows = await savedPlans(page) as { snapshot: PlanSnapshot }[];
  const other = rows.find(row => row.snapshot.id !== first)!.snapshot.id;
  await expect.poll(async () => (await attempt(page, other)).state.tools.calculator?.expressions?.map(row => row.text)).toEqual(['z=1', '']);
  expect(await kept(page, first)).toEqual(before);
  await leavePlan(page);
});

for (const [name, viewport, scale] of [
  ['narrow-320', { width: 320, height: 420 }, 1],
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['zoom-200', { width: 640, height: 384 }, 2],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('the sheet and the mode switch are reached by keyboard, in order, in view, and hand focus back', async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      await throughToMath(page);
      // Tab from Directions: Calculator, then Reference.
      await button(page, text.directions).focus();
      await page.keyboard.press('Tab');
      await expect(calculatorButton(page)).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(opener(page)).toBeFocused();
      await expect(opener(page)).toBeInViewport({ ratio: 1 });
      await page.keyboard.press('Enter');
      await expect(sheetBody(page)).toBeFocused();
      await expect(sheetBody(page)).toBeInViewport();
      // The sheet scrolls by keyboard, and its Close is the stop before it.
      const top = await sheetBody(page).evaluate(element => element.scrollTop);
      await page.keyboard.press('PageDown');
      await expect.poll(() => sheetBody(page).evaluate(element => element.scrollTop)).toBeGreaterThan(top);
      await page.keyboard.press('Shift+Tab');
      await expect(button(sheetOf(page), referenceText.close)).toBeFocused();
      await expect(button(sheetOf(page), referenceText.close)).toBeInViewport({ ratio: 1 });
      await shot(`${name}-sheet`, 'viewport');
      await page.keyboard.press('Enter');
      await expect(sheetOf(page)).toHaveCount(0);
      await expect(opener(page)).toBeFocused();
      await expect(opener(page)).toBeInViewport({ ratio: 1 });

      // Both open; from the first expression, Shift+Tab walks back to the switch in the title bar, each stop in view.
      await page.keyboard.press('Enter');
      await calculatorButton(page).focus();
      await page.keyboard.press('Enter');
      const calculator = calculatorOf(page);
      await expect(field(calculator, 1)).toBeFocused();
      const switchStop = mode(calculator, words.modeScientific);
      let steps = 0;
      while (!(await switchStop.evaluate(element => element === document.activeElement))) {
        await page.keyboard.press('Shift+Tab');
        await expect(page.locator(':focus')).toBeInViewport({ ratio: 1 });
        expect(++steps, 'the switch is reached from the first expression').toBeLessThan(16);
      }
      await page.keyboard.press('ArrowRight');
      await expect(mode(calculator, words.modeGraphing)).toBeChecked();
      await expect(mode(calculator, words.modeGraphing)).toBeFocused();
      await expect(mode(calculator, words.modeGraphing)).toBeInViewport({ ratio: 1 });
      await expect(calculator).toHaveAttribute('data-mode', 'graphing');
      await shot(`${name}-toggle`, 'viewport');
      await page.keyboard.press('ArrowLeft');
      await expect(mode(calculator, words.modeScientific)).toBeChecked();
      // Escape closes the calculator, back to its button; the sheet is still open, and its own Escape works the same.
      await page.keyboard.press('Escape');
      await expect(calculator).toHaveCount(0);
      await expect(calculatorButton(page)).toBeFocused();
      await expect(sheetOf(page)).toBeVisible();
      await sheetBody(page).focus();
      await page.keyboard.press('Escape');
      await expect(opener(page)).toBeFocused();
      await expect(opener(page)).toBeInViewport({ ratio: 1 });
    });
  });
}

test('the figures are drawn in the system\'s colours when colours are forced, and darker when more contrast is asked for', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await throughToMath(page);
  const sheet = await openSheet(page);
  const figure = sheet.locator('[data-entry="cone"] svg');
  const paint = (selector: string, property: 'stroke' | 'fill') => figure.locator(selector).first().evaluate((element, name) => getComputedStyle(element)[name], property);
  // As drawn: a gray dashed height and a light gray face.
  expect(await paint('line[stroke-dasharray]', 'stroke')).toBe('rgb(68, 68, 68)');
  await page.emulateMedia({ forcedColors: 'active' });
  const forced = await page.evaluate(() => matchMedia('(forced-colors: active)').matches);
  if (forced) {
    const { ink, canvas } = await systemColours(sheet);
    expect(ink).not.toBe(canvas);
    await expect.poll(() => paint('line[stroke-dasharray]', 'stroke')).toBe(ink);
    expect(await paint('path[fill="#eeeeee"]', 'fill')).toBe(canvas);
    expect(await paint('text', 'fill')).toBe(ink);
    await shot('forced-colours', sheet);
  }
  // WebKit cannot emulate forced colours; both engines draw for more contrast: every line in black.
  await page.emulateMedia({ forcedColors: 'none', contrast: 'more' });
  expect(await page.evaluate(() => matchMedia('(prefers-contrast: more)').matches)).toBe(true);
  await expect.poll(() => paint('line[stroke-dasharray]', 'stroke')).toBe('rgb(0, 0, 0)');
  expect(await paint('text', 'fill')).toBe('rgb(0, 0, 0)');
  await shot('more-contrast', sheet);
  // Dark forced colours with more contrast as well: the system's ink still wins over the more-contrast black, so the
  // figures stay light on the dark page instead of vanishing into it.
  await page.emulateMedia({ forcedColors: 'active', colorScheme: 'dark', contrast: 'more' });
  if (forced) {
    const { ink, canvas } = await systemColours(sheet);
    expect(ink).not.toBe(canvas);
    await expect.poll(() => paint('line[stroke-dasharray]', 'stroke')).toBe(ink);
    expect(await paint('path[stroke="#222222"]', 'stroke')).toBe(ink);
    expect(await paint('text', 'fill')).toBe(ink);
    expect(await paint('path[fill="#eeeeee"]', 'fill')).toBe(canvas);
    // Chromium draws the dark theme for real: light ink, where the more-contrast black would have vanished.
    if (browserName === 'chromium') expect(ink).not.toBe('rgb(0, 0, 0)');
    await shot('forced-colours-dark-more-contrast', sheet);
  }
  test.info().annotations.push({ type: 'contrast', description: `${browserName}: forced colours ${forced ? 'emulated' : 'not emulated; more contrast shown'}` });
});

test('a Cybersecurity sitting draws no Reference tool, sheet or region, and keeps its stored record unchanged (DEC-15)', async ({ page, appUrl, shot }) => {
  await seedSitting(page, sittingRecord({ id: 'e2e-legacy' }));
  await page.goto(appUrl);
  await resumeFromHome(page, 'e2e-legacy');
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await expect(page.locator('.ExamFrame__zone--right .ToolButton')).toHaveText([text.annotate, text.more]);
  await expect(page.locator(TOOL_PARTS)).toHaveCount(0);
  await button(page, text.directions).focus();
  expect(await regionCycle(page)).toEqual(['content', 'footer', 'header']);
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
  const record = JSON.stringify(await storedRecord(page, 'e2e-legacy'));
  expect(record).not.toMatch(/reference|calculator|"tools"/i);
  await shot('cybersecurity-sitting', 'viewport');
});
