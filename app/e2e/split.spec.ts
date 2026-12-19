import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, measure, type Box } from './harness.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { REQUIRED_VIEWPORTS } from './viewports.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The split layout of #79 in the built app, over HTTP in both browsers (ADR 0002 section 7). A sitting written by the
 * real engine is seeded at a question of an item set; the divider's position goes through the engine and is read
 * back from what the app stored. The split is our own design under DEC-38 to DEC-40 (no measured record exists for
 * it), so its checks are tagged with the requirement and decision ids they serve and use 1 px slack for rounding.
 * Geometry is asserted at the 1909×951 shell reference viewport at device scale 1; the screenshots of each state are
 * taken at the three required viewports.
 *
 * The fixture stimuli are short enough to fit their pane at every required viewport, so the scroll checks first make
 * a column taller with bottom padding, as frame.spec does with its 3000 px block; the padding is set on the element
 * itself, so it stays exactly as long as the element stays mounted.
 */
const SHELL = { width: 1909, height: 951 } as const;
const PACK = questionPackage();
const indexOf = (number: number) => PACK.section1.questions.findIndex(question => question.number === number);
/** fx-full's first set: questions 10 and 11 share stimulus fx-full-s01; question 12 is single. */
const SET_FIRST = indexOf(10);
const SET_LABEL = t('setLabel', { first: 10, last: 11 });
/** Slack for sub-pixel layout of fractional grid tracks. */
const SLACK = 1;
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

const view = (page: Page) => ({
  header: page.locator('.ExamFrame__header'),
  footer: page.locator('.ExamFrame__footer'),
  content: page.locator('.ExamFrame__content'),
  split: page.locator('.SplitPanes'),
  leftPane: page.locator('.SplitPanes__pane--left'),
  rightPane: page.locator('.SplitPanes__pane--right'),
  left: page.locator('.SplitPanes__scroll--left'),
  right: page.locator('.SplitPanes__scroll--right'),
  divider: page.getByRole('separator', { name: text.resizePanes }),
  rule: page.locator('.SplitPanes__rule'),
  grip: page.locator('.SplitPanes__grip'),
  stimulus: page.locator('.StimulusColumn'),
  label: page.locator('.StimulusColumn__label'),
  title: page.locator('.StimulusColumn__title'),
  questionColumn: page.locator('.QuestionColumn'),
  bar: page.locator('.QuestionBar'),
  barRule: page.locator('.QuestionPane > .Separator'),
  number: page.locator('.QuestionBar__number'),
  choice: page.locator('.Choice').first(),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
});
type View = ReturnType<typeof view>;

async function openSplit(page: Page, appUrl: string, viewport: Viewport = SHELL, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: 'e2e-split', index: SET_FIRST, ...sitting }));
  await page.goto(appUrl);
  // Home lists the stored sitting; only Resume reopens it (#90, DEC-29).
  await resumeFromHome(page, 'e2e-split');
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return view(page);
}
const stored = async (page: Page) => (await storedRecord(page, 'e2e-split'))!;
/** The stored divider preference; ordinary writes are coalesced over 250 ms (ADR 0001 section 5), so poll. */
const savedRatio = (page: Page) => expect.poll(async () => (await stored(page)).attempt!.prefs.dividerRatio, { timeout: 2_000 });
const css = (locator: Locator, property: string) => locator.evaluate((element, key) => getComputedStyle(element).getPropertyValue(key), property);
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const right = (box: Box) => box.x + box.width;
const bottom = (box: Box) => box.y + box.height;
const centreX = (box: Box) => box.x + box.width / 2;
const centreY = (box: Box) => box.y + box.height / 2;
const close = (actual: number, expected: number, what: string, slack = SLACK) =>
  expect(Math.abs(actual - expected), `${what}: ${actual}, expected ${expected} ± ${slack}`).toBeLessThanOrEqual(slack);
