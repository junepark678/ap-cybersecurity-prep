import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure, type Box } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { LAYOUT_VIEWPORTS } from './viewports.ts';
import type { Command } from '../src/engine/index.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The question navigator and the Section I review page of #80 in the built app, over HTTP in both browsers. Measured
 * and decided values come from specs/ui through the requirement helpers, so each assertion carries its id. Geometry
 * is asserted at the 1909×951 shell reference viewport at device scale 1.
 */
const SHELL = { width: 1909, height: 951 } as const;
const TOTAL = questionPackage().section1.questions.length;
test.use({ deviceScaleFactor: 1 });

/** The scripted state: some answered, some marked, question 5 both, question 14 open. */
const ANSWERED = [1, 2, 5, 12, 37, 59];
const MARKED = [5, 8, 20, 60];
const CURRENT = 14;
const SCRIPT: Command[] = [
  ...ANSWERED.map((question, i) => ({ type: 'selectOption', question, option: (['A', 'B', 'C', 'D'] as const)[i % 4] }) as const),
  ...MARKED.map(question => ({ type: 'setMarked', question, marked: true }) as const),
];
const STRICT = { timing: 'standard', allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' } as const;

type Viewport = { width: number; height: number };
const ui = (page: Page) => ({
  pill: page.locator('.ExamFrame__foot .Pill--question'),
  footerRule: page.locator('.ExamFrame__footer > .Separator'),
  headerRule: page.locator('.ExamFrame__header > .Separator'),
  content: page.locator('.ExamFrame__content'),
  popover: page.locator('.Navigator__popover'),
  dialog: page.getByRole('dialog', { name: 'Section I Questions' }),
  title: page.locator('.Navigator__title'),
  close: page.locator('.Navigator__close .IconButton'),
  legend: page.locator('.Navigator__legend'),
  grid: page.locator('.Navigator .QuestionGrid'),
  // The box that scrolls the grid (with any included parts' grids, #341).
  scroll: page.locator('.Navigator__grids'),
  cells: page.locator('.Navigator .QuestionCell'),
  cell: (n: number) => page.locator(`.Navigator .QuestionCell[data-index="${n - 1}"]`),
  review: page.locator('.Navigator__foot .Pill'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
  page: page.locator('.ReviewPage'),
  card: page.locator('.ReviewCard'),
  reviewCell: (n: number) => page.locator(`.ReviewCard .QuestionCell[data-index="${n - 1}"]`),
});

async function openSitting(page: Page, appUrl: string, sitting: SittingOptions = {}, viewport: Viewport = SHELL) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord(sitting));
  await page.goto(appUrl);
  await resumeFromHome(page, sitting.id);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return ui(page);
}
async function openNavigator(page: Page) {
  const u = ui(page);
  await u.pill.click();
  await expect(u.dialog).toBeVisible();
  // Park the pointer away from every cell so no hover state colours what is measured.
  await page.mouse.move(2, 300);
  return u;
}

const css = (locator: Locator, property: string) => locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
const centreX = (box: Box) => box.x + box.width / 2;
const centreY = (box: Box) => box.y + box.height / 2;
const requirement = (id: string) => readRequirement(requirementsDir(), id);
function near(id: string, actual: number, what: string, expected?: number, pick?: number) {
  const record = requirement(id);
  const value = expected ?? (pick === undefined ? record.value : (record.value as number[])[pick]) as number;
  expect(Math.abs(actual - value), `${id}: ${what} is ${actual}, expected ${value} ± ${record.tolerance}`).toBeLessThanOrEqual(record.tolerance!);
}
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;

test('the grid shows 60 cells in six rows of ten for fx-full', { tag: ['@UI-NAV-07', '@DEC-43', '@UI-FOOT-03'] }, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl);
  await checkRequirement('UI-FOOT-03', async () => {
    await expect(u.pill).toHaveAttribute('aria-expanded', 'false');
    await expect(u.pill.locator('.Icon--chevron-up')).toHaveCount(1);
  });
  await openNavigator(page);
  await checkRequirement('UI-FOOT-03', async () => {
    await expect(u.pill).toHaveAttribute('aria-expanded', 'true');
    await expect(u.pill.locator('.Icon--chevron-down')).toHaveCount(1);
  });
  await checkRequirement('DEC-43', async () => {
    await expect(u.cells).toHaveCount(TOTAL);
    expect(TOTAL).toBe(60);
    const rows = page.locator('.Navigator .QuestionGrid [role="row"]');
    await expect(rows).toHaveCount(6);
    for (let r = 0; r < 6; r += 1) {
      await expect(rows.nth(r).locator('.QuestionCell')).toHaveCount(10);
      expect(await rows.nth(r).locator('.QuestionCell__number').allInnerTexts()).toEqual(Array.from({ length: 10 }, (_, c) => String(r * 10 + c + 1)));
    }
    // No set grouping: nothing but cells in the rows.
    await expect(page.locator('.Navigator .QuestionGrid [role="row"] > :not([role="gridcell"])')).toHaveCount(0);
  });
  await checkRequirement('UI-NAV-07', async () => {
    const boxes = await u.cells.evaluateAll(cells => cells.map(cell => cell.getBoundingClientRect().toJSON() as DOMRect));
    for (let i = 0; i < boxes.length; i += 1) {
      const [row, column] = [Math.floor(i / 10), i % 10];
      // Left aligned in rows of ten, 45 px apart across and 53 px down (UI-NAV-07, DEC-43).
      near('UI-NAV-07', boxes[i].x - boxes[row * 10].x, `cell ${i + 1} across`, column * 45);
      near('UI-NAV-07', boxes[i].y - boxes[column].y, `cell ${i + 1} down`, row * 53);
    }
  });
  await shot('navigator-60-cells', u.popover);
});

