import type { Browser, Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, measure, pressCode, type Box, type Modifier } from './harness.ts';
import { decodePng } from './support/png.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { platformOf } from '../src/shell/keys.ts';

/**
 * The line reader and zoom of #88 in the built app, over HTTP in both browsers (ADR 0002 section 7). The sitting is
 * written by the real engine and seeded into storage; the switch is read back from what the app saved. The mask's
 * values come from DEC-53 and its harness record (UI-LNR-03). Zoom is the host's page zoom (DEC-02), which no page
 * can press, so it is tested as ADR 0001 section 13 says: the effective CSS viewport of a window at that zoom, with
 * the matching device scale factor.
 */
const SHELL = { width: 1909, height: 951 } as const;
const PACK = questionPackage();
const indexOf = (number: number) => PACK.section1.questions.findIndex(question => question.number === number);
/** fx-full question 5 carries a log of five numbered rows; question 35 is long enough to scroll a short band. */
const LOG = indexOf(5);
const LONG = indexOf(35);
const ID = 'e2e-reader';
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

const view = (page: Page) => ({
  root: page.locator('.ExamFrame'),
  body: page.locator('.ExamFrame__body'),
  header: page.locator('.ExamFrame__header'),
  head: page.locator('.ExamFrame__head'),
  footer: page.locator('.ExamFrame__footer'),
  content: page.locator('.ExamFrame__content'),
  mask: page.locator('.LineReader'),
  band: page.locator('.LineReader__band'),
  choice: (letter: string) => page.locator(`.Choice[data-option="${letter}"]`),
  next: page.getByRole('button', { name: 'Next', exact: true }),
  back: page.getByRole('button', { name: 'Back', exact: true }),
  position: page.locator('.ExamFrame__foot .Pill--question'),
});

async function openQuestion(page: Page, appUrl: string, viewport: Viewport = SHELL, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, ...sitting }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return view(page);
}

/** The platform's line reader chord (UI-KEY-11): Cmd+L where the page reports a Mac, Ctrl+L elsewhere. */
async function readerModifier(page: Page): Promise<Modifier> {
  const reported = await page.evaluate(() => ({ platform: navigator.platform, userAgentData: { platform: (navigator as Navigator & { userAgentData?: { platform?: string } }).userAgentData?.platform } }));
  return platformOf(reported) === 'mac' ? 'Meta' : 'Control';
}
const toggle = async (page: Page) => pressCode(page, 'KeyL', [await readerModifier(page)]);
const savedSwitch = (page: Page) => expect.poll(async () => (await storedRecord(page, ID))?.attempt?.prefs.lineReader, { timeout: 2_000 });

const bottom = (box: Box) => box.y + box.height;
const right = (box: Box) => box.x + box.width;
const intersects = (a: Box, b: Box) => a.x < right(b) && b.x < right(a) && a.y < bottom(b) && b.y < bottom(a);
/** The colour drawn at a CSS point. */
async function pixel(page: Page, x: number, y: number): Promise<number[]> {
  const image = decodePng(await page.screenshot({ clip: { x: Math.round(x), y: Math.round(y), width: 1, height: 1 }, animations: 'disabled', caret: 'hide' }));
  return image.pixel(0, 0).slice(0, 3);
}
const near = (actual: number[], expected: number[], tolerance = 2) => actual.every((channel, index) => Math.abs(channel - expected[index]) <= tolerance);
/** 30% black over a colour (DEC-53). */
const dimmed = (colour: number[]) => colour.map(channel => channel * 0.7);
const WHITE = [255, 255, 255];
const CHIP = [0xee, 0xee, 0xee];

