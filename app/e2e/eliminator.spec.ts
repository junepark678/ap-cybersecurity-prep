import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure, type Box } from './harness.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import {
  assistiveClick, characterMiddle, collected, countedClick, doubleClickReleasedAt, drag, holdWeakly, onePixelDrag, outside, pressEnterOn,
  scriptedClickInside, selectedText, selectionReaches, shiftClick,
} from './support/choice-gestures.ts';
import { REQUIRED_VIEWPORTS } from './viewports.ts';
import { TOKENS } from '../src/styles/tokens.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The option eliminator and Mark for Review of #83 in the built app, over HTTP in both browsers (ADR 0002 section 7).
 * The sitting is written by the real engine and seeded into storage; the toggle, every strike, Undo and mark go through
 * the engine and are read back from what the app stored. Measured and decided values come from specs/ui through the
 * requirement helpers, so each assertion carries its requirement id. Geometry is asserted at the 1909×951 shell
 * reference viewport at device scale 1; each named state is also captured at the three required viewports.
 */
const SHELL = { width: 1909, height: 951 } as const;
const TOTAL = questionPackage().section1.questions.length;
const LETTERS = ['A', 'B', 'C', 'D'] as const;
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

const view = (page: Page) => ({
  content: page.locator('.ExamFrame__content'),
  column: page.locator('.QuestionColumn'),
  pane: page.locator('.QuestionPane'),
  bar: page.locator('.QuestionBar'),
  number: page.locator('.QuestionBar__number'),
  mark: page.locator('.QuestionBar__mark .TextButton'),
  markIcon: page.locator('.QuestionBar__mark .Icon'),
  markLabel: page.locator('.QuestionBar__mark .TextButton__label'),
  toggle: page.locator('.QuestionBar__eliminator .IconButton'),
  toggleIcon: page.locator('.QuestionBar__eliminator .IconButton .Icon'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  badge: (letter: string) => page.locator(`.Choice[data-option="${letter}"] .Choice__badge`),
  blocks: (letter: string) => page.locator(`.Choice[data-option="${letter}"] .Choice__text .Blocks`),
  run: (letter: string) => page.locator(`.Choice[data-option="${letter}"] [data-apcy-o="0"]`).first(),
  strike: (letter: string) => page.locator(`.ChoiceRow[data-row="${letter}"] .ChoiceRow__strike`),
  controls: page.locator('.ChoiceControl'),
  control: (letter: string) => page.locator(`.ChoiceControl[data-control="${letter}"]`),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
  navigator: page.getByRole('dialog', { name: 'Section I Questions' }),
  navCell: (n: number) => page.locator(`.Navigator .QuestionCell[data-index="${n - 1}"]`),
  goToReview: page.locator('.Navigator__foot .Pill'),
  reviewCell: (n: number) => page.locator(`.ReviewCard .QuestionCell[data-index="${n - 1}"]`),
});

const ID = 'e2e-eliminator';
async function openQuestion(page: Page, appUrl: string, viewport: Viewport = SHELL, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, ...sitting }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return view(page);
}
/** What the app has saved; ordinary edits are coalesced over 250 ms (ADR 0001 section 5), so poll. */
const savedQuestion = (page: Page, number: number) => expect.poll(async () => (await storedRecord(page, ID))!.attempt!.questions[number], { timeout: 2_000 });
const savedMode = (page: Page) => expect.poll(async () => (await storedRecord(page, ID))!.attempt!.prefs.eliminatorMode, { timeout: 2_000 });
const css = (locator: Locator, property: string) => locator.evaluate((element, key) => getComputedStyle(element).getPropertyValue(key), property);
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const token = (name: string) => TOKENS.find(entry => entry.name === name)!.value;
const px = (name: string) => Number.parseFloat(token(name));
const centreY = (box: Box) => box.y + box.height / 2;
const bottom = (box: Box) => box.y + box.height;
const right = (box: Box) => box.x + box.width;
const overlaps = (a: Box, b: Box) => a.x < right(b) && b.x < right(a) && a.y < bottom(b) && b.y < bottom(a);
/** The pointer away from every choice and control, so no hover state is drawn. */
const rest = (page: Page) => page.mouse.move(5, 300);

/** Every box, badge and first text run of the four choices: what must not move. */
const layout = (page: Page) => Promise.all(LETTERS.flatMap(letter => [view(page).choice(letter), view(page).badge(letter), view(page).run(letter)]).map(measure));
function expectSameLayout(before: Box[], after: Box[], what: string) {
  after.forEach((box, index) => {
    for (const key of ['x', 'y', 'width', 'height'] as const) expect(Math.abs(box[key] - before[index][key]), `${what}: box ${index} ${key}`).toBeLessThanOrEqual(0.5);
  });
}
/** The colours that make up a choice's appearance. */
const look = async (page: Page, letter: string) => {
  const v = view(page);
  return {
    border: await Promise.all(['top', 'right', 'bottom', 'left'].map(side => css(v.choice(letter), `border-${side}-color`))),
    borderWidth: await css(v.choice(letter), 'border-top-width'),
    fill: await css(v.choice(letter), 'background-color'),
    badgeBorder: await css(v.badge(letter), 'border-top-color'),
    badgeFill: await css(v.badge(letter), 'background-color'),
    badgeLetter: await css(v.badge(letter), 'color'),
    text: await css(v.blocks(letter), 'color'),
    runText: await css(v.run(letter), 'color'),
    strikes: await v.strike(letter).count(),
  };
};

