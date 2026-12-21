import { readFile } from 'node:fs/promises';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { expectNoHorizontalOverflow } from './harness';
import {
  beginPlan, endSection, exportFromMore, leavePlan, planEntry, promptPane, resumeButton, routePlans, savedPlans, startSection,
} from './support/plan-flow';
import { calculatorText as words, ct } from '../src/text/calculator';
import { text } from '../src/text/catalogue';

/**
 * #350 in the browser: the shipped calculator panel in a plan sitting, over the synthetic form fx-calc
 * (exams/fixtures/fx-calc). Its five parts carry the calculator policies: scientific (keep), switchable (keep), off
 * (clear, which an off part never applies), graphing (keep) and graphing (clear). The calculator's state is the
 * attempt's own, so it is saved, exported, imported and
 * resumed with the responses, and never shared between attempts; the panel opens docked at the right, floats where it
 * is dragged, resized or moved from the keyboard, stays inside the content band whatever the window does, and closes
 * at once when access ends. Every test starts from an empty profile and types its own expressions, so the data is the
 * same on every run. Refresh the compiled form with
 * `uv run apcy compile-plan exams/fixtures/fx-calc -o app/e2e/fixtures/plans/fx-calc`.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FORM = 'fx-calc';
const TITLE = 'Synthetic Calculator Policies';

const button = (scope: Page | Locator, name: string) => scope.getByRole('button', { name, exact: true });
const opener = (page: Page) => button(page, text.toolCalculator);
const panelOf = (page: Page) => page.getByRole('dialog', { name: words.calculator });
const field = (scope: Locator, number: number) => scope.getByRole('textbox', { name: ct('expressionLabel', { number }), exact: true });
const result = (scope: Locator, number: number) => scope.locator('.CalcRow').nth(number - 1).locator('.CalcRow__result');
const texts = (scope: Locator) => scope.locator('.CalcRow__input').evaluateAll(inputs => inputs.map(input => (input as HTMLInputElement).value));
const heading = (page: Page, name: string) => page.getByRole('heading', { name, exact: true });

async function open(page: Page, appUrl: string) {
  await routePlans(page, [await planEntry(FORM)]);
  await page.goto(appUrl);
}

/** Types into expression `number` and presses Enter, which records the result and moves on. */
async function commit(panel: Locator, number: number, source: string) {
  await field(panel, number).fill(source);
  await field(panel, number).press('Enter');
}

/** The open attempt's saved calculator (`tools.calculator`), or the one of attempt `id`. */
async function stored(page: Page, id?: string): Promise<Record<string, unknown> | undefined> {
  const rows = await savedPlans(page) as { snapshot: { id: string; state: { tools: { calculator?: Record<string, unknown> } } } }[];
  return (id ? rows.find(row => row.snapshot.id === id) : rows[0])?.snapshot.state.tools.calculator;
}
/**
 * The saved calculator once the attempt's saved state has entered part `module`: its intro is drawn a moment before it
 * is saved, so a read at once could still see the part before.
 */
async function storedAtIntro(page: Page, module: string): Promise<Record<string, unknown> | undefined> {
  type Row = { snapshot: { state: { phase: unknown } } };
  await expect.poll(async () => ((await savedPlans(page)) as Row[])[0]?.snapshot.state.phase).toEqual({ kind: 'intro', module });
  return stored(page);
}
const storedTexts = async (page: Page, id?: string) =>
  ((await stored(page, id))?.expressions as { text: string }[] | undefined)?.map(expression => expression.text);

/** Opens the calculator from its header button: the panel opens with focus in the expression it types into. */
async function openPanel(page: Page): Promise<Locator> {
  await opener(page).click();
  const panel = panelOf(page);
  await expect(panel).toBeVisible();
  await expect(panel.locator('.CalcRow__input:focus')).toHaveCount(1);
  return panel;
}

