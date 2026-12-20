import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure, type Box } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { REQUIRED_VIEWPORTS } from './viewports.ts';
import { SEPARATOR } from '../src/styles/tokens.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The single-column question view of #78 in the built app, over HTTP in both browsers (ADR 0002 section 7). The
 * sitting is written by the real engine and seeded into storage; every choice and mark goes through the engine and is
 * read back from what the app stored. Measured and decided values come from specs/ui through the requirement helpers,
 * so each assertion carries its requirement id. Geometry is asserted at the 1909×951 shell reference viewport at device
 * scale 1; the screenshots of each state are taken at the three required viewports.
 */
const SHELL = { width: 1909, height: 951 } as const;
const PACK = questionPackage();
/** fx-full question 35: stem and options long enough to wrap over several lines (docs/contracts.md, stress cases). */
const LONG = PACK.section1.questions.findIndex(question => question.number === 35);
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;
const LETTERS = ['A', 'B', 'C', 'D'] as const;

const view = (page: Page) => ({
  headerRule: page.locator('.ExamFrame__header > .Separator'),
  content: page.locator('.ExamFrame__content'),
  column: page.locator('.QuestionColumn'),
  pane: page.locator('.QuestionPane'),
  bar: page.locator('.QuestionBar'),
  number: page.locator('.QuestionBar__number'),
  mark: page.locator('.QuestionBar__mark .TextButton'),
  markIcon: page.locator('.QuestionBar__mark .Icon'),
  markLabel: page.locator('.QuestionBar__mark .TextButton__label'),
  eliminator: page.locator('.QuestionBar__eliminator .IconButton'),
  barRule: page.locator('.QuestionPane > .Separator'),
  stem: page.locator('.QuestionPane__stem'),
  group: page.getByRole('radiogroup', { name: text.answerChoices }),
  choices: page.locator('.Choice'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  badge: (letter: string) => page.locator(`.Choice[data-option="${letter}"] .Choice__badge`),
  choiceText: (letter: string) => page.locator(`.Choice[data-option="${letter}"] .Choice__text`),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
});

async function openQuestion(page: Page, appUrl: string, viewport: Viewport = SHELL, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: 'e2e-question', ...sitting }));
  await page.goto(appUrl);
  // Home lists the stored sitting; only Resume reopens it (#90, DEC-29).
  await resumeFromHome(page, 'e2e-question');
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return view(page);
}
const stored = async (page: Page) => (await storedRecord(page, 'e2e-question'))!;
/** What the app has saved for question `number`; ordinary edits are coalesced over 250 ms (ADR 0001 section 5), so poll. */
const saved = (page: Page, number: number) => expect.poll(async () => (await stored(page)).attempt!.questions[number], { timeout: 2_000 });
const css = (locator: Locator, property: string) => locator.evaluate((element, key) => getComputedStyle(element).getPropertyValue(key), property);
const requirement = (id: string) => readRequirement(requirementsDir(), id);
/** One number of a requirement within its tolerance: `pick` chooses a member of a list value. */
function near(id: string, actual: number, what: string, pick?: number) {
  const record = requirement(id);
  const value = (pick === undefined ? record.value : (record.value as number[])[pick]) as number;
  expect(Math.abs(actual - value), `${id}: ${what} is ${actual}, expected ${value} ± ${record.tolerance}`).toBeLessThanOrEqual(record.tolerance!);
}
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const centreX = (box: Box) => box.x + box.width / 2;
const centreY = (box: Box) => box.y + box.height / 2;
const bottom = (box: Box) => box.y + box.height;
const right = (box: Box) => box.x + box.width;
const overlaps = (a: Box, b: Box) => a.x < right(b) && b.x < right(a) && a.y < bottom(b) && b.y < bottom(a);
/** The first text run of a choice: where its text starts. */
const firstRun = (page: Page, letter: string) => page.locator(`.Choice[data-option="${letter}"] [data-apcy-o="0"]`).first();
/** The pointer away from every choice, so no hover state is drawn. */
const rest = (page: Page) => page.mouse.move(5, 300);