test.describe('option eliminator at the 1909×951 shell reference viewport', () => {
  test('toggling the mode shows and hides the per-choice controls without moving the choice boxes', {
    tag: ['@UI-ELM-01', '@UI-ELM-02', '@UI-QBAR-06', '@UI-CHOICE-09', '@DEC-36', '@DEC-12', '@UI-CHOICE-01'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await rest(page);
    const before = await layout(page);
    await checkRequirement('DEC-36', async () => {
      await expect(v.toggle, 'the mode starts off').toHaveAttribute('aria-pressed', 'false');
      await expect(v.controls).toHaveCount(0);
    });
    await shot('mode-off', 'viewport');

    await v.toggle.click();
    await rest(page);
    await checkRequirement('UI-ELM-01', async () => {
      await expect(v.toggle).toHaveAttribute('aria-pressed', 'true');
      await expect(v.controls).toHaveCount(4);
      expectSameLayout(before, await layout(page), 'mode on');
    });
    await checkRequirement('UI-ELM-02', async () => {
      for (const letter of LETTERS) {
        const [box, control] = [await measure(v.choice(letter)), await measure(v.control(letter))];
        await expect(v.control(letter)).toBeVisible();
        await expect(v.control(letter)).toHaveAccessibleName(t('eliminateChoice', { letter }));
        expect(overlaps(box, control), `${letter}: the control is outside the box`).toBe(false);
        expect(Math.abs(control.x - right(box) - px('--choice-control-gap')), `${letter}: ${token('--choice-control-gap')} right of the box`).toBeLessThanOrEqual(0.5);
        expect(Math.abs(centreY(control) - centreY(box)), `${letter}: centred on the row`).toBeLessThanOrEqual(0.5);
        expect(right(control) - right(box), `${letter}: inside the reserved room`).toBeLessThanOrEqual(px('--choice-control-reserve'));
      }
    });
    await checkRequirement('UI-CHOICE-09', async () => {
      // Not eliminated: our own icon button, drawn from our strike icon.
      for (const letter of LETTERS) {
        await expect(v.control(letter).locator('svg.Icon--strike')).toHaveCount(1);
        await expect(v.control(letter)).toHaveText('');
      }
    });
    await checkRequirement('DEC-36', () => savedMode(page).toBe(true));
    await shot('mode-on', 'viewport');

    await v.toggle.click();
    await rest(page);
    await checkRequirement('UI-ELM-01', async () => {
      await expect(v.toggle).toHaveAttribute('aria-pressed', 'false');
      await expect(v.controls).toHaveCount(0);
      expectSameLayout(before, await layout(page), 'mode off again');
    });
    await checkRequirement('DEC-36', () => savedMode(page).toBe(false));
  });

  test('the toggle keeps its 28 × 26 px size; off is outlined white, on is solid blue-violet with a white icon', {
    tag: ['@UI-QBAR-06', '@DEC-11'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await rest(page);
    await expectBox(v.toggle, 'UI-QBAR-06');
    await checkRequirement('UI-QBAR-06', async () => {
      expect(await css(v.toggle, 'background-color'), 'off: white interior').toBe(rgb('#ffffff'));
      expect(await css(v.toggle, 'border-top-color'), 'off: thin dark-grey border').toBe(rgb(token('--colour-choice-border')));
      expect(await css(v.toggle, 'border-top-width')).toBe('1px');
      expect(await css(v.toggleIcon, 'color'), 'off: near-black icon').toBe(rgb(token('--colour-ink')));
    });
    const off = await measure(v.toggle);
    await v.toggle.click();
    await rest(page);
    await expectBox(v.toggle, 'UI-QBAR-06');
    await checkRequirement('UI-QBAR-06', async () => {
      // On: the solid blue-violet the shell spec records (about #4356a6), with a white icon.
      expect(token('--colour-eliminator-on')).toBe('#4356a6');
      expect(await css(v.toggle, 'background-color')).toBe(rgb('#4356a6'));
      expect(await css(v.toggle, 'border-top-color')).toBe(rgb('#4356a6'));
      expect(await css(v.toggleIcon, 'color'), 'on: white icon').toBe(rgb('#ffffff'));
      const on = await measure(v.toggle);
      for (const key of ['x', 'y', 'width', 'height'] as const) expect(Math.abs(on[key] - off[key]), `the toggle keeps its ${key}`).toBeLessThanOrEqual(0.5);
    });
    // DEC-11: the on toggle is an active icon toggle (8% black over its base on hover).
    await v.toggle.hover();
    await checkRequirement('DEC-11', async () => {
      expect(await css(v.toggle, 'background-image')).toContain('linear-gradient');
      expect(await css(v.toggle, 'background-color')).toBe(rgb('#4356a6'));
    });
    await rest(page);
    await shot('toggle-on', v.bar);
  });

  test('eliminating B then undoing restores its default appearance; the strike survives Next, Back and a reload', {
    tag: ['@UI-CHOICE-09', '@UI-ELM-03', '@UI-QBAR-07', '@UI-ELM-07', '@DEC-36', '@UI-CHOICE-01'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await rest(page);
    const before = await layout(page);
    const idle = await look(page, 'B');
    await v.toggle.click();
    await v.control('B').click();
    await rest(page);

    // UI-CHOICE-09: border, badge and text light grey (about #bfbcbc).
    for (const side of ['top', 'right', 'bottom', 'left']) await expectStyle(v.choice('B'), `border-${side}-color`, 'UI-CHOICE-09');
    await expectStyle(v.badge('B'), 'border-top-color', 'UI-CHOICE-09');
    await expectStyle(v.badge('B'), 'color', 'UI-CHOICE-09');
    await expectStyle(v.blocks('B'), 'color', 'UI-CHOICE-09');
    await expectStyle(v.run('B'), 'color', 'UI-CHOICE-09');
    await checkRequirement('UI-CHOICE-09', async () => {
      // The box keeps its size, 1 px border and white fill; the other choices keep their own look.
      expect(await css(v.choice('B'), 'border-top-width')).toBe('1px');
      expect(await css(v.choice('B'), 'background-color')).toBe(rgb('#ffffff'));
      expect(await css(v.badge('B'), 'background-color')).toBe(rgb('#ffffff'));
      for (const other of ['A', 'C', 'D']) expect(await look(page, other)).toEqual({ ...idle, strikes: 0 });
      // A thin near-black line across the middle of the row, from just left of the box to just right of it.
      const [box, line] = [await measure(v.choice('B')), await measure(v.strike('B'))];
      expect(line.height, 'the strike is thin').toBeLessThanOrEqual(2);
      expect(line.height).toBeCloseTo(px('--strike-thickness'), 1);
      expect(await css(v.strike('B'), 'background-color'), 'near-black').toBe(rgb(token('--colour-ink')));
      expect(Math.abs(centreY(line) - centreY(box)), 'across the middle of the row').toBeLessThanOrEqual(0.5);
      expect(line.x, 'starts just left of the box').toBeLessThan(box.x);
      expect(box.x - line.x).toBeLessThanOrEqual(px('--strike-overhang') + 0.5);
      expect(right(line), 'ends just right of the box').toBeGreaterThan(right(box));
      expect(right(line) - right(box)).toBeLessThanOrEqual(px('--strike-overhang') + 0.5);
      // The line lies over the badge and the text, under the Undo control.
      expect(overlaps(line, await measure(v.badge('B')))).toBe(true);
      expect(overlaps(line, await measure(v.control('B')))).toBe(false);
      expectSameLayout(before, await layout(page), 'after the strike');
    });
    await checkRequirement('UI-ELM-03', async () => {
      // The right-hand control becomes the bold underlined text Undo; the radio is described as eliminated.
      await expect(v.control('B')).toHaveText(text.undo);
      await expect(v.control('B')).toHaveAccessibleName(t('undoElimination', { letter: 'B' }));
      expect(await css(v.control('B'), 'font-weight')).toBe('700');
      expect(await css(v.control('B'), 'text-decoration-line')).toBe('underline');
      await expect(v.choice('B')).toHaveAccessibleDescription(text.choiceEliminated);
      await expect(v.choice('B')).toHaveAttribute('aria-checked', 'false');
      for (const other of ['A', 'C', 'D']) await expect(v.control(other)).toHaveAccessibleName(t('eliminateChoice', { letter: other }));
    });
    await shot('one-eliminated', 'viewport');
    await checkRequirement('UI-QBAR-07', () => savedQuestion(page, 1).toMatchObject({ eliminated: ['B'], selected: null }));

    // UI-QBAR-07, UI-ELM-07, DEC-36: the strike stays with question 1; the mode stays on for the section.
    await checkRequirement('UI-ELM-07', async () => {
      await v.next.click();
      await expect(v.number).toHaveText('2');
      await expect(page.locator('.Choice--eliminated'), 'question 2 has no strike').toHaveCount(0);
      await expect(v.toggle).toHaveAttribute('aria-pressed', 'true');
      await expect(v.controls).toHaveCount(4);
      await v.back.click();
      await expect(v.number).toHaveText('1');
      await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
      await expect(v.strike('B')).toHaveCount(1);
      await page.reload();
      await resumeFromHome(page, ID);
      await expect(v.pane).toBeVisible();
      await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
      await expect(v.control('B')).toHaveText(text.undo);
    });
    await checkRequirement('DEC-36', async () => {
      await expect(v.toggle, 'the mode survives a reload').toHaveAttribute('aria-pressed', 'true');
      // Turning the mode off hides the controls and keeps the strike.
      await v.toggle.click();
      await expect(v.controls).toHaveCount(0);
      await expect(v.strike('B')).toHaveCount(1);
      await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
      await v.toggle.click();
    });

    // Undo restores the default appearance exactly.
    await v.control('B').click();
    await rest(page);
    await checkRequirement('UI-ELM-03', async () => {
      expect(await look(page, 'B'), 'restored: the default appearance').toEqual(idle);
      await expect(v.strike('B')).toHaveCount(0);
      await expect(v.control('B')).toHaveAccessibleName(t('eliminateChoice', { letter: 'B' }));
      await expect(v.choice('B')).toHaveAccessibleDescription('');
      expectSameLayout(before, await layout(page), 'after Undo');
      await savedQuestion(page, 1).toMatchObject({ eliminated: [], selected: null });
    });
    await shot('restored', 'viewport');
  });

  test('selecting an eliminated choice restores and selects it in one action', {
    tag: ['@DEC-35', '@UI-CHOICE-10', '@UI-ELM-05'],
  }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await v.toggle.click();
    await v.control('B').click();
    await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
    await checkRequirement('DEC-35', async () => {
      // A press on the struck box (through the line, which lets it pass) chooses it.
      const line = await measure(v.strike('B'));
      await page.mouse.click(line.x + 200, line.y);
      await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
      await expect(v.choice('B')).not.toHaveClass(/Choice--eliminated/);
      await expect(v.strike('B')).toHaveCount(0);
      await expect(v.control('B')).toHaveAccessibleName(t('eliminateChoice', { letter: 'B' }));
      await savedQuestion(page, 1).toMatchObject({ selected: 'B', eliminated: [] });
    });
    await checkRequirement('UI-CHOICE-10', async () => {
      // The keyboard does the same: strike D, then Space on D restores and selects it, replacing B.
      await v.control('D').click();
      await v.choice('D').focus();
      await page.keyboard.press('Space');
      await expect(v.choice('D')).toHaveAttribute('aria-checked', 'true');
      await expect(v.choice('B')).toHaveAttribute('aria-checked', 'false');
      await expect(page.locator('.Choice--eliminated')).toHaveCount(0);
      await savedQuestion(page, 1).toMatchObject({ selected: 'D', eliminated: [] });
    });
    await checkRequirement('UI-ELM-05', () => expect(page.getByRole('radio', { checked: true })).toHaveCount(1));
  });

  test('a double click that selects words in a struck choice leaves it struck and the answer as it was, after a reload too', async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await v.toggle.click();
    await v.control('B').click();
    await v.choice('C').click();
    await savedQuestion(page, 1).toMatchObject({ selected: 'C', eliminated: ['B'] });
    // The first click would restore and select B (DEC-35); the second selects a word, so B is struck again and C chosen.
    await v.run('B').dblclick();
    expect(await page.evaluate(() => !document.getSelection()!.isCollapsed), 'the double click selects a word').toBe(true);
    await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
    await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
    await expect(v.strike('B')).toHaveCount(1);
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(v.pane).toBeVisible();
    expect((await storedRecord(page, ID))!.attempt!.questions[1], 'saved').toMatchObject({ selected: 'C', eliminated: ['B'] });
    await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
    await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  });

  test.describe('a gesture that selects text in a struck choice changes nothing (#447, ADR 0005 section 5)', () => {
    type View = ReturnType<typeof view>;
    /** C chosen and B struck, saved: where each gesture starts. */
    async function struckB(page: Page, appUrl: string) {
      const v = await openQuestion(page, appUrl);
      await v.toggle.click();
      await v.control('B').click();
      await v.choice('C').click();
      await savedQuestion(page, 1).toMatchObject({ selected: 'C', eliminated: ['B'] });
      return v;
    }
    /** The answer and the strikes on screen, and as saved. */
    async function expectState(page: Page, v: View, selected: string | null, eliminated: string[]) {
      for (const letter of LETTERS) {
        await expect(v.choice(letter), `${letter} checked`).toHaveAttribute('aria-checked', String(letter === selected));
        if (eliminated.includes(letter)) await expect(v.choice(letter), `${letter} struck`).toHaveClass(/Choice--eliminated/);
        else await expect(v.choice(letter), `${letter} not struck`).not.toHaveClass(/Choice--eliminated/);
      }
      await expect(page.locator('.ChoiceRow__strike')).toHaveCount(eliminated.length);
      await savedQuestion(page, 1).toMatchObject({ selected, eliminated });
    }
    /** The same after a reload: what was saved is what the sitting reopens. */
    async function expectAfterReload(page: Page, v: View, selected: string | null, eliminated: string[]) {
      await page.reload();
      await resumeFromHome(page, ID);
      await expect(v.pane).toBeVisible();
      expect((await storedRecord(page, ID))!.attempt!.questions[1], 'saved').toMatchObject({ selected, eliminated });
      await expectState(page, v, selected, eliminated);
    }
    /** A point in B's first line of text, and one in the gap between B and C, outside every choice. */
    async function points(page: Page, v: View) {
      const run = await measure(v.run('B'));
      const [b, c] = [await measure(v.choice('B')), await measure(v.choice('C'))];
      const x = Math.round(run.x + 20);
      const gap = { x, y: Math.round((bottom(b) + c.y) / 2) };
      expect(await outside(page, gap, '.Choice'), 'the gap is outside every choice').toBe(true);
      return { text: { x, y: Math.round(centreY(run)) }, gap };
    }

    test('a double click whose second press is released in the gap below the choice, after a reload too (R19)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const { text, gap } = await points(page, v);
      // The first click restores and selects B (DEC-35); the second selects a word and is dragged into the gap, so the
      // click that ends the gesture lands on the group around the choices.
      await doubleClickReleasedAt(page, text, gap);
      await expectState(page, v, 'C', ['B']);
      expect(await selectionReaches(v.choice('B')), 'the double click selected text in B').toBe(true);
      await expectAfterReload(page, v, 'C', ['B']);
      // A double click released on the choice still puts everything back, and a single click still chooses at once.
      await v.run('B').dblclick();
      await expectState(page, v, 'C', ['B']);
      await page.mouse.click(5, 300);
      await v.run('B').click();
      await expect(v.choice('B'), 'no wait for a second click').toHaveAttribute('aria-checked', 'true', { timeout: 250 });
      await expectState(page, v, 'B', []);
    });

    test('a 1 px drag across a character in a struck choice, after a reload too (R20)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      // A 1 px drag across the middle of a character selects just that character.
      await onePixelDrag(page, v.run('B'), 3);
      await expectState(page, v, 'C', ['B']);
      expect(await selectedText(page), 'one character').toHaveLength(1);
      expect(await selectionReaches(v.choice('B'))).toBe(true);
      await expectAfterReload(page, v, 'C', ['B']);
      // A plain click still chooses at once while text a drag selected in the choice is highlighted.
      await onePixelDrag(page, v.run('B'), 3);
      await v.run('B').click({ position: { x: 4, y: 4 } });
      await expect(v.choice('B'), 'no wait for a second click').toHaveAttribute('aria-checked', 'true', { timeout: 250 });
      await expectState(page, v, 'B', []);
    });

    test('a Shift-click that extends a selection into a struck choice, after a reload too (R20)', async ({ page, appUrl, browserName }) => {
      const v = await struckB(page, appUrl);
      // A drag over a few characters of B, then a Shift-click further along extends that selection.
      const [from, to, further] = await Promise.all([1, 4, 10].map(index => characterMiddle(v.run('B'), index)));
      await drag(page, { x: Math.round(from.x), y: from.y }, { x: Math.round(to.x), y: to.y });
      const dragged = await selectedText(page);
      await shiftClick(page, { x: Math.round(further.x), y: further.y });
      await expectState(page, v, 'C', ['B']);
      expect((await selectedText(page)).length, 'the Shift-click extended the selection').toBeGreaterThan(dragged.length);
      expect(await selectionReaches(v.choice('B'))).toBe(true);
      if (browserName === 'chromium') {
        // Chromium also extends a selection in the stem into the choice. WebKit collapses it instead, so there the
        // Shift-click is a plain click.
        const stem = await measure(page.locator('.QuestionPane__stem'));
        await drag(page, { x: Math.round(stem.x + 10), y: Math.round(stem.y + 8) }, { x: Math.round(stem.x + 80), y: Math.round(stem.y + 8) });
        await shiftClick(page, { x: Math.round(further.x), y: further.y });
        await expectState(page, v, 'C', ['B']);
        expect(await selectionReaches(v.choice('B')), 'the Shift-click extended the stem selection into B').toBe(true);
      }
      await expectAfterReload(page, v, 'C', ['B']);
    });

    test('assistive technology chooses even after a drag left text selected in the choice, after a reload too (R22)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const { text, gap } = await points(page, v);
      // A drag from B's text into the gap selects text in B; its click lands outside B and chooses nothing.
      await drag(page, text, gap);
      await expectState(page, v, 'C', ['B']);
      expect(await selectionReaches(v.choice('B'))).toBe(true);
      // Assistive technology activates B with that text still selected: a click with no count. It restores and selects
      // B in one action (DEC-35).
      await assistiveClick(v.choice('B'));
      await expectState(page, v, 'B', []);
      await expectAfterReload(page, v, 'B', []);
    });

    test('assistive technology chooses while a press that selects text is held, and that press then chooses nothing (R22)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const d = await characterMiddle(v.run('D'), 2);
      await page.mouse.move(Math.round(d.x), d.y);
      await page.mouse.down();
      await page.mouse.move(Math.round(d.x) + 40, d.y, { steps: 4 });
      await assistiveClick(v.choice('A'));
      await expect(v.choice('A')).toHaveAttribute('aria-checked', 'true');
      // The release on D ends a press the activation overtook: its click neither chooses D nor puts C back.
      await page.mouse.up();
      await expectState(page, v, 'A', ['B']);
      await expectAfterReload(page, v, 'A', ['B']);
    });

    for (const [name, key, start] of [['Enter', 'Enter', 'struck'], ['Space', 'Space', 'blank']] as const) {
      test(`${name} on the choice while a press that selects its text is held keeps that answer, after a reload too (R24)`, async ({ page, appUrl }) => {
        // From C chosen and B struck, or (Space) from no answer at all.
        const v = start === 'struck' ? await struckB(page, appUrl) : await openQuestion(page, appUrl);
        const [from, to] = await Promise.all([1, 4].map(index => characterMiddle(v.run('B'), index)));
        await page.mouse.move(Math.round(from.x), from.y);
        await page.mouse.down();
        await page.mouse.move(Math.round(to.x), to.y, { steps: 4 });
        expect(await selectionReaches(v.choice('B')), 'the held press selects text in B').toBe(true);
        await expect(v.choice('B'), 'the press focused B').toBeFocused();
        // The key restores and selects B (DEC-35), and the answer is saved before the press is released.
        await page.keyboard.press(key);
        await expectState(page, v, 'B', []);
        // The release ends a press begun before that answer: it puts nothing back.
        await page.mouse.up();
        await expectState(page, v, 'B', []);
        await expectAfterReload(page, v, 'B', []);
      });
    }

    test('assistive technology choosing between the clicks of a double click keeps its answer, after a reload too (R25)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const { text } = await points(page, v);
      await page.mouse.click(text.x, text.y);
      await expectState(page, v, 'B', []);
      await assistiveClick(v.choice('A'));
      await expectState(page, v, 'A', []);
      // The second press selects a word in B. Putting back C and B's strike would undo the activation.
      await countedClick(page, 2);
      await expectState(page, v, 'A', []);
      expect(await selectionReaches(v.choice('B')), 'the double click selected a word in B').toBe(true);
      await expectAfterReload(page, v, 'A', []);
    });

    test('assistive technology choosing during the second press keeps its answer through a third click, after a reload too (R25)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const { text } = await points(page, v);
      await page.mouse.click(text.x, text.y);
      await expectState(page, v, 'B', []);
      await page.mouse.down({ clickCount: 2 });
      await assistiveClick(v.choice('A'));
      await expectState(page, v, 'A', []);
      await page.mouse.up({ clickCount: 2 });
      await expectState(page, v, 'A', []);
      await countedClick(page, 3);
      await expectState(page, v, 'A', []);
      expect(await selectionReaches(v.choice('B')), 'the triple click selected B\'s line').toBe(true);
      await expectAfterReload(page, v, 'A', []);
    });

    for (const [name, key, selected, eliminated] of [
      ['Ctrl+Shift+1 (select A)', 'Control+Shift+Digit1', 'A', []],
      ['Ctrl+Alt+2 (strike B, which clears it)', 'Control+Alt+Digit2', null, ['B']],
    ] as const) {
      test(`the shortcut ${name} during the second press of a double click keeps its change, after a reload too (R28)`, async ({ page, appUrl }) => {
        const v = await struckB(page, appUrl);
        const { text } = await points(page, v);
        await page.mouse.click(text.x, text.y);
        await expectState(page, v, 'B', []);
        await page.mouse.down({ clickCount: 2 });
        await page.keyboard.press(key);
        await expectState(page, v, selected, [...eliminated]);
        await page.mouse.up({ clickCount: 2 });
        await expectState(page, v, selected, [...eliminated]);
        expect(await selectionReaches(v.choice('B')), 'the double click selected a word in B').toBe(true);
        await expectAfterReload(page, v, selected, [...eliminated]);
      });
    }

    test('a script clicking the choice inside the first click keeps its change, after a reload too (R29)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      const { text } = await points(page, v);
      // The first click restores and selects B; inside its dispatch a script clicks B again, which clears it (DEC-33).
      await scriptedClickInside(page, '.Choice[data-option="B"]', '.Choice[data-option="B"]');
      await page.mouse.click(text.x, text.y);
      await expectState(page, v, null, []);
      await countedClick(page, 2);
      await expectState(page, v, null, []);
      expect(await selectionReaches(v.choice('B')), 'the double click selected a word in B').toBe(true);
      await expectAfterReload(page, v, null, []);
    });

    test('Enter on an unrelated control between the clicks of a double click still lets it put everything back (R30)', async ({ page, appUrl }) => {
      const v = await struckB(page, appUrl);
      await v.run('B').click({ position: { x: 4, y: 4 } });
      await expectState(page, v, 'B', []);
      // The Option Eliminator toggle, from the keyboard: a click with no count that changes no answer and no strike.
      await pressEnterOn(v.toggle);
      await expect(v.toggle).toHaveAttribute('aria-pressed', 'false');
      await expectState(page, v, 'B', []);
      const { text } = await points(page, v);
      await page.mouse.move(text.x, text.y);
      await countedClick(page, 2);
      await expectState(page, v, 'C', ['B']);
      expect(await selectionReaches(v.choice('B')), 'the double click selected a word in B').toBe(true);
      await expectAfterReload(page, v, 'C', ['B']);
    });

    /** Nothing chosen or struck on screen, and questions 1 and 2 saved without an answer or a strike. */
    async function expectBlank(page: Page) {
      await expect(page.locator('.Choice[aria-checked="true"]'), 'nothing chosen on screen').toHaveCount(0);
      await expect(page.locator('.Choice--eliminated'), 'nothing struck on screen').toHaveCount(0);
      for (const number of [1, 2]) await savedQuestion(page, number).toMatchObject({ selected: null, eliminated: [] });
    }

    for (const [name, start, control] of [['Next', 1, 'next'], ['Back', 2, 'back']] as const) {
      test(`a press held on a choice while ${name} opens another question chooses nothing there, after a reload too (R34)`, async ({ page, appUrl }) => {
        const v = await openQuestion(page, appUrl, SHELL, { index: start - 1 });
        await expect(v.number).toHaveText(String(start));
        const { text: point } = await points(page, v);
        await page.mouse.move(point.x, point.y);
        await page.mouse.down();
        await pressEnterOn(v[control]);
        await expect(v.number).toHaveText(String(3 - start));
        expect(await outside(page, point, '.Choice[data-option="B"]'), 'the release lands on the other question\'s B').toBe(false);
        await page.mouse.up();
        await expectBlank(page);
        await page.reload();
        await resumeFromHome(page, ID);
        await expect(v.number).toHaveText(String(3 - start));
        await expectBlank(page);
      });
    }

    /** A second window resuming the sitting at the same question, which leaves this one superseded and read-only. */
    async function takeOver(page: Page, appUrl: string) {
      const other = await page.context().newPage();
      await other.goto(appUrl);
      await resumeFromHome(other, ID);
      await expect(view(other).number).toHaveText('1');
      await expect(page.locator('.ReadOnlyNotice')).toContainText(text.readOnlyNotice);
      return other;
    }
    const continueHere = (page: Page) => page.locator('.ReadOnlyNotice').getByRole('button', { name: text.continueHere });
    /** A press held on B's text where it is drawn now. */
    async function holdB(page: Page, v: View) {
      const { text: point } = await points(page, v);
      await page.mouse.move(point.x, point.y);
      await page.mouse.down();
      return point;
    }

    test('a press held in a superseded window while Continue here takes the attempt back chooses nothing, after a reload too (R35)', async ({ page, appUrl }) => {
      const v = await openQuestion(page, appUrl);
      const other = await takeOver(page, appUrl);
      const point = await holdB(page, v);
      await pressEnterOn(continueHere(page));
      await expect(page.locator('.ReadOnlyNotice')).toHaveCount(0);
      expect(await outside(page, point, '.Choice[data-option="B"]'), 'the release lands on B').toBe(false);
      await page.mouse.up();
      await expectState(page, v, null, []);
      await expectAfterReload(page, v, null, []);
      await other.close();
    });

    test('a press held in a superseded window keeps the newer answer Continue here brings back, after a reload too (R35)', async ({ page, appUrl }) => {
      const v = await openQuestion(page, appUrl);
      const other = await takeOver(page, appUrl);
      await view(other).choice('C').click();
      await savedQuestion(page, 1).toMatchObject({ selected: 'C' });
      const point = await holdB(page, v);
      await pressEnterOn(continueHere(page));
      await expect(page.locator('.ReadOnlyNotice')).toHaveCount(0);
      await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
      expect(await outside(page, point, '.Choice[data-option="B"]'), 'the release lands on B').toBe(false);
      await page.mouse.up();
      await expectState(page, v, 'C', []);
      await expectAfterReload(page, v, 'C', []);
      await other.close();
    });

    test('a press held while another window takes the attempt over chooses nothing, after Continue here and a reload too (R35)', async ({ page, appUrl }) => {
      const v = await openQuestion(page, appUrl);
      const point = await holdB(page, v);
      const other = await takeOver(page, appUrl);
      expect(await outside(page, point, '.Choice[data-option="B"]'), 'the release lands on B').toBe(false);
      await page.mouse.up();
      await expect(v.choice('B')).toHaveAttribute('aria-checked', 'false');
      await savedQuestion(page, 1).toMatchObject({ selected: null, eliminated: [] });
      await pressEnterOn(continueHere(page));
      await expect(page.locator('.ReadOnlyNotice')).toHaveCount(0);
      await expectState(page, v, null, []);
      await expectAfterReload(page, v, null, []);
      await other.close();
    });

    test('keeps nothing of a question left with a gesture unfinished (R26)', async ({ page, appUrl, browserName }) => {
      const v = await openQuestion(page, appUrl);
      await holdWeakly(v.choice('B'), 'B');
      const { text } = await points(page, v);
      // One click, which a second could still join, then Next from the keyboard.
      await page.mouse.click(text.x, text.y);
      await page.keyboard.press('Control+Alt+KeyX');
      await expect(v.number).toHaveText('2');
      await page.mouse.move(5, 5);
      await expect.poll(collected(page, browserName, 'B'), { timeout: 15_000 }).toBe(true);
    });

    test('keeps nothing of a question left while a press outside every choice is held (R32)', async ({ page, appUrl, browserName }) => {
      const v = await openQuestion(page, appUrl);
      await holdWeakly(v.choice('B'), 'B');
      const { text } = await points(page, v);
      // A double click that selects a word in B, then a press held on the stem while Next goes to question 2.
      await page.mouse.dblclick(text.x, text.y);
      expect(await selectionReaches(v.choice('B'))).toBe(true);
      const stem = await measure(page.locator('.QuestionPane__stem'));
      await page.mouse.move(Math.round(stem.x + 10), Math.round(stem.y + 8));
      await page.mouse.down();
      await page.keyboard.press('Control+Alt+KeyX');
      await expect(v.number).toHaveText('2');
      await page.mouse.up();
      await page.mouse.move(5, 5);
      await expect.poll(collected(page, browserName, 'B'), { timeout: 15_000 }).toBe(true);
    });
  });

  test('eliminating the selected choice clears the answer; striking another choice leaves it', {
    tag: ['@DEC-35', '@UI-CHOICE-10', '@UI-ELM-04', '@UI-ELM-05', '@UI-CHOICE-09'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await v.choice('C').click();
    await v.toggle.click();
    await checkRequirement('DEC-35', async () => {
      await v.control('C').click();
      await expect(v.choice('C')).toHaveAttribute('aria-checked', 'false');
      await expect(v.choice('C')).toHaveClass(/Choice--eliminated/);
      await expect(page.getByRole('radio', { checked: true }), 'a choice cannot be both selected and eliminated').toHaveCount(0);
      await savedQuestion(page, 1).toMatchObject({ selected: null, eliminated: ['C'] });
    });
    await checkRequirement('UI-ELM-04', async () => {
      // Striking another choice, or Undo on it, leaves the answer unchanged.
      await v.choice('D').click();
      await v.control('B').click();
      await expect(v.choice('D')).toHaveAttribute('aria-checked', 'true');
      // Stored in the order struck (the view draws them in A to D order).
      await savedQuestion(page, 1).toMatchObject({ selected: 'D', eliminated: ['C', 'B'] });
      await v.control('C').click();
      await expect(v.choice('D')).toHaveAttribute('aria-checked', 'true');
      await savedQuestion(page, 1).toMatchObject({ selected: 'D', eliminated: ['B'] });
    });
    await rest(page);
    // Eliminated B beside selected D: the struck look and the selected look side by side.
    await expectStyle(v.choice('B'), 'border-top-color', 'UI-CHOICE-09');
    await expectStyle(v.choice('D'), 'border-top-width', 'UI-CHOICE-06');
    await checkRequirement('UI-CHOICE-09', async () => {
      expect(await css(v.choice('D'), 'border-top-color')).toBe(rgb('#006abd'));
      expect(await css(v.badge('D'), 'background-color')).toBe(rgb('#006abd'));
      await expect(v.strike('D')).toHaveCount(0);
      await expect(v.strike('B')).toHaveCount(1);
    });
    await shot('eliminated-and-selected', 'viewport');
    await checkRequirement('UI-ELM-05', async () => {
      // All four may be struck; the last one struck is the selected D, which clears the answer.
      for (const letter of ['A', 'C', 'D']) await v.control(letter).click();
      await expect(page.locator('.Choice--eliminated')).toHaveCount(4);
      await savedQuestion(page, 1).toMatchObject({ selected: null, eliminated: ['B', 'A', 'C', 'D'] });
    });
  });

  test('each outer control is its own keyboard stop with the ring; Enter and Space act on it alone', {
    tag: ['@DEC-12', '@DEC-10', '@UI-FOCUS-01', '@UI-QBAR-06', '@UI-CHOICE-09'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    const radio = (letter: string) => page.getByRole('radio', { name: new RegExp(`^${letter} `) });
    await checkRequirement('DEC-12', async () => {
      await v.mark.focus();
      await page.keyboard.press('Tab');
      await expect(v.toggle).toBeFocused();
      await page.keyboard.press('Space');
      await expect(v.toggle).toHaveAttribute('aria-pressed', 'true');
      await expect(v.toggle, 'the toggle keeps focus').toBeFocused();
      // Tab order: the choice group (one stop), then each row's control in row order, then the footer.
      await page.keyboard.press('Tab');
      await expect(radio('A')).toBeFocused();
      for (const letter of LETTERS) {
        await page.keyboard.press('Tab');
        await expect(v.control(letter)).toBeFocused();
      }
      await page.keyboard.press('Tab');
      await expect(v.position).toBeFocused();
      // Enter on B's control strikes B only: no answer, and focus stays on the same control, which now reads Undo.
      await v.control('B').focus();
      await page.keyboard.press('Enter');
      await expect(v.choice('B')).toHaveClass(/Choice--eliminated/);
      await expect(v.control('B')).toHaveText(text.undo);
      await expect(v.control('B')).toBeFocused();
      await expect(page.getByRole('radio', { checked: true })).toHaveCount(0);
    });
    await checkRequirement('DEC-10', async () => {
      expect(await v.control('B').evaluate(element => element.matches(':focus-visible'))).toBe(true);
      expect(await css(v.control('B'), 'outline-style')).toBe('solid');
      expect(await css(v.control('B'), 'outline-width')).toBe('3px');
    });
    await expectStyle(v.control('B'), 'outline-color', 'UI-FOCUS-01');
    await shot('undo-focused', 'viewport');
    await checkRequirement('DEC-12', async () => {
      // Space on Undo restores B, still without choosing it; focus stays on the control.
      await page.keyboard.press('Space');
      await expect(v.choice('B')).not.toHaveClass(/Choice--eliminated/);
      await expect(v.control('B')).toBeFocused();
      await expect(v.control('B')).toHaveAccessibleName(t('eliminateChoice', { letter: 'B' }));
      await expect(page.getByRole('radio', { checked: true })).toHaveCount(0);
      await savedQuestion(page, 1).toMatchObject({ selected: null, eliminated: [] });
      // The toggle takes the ring too.
      await v.toggle.focus();
      await page.keyboard.press('Shift+Tab');
      await page.keyboard.press('Tab');
      await expect(v.toggle).toBeFocused();
      expect(await css(v.toggle, 'outline-width')).toBe('3px');
    });
    await expectStyle(v.toggle, 'outline-color', 'UI-FOCUS-01');
  });
});

