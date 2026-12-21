import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { pressCode } from './harness';
import { modifiersOf, pagePlatform } from './support/keys';
import {
  characterMiddle, doubleClickReleasedAt, drag, onePixelDrag, outside, pressEnterOn, selectedText, selectionReaches,
} from './support/choice-gestures';
import { appRoot } from './support/paths';
import { resumeFromHome, seedSitting, sittingRecord } from './support/sitting';
import { KEY_ACTIONS } from '../src/shell/hooks/keymap.generated';
import {
  backHome, choosePlan, endSection, leavePlan, openReview, planCard, planEntry, promptPane, questionButton, resumeButton,
  routePlans, savedPlans, startSection, type PlanEntry,
} from './support/plan-flow';

/**
 * The framed plan sitting of #435 in the built app, in Chromium and WebKit: versioned forms on Home, the plan setup,
 * each section's intro, its prompts in the exam frame with formulas drawn as MathML (ADR 0005), the review card and
 * navigator with read-only includes, the break, the unscheduled break, routing and loading, a load error with Retry,
 * leaving and resuming, the timer's hide and five-minute states, and the finished results. Each screen is captured.
 * The forms are the compiled fixtures in e2e/fixtures/plans, so every run is the same.
 */
test.use({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const forms = ['fx-math', 'fx-paper4', 'fx-branch'] as const;
const entries: PlanEntry[] = [];
const MATH = 'Synthetic Math Notation';
const PAPER = 'Synthetic Paper Four';
const BRANCH = 'Synthetic Branching Plan';

test.beforeAll(async () => {
  for (const form of forms) entries.push(await planEntry(form));
});

async function open(page: Page, appUrl: string) {
  const requests = await routePlans(page, entries);
  await page.goto(appUrl);
  await expect(planCard(page, MATH)).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return requests;
}

async function begin(page: Page, title: string, timing: 'Standard' | 'Untimed' = 'Untimed') {
  await choosePlan(page, title);
  await page.getByRole('radio', { name: timing, exact: true }).check();
  await page.getByRole('button', { name: 'Begin', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
}

const mathItem = (number: number) => `fx-math-m1-q${String(number).padStart(2, '0')}`;

/** Next from the open prompt until `item` is open, waiting for each prompt to be drawn. */
async function nextTo(page: Page, module: string, from: number, to: number) {
  for (let number = from + 1; number <= to; number++) {
    await page.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(page.locator(`.QuestionPane[data-item="fx-math-${module}-q${String(number).padStart(2, '0')}"]`)).toBeVisible();
  }
}

/** The response the saved attempt holds for an item. */
const saved = async (page: Page, id: string) => (await savedPlans(page))[0]?.snapshot.state.items[id]?.response ?? null;

/** No formula source shows as text anywhere on the page. */
async function noSource(page: Page) {
  for (const source of ['\\(', '\\[', '\\frac', '\\dfrac', '\\sqrt', '\\begin']) await expect(page.locator('body')).not.toContainText(source);
}

test('Home lists versioned forms, and the setup, intro, prompts and directions draw formulas as MathML', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  for (const title of [MATH, PAPER, BRANCH]) await expect(planCard(page, title)).toBeVisible();
  await expect(planCard(page, MATH)).toContainText('Versioned form in 2 sections');
  await shot('home-plan-forms');

  await choosePlan(page, MATH);
  await expect(page.locator('.Setup__fact')).toHaveText([
    /^Section 1: .*, 30 min/, 'Break: 10 minutes, which you can skip', /^Section 2: .*, 20 min/,
  ]);
  await shot('plan-setup');
  await page.getByRole('radio', { name: 'Untimed', exact: true }).check();
  await page.getByRole('button', { name: 'Begin', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
  await expect(page.getByText('Time for this section: untimed')).toBeVisible();
  // The module's directions hold formulas: drawn as MathML, never as their source.
  await expect(page.locator('.SectionIntro math')).toHaveCount(2);
  await noSource(page);
  await shot('intro');

  await startSection(page);
  await expect(questionButton(page)).toHaveText('Question 1 of 9');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(page.getByRole('radiogroup').getByRole('radio')).toHaveCount(4);
  await expect(page.getByRole('radiogroup').locator('math')).toHaveCount(4);
  await expect(promptPane(page).locator('.QuestionPane__stem math').first()).toBeVisible();
  await noSource(page);
  await shot('question-with-math', 'viewport');

  await page.getByRole('button', { name: 'Directions', exact: true }).press('Enter');
  const directions = page.locator('.DirectionsPanel');
  await expect(directions.locator('math')).toHaveCount(2);
  await shot('directions-with-math', 'viewport');
  await page.keyboard.press('Escape');
  await expect(directions).toHaveCount(0);

  await nextTo(page, 'm1', 1, 9);
  await expect(questionButton(page)).toHaveText('Question 9 of 9');
  await noSource(page);
  await shot('question-9', 'viewport');
});

test('focus order in the frame: header tools, the content band, the prompt, the question button, then Next', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await begin(page, MATH);
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  const order: string[] = [];
  await page.getByRole('button', { name: 'Directions', exact: true }).focus();
  for (let step = 0; step < 9; step++) {
    order.push(await page.evaluate(() => {
      const element = document.activeElement as HTMLElement;
      return element.getAttribute('aria-label') ?? element.getAttribute('role') ?? element.textContent!.trim();
    }));
    await page.keyboard.press('Tab');
  }
  // A choice prompt's bar ends with the Option Eliminator (#373), as the legacy question bar does.
  expect(order).toEqual(['Directions', 'Annotate', 'More', 'Exam content', 'Mark for Review', 'Option Eliminator', 'radio', 'Question 1 of 9', 'Next']);
});

test('a plan sitting has Annotate in its header (#452), and like its other tools no More row or shortcut', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await begin(page, MATH);
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  const annotate = page.getByRole('button', { name: 'Annotate', exact: true });
  await expect(annotate).toBeVisible();
  await expect(annotate).toBeEnabled();
  await expect(annotate).toHaveAttribute('aria-haspopup', 'dialog');
  const more = page.getByRole('button', { name: 'More', exact: true });
  await more.press('Enter');
  const menu = page.getByRole('menu');
  await expect(menu.getByRole('menuitem').first()).toBeVisible();
  await expect(menu.getByRole('menuitem').first()).toBeFocused();
  await expect(menu.getByRole('menuitem', { name: /annotat|highlight/i })).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(menu).toHaveCount(0);
  await expect(more).toBeFocused();

  // A plan sitting has no keyboard shortcuts (they are the legacy engine's), so Annotate has none either: with words of
  // the stem selected, the legacy chord and its fallback open nothing, and the selection, focus and attempt stay.
  await page.locator('.QuestionPane p').first().click({ clickCount: 3 });
  const selected = await page.evaluate(() => getSelection()!.toString());
  expect(selected.length).toBeGreaterThan(0);
  const focused = () => page.evaluate(() => { const element = document.activeElement!; return `${element.tagName}.${element.className}`; });
  const focusBefore = await focused();
  const before = (await savedPlans(page))[0].snapshot.state.items;
  const action = KEY_ACTIONS.find(item => item.id === 'annotate')!;
  for (const chord of action[await pagePlatform(page)]) await pressCode(page, chord.code, modifiersOf(chord));
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, action.fallback!);
  await expect(page.getByRole('dialog')).toHaveCount(0);
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  expect(await page.evaluate(() => getSelection()!.toString())).toBe(selected);
  expect(await focused()).toBe(focusBefore);
  expect((await savedPlans(page))[0].snapshot.state.items).toEqual(before);

  // The control itself opens the sheet on that selection.
  await annotate.click();
  await expect(page.locator('.AnnotationSheet')).toBeVisible();
  await expect(page.locator('.AnnotationSheet__notes')).toBeFocused();
});

test('a legacy sitting keeps its Annotate control', async ({ page, appUrl }) => {
  await seedSitting(page, sittingRecord({ id: 'e2e-legacy-annotate', index: 2 }));
  await page.goto(appUrl);
  await resumeFromHome(page, 'e2e-legacy-annotate');
  await expect(page.locator('.ExamFrame')).toBeVisible();
  const annotate = page.getByRole('button', { name: 'Annotate', exact: true });
  await expect(annotate).toBeVisible();
  await expect(annotate).toBeEnabled();
  await expect(annotate).toHaveAttribute('aria-haspopup', 'dialog');
});

test('R21: a double click, triple click or drag over a choice\'s text never changes the saved answer', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await begin(page, MATH);
  await startSection(page);
  await nextTo(page, 'm1', 1, 4);
  const id = mathItem(4);
  const choice = (option: string) => page.locator(`[role="radio"][data-option="${option}"]`);
  const words = choice('D').getByText('The limit does not exist.');

  // A plain click chooses at once.
  await choice('B').click();
  await expect(choice('B')).toHaveAttribute('aria-checked', 'true');
  await expect.poll(() => saved(page, id)).toBe('B');

  // A double click on a word of another choice selects the word and leaves the answer.
  await words.dblclick();
  expect(await page.evaluate(() => getSelection()!.toString().trim())).not.toBe('');
  await expect(choice('B')).toHaveAttribute('aria-checked', 'true');
  await expect(choice('D')).toHaveAttribute('aria-checked', 'false');
  // A double click on the chosen answer's own formula does not clear it.
  await choice('B').locator('math').dblclick();
  await expect(choice('B')).toHaveAttribute('aria-checked', 'true');
  // A triple click selects the line and leaves the answer.
  await words.click({ clickCount: 3 });
  await expect(choice('B')).toHaveAttribute('aria-checked', 'true');
  // A drag across the words selects them and leaves the answer.
  const box = (await words.boundingBox())!;
  await page.mouse.move(box.x + 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width - 2, box.y + box.height / 2, { steps: 8 });
  await page.mouse.up();
  expect(await page.evaluate(() => getSelection()!.toString())).toContain('limit');
  await expect(choice('B')).toHaveAttribute('aria-checked', 'true');
  await expect(choice('D')).toHaveAttribute('aria-checked', 'false');
  // Every save has settled on the answer chosen by the plain click.
  await page.waitForTimeout(400);
  expect(await saved(page, id)).toBe('B');

  // The keyboard still chooses at once.
  await choice('D').focus();
  await page.keyboard.press('Space');
  await expect(choice('D')).toHaveAttribute('aria-checked', 'true');
  await expect.poll(() => saved(page, id)).toBe('D');
});

test.describe('a gesture that selects text in a live sitting\'s choice changes nothing (#447, ADR 0005 section 5)', () => {
  // fx-branch's first section: four choice prompts whose options are their letters.
  const item = (number: number) => `fx-branch-r1-q0${number}`;
  const ITEM = item(1);
  const pane = (page: Page, id: string) => page.locator(`.QuestionPane[data-item="${id}"]`);
  const choice = (page: Page, letter: string) => page.locator(`.QuestionPane .Choice[data-option="${letter}"]`);
  const words = (page: Page, letter: string) => choice(page, letter).locator('.Choice__text');
  const items = async (page: Page) =>
    ((await savedPlans(page))[0]?.snapshot.state.items ?? {}) as Record<string, { response: unknown; eliminated: string[]; marked: boolean; annotations?: unknown }>;

  /** The first prompt open in a new untimed sitting, with nothing chosen. */
  async function sitting(page: Page, appUrl: string) {
    await open(page, appUrl);
    await begin(page, BRANCH);
    await startSection(page);
    await expect(pane(page, ITEM)).toBeVisible();
  }
  /** C chosen and saved on the first prompt: where each gesture starts. */
  async function chosenC(page: Page, appUrl: string) {
    await sitting(page, appUrl);
    await choice(page, 'C').click();
    await expectState(page, 'C');
  }
  /** The open prompt's answer on screen, and the saved answer and strikes of `id`. */
  async function expectState(page: Page, selected: string | null, id = ITEM) {
    for (const letter of ['A', 'B', 'C', 'D'])
      await expect(choice(page, letter), `${letter} checked`).toHaveAttribute('aria-checked', String(letter === selected));
    await expect(page.locator('.QuestionPane .Choice--eliminated')).toHaveCount(0);
    await expect.poll(async () => {
      const value = (await items(page))[id];
      return value && { response: value.response, eliminated: value.eliminated };
    }).toEqual({ response: selected, eliminated: [] });
  }
  /** Reload, resume from Home and find `id` open with the same answer. */
  async function expectAfterResume(page: Page, selected: string | null, id = ITEM) {
    await page.reload();
    await resumeButton(page, BRANCH, 1).press('Enter');
    await expect(pane(page, id)).toBeVisible();
    await expectState(page, selected, id);
  }
  /** The middle of B's text, and a point in the gap between B and C, outside every choice. */
  async function points(page: Page) {
    const middle = await characterMiddle(words(page, 'B'), 0);
    const [b, c] = [await choice(page, 'B').boundingBox(), await choice(page, 'C').boundingBox()];
    const gap = { x: Math.round(middle.x), y: Math.round((b!.y + b!.height + c!.y) / 2) };
    expect(await outside(page, gap, '.Choice'), 'the gap is outside every choice').toBe(true);
    return { text: { x: Math.round(middle.x), y: middle.y }, gap };
  }

  test('a double or triple click, with the second press released on the choice or in the gap below it, after resuming too (R19)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    await words(page, 'B').dblclick();
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B')), 'the double click selected B\'s text').toBe(true);
    await words(page, 'B').click({ clickCount: 3 });
    await expectState(page, 'C');
    // On the chosen answer's own text, neither clears it (DEC-33).
    await words(page, 'C').dblclick();
    await expectState(page, 'C');
    await words(page, 'C').click({ clickCount: 3 });
    await expectState(page, 'C');
    const { text: at, gap } = await points(page);
    await doubleClickReleasedAt(page, at, gap);
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B'))).toBe(true);
    await expectAfterResume(page, 'C');
    // A single click still chooses at once, and so does the keyboard.
    await words(page, 'B').click();
    await expect(choice(page, 'B'), 'no wait for a second click').toHaveAttribute('aria-checked', 'true', { timeout: 250 });
    await expectState(page, 'B');
    await choice(page, 'D').focus();
    await page.keyboard.press('Space');
    await expectState(page, 'D');
  });

  test('a drag across a choice\'s text, released on it or off it, and a 1 px drag across a character, after resuming too (R20)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const { text: at, gap } = await points(page);
    // Each gesture starts with nothing selected. One that selects exactly what is already selected is the next test.
    const unselect = () => page.evaluate(() => document.getSelection()!.removeAllRanges());
    await drag(page, { x: at.x - 3, y: at.y }, { x: at.x + 6, y: at.y });
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B')), 'the drag selected B\'s text').toBe(true);
    await unselect();
    await drag(page, { x: at.x - 3, y: at.y }, gap);
    await expectState(page, 'C');
    expect(await selectionReaches(choice(page, 'B'))).toBe(true);
    await unselect();
    await onePixelDrag(page, words(page, 'B'), 0);
    await expectState(page, 'C');
    expect(await selectedText(page), 'the one character').toBe('B');
    await expectAfterResume(page, 'C');
  });

  test('a drag that selects exactly the text already selected chooses nothing, and a still click on it chooses (#452)', async ({ page, appUrl }) => {
    await chosenC(page, appUrl);
    const box = (await words(page, 'B').boundingBox())!;
    const y = Math.round(box.y + box.height / 2);
    const from = { x: Math.floor(box.x) - 3, y }, to = { x: Math.ceil(box.x + box.width) + 6, y };
    expect(await outside(page, from, '.Choice'), 'the drag starts on the choice').toBe(false);
    await drag(page, from, to);
    await expectState(page, 'C');
    const first = await selectedText(page);
    expect(first, 'the drag selected B\'s text').toContain('B');
    // The same drag again: the selection ends where it was, but the pointer moved while held.
    await drag(page, from, to);
    await expectState(page, 'C');
    expect(await selectedText(page)).toBe(first);
    expect(await selectionReaches(choice(page, 'B'))).toBe(true);
    await expectAfterResume(page, 'C');
    // A click that does not move still chooses, with text selected in the choice or not (DEC-33).
    await drag(page, from, to);
    await expectState(page, 'C');
    const middle = await characterMiddle(words(page, 'B'), 0);
    await page.mouse.click(Math.round(middle.x), middle.y);
    await expectState(page, 'B');
  });

  test('a click inside text a drag selected over a saved highlight in a choice opens it and never chooses, after resuming too (#452)', async ({ page, appUrl }) => {
    await sitting(page, appUrl);
    await choice(page, 'B').click();
    await expectState(page, 'B');
    const marked = async () => (await items(page))[ITEM].marked;
    expect(await marked()).toBe(false);
    // Highlight D's words with a note.
    const box = (await words(page, 'D').boundingBox())!;
    const y = Math.round(box.y + box.height / 2);
    const from = { x: Math.floor(box.x) - 3, y }, to = { x: Math.ceil(box.x + box.width) + 6, y };
    await drag(page, from, to);
    await expectState(page, 'B');
    const sheet = page.locator('.AnnotationSheet');
    const notes = page.locator('.AnnotationSheet__notes');
    await page.getByRole('button', { name: 'Annotate', exact: true }).click();
    await expect(sheet).toHaveAttribute('data-mode', 'new');
    await notes.fill('Check D');
    await page.getByRole('button', { name: 'Save', exact: true }).click();
    await expect(sheet).toHaveCount(0);
    const mark = choice(page, 'D').locator('mark');
    await expect(mark).toHaveCount(1);
    // A drag across the saved highlight selects its text: no sheet, and B stays.
    await drag(page, from, to);
    await expect(sheet).toHaveCount(0);
    expect(await selectionReaches(mark), 'the drag selected the highlighted text').toBe(true);
    await expectState(page, 'B');
    // One click inside that selection opens the highlight, and chooses nothing.
    const middle = await characterMiddle(mark, 0);
    await page.mouse.click(Math.round(middle.x), middle.y);
    await expect(sheet).toHaveAttribute('data-mode', 'edit');
    await expect(notes).toHaveValue('Check D');
    await expectState(page, 'B');
    expect(await marked()).toBe(false);
    await page.keyboard.press('Escape');
    await expect(sheet).toHaveCount(0);
    await expectAfterResume(page, 'B');
    expect(await marked()).toBe(false);
    expect((await items(page))[ITEM].annotations)
      .toEqual({ v: 1, scopes: { 'choice:D': [expect.objectContaining({ note: 'Check D' })] } });
    await expect(mark).toHaveCount(1);
  });

  for (const [name, start] of [['Next', 1], ['Back', 2]] as const) {
    test(`a press held on a choice while ${name} opens another prompt chooses nothing there, after resuming too (R34)`, async ({ page, appUrl }) => {
      const blank = async () => {
        await expect(page.locator('.QuestionPane .Choice[aria-checked="true"]'), 'nothing chosen on screen').toHaveCount(0);
        await expect.poll(async () => Object.values(await items(page)).map(value => value.response)).toEqual([null, null, null, null]);
      };
      await sitting(page, appUrl);
      if (start === 2) {
        await page.getByRole('button', { name: 'Next', exact: true }).click();
        await expect(pane(page, item(2))).toBeVisible();
      }
      const { text: at } = await points(page);
      await page.mouse.move(at.x, at.y);
      await page.mouse.down();
      await pressEnterOn(page.getByRole('button', { name, exact: true }));
      await expect(pane(page, item(3 - start))).toBeVisible();
      expect(await outside(page, at, '.Choice[data-option="B"]'), 'the release lands on the other prompt\'s B').toBe(false);
      await page.mouse.up();
      await blank();
      await page.reload();
      await resumeButton(page, BRANCH, 1).press('Enter');
      await expect(pane(page, item(3 - start))).toBeVisible();
      await blank();
    });
  }

  for (const via of ['the left page', 'Home'] as const) {
    test(`a press held on a choice while the attempt is left and resumed from ${via} chooses nothing, after resuming too (R33)`, async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { text: at } = await points(page);
      // A press on B's letter, held after a 1 px move across it, which selects it.
      await page.mouse.move(at.x - 1, at.y);
      await page.mouse.down();
      await page.mouse.move(at.x, at.y);
      // Leave and resume from the keyboard while the press is held.
      await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
      // The menu focuses its first row once it opens; move from there.
      await expect(page.getByRole('menuitem').first()).toBeFocused();
      await page.getByRole('menuitem', { name: 'Leave Attempt' }).press('Enter');
      const dialog = page.getByRole('dialog', { name: 'Leave this attempt?' });
      await dialog.getByRole('checkbox').press('Space');
      await dialog.getByRole('button', { name: 'Leave Attempt', exact: true }).press('Enter');
      await expect(page.getByRole('heading', { name: 'You left this attempt' })).toBeFocused();
      await expect.poll(async () => (await savedPlans(page))[0]?.snapshot.state.left).toBe(true);
      if (via === 'Home') {
        await page.getByRole('button', { name: 'Back to Home', exact: true }).press('Enter');
        await resumeButton(page, BRANCH, 1).press('Enter');
      } else await page.getByRole('button', { name: `Resume ${BRANCH}`, exact: true }).press('Enter');
      await expect(pane(page, ITEM)).toBeVisible();
      expect(await outside(page, at, '.Choice[data-option="B"]'), 'the release lands on the resumed prompt\'s B').toBe(false);
      await page.mouse.up();
      await expectState(page, 'C');
      await expectAfterResume(page, 'C');
    });
  }
});