test('a scripted state shows unanswered, answered, marked, answered and marked, and current cells', {
  tag: ['@UI-NAV-07', '@UI-NAV-08', '@UI-NAV-09', '@DEC-42', '@DEC-37'],
}, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await expect(u.pill).toHaveText(`Question ${CURRENT} of ${TOTAL}`);
  await openNavigator(page);

  const blank = u.cell(3), answered = u.cell(1), marked = u.cell(8), both = u.cell(5), current = u.cell(CURRENT);
  await checkRequirement('DEC-42', async () => {
    // Every cell's class follows the engine: answered exactly for the scripted answers, marked for the scripted marks.
    for (let n = 1; n <= TOTAL; n += 1) {
      const cell = u.cell(n);
      expect(await cell.evaluate(element => element.classList.contains('QuestionCell--answered')), `cell ${n} answered`).toBe(ANSWERED.includes(n));
      await expect(cell.locator('.QuestionCell__mark'), `cell ${n} marked`).toHaveCount(MARKED.includes(n) ? 1 : 0);
      expect(await cell.getAttribute('aria-current'), `cell ${n} current`).toBe(n === CURRENT ? 'location' : null);
    }
    // Blank: white, 1 px dashed dark border, bold blue number.
    expect(await css(blank, 'border-top-style')).toBe('dashed');
    expect(await css(blank, 'border-top-width')).toBe('1px');
    expect(await css(blank, 'border-top-color')).toBe(rgb('#1c1c1c'));
    expect(await css(blank, 'background-color')).toBe(rgb('#ffffff'));
    expect(await css(blank, 'color')).toBe(rgb('#006abd'));
    expect(await css(blank, 'font-weight')).toBe('700');
    // Answered: solid #006abd fill and border, white number; both answered cells alike.
    for (const cell of [answered, both]) {
      expect(await css(cell, 'border-top-style')).toBe('solid');
      expect(await css(cell, 'border-top-color')).toBe(rgb('#006abd'));
      expect(await css(cell, 'color')).toBe(rgb('#ffffff'));
    }
    // Marked: our 8 × 8 triangle in #bf2b3f with a white outline, inside the lower-left corner, on a blank or an answered cell.
    for (const cell of [marked, both]) {
      const [box, mark] = [await measure(cell), await measure(cell.locator('.QuestionCell__mark'))];
      expect([mark.width, mark.height]).toEqual([8, 8]);
      expect(mark.x, 'inside the left border').toBe(box.x + 1);
      expect(mark.y + mark.height, 'inside the lower border').toBe(box.y + box.height - 1);
      expect(await css(cell.locator('.QuestionCell__mark'), 'color')).toBe(rgb('#bf2b3f'));
      expect(await cell.locator('.QuestionCell__mark').getAttribute('stroke')).toBe('#ffffff');
    }
    // Current: our marker above the cell and the number underlined; no other cell has either.
    const [cell, marker] = [await measure(current), await measure(page.locator('.Navigator .QuestionGrid__here'))];
    await expect(page.locator('.Navigator .QuestionGrid__here')).toHaveCount(1);
    expect(marker.y + marker.height, 'the marker sits above the cell').toBeLessThanOrEqual(cell.y);
    expect(Math.abs(centreX(marker) - centreX(cell)), 'centred over the cell').toBeLessThanOrEqual(0.5);
    expect(Math.abs(marker.height - 17), 'about 17 px tall (UI-NAV-07)').toBeLessThanOrEqual(1);
    expect(await css(current.locator('.QuestionCell__number'), 'text-decoration-line')).toBe('underline');
    for (const other of [blank, answered, marked, both]) expect(await css(other.locator('.QuestionCell__number'), 'text-decoration-line')).toBe('none');
    // Every active state is announced with the number.
    await expect(both).toHaveAccessibleName(`Question 5, ${text.cellAnswered}, ${text.cellMarked}`);
    await expect(current).toHaveAccessibleName(`Question ${CURRENT}, ${text.cellUnanswered}, ${text.cellCurrent}`);
    await expect(marked).toHaveAccessibleName(`Question 8, ${text.cellUnanswered}, ${text.cellMarked}`);
  });
  await checkRequirement('DEC-37', async () => {
    // A mark shows whatever the answer: on a blank question (8, 20) and on an answered one (5), and
    // question 60, marked but unanswered, keeps its dashed border.
    for (const n of MARKED) await expect(u.cell(n).locator('.QuestionCell__mark')).toHaveCount(1);
    expect(await css(u.cell(60), 'border-top-style')).toBe('dashed');
  });
  await expectBox(both.locator('.QuestionCell__mark'), 'UI-NAV-08');
  await expectStyle(answered, 'background-color', 'UI-NAV-09');
  await expectStyle(both, 'background-color', 'UI-NAV-09');
  await checkRequirement('UI-NAV-07', async () => {
    await expectBox(blank, 'UI-NAV-07');
    await expectBox(both, 'UI-NAV-07');
    expect(await css(blank.locator('.QuestionCell__number'), 'font-size')).toBe('20px');
  });
  await shot('navigator-scripted-state', 'viewport');
  await shot('navigator-scripted-state-popover', u.popover);
});