test.describe('question view geometry at the 1909×951 shell reference viewport', () => {
  test('column, bar, number box, mark, eliminator and rule', {
    tag: ['@UI-QCOL-01', '@UI-QCOL-02', '@UI-QCOL-03', '@UI-QCOL-04', '@UI-QCOL-05', '@UI-QBAR-01', '@UI-QBAR-02', '@UI-QBAR-03', '@UI-QBAR-04',
      '@UI-QBAR-06', '@UI-QBAR-09', '@UI-SEP-01', '@UI-SEP-02', '@R2', '@DEC-32'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await rest(page);
    const [headerRule, column, bar, number, markIcon, markLabel, eliminator, barRule, stem, first] = await Promise.all(
      [v.headerRule, v.column, v.bar, v.number, v.markIcon, v.markLabel, v.eliminator, v.barRule, v.stem, v.choice('A')].map(measure));

    // UI-QCOL-01, DEC-32: 664 px, centred on the page axis.
    await expectBox(v.column, 'UI-QCOL-01');
    await expectBox(v.bar, 'UI-QCOL-01');
    await checkRequirement('UI-QCOL-01', () => {
      expect(Math.abs(centreX(column) - SHELL.width / 2), 'the column is centred on the page axis').toBeLessThanOrEqual(requirement('UI-QCOL-01').tolerance!);
      expect(Math.abs(column.x - first.x), 'the choices fill the column').toBeLessThanOrEqual(0.5);
    });
    await checkRequirement('DEC-32', async () => {
      expect(await css(v.column, 'width')).toBe('664px');
      // Bar, rule, stem and choices scroll together inside the content band.
      for (const part of [v.bar, v.barRule, v.stem, v.group]) expect(await part.evaluate(element => element.closest('.ExamFrame__content') !== null)).toBe(true);
    });
    // UI-QCOL-02: 56 px from the header rule to the bar.
    await checkRequirement('UI-QCOL-02', () => near('UI-QCOL-02', bar.y - bottom(headerRule), 'the header rule to the question bar'));
    // UI-QCOL-03: bar, rule, stem, choices; the first stem line 19 px under the bar rule.
    await checkRequirement('UI-QCOL-03', () => {
      expect(barRule.y).toBeGreaterThanOrEqual(bottom(bar));
      expect(stem.y).toBeGreaterThan(bottom(barRule));
      expect(first.y).toBeGreaterThan(bottom(stem));
      near('UI-QCOL-03', stem.y - bottom(barRule), 'the bar rule to the first stem line');
    });
    await checkRequirement('UI-QCOL-04', () => near('UI-QCOL-04', first.y - bottom(stem), 'the last stem line to the first choice'));
    await expectStyle(v.stem, 'line-height', 'UI-QCOL-05');
    await checkRequirement('UI-QCOL-05', async () => {
      expect(await css(v.stem, 'font-family')).toMatch(/^"?Noto Serif"?,/);
      expect(await css(v.stem, 'text-align')).toMatch(/^(start|left)$/);
    });

    // UI-QBAR-01 to UI-QBAR-03: the bar and its number box.
    await expectBox(v.bar, 'UI-QBAR-01');
    await expectStyle(v.bar, 'background-color', 'UI-QBAR-02');
    await expectBox(v.number, 'UI-QBAR-03');
    await checkRequirement('UI-QBAR-03', async () => {
      expect([number.x, number.y], 'flush with the bar').toEqual([bar.x, bar.y]);
      await expect(v.number).toHaveText('1');
      expect(await css(v.number, 'background-color')).toBe(rgb('#1c1c1c'));
      expect(await css(v.number, 'color')).toBe(rgb('#ffffff'));
      expect(await css(v.number, 'font-weight')).toBe('700');
      expect(Number.parseFloat(await css(v.number, 'font-size'))).toBe(18);
      expect(await css(v.number, 'border-top-left-radius')).toBe('0px');
    });

    // UI-QBAR-04: the mark icon 17 × 21 px, 16 px after the number box, its 14 px label 10 px after the icon.
    await expectBox(v.markIcon, 'UI-QBAR-04');
    await checkRequirement('UI-QBAR-04', async () => {
      expect(Math.abs(markIcon.x - right(number) - 16), 'icon 16 px after the number box').toBeLessThanOrEqual(2);
      expect(Math.abs(markLabel.x - right(markIcon) - 10), 'label 10 px after the icon').toBeLessThanOrEqual(2);
      expect(Number.parseFloat(await css(v.markLabel, 'font-size'))).toBe(14);
      expect(await css(v.markLabel, 'font-weight')).toBe('400');
      await expect(v.mark).toHaveText(text.markForReview);
      await expect(v.mark).toHaveAttribute('aria-pressed', 'false');
      expect(bottom(markIcon) <= bottom(bar) && markIcon.y >= bar.y, 'inside the bar').toBe(true);
    });

    // UI-QBAR-06: the toggle 28 × 26 px, 9 px in from the right end, off: thin dark-grey border, white inside.
    await expectBox(v.eliminator, 'UI-QBAR-06');
    await checkRequirement('UI-QBAR-06', async () => {
      expect(Math.abs(right(bar) - right(eliminator) - 9), '9 px from the bar end').toBeLessThanOrEqual(requirement('UI-QBAR-06').tolerance!);
      expect(Math.abs(centreY(eliminator) - centreY(bar))).toBeLessThanOrEqual(0.5);
      expect(await css(v.eliminator, 'background-color')).toBe(rgb('#ffffff'));
      expect(await css(v.eliminator, 'border-top-color')).toBe(rgb('#464646'));
      expect(await css(v.eliminator, 'border-top-width')).toBe('1px');
      await expect(v.eliminator).toHaveAttribute('aria-pressed', 'false');
      await expect(v.eliminator).toHaveAccessibleName(text.optionEliminator);
    });

    // UI-QBAR-09, UI-SEP-01, UI-SEP-02, R2: our rule along the bottom of the bar, the bar's width, 7 whole periods.
    await checkRequirement('UI-QBAR-09', () => near('UI-QBAR-09', barRule.y - bottom(bar), 'the bar to its rule'));
    await expectBox(v.barRule, 'UI-SEP-01', { property: 'height' });
    await checkRequirement('UI-SEP-02', async () => {
      expect([barRule.x, barRule.width]).toEqual([bar.x, bar.width]);
      const fills = await v.barRule.locator('rect').evaluateAll(rects => rects.map(rect => getComputedStyle(rect).fill));
      expect(fills).toHaveLength(SEPARATOR.periods.bar * SEPARATOR.colours.length);
      fills.forEach((fill, index) => expect(fill).toBe(rgb(SEPARATOR.colours[index % SEPARATOR.colours.length])));
    });
    await checkRequirement('R2', () => expect(v.barRule).toHaveAttribute('aria-hidden', 'true'));
    await shot('geometry-question-1', 'viewport');
  });

  test('choice boxes, gaps, borders, corners, badges and text offsets', {
    tag: ['@UI-CHOICE-01', '@UI-CHOICE-02', '@UI-CHOICE-03', '@UI-CHOICE-04', '@UI-CHOICE-05', '@UI-TYPE-02', '@UI-TYPE-05', '@DEC-05', '@DEC-34'],
  }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await rest(page);
    const boxes = await Promise.all(LETTERS.map(letter => measure(v.choice(letter))));
    for (const letter of LETTERS) {
      await expectBox(v.choice(letter), 'UI-CHOICE-01');
      await expectStyle(v.choice(letter), 'border-top-color', 'UI-CHOICE-02');
      await expectStyle(v.choice(letter), 'border-bottom-color', 'UI-CHOICE-02');
      await expectStyle(v.choice(letter), 'border-top-left-radius', 'UI-CHOICE-03');
      await expectStyle(v.choice(letter), 'border-bottom-right-radius', 'UI-CHOICE-03');
      await expectBox(v.badge(letter), 'UI-CHOICE-05');
      await expectBox(v.badge(letter), 'UI-CHOICE-05', { property: 'height' });
    }
    await checkRequirement('UI-CHOICE-01', async () => {
      for (const letter of LETTERS) {
        expect(await css(v.choice(letter), 'border-top-width')).toBe('1px');
        expect(await css(v.choice(letter), 'background-color')).toBe(rgb('#ffffff'));
        expect(await css(v.choice(letter), 'box-sizing')).toBe('border-box');
      }
      await expect(v.choices).toHaveCount(4);
    });
    await checkRequirement('UI-CHOICE-04', () => {
      for (let index = 1; index < boxes.length; index += 1) near('UI-CHOICE-04', boxes[index].y - bottom(boxes[index - 1]), `the gap above ${LETTERS[index]}`);
    });
    await checkRequirement('UI-CHOICE-05', async () => {
      for (const [index, letter] of LETTERS.entries()) {
        const [box, badge, run] = [boxes[index], await measure(v.badge(letter)), await measure(firstRun(page, letter))];
        expect(Math.abs(badge.x - box.x - 13), `${letter}: badge 13 px from the left edge`).toBeLessThanOrEqual(requirement('UI-CHOICE-05').tolerance!);
        expect(Math.abs(centreY(badge) - centreY(box)), `${letter}: badge centred`).toBeLessThanOrEqual(0.5);
        expect(Math.abs(run.x - box.x - 58), `${letter}: text 58 px from the left edge`).toBeLessThanOrEqual(requirement('UI-CHOICE-05').tolerance!);
        await expect(v.badge(letter)).toHaveText(letter);
        expect(await css(v.badge(letter), 'border-top-width')).toBe('2px');
        expect(await css(v.badge(letter), 'border-top-color')).toBe(rgb('#1c1c1c'));
        expect(await css(v.badge(letter), 'background-color')).toBe(rgb('#ffffff'));
        expect(await css(v.badge(letter), 'border-top-left-radius')).toBe('50%');
        expect(Number.parseFloat(await css(v.badge(letter), 'font-size'))).toBe(13);
        expect(await css(v.badge(letter), 'font-weight')).toBe('500');
      }
    });
    await checkRequirement('UI-TYPE-02', async () => expect(await css(v.choiceText('A').locator('.Blocks'), 'font-family')).toMatch(/^"?Noto Serif"?,/));
    await checkRequirement('DEC-05', async () => expect(await page.evaluate(() => document.fonts.check('400 16px "Noto Serif"'))).toBe(true));
    for (const letter of LETTERS) await expectStyle(v.choiceText(letter).locator('.Blocks'), 'color', 'UI-TYPE-05');
  });
});