/** The centre of a scroll region's content area (its box less the scrollbar gutter) and that area's width. */
const contentArea = (locator: Locator) => locator.evaluate(element => {
  const box = element.getBoundingClientRect();
  return { centre: box.left + element.clientWidth / 2, width: element.clientWidth };
});
/** Makes a column taller so its pane can scroll (see the note at the top). */
const pad = (locator: Locator, px = 2400) => locator.evaluate((element, value) => { (element as HTMLElement).style.paddingBottom = `${value}px`; }, px);
const scrollTop = (locator: Locator) => locator.evaluate(element => element.scrollTop);
/** A pane's scroll offset once a wheel scroll has finished: WebKit animates it, so wait until two reads agree. */
async function settledScrollTop(locator: Locator): Promise<number> {
  let last = -1;
  await expect.poll(async () => {
    const before = await scrollTop(locator);
    await locator.page().waitForTimeout(150);
    const after = await scrollTop(locator);
    last = after;
    return after > 0 && after === before;
  }, { timeout: 5_000 }).toBe(true);
  return last;
}
/** The width the two panes share: the split less the divider's hit area. */
async function shared(v: View) {
  const [split, divider] = await Promise.all([measure(v.split), measure(v.divider)]);
  return split.width - divider.width;
}
/** The left pane's share as drawn, checked against `percent` and the divider's reported value. */
async function expectShare(v: View, percent: number) {
  await expect(v.divider).toHaveAttribute('aria-valuenow', String(percent));
  const [room, left, rightPane] = [await shared(v), await measure(v.leftPane), await measure(v.rightPane)];
  close(left.width, (room * percent) / 100, `left pane at ${percent}%`);
  close(rightPane.width, (room * (100 - percent)) / 100, `right pane at ${percent}%`);
}
/** Drags the divider's grip to page x `to`, in steps, and returns the left pane's width just before release. */
async function drag(page: Page, v: View, to: number) {
  const grip = await measure(v.grip);
  await page.mouse.move(centreX(grip), centreY(grip));
  await page.mouse.down();
  await page.mouse.move(to, centreY(grip), { steps: 8 });
  const during = (await measure(v.leftPane)).width;
  await page.mouse.up();
  return during;
}
/** The pointer away from the divider and the choices. */
const rest = (page: Page) => page.mouse.move(5, 300);