test('answered, marked and current cells stay distinguishable without colour', { tag: ['@DEC-42', '@UI-NAV-07'] }, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl, { commands: [...SCRIPT, { type: 'selectOption', question: CURRENT, option: 'A' }, { type: 'setMarked', question: CURRENT, marked: true }], index: CURRENT - 1 });
  await openNavigator(page);
  /** Every non-colour cue a cell shows: border style, the triangle's presence, the marker and the underline. */
  const cues = (n: number) => u.cell(n).evaluate(cell => {
    const mark = cell.querySelector('.QuestionCell__mark');
    const slot = cell.parentElement!;
    return {
      border: getComputedStyle(cell).borderTopStyle,
      triangle: mark ? getComputedStyle(mark).display !== 'none' && mark.getBoundingClientRect().width > 0 : false,
      marker: !!slot.querySelector('.QuestionGrid__here'),
      underline: getComputedStyle(cell.querySelector('.QuestionCell__number')!).textDecorationLine,
    };
  });
  await checkRequirement('DEC-42', async () => {
    const seen = {
      blank: await cues(3), answered: await cues(1), marked: await cues(8), answeredMarked: await cues(5), current: await cues(CURRENT),
    };
    expect(seen.blank).toEqual({ border: 'dashed', triangle: false, marker: false, underline: 'none' });
    expect(seen.answered).toEqual({ border: 'solid', triangle: false, marker: false, underline: 'none' });
    expect(seen.marked).toEqual({ border: 'dashed', triangle: true, marker: false, underline: 'none' });
    expect(seen.answeredMarked).toEqual({ border: 'solid', triangle: true, marker: false, underline: 'none' });
    // All four states at once on the open question.
    expect(seen.current).toEqual({ border: 'solid', triangle: true, marker: true, underline: 'underline' });
    const keys = Object.values(seen).map(cue => JSON.stringify(cue));
    expect(new Set(keys).size, 'each combination has its own non-colour cues').toBe(keys.length);
  });
  // A greyscale rendering keeps the cues: the screenshot is taken with colour removed.
  await u.popover.evaluate(element => { element.style.filter = 'grayscale(1)'; });
  await shot('navigator-greyscale', u.popover);
});

