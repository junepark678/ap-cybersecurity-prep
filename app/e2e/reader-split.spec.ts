import type { Browser, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, measure, pressCode, type Box, type Modifier } from './harness.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { platformOf } from '../src/shell/keys.ts';
import { pagePlatform } from './support/keys.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The line reader of #88 over the real split layout of #79, in the built app over HTTP in both browsers. The sitting
 * is written by the real engine and opened at fx-full's first item set (questions 10 and 11 share the log stimulus
 * fx-full-s01; question 12 is single), so every pane holds the fixture's own stimulus and question text: nothing is
 * padded or added except where a check needs a typing field or a modal dialog that no screen of this build draws.
 *
 * DEC-53: only the active reading pane is dimmed, under the header, the footer, the split divider and every panel;
 * the band follows the pointer and Up and Down in that pane, and the keys of fields, choices, dividers and dialogs
 * stay theirs. DEC-64: Ctrl+L (Cmd+L on Mac) and the Control+comma fallback, held or repeated, toggle it once.
 * DEC-02: at the host's page zoom, simulated as ADR 0001 section 13 says, the mask stays on its pane, and below the
 * 960 × 540 floor focus and the keyboard-moved band stay in the window.
 */
const SHELL = { width: 1909, height: 951 } as const;
const PACK = questionPackage();
const indexOf = (number: number) => PACK.section1.questions.findIndex(question => question.number === number);
const SET_FIRST = indexOf(10);
const ID = 'e2e-reader-split';
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;
const bottom = (box: Box) => box.y + box.height;
const right = (box: Box) => box.x + box.width;
const intersects = (a: Box, b: Box) => a.x < right(b) - 0.5 && b.x < right(a) - 0.5 && a.y < bottom(b) - 0.5 && b.y < bottom(a) - 0.5;
const sameBox = (actual: Box, expected: Box, what: string) => {
  for (const key of ['x', 'y', 'width', 'height'] as const) expect(Math.abs(actual[key] - expected[key]), `${what}: ${key}`).toBeLessThanOrEqual(0.5);
};

