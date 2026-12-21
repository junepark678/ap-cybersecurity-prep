import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import vm from 'node:vm';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { distDir } from './support/paths.ts';
import {
  assistiveClick, characterMiddle, collected, countedClick, doubleClickReleasedAt, drag, holdWeakly, onePixelDrag, outside, pressEnterOn,
  scriptedClickInside, selectedText, selectionReaches, shiftClick,
} from './support/choice-gestures.ts';
import { EXAM_PROFILES } from '../src/content/generated/profiles.ts';
import { calculatorText, ct } from '../src/text/calculator.ts';
import { t, text } from '../src/text/catalogue.ts';
import { referenceText } from '../src/text/reference.ts';

/**
 * Plan forms through the subject view (#341), on the plan lab (dist/gallery-plan.html, development builds): the shipped
 * exam frame, policy tools, directions, navigator, review grid and response placeholders over the committed v2
 * fixtures fx-paper4 (weighted-rubric) and fx-branch (raw-tallies), then each profile's score breakdown. The lab keeps
 * its work per form in local storage, which each test starts empty, so every run is the same.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const section = (label: string) => t('sectionTitle', { label });
/** An included prompt's name, with the part it comes from (F2). */
const includedPrompt = (label: string) => t('planIncludeFrom', { number: 1, section: section(label) });

async function openLab(page: Page, appUrl: string, query: string) {
  await page.goto(new URL(`gallery-plan.html?${query}`, appUrl).href);
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}

const frame = (page: Page) => ({
  title: page.locator('.ExamFrame__title'),
  directions: page.getByRole('button', { name: text.directions, exact: true }),
  calculator: page.getByRole('button', { name: text.toolCalculator, exact: true }),
  reference: page.getByRole('button', { name: text.toolReference, exact: true }),
  annotate: page.getByRole('button', { name: text.annotate, exact: true }),
  more: page.getByRole('button', { name: text.more, exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
});

/** From a part's last question through its review page to the next part's first question. */
async function nextPart(page: Page, label: string) {
  await frame(page).next.click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  await frame(page).next.click();
  await expect(frame(page).title).toHaveText(section(label));
}

const labRecord = (page: Page, form: string) => page.evaluate(id => localStorage.getItem(`apcy-plan-lab:${id}`), form);

// eslint-disable-next-line @typescript-eslint/no-explicit-any -- test data: authored plans as JSON
type Json = Record<string, any>;
type LabData = Record<string, { plan: Json; keys: Json; profile?: Json }>;

/** The lab's forms as the development build wrote them to dist/gallery-plan-data.js. */
function builtLabData(): LabData {
  const sandbox: Record<string, unknown> = {};
  sandbox.self = sandbox;
  vm.createContext(sandbox);
  vm.runInContext(readFileSync(join(distDir(), 'gallery-plan-data.js'), 'utf8'), sandbox);
  return JSON.parse(JSON.stringify(sandbox.APCY_PLAN_LAB)) as LabData;
}

/**
 * Serves the lab its built forms after `edit` has changed a copy: test data only, never written to the build. The
 * lab checks an edited plan like any other, against a profile the test passes where the committed ones will not do.
 */
async function serveLab(page: Page, edit: (data: LabData) => void) {
  const data = builtLabData();
  edit(data);
  const body = `self.APCY_PLAN_LAB = ${JSON.stringify(data)};\n`;
  await page.route('**/gallery-plan-data.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body }));
}

/** Puts fx-branch under a profile the committed set does not have: its own, with another option count or scoring. */
function underTestProfile(data: LabData, changes: Json) {
  data['fx-branch'].plan.profile = 'test-lab/1';
  data['fx-branch'].profile = {
    id: 'test-lab/1', option_count: 4, max_form_items: 200, subjects: ['synthetic'], scoring: 'raw-tallies',
    policies: { review: ['none', 'module', 'all'], calculator: ['off', 'scientific', 'graphing', 'switchable'], onEnter: ['keep', 'clear'], reference: [false] },
    ...changes,
  };
}

test('a paper item draws its stem through the formula renderer and takes a done mark, with no calculator where the policy is off', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  const ui = frame(page);
  await expect(ui.title).toHaveText(section('1'));
  await expect(ui.calculator).toHaveCount(0);
  await expect(ui.reference).toHaveCount(0);
  await expect(ui.position).toHaveText(t('questionPosition', { number: 1, total: 1 }));
  const pane = page.getByRole('region', { name: t('questionLabel', { number: 1 }) });
  await expect(pane).toHaveAttribute('data-kind', 'paper');
  await expect(pane.getByRole('math', { name: 'a squared plus b squared equals c squared' })).toBeVisible();
  await expect(pane.getByRole('math', { name: 'Quadratic formula' })).toBeVisible();
  // The authored alt text names the table's box (R8), and the diagram reads as ordered steps, through the #342 renderer.
  await expect(pane.getByRole('region', { name: 'A two-column state table' }).getByRole('table')).toContainText('ready');
  await expect(pane.getByRole('group', { name: 'Diagram: A request moves from client to server' }).getByRole('listitem'))
    .toHaveText([/Client\s*Leads to step 2/, /Server\s*End of diagram/]);
  const done = pane.getByRole('checkbox', { name: text.paperDone });
  await expect(done).not.toBeChecked();
  await shot('frame-paper', 'viewport');
  await done.check();
  await expect(done).toBeChecked();
  // The navigator shows it answered, by the same grid as a legacy section.
  await ui.position.click();
  const grid = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(grid).toBeVisible();
  await expect(grid.locator('.QuestionCell').first()).toHaveClass(/QuestionCell--answered/);
  await shot('navigator-paper', 'viewport');
  await page.keyboard.press('Escape');
  await expect(grid).toHaveCount(0);
  await expect(ui.position).toBeFocused();
});

test('a typed item names its pending box, and the graphing calculator policy opens its panel from the header', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  const ui = frame(page);
  await expect(page.getByRole('region', { name: t('questionLabel', { number: 1 }) })).toHaveAttribute('data-kind', 'typed');
  await expect(page.locator('.Response--typed')).toHaveText(text.typedPending);
  await expect(ui.calculator).toBeVisible();
  await expect(ui.calculator).toHaveAttribute('aria-haspopup', 'dialog');
  await ui.calculator.click();
  // The shipped calculator (#350), in the mode the part allows; Close hands focus back to the button.
  const panel = page.getByRole('dialog', { name: calculatorText.calculator });
  await expect(panel).toBeVisible();
  await expect(panel).toHaveAttribute('data-mode', 'graphing');
  await expect(panel.locator('.Calc')).toHaveAttribute('data-mode', 'graphing');
  await expect(ui.calculator).toHaveAttribute('aria-expanded', 'true');
  await shot('frame-typed-calculator', 'viewport');
  await panel.getByRole('button', { name: calculatorText.closeCalculator }).click();
  await expect(panel).toHaveCount(0);
  await expect(ui.calculator).toBeFocused();

  // Header order: Directions, then the policy tool, then Annotate and More.
  await ui.directions.focus();
  const order: string[] = [];
  for (let step = 0; step < 3; step += 1) {
    await page.keyboard.press('Tab');
    order.push(await page.evaluate(() => document.activeElement?.textContent?.trim() ?? ''));
  }
  expect(order).toEqual([text.toolCalculator, text.annotate, text.more]);
});

test('a numeric item keeps its answer exactly as typed under its own label', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  await nextPart(page, '3');
  const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
  await expect(field).toHaveAccessibleDescription(`${text.numericHint} ${t('numericCount', { count: 0, limit: 5 })}`);
  await field.fill(' 0.125 ');
  await expect(field).toHaveValue(' 0.125 ');
  // Kept as typed, and named a format problem (#372): the spaces are not trimmed away.
  await expect(page.locator('.Response--numeric')).toHaveAttribute('data-state', 'invalid');
  await expect(page.locator('.Response__status')).toHaveText(text.numericProblemSpace);
  await shot('frame-numeric', 'viewport');
  // Tab leaves the field for the footer, in order.
  await page.keyboard.press('Tab');
  await expect(frame(page).position).toBeFocused();
});