test.describe('split layout geometry at the 1909×951 shell reference viewport', () => {
  test('stimulus left, question right, equal halves beside a 16 px divider; the bar only on the right', {
    tag: ['@UI-SPLIT-02', '@UI-SPLIT-03', '@UI-SPLIT-06', '@DEC-38', '@UI-QCOL-02'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl);
    await rest(page);
    const [content, split, leftPane, divider, rightPane, stimulus, column, bar, barRule, label] = await Promise.all(
      [v.content, v.split, v.leftPane, v.divider, v.rightPane, v.stimulus, v.questionColumn, v.bar, v.barRule, v.label].map(measure));

    // UI-SPLIT-02: evidence on the left, the question on the right, the divider between them.
    await checkRequirement('UI-SPLIT-02', async () => {
      await expect(v.left.locator('.StimulusColumn')).toHaveCount(1);
      await expect(v.right.locator('.QuestionPane')).toHaveCount(1);
      await expect(v.left.locator('[data-apcy-scope="stimulus-fx-full-s01"]')).toHaveCount(1);
      close(right(leftPane), divider.x, 'the left pane ends at the divider', 0.5);
      close(right(divider), rightPane.x, 'the right pane starts after the divider', 0.5);
    });

    // UI-SPLIT-03 and DEC-38: the split fills the band; equal halves of the room beside the divider; each column is
    // centred in its pane at the smaller of 664 px and the pane less 32 px each side.
    await checkRequirement('UI-SPLIT-03', () => {
      for (const key of ['x', 'y', 'width', 'height'] as const) close(split[key], content[key], `the split's ${key} is the band's`, 0.5);
      close(leftPane.width, rightPane.width, 'equal halves');
      close(leftPane.width + divider.width + rightPane.width, split.width, 'the panes and the divider fill the split', 0.5);
    });
    await checkRequirement('DEC-38', async () => {
      for (const [scroll, col, what] of [[v.left, stimulus, 'stimulus'], [v.right, column, 'question']] as const) {
        const area = await contentArea(scroll);
        close(col.width, Math.min(664, area.width - 64), `the ${what} column width`);
        close(centreX(col), area.centre, `the ${what} column is centred in its pane`);
      }
    });

    // UI-SPLIT-06 and DEC-38: one question bar and its rule, both inside the right pane.
    await checkRequirement('UI-SPLIT-06', async () => {
      await expect(v.bar).toHaveCount(1);
      await expect(v.left.locator('.QuestionBar, .Separator')).toHaveCount(0);
      for (const box of [bar, barRule]) expect(box.x >= rightPane.x && right(box) <= right(rightPane) + 0.5, 'inside the right pane').toBe(true);
      await expect(v.number).toHaveText('10');
    });
    // UI-QCOL-02 holds in the right pane too, and the set label beside the bar sits on the same line.
    await checkRequirement('UI-QCOL-02', async () => {
      const rule = await measure(page.locator('.ExamFrame__header > .Separator'));
      close(bar.y - bottom(rule), 56, 'the header rule to the question bar', 2);
      close(label.y, bar.y, 'the set label is level with the bar');
      await expect(v.label).toHaveText(SET_LABEL);
      await expect(v.title).toHaveText(PACK.section1.stimuli[0].title);
      await expect(v.left).toHaveAccessibleName(SET_LABEL);
      await expect(v.right).toHaveAccessibleName(text.questionArea);
    });
    await shot('geometry-set-question-1', 'viewport');
  });

  test('the divider: 16 px hit area, full-height 2 px #a9a9a9 rule, centred 6 × 36 px grip, resize cursor, a separator from 30 to 70', {
    tag: ['@UI-SPLIT-04', '@DEC-39'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl);
    await rest(page);
    const [split, divider, rule, grip] = await Promise.all([v.split, v.divider, v.rule, v.grip].map(measure));
    await expectBox(v.divider, 'UI-SPLIT-04');
    await checkRequirement('DEC-39', async () => {
      // The hit area and the rule run the split's full height.
      close(divider.y, split.y, 'the divider starts at the top of the split', 0.5);
      close(divider.height, split.height, 'the divider is full height', 0.5);
      close(rule.height, split.height, 'the rule is full height', 0.5);
      expect(await css(v.rule, 'width')).toBe('2px');
      expect(await css(v.rule, 'background-color')).toBe(rgb('#a9a9a9'));
      close(centreX(rule), centreX(divider), 'the rule is centred in the hit area', 0.5);
      expect([await css(v.grip, 'width'), await css(v.grip, 'height')]).toEqual(['6px', '36px']);
      expect(await css(v.grip, 'background-color')).toBe(rgb('#a9a9a9'));
      close(centreX(grip), centreX(divider), 'the grip is centred across', 0.5);
      close(centreY(grip), centreY(divider), 'the grip is centred down', 0.5);
      expect(await css(v.divider, 'cursor')).toBe('col-resize');
      await expect(v.divider).toHaveAttribute('tabindex', '0');
      await expect(v.divider).toHaveAttribute('aria-orientation', 'vertical');
      await expect(v.divider).toHaveAttribute('aria-valuemin', '30');
      await expect(v.divider).toHaveAttribute('aria-valuemax', '70');
      await expect(v.divider).toHaveAttribute('aria-valuenow', '50');
      await expect(v.divider).toHaveAttribute('aria-valuetext', t('paneShares', { left: 50, right: 50 }));
      await expect(v.divider).toHaveAttribute('aria-controls', await v.leftPane.getAttribute('id') ?? 'missing');
    });
    await shot('divider-rest', v.divider);
    await v.divider.focus();
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('ArrowLeft');
    await shot('divider-focused', 'viewport');
  });
});