type Box = { x: number; y: number; width: number; height: number };
const box = async (locator: Locator): Promise<Box> => (await locator.boundingBox())!;
/** The content band the panel lives in: the calculator's layer fills it exactly. */
const band = (page: Page) => box(page.locator('.ExamFrame__toolLayer'));
function expectInside(inner: Box, outer: Box) {
  expect(inner.x).toBeGreaterThanOrEqual(outer.x - 0.5);
  expect(inner.y).toBeGreaterThanOrEqual(outer.y - 0.5);
  expect(inner.x + inner.width).toBeLessThanOrEqual(outer.x + outer.width + 0.5);
  expect(inner.y + inner.height).toBeLessThanOrEqual(outer.y + outer.height + 0.5);
}

/**
 * The focused control is `name`, wholly inside the window (not only the frame, which is wider than a narrow window and
 * scrolls), and the panel is wholly inside the band.
 */
async function expectFocusShown(page: Page, name: string) {
  const focused = page.locator(':focus');
  await expect(focused).toHaveAccessibleName(name);
  const { width, height } = page.viewportSize()!;
  expectInside(await box(focused), { x: 0, y: 0, width, height });
  expectInside(await box(panelOf(page)), await band(page));
}

/** Presses on `handle`, moves by (dx, dy) in steps, as a hand would, and lets go. */
async function dragBy(page: Page, handle: Locator, dx: number, dy: number) {
  const start = await box(handle);
  const [x, y] = [start.x + start.width / 2, start.y + start.height / 2];
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + dx / 2, y + dy / 2, { steps: 4 });
  await page.mouse.move(x + dx, y + dy, { steps: 4 });
  await page.mouse.up();
}

/** Presses on `handle` and moves the pointer to (x, y) in the window. */
async function dragTo(page: Page, handle: Locator, x: number, y: number) {
  const start = await box(handle);
  await dragBy(page, handle, x - (start.x + start.width / 2), y - (start.y + start.height / 2));
}