test('a part that includes earlier parts shows them read-only, and its directions list its policy', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  for (const label of ['2', '3', '4']) await nextPart(page, label);
  for (const label of ['1', '2'])
    await expect(page.getByRole('region', { name: t('includedFrom', { section: section(label) }) })).toBeVisible();
  await expect(frame(page).calculator).toHaveCount(0);
  await frame(page).directions.click();
  const directions = page.locator('.DirectionsPanel');
  await expect(directions).toContainText('Read each prompt carefully.');
  await expect(directions).toContainText(text.toolsNoCalculator);
  await expect(directions).toContainText(t('toolsIncludes', { parts: t('listPair', { first: section('1'), second: section('2') }) }));
  // The lab sits untimed, so its directions give no timer guidance (R10).
  await expect(directions).not.toContainText(text.defaultTimer);
  await shot('frame-includes-directions', 'viewport');
});

test('a permitted calculator is described as permitted with how to open it, and an untimed part has no timer guidance (R10)', async ({ page, appUrl }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  await frame(page).directions.click();
  const directions = page.locator('.DirectionsPanel');
  await expect(directions).toContainText(t('toolsCalculator', { mode: text.calculatorGraphing }));
  await expect(directions).not.toContainText('not part of this build');
  await expect(directions).not.toContainText('is available');
  await expect(directions).not.toContainText(text.defaultTimer);
});

test('choice items draw the profile\'s four letters as one radio group, and marks reach the review grid', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-branch');
  const group = page.getByRole('radiogroup', { name: text.answerChoices });
  await expect(group.getByRole('radio')).toHaveCount(4);
  await expect(group.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D']);
  // One Tab stop: focus lands on A, the arrows move, Space chooses.
  await page.getByRole('button', { name: text.markForReview }).focus();
  await page.keyboard.press('Tab');
  await expect(group.getByRole('radio').first()).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Space');
  await expect(group.getByRole('radio').nth(1)).toHaveAttribute('aria-checked', 'true');
  await page.getByRole('button', { name: text.markForReview }).click();
  await shot('frame-choice', 'viewport');
  for (let step = 0; step < 4; step += 1) await frame(page).next.click();
  const card = page.getByRole('region', { name: t('sectionQuestions', { section: section('1') }) });
  const cells = card.locator('.QuestionCell');
  await expect(cells).toHaveCount(4);
  await expect(cells.first()).toHaveClass(/QuestionCell--answered/);
  await expect(cells.first()).toHaveClass(/QuestionCell--marked/);
  await expect(cells.nth(1)).toHaveClass(/QuestionCell--blank/);
  await shot('review-choice', 'viewport');
});