test('a wide formula in a choice scrolls by keyboard without choosing it, and its full stop stays on its line', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page, MATH);
  await startSection(page);
  await nextTo(page, 'm1', 1, 9);
  const id = mathItem(9);
  // A narrow content column, as a large text size or a narrow pane gives: the long formulas no longer fit a line.
  // The page's style policy admits no inline style sheet, so the column is narrowed through the CSSOM.
  await page.locator('.PlanColumn .QuestionPane').evaluate(pane => { (pane as HTMLElement).style.maxWidth = '360px'; });
  const choice = page.locator('[role="radio"][data-option="D"]');
  const region = choice.locator('[data-wide]');
  await expect(region).toHaveAttribute('tabindex', '0');
  await expect(region).toHaveAttribute('role', 'region');

  await page.locator('[role="radio"][data-option="B"]').click();
  await expect.poll(() => saved(page, id)).toBe('B');
  await region.focus();
  for (const key of ['ArrowRight', 'ArrowRight', 'End', 'Space', 'Enter']) await page.keyboard.press(key);
  await expect.poll(() => region.evaluate(element => element.scrollLeft)).toBeGreaterThan(0);
  await expect(choice).toHaveAttribute('aria-checked', 'false');
  await page.waitForTimeout(300);
  expect(await saved(page, id)).toBe('B');

  // The stem ends with a wide formula and a full stop: the stop is held beside the formula's box, on its line (#342).
  const attached = page.locator('.QuestionPane__stem .Math__attach').filter({ has: page.locator('[data-wide]') });
  await expect(attached).toHaveCount(1);
  const [formula, stop] = await attached.evaluate(group => {
    const wide = group.querySelector('[data-wide]')!.getBoundingClientRect();
    const range = document.createRange();
    range.selectNodeContents(group.lastElementChild ?? group.lastChild!);
    const tail = range.getBoundingClientRect();
    return [{ top: wide.top, bottom: wide.bottom, right: wide.right }, { top: tail.top, bottom: tail.bottom, left: tail.left, text: range.toString() }];
  });
  expect(stop.text).toBe('.');
  expect(stop.left).toBeGreaterThanOrEqual(formula.right - 1);
  expect(stop.top).toBeLessThan(formula.bottom);
  expect(stop.bottom).toBeGreaterThan(formula.top);
  await shot('wide-formula-in-choice', 'viewport');
});