test('popover, cells, gaps and legend conform to the spec at 1909×951', {
  tag: ['@UI-NAV-01', '@UI-NAV-02', '@UI-NAV-03', '@UI-NAV-04', '@UI-NAV-05', '@UI-NAV-06', '@UI-NAV-07', '@UI-NAV-10', '@UI-NAV-12', '@UI-NAV-13', '@DEC-43', '@DEC-45'],
}, async ({ page, appUrl, shot, browser }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await openNavigator(page);
  const [popover, pill, footerRule] = await Promise.all([u.popover, u.pill, u.footerRule].map(measure));

  await checkRequirement('UI-NAV-01', async () => {
    near('UI-NAV-01', footerRule.y - (popover.y + popover.height), 'the gap from the popup to the footer rule');
    expect(Math.abs(centreX(popover) - centreX(pill)), 'centred on the pill').toBeLessThanOrEqual(1);
    const caret = await measure(page.locator('.Navigator__popover .Popover__caret'));
    expect(caret.y + caret.height, 'the caret points down past the popup').toBeGreaterThan(popover.y + popover.height);
    expect(Math.abs(centreX(caret) - centreX(pill)), 'the caret points at the pill').toBeLessThanOrEqual(1);
  });
  // UI-NAV-02 (two rows) and DEC-43 (53 px a row): 492 wide, 508 high with six rows; one row less per 53 px.
  await expectBox(u.popover, 'UI-NAV-12');
  await checkRequirement('UI-NAV-02', async () => {
    near('UI-NAV-02', popover.width, 'the popup width', undefined, 0);
    near('UI-NAV-02', popover.height - 4 * 53, 'the two-row height (six rows less four of 53 px)', undefined, 1);
    expect(await css(u.popover, 'border-top-left-radius')).toBe('8px');
    expect(await css(u.popover, 'box-shadow')).toMatch(/rgba\(0, 0, 0, 0\.28\) 0px 0px 7px/);
    expect(await css(page.locator('.Navigator__popover > .Popover__body'), 'padding-top')).toBe('24px');
  });
  await checkRequirement('DEC-43', async () => {
    // Fewer rows shrink the popup by 53 px each: fx-mini's eight questions are one row.
    const context = await browser.newContext({ viewport: SHELL, deviceScaleFactor: 1 });
    try {
      const small = await context.newPage();
      await openSitting(small, appUrl, { id: 'e2e-mini', pack: questionPackage('fx-mini') });
      await openNavigator(small);
      await expect(ui(small).cells).toHaveCount(8);
      const one = await measure(ui(small).popover);
      expect(popover.height - one.height, 'five rows of 53 px').toBe(5 * 53);
      expect(one.width).toBe(popover.width);
    } finally { await context.close(); }
    // At the reference size the whole grid shows: nothing scrolls.
    expect(await u.scroll.evaluate(element => element.scrollHeight <= element.clientHeight)).toBe(true);
  });

  // Title row: "Section I Questions" in bold 18 px, centred; an icon-only Close about 10 px wide at the right end.
  await expectStyle(u.title, 'font-size', 'UI-NAV-03');
  await checkRequirement('UI-NAV-03', async () => {
    await expect(u.title).toHaveText('Section I Questions');
    expect(await css(u.title, 'font-weight')).toBe('700');
    near('UI-NAV-03', Math.abs(centreX(await measure(u.title)) - centreX(popover)), 'title off centre', 0);
  });
  await expectBox(u.close.locator('.Icon path'), 'UI-NAV-04');
  await checkRequirement('UI-NAV-04', async () => {
    await expect(u.close).toHaveAccessibleName(text.close);
    const [close, title] = [await measure(u.close), await measure(u.title)];
    expect(close.x + close.width, 'at the right end of the content').toBeCloseTo(popover.x + popover.width - 24, 0);
    expect(Math.abs(centreY(close) - centreY(title)), 'on the title row').toBeLessThanOrEqual(1);
    expect(await u.close.textContent()).toBe('');
  });
  // Hairlines under the title row and under the legend row.
  for (const edge of ['border-top-color', 'border-bottom-color']) await expectStyle(u.legend, edge, 'UI-NAV-05');
  await checkRequirement('UI-NAV-05', async () => {
    for (const edge of ['border-top-width', 'border-bottom-width']) expect(await css(u.legend, edge)).toBe('1px');
    const [legend, title, grid] = [await measure(u.legend), await measure(u.title), await measure(u.grid)];
    expect(legend.y, 'under the title row').toBeGreaterThan(title.y + title.height);
    expect(legend.y + legend.height, 'above the grid').toBeLessThanOrEqual(grid.y);
  });
  // Legend: three entries of our own, "Open now" first (DEC-45), captions about 14 px, centred.
  const entries = page.locator('.Navigator .Legend__entry');
  await checkRequirement('UI-NAV-06', async () => {
    await expect(entries).toHaveCount(requirement('UI-NAV-06').value as number);
    expect(await entries.allInnerTexts()).toEqual([text.legendCurrent, text.legendUnanswered, text.legendMarked]);
    for (const caption of await page.locator('.Navigator .Legend__caption').all()) expect(await css(caption, 'font-size')).toBe('14px');
    const [first, last] = [await measure(entries.first()), await measure(entries.last())];
    expect(Math.abs((first.x + last.x + last.width) / 2 - centreX(popover)), 'the row is centred').toBeLessThanOrEqual(1);
    await expect(page.locator('.Navigator .Legend button')).toHaveCount(0);
  });
  await checkRequirement('DEC-45', async () => expect(await entries.first().innerText()).toBe(text.legendCurrent));
  const markedIcon = page.locator('.Navigator .Legend__icon--marked');
  await expectBox(markedIcon, 'UI-NAV-13');
  await checkRequirement('UI-NAV-13', async () => expect(await css(markedIcon, 'color')).toBe(rgb('#bf2b3f')));
  // Cells and their gaps: 29 px, 45 px across, 53 px down, left aligned from the content edge.
  await expectBox(u.cell(1), 'UI-NAV-07');
  await expectBox(u.cell(60), 'UI-NAV-07');
  await checkRequirement('UI-NAV-07', async () => {
    const [a, b, c] = [await measure(u.cell(1)), await measure(u.cell(2)), await measure(u.cell(11))];
    expect(b.x - (a.x + a.width), 'gap across').toBe(16);
    expect(c.y - (a.y + a.height), 'gap down').toBe(24);
    expect(a.x, 'left aligned with the content').toBe(popover.x + 24);
  });
  // Go to Review Page: an outlined 156 × 32 pill centred under the grid.
  await expectBox(u.review, 'UI-NAV-10');
  await checkRequirement('UI-NAV-10', async () => {
    await expect(u.review).toHaveText(text.goToReview);
    const [review, grid] = [await measure(u.review), await measure(u.grid)];
    expect(review.y, 'under the grid').toBeGreaterThanOrEqual(grid.y + grid.height);
    expect(Math.abs(centreX(review) - centreX(popover))).toBeLessThanOrEqual(0.5);
    expect(await css(u.review, 'border-top-color')).toBe(rgb('#006abd'));
    expect(await css(u.review, 'border-top-width')).toBe('1px');
    expect(await css(u.review, 'color')).toBe(rgb('#006abd'));
    expect(await css(u.review, 'background-color')).toBe(rgb('#ffffff'));
    expect(await css(u.review, 'font-size')).toBe('14px');
  });
  await shot('navigator-open-1909x951', 'viewport');
});