test.describe('a gesture that selects text in a choice changes nothing (#447, ADR 0005 section 5)', () => {
  // fx-branch question 1: each option's text is its letter.
  const ITEM = 'fx-branch-r1-q01';
  const choice = (page: Page, letter: string) => page.locator(`.PlanLab__choices .Choice[data-option="${letter}"]`);
  const words = (page: Page, letter: string) => choice(page, letter).locator('.Choice__text');
  const savedChoice = async (page: Page) => (JSON.parse(await labRecord(page, 'fx-branch') ?? '{}') as { choices?: Record<string, string> }).choices?.[ITEM] ?? null;
  /** C chosen and saved: where each gesture starts. */
  async function chosenC(page: Page, appUrl: string) {
    await openLab(page, appUrl, 'form=fx-branch');
    await choice(page, 'C').click();
    await expect.poll(() => savedChoice(page)).toBe('C');
  }
  /** The answer on screen and as saved; the plan lab draws no strikes. */
  async function expectState(page: Page, selected: string | null) {
    for (const letter of ['A', 'B', 'C', 'D']) await expect(choice(page, letter), `${letter} checked`).toHaveAttribute('aria-checked', String(letter === selected));
    await expect(page.locator('.PlanLab__choices .Choice--eliminated')).toHaveCount(0);
    await expect.poll(() => savedChoice(page)).toBe(selected);
  }
  async function expectAfterReload(page: Page, selected: string | null) {
    await page.reload();
    await page.evaluate(() => document.fonts.ready.then(() => undefined));
    await expect(page.locator('.PlanLab__choices')).toBeVisible();
    await expectState(page, selected);
  }
  /** The middle of B's text, and a point in the gap between B and C, outside every choice. */
  async function points(page: Page) {
    const middle = await characterMiddle(words(page, 'B'), 0);
    const [b, c] = [await choice(page, 'B').boundingBox(), await choice(page, 'C').boundingBox()];
    const gap = { x: Math.round(middle.x), y: Math.round((b!.y + b!.height + c!.y) / 2) };
    expect(await outside(page, gap, '.Choice'), 'the gap is outside every choice').toBe(true);
    return { text: { x: Math.round(middle.x), y: middle.y }, gap };
  }

  test('a double or triple click, with the second press released on the choice or in the gap below it, after a reload too (R19)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    await words(page, 'B').dblclick();
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B')), 'the double click selected B\'s text').toBe(true);
    await words(page, 'B').click({ clickCount: 3 });
    await expectState(page, 'C');
    const { text, gap } = await points(page);
    await doubleClickReleasedAt(page, text, gap);
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B'))).toBe(true);
    await expectAfterReload(page, 'C');
    // A single click still chooses at once, and so does the keyboard.
    await words(page, 'B').click();
    await expect(choice(page, 'B'), 'no wait for a second click').toHaveAttribute('aria-checked', 'true', { timeout: 250 });
    await expectState(page, 'B');
    await choice(page, 'D').focus();
    await page.keyboard.press('Space');
    await expectState(page, 'D');
  });

  test('a 1 px drag across a character, after a reload too (R20)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    await onePixelDrag(page, words(page, 'B'), 0);
    await expectState(page, 'C');
    expect(await selectedText(page), 'the one character').toBe('B');
    await expectAfterReload(page, 'C');
  });

  test('a Shift-click that extends a selection in the chosen choice does not clear it, after a reload too (R20)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    // B chosen by a plain click, which leaves the caret before its letter; a Shift-click past the letter extends the
    // selection over it and must not clear B (DEC-33).
    const middle = await characterMiddle(words(page, 'B'), 0);
    const box = (await words(page, 'B').boundingBox())!;
    await page.mouse.click(Math.round(box.x + 1), middle.y);
    await expectState(page, 'B');
    await shiftClick(page, { x: Math.round(middle.x) + 3, y: middle.y });
    await expectState(page, 'B');
    expect(await selectedText(page), 'the Shift-click selected the letter').toBe('B');
    await expectAfterReload(page, 'B');
  });

  test('assistive technology chooses even after a drag left text selected in the choice, after a reload too (R22)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const { text, gap } = await points(page);
    await drag(page, { x: text.x - 3, y: text.y }, gap);
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B'))).toBe(true);
    await assistiveClick(choice(page, 'B'));
    await expectState(page, 'B');
    await expectAfterReload(page, 'B');
  });

  for (const [name, key, start] of [['Enter', 'Enter', 'C'], ['Space', 'Space', null]] as const) {
    test(`${name} on the choice while a press that selects its text is held keeps that answer, after a reload too (R24)`, async ({ page, appUrl }) => {
      // From C chosen, or (Space) from no answer at all.
      if (start) await chosenC(page, appUrl);
      else await openLab(page, appUrl, 'form=fx-branch');
      await expectState(page, start);
      // A press on B's letter held after a 1 px move across its middle, which selects it.
      const middle = await characterMiddle(words(page, 'B'), 0);
      await page.mouse.move(Math.floor(middle.x), middle.y);
      await page.mouse.down();
      await page.mouse.move(Math.floor(middle.x) + 1, middle.y);
      expect(await selectedText(page), 'the held press selects B\'s letter').toBe('B');
      await expect(choice(page, 'B'), 'the press focused B').toBeFocused();
      await page.keyboard.press(key);
      await expectState(page, 'B');
      // The release ends a press begun before that answer: it puts nothing back.
      await page.mouse.up();
      await expectState(page, 'B');
      await expectAfterReload(page, 'B');
    });
  }

  test('assistive technology choosing between the clicks of a double click keeps its answer, after a reload too (R25)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const { text } = await points(page);
    await page.mouse.click(text.x, text.y);
    await expectState(page, 'B');
    await assistiveClick(choice(page, 'A'));
    await expectState(page, 'A');
    await countedClick(page, 2);
    await expectState(page, 'A');
    expect(await selectionReaches(choice(page, 'B')), 'the double click selected B\'s letter').toBe(true);
    await expectAfterReload(page, 'A');
  });

  test('assistive technology choosing during the second press keeps its answer through a third click, after a reload too (R25)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const { text } = await points(page);
    await page.mouse.click(text.x, text.y);
    await expectState(page, 'B');
    await page.mouse.down({ clickCount: 2 });
    await assistiveClick(choice(page, 'A'));
    await expectState(page, 'A');
    await page.mouse.up({ clickCount: 2 });
    await expectState(page, 'A');
    await countedClick(page, 3);
    await expectState(page, 'A');
    expect(await selectionReaches(choice(page, 'B')), 'the triple click selected B\'s text').toBe(true);
    await expectAfterReload(page, 'A');
  });

  test('assistive technology chooses while a press that selects text is held, and that press then chooses nothing (R22)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const d = await characterMiddle(words(page, 'D'), 0);
    await page.mouse.move(Math.floor(d.x), d.y);
    await page.mouse.down();
    await page.mouse.move(Math.floor(d.x) + 40, d.y, { steps: 4 });
    expect(await selectionReaches(choice(page, 'D')), 'the held press selects D\'s letter').toBe(true);
    await assistiveClick(choice(page, 'A'));
    await expectState(page, 'A');
    await page.mouse.up();
    await expectState(page, 'A');
    await expectAfterReload(page, 'A');
  });

  test('a script clicking the choice inside the first click keeps its change, after a reload too (R29)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const { text } = await points(page);
    // Inside the first click's dispatch a script clicks B again, which clears it (DEC-33).
    await scriptedClickInside(page, '.PlanLab__choices .Choice[data-option="B"]', '.PlanLab__choices .Choice[data-option="B"]');
    await page.mouse.click(text.x, text.y);
    await expectState(page, null);
    await countedClick(page, 2);
    await expectState(page, null);
    expect(await selectionReaches(choice(page, 'B')), 'the double click selected B\'s letter').toBe(true);
    await expectAfterReload(page, null);
  });

  test('Enter on an unrelated control between the clicks of a double click still lets it put the answer back (R30)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const start = await points(page);
    await page.mouse.click(start.text.x, start.text.y);
    await expectState(page, 'B');
    // Mark for Review, from the keyboard: a click with no count that changes no answer.
    const mark = page.getByRole('button', { name: text.markForReview, exact: true });
    await pressEnterOn(mark);
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
    await expectState(page, 'B');
    const again = await points(page);
    await page.mouse.move(again.text.x, again.text.y);
    await countedClick(page, 2);
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B')), 'the double click selected B\'s letter').toBe(true);
    await expectAfterReload(page, 'C');
  });

  for (const [name, start, control] of [['Next', 1, 'next'], ['Back', 2, 'back']] as const) {
    test(`a press held on a choice while ${name} opens another prompt chooses nothing there, after a reload too (R34)`, async ({ page, appUrl }) => {
      const item = (n: number) => page.locator(`.QuestionPane[data-item="fx-branch-r1-q0${n}"]`);
      const saved = async () => (JSON.parse(await labRecord(page, 'fx-branch') ?? '{}') as { choices?: Record<string, string> }).choices ?? {};
      /** Nothing chosen on screen, and no prompt saved with an answer. */
      const expectBlank = async () => {
        await expect(page.locator('.PlanLab__choices .Choice[aria-checked="true"]'), 'nothing chosen on screen').toHaveCount(0);
        await expect.poll(saved).toEqual({});
      };
      await openLab(page, appUrl, 'form=fx-branch');
      if (start === 2) await frame(page).next.click();
      await expect(item(start)).toBeVisible();
      const { text: point } = await points(page);
      await page.mouse.move(point.x, point.y);
      await page.mouse.down();
      await pressEnterOn(frame(page)[control]);
      await expect(item(3 - start)).toBeVisible();
      expect(await outside(page, point, '.Choice[data-option="B"]'), 'the release lands on the other prompt\'s B').toBe(false);
      await page.mouse.up();
      await expectBlank();
      await page.reload();
      await expect(item(3 - start)).toBeVisible();
      await expectBlank();
    });
  }

  test('keeps nothing of a prompt left with a gesture unfinished (R26)', async ({ page, appUrl, browserName }) => {
    await chosenC(page, appUrl);
    await holdWeakly(choice(page, 'B'), 'B');
    const { text } = await points(page);
    // One click, which a second could still join, then Next from the keyboard.
    await page.mouse.click(text.x, text.y);
    await pressEnterOn(frame(page).next);
    await expect(page.locator(`.QuestionPane[data-item="${ITEM}"]`)).toHaveCount(0);
    await page.mouse.move(5, 5);
    await expect.poll(collected(page, browserName, 'B'), { timeout: 15_000 }).toBe(true);
  });
});