test('both panes scroll on their own inside a band that does not scroll; the page never scrolls', {
  tag: ['@UI-SPLIT-05', '@DEC-40', '@UI-FRAME-05'],
}, async ({ page, appUrl, shot }) => {
  const v = await openSplit(page, appUrl);
  await pad(v.stimulus);
  await pad(v.questionColumn);
  const [header, footer, left, rightScroll] = await Promise.all([v.header, v.footer, v.left, v.right].map(measure));
  await page.mouse.move(centreX(left), centreY(left));
  await page.mouse.wheel(0, 600);
  const leftTop = await settledScrollTop(v.left);
  await checkRequirement('UI-SPLIT-05', async () => {
    expect(await scrollTop(v.right), 'the question pane stays put while the stimulus scrolls').toBe(0);
    await page.mouse.move(centreX(rightScroll), centreY(rightScroll));
    await page.mouse.wheel(0, 400);
    expect(await settledScrollTop(v.right)).toBeGreaterThan(0);
    expect(await scrollTop(v.left), 'the stimulus stays put while the question scrolls').toBe(leftTop);
  });
  await checkRequirement('DEC-40', async () => {
    expect(await css(v.content, 'overflow-y')).toBe('hidden');
    expect(await v.content.evaluate(element => ({ top: element.scrollTop, fits: element.scrollHeight <= element.clientHeight + 0.5 })))
      .toEqual({ top: 0, fits: true });
    await expect(v.content).not.toHaveAttribute('tabindex');
    for (const pane of [v.left, v.right]) {
      expect(await css(pane, 'overflow-y')).toBe('auto');
      await expect(pane).toHaveAttribute('tabindex', '0');
    }
  });
  await checkRequirement('UI-FRAME-05', async () => {
    expect(await page.evaluate(() => ({ x: window.scrollX, y: window.scrollY, fits: document.scrollingElement!.scrollHeight <= window.innerHeight })))
      .toEqual({ x: 0, y: 0, fits: true });
    expect(await measure(v.header)).toEqual(header);
    expect(await measure(v.footer)).toEqual(footer);
    await expectNoHorizontalOverflow(page);
  });
  await shot('panes-scrolled-independently', 'viewport');
});

test('between the questions of a set the stimulus stays mounted and keeps its scroll; leaving the set resets it', {
  tag: ['@UI-SPLIT-07', '@UI-SPLIT-01', '@DEC-40'],
}, async ({ page, appUrl, shot }) => {
  const v = await openSplit(page, appUrl);
  await pad(v.stimulus);
  await pad(v.questionColumn);
  await v.left.evaluate(element => { element.scrollTop = 400; (element as unknown as { e2eProbe: string }).e2eProbe = 'question 10'; });
  await v.right.evaluate(element => { element.scrollTop = 300; });
  const probe = () => v.left.evaluate(element => (element as unknown as { e2eProbe?: string }).e2eProbe ?? null);
  const scope = () => v.left.locator('[data-apcy-scope]').first().getAttribute('data-apcy-scope');

  await v.next.click();
  await expect(v.number).toHaveText('11');
  await checkRequirement('UI-SPLIT-07', async () => {
    // The same scroll element, with the same text in the same scope and the offset the student left.
    expect(await probe(), 'the stimulus pane was not redrawn').toBe('question 10');
    expect(await scrollTop(v.left)).toBe(400);
    expect(await scope()).toBe('stimulus-fx-full-s01');
    await expect(v.label).toHaveText(SET_LABEL);
  });
  await checkRequirement('DEC-40', async () => {
    expect(await scrollTop(v.right), 'a new question opens at the top').toBe(0);
  });
  await rest(page);
  await shot('set-question-2-scrolled', 'viewport');

  await v.back.click();
  await expect(v.number).toHaveText('10');
  await checkRequirement('UI-SPLIT-07', async () => {
    expect(await probe()).toBe('question 10');
    expect(await scrollTop(v.left)).toBe(400);
  });

  // Out of the set: question 12 has no stimulus and is drawn single, in a band that scrolls again (UI-SPLIT-01).
  await v.next.click();
  await v.next.click();
  await expect(v.number).toHaveText('12');
  await checkRequirement('UI-SPLIT-01', async () => {
    await expect(v.split).toHaveCount(0);
    await expect(v.questionColumn).toHaveCount(1);
    await expect(v.content).toHaveAttribute('tabindex', '0');
    expect(await css(v.content, 'overflow-y')).toBe('auto');
  });
  // Back into the set: a fresh stimulus pane at the top.
  await v.back.click();
  await expect(v.number).toHaveText('11');
  await checkRequirement('DEC-40', async () => {
    await expect(v.split).toHaveCount(1);
    expect(await probe(), 'the stimulus pane was drawn anew').toBeNull();
    expect(await scrollTop(v.left)).toBe(0);
  });
});