test.describe('line reader (UI-LNR-01, DEC-53)', () => {
  test('is off by default, toggles by its shortcut and is saved with the sitting', {
    tag: ['@UI-LNR-01', '@UI-KEY-11', '@DEC-53', '@UI-LNR-03'],
  }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl);
    await checkRequirement('UI-LNR-01', async () => {
      await expect(v.mask).toHaveCount(0);
      expect((await storedRecord(page, ID))!.attempt!.prefs.lineReader, 'off when the attempt starts').toBe(false);
    });
    await checkRequirement('UI-KEY-11', async () => {
      await toggle(page);
      await expect(v.mask).toBeVisible();
      await savedSwitch(page).toBe(true);
    });
    await expectBox(v.band, 'UI-LNR-03');
    await checkRequirement('DEC-53', async () => {
      const [band, content, mask] = await Promise.all([v.band, v.content, v.mask].map(measure));
      expect(Math.abs(band.y + band.height / 2 - (content.y + content.height / 2)), 'the band starts centred in the pane').toBeLessThanOrEqual(1);
      expect(mask, 'the mask covers the reading pane exactly').toEqual(content);
    });
    const stem = await measure(page.locator('.QuestionPane__stem'));
    await page.mouse.move(stem.x + 20, stem.y + 11);
    await expect.poll(async () => intersects(await measure(v.band), stem)).toBe(true);
    await shot('stem-on', 'viewport');
    await toggle(page);
    await expect(v.mask).toHaveCount(0);
    await savedSwitch(page).toBe(false);
  });

  test('stays on through Next and Back and a reload, and a new sitting starts off', { tag: ['@UI-LNR-01', '@DEC-53'] }, async ({ page, appUrl, browser }) => {
    const v = await openQuestion(page, appUrl);
    await toggle(page);
    await v.next.click();
    await expect(v.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    await expect(v.mask).toBeVisible();
    await v.back.click();
    await expect(v.mask).toBeVisible();
    await savedSwitch(page).toBe(true);
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(page.locator('.QuestionPane')).toBeVisible();
    await checkRequirement('DEC-53', async () => {
      await expect(v.mask, 'the switch is part of the attempt').toBeVisible();
      const [band, content] = await Promise.all([v.band, v.content].map(measure));
      expect(Math.abs(band.y + band.height / 2 - (content.y + content.height / 2)), 'a reload starts the band centred again').toBeLessThanOrEqual(1);
    });
    const context = await browser.newContext({ viewport: SHELL, deviceScaleFactor: 1 });
    try {
      const other = await context.newPage();
      await seedSitting(other, sittingRecord({ id: 'e2e-reader-other' }));
      await other.goto(appUrl);
      await resumeFromHome(other, 'e2e-reader-other');
      await expect(other.locator('.QuestionPane')).toBeVisible();
      await checkRequirement('UI-LNR-01', () => expect(other.locator('.LineReader'), 'another sitting starts off').toHaveCount(0));
    } finally { await context.close(); }
  });

  test('dims the pane by 30% outside a clear band and never covers the header or footer', { tag: ['@DEC-53', '@UI-LNR-03', '@UI-FRAME-01'] }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await page.mouse.move(5, 5);
    const header = await measure(v.header), footer = await measure(v.footer);
    const before = await Promise.all([page.screenshot({ clip: header }), page.screenshot({ clip: footer })]);
    await toggle(page);
    await expect(v.mask).toBeVisible();
    await checkRequirement('DEC-53', async () => {
      const [band, content, mask] = await Promise.all([v.band, v.content, v.mask].map(measure));
      expect(mask.y, 'the mask starts under the header').toBeGreaterThanOrEqual(bottom(header) - 0.5);
      expect(bottom(mask), 'the mask ends above the footer').toBeLessThanOrEqual(footer.y + 0.5);
      // White page in the margin beside the column: dimmed above and below the band, clear inside it.
      const x = content.x + 20;
      expect(near(await pixel(page, x, band.y + band.height / 2), WHITE), 'clear inside the band').toBe(true);
      expect(near(await pixel(page, x, content.y + 10), dimmed(WHITE)), 'dimmed above the band').toBe(true);
      expect(near(await pixel(page, x, bottom(content) - 10), dimmed(WHITE)), 'dimmed below the band').toBe(true);
      expect(await v.mask.evaluate(element => getComputedStyle(element).pointerEvents)).toBe('none');
      expect(await v.mask.getAttribute('aria-hidden')).toBe('true');
    });
    await checkRequirement('UI-FRAME-01', async () => {
      const after = await Promise.all([page.screenshot({ clip: header }), page.screenshot({ clip: footer })]);
      expect(after[0].equals(before[0]), 'the header is drawn exactly as with the reader off').toBe(true);
      expect(after[1].equals(before[1]), 'the footer is drawn exactly as with the reader off').toBe(true);
    });
  });

  test('follows the pointer and passes clicks through to the choices', { tag: ['@UI-LNR-04', '@DEC-53'] }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await toggle(page);
    const content = await measure(v.content);
    await checkRequirement('UI-LNR-04', async () => {
      await page.mouse.move(content.x + 300, content.y + 300);
      await expect.poll(async () => { const band = await measure(v.band); return band.y + band.height / 2 - content.y; }).toBeCloseTo(300, 0);
      await page.mouse.move(content.x + 300, content.y + 4);
      await expect.poll(async () => (await measure(v.band)).y, 'stops at the top edge').toBeCloseTo(content.y, 0);
      await page.mouse.move(content.x + 300, bottom(content) - 2);
      await expect.poll(async () => bottom(await measure(v.band)), 'stops at the bottom edge').toBeCloseTo(bottom(content), 0);
    });
    await checkRequirement('DEC-53', async () => {
      const choice = await measure(v.choice('C'));
      await page.mouse.click(choice.x + choice.width / 2, choice.y + choice.height / 2);
      await expect(v.choice('C')).toHaveAttribute('aria-checked', 'true');
      await expect.poll(async () => (await storedRecord(page, ID))!.attempt!.questions[1], { timeout: 2_000 }).toMatchObject({ selected: 'C' });
    });
  });

  test('moves 22 px per Up or Down in the pane and leaves the arrows to the choices', { tag: ['@UI-LNR-04', '@DEC-53'] }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await toggle(page);
    await v.content.focus();
    const start = (await measure(v.band)).y;
    await checkRequirement('UI-LNR-04', async () => {
      await page.keyboard.press('ArrowDown');
      await expect.poll(async () => (await measure(v.band)).y - start).toBeCloseTo(22, 0);
      await page.keyboard.press('ArrowDown');
      await page.keyboard.press('ArrowUp');
      await expect.poll(async () => (await measure(v.band)).y - start).toBeCloseTo(22, 0);
      expect(await v.content.evaluate(element => element.scrollTop), 'the arrows moved the band, not the pane').toBe(0);
    });
    await checkRequirement('DEC-53', async () => {
      const before = (await measure(v.band)).y;
      await v.choice('A').focus();
      await page.keyboard.press('ArrowDown');
      await expect(v.choice('B')).toBeFocused();
      expect((await measure(v.band)).y, 'a radio group keeps its arrow keys').toBe(before);
    });
  });

  test('scrolls the pane when the band reaches its edge', { tag: ['@DEC-53'] }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl, { width: 1280, height: 600 }, { index: LONG });
    const room = await v.content.evaluate(element => element.scrollHeight - element.clientHeight);
    expect(room, 'question 35 overflows a 600 px window').toBeGreaterThan(44);
    await toggle(page);
    await v.content.focus();
    const content = await measure(v.content);
    await checkRequirement('DEC-53', async () => {
      for (let press = 0; press < Math.ceil(content.height / 22) + 2; press += 1) await page.keyboard.press('ArrowDown');
      expect(bottom(await measure(v.band)), 'the band rests on the bottom edge').toBeCloseTo(bottom(content), 0);
      expect(await v.content.evaluate(element => element.scrollTop), 'and the pane scrolled to follow it').toBeGreaterThan(0);
      for (let press = 0; press < Math.ceil((content.height + room) / 22) + 2; press += 1) await page.keyboard.press('ArrowUp');
      expect((await measure(v.band)).y).toBeCloseTo(content.y, 0);
      expect(await v.content.evaluate(element => element.scrollTop), 'back at the top of the pane').toBe(0);
    });
  });

  test('works over a log and keeps its row numbers clear in the band', { tag: ['@DEC-53', '@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
    const v = await openQuestion(page, appUrl, SHELL, { index: LOG });
    const rows = page.locator('.QuestionPane__stimulus .Log__row');
    await expect(rows).toHaveCount(5);
    await toggle(page);
    const gutter = (row: number) => rows.nth(row).locator('.Log__n');
    const first = await measure(gutter(0));
    await page.mouse.move(first.x + first.width + 200, first.y + 11);
    await checkRequirement('DEC-53', async () => {
      await expect.poll(async () => { const band = await measure(v.band); return band.y <= first.y && bottom(band) >= first.y + 22; }).toBe(true);
      // The gutter's grey behind row 1 is clear, and its number is drawn there; the last row's gutter is dimmed.
      expect(near(await pixel(page, first.x + 2, first.y + 11), CHIP), 'row 1 gutter is clear').toBe(true);
      expect(await gutter(0).evaluate(element => getComputedStyle(element, '::before').content)).toBe('"1"');
      const last = await measure(gutter(4));
      expect(last.y, 'row 5 lies outside the band').toBeGreaterThan(bottom(await measure(v.band)));
      expect(near(await pixel(page, last.x + 2, last.y + 11), dimmed(CHIP)), 'row 5 gutter is dimmed').toBe(true);
    });
    await shot('log-on', 'viewport');
    // A focused log takes Left and Right. Up and Down still belong to the reader.
    const box = page.locator('.QuestionPane__stimulus .Log__rows');
    await expect(box).toHaveAttribute('tabindex', '0');
    await box.press('ArrowRight');
    // Wait for native scrolling to settle before reversing it. Engines need not use equal steps.
    const offset = () => box.evaluate(node => node.scrollLeft);
    let right = 0;
    await expect.poll(async () => {
      right = await offset();
      await page.waitForTimeout(150);
      return right > 0 && await offset() === right;
    }).toBe(true);
    const bandTop = (await measure(v.band)).y;
    await page.keyboard.press('ArrowDown');
    await expect.poll(async () => (await measure(v.band)).y - bandTop).toBeCloseTo(22, 0);
    await page.keyboard.press('ArrowLeft');
    await expect.poll(offset).toBeLessThan(right);
    if (await offset() > 0) await page.keyboard.press('ArrowLeft');
    await expect.poll(offset).toBe(0);
    // The 200-character record on Q5 stays on one line through the full horizontal range.
    for (const viewport of [{ width: 1280, height: 800 }, { width: 960, height: 540 }]) {
      await page.setViewportSize(viewport);
      await box.evaluate(node => { node.scrollLeft = 0; });
      const text = rows.nth(1).locator('.Log__text');
      const before = await measure(text);
      const number = await measure(gutter(1));
      await checkRequirement('UI-SPLIT-08', async () => {
        const travel = await box.evaluate(node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft; });
        expect(travel).toBeGreaterThan(0);
        expect(before.x - (await measure(text)).x).toBeCloseTo(travel, 0);
        expect(await measure(gutter(1))).toEqual(number);
        expect(await v.content.evaluate(node => node.scrollWidth <= node.clientWidth)).toBe(true);
        await expectNoHorizontalOverflow(page);
      });
      await shot(`log-scrolled-${name(viewport)}`, 'viewport');
    }
    const second = await measure(gutter(1));
    await page.mouse.move(second.x + second.width + 200, second.y + 11);
    await checkRequirement('DEC-41', async () => {
      await expect.poll(async () => (await measure(v.band)).y <= second.y).toBe(true);
      const line = await gutter(1).evaluate(element => {
        const style = getComputedStyle(element);
        return { y: element.getBoundingClientRect().y + Number.parseFloat(style.paddingTop), height: Number.parseFloat(style.lineHeight) };
      });
      const [band, row] = [await measure(v.band), await measure(rows.nth(1))];
      expect(row.height, 'row 2 occupies one line').toBe(line.height);
      expect(line.y >= band.y && line.y + line.height <= bottom(band), 'its number sits inside the band').toBe(true);
      expect(near(await pixel(page, second.x + 2, line.y + line.height / 2), CHIP), 'on a clear gutter').toBe(true);
    });
    await shot('log-scrolled-row-on', 'viewport');
  });

  test('the fallback sequence toggles it and nothing acts behind a modal or from a typing field', { tag: ['@DEC-64', '@UI-KEY-19', '@UI-KEY-11'] }, async ({ page, appUrl }) => {
    const v = await openQuestion(page, appUrl);
    await checkRequirement('UI-KEY-19', async () => {
      await page.keyboard.down('Control');
      await page.keyboard.down('Comma');
      await page.keyboard.down('Comma');
      await page.keyboard.up('Comma');
      await page.keyboard.up('Control');
      await pressCode(page, 'KeyL');
      await expect(v.mask).toBeVisible();
    });
    await checkRequirement('DEC-64', async () => {
      await pressCode(page, 'Comma', ['Control']);
      await pressCode(page, 'KeyQ');
      await pressCode(page, 'KeyL');
      await expect(v.mask, 'an unknown second key is consumed and L alone does nothing').toBeVisible();
      await pressCode(page, 'Comma', ['Control']);
      await pressCode(page, 'Escape');
      await pressCode(page, 'KeyL');
      await expect(v.mask, 'Escape cancels the prefix').toBeVisible();
      await pressCode(page, 'Comma', ['Control']);
      await pressCode(page, 'KeyL');
      await expect(v.mask).toHaveCount(0);
    });
    // No modal dialog or typing field is built yet (B2.5, B3.5), so the test adds one to the page.
    await checkRequirement('UI-KEY-11', async () => {
      await page.evaluate(() => {
        const modal = document.createElement('div');
        modal.setAttribute('role', 'dialog');
        modal.setAttribute('aria-modal', 'true');
        modal.id = 'test-modal';
        document.body.append(modal);
      });
      await toggle(page);
      await pressCode(page, 'Comma', ['Control']);
      await pressCode(page, 'KeyL');
      await expect(v.mask, 'nothing acts behind a modal').toHaveCount(0);
      await page.evaluate(() => document.getElementById('test-modal')!.remove());
      await page.evaluate(() => {
        const field = document.createElement('input');
        field.id = 'test-field';
        document.querySelector('.QuestionPane')!.append(field);
      });
      await page.locator('#test-field').focus();
      await toggle(page);
      await expect(v.mask, 'a typing field keeps its keys').toHaveCount(0);
      await v.content.focus();
      await toggle(page);
      await expect(v.mask).toBeVisible();
      const before = (await measure(v.band)).y;
      await page.locator('#test-field').focus();
      await page.keyboard.press('ArrowDown');
      expect((await measure(v.band)).y, 'a typing field keeps its arrow keys').toBe(before);
    });
  });

  test('leaves the zoom keys to the host (DEC-02)', { tag: ['@DEC-02', '@UI-KEY-12', '@UI-ZM-01'] }, async ({ page, appUrl }) => {
    await openQuestion(page, appUrl);
    const modifier = await readerModifier(page);
    await page.evaluate(() => {
      const seen: boolean[] = [];
      (window as unknown as { zoomKeys: boolean[] }).zoomKeys = seen;
      window.addEventListener('keydown', event => { seen.push(event.defaultPrevented); });
    });
    await checkRequirement('UI-KEY-12', async () => {
      for (const code of ['Equal', 'Minus', 'Digit0', 'NumpadAdd', 'NumpadSubtract', 'Numpad0']) await pressCode(page, code, [modifier]);
      await pressCode(page, 'Equal', [modifier, 'Shift']);
      const seen = await page.evaluate(() => (window as unknown as { zoomKeys: boolean[] }).zoomKeys);
      expect(seen.length).toBeGreaterThanOrEqual(7);
      await checkRequirement('UI-ZM-01', async () => {
        expect(seen.every(prevented => !prevented), 'no zoom key is consumed by the page').toBe(true);
      });
    });
  });
});