test('a five-option profile draws five choices in one column, the fifth under the fourth at full width (R1)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => {
    underTestProfile(data, { option_count: 5 });
    for (const module of data['fx-branch'].plan.modules) for (const item of module.items) item.options = [...item.options, 'Synthetic option E.'];
  });
  await openLab(page, appUrl, 'form=fx-branch');
  const group = page.getByRole('radiogroup', { name: text.answerChoices });
  await expect(group.getByRole('radio')).toHaveCount(5);
  await expect(group.locator('.Choice__badge')).toHaveText(['A', 'B', 'C', 'D', 'E']);
  const boxes = await group.getByRole('radio').evaluateAll(radios => radios.map(radio => {
    const { x, y, width, height } = radio.getBoundingClientRect();
    return { x, y, width, height };
  }));
  for (const box of boxes) {
    expect(Math.abs(box.x - boxes[0].x), 'every choice starts at A\'s left edge').toBeLessThanOrEqual(1);
    expect(Math.abs(box.width - boxes[0].width), 'every choice is as wide as A').toBeLessThanOrEqual(1);
    expect(box.height, 'no choice is squeezed into a narrow column').toBeLessThan(120);
  }
  boxes.slice(1).forEach((box, index) => expect(box.y, `${'BCDE'[index]} sits below the choice before it`).toBeGreaterThan(boxes[index].y + boxes[index].height));
  // E is reached and chosen like the others: arrows move, Space chooses.
  await page.getByRole('button', { name: text.markForReview }).focus();
  await page.keyboard.press('Tab');
  await page.keyboard.press('End');
  await expect(group.getByRole('radio').nth(4)).toBeFocused();
  await page.keyboard.press('Space');
  await expect(group.getByRole('radio').nth(4)).toHaveAttribute('aria-checked', 'true');
  await expectNoHorizontalOverflow(page);
  await shot('frame-choice-five', 'viewport');
});