test('the divider drags live within 30–70%, answers the keyboard and keeps its place for the sitting', {
  tag: ['@UI-SPLIT-04', '@DEC-39', '@DEC-40'],
}, async ({ page, appUrl, shot }) => {
  const v = await openSplit(page, appUrl);
  const split = await measure(v.split);
  const room = await shared(v);

  await checkRequirement('DEC-39', async () => {
    // Grabbing the edge of the hit area must not snap its centre to the pointer.
    const hit = await measure(v.divider);
    await page.mouse.move(hit.x + 1, centreY(hit));
    await page.mouse.down();
    await page.mouse.move(hit.x + 2, centreY(hit));
    await page.mouse.up();
    close((await measure(v.divider)).x, hit.x + 1, 'one pixel edge drag', 0.5);
    // Live: the panes follow the pointer before it is released.
    const during = await drag(page, v, split.x + split.width * 0.6);
    close(during, room * 0.6, 'the left pane during the drag', 2);
    // Clamped at either end of the range, however far the pointer goes.
    await drag(page, v, split.x + 4);
    await expectShare(v, 30);
    await savedRatio(page).toBe(0.3);
    await rest(page);
    await shot('divider-min-drag', 'viewport');
    await drag(page, v, right(split) - 4);
    await expectShare(v, 70);
    await savedRatio(page).toBe(0.7);
    await rest(page);
    await shot('divider-max-drag', 'viewport');

    // Keyboard: Enter resets, Left and Right move five points, Home and End reach the limits.
    await v.divider.focus();
    await page.keyboard.press('Enter');
    await expectShare(v, 50);
    await page.keyboard.press('ArrowRight');
    await expectShare(v, 55);
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    await expectShare(v, 45);
    await page.keyboard.press('Home');
    await expectShare(v, 30);
    await page.keyboard.press('ArrowLeft');
    await expectShare(v, 30);
    await page.keyboard.press('End');
    await expectShare(v, 70);
    await page.keyboard.press('ArrowRight');
    await expectShare(v, 70);
    // A double-click resets to equal halves.
    await v.divider.dblclick();
    await expectShare(v, 50);
    await savedRatio(page).toBe(0.5);
  });

  await checkRequirement('DEC-40', async () => {
    await v.divider.focus();
    await page.keyboard.press('Home');
    await page.keyboard.press('ArrowRight');
    await expectShare(v, 35);
    await savedRatio(page).toBe(0.35);
    // Kept across a reload, the set's next question, and a single question in between.
    await page.reload();
    await resumeFromHome(page, 'e2e-split');
    await expect(v.number).toHaveText('10');
    await expectShare(v, 35);
    await v.next.click();
    await expect(v.number).toHaveText('11');
    await expectShare(v, 35);
    await v.next.click();
    await expect(v.number).toHaveText('12');
    await v.back.click();
    await expect(v.number).toHaveText('11');
    await expectShare(v, 35);
  });
});