const view = (page: Page) => ({
  root: page.locator('.ExamFrame'),
  body: page.locator('.ExamFrame__body'),
  header: page.locator('.ExamFrame__header'),
  footer: page.locator('.ExamFrame__footer'),
  content: page.locator('.ExamFrame__content'),
  contentOverlay: page.locator('.ExamFrame__contentOverlay'),
  split: page.locator('.SplitPanes'),
  left: page.locator('.SplitPanes__scroll--left'),
  right: page.locator('.SplitPanes__scroll--right'),
  divider: page.getByRole('separator', { name: text.resizePanes }),
  masks: page.locator('.LineReader'),
  leftMask: page.locator('.SplitPanes__pane--left .LineReader'),
  rightMask: page.locator('.SplitPanes__pane--right .LineReader'),
  band: page.locator('.LineReader__band'),
  log: page.locator('.StimulusColumn .Log'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  directions: page.locator('.ExamFrame__head .TextButton'),
  panel: page.locator('.DirectionsPanel'),
  hide: page.locator('.Timer > .Pill'),
  popover: page.locator('.Navigator__popover'),
});
type View = ReturnType<typeof view>;

async function ready(page: Page) {
  await expect(page.locator('.SplitPanes')).toBeVisible();
  await expect(page.locator('.StimulusColumn .Log')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

async function openSplit(page: Page, appUrl: string, viewport: Viewport = SHELL, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, index: SET_FIRST, ...sitting }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await ready(page);
  // Start with the pointer over the header, so no pane is pointed at until a test moves it.
  await page.mouse.move(5, 5);
  return view(page);
}

async function primary(page: Page): Promise<Modifier> {
  const reported = await page.evaluate(() => ({ platform: navigator.platform, userAgentData: { platform: (navigator as Navigator & { userAgentData?: { platform?: string } }).userAgentData?.platform } }));
  return platformOf(reported) === 'mac' ? 'Meta' : 'Control';
}
const toggle = async (page: Page) => pressCode(page, 'KeyL', [await primary(page)]);
const prefix = (page: Page) => pressCode(page, 'Comma', ['Control']);
const savedSwitch = (page: Page) => expect.poll(async () => (await storedRecord(page, ID))?.attempt?.prefs.lineReader, { timeout: 2_000 });
/** The band's centre, measured from the top of a box. */
const bandCentre = async (v: View, from: Box) => { const band = await measure(v.band); return band.y + band.height / 2 - from.y; };
const bandTop = async (v: View) => (await measure(v.band)).y;
/** Clip screenshots compared byte for byte: what is drawn there does not change. */
const capture = (page: Page, box: Box) => page.screenshot({ clip: box, animations: 'disabled', caret: 'hide' });

test.describe('line reader over the split panes (DEC-53, #79)', () => {
  test('dims the stimulus pane alone, exactly over its scroll region, and none of the fixed controls', {
    tag: ['@DEC-53', '@UI-LNR-03', '@UI-LNR-01', '@UI-SPLIT-05', '@UI-FRAME-01'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl);
    const [header, footer, hitArea] = await Promise.all([v.header, v.footer, v.divider].map(measure));
    // The divider's rule and grip, inside its 16 px hit area: the hit area's edge pixels meet the panes' fractional
    // edges, which an engine may blend with whatever the pane draws.
    const divider = { ...hitArea, x: hitArea.x + 2, width: hitArea.width - 4 };
    const before = await Promise.all([header, footer, divider].map(box => capture(page, box)));
    await expect(v.masks).toHaveCount(0);
    await toggle(page);
    await savedSwitch(page).toBe(true);
    await checkRequirement('DEC-53', async () => {
      await expect(v.masks, 'one mask at a time').toHaveCount(1);
      await expect(v.leftMask, 'the stimulus pane is the active pane until another is pointed at or focused').toHaveCount(1);
      await expect(v.contentOverlay, 'the content band draws no mask of its own over a split').toHaveCount(0);
      const [mask, left] = await Promise.all([v.leftMask, v.left].map(measure));
      sameBox(mask, left, 'the mask covers the stimulus scroll region exactly');
      expect(Math.abs(await bandCentre(v, left) - left.height / 2), 'the band starts centred in the pane').toBeLessThanOrEqual(1);
      for (const [what, box] of [['header', header], ['footer', footer], ['divider', hitArea], ['question pane', await measure(v.right)]] as const)
        expect(intersects(mask, box), `the mask stays off the ${what}`).toBe(false);
    });
    await expectBox(v.band, 'UI-LNR-03');
    await checkRequirement('UI-FRAME-01', async () => {
      const after = await Promise.all([header, footer, divider].map(box => capture(page, box)));
      for (const [index, what] of ['header', 'footer', 'divider'].entries())
        expect(after[index].equals(before[index]), `the ${what} is drawn exactly as with the reader off`).toBe(true);
    });
    await shot('split-stimulus-on', 'viewport');
  });

  test('the band follows the pointer and focus into either pane, and clicks reach the choices under it', {
    tag: ['@UI-LNR-04', '@DEC-53'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl);
    await toggle(page);
    const [left, rightPane] = await Promise.all([v.left, v.right].map(measure));
    await checkRequirement('UI-LNR-04', async () => {
      // One move into the question pane makes it active and puts the band on the pointer at once.
      await page.mouse.move(rightPane.x + rightPane.width / 2, rightPane.y + 250);
      await expect(v.rightMask).toHaveCount(1);
      await expect(v.leftMask).toHaveCount(0);
      await expect.poll(() => bandCentre(v, rightPane)).toBeCloseTo(250, 0);
      sameBox(await measure(v.rightMask), rightPane, 'the mask covers the question scroll region exactly');
      await page.mouse.move(rightPane.x + rightPane.width / 2, rightPane.y + 320);
      await expect.poll(() => bandCentre(v, rightPane)).toBeCloseTo(320, 0);
      await page.mouse.move(left.x + left.width / 2, left.y + 150);
      await expect(v.leftMask).toHaveCount(1);
      await expect(v.rightMask).toHaveCount(0);
      await expect.poll(() => bandCentre(v, left)).toBeCloseTo(150, 0);
    });
    await shot('split-left-pointer', 'viewport');
    await checkRequirement('DEC-53', async () => {
      // Focus entering a pane makes it active; the band starts centred there.
      await page.mouse.move(5, 5);
      await v.right.focus();
      await expect(v.rightMask).toHaveCount(1);
      await expect.poll(() => bandCentre(v, rightPane)).toBeCloseTo(rightPane.height / 2, 0);
      const choice = await measure(v.choice('C'));
      await page.mouse.click(choice.x + choice.width / 2, choice.y + choice.height / 2);
      await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
      await expect.poll(async () => (await storedRecord(page, ID))!.attempt!.questions[10], { timeout: 2_000 }).toMatchObject({ selected: 'C' });
    });
    await shot('split-question-on', 'viewport');
  });

  test('Up and Down move the band in the focused pane and scroll it at the edges; choices and the divider keep their keys', {
    tag: ['@UI-LNR-04', '@DEC-53', '@DEC-39', '@DEC-33'],
  }, async ({ page, appUrl }) => {
    // The 960 × 540 floor: the fixture's question 10 is taller than its pane there, so the pane can scroll.
    const v = await openSplit(page, appUrl, { width: 960, height: 540 });
    const room = await v.right.evaluate(element => element.scrollHeight - element.clientHeight);
    expect(room, 'question 10 overflows its pane at the floor').toBeGreaterThan(44);
    await toggle(page);
    await v.right.focus();
    await expect(v.rightMask).toHaveCount(1);
    const pane = await measure(v.right);
    await checkRequirement('UI-LNR-04', async () => {
      const start = await bandTop(v);
      await page.keyboard.press('ArrowDown');
      await expect.poll(async () => await bandTop(v) - start).toBeCloseTo(22, 0);
      await page.keyboard.press('ArrowUp');
      await expect.poll(async () => await bandTop(v) - start).toBeCloseTo(0, 0);
      expect(await v.right.evaluate(element => element.scrollTop), 'the arrows moved the band, not the pane').toBe(0);
    });
    await checkRequirement('DEC-53', async () => {
      for (let press = 0; press < Math.ceil(pane.height / 22) + 2; press += 1) await page.keyboard.press('ArrowDown');
      expect(bottom(await measure(v.band)), 'the band rests on the bottom edge').toBeCloseTo(bottom(pane), 0);
      expect(await v.right.evaluate(element => element.scrollTop), 'and the pane scrolled to follow it').toBeGreaterThan(0);
      expect(await v.left.evaluate(element => element.scrollTop), 'the other pane did not move').toBe(0);
      for (let press = 0; press < Math.ceil((pane.height + room) / 22) + 2; press += 1) await page.keyboard.press('ArrowUp');
      expect(await bandTop(v)).toBeCloseTo(pane.y, 0);
      expect(await v.right.evaluate(element => element.scrollTop), 'back at the top of the pane').toBe(0);
      // Page Down is the browser's own scrolling and is left alone; the band keeps its place in the pane.
      const top = await bandTop(v);
      await page.keyboard.press('PageDown');
      await expect.poll(() => v.right.evaluate(element => element.scrollTop)).toBeGreaterThan(0);
      expect(await bandTop(v)).toBe(top);
      await v.right.evaluate(element => { element.scrollTop = 0; });
    });
    await checkRequirement('DEC-33', async () => {
      const top = await bandTop(v);
      await v.choice('A').focus();
      await page.keyboard.press('ArrowDown');
      await expect(v.choice('B')).toBeFocused();
      await page.keyboard.press('ArrowUp');
      await expect(v.choice('A')).toBeFocused();
      expect(await bandTop(v), 'the radio group keeps its arrow keys').toBe(top);
      expect((await storedRecord(page, ID))!.attempt!.questions[10].selected ?? null, 'and moving focus chose nothing').toBeNull();
    });
    await checkRequirement('DEC-39', async () => {
      const top = await bandTop(v);
      await v.divider.focus();
      await page.keyboard.press('ArrowLeft');
      await expect(v.divider).toHaveAttribute('aria-valuenow', '45');
      await page.keyboard.press('ArrowDown');
      await page.keyboard.press('ArrowUp');
      await expect(v.rightMask, 'focus on the divider leaves the active pane as it was').toHaveCount(1);
      expect(await bandTop(v), 'the divider keeps its keys').toBe(top);
      await page.keyboard.press('Enter');
      await expect(v.divider).toHaveAttribute('aria-valuenow', '50');
    });
    await checkRequirement('UI-LNR-04', async () => {
      await v.left.focus();
      await expect(v.leftMask).toHaveCount(1);
      const left = await measure(v.left);
      await expect.poll(() => bandCentre(v, left)).toBeCloseTo(left.height / 2, 0);
      const start = await bandTop(v);
      await page.keyboard.press('ArrowDown');
      await expect.poll(async () => await bandTop(v) - start).toBeCloseTo(22, 0);
    });
  });

  test('keeps its pane and place through the set, and hands over to the content band on a single question', {
    tag: ['@DEC-53', '@UI-SPLIT-07', '@DEC-40', '@UI-LNR-01'],
  }, async ({ page, appUrl }) => {
    const v = await openSplit(page, appUrl);
    await toggle(page);
    const left = await measure(v.left);
    await page.mouse.move(left.x + 80, left.y + 140);
    await expect.poll(() => bandCentre(v, left)).toBeCloseTo(140, 0);
    const top = await bandTop(v);
    await checkRequirement('UI-SPLIT-07', async () => {
      await v.next.click();
      await expect(v.position).toHaveText(`Question 11 of ${PACK.section1.questions.length}`);
      await expect(v.leftMask, 'the stimulus pane is the same pane for the whole set').toHaveCount(1);
      expect(await bandTop(v), 'and the band is where the student left it').toBeCloseTo(top, 0);
    });
    await checkRequirement('DEC-53', async () => {
      await v.right.focus();
      await expect(v.rightMask).toHaveCount(1);
      await v.next.click();
      await expect(v.position).toHaveText(`Question 12 of ${PACK.section1.questions.length}`);
      await expect(v.split).toHaveCount(0);
      await expect(v.masks).toHaveCount(1);
      await expect(v.contentOverlay, 'a single question is dimmed over the content band').toHaveCount(1);
      sameBox(await measure(v.masks), await measure(v.content), 'the mask covers the content band exactly');
      await v.back.click();
      await ready(page);
      await expect(v.masks).toHaveCount(1);
      await expect(v.contentOverlay).toHaveCount(0);
      await savedSwitch(page).toBe(true);
    });
    await checkRequirement('UI-LNR-01', async () => {
      await page.reload();
      await resumeFromHome(page, ID);
      await ready(page);
      await expect(v.leftMask, 'a reload finds the switch on, in the first pane').toHaveCount(1);
      const after = await measure(v.left);
      await expect.poll(() => bandCentre(v, after)).toBeCloseTo(after.height / 2, 0);
    });
  });

  test('the directions panel and the navigator stay above the mask, and Escape after the prefix only cancels it', {
    tag: ['@DEC-53', '@DEC-21', '@DEC-43', '@DEC-64'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openSplit(page, appUrl);
    await toggle(page);
    await checkRequirement('DEC-21', async () => {
      await v.directions.click();
      await expect(v.panel).toBeVisible();
      await expect(v.masks, 'the mask stays drawn under the panel').toHaveCount(1);
      // The panel's opaque inside: its rounded corners and shadow show what lies under them, the mask included.
      const panel = await measure(page.locator('.DirectionsPanel__text'));
      const on = await capture(page, panel);
      await shot('split-directions-on', 'viewport');
      await toggle(page);
      await expect(v.masks).toHaveCount(0);
      expect((await capture(page, panel)).equals(on), 'the panel is drawn above the mask, the same with the reader on or off').toBe(true);
      await toggle(page);
      await expect(v.masks).toHaveCount(1);
    });
    await checkRequirement('DEC-64', async () => {
      await prefix(page);
      await pressCode(page, 'Escape');
      await expect(v.panel, 'Escape after the prefix cancels the prefix and nothing else').toBeVisible();
      await pressCode(page, 'KeyL');
      await expect(v.masks, 'and the prefix is gone').toHaveCount(1);
      await pressCode(page, 'Escape');
      await expect(v.panel).toHaveCount(0);
    });
    await checkRequirement('DEC-43', async () => {
      await v.position.click();
      await expect(v.popover).toBeVisible();
      const popover = await measure(page.locator('.Navigator'));
      const on = await capture(page, popover);
      await toggle(page);
      await expect(v.masks).toHaveCount(0);
      expect((await capture(page, popover)).equals(on), 'the navigator is drawn above the mask').toBe(true);
      await toggle(page);
      await prefix(page);
      await pressCode(page, 'Escape');
      await expect(v.popover, 'Escape after the prefix leaves the navigator open').toBeVisible();
      await pressCode(page, 'Escape');
      await expect(v.popover).toHaveCount(0);
      await expect(v.masks).toHaveCount(1);
    });
  });

  test('a typing field and a modal dialog keep their keys: no toggle, no band move', {
    tag: ['@DEC-53', '@UI-KEY-11', '@DEC-64'],
  }, async ({ page, appUrl }) => {
    const v = await openSplit(page, appUrl);
    await toggle(page);
    await v.left.focus();
    await checkRequirement('DEC-53', async () => {
      // No screen of this build draws a typing field (B3.5), so the test puts one in the stimulus pane.
      await page.evaluate(() => {
        const field = document.createElement('input');
        field.id = 'test-field';
        document.querySelector('.StimulusColumn')!.append(field);
      });
      const top = await bandTop(v);
      await page.locator('#test-field').focus();
      await page.keyboard.press('ArrowDown');
      expect(await bandTop(v), 'a typing field keeps its arrow keys').toBe(top);
      await toggle(page);
      await expect(v.masks, 'and its editing chords').toHaveCount(1);
      await prefix(page);
      await pressCode(page, 'KeyL');
      await expect(v.masks, 'the fallback is not run from a typing field').toHaveCount(1);
    });
    await checkRequirement('UI-KEY-11', async () => {
      await v.left.focus();
      // No modal dialog is built yet (B2.5, B3.3), so the test adds one; focus stays in the pane behind it.
      await page.evaluate(() => {
        const modal = document.createElement('div');
        modal.setAttribute('role', 'dialog');
        modal.setAttribute('aria-modal', 'true');
        modal.id = 'test-modal';
        document.body.append(modal);
      });
      const top = await bandTop(v);
      await page.keyboard.press('ArrowDown');
      expect(await bandTop(v), 'nothing behind a modal moves the band').toBe(top);
      await toggle(page);
      await prefix(page);
      await pressCode(page, 'KeyL');
      await expect(v.masks, 'nothing behind a modal toggles it').toHaveCount(1);
      await page.evaluate(() => document.getElementById('test-modal')!.remove());
      await toggle(page);
      await expect(v.masks).toHaveCount(0);
      await savedSwitch(page).toBe(false);
    });
  });

  test('the primary chord and the fallback toggle it once when held, and a prefix swallows the next chord', {
    tag: ['@UI-KEY-11', '@UI-KEY-19', '@DEC-64', '@UI-KEY-04', '@UI-KEY-05'],
  }, async ({ page, appUrl }) => {
    const v = await openSplit(page, appUrl);
    const modifier = await primary(page);
    await checkRequirement('UI-KEY-11', async () => {
      await page.keyboard.down(modifier);
      for (let press = 0; press < 3; press += 1) await page.keyboard.down('KeyL'); // the key held: two repeats
      await page.keyboard.up('KeyL');
      await page.keyboard.up(modifier);
      await expect(v.masks, 'a held chord toggles once').toHaveCount(1);
      await savedSwitch(page).toBe(true);
    });
    await checkRequirement('UI-KEY-19', async () => {
      await page.keyboard.down('Control');
      for (let press = 0; press < 3; press += 1) await page.keyboard.down('Comma'); // the prefix held: two repeats
      await page.keyboard.up('Comma');
      await page.keyboard.up('Control');
      await pressCode(page, 'KeyL');
      await expect(v.masks, 'a held prefix stays one prefix').toHaveCount(0);
      await savedSwitch(page).toBe(false);
      await prefix(page);
      await page.keyboard.down('KeyL');
      await page.keyboard.down('KeyL');
      await page.keyboard.up('KeyL');
      await expect(v.masks, 'a held second key runs once').toHaveCount(1);
    });
    await checkRequirement('DEC-64', async () => {
      await prefix(page);
      await pressCode(page, 'KeyL', [modifier]);
      await expect(v.masks, 'a chord as the second key is consumed, not run').toHaveCount(1);
      const mac = await pagePlatform(page) === 'mac';
      const directionsChord: Modifier[] = mac ? ['Meta', 'Control', 'Shift'] : ['Control', 'Alt', 'Shift'];
      await prefix(page);
      await pressCode(page, 'KeyD', directionsChord);
      await expect(v.panel, 'the directions chord after the prefix is consumed').toHaveCount(0);
      await prefix(page);
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(v.hide, 'the timer chord after the prefix is consumed').toHaveText(text.hideTimer);
      // Without the prefix both chords still work, and with the reader on.
      await pressCode(page, 'KeyD', directionsChord);
      await expect(v.panel).toBeVisible();
      await pressCode(page, 'KeyD', directionsChord);
      await expect(v.panel).toHaveCount(0);
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(v.hide).toHaveText(text.showTimer);
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(v.hide).toHaveText(text.hideTimer);
      await expect(v.masks).toHaveCount(1);
    });
  });
});

/**
 * Zoom (DEC-02, ADR 0001 section 13): a window at zoom z shows a CSS viewport 1/z of its size at device scale z. The
 * two windows are the flow reference 1920×1080 and the default window 1280×768 of ADR 0002 section 5. Below the
 * 960×540 floor the frame keeps that size and the window scrolls to it.
 */
const WINDOWS = [{ width: 1920, height: 1080 }, { width: 1280, height: 768 }] as const;
const ZOOMS = [0.8, 1.25, 1.5, 2] as const;
const FLOOR = { width: 960, height: 540 };

async function openZoomed(browser: Browser, appUrl: string, host: Viewport, zoom: number) {
  const viewport = { width: Math.round(host.width / zoom), height: Math.round(host.height / zoom) };
  const context = await browser.newContext({ viewport, deviceScaleFactor: zoom });
  const page = await context.newPage();
  await seedSitting(page, sittingRecord({ id: ID, index: SET_FIRST }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await ready(page);
  expect(await page.evaluate(() => window.devicePixelRatio), 'the device scale of the zoom level').toBeCloseTo(zoom, 5);
  return { context, page, viewport, v: view(page) };
}

/**
 * The element with focus: a name for messages, its box, whether it was seen before in this walk (each one is marked),
 * whether any or all of it is inside the window, and whether it lies in a reading pane.
 */
const focused = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement | null;
  if (!element || element === document.body) return null;
  const box = element.getBoundingClientRect();
  const seen = element.hasAttribute('data-test-tabbed');
  element.setAttribute('data-test-tabbed', '');
  // Tab can move the mask between panes. Measure it in the same layout as the focused control.
  const masks = Array.from(document.querySelectorAll('.LineReader'), mask => {
    const { x, y, width, height } = mask.getBoundingClientRect();
    return { x, y, width, height };
  });
  return {
    masks,
    name: `${element.tagName.toLowerCase()}.${element.className} "${(element.getAttribute('aria-label') ?? element.textContent ?? '').slice(0, 24)}"`,
    box: { x: box.x, y: box.y, width: box.width, height: box.height }, seen,
    window: { width: innerWidth, height: innerHeight },
    inWindow: box.right > 0 && box.bottom > 0 && box.left < innerWidth && box.top < innerHeight,
    whole: box.left >= -0.5 && box.top >= -0.5 && box.right <= innerWidth + 0.5 && box.bottom <= innerHeight + 0.5,
    reading: !!element.closest('.SplitPanes__stage'),
  };
});

for (const host of WINDOWS) {
  for (const zoom of ZOOMS) {
    const label = `${Math.round(zoom * 100)}% of ${name(host)}`;
    test(`at ${label} the mask stays on the active pane, and focus and the band stay in the window`, {
      tag: ['@DEC-02', '@UI-ZM-02', '@DEC-53', '@UI-LNR-03', '@DEC-10'],
    }, async ({ browser, appUrl, shot }) => {
      const { context, page, viewport, v } = await openZoomed(browser, appUrl, host, zoom);
      try {
        const fits = viewport.width >= FLOOR.width && viewport.height >= FLOOR.height;
        await toggle(page);
        await expect(v.leftMask).toHaveCount(1);
        await expectBox(v.band, 'UI-LNR-03');
        await checkRequirement('DEC-53', async () => {
          const [mask, left, header, footer, divider] = await Promise.all([v.leftMask, v.left, v.header, v.footer, v.divider].map(measure));
          sameBox(mask, left, 'the mask covers the stimulus scroll region exactly');
          for (const [what, box] of [['header', header], ['footer', footer], ['divider', divider]] as const)
            expect(intersects(mask, box), `the mask stays off the ${what}`).toBe(false);
        });
        await checkRequirement('DEC-02', async () => {
          // Up and Down from the stimulus pane: the band stays in the pane and, below the floor, the window follows it.
          await v.left.focus();
          const left = await measure(v.left);
          for (let press = 0; press < Math.ceil(left.height / 22) + 2; press += 1) await page.keyboard.press('ArrowDown');
          const band = await measure(v.band);
          expect(bottom(band)).toBeCloseTo(bottom(await measure(v.left)), 0);
          await expect(v.band, 'the band moved by the keyboard is in the window').toBeInViewport({ ratio: 1 });
          for (let press = 0; press < Math.ceil(left.height / 22) + 2; press += 1) await page.keyboard.press('ArrowUp');
          await expect(v.band).toBeInViewport({ ratio: 1 });
        });
        await checkRequirement('DEC-10', async () => {
          // Tab from the top of the frame through every stop: each one is brought into the window when it takes focus,
          // and no stop outside the reading panes is ever under the mask.
          await v.root.evaluate(element => { element.scrollTo(0, 0); });
          await page.locator('.ExamFrame__title').evaluate(element => { (element as HTMLElement).tabIndex = -1; (element as HTMLElement).focus(); });
          let stops = 0;
          for (let press = 0; press < 40; press += 1) {
            await page.keyboard.press('Tab');
            const now = await focused(page);
            if (!now || now.seen) break;
            stops += 1;
            const where = `${now.name} at ${JSON.stringify(now.box)} in ${JSON.stringify(now.window)}`;
            expect(now.inWindow, `${where} is brought into the window`).toBe(true);
            if (now.box.width <= viewport.width && now.box.height <= viewport.height) expect(now.whole, `${where} is wholly in the window`).toBe(true);
            if (!now.reading) for (const mask of now.masks) {
              expect(mask.width, 'the mask has measurable width').toBeGreaterThan(0);
              expect(mask.height, 'the mask has measurable height').toBeGreaterThan(0);
              expect(intersects(mask, now.box), `${now.name} is not under the mask`).toBe(false);
            }
          }
          expect(stops, 'the frame, both panes and the divider take focus').toBeGreaterThanOrEqual(8);
        });
        if (!fits || zoom === 2) await shot(`split-zoom-${Math.round(zoom * 100)}-${name(host)}`, v.root);
      } finally { await context.close(); }
    });
  }
}