test('an authored question number is shown as written, apart from its place in the part, and the item is still told apart by its id (R7, R14)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => { data['fx-branch'].plan.modules[0].items[0].number = 17; });
  await openLab(page, appUrl, 'form=fx-branch');
  const pane = page.getByRole('region', { name: t('questionLabel', { number: 17 }) });
  await expect(pane).toHaveAttribute('data-item', 'fx-branch-r1-q01');
  await expect(pane.locator('.QuestionBar__number')).toHaveText('17');
  // The first of four questions is numbered 17: the pill says both, never "Question 17 of 4" (R14).
  await expect(frame(page).position).toHaveText(t('questionPositionAuthored', { number: 17, ordinal: 1, total: 4 }));
  await expect(frame(page).position).toHaveText('Question 17 (1 of 4)');
  await shot('pill-authored-number', 'viewport');
  await frame(page).position.click();
  const grid = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(grid.locator('.QuestionCell__number')).toHaveText(['17', '2', '3', '4']);
  await shot('navigator-authored-number', 'viewport');
  await grid.getByRole('button', { name: new RegExp(`^${t('cellQuestion', { number: 2 })},`) }).click();
  await expect(page.getByRole('region', { name: t('questionLabel', { number: 2 }) })).toHaveAttribute('data-item', 'fx-branch-r1-q02');
  // Where the authored number is the place, the pill reads plainly.
  await expect(frame(page).position).toHaveText(t('questionPosition', { number: 2, total: 4 }));
});

test('review follows the part\'s policy: none has no review page, all lists the included prompts, which open read only (R2)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => {
    data['fx-paper4'].plan.modules[0].review = 'none';
    data['fx-paper4'].plan.modules[3].review = 'all';
  });
  await openLab(page, appUrl, 'form=fx-paper4');
  const ui = frame(page);
  // Section 1 has review "none": no Go to Review Page, and Next from its last prompt goes straight on.
  await ui.position.click();
  const navigator = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('1') }) });
  await expect(navigator).toBeVisible();
  await expect(navigator.getByRole('button', { name: text.goToReview })).toHaveCount(0);
  await page.keyboard.press('Escape');
  await ui.next.click();
  await expect(ui.title).toHaveText(section('2'));
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toHaveCount(0);
  await nextPart(page, '3');
  await nextPart(page, '4');
  // Section 4 has review "all": Next walks its own prompt, then the included ones, read only, then review.
  await ui.next.click();
  const included = page.getByRole('region', { name: includedPrompt('1'), exact: true });
  await expect(included).toHaveAttribute('data-item', 'fx-paper4-m1-q01');
  await expect(included).toHaveAttribute('data-readonly', '');
  await expect(included.getByRole('checkbox', { name: text.paperDone })).toBeDisabled();
  await expect(included.getByRole('button', { name: text.markForReview })).toHaveCount(0);
  await expect(included).toContainText(t('includedFrom', { section: section('1') }));
  await shot('included-read-only', 'viewport');
  await ui.next.click();
  await expect(page.getByRole('region', { name: includedPrompt('2'), exact: true })).toHaveAttribute('data-item', 'fx-paper4-m2-q01');
  await ui.next.click();
  await expect(page.getByRole('heading', { name: text.reviewTitle })).toBeVisible();
  await expect(page.getByRole('grid', { name: t('sectionQuestions', { section: section('4') }) }).locator('.QuestionCell')).toHaveCount(1);
  for (const label of ['1', '2']) {
    const grid = page.getByRole('grid', { name: t('includedFrom', { section: section(label) }) });
    await expect(grid.getByRole('button', { name: `${t('cellQuestion', { number: 1 })}, ${text.cellUnanswered}, ${text.cellReadOnly}` })).toBeVisible();
  }
  await shot('review-all-included', 'viewport');
  await page.getByRole('grid', { name: t('includedFrom', { section: section('1') }) }).getByRole('button').click();
  await expect(page.getByRole('region', { name: includedPrompt('1'), exact: true })).toHaveAttribute('data-item', 'fx-paper4-m1-q01');
  await expect(page.getByRole('checkbox', { name: text.paperDone })).toBeDisabled();
});

test('an included prompt is named with the part it comes from and gives read-only guidance in place of the done-mark request (F2, F3)', async ({ page, appUrl, shot }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  // The part's own paper prompt asks for the done mark.
  const own = page.locator('.Response--paper');
  await expect(own).toContainText(text.paperLead);
  await expect(own).toContainText(text.paperHint);
  for (const label of ['2', '3', '4']) await nextPart(page, label);
  const ui = frame(page);

  await ui.next.click();
  const first = page.locator('.QuestionPane[data-item="fx-paper4-m1-q01"]');
  await expect(first).toHaveAttribute('data-readonly', '');
  // Read-only guidance, not the request to mark the disabled checkbox (F3).
  const paper = first.locator('.Response--paper');
  await expect(paper).toContainText(text.paperReadOnlyLead);
  await expect(paper).toContainText(text.paperReadOnlyHint);
  await expect(paper).not.toContainText(text.paperLead);
  await expect(paper).not.toContainText(text.paperHint);
  await expect(paper.getByRole('checkbox', { name: text.paperDone })).toBeDisabled();
  // Both included parts have a prompt 1; each is named with its own part, in the pane, the pill and the bar (F2).
  await expect(first).toHaveAccessibleName(includedPrompt('1'));
  await expect(ui.position).toHaveText(includedPrompt('1'));
  await expect(first.locator('.PlanLab__readOnly')).toHaveText(t('includedFrom', { section: section('1') }));
  await shot('included-paper-read-only', 'viewport');

  await ui.next.click();
  const second = page.locator('.QuestionPane[data-item="fx-paper4-m2-q01"]');
  await expect(second).toHaveAccessibleName(includedPrompt('2'));
  await expect(ui.position).toHaveText(includedPrompt('2'));
  await expect(second.locator('.PlanLab__readOnly')).toHaveText(t('includedFrom', { section: section('2') }));
  expect(includedPrompt('1')).not.toBe(includedPrompt('2'));
});