test('each part offers the calculator its policy allows, keeps or clears it as the policy says, and a refused part draws nothing', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);

  // Section 1: scientific, keep. Closed, the header offers it; open, the panel says which calculator it is.
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  await shot('closed', 'viewport');
  let panel = await openPanel(page);
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'true');
  await expect(panel).toHaveAttribute('data-mode', 'scientific');
  await expect(panel.locator('.CalcPanel__mode')).toHaveText(words.modeScientific);
  await expect(panel.getByRole('radio', { name: words.modeGraphing })).toHaveCount(0);
  await commit(panel, 1, '2^10');
  await expect(result(panel, 1)).toHaveText('= 1024');
  await expect.poll(() => storedTexts(page)).toEqual(['2^10', '']);
  await shot('open-scientific', 'viewport');

  // It stays open from prompt to prompt, with the same rows; Close and Escape hand focus back to the button.
  await button(page, text.next).click();
  await expect(promptPane(page)).toHaveAccessibleName('Question 2');
  await expect(panel).toBeVisible();
  await expect(texts(panel)).resolves.toEqual(['2^10', '']);
  await button(panel, words.closeCalculator).click();
  await expect(panel).toHaveCount(0);
  await expect(opener(page)).toBeFocused();
  panel = await openPanel(page);
  await expect(texts(panel)).resolves.toEqual(['2^10', '']);
  await page.keyboard.press('Escape');
  await expect(panel).toHaveCount(0);
  await expect(opener(page)).toBeFocused();
  await endSection(page);

  // Section 2: switchable, keep. The rows come with it; the title bar holds the one mode switch (#377, on the #350
  // seam), and the mode it picks is kept with the attempt.
  await expect(heading(page, 'Section 2')).toBeFocused();
  await expect(page.locator('.CalcPanel')).toHaveCount(0);
  await startSection(page);
  panel = await openPanel(page);
  await expect(texts(panel)).resolves.toEqual(['2^10', '']);
  await expect(panel).toHaveAttribute('data-mode', 'scientific');
  const modes = panel.locator('.CalcPanel__bar').getByRole('radio');
  await expect(modes).toHaveCount(2);
  await expect(panel.getByRole('radio', { name: words.modeScientific })).toBeChecked();
  await expect(panel.locator('.Calc__toolbar').getByRole('radio', { name: words.modeGraphing })).toHaveCount(0);
  await shot('switchable-scientific', 'viewport');
  await panel.locator('.CalcPanel__bar .Segmented__option').filter({ hasText: new RegExp(`^${words.modeGraphing}$`) }).click();
  await expect(panel).toHaveAttribute('data-mode', 'graphing');
  await expect(panel.getByRole('radio', { name: words.modeGraphing })).toBeChecked();
  await expect(panel.locator('.Calc')).toHaveAttribute('data-mode', 'graphing');
  await expect.poll(async () => (await stored(page))?.mode).toBe('graphing');
  await shot('switchable-graphing', 'viewport');
  const kept = await stored(page);
  await endSection(page);

  // Section 3: off, with the profile's `clear` rule. No Calculator, no panel, no region; a part that offers none
  // applies no rule, so the saved state waits, untouched, from its intro to its end.
  await expect(heading(page, 'Section 3')).toBeFocused();
  expect(await storedAtIntro(page, 'm3')).toEqual(kept);
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  await expect(opener(page)).toHaveCount(0);
  await expect(page.locator('.ExamFrame__toolLayer, .CalcPanel, [data-region="calculator"]')).toHaveCount(0);
  await expect(page.locator('.ExamFrame__zone--right .ToolButton')).toHaveText([text.annotate, text.more]);
  expect(await stored(page)).toEqual(kept);
  await shot('off', 'viewport');
  await endSection(page);

  // Section 4: graphing, keep. It opens on what section 2 saved, before the part that was off.
  await expect(heading(page, 'Section 4')).toBeFocused();
  expect(await storedAtIntro(page, 'm4')).toEqual(kept);
  await startSection(page);
  panel = await openPanel(page);
  await expect(panel).toHaveAttribute('data-mode', 'graphing');
  await expect(texts(panel)).resolves.toEqual(['2^10', '']);
  await expect(result(panel, 1)).toHaveText('= 1024');
  expect(await stored(page)).toEqual(kept);
  await shot('graphing-kept-after-off', 'viewport');
  await endSection(page);

  // Section 5: graphing, clear. The profile's rule empties it on entry, whatever the parts before kept.
  await expect(heading(page, 'Section 5')).toBeFocused();
  expect(await storedAtIntro(page, 'm5')).toBeUndefined();
  await startSection(page);
  panel = await openPanel(page);
  await expect(panel).toHaveAttribute('data-mode', 'graphing');
  await expect(panel.locator('.CalcPanel__mode')).toHaveText(words.modeGraphing);
  await expect(texts(panel)).resolves.toEqual(['']);
  await shot('graphing-cleared', 'viewport');
});

test('the calculator is the attempt\'s own: kept through leaving, resuming, export and import, and never shared with another attempt', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  let panel = await openPanel(page);
  await commit(panel, 1, 'k=7');
  await commit(panel, 2, '3k');
  await expect(result(panel, 2)).toHaveText('= 21');
  await expect.poll(() => storedTexts(page)).toEqual(['k=7', '3k', '']);
  const first = (await savedPlans(page))[0].snapshot.id as string;
  const before = await stored(page);

  // Export carries it in the versioned file.
  const download = page.waitForEvent('download');
  await exportFromMore(page);
  const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8'));
  expect(exported.version).toBe(2);
  expect(exported.snapshot.state.tools.calculator).toEqual(before);

  // Leaving and resuming in a new window brings back the same rows, unchanged.
  await leavePlan(page);
  await page.reload();
  await resumeButton(page, TITLE, 1).press('Enter');
  await expect(promptPane(page)).toBeVisible();
  panel = await openPanel(page);
  await expect(texts(panel)).resolves.toEqual(['k=7', '3k', '']);
  await expect(result(panel, 2)).toHaveText('= 21');
  expect(await stored(page, first)).toEqual(before);
  await leavePlan(page);

  // The imported file resumes as its own attempt with the same calculator.
  await page.locator('.Home__file').setInputFiles({
    name: 'practice-attempt.json', mimeType: 'application/json',
    buffer: Buffer.from(JSON.stringify({ ...exported, snapshot: { ...exported.snapshot, id: 'imported' } })),
  });
  await expect(page.getByText('The attempt file was imported.')).toBeVisible();
  await resumeButton(page, TITLE, 2).press('Enter');
  panel = await openPanel(page);
  await expect(texts(panel)).resolves.toEqual(['k=7', '3k', '']);
  await leavePlan(page);

  // A new attempt starts empty, and what it types never reaches the others.
  await beginPlan(page, TITLE);
  await startSection(page);
  panel = await openPanel(page);
  await expect(texts(panel)).resolves.toEqual(['']);
  await commit(panel, 1, 'z=1');
  const rows = await savedPlans(page) as { snapshot: { id: string } }[];
  const third = rows.find(row => row.snapshot.id !== first && row.snapshot.id !== 'imported')!.snapshot.id;
  await expect.poll(() => storedTexts(page, third)).toEqual(['z=1', '']);
  expect(await stored(page, first)).toEqual(before);
  expect(await stored(page, 'imported')).toEqual(before);
  await leavePlan(page);
});