test('cell hover and press follow the state table', { tag: ['@DEC-11'] }, async ({ page, appUrl }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await openNavigator(page);
  await checkRequirement('DEC-11', async () => {
    await u.cell(3).hover();
    expect(await css(u.cell(3), 'background-color')).toBe(rgb('#f5f5f5'));
    await u.cell(1).hover();
    expect(await css(u.cell(1), 'background-color')).toBe(rgb('#005da6'));
    await page.mouse.down();
    expect(await css(u.cell(1), 'background-color')).toBe(rgb('#005190'));
    await page.mouse.move(2, 300);
    await page.mouse.up();
  });
});

test('Escape still closes after Tab leaves the grid and middle dismissal preserves keyboard activation', async ({ page, appUrl }) => {
  const u = await openSitting(page, appUrl, { index: 5 });
  await openNavigator(page);
  await page.keyboard.press('Tab');
  await page.keyboard.press('Tab');
  await expect(u.back).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(u.dialog).toHaveCount(0);
  await expect(u.pill).toBeFocused();
  await openNavigator(page);
  await page.mouse.click(5, 200, { button: 'middle' });
  await expect(u.pill).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(u.dialog).toBeVisible();
});

test('resizing and arrow navigation keep the focused row and marker in view', async ({ page, appUrl }) => {
  const u = await openSitting(page, appUrl, { index: 29 }, { width: 1280, height: 768 });
  await openNavigator(page);
  await page.keyboard.press('Control+End');
  await expect(u.cell(60)).toBeFocused();
  await page.setViewportSize({ width: 960, height: 540 });
  await expect(u.cell(60)).toBeInViewport({ ratio: 1 });
  for (let i = 0; i < 3; ++i) await page.keyboard.press('ArrowUp');
  await expect(u.cell(30)).toBeFocused();
  await expect(u.grid.locator('.QuestionGrid__here')).toBeInViewport({ ratio: 1 });
});

test('clicking cell 37 shows question 37 and closes; Close, Escape, the pill and an outside press close it', {
  tag: ['@UI-NAV-04', '@UI-NAV-07', '@UI-NAV-11', '@DEC-43', '@UI-FOOT-03'],
}, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await checkRequirement('UI-NAV-07', async () => {
    await openNavigator(page);
    await u.cell(37).click();
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toHaveText(`Question 37 of ${TOTAL}`);
    await expect(u.pill).toHaveAttribute('aria-expanded', 'false');
    await expect(u.pill).toBeFocused();
    expect((await storedRecord(page))?.phase, 'the engine moved and saved the position').toEqual({ kind: 'question', section: 'I', index: 36 });
  });
  await shot('after-cell-37', 'viewport');
  await openNavigator(page);
  await expect(u.cell(37)).toHaveAttribute('aria-current', 'location');
  await checkRequirement('UI-NAV-04', async () => {
    await u.close.click();
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toBeFocused();
  });
  await checkRequirement('DEC-43', async () => {
    // Escape dismisses to the pill.
    await openNavigator(page);
    await page.keyboard.press('Escape');
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toBeFocused();
    // The pill dismisses too.
    await openNavigator(page);
    await u.pill.click();
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toHaveAttribute('aria-expanded', 'false');
  });
  await checkRequirement('UI-NAV-11', async () => {
    // An outside press closes the popup and is consumed: pressing Next underneath does not move on.
    await openNavigator(page);
    await u.next.click();
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toHaveText(`Question 37 of ${TOTAL}`);
    await expect(u.pill).toBeFocused();
    // A press on the empty content band closes it too.
    await openNavigator(page);
    const content = await measure(u.content);
    await page.mouse.click(content.x + 40, content.y + 40);
    await expect(u.dialog).toHaveCount(0);
    // A press inside the popup leaves it open.
    await openNavigator(page);
    await u.title.click();
    await expect(u.dialog).toBeVisible();
    // The next ordinary press works as usual once the popup is closed.
    await page.keyboard.press('Escape');
    await u.next.click();
    await expect(u.pill).toHaveText(`Question 38 of ${TOTAL}`);
  });
});