/** fx-paper4 under a test copy of its profile that allows the reference sheet, offered by the parts at `modules`. */
function withReference(data: LabData, modules: number[]) {
  const profile = structuredClone(EXAM_PROFILES['fixture-paper/1']) as Json;
  profile.id = 'test-paper/1';
  profile.policies.reference = [false, true];
  data['fx-paper4'].profile = profile;
  data['fx-paper4'].plan.profile = profile.id;
  for (const index of modules) data['fx-paper4'].plan.modules[index].tools.reference = true;
}

test('the reference sheet returns focus to its tool button on Escape and Close, and stays beside the work while focus moves (R4, #377)', async ({ page, appUrl, shot }) => {
  await serveLab(page, data => withReference(data, [1]));
  await openLab(page, appUrl, 'form=fx-paper4');
  await nextPart(page, '2');
  const ui = frame(page);
  // Both policy tools, each on its own axis: Reference nearest Annotate, the Calculator left of it, never overlapping.
  await expect(ui.calculator).toBeVisible();
  const [calculatorBox, referenceBox] = [await ui.calculator.boundingBox(), await ui.reference.boundingBox()];
  expect(calculatorBox!.x + calculatorBox!.width).toBeLessThanOrEqual(referenceBox!.x);
  const panel = page.getByRole('dialog', { name: referenceText.title });
  const sheet = panel.getByRole('region', { name: referenceText.contents });
  const close = panel.getByRole('button', { name: referenceText.close });

  // It opens with focus on the sheet, so the arrow keys and a screen reader start in it.
  await ui.reference.click();
  await expect(sheet).toBeFocused();
  await expect(ui.reference).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Escape');
  await expect(panel).toHaveCount(0);
  await expect(ui.reference).toBeFocused();
  await shot('tool-panel-focus-return', 'viewport');

  await page.keyboard.press('Enter');
  await expect(sheet).toBeFocused();
  await close.click();
  await expect(panel).toHaveCount(0);
  await expect(ui.reference).toBeFocused();

  // Unlike a popover it stays open beside the work: Tab out of it, or a press on the question, leaves it where it is,
  // and Shift+Tab comes back to Close.
  await page.keyboard.press('Enter');
  await expect(sheet).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(panel).toBeVisible();
  expect(await sheet.evaluate(element => element.contains(document.activeElement))).toBe(false);
  await page.locator('.QuestionPane__stem').click();
  await expect(panel).toBeVisible();
  await sheet.focus();
  await page.keyboard.press('Shift+Tab');
  await expect(close).toBeFocused();

  // The next part allows no sheet: it closes, and nothing of it is left to reach.
  await nextPart(page, '3');
  await expect(ui.reference).toHaveCount(0);
  await expect(page.locator('.RefPanel, .ExamFrame__referenceLayer, [data-region="reference"]')).toHaveCount(0);
});

test.describe('score breakdowns from the profile', () => {
  test('raw-tallies counts keyed items per part on the path and leaves pretest items out', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-branch');
    const group = page.getByRole('radiogroup', { name: text.answerChoices });
    await group.getByRole('radio').first().click();
    await frame(page).next.click();
    await group.getByRole('radio').nth(2).click();
    await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q02":"C"');
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'raw-tallies');
    await expect(page.locator('.Results__noScale')).toHaveText(text.resultsNoScale);
    // Every raw-tallies breakdown says its counts are raw (#373). The lab takes the default path with no route decision,
    // so it has no note about the path a route chose; the pretest notice follows.
    await expect(page.locator('.Summary__note')).toHaveText([text.summaryRawCounts, text.summaryPretest]);
    await expect(page.locator('[data-figure="section-1-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 3 }));
    await expect(page.locator('[data-figure="section-1-incorrect"]')).toHaveText(text.summaryIncorrectOne);
    await expect(page.locator('[data-figure="section-1-blank"]')).toHaveText(t('summaryBlank', { count: 1 }));
    await expect(page.locator('[data-card]')).toHaveCount(4);
    // Scored items on the default path: three, two, three and one (route alternatives are not counted twice).
    await expect(page.locator('[data-figure="sections-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="subjects-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await expect(page.locator('[data-figure="composite"]')).toHaveCount(0);
    await expectNoHorizontalOverflow(page);
    await shot('results-raw-tallies');
  });

  test('weighted-rubric withholds points until every criterion is judged and names work with no rubric', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'form=fx-paper4&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'weighted-rubric');
    await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 0, total: 1 }));
    const scored = page.locator('[data-figure="rubric-scored"]');
    await expect(scored).toHaveText(t('summaryScored', { scored: 0, total: 2 }));
    await expect(scored).toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-card="rubric"]')).toContainText(text.summaryFinishRubric);
    await expect(page.locator('[data-figure="rubric-missing"]')).toHaveText(text.summaryRubricMissingOne);
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveCount(0);
    // Sections of written work alone have no keyed questions: said in words, never 0/0 (judgment call e).
    await expect(page.locator('#summary-sections')).toHaveText(text.summaryBySection);
    await expect(page.locator('[data-figure="section-1"]')).toHaveText(text.summaryNoKeyed);
    await expect(page.locator('[data-figure="section-3"]')).toHaveText(t('summaryTally', { correct: 0, total: 1 }));
    await expect(page.locator('.Tally__value').filter({ hasText: /^0\/0$/ })).toHaveCount(0);
    await shot('results-weighted-rubric-incomplete');
    // Every criterion judged, but m4's paper response has no rubric: a named subtotal, and the total withheld (R6).
    await openLab(page, appUrl, 'form=fx-paper4&view=results&judged=1');
    const subtotal = page.locator('[data-figure="rubric-subtotal"]');
    await expect(subtotal).toHaveText(t('summaryRubricSubtotal', { points: 3, total: 3 }));
    await expect(subtotal).toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-card="rubric"]')).toContainText(text.summaryRubricWithheld);
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveCount(0);
    await expect(page.locator('[data-figure="rubric-scored"]')).toHaveText(t('summaryScored', { scored: 2, total: 2 }));
    await shot('results-weighted-rubric-judged');
  });

  test('weighted-rubric shows its total only once every response has a rubric and every criterion is judged (R6)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => {
      data['fx-paper4'].keys['fx-paper4-m4-q01'] = { scoring: { points: 1, criteria: [{ id: 'own', text: 'Shows the work.', points: 1 }] } };
    });
    await openLab(page, appUrl, 'form=fx-paper4&view=results&judged=1');
    await expect(page.locator('[data-figure="rubric-points"]')).toHaveText(t('summaryPoints', { points: 4, total: 4 }));
    await expect(page.locator('[data-figure="rubric-points"]')).not.toHaveClass(/ScoreCard__figure--pending/);
    await expect(page.locator('[data-figure="rubric-subtotal"]')).toHaveCount(0);
    await expect(page.locator('[data-figure="rubric-missing"]')).toHaveCount(0);
    await shot('results-weighted-rubric-complete');
  });

  test('keyed items that name no subject keep their own row, so the subject rows add up to the total (R5)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => { delete data['fx-branch'].plan.modules[0].items[0].subject; });
    await openLab(page, appUrl, 'form=fx-branch');
    await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
    await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('#summary-subjects')).toHaveText(text.summaryBySubject);
    await expect(page.locator('[data-figure="subject-synthetic"]')).toHaveText(t('summaryTally', { correct: 0, total: 8 }));
    await expect(page.locator('[data-figure="subjects-unclassified"]')).toHaveText(t('summaryTally', { correct: 1, total: 1 }));
    await expect(page.locator('[data-table="subjects"] [data-row=""] th')).toHaveText(text.summaryUnclassified);
    await expect(page.locator('[data-figure="subjects-total"]')).toHaveText(t('summaryTally', { correct: 1, total: 9 }));
    await shot('results-subject-unclassified');
  });

  test('a plan profile naming the 70/30 composite is reported as unsupported, with no counts under its name (R9)', async ({ page, appUrl, shot }) => {
    await serveLab(page, data => underTestProfile(data, { scoring: 'cyber-70-30' }));
    await openLab(page, appUrl, 'form=fx-branch&view=results');
    await expect(page.locator('.Summary')).toHaveAttribute('data-scoring', 'cyber-70-30');
    await expect(page.locator('[data-figure="scoring-unsupported"]')).toHaveText(text.summaryUnsupported);
    await expect(page.locator('[data-card="unsupported"]')).toContainText(text.summaryUnsupportedComposite);
    await expect(page.locator('[data-card]')).toHaveCount(1);
    await expect(page.locator('.Tally')).toHaveCount(0);
    await expect(page.locator('.Summary')).not.toContainText(/correct/);
    await shot('results-unsupported-scoring');
  });
});