test('the selected state: 2 px #006abd inside border and filled badge, sizes and text positions fixed', { tag: ['@UI-CHOICE-06', '@DEC-34', '@UI-CHOICE-01', '@UI-CHOICE-05'] }, async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await rest(page);
  const before = await Promise.all(['B', 'C'].flatMap(letter => [v.choice(letter), v.badge(letter), firstRun(page, letter)]).map(measure));
  const idle = { border: await css(v.choice('C'), 'border-top-width'), badge: await css(v.badge('C'), 'background-color'), letter: await css(v.badge('C'), 'color') };
  await v.choice('C').click();
  await rest(page);
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  await expectStyle(v.choice('C'), 'border-top-width', 'UI-CHOICE-06');
  await expectStyle(v.choice('C'), 'border-left-width', 'UI-CHOICE-06');
  await checkRequirement('DEC-34', async () => {
    for (const side of ['top', 'right', 'bottom', 'left']) {
      expect(await css(v.choice('C'), `border-${side}-width`)).toBe('2px');
      expect(await css(v.choice('C'), `border-${side}-color`)).toBe(rgb('#006abd'));
    }
    expect(await css(v.badge('C'), 'background-color')).toBe(rgb('#006abd'));
    expect(await css(v.badge('C'), 'border-top-color')).toBe(rgb('#006abd'));
    expect(await css(v.badge('C'), 'color')).toBe(rgb('#ffffff'));
    expect(await css(v.choice('C'), 'background-color'), 'white at rest').toBe(rgb('#ffffff'));
    // Nothing moves: box, badge and text keep their places when selected (and B, now idle, keeps its own).
    const after = await Promise.all(['B', 'C'].flatMap(letter => [v.choice(letter), v.badge(letter), firstRun(page, letter)]).map(measure));
    after.forEach((box, index) => {
      for (const key of ['x', 'y', 'width', 'height'] as const) expect(Math.abs(box[key] - before[index][key]), `box ${index} ${key}`).toBeLessThanOrEqual(0.5);
    });
  });
  // The selected state differs from the default by more than colour: a heavier border and a filled badge.
  await checkRequirement('UI-CHOICE-06', async () => {
    expect(idle.border).toBe('1px');
    expect(await css(v.choice('C'), 'border-top-width')).not.toBe(idle.border);
    expect(Number.parseFloat(await css(v.choice('C'), 'border-top-width'))).toBeGreaterThan(Number.parseFloat(idle.border));
    expect(idle.badge).toBe(rgb('#ffffff'));
    expect(await css(v.badge('C'), 'background-color')).not.toBe(idle.badge);
    expect(await css(v.badge('C'), 'color')).not.toBe(idle.letter);
  });
});