test('the panel floats where it is dragged, resized or moved by keyboard, stays inside the band whatever the window does, and docks again', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  const panel = await openPanel(page);
  await commit(panel, 1, '1+2');
  const content = page.locator('.ExamFrame__content');
  const title = panel.locator('.CalcPanel__title');
  const move = button(panel, words.movePanel);
  const grip = button(panel, words.resizePanel);

  // Docked, as it opens: the band narrows by the panel's width, so the panel covers nothing.
  await expect(panel).toHaveAttribute('data-placement', 'docked');
  let area = await band(page);
  const docked = await box(panel);
  expect(docked.width).toBeCloseTo(400, 0);
  expect((await box(content)).x + (await box(content)).width).toBeLessThanOrEqual(docked.x + 0.5);
  await expect(button(panel, words.dockPanel)).toHaveCount(0);

  // Dragging the title bar floats it over the band, which takes its full width back; focus stays where it was.
  await dragBy(page, title, -360, 0);
  await expect(panel).toHaveAttribute('data-placement', 'floating');
  await expect(field(panel, 2)).toBeFocused();
  const dragged = await box(panel);
  expect(dragged.x).toBeCloseTo(docked.x - 360, 0);
  expect((await box(content)).width).toBeCloseTo(area.width, 0);
  expectInside(dragged, area);
  await shot('dragged', 'viewport');

  // The grip resizes it from its corner; the opposite corner stays put.
  await dragBy(page, grip, 60, -200);
  const resized = await box(panel);
  expect(resized.x).toBeCloseTo(dragged.x, 0);
  expect(resized.y).toBeCloseTo(dragged.y, 0);
  expect(resized.width).toBeCloseTo(dragged.width + 60, 0);
  expect(resized.height).toBeCloseTo(dragged.height - 200, 0);
  await shot('resized', 'viewport');

  // Dragged off the window's corner, it stops at the band's edge.
  await dragTo(page, title, 2, 799);
  let clamped = await box(panel);
  expectInside(clamped, area);
  expect(clamped.x).toBeCloseTo(area.x, 0);
  expect(clamped.y + clamped.height).toBeCloseTo(area.y + area.height, 0);
  await shot('clamped-drag', 'viewport');

  // The keyboard moves and resizes it from its handles, in steps, never past the band.
  await move.focus();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowUp');
  let moved = await box(panel);
  expect(moved.x).toBeCloseTo(clamped.x + 16, 0);
  expect(moved.y).toBeCloseTo(clamped.y - 16, 0);
  await expectFocusShown(page, words.movePanel);
  await page.keyboard.press('Shift+ArrowRight');
  expect((await box(panel)).x).toBeCloseTo(moved.x + 64, 0);
  for (let step = 0; step < 6; step += 1) {
    await page.keyboard.press('Shift+ArrowLeft');
    await expectFocusShown(page, words.movePanel);
  }
  expect((await box(panel)).x).toBeCloseTo(area.x, 0);
  await grip.focus();
  const sized = await box(panel);
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowUp');
  await expectFocusShown(page, words.resizePanel);
  moved = await box(panel);
  expect(moved.width).toBeCloseTo(sized.width + 16, 0);
  expect(moved.height).toBeCloseTo(sized.height - 16, 0);

  // Into the band's bottom right corner, then the window shrinks: the panel stays whole inside the smaller band.
  await dragTo(page, title, 1278, 799);
  clamped = await box(panel);
  expect(clamped.x + clamped.width).toBeCloseTo(area.x + area.width, 0);
  await expectNoHorizontalOverflow(page);
  await page.setViewportSize({ width: 1000, height: 620 });
  area = await band(page);
  clamped = await box(panel);
  expectInside(clamped, area);
  expect(clamped.x + clamped.width).toBeCloseTo(area.x + area.width, 0);
  expect(clamped.y + clamped.height).toBeCloseTo(area.y + area.height, 0);
  await expectNoHorizontalOverflow(page);
  await shot('clamped-viewport', 'viewport');

  // Closing and opening keeps where it was; Dock puts it back at the right, and the rows are as typed throughout.
  await button(panel, words.closeCalculator).click();
  await expect(opener(page)).toBeFocused();
  await opener(page).click();
  await expect(panel).toHaveAttribute('data-placement', 'floating');
  expect(await box(panel)).toEqual(clamped);
  await button(panel, words.dockPanel).click();
  await expect(panel).toHaveAttribute('data-placement', 'docked');
  await expect(move).toBeFocused();
  await expectFocusShown(page, words.movePanel);
  const redocked = await box(panel);
  expect(redocked.x + redocked.width).toBeCloseTo(area.x + area.width, 0);
  expect((await box(content)).x + (await box(content)).width).toBeLessThanOrEqual(redocked.x + 0.5);
  await expect(texts(panel)).resolves.toEqual(['1+2', '']);
  await expect.poll(() => storedTexts(page)).toEqual(['1+2', '']);
});