test('the review page appears after Next on question 60, and a cell returns to that question', {
  tag: ['@UI-REVIEW-01', '@UI-REVIEW-02', '@UI-REVIEW-03', '@UI-REVIEW-04', '@UI-REVIEW-05', '@UI-REVIEW-07', '@UI-FOOT-04', '@DEC-44', '@DEC-45', '@DEC-46'],
}, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: TOTAL - 1 });
  await expect(u.pill).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
  await checkRequirement('UI-REVIEW-01', async () => {
    await u.next.click();
    await expect(u.page).toBeVisible();
    expect((await storedRecord(page))?.phase).toEqual({ kind: 'review', section: 'I' });
    await expect(page.locator('.ExamFrame__header')).toBeVisible();
    await expect(page.locator('.ExamFrame__footer')).toBeVisible();
    await expect(u.content.locator('.ReviewPage')).toHaveCount(1);
  });
  await page.mouse.move(2, 300);
  const title = page.locator('.ReviewPage__title');
  await expectStyle(title, 'font-size', 'UI-REVIEW-02');
  await checkRequirement('DEC-44', async () => {
    await expect(title).toHaveText(text.reviewTitle);
    expect(await css(title, 'font-weight')).toBe('400');
    const [box, content] = [await measure(title), await measure(u.content)];
    expect(Math.abs(centreX(box) - centreX(content))).toBeLessThanOrEqual(1);
    await expect(page.locator('.ReviewPage__guidance')).toHaveText(text.reviewGuidance);
    expect(await css(page.locator('.ReviewPage__guidance'), 'text-align')).toBe('center');
  });
  await checkRequirement('UI-REVIEW-03', async () => {
    const words = text.reviewGuidance.split(/\s+/).length;
    expect(words, 'about two sentences of roughly 25 words').toBeGreaterThanOrEqual(15);
    expect(words).toBeLessThanOrEqual(35);
  });
  await checkRequirement('DEC-45', async () => {
    const [card, content] = [await measure(u.card), await measure(u.content)];
    expect(card.width).toBe(664);
    expect(Math.abs(centreX(card) - centreX(content))).toBeLessThanOrEqual(1);
    expect(await css(u.card, 'border-top-left-radius')).toBe('8px');
    expect(await css(u.card, 'padding-top')).toBe('24px');
    expect(await css(u.card, 'background-color')).toBe(rgb('#ffffff'));
    expect(await css(u.card, 'box-shadow')).not.toBe('none');
    const heading = page.locator('.ReviewCard__title');
    await expect(heading).toHaveText('Section I Questions');
    expect(await css(heading, 'font-weight')).toBe('700');
    const legend = page.locator('.ReviewCard .Legend__entry');
    expect(await legend.allInnerTexts()).toEqual([text.legendUnanswered, text.legendMarked]);
    const [head, legendBox, grid] = [await measure(heading), await measure(page.locator('.ReviewCard .Legend')), await measure(page.locator('.ReviewCard .QuestionGrid'))];
    expect(legendBox.x, 'the legend at the right of the heading').toBeGreaterThan(head.x + head.width);
    expect(Math.abs(legendBox.x + legendBox.width - (card.x + card.width - 24))).toBeLessThanOrEqual(1);
    expect(grid.y, 'the grid under the heading').toBeGreaterThanOrEqual(head.y + head.height);
  });
  await checkRequirement('UI-REVIEW-04', async () => {
    await expect(page.locator('.ReviewCard .QuestionCell')).toHaveCount(TOTAL);
    await expect(page.locator('.ReviewCard [role="row"]')).toHaveCount(6);
    await expectBox(u.reviewCell(1), 'UI-NAV-07');
    // The same cell states as the navigator, except current (DEC-45).
    await expect(page.locator('.ReviewCard .QuestionCell--answered')).toHaveCount(ANSWERED.length);
    await expect(page.locator('.ReviewCard .QuestionCell__mark')).toHaveCount(MARKED.length);
    await expect(page.locator('.ReviewCard .QuestionGrid__here, .ReviewCard [aria-current]')).toHaveCount(0);
  });
  await checkRequirement('DEC-46', async () => {
    await expect(u.pill).toHaveCount(0);
    await expect(u.back).toHaveCount(1);
    await expect(page.locator('.ExamFrame__name')).toHaveText('Robin');
  });
  await checkRequirement('UI-REVIEW-07', () => expect(u.pill).toHaveCount(0));
  await shot('review-page-scripted-state', 'viewport');
  await checkRequirement('UI-REVIEW-05', async () => {
    await u.reviewCell(12).click();
    await expect(u.page).toHaveCount(0);
    await expect(u.pill).toHaveText(`Question 12 of ${TOTAL}`);
    expect((await storedRecord(page))?.phase).toEqual({ kind: 'question', section: 'I', index: 11 });
  });
});