const SPLIT = questionPackage().section1.questions.findIndex(question => question.number === 10);
// Exercise a long stem and uneven row heights through the renderer. In this response alone, borrow the
// fixture's stress content from Q35, leaving Q10's layout, shared stimulus, number and other choices intact.
async function withLongContent(page: Page) {
  await page.route('**/exams/fx-full.questions.js', async route => {
    const response = await route.fetch();
    await route.fulfill({ response, body: `${await response.text()}
      {
        const questions = self.APCY_DATA['fx-full/questions'].payload.section1.questions;
        const current = questions.find(q => q.number === 10);
        const long = questions.find(q => q.number === 35);
        current.stem = long.stem;
        current.options.B = long.options.B;
        current.options.D = long.options.D;
      }` });
  });
}

for (const viewport of [{ width: 960, height: 540 }, { width: 1280, height: 800 }]) {
  for (const long of [false, true]) {
    test(`Q10 split with ${long ? 'long content' : 'fixture content'} at ${name(viewport)} keeps Undo outside the choices at rest and both limits`, {
      tag: ['@DEC-12', '@DEC-32', '@DEC-38', '@DEC-39', '@UI-ELM-01', '@UI-ELM-02', '@UI-CHOICE-09'],
    }, async ({ page, appUrl, shot }) => {
      if (long) await withLongContent(page);
      const v = await openQuestion(page, appUrl, viewport, { index: SPLIT });
      const divider = page.getByRole('separator', { name: text.resizePanes });
      const left = page.locator('.SplitPanes__scroll--left');
      const pane = page.locator('.SplitPanes__scroll--right');
      const group = pane.getByRole('radiogroup', { name: text.answerChoices });
      await expect(left.locator('[data-apcy-scope="stimulus-fx-full-s01"]')).toBeVisible();
      await expect(v.number).toHaveText('10');
      // Keyboard focus scrolls tall rows into view. Compare positions relative to the question column.
      const boxes = async () => {
        const top = (await measure(v.column)).y;
        return (await layout(page)).map(box => ({ ...box, y: box.y - top }));
      };
      await v.mark.click();
      await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
      for (const [share, key] of [[50, null], [30, 'Home'], [70, 'End']] as const) {
        if (key) await divider.press(key);
        await checkRequirement('DEC-39', async () => {
          await expect(divider).toHaveAttribute('aria-valuenow', String(share));
          const width = (await measure(v.content)).width - (await measure(divider)).width;
          expect(Math.abs((await measure(left)).width - width * share / 100)).toBeLessThan(1);
        });
        await v.toggle.focus();
        const before = await boxes();
        await page.keyboard.press('Space');
        await expect(v.controls).toHaveCount(4);
        expectSameLayout(before, await boxes(), 'mode on');
        if (!long && share === 70) await shot(`split-${name(viewport)}-70-bar`, 'viewport');
        await checkRequirement('DEC-12', async () => {
          await expect(group.getByRole('radio')).toHaveCount(4);
          await expect(group.getByRole('button')).toHaveCount(0);
          await page.keyboard.press('Tab');
          await expect(v.choice('A')).toBeFocused();
          await page.keyboard.press('ArrowDown');
          await expect(v.choice('B')).toBeFocused();
          await page.keyboard.press('Tab');
          await expect(v.control('A')).toBeFocused();
          await page.keyboard.press('Tab');
          await expect(v.control('B')).toBeFocused();
          await page.keyboard.press('Enter');
          await expect(v.control('B')).toBeFocused();
          await expect(v.control('B')).toHaveAccessibleName(t('undoElimination', { letter: 'B' }));
          await expect(v.choice('B')).toHaveAccessibleDescription(text.choiceEliminated);
          await expect(group.getByRole('radio', { checked: true })).toHaveCount(0);
        });
        await checkRequirement('DEC-32', async () => {
          const [bar, number, mark, toggle] = await Promise.all([v.bar, v.number, v.mark, v.toggle].map(measure));
          expect(right(number)).toBeLessThanOrEqual(mark.x);
          expect(right(mark)).toBeLessThanOrEqual(toggle.x);
          expect(right(toggle)).toBeLessThanOrEqual(right(bar) + 0.5);
          const width = await pane.evaluate(element => element.clientWidth);
          const edge = (await measure(pane)).x + width;
          const column = await measure(v.column);
          expect(Math.abs(edge - right(column) - (width - column.width) / 2)).toBeLessThan(1);
          if (viewport.width === 1280 && share === 50) expect((await measure(v.choice('A'))).width).toBeGreaterThanOrEqual(420);
          if (long) expect((await measure(v.choice('B'))).height).toBeGreaterThan((await measure(v.choice('A'))).height);
          let end = bottom(await measure(page.locator('.QuestionPane__stem')));
          for (const letter of LETTERS) {
            const [choice, control, badge, blocks] = await Promise.all([v.choice(letter), v.control(letter), v.badge(letter), v.blocks(letter)].map(measure));
            expect(choice.width).toBeCloseTo(column.width, 0);
            expect(choice.y).toBeGreaterThan(end);
            expect(right(badge)).toBeLessThan(blocks.x);
            expect(right(blocks)).toBeLessThan(right(choice));
            expect(control.x).toBeGreaterThan(right(choice));
            expect(right(control) + px('--focus-width'), `${letter} and focus ring fit the pane`).toBeLessThanOrEqual(edge + 0.5);
            expect(Math.abs(centreY(control) - centreY(choice))).toBeLessThanOrEqual(0.5);
            end = bottom(choice);
          }
          expect(right(await measure(v.strike('B')))).toBeLessThan((await measure(v.control('B'))).x);
          for (const scroll of [left, pane]) expect(await scroll.evaluate(element => element.scrollWidth <= element.clientWidth)).toBe(true);
          await expectNoHorizontalOverflow(page);
          expectSameLayout(before, await boxes(), 'B struck');
        });
        await shot(`split-${name(viewport)}-${share}-${long ? 'long' : 'fixture'}`, 'viewport');
        await page.keyboard.press('Space');
        await expect(v.strike('B')).toHaveCount(0);
        await v.toggle.press('Enter');
        await expect(v.controls).toHaveCount(0);
        expectSameLayout(before, await boxes(), 'after Undo and mode off');
      }
    });
  }
}