test('the five-minute notice leaves the panel inside the band, and expiry closes it and stops every key reaching it', async ({ page, appUrl, shot }) => {
  await page.clock.install();
  await open(page, appUrl);
  await beginPlan(page, TITLE, 'Standard');
  await startSection(page);
  const timer = page.getByRole('timer', { name: text.timeRemaining });
  await expect(timer).toContainText('10:00');
  const panel = await openPanel(page);
  await commit(panel, 1, '6*7');
  await expect(result(panel, 1)).toHaveText('= 42');
  // Float it to the band's bottom, where the notice's room comes from.
  await dragTo(page, panel.locator('.CalcPanel__title'), 640, 799);
  await expect(panel).toHaveAttribute('data-placement', 'floating');

  await page.clock.fastForward(5 * 60_000);
  const notice = page.locator('.Timer__notice');
  await expect(notice).toContainText(text.fiveMinuteNotice);
  expectInside(await box(panel), await band(page));
  await expect(panel.locator('.CalcRow__input:focus')).toHaveCount(1);
  await shot('five-minute-notice-open', 'viewport');
  await page.keyboard.press('Escape');
  await expect(panel).toHaveCount(0);
  await shot('five-minute-notice-closed', 'viewport');

  // Open, with focus in an expression, as time runs out.
  await opener(page).click();
  await expect(field(panel, 1)).toBeFocused();
  await field(panel, 2).focus();
  await expect.poll(() => storedTexts(page)).toEqual(['6*7', '']);
  const before = await stored(page);
  await page.clock.fastForward(5 * 60_000);
  await expect(heading(page, 'Section 2')).toBeFocused();
  await expect(page.locator('.CalcPanel, .ExamFrame__toolLayer, .Calc')).toHaveCount(0);
  await shot('expired', 'viewport');
  // Keys typed after the end change nothing, anywhere.
  await page.keyboard.type('99');
  await page.keyboard.press('Enter');
  await page.keyboard.press('Escape');
  expect(await stored(page)).toEqual(before);

  // The next part, switchable and keep, opens with the rows as they were when time ran out.
  await startSection(page);
  const next = await openPanel(page);
  await expect(texts(next)).resolves.toEqual(['6*7', '']);
});