test('the break, the unscheduled break, leaving and resuming, and the finished results', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await begin(page, MATH);
  await startSection(page);
  await endSection(page);

  await expect(page.getByRole('heading', { name: 'Take a short break.' })).toBeFocused();
  await expect(page.getByText('Section 1 is over.')).toBeVisible();
  await expect(page.getByText('At 0:00, or when you select Skip Break, Section 2 opens.')).toBeVisible();
  await expect(page.getByRole('timer')).toContainText('10:00');
  // The guidance names this plan's own sections, never the legacy Sections I and II.
  await expect(page.locator('.BreakScreen__tips li')).toHaveText([
    /^Stand up/, /^Drink some water/, 'Section 1 is closed. You can no longer change your answers in it.',
    'Section 2 starts with all of its time, whether you wait or skip.', 'Settle back at your screen before starting Section 2.',
  ]);
  await expect(page.locator('.BreakScreen')).not.toContainText(/Section I\b|Section II\b/);
  await shot('break-skippable', 'viewport');
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await expect(page.locator('.SectionIntro math')).toHaveCount(1);
  await startSection(page);
  const response = page.getByRole('textbox');
  await response.fill('By the fundamental theorem, the integral is F(1) - F(0).');

  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await page.getByRole('menuitem', { name: 'Unscheduled Break' }).click();
  const pause = page.getByRole('dialog', { name: 'Take an unscheduled break?' });
  await pause.getByRole('checkbox').check();
  await pause.getByRole('button', { name: 'Take Unscheduled Break' }).press('Enter');
  await expect(page.getByRole('heading', { name: 'You are on an unscheduled break' })).toBeVisible();
  await shot('unscheduled-break', 'viewport');
  await page.getByRole('button', { name: 'Resume Testing' }).press('Enter');
  await expect(response).toHaveValue('By the fundamental theorem, the integral is F(1) - F(0).');

  await leavePlan(page, { stay: true });
  await expect(page.getByRole('button', { name: `Resume ${MATH}`, exact: true })).toBeVisible();
  await shot('left-attempt', 'viewport');
  await backHome(page);
  await expect(resumeButton(page, MATH, 1)).toBeFocused();
  await shot('home-with-saved-attempt');
  await resumeButton(page, MATH, 1).press('Enter');
  await expect(response).toHaveValue('By the fundamental theorem, the integral is F(1) - F(0).');

  await endSection(page);
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
  await expect(page.locator('[data-results="plan"]')).toBeVisible();
  await noSource(page);
  await shot('finished-results');
  await page.getByRole('button', { name: 'Back to Home', exact: true }).press('Enter');
  await expect(resumeButton(page, MATH, 1)).toBeFocused();
});