test('Q10 restores its own mark, strikes, selected radio and divider after navigating within the set and reloading', {
  tag: ['@DEC-12', '@DEC-33', '@DEC-36', '@DEC-37', '@DEC-40', '@UI-SPLIT-07'],
}, async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl, { width: 960, height: 540 }, { index: SPLIT });
  const divider = page.getByRole('separator', { name: text.resizePanes });
  await divider.press('End');
  await v.mark.click();
  await v.toggle.click();
  await v.choice('C').click();
  await v.control('B').click();
  await savedQuestion(page, 10).toMatchObject({ selected: 'C', eliminated: ['B'], marked: true });
  await v.next.click();
  await expect(v.number).toHaveText('11');
  await expect(v.toggle).toHaveAttribute('aria-pressed', 'true');
  await expect(v.mark).toHaveAttribute('aria-pressed', 'false');
  await expect(v.strike('B')).toHaveCount(0);
  await v.position.click();
  await expect(v.navCell(10)).toHaveClass(/QuestionCell--marked/);
  await v.navCell(10).click();
  await expect(v.number).toHaveText('10');
  await page.reload();
  await resumeFromHome(page, ID);
  await expect(divider).toHaveAttribute('aria-valuenow', '70');
  await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
  await expect(v.control('B')).toHaveText(text.undo);
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  // Tab reaches the selected radio before any outer control. Moving to B does not change the
  // answer, so Shift+Tab back from the first control must return to C.
  await v.toggle.press('Tab');
  await expect(v.choice('C')).toBeFocused();
  await page.keyboard.press('ArrowUp');
  await expect(v.choice('B')).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(v.control('A')).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(v.choice('C')).toBeFocused();
});