test('hover and pressed fills of a choice, with border and badge kept', { tag: ['@UI-CHOICE-07', '@DEC-34'] }, async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await v.choice('B').hover();
  await expectStyle(v.choice('B'), 'background-color', 'UI-CHOICE-07');
  await checkRequirement('DEC-34', async () => {
    expect(await css(v.choice('B'), 'border-top-color')).toBe(rgb('#464646'));
    expect(await css(v.badge('B'), 'background-color')).toBe(rgb('#ffffff'));
    await page.mouse.down();
    expect(await css(v.choice('B'), 'background-color'), 'pressed').toBe(rgb('#eeeeee'));
    await page.mouse.up();
    // Hover over the selected choice keeps the selected border and badge.
    await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
    expect(await css(v.choice('B'), 'background-color')).toBe(rgb('#f5f5f5'));
    expect(await css(v.choice('B'), 'border-top-color')).toBe(rgb('#006abd'));
    expect(await css(v.badge('B'), 'background-color')).toBe(rgb('#006abd'));
  });
});

test('selecting B then C leaves only C; it survives Next then Back and a reload; choosing C again clears it', { tag: ['@DEC-33', '@UI-CHOICE-08', '@UI-QBAR-08', '@UI-FOOT-08'] }, async ({ page, appUrl, shot }) => {
  const v = await openQuestion(page, appUrl);
  const checked = () => v.choices.evaluateAll(all => all.filter(choice => choice.getAttribute('aria-checked') === 'true').map(choice => choice.getAttribute('data-option')));
  await checkRequirement('DEC-33', async () => {
    await v.choice('B').click();
    expect(await checked()).toEqual(['B']);
    await v.choice('C').click();
    expect(await checked()).toEqual(['C']);
    await expect(page.getByRole('radio', { checked: true })).toHaveCount(1);
  });
  await checkRequirement('UI-QBAR-08', async () => {
    await saved(page, 1).toMatchObject({ selected: 'C' });
  });
  await checkRequirement('UI-FOOT-08', async () => {
    await v.next.click();
    await expect(v.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    await expect(v.number).toHaveText('2');
    expect(await checked(), 'question 2 is blank').toEqual([]);
    await v.back.click();
    await expect(v.number).toHaveText('1');
    expect(await checked()).toEqual(['C']);
  });
  await page.reload();
  await resumeFromHome(page, 'e2e-question');
  await expect(v.pane).toBeVisible();
  await checkRequirement('UI-QBAR-08', async () => expect(await checked(), 'restored after a reload').toEqual(['C']));
  await shot('selected-after-reload', 'viewport');
  // DEC-33: repeating the selected choice clears it, and the blank is saved too.
  await checkRequirement('UI-CHOICE-08', async () => {
    await v.choice('C').click();
    expect(await checked()).toEqual([]);
    await saved(page, 1).toMatchObject({ selected: null });
    await page.reload();
    await resumeFromHome(page, 'e2e-question');
    await expect(v.pane).toBeVisible();
    expect(await checked()).toEqual([]);
  });
});

test('the choices are one radio group: arrow keys move, Space selects, one Tab stop', { tag: ['@DEC-33', '@DEC-10', '@UI-FOCUS-01', '@UI-CHOICE-01'] }, async ({ page, appUrl, shot }) => {
  const v = await openQuestion(page, appUrl);
  const radio = (letter: string) => page.getByRole('radio', { name: new RegExp(`^${letter} Placeholder option ${letter} for question 1\\.$`) });
  await checkRequirement('UI-CHOICE-01', async () => {
    await expect(v.group).toBeVisible();
    await expect(v.group.getByRole('radio')).toHaveCount(4);
    for (const letter of LETTERS) await expect(radio(letter)).toHaveAttribute('aria-checked', 'false');
    await expect(v.group).toMatchAriaSnapshot(`
      - radiogroup "${text.answerChoices}":
        - radio "A Placeholder option A for question 1." [checked=false]
        - radio "B Placeholder option B for question 1." [checked=false]
        - radio "C Placeholder option C for question 1." [checked=false]
        - radio "D Placeholder option D for question 1." [checked=false]
    `);
  });
  await checkRequirement('DEC-33', async () => {
    // Tab from the eliminator enters the group on A (nothing selected yet).
    await v.eliminator.focus();
    await page.keyboard.press('Tab');
    await expect(radio('A')).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(radio('B')).toBeFocused();
    await page.keyboard.press('ArrowRight');
    await expect(radio('C')).toBeFocused();
    await expect(page.getByRole('radio', { checked: true }), 'moving never chooses').toHaveCount(0);
    await page.keyboard.press('Space');
    await expect(radio('C')).toHaveAttribute('aria-checked', 'true');
    await page.keyboard.press('ArrowDown');
    await expect(radio('D')).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(radio('A'), 'wraps at the end').toBeFocused();
    await page.keyboard.press('ArrowUp');
    await expect(radio('D'), 'wraps at the start').toBeFocused();
    await page.keyboard.press('Home');
    await expect(radio('A')).toBeFocused();
    await page.keyboard.press('End');
    await expect(radio('D')).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(radio('D')).toHaveAttribute('aria-checked', 'true');
    await expect(radio('C')).toHaveAttribute('aria-checked', 'false');
    await saved(page, 1).toMatchObject({ selected: 'D' });
    await expect(v.group).toMatchAriaSnapshot(`
      - radiogroup "${text.answerChoices}":
        - radio /^A / [checked=false]
        - radio /^B / [checked=false]
        - radio /^C / [checked=false]
        - radio /^D / [checked=true]
    `);
    // One Tab stop: Tab leaves the group for the footer, Shift+Tab comes back to the selected choice.
    await page.keyboard.press('ArrowUp');
    await expect(radio('C')).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(v.position).toBeFocused();
    await page.keyboard.press('Shift+Tab');
    await expect(radio('D'), 'the group is re-entered on the selected choice').toBeFocused();
    expect(await v.choices.evaluateAll(all => all.map(choice => choice.getAttribute('tabindex')))).toEqual(['-1', '-1', '-1', '0']);
    // Space on the selected choice clears it (DEC-33).
    await page.keyboard.press('Space');
    await expect(page.getByRole('radio', { checked: true })).toHaveCount(0);
  });
  // DEC-10, DEC-34: the ring around the whole focused box on keyboard focus.
  await checkRequirement('DEC-10', async () => {
    const focused = v.choice('D');
    expect(await focused.evaluate(element => element.matches(':focus-visible'))).toBe(true);
    expect(await css(focused, 'outline-style')).toBe('solid');
    expect(await css(focused, 'outline-width')).toBe('3px');
    expect(await css(focused, 'outline-offset')).toBe('0px');
  });
  await expectStyle(v.choice('D'), 'outline-color', 'UI-FOCUS-01');
  await shot('keyboard-focused-d', 'viewport');
  // A pointer press chooses without drawing the ring (DEC-10).
  await v.choice('B').click();
  await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
  await checkRequirement('DEC-10', async () => {
    expect(await v.choice('B').evaluate(element => element === document.activeElement && !element.matches(':focus-visible'))).toBe(true);
    expect(await css(v.choice('B'), 'outline-style')).toBe('none');
  });
});

test('Mark for Review toggles through the engine, shows the marked state and survives a reload', { tag: ['@UI-QBAR-04', '@UI-QBAR-05', '@UI-QBAR-10'] }, async ({ page, appUrl, shot }) => {
  const v = await openQuestion(page, appUrl);
  await v.mark.click();
  await rest(page);
  await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
  await expectStyle(v.markIcon, 'color', 'UI-QBAR-05');
  await checkRequirement('UI-QBAR-04', async () => {
    expect(await css(v.markLabel, 'font-weight')).toBe('700');
    await saved(page, 1).toMatchObject({ marked: true });
    await expectBox(v.markIcon, 'UI-QBAR-04');
  });
  await shot('marked', v.bar);
  await page.reload();
  await resumeFromHome(page, 'e2e-question');
  await expect(v.pane).toBeVisible();
  await checkRequirement('UI-QBAR-10', async () => {
    await expect(v.mark).toHaveAttribute('aria-pressed', 'true');
    await v.mark.click();
    await expect(v.mark).toHaveAttribute('aria-pressed', 'false');
    await saved(page, 1).toMatchObject({ marked: false });
  });
});

test('a long stem and long options wrap without overlapping the badge, the bar or each other', { tag: ['@DEC-32', '@UI-CHOICE-01', '@UI-CHOICE-05', '@UI-QCOL-03', '@UI-QCOL-06'] }, async ({ page, appUrl, shot }) => {
  const v = await openQuestion(page, appUrl, SHELL, { index: LONG });
  await rest(page);
  await expect(v.number).toHaveText('35');
  await expectNoHorizontalOverflow(page);
  const [bar, barRule, stem] = await Promise.all([v.bar, v.barRule, v.stem].map(measure));
  await checkRequirement('DEC-32', async () => {
    expect(stem.height, 'the stem wraps over several lines').toBeGreaterThan(22 * 3);
    expect(stem.y).toBeGreaterThanOrEqual(bottom(barRule));
    expect(overlaps(stem, bar)).toBe(false);
    const boxes: Box[] = [];
    for (const letter of LETTERS) {
      const [box, badge, body] = [await measure(v.choice(letter)), await measure(v.badge(letter)), await measure(v.choiceText(letter))];
      expect(box.height, `${letter} grows from 49 px`).toBeGreaterThan(49 + 22);
      expect(box.width, `${letter} keeps the column width`).toBeCloseTo(664, 0);
      expect(body.x, `${letter}: text clear of the badge`).toBeGreaterThanOrEqual(right(badge));
      expect(overlaps(body, badge)).toBe(false);
      expect(right(body), `${letter}: text inside the box`).toBeLessThanOrEqual(right(box));
      expect(body.y >= box.y && bottom(body) <= bottom(box)).toBe(true);
      expect(Math.abs(centreY(badge) - centreY(box)), `${letter}: badge centred on the grown box`).toBeLessThanOrEqual(0.5);
      expect(Math.abs((await measure(firstRun(page, letter))).x - box.x - 58), `${letter}: text 58 px in`).toBeLessThanOrEqual(1);
      expect(overlaps(box, bar) || overlaps(box, stem)).toBe(false);
      expect(await v.choiceText(letter).evaluate(element => element.scrollWidth <= element.clientWidth), `${letter}: no clipped text`).toBe(true);
      boxes.push(box);
    }
    for (let index = 1; index < boxes.length; index += 1) near('UI-CHOICE-04', boxes[index].y - bottom(boxes[index - 1]), `the gap above ${LETTERS[index]}`);
  });
  // DEC-32, UI-QCOL-06: the bar scrolls away with the content; the frame bands stay.
  await checkRequirement('UI-QCOL-06', async () => {
    await v.content.evaluate(element => { element.scrollTop = element.scrollHeight; });
    await expect(v.choice('D')).toBeInViewport();
    expect((await measure(v.bar)).y).toBeLessThan(bar.y);
  });
  // DEC-40: the next question opens at the top of the band.
  await v.next.click();
  await expect(v.number).toHaveText('36');
  expect(await v.content.evaluate(element => element.scrollTop)).toBe(0);
});

test('dragging highlights text and the next click chooses even inside that selection', async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await v.choice('C').click();
  const box = await measure(v.choiceText('B'));
  const y = box.y + 10;
  await page.mouse.move(box.x + 2, y);
  await page.mouse.down();
  await page.mouse.move(box.x + 55, y, { steps: 10 });
  await page.mouse.up();
  expect(await page.evaluate(() => window.getSelection()?.toString().trim())).toBeTruthy();
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  await page.mouse.click(box.x + 20, y);
  await saved(page, 1).toMatchObject({ selected: 'B' });
});