for (const [name, viewport, scale] of [
  ['320', { width: 320, height: 420 }, 1],
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['zoom-200', { width: 640, height: 384 }, 2],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('every control of the panel is reachable by keyboard, in order, and comes into view', async ({ page, appUrl, shot }) => {
      await open(page, appUrl);
      await beginPlan(page, TITLE);
      await startSection(page);
      await button(page, text.directions).focus();
      await page.keyboard.press('Tab');
      await expect(opener(page)).toBeFocused();
      await expect(opener(page)).toBeInViewport();
      await page.keyboard.press('Enter');
      const panel = panelOf(page);
      await expect(field(panel, 1)).toBeFocused();
      await expect(field(panel, 1)).toBeInViewport();
      await commit(panel, 1, '5!');
      await expect(result(panel, 1)).toHaveText('= 120');
      await shot(`${name}-open`, 'viewport');

      // Walk the panel from its first control to its last with Tab: each stop shows on screen when it takes focus.
      await button(panel, words.movePanel).focus();
      const stops: string[] = [];
      for (let step = 0; step < 300; step += 1) {
        const stop = await page.evaluate(() => {
          const element = document.activeElement as HTMLElement | null;
          if (!element?.closest('.CalcPanel')) return null;
          const rect = element.getBoundingClientRect();
          const shown = rect.right > 0 && rect.bottom > 0 && rect.left < innerWidth && rect.top < innerHeight;
          return { name: element.getAttribute('aria-label') ?? element.textContent?.trim() ?? element.tagName, shown };
        });
        if (!stop) break;
        expect(stop.shown, `${stop.name} is on screen when focused`).toBe(true);
        stops.push(stop.name);
        await page.keyboard.press('Tab');
      }
      expect(stops[0]).toBe(words.movePanel);
      expect(stops).toContain(words.closeCalculator);
      expect(stops).toContain(ct('expressionLabel', { number: 2 }));
      expect(stops[stops.length - 1]).toBe(words.resizePanel);
      // Past the panel, the footer.
      await expect(page.locator('.ExamFrame__footer :focus')).toHaveCount(1);

      // The handles work from the keyboard here too. The frame is wider and taller than the window, so a handle can
      // be carried out of the window: after every step the panel stays inside the band, and the frame scrolls to keep
      // the focused handle wholly on screen.
      await button(panel, words.movePanel).focus();
      for (const key of [
        ...Array<string>(9).fill('Shift+ArrowLeft'), ...Array<string>(6).fill('Shift+ArrowDown'),
        'ArrowRight', 'ArrowUp', ...Array<string>(4).fill('Shift+ArrowUp'), ...Array<string>(9).fill('Shift+ArrowRight'),
      ]) {
        await page.keyboard.press(key);
        await expectFocusShown(page, words.movePanel);
      }
      await expect(panel).toHaveAttribute('data-placement', 'floating');
      for (const key of ['Shift+ArrowLeft', 'Shift+ArrowLeft', 'Shift+ArrowLeft', 'Shift+ArrowDown']) {
        await page.keyboard.press(key);
        await expectFocusShown(page, words.movePanel);
      }
      await shot(`${name}-floating`, 'viewport');
      await button(panel, words.resizePanel).focus();
      for (const key of [...Array<string>(4).fill('Shift+ArrowRight'), ...Array<string>(3).fill('Shift+ArrowDown'), 'ArrowLeft', 'ArrowUp']) {
        await page.keyboard.press(key);
        await expectFocusShown(page, words.resizePanel);
      }
      await shot(`${name}-resized`, 'viewport');

      // Dock from the keyboard: focus moves to Move panel where the docked panel is, and that is on screen too.
      await button(panel, words.dockPanel).focus();
      await page.keyboard.press('Enter');
      await expect(panel).toHaveAttribute('data-placement', 'docked');
      await expectFocusShown(page, words.movePanel);
      await shot(`${name}-docked-again`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(panel).toHaveCount(0);
      await expect(opener(page)).toBeFocused();
    });
  });
}