test('routing and loading pages, and a section that cannot load offers Retry', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/exams/fx-branch/route-keys/r1.js', async route => { await held; await route.fallback(); }, { times: 1 });
  await begin(page, BRANCH);
  await startSection(page);
  await openReview(page);
  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  const dialog = page.getByRole('dialog');
  await dialog.getByRole('checkbox').check();
  await dialog.getByRole('button', { name: 'End Section', exact: true }).press('Enter');
  // The page names the section being prepared and says what is happening.
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await expect(page.getByRole('status')).toHaveText('Choosing which module this section holds…');
  await shot('routing', 'viewport');
  release();
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await expect(page.getByText(/^A local practice rule/)).toBeVisible();
  await page.goto(appUrl);

  // The next section's prompts held back: the loading page; then refused once: the error page, and Retry.
  let open2!: () => void;
  const loading = new Promise<void>(resolve => { open2 = resolve; });
  await page.route('**/exams/fx-paper4/questions/m2.js', async route => { await loading; await route.abort(); }, { times: 1 });
  await begin(page, PAPER);
  await startSection(page);
  await endSection(page);
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await expect(page.getByRole('status')).toHaveText('Opening this section…');
  await shot('loading', 'viewport');
  open2();
  await expect(page.getByRole('alert')).toContainText('Could not prepare this section');
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await shot('load-error-retry', 'viewport');
  await page.getByRole('button', { name: 'Retry', exact: true }).press('Enter');
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();
});