/**
 * Zoom (DEC-02, UI-ZM-02, ADR 0001 section 13): a window at zoom z shows a CSS viewport 1/z of its size at device
 * scale z. The two windows are the flow reference 1920×1080 and the default window 1280×768 of ADR 0002 section 5.
 * Below the 960×540 floor (1280×768 at 150% and 200%) the frame keeps that size and the window scrolls to it.
 * Screenshots are of that page's fixed frame root, which is exactly its window at the zoom's device scale.
 */
const WINDOWS = [{ width: 1920, height: 1080 }, { width: 1280, height: 768 }] as const;
const ZOOMS = [0.8, 1.25, 1.5, 2] as const;
const FLOOR = { width: 960, height: 540 };

async function openZoomed(browser: Browser, appUrl: string, host: Viewport, zoom: number, sitting: SittingOptions = {}) {
  const viewport = { width: Math.round(host.width / zoom), height: Math.round(host.height / zoom) };
  const context = await browser.newContext({ viewport, deviceScaleFactor: zoom });
  const page = await context.newPage();
  await seedSitting(page, sittingRecord({ id: ID, ...sitting }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  const [width, height, ratio] = await page.evaluate(() => [window.innerWidth, window.innerHeight, window.devicePixelRatio]);
  expect([width, height]).toEqual([viewport.width, viewport.height]);
  expect(ratio, 'the device scale of the zoom level').toBeCloseTo(zoom, 5);
  return { context, page, viewport, v: view(page) };
}

const controls = (page: Page): [string, Locator, 'head' | 'foot'][] => [
  ['title', page.locator('.ExamFrame__title'), 'head'], ['Directions', page.locator('.ExamFrame__head .TextButton'), 'head'],
  ['timer', page.locator('.Timer__digits'), 'head'], ['Hide', page.locator('.Timer > .Pill'), 'head'],
  ['Annotate', page.locator('.ExamFrame__tool--annotate .ToolButton'), 'head'], ['More', page.locator('.ExamFrame__tool--more .ToolButton'), 'head'],
  ['name', page.locator('.ExamFrame__name'), 'foot'], ['question pill', page.locator('.ExamFrame__foot .Pill--question'), 'foot'],
  ['Back', page.getByRole('button', { name: 'Back', exact: true }), 'foot'], ['Next', page.getByRole('button', { name: 'Next', exact: true }), 'foot'],
];

test('question navigation preserves the simulated window zoom without saving it', {
  tag: ['@DEC-03', '@UI-ZM-03'],
}, async ({ browser, appUrl }) => {
  const { context, page, v } = await openZoomed(browser, appUrl, WINDOWS[0], 1.25);
  try {
    const frame = await measure(v.body);
    await v.next.click();
    await expect(v.position).toHaveText(`Question 2 of ${PACK.section1.questions.length}`);
    await checkRequirement('UI-ZM-03', async () => {
      expect(await measure(v.body)).toEqual(frame);
      expect(await page.evaluate(() => window.devicePixelRatio)).toBeCloseTo(1.25, 5);
    });
    await checkRequirement('DEC-03', async () => {
      const record = await storedRecord(page, ID);
      expect(record?.attempt?.prefs).toBeDefined();
      expect(record!.attempt!.prefs).not.toHaveProperty('zoom');
    });
  } finally { await context.close(); }
});

for (const host of WINDOWS) {
  for (const zoom of ZOOMS) {
    const label = `${Math.round(zoom * 100)}% of ${name(host)}`;
    test(`at ${label} no header or footer control is clipped or overlapping, and the content alone scrolls`, {
      tag: ['@DEC-02', '@UI-ZM-02', '@UI-FRAME-09', '@UI-FRAME-01', '@UI-FRAME-05'],
    }, async ({ browser, appUrl, shot }) => {
      const { context, page, viewport, v } = await openZoomed(browser, appUrl, host, zoom, { index: LONG });
      try {
        const fits = viewport.width >= FLOOR.width && viewport.height >= FLOOR.height;
        const parts = controls(page);
        const boxes = await Promise.all(parts.map(([, element]) => measure(element)));
        await checkRequirement('UI-FRAME-09', async () => {
          const frame = await measure(v.body);
          expect([frame.width, frame.height], 'the frame fills the window down to the 960×540 floor').toEqual([Math.max(viewport.width, FLOOR.width), Math.max(viewport.height, FLOOR.height)]);
        });
        await checkRequirement('DEC-02', async () => {
          const frame = await measure(v.body);
          for (const [index, [what, element, band]] of parts.entries()) {
            const box = boxes[index];
            const zone = await measure(band === 'head' ? v.head : page.locator('.ExamFrame__foot'));
            expect(box.x >= frame.x - 0.5 && right(box) <= right(frame) + 0.5, `${what} lies inside the frame`).toBe(true);
            expect(box.y >= zone.y - 0.5 && bottom(box) <= bottom(zone) + 0.5, `${what} lies inside its band`).toBe(true);
            expect(await element.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight), `${what} is not clipped`).toBe(true);
            for (let other = index + 1; other < parts.length; other += 1)
              expect(intersects(box, boxes[other]), `${what} overlaps ${parts[other][0]}`).toBe(false);
            if (fits) expect(box.x >= -0.5 && right(box) <= viewport.width + 0.5 && box.y >= -0.5 && bottom(box) <= viewport.height + 0.5, `${what} is inside the window`).toBe(true);
          }
        });
        await checkRequirement('UI-ZM-02', async () => {
          // Bands stay fixed and the content scrolls under them.
          const before = await Promise.all([v.header, v.footer].map(measure));
          const room = await v.content.evaluate(element => element.scrollHeight - element.clientHeight);
          if (room > 0) {
            await v.content.evaluate(element => { element.scrollTop = element.scrollHeight; });
            expect(await v.content.evaluate(element => element.scrollTop)).toBeGreaterThan(0);
          }
          expect(await Promise.all([v.header, v.footer].map(measure)), 'the bands do not move').toEqual(before);
          await v.content.evaluate(element => { element.scrollTop = 0; });
        });
        await shot(`zoom-${Math.round(zoom * 100)}-${name(host)}`, v.root);
        if (!fits) {
          // Below the floor the window scrolls to the frame: every control can be brought wholly into view.
          await checkRequirement('DEC-02', async () => {
            for (const [, element] of parts) {
              await element.scrollIntoViewIfNeeded();
              await expect(element).toBeInViewport({ ratio: 1 });
            }
          });
          await shot(`zoom-${Math.round(zoom * 100)}-${name(host)}-scrolled-to-next`, v.root);
        }
        // The line reader keeps its 66 CSS px band at this zoom and stays inside the content band.
        await v.root.evaluate(element => { element.scrollTo(0, 0); });
        await toggle(page);
        await expect(v.mask).toBeVisible();
        await expectBox(v.band, 'UI-LNR-03');
        await checkRequirement('DEC-53', async () => {
          expect(await measure(v.mask)).toEqual(await measure(v.content));
        });
        if (zoom === 2) await shot(`zoom-200-${name(host)}-line-reader`, v.root);
      } finally { await context.close(); }
    });
  }
}