test('a double or triple click that selects words in a choice leaves the answer as it was, after a reload too', async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await v.choice('C').click();
  await saved(page, 1).toMatchObject({ selected: 'C' });
  const selected = () => page.evaluate(() => !document.getSelection()!.isCollapsed);
  // The first click of a double click chooses B at once; the second selects a word, and C comes back.
  await firstRun(page, 'B').dblclick();
  expect(await selected(), 'the double click selects a word').toBe(true);
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  await expect(v.choice('B')).toHaveAttribute('aria-checked', 'false');
  // So does a triple click, whose second click already selects.
  await firstRun(page, 'B').click({ clickCount: 3 });
  expect(await selected(), 'the triple click selects the line').toBe(true);
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  await expect(v.choice('B')).toHaveAttribute('aria-checked', 'false');
  // What was saved is C, and C is what a reload reopens.
  await page.reload();
  await resumeFromHome(page, 'e2e-question');
  await expect(v.pane).toBeVisible();
  expect((await stored(page)).attempt!.questions[1], 'saved').toMatchObject({ selected: 'C' });
  await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
  // A single click still chooses at once, and so does the keyboard.
  await firstRun(page, 'B').click();
  await expect(v.choice('B'), 'no wait for a second click').toHaveAttribute('aria-checked', 'true', { timeout: 250 });
  await saved(page, 1).toMatchObject({ selected: 'B' });
  await v.choice('D').focus();
  await page.keyboard.press('Space');
  await expect(v.choice('D')).toHaveAttribute('aria-checked', 'true', { timeout: 250 });
  await saved(page, 1).toMatchObject({ selected: 'D' });
});