test('leaving a form and reopening it keeps its work, and the other form\'s work is untouched', async ({ page, appUrl }) => {
  await openLab(page, appUrl, 'form=fx-paper4');
  await page.getByRole('checkbox', { name: text.paperDone }).check();
  await nextPart(page, '2');
  await nextPart(page, '3');
  await page.getByRole('textbox', { name: t('numericName', { number: 1 }) }).fill('0.125');
  await expect.poll(() => labRecord(page, 'fx-paper4')).toContain('0.125');
  const paper = await labRecord(page, 'fx-paper4');

  await openLab(page, appUrl, 'form=fx-branch');
  await page.getByRole('radiogroup', { name: text.answerChoices }).getByRole('radio').first().click();
  await expect.poll(() => labRecord(page, 'fx-branch')).toContain('"fx-branch-r1-q01":"A"');
  const branch = await labRecord(page, 'fx-branch');
  expect(await labRecord(page, 'fx-paper4'), 'working on fx-branch leaves fx-paper4 alone').toBe(paper);

  await openLab(page, appUrl, 'form=fx-paper4');
  await expect(frame(page).title).toHaveText(section('3'));
  await expect(page.getByRole('textbox', { name: t('numericName', { number: 1 }) })).toHaveValue('0.125');
  expect(await labRecord(page, 'fx-paper4')).toBe(paper);
  expect(await labRecord(page, 'fx-branch'), 'reopening fx-paper4 leaves fx-branch alone').toBe(branch);
  await openLab(page, appUrl, 'form=fx-paper4&view=results');
  await expect(page.locator('[data-figure="keyed-correct"]')).toHaveText(t('summaryCorrect', { correct: 1, total: 1 }));
});