test('Go to Review Page opens the review page; Back returns to the last question', { tag: ['@UI-NAV-10', '@UI-REVIEW-01', '@DEC-46'] }, async ({ page, appUrl }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await openNavigator(page);
  await checkRequirement('UI-NAV-10', async () => {
    await u.review.click();
    await expect(u.dialog).toHaveCount(0);
    await expect(u.page).toBeVisible();
    expect((await storedRecord(page))?.phase).toEqual({ kind: 'review', section: 'I' });
  });
  await checkRequirement('DEC-46', async () => {
    await u.back.click();
    await expect(u.pill).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
    // The popover does not come back on its own.
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toHaveAttribute('aria-expanded', 'false');
    // Nor after leaving question 60 by keyboard while it is open: Tab past it to Next, then Back from the review page.
    await openNavigator(page);
    await u.review.focus();
    await page.keyboard.press('Tab');
    await page.keyboard.press('Tab');
    await expect(u.next).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(u.page).toBeVisible();
    await u.back.click();
    await expect(u.pill).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
    await expect(u.dialog).toHaveCount(0);
    await expect(u.pill).toHaveAttribute('aria-expanded', 'false');
  });
});

test('review Next follows the practice options through the engine: practice offers it, a strict sitting omits it', {
  tag: ['@UI-REVIEW-06', '@DEC-25'],
}, async ({ page, appUrl, shot, browser }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, review: true });
  await expect(u.page).toBeVisible();
  await checkRequirement('DEC-25', async () => {
    // Practice mode (the default): Next is drawn and opens the early-end confirmation (#91); the section stays open
    // on the review page until End Section is confirmed there. Return to section cancels.
    await expect(u.next).toHaveCount(1);
    await u.next.click();
    const dialog = page.getByRole('dialog', { name: t('earlyEndTitle', { section: text.sectionI }) });
    await expect(dialog).toBeVisible();
    await dialog.getByRole('button', { name: text.returnToSection }).click();
    await expect(dialog).toHaveCount(0);
    await expect(u.page).toBeVisible();
    const stored = await storedRecord(page);
    expect(stored?.phase).toEqual({ kind: 'review', section: 'I' });
    expect(stored?.attempt?.sections.I.status).toBe('running');
  });
  await shot('review-next-practice', page.locator('.ExamFrame__footer'));
  const context = await browser.newContext({ viewport: SHELL, deviceScaleFactor: 1 });
  try {
    const strict = await context.newPage();
    const s = await openSitting(strict, appUrl, { id: 'e2e-strict', commands: SCRIPT, review: true, options: STRICT });
    await expect(s.page).toBeVisible();
    await checkRequirement('UI-REVIEW-06', async () => {
      await expect(s.next).toHaveCount(0);
      await expect(s.back).toHaveCount(1);
    });
    await shot('review-next-strict', strict.locator('.ExamFrame__footer'));
  } finally { await context.close(); }
});