test('a double click that selects words in the selected choice does not clear it', async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await v.choice('B').click();
  await saved(page, 1).toMatchObject({ selected: 'B' });
  // Its first click would clear B (DEC-33); the second selects a word and B comes back.
  await firstRun(page, 'B').dblclick();
  await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
  await page.reload();
  await resumeFromHome(page, 'e2e-question');
  await expect(v.pane).toBeVisible();
  expect((await stored(page)).attempt!.questions[1], 'saved').toMatchObject({ selected: 'B' });
  await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
});

test('a focusable table inside an option can scroll without moving radio focus', async ({ page, appUrl }) => {
  const v = await openQuestion(page, appUrl);
  await v.choiceText('B').evaluate(container => {
    const region = document.createElement('div');
    region.tabIndex = 0;
    region.style.cssText = 'width:150px; overflow:auto';
    const table = document.createElement('table');
    table.style.width = '800px';
    table.insertRow().insertCell().textContent = 'Wide table';
    region.append(table);
    container.append(region);
    region.focus();
  });
  const region = v.choiceText('B').locator('[tabindex="0"]');
  await page.keyboard.press('ArrowRight');
  await expect(region).toBeFocused();
  await expect.poll(() => region.evaluate(element => element.scrollLeft)).toBeGreaterThan(0);
});