for (const [name, viewport, scale] of [
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['200-zoom', { width: 640, height: 384 }, 2],
  ['narrow', { width: 960, height: 540 }, 1],
] as const) {
  test.describe(`at ${name}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });
    test('the policy tool, the response and the footer stay reachable by keyboard', async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, 'form=fx-paper4');
      await nextPart(page, '2');
      await nextPart(page, '3');
      const ui = frame(page);
      await ui.directions.focus();
      await page.keyboard.press('Tab');
      await expect(ui.calculator).toBeFocused();
      await expect(ui.calculator).toBeInViewport();
      await page.keyboard.press('Enter');
      // The calculator's panel (#350) opens with focus in its expression, in view; its controls come into view as focus
      // reaches them, and Escape hands focus back to the Calculator.
      const panel = page.getByRole('dialog', { name: calculatorText.calculator });
      await expect(panel).toBeVisible();
      const expression = panel.getByRole('textbox', { name: ct('expressionLabel', { number: 1 }), exact: true });
      await expect(expression).toBeFocused();
      await expect(expression).toBeInViewport();
      for (const control of [calculatorText.movePanel, calculatorText.closeCalculator, calculatorText.resizePanel]) {
        await panel.getByRole('button', { name: control, exact: true }).focus();
        await expect(panel.getByRole('button', { name: control, exact: true })).toBeInViewport();
      }
      await shot(`tool-panel-${name}`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(panel).toHaveCount(0);
      await expect(ui.calculator).toBeFocused();
      const field = page.getByRole('textbox', { name: t('numericName', { number: 1 }) });
      await field.focus();
      await expect(field).toBeInViewport();
      await field.fill('0.5');
      await page.keyboard.press('Tab');
      await expect(ui.position).toBeFocused();
      await expect(ui.position).toBeInViewport();
      // The part's only prompt has nothing before it in its policy, and the lab never reopens a part it has left.
      await expect(ui.back).toHaveCount(0);
      await page.keyboard.press('Tab');
      await expect(ui.next).toBeFocused();
      await expect(ui.next).toBeInViewport();
      await shot(`numeric-${name}`, 'viewport');
    });
  });
}

/**
 * R12, R13: Section 4 of fx-paper4 includes one, two (as committed) or three earlier parts. At 960×540 the navigator is
 * capped, so its grids must scroll together in one box with whole rows each, and opening it by keyboard on an included
 * prompt must put focus on that prompt's cell, scrolled into view with its marker.
 */
test.describe('the navigator over included parts at 960×540', () => {
  test.use({ viewport: { width: 960, height: 540 } });
  for (const count of [1, 2, 3]) {
    const included = ['1', '2', '3'].slice(0, count);
    test(`with ${count} included part${count > 1 ? 's' : ''}, every grid keeps whole rows in one scrolling box, and an included prompt's cell takes focus (R12, R13)`, async ({ page, appUrl, shot }) => {
      await serveLab(page, data => { data['fx-paper4'].plan.modules[3].includes = included.map(label => `m${label}`); });
      await openLab(page, appUrl, 'form=fx-paper4');
      for (const label of ['2', '3', '4']) await nextPart(page, label);
      const ui = frame(page);
      const dialog = page.getByRole('dialog', { name: t('sectionQuestions', { section: section('4') }) });
      const groupGrid = (label: string) => dialog.getByRole('grid', { name: t('includedFrom', { section: section(label) }), exact: true });
      const groupTitle = (label: string) => dialog.getByRole('heading', { name: t('includedFrom', { section: section(label) }), exact: true });

      await ui.position.focus();
      await page.keyboard.press('Enter');
      await expect(dialog).toBeVisible();
      await expect(dialog.getByRole('grid')).toHaveCount(1 + count);
      for (const grid of await dialog.getByRole('grid').all()) {
        const box = await grid.evaluate(element => ({
          height: element.getBoundingClientRect().height, rows: element.querySelectorAll('[role="row"]').length,
          scrolls: element.scrollHeight > element.clientHeight,
        }));
        expect(box.scrolls, 'no grid scrolls on its own').toBe(false);
        expect(box.height, 'no grid is squeezed below its rows').toBeGreaterThanOrEqual(box.rows * 53);
      }
      const band = await page.evaluate(() => {
        const rect = (selector: string) => document.querySelector(selector)!.getBoundingClientRect();
        return {
          header: rect('.ExamFrame__header > .Separator').bottom, footer: rect('.ExamFrame__footer > .Separator').top,
          top: rect('.Navigator__popover').top, bottom: rect('.Navigator__popover').bottom,
        };
      });
      expect(band.top, 'the popover stays under the header').toBeGreaterThanOrEqual(band.header);
      expect(band.bottom, 'and above the footer').toBeLessThanOrEqual(band.footer);
      // The part's own cell has focus; Tab visits each included grid, whose cell and title show whole.
      await expect(dialog.getByRole('grid', { name: t('sectionQuestions', { section: section('4') }), exact: true }).getByRole('button')).toBeFocused();
      for (const label of included) {
        await page.keyboard.press('Tab');
        const cell = groupGrid(label).getByRole('button');
        await expect(cell).toBeFocused();
        await expect(cell).toBeInViewport({ ratio: 1 });
        await expect(groupTitle(label)).toBeInViewport({ ratio: 1 });
      }
      await page.keyboard.press('Tab');
      await expect(dialog.getByRole('button', { name: text.goToReview })).toBeFocused();
      await shot(`navigator-960x540-included-${count}`, 'viewport');
      await page.keyboard.press('Escape');
      await expect(dialog).toHaveCount(0);

      // R13: on the last included prompt, the navigator opened by keyboard focuses that prompt's cell, not Close.
      for (let step = 0; step < count; step += 1) await ui.next.click();
      const last = included[count - 1];
      const prompt = page.locator(`.QuestionPane[data-item="fx-paper4-m${last}-q01"]`);
      await expect(prompt).toHaveAttribute('data-readonly', '');
      await ui.position.focus();
      await page.keyboard.press('Enter');
      await expect(dialog).toBeVisible();
      const current = groupGrid(last).getByRole('button');
      await expect(current).toHaveAttribute('aria-current', 'location');
      await expect(current).toBeFocused();
      await expect(current).toBeInViewport({ ratio: 1 });
      await expect(groupGrid(last).locator('.QuestionGrid__here')).toBeInViewport({ ratio: 1 });
      await expect(groupTitle(last)).toBeInViewport({ ratio: 1 });
      // Every grid scrolls in the same box: the nearest scrolling ancestor is one element for them all.
      const boxes = await dialog.getByRole('grid').evaluateAll(grids => new Set(grids.map(grid => {
        for (let node: HTMLElement | null = grid as HTMLElement; node; node = node.parentElement)
          if (/auto|scroll/.test(getComputedStyle(node).overflowY)) return node;
        return null;
      })).size);
      expect(boxes, 'the grids scroll together in one box').toBe(1);
      await shot(`navigator-960x540-included-${count}-current`, 'viewport');
      // Enter on it opens that prompt again; the navigator closes and the pill has focus.
      await page.keyboard.press('Enter');
      await expect(dialog).toHaveCount(0);
      await expect(prompt).toBeVisible();
      await expect(ui.position).toBeFocused();
    });
  }
});