test('the popover is a labelled dialog and the grid is keyboard-navigable', { tag: ['@UI-NAV-04', '@UI-NAV-07', '@DEC-10', '@DEC-12', '@DEC-42'] }, async ({ page, appUrl, shot }) => {
  const u = await openSitting(page, appUrl, { commands: SCRIPT, index: CURRENT - 1 });
  await page.locator('body').focus();
  // Reach the pill by keyboard and open the navigator with Enter.
  for (let i = 0; i < 20 && !(await u.pill.evaluate(element => element === document.activeElement)); i += 1) await page.keyboard.press('Tab');
  await expect(u.pill).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(u.dialog).toBeVisible();
  await checkRequirement('UI-NAV-07', async () => {
    await expect(u.dialog).toHaveAttribute('role', 'dialog');
    await expect(u.dialog).toHaveAccessibleName('Section I Questions');
    const grid = page.getByRole('grid', { name: 'Section I Questions' });
    await expect(grid).toHaveCount(1);
    await expect(grid.getByRole('row')).toHaveCount(6);
    await expect(grid.getByRole('gridcell')).toHaveCount(TOTAL);
    // Focus starts on the open question; the grid is a single Tab stop.
    await expect(u.cell(CURRENT)).toBeFocused();
    expect(await u.cells.evaluateAll(cells => cells.filter(cell => cell.getAttribute('tabindex') === '0').length)).toBe(1);
    await page.keyboard.press('ArrowRight');
    await expect(u.cell(CURRENT + 1)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(u.cell(CURRENT + 11)).toBeFocused();
    await page.keyboard.press('ArrowLeft');
    await expect(u.cell(CURRENT + 10)).toBeFocused();
    await page.keyboard.press('ArrowUp');
    await expect(u.cell(CURRENT)).toBeFocused();
    await page.keyboard.press('End');
    await expect(u.cell(20)).toBeFocused();
    await page.keyboard.press('Home');
    await expect(u.cell(11)).toBeFocused();
    await page.keyboard.press('Control+End');
    await expect(u.cell(60)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(u.cell(60), 'a move off the grid stays put').toBeFocused();
    await page.keyboard.press('Control+Home');
    await expect(u.cell(1)).toBeFocused();
  });
  await checkRequirement('DEC-10', async () => {
    // The keyboard ring on a cell is its own outline, separate from the current marker, underline and fill.
    await page.keyboard.press('ArrowRight');
    const focused = u.cell(2);
    await expect(focused).toBeFocused();
    expect(await focused.evaluate(element => element.matches(':focus-visible'))).toBe(true);
    expect(await css(focused, 'outline-style')).toBe('solid');
    expect(await css(focused, 'outline-width')).toBe('3px');
    expect(await css(focused, 'outline-color')).toBe(rgb('#9095d1'));
    expect(await css(focused, 'border-radius')).toBe('4px');
    expect(await css(focused, 'background-color'), 'the answered fill stays under the ring').toBe(rgb('#006abd'));
    // The ring is not clipped by the grid's scroll box.
    const [cell, grid] = [await measure(focused), await measure(u.scroll)];
    expect(cell.x - 3).toBeGreaterThanOrEqual(grid.x);
  });
  await shot('navigator-keyboard-focus', u.popover);
  await checkRequirement('DEC-12', async () => {
    // Close is its own stop before the grid; after the grid comes Go to Review Page.
    await page.keyboard.press('Shift+Tab');
    await expect(u.close).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(u.cell(2)).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(u.review).toBeFocused();
    await page.keyboard.press('Shift+Tab');
    await expect(u.cell(2)).toBeFocused();
  });
  // Enter opens the focused cell's question and closes the dialog, returning focus to the pill.
  await page.keyboard.press('ArrowDown');
  await expect(u.cell(12)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(u.dialog).toHaveCount(0);
  await expect(u.pill).toHaveText(`Question 12 of ${TOTAL}`);
  await expect(u.pill).toBeFocused();
  // Space works the same way from the review page's grid.
  await openNavigator(page);
  await u.review.click();
  await expect(u.page).toBeVisible();
  const reviewGrid = page.getByRole('grid', { name: 'Section I Questions' });
  await expect(reviewGrid).toHaveCount(1);
  await page.locator('.ReviewPage__title').focus();
  await page.keyboard.press('Tab');
  await expect(u.reviewCell(1)).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowRight');
  await expect(u.reviewCell(22)).toBeFocused();
  await page.keyboard.press('Space');
  await expect(u.pill).toHaveText(`Question 22 of ${TOTAL}`);
  await expect(u.pill).toBeFocused();
});

for (const viewport of LAYOUT_VIEWPORTS) {
  test(`the popover fits the content band at ${viewport.width}×${viewport.height}`, { tag: ['@DEC-43', '@UI-NAV-01'] }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl, { commands: SCRIPT, index: TOTAL - 1 }, viewport);
    await openNavigator(page);
    await expectNoHorizontalOverflow(page);
    await checkRequirement('DEC-43', async () => {
      const [popover, headerRule, footerRule] = await Promise.all([u.popover, u.headerRule, u.footerRule].map(measure));
      const band = footerRule.y - (headerRule.y + headerRule.height);
      expect(popover.height, 'capped at the band less 16 px').toBeLessThanOrEqual(band - 16 + 0.5);
      expect(popover.y, 'clear of the header').toBeGreaterThanOrEqual(headerRule.y + headerRule.height);
      await checkRequirement('UI-NAV-01', () => near('UI-NAV-01', footerRule.y - (popover.y + popover.height), 'the gap from the popup to the footer rule'));
      const scrolls = await u.scroll.evaluate(element => element.scrollHeight > element.clientHeight);
      // Six rows fit 1280×768; at 960×540 only the grid's box scrolls and every other row of the popup stays.
      expect(scrolls).toBe(popover.height < 508 - 2);
      for (const fixed of [u.title, u.close, u.legend, u.review]) await expect(fixed).toBeInViewport();
      // The last question stays reachable: the grid scrolls it into view.
      await u.cell(60).scrollIntoViewIfNeeded();
      await expect(u.cell(60)).toBeInViewport();
      await u.cell(60).click();
      await expect(u.dialog).toHaveCount(0);
    });
    // Reopened on question 60, the capped grid shows the open question's row, marker included.
    await openNavigator(page);
    await checkRequirement('DEC-43', async () => {
      await expect(u.cell(60)).toBeFocused();
      await expect(u.cell(60)).toBeInViewport({ ratio: 1 });
      await expect(page.locator('.Navigator .QuestionGrid__here')).toBeInViewport({ ratio: 1 });
    });
    await shot(`navigator-${viewport.width}x${viewport.height}`, 'viewport');
  });
}