test('at 1280×800 both panes stay usable: the choice column is at least 420 px wide and nothing scrolls the page', {
  tag: ['@DEC-38', '@DEC-32', '@DEC-40'],
}, async ({ page, appUrl }) => {
  const viewport = { width: 1280, height: 800 };
  const v = await openSplit(page, appUrl, viewport);
  await checkRequirement('DEC-38', async () => {
    const [choice, stimulus, bar] = await Promise.all([v.choice, v.stimulus, v.bar].map(measure));
    expect(choice.width, 'the choice column').toBeGreaterThanOrEqual(420);
    expect(stimulus.width, 'the stimulus column').toBeGreaterThanOrEqual(420);
    close(bar.width, choice.width, 'the bar spans the choice column', 0.5);
    await expectShare(v, 50);
  });
  await checkRequirement('DEC-32', async () => {
    expect(await page.evaluate(() => document.scrollingElement!.scrollHeight <= window.innerHeight)).toBe(true);
    await expectNoHorizontalOverflow(page);
    // Long log rows scroll inside the stimulus pane, never across the divider.
    const [leftPane, divider] = await Promise.all([measure(v.leftPane), measure(v.divider)]);
    expect(await v.left.evaluate(element => element.scrollWidth <= element.clientWidth + 0.5)).toBe(true);
    expect(right(leftPane)).toBeLessThanOrEqual(divider.x + 0.5);
  });
  await v.divider.press('Home');
  const log = v.left.locator('.Log__rows');
  await checkRequirement('DEC-40', async () => {
    const x = await log.evaluate(element => { element.scrollLeft = element.scrollWidth; return element.scrollLeft; });
    expect(x).toBeGreaterThan(0);
    await v.next.click();
    await expect(v.number).toHaveText('11');
    expect(await log.evaluate(element => element.scrollLeft)).toBe(x);
    await expectNoHorizontalOverflow(page);
  });
});

for (const viewport of REQUIRED_VIEWPORTS) {
  test(`screenshots of set question 1, set question 2 scrolled and the divider at both limits at ${name(viewport)}`, {
    tag: ['@UI-SPLIT-04', '@UI-SPLIT-07', '@DEC-38', '@DEC-39'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl, viewport);
    await rest(page);
    await expect(v.split).toBeVisible();
    await expectNoHorizontalOverflow(page);
    await shot(`set-question-1-${name(viewport)}`, 'viewport');

    await pad(v.stimulus, 1200);
    await v.left.evaluate(element => { element.scrollTop = 160; });
    await v.next.click();
    await expect(v.number).toHaveText('11');
    expect(await scrollTop(v.left)).toBe(160);
    await rest(page);
    await shot(`set-question-2-scrolled-${name(viewport)}`, 'viewport');

    await v.divider.focus();
    await page.keyboard.press('Home');
    await expectShare(v, 30);
    await shot(`divider-min-${name(viewport)}`, 'viewport');
    await page.keyboard.press('End');
    await expectShare(v, 70);
    await shot(`divider-max-${name(viewport)}`, 'viewport');
  });
}

test('the stimulus pane holds the set label in our wording, and a set of three or four labels its own span', {
  tag: ['@UI-SPLIT-01', '@DEC-38'],
}, async ({ page, appUrl, shot }) => {
  const v = await openSplit(page, appUrl, SHELL, { index: indexOf(31) });
  await checkRequirement('UI-SPLIT-01', async () => {
    await expect(v.label).toHaveText(t('setLabel', { first: 30, last: 33 }));
    await expect(v.number).toHaveText('31');
    await expect(v.left.locator('[data-apcy-scope]').first()).toHaveAttribute('data-apcy-scope', 'stimulus-fx-full-s03');
  });
  await rest(page);
  await shot('set-of-four-question-2', 'viewport');
});