for (const viewport of REQUIRED_VIEWPORTS) {
  test(`screenshots of the default, hover, focused and selected states at ${name(viewport)}`, { tag: ['@UI-QCOL-01', '@DEC-34'] }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl, viewport);
    await rest(page);
    await checkRequirement('UI-QCOL-01', async () => {
      const column = await measure(v.column);
      expect(column.width).toBeCloseTo(664, 0);
      expect(Math.abs(centreX(column) - viewport.width / 2)).toBeLessThanOrEqual(1);
    });
    await shot(`default-${name(viewport)}`, 'viewport');
    await v.choice('B').hover();
    await shot(`hover-b-${name(viewport)}`, 'viewport');
    await rest(page);
    await v.eliminator.focus();
    await page.keyboard.press('Tab');
    await page.keyboard.press('ArrowDown');
    await expect(v.choice('B')).toBeFocused();
    await shot(`focused-b-${name(viewport)}`, 'viewport');
    await page.keyboard.press('Space');
    await expect(v.choice('B')).toHaveAttribute('aria-checked', 'true');
    await page.evaluate(() => (document.activeElement as HTMLElement | null)?.blur());
    await shot(`selected-b-${name(viewport)}`, 'viewport');
  });

  test(`long-content screenshots at ${name(viewport)}`, async ({ page, appUrl, shot }) => {
    const long = await openQuestion(page, appUrl, viewport, { index: LONG });
    await rest(page);
    await expect(long.number).toHaveText('35');
    await expect(long.number).toBeInViewport();
    await shot(`long-content-${name(viewport)}`, 'viewport');
    await long.content.evaluate(element => { element.scrollTop = element.scrollHeight; });
    await expect(long.choice('D')).toBeInViewport();
    await shot(`long-content-end-${name(viewport)}`, 'viewport');
  });
}

test('a question with an inline stimulus stacks it above the stem', { tag: ['@UI-QCOL-03'] }, async ({ page, appUrl, shot }) => {
  const index = PACK.section1.questions.findIndex(question => question.layout === 'single' && question.stimulus && 'blocks' in question.stimulus);
  const v = await openQuestion(page, appUrl, SHELL, { index });
  const stimulus = page.locator('.QuestionPane__stimulus');
  await checkRequirement('UI-QCOL-03', async () => {
    const [barRule, block, stem] = await Promise.all([v.barRule, stimulus, v.stem].map(measure));
    near('UI-QCOL-03', block.y - bottom(barRule), 'the bar rule to the stacked stimulus');
    expect(stem.y).toBeGreaterThan(bottom(block));
    await expect(page.getByRole('region', { name: t('questionLabel', { number: index + 1 }) })).toBeVisible();
  });
  await shot('inline-stimulus', 'viewport');
});