test('the timer hides, and five minutes before the end it shows again with its notice', async ({ page, appUrl, shot }) => {
  await page.clock.install({ time: new Date('2027-05-01T09:00:00Z') });
  await open(page, appUrl);
  await begin(page, MATH, 'Standard');
  await expect(page.getByText('Time for this section: 30:00')).toBeVisible();
  await startSection(page);
  const timer = page.getByRole('timer', { name: 'Time remaining' });
  await expect(timer).toContainText('30:00');
  await page.getByRole('button', { name: 'Hide', exact: true }).press('Enter');
  await expect(page.getByRole('img', { name: 'Timer hidden' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Show', exact: true })).toBeFocused();
  await shot('timer-hidden', 'viewport');

  await page.clock.fastForward('25:01');
  await expect(page.getByText('Five minutes or less remain. The timer will stay visible.')).toBeVisible();
  await expect(timer).toContainText('4:5');
  await expect(page.getByRole('button', { name: 'Show', exact: true })).toHaveCount(0);
  await shot('five-minute-warning', 'viewport');
});

test.describe('read-only includes', () => {
  async function openHarness(page: Page, appUrl: string, review: 'module' | 'all') {
    const { outputFiles: [script] } = await build({
      entryPoints: [join(appRoot, 'e2e', 'support', 'plan-frame-harness.tsx')],
      bundle: true, write: false, loader: { '.css': 'empty' },
    });
    await routePlans(page, entries);
    await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script.text }));
    const url = new URL(appUrl);
    url.searchParams.set('form', 'cyber/1/fx-paper4');
    if (review === 'all') url.searchParams.set('all', 'm4');
    await page.goto(url.href);
    await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
    // Through the first three sections at once, with the first section's paper prompt done.
    await page.evaluate(async () => {
      const { session } = window.planFrame!;
      await session.dispatch({ type: 'begin' });
      await session.dispatch({ type: 'respond', id: 'fx-paper4-m1-q01', value: true });
      for (const step of ['m1', 'm2', 'break', 'm3']) {
        if (step === 'break') { await session.dispatch({ type: 'skipBreak' }); continue; }
        if (step !== 'm1') await session.dispatch({ type: 'begin' });
        await session.dispatch({ type: 'review' });
        await session.dispatch({ type: 'finish', confirmed: true });
      }
    });
    await expect(page.getByRole('heading', { name: 'Section 4', exact: true })).toBeFocused();
    await startSection(page);
  }

  test('the review card of an "all" scope lists them read only, named with their sections', async ({ page, appUrl, shot }) => {
    await openHarness(page, appUrl, 'all');
    await openReview(page);
    const card = page.locator('.ReviewCard');
    await expect(card.getByRole('heading')).toHaveText(['Section 4 Questions', 'From Section 1, to read only', 'From Section 2, to read only']);
    await expect(card.getByRole('button', { name: 'Question 1, answered, read only', exact: true })).toBeVisible();
    await expect(card.getByRole('button', { name: 'Question 1, no answer, read only', exact: true })).toBeVisible();
    await shot('review-read-only-includes', 'viewport');
    await card.getByRole('button', { name: 'Question 1, answered, read only', exact: true }).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 1');
    await expect(questionButton(page)).toHaveText('Earlier prompt 1 from Section 1');
    await expect(questionButton(page)).toBeFocused();
    const done = page.getByRole('checkbox', { name: 'I have finished this question on paper' });
    await expect(done).toBeChecked();
    await expect(done).toBeDisabled();
    await expect(page.getByRole('button', { name: 'Mark for Review' })).toHaveCount(0);
    await shot('included-prompt', 'viewport');
  });

  test('a "module" scope reviews its own prompts, and the navigator lists the includes read only', async ({ page, appUrl, shot }) => {
    await openHarness(page, appUrl, 'module');
    await questionButton(page).press('Enter');
    const navigator = page.locator('.Navigator');
    await expect(navigator.getByRole('heading')).toHaveText(['Section 4 Questions', 'From Section 1, to read only', 'From Section 2, to read only']);
    await shot('navigator-read-only-includes', 'viewport');
    await page.getByRole('button', { name: 'Go to Review Page' }).press('Enter');
    const card = page.locator('.ReviewCard');
    await expect(card.getByRole('heading')).toHaveText(['Section 4 Questions']);
    await expect(card.getByRole('button', { name: /^Question \d+, / })).toHaveCount(1);
  });
});