test.describe('Mark for Review', () => {
  test('marking question 5 shows the mark in the navigator and the review grid; unmarking removes it', {
    tag: ['@UI-QBAR-04', '@UI-QBAR-05', '@UI-MRK-01', '@UI-MRK-02', '@UI-MRK-03', '@DEC-37', '@UI-NAV-08', '@DEC-42', '@DEC-45', '@UI-REVIEW-05'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl, SHELL, { index: 4 });
    await expect(v.number).toHaveText('5');
    await checkRequirement('UI-MRK-01', async () => {
      // Unmarked: the outline bookmark in near-black and a regular label.
      await expect(v.mark).toHaveAttribute('aria-pressed', 'false');
      expect(await css(v.markLabel, 'font-weight')).toBe('400');
      expect(await css(v.markIcon, 'color')).toBe(rgb(token('--colour-ink')));
      expect(await v.markIcon.evaluate(element => element.classList.contains('Icon--filled'))).toBe(false);
    });
    await v.mark.click();
    await rest(page);
    await expectStyle(v.markIcon, 'color', 'UI-QBAR-05');
    await expectStyle(v.markIcon, 'color', 'UI-MRK-02');
    await expectBox(v.markIcon, 'UI-QBAR-04');
    await checkRequirement('UI-QBAR-04', async () => {
      await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
      expect(await css(v.markLabel, 'font-weight'), 'bold label when marked').toBe('700');
      expect(await v.markIcon.evaluate(element => element.classList.contains('Icon--filled')), 'filled bookmark').toBe(true);
      // The fill paints the bookmark shape in the marked red.
      expect(await v.markIcon.locator('.Icon__fill').evaluate(element => getComputedStyle(element).fill)).toBe(rgb(token('--colour-mark')));
    });
    await checkRequirement('UI-MRK-03', () => savedQuestion(page, 5).toMatchObject({ marked: true, selected: null }));
    await shot('marked', 'viewport');

    // The navigator shows the mark on cell 5 (DEC-42: our corner triangle in #bf2b3f).
    await v.position.click();
    await expect(v.navigator).toBeVisible();
    await rest(page);
    await checkRequirement('DEC-42', async () => {
      await expect(v.navCell(5)).toHaveClass(/QuestionCell--marked/);
      await expect(v.navCell(5).locator('.QuestionCell__mark')).toBeVisible();
      expect(await css(v.navCell(5).locator('.QuestionCell__mark'), 'color')).toBe(rgb('#bf2b3f'));
      await expect(v.navCell(5)).toHaveAccessibleName(new RegExp(`${text.cellMarked}`));
      await expect(page.locator('.Navigator .QuestionCell--marked')).toHaveCount(1);
    });
    await expectBox(v.navCell(5).locator('.QuestionCell__mark'), 'UI-NAV-08');
    await shot('marked-navigator', 'viewport');
    // The review grid shows it too.
    await v.goToReview.click();
    await expect(page.locator('.ReviewPage')).toBeVisible();
    await checkRequirement('DEC-45', async () => {
      await expect(v.reviewCell(5)).toHaveClass(/QuestionCell--marked/);
      await expect(v.reviewCell(5).locator('.QuestionCell__mark')).toBeVisible();
      await expect(page.locator('.ReviewCard .QuestionCell--marked')).toHaveCount(1);
      await expect(page.locator('.ReviewCard .QuestionCell')).toHaveCount(TOTAL);
    });
    await shot('marked-review', 'viewport');

    // Back to question 5 from the review grid, survive a reload, then unmark.
    await checkRequirement('UI-REVIEW-05', async () => {
      await v.reviewCell(5).click();
      await expect(v.number).toHaveText('5');
    });
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(v.pane).toBeVisible();
    await checkRequirement('DEC-37', async () => {
      await expect(v.mark, 'the mark survives a reload').toHaveAttribute('aria-pressed', 'true');
      await v.mark.click();
      await expect(v.mark).toHaveAttribute('aria-pressed', 'false');
      await savedQuestion(page, 5).toMatchObject({ marked: false });
      await v.position.click();
      await expect(v.navigator).toBeVisible();
      await expect(v.navCell(5)).not.toHaveClass(/QuestionCell--marked/);
      await expect(page.locator('.Navigator .QuestionCell__mark')).toHaveCount(0);
      await v.goToReview.click();
      await expect(page.locator('.ReviewPage')).toBeVisible();
      await expect(v.reviewCell(5)).not.toHaveClass(/QuestionCell--marked/);
      await expect(page.locator('.ReviewCard .QuestionCell__mark')).toHaveCount(0);
    });
    await shot('unmarked-review', 'viewport');
  });
});

for (const viewport of REQUIRED_VIEWPORTS) {
  test(`screenshots of mode off, mode on, one eliminated, eliminated plus another selected and marked at ${name(viewport)}`, {
    tag: ['@UI-ELM-01', '@UI-CHOICE-09', '@UI-QBAR-04', '@DEC-32'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl, viewport);
    await rest(page);
    await shot(`mode-off-${name(viewport)}`, 'viewport');
    await v.toggle.click();
    await rest(page);
    await shot(`mode-on-${name(viewport)}`, 'viewport');
    await v.control('B').click();
    await rest(page);
    await shot(`one-eliminated-${name(viewport)}`, 'viewport');
    await v.choice('D').click();
    await rest(page);
    await expect(v.choice('D')).toHaveAttribute('aria-checked', 'true');
    await shot(`eliminated-and-selected-${name(viewport)}`, 'viewport');
    await v.mark.click();
    await rest(page);
    await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
    await shot(`marked-${name(viewport)}`, 'viewport');
    await checkRequirement('DEC-32', async () => {
      await expectNoHorizontalOverflow(page);
      for (const letter of LETTERS) expect(right(await measure(v.control(letter)))).toBeLessThanOrEqual(viewport.width);
    });
  });
}
