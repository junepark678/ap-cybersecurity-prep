import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, measure, pressCode, type Box } from './harness.ts';
import { decodePng } from './support/png.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { platformOf } from '../src/shell/keys.ts';
import { pagePlatform } from './support/keys.ts';

/**
 * Regressions of #88 found by probing the built app in both browsers: the line reader between two panes when focus
 * and the pointer are in different ones (DEC-53), the Control + comma prefix and its second key (DEC-64), the focus
 * ring of a control brought into view in every box that scrolls it and again when the window shrinks (DEC-10,
 * DEC-02), and the table's pinned row numbers under the mask (DEC-41, DEC-53). Every screen is the fixture's own.
 */
const PACK = questionPackage();
const indexOf = (number: number) => PACK.section1.questions.findIndex(question => question.number === number);
const ID = 'e2e-reader-focus';
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const FLOOR = { width: 960, height: 540 } as const;

const view = (page: Page) => ({
  root: page.locator('.ExamFrame'),
  left: page.locator('.SplitPanes__scroll--left'),
  right: page.locator('.SplitPanes__scroll--right'),
  masks: page.locator('.LineReader'),
  leftMask: page.locator('.SplitPanes__pane--left .LineReader'),
  rightMask: page.locator('.SplitPanes__pane--right .LineReader'),
  band: page.locator('.LineReader__band'),
  directions: page.locator('.ExamFrame__head .TextButton'),
  panel: page.locator('.DirectionsPanel'),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  popover: page.locator('.Navigator__popover'),
  next: page.getByRole('button', { name: 'Next', exact: true }),
  mark: page.locator('.QuestionBar__mark button'),
});

async function open(page: Page, appUrl: string, number: number, viewport: Viewport) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, index: indexOf(number) }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.QuestionPane')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await page.mouse.move(2, 2);
  return view(page);
}

async function primary(page: Page) {
  const reported = await page.evaluate(() => ({ platform: navigator.platform }));
  return platformOf(reported) === 'mac' ? 'Meta' as const : 'Control' as const;
}
const toggle = async (page: Page) => pressCode(page, 'KeyL', [await primary(page)]);
const prefix = (page: Page) => pressCode(page, 'Comma', ['Control']);
/** Presses a key and holds it through two repeats before releasing it. */
async function hold(page: Page, code: string) {
  await page.keyboard.down(code);
  await page.keyboard.down(code);
  await page.keyboard.down(code);
  await page.keyboard.up(code);
}
const frames = (page: Page) => page.evaluate(() => new Promise<void>(done => requestAnimationFrame(() => requestAnimationFrame(() => done()))));

/**
 * The focused element's box grown by its outward focus ring, and the part of the window that every box around it,
 * the frame included, leaves visible. `fits` says whether the ringed box could fit in that part on each axis.
 */
const ringed = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement | null;
  if (!element || element === document.body) return null;
  const style = getComputedStyle(element);
  const ring = style.outlineStyle === 'none' ? 0 : Math.max(0, parseFloat(style.outlineWidth) + parseFloat(style.outlineOffset));
  const box = element.getBoundingClientRect();
  let [left, top, right, bottom] = [0, 0, innerWidth, innerHeight];
  for (let node = element.parentElement; node; node = node.parentElement) {
    const own = getComputedStyle(node);
    const rect = node.getBoundingClientRect();
    if (own.overflowX !== 'visible') { left = Math.max(left, rect.left + node.clientLeft); right = Math.min(right, rect.left + node.clientLeft + node.clientWidth); }
    if (own.overflowY !== 'visible') { top = Math.max(top, rect.top + node.clientTop); bottom = Math.min(bottom, rect.top + node.clientTop + node.clientHeight); }
  }
  const name = `${element.className} "${(element.getAttribute('data-option') ?? element.textContent ?? '').trim().slice(0, 20)}"`;
  return {
    name, ring, visible: element.matches(':focus-visible'),
    box: { left: box.left - ring, top: box.top - ring, right: box.right + ring, bottom: box.bottom + ring },
    view: { left, top, right, bottom },
    fits: { x: box.width + 2 * ring <= right - left, y: box.height + 2 * ring <= bottom - top },
  };
});
type Ringed = NonNullable<Awaited<ReturnType<typeof ringed>>>;
function expectRingInView(now: Ringed, what: string) {
  const where = `${what}: ${now.name} ringed ${JSON.stringify(now.box)} in ${JSON.stringify(now.view)}`;
  if (now.fits.x) {
    expect(now.box.left, `${where}, left`).toBeGreaterThanOrEqual(now.view.left - 0.5);
    expect(now.box.right, `${where}, right`).toBeLessThanOrEqual(now.view.right + 0.5);
  }
  if (now.fits.y) {
    expect(now.box.top, `${where}, top`).toBeGreaterThanOrEqual(now.view.top - 0.5);
    expect(now.box.bottom, `${where}, bottom`).toBeLessThanOrEqual(now.view.bottom + 0.5);
  }
}

test.describe('the line reader between two panes (DEC-53)', () => {
  test('Up and Down in the focused pane take the band back from the pointer and move it one step at once', {
    tag: ['@UI-LNR-04', '@DEC-53'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, FLOOR);
    await toggle(page);
    await v.right.focus();
    await expect(v.rightMask).toHaveCount(1);
    const pane = await measure(v.right);
    const centred = pane.y + (pane.height - 66) / 2;
    await checkRequirement('UI-LNR-04', async () => {
      await page.keyboard.press('ArrowDown');
      expect((await measure(v.band)).y - centred).toBeCloseTo(22, 0);
      // The pointer moves over the stimulus pane, which takes the band; focus stays in the question pane.
      const left = await measure(v.left);
      await page.mouse.move(left.x + left.width / 2, left.y + 120);
      await expect(v.leftMask).toHaveCount(1);
      await expect(v.right).toBeFocused();
    });
    await checkRequirement('DEC-53', async () => {
      await page.keyboard.press('ArrowDown');
      // At once: no waiting for a frame or a poll; the focused pane has the band, one step below its centre.
      await expect(v.rightMask).toHaveCount(1, { timeout: 0 });
      expect((await measure(v.band)).y - centred, 'one 22 px step from the centre of the focused pane').toBeCloseTo(22, 0);
      expect(await v.right.evaluate(element => element.scrollTop), 'the key moved the band, not the pane').toBe(0);
      await v.right.evaluate(element => new Promise(done => setTimeout(done, 250)));
      expect(await v.right.evaluate(element => element.scrollTop), 'nor any native scroll after it').toBe(0);
      await page.keyboard.press('ArrowUp');
      expect((await measure(v.band)).y - centred).toBeCloseTo(0, 0);
      await expect(v.masks).toHaveCount(1);
      // Up behaves the same from the other side.
      const right = await measure(v.right);
      await page.mouse.move(right.x + right.width / 2, right.y + 100);
      await v.left.focus();
      await expect(v.leftMask).toHaveCount(1);
      await page.mouse.move(right.x + right.width / 2, right.y + 140);
      await expect(v.rightMask).toHaveCount(1);
      const leftPane = await measure(v.left);
      await page.keyboard.press('ArrowUp');
      await expect(v.leftMask).toHaveCount(1, { timeout: 0 });
      expect((await measure(v.band)).y - (leftPane.y + (leftPane.height - 66) / 2)).toBeCloseTo(-22, 0);
      expect(await v.left.evaluate(element => element.scrollTop)).toBe(0);
    });
  });

  test('a table\'s pinned row numbers are dimmed with the rest of the pane outside the band', {
    tag: ['@DEC-53', '@DEC-41', '@UI-LNR-03'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 20, { width: 1909, height: 951 });
    const gutter = page.locator('.StimulusColumn .Table__table tbody .Table__n').first();
    const cell = gutter.locator('+ td');
    await expect(gutter).toBeVisible();
    const sample = async () => {
      const [n, c] = await Promise.all([gutter, cell].map(measure));
      const image = decodePng(await page.screenshot({ scale: 'css', animations: 'disabled', caret: 'hide' }));
      return { gutter: image.pixel(Math.round(n.x) + 3, Math.round(n.y) + 3), cell: image.pixel(Math.round(c.x + c.width) - 4, Math.round(c.y) + 3), row: n };
    };
    const off = await sample();
    expect(off.gutter.slice(0, 3), 'the row number cell is white with the reader off').toEqual([255, 255, 255]);
    await toggle(page);
    const left = await measure(v.left);
    // The band well below the first row, so that row is outside it.
    await page.mouse.move(left.x + left.width / 2, left.y + left.height - 40);
    await expect(v.leftMask).toHaveCount(1);
    await frames(page);
    const on = await sample();
    expect((await measure(v.band)).y, 'the first row lies above the band').toBeGreaterThan(on.row.y + on.row.height);
    await checkRequirement('DEC-53', async () => {
      expect(on.cell[0], 'the data cell beside it is dimmed').toBeLessThan(200);
      for (let channel = 0; channel < 3; channel += 1)
        expect(Math.abs(on.gutter[channel] - on.cell[channel]), 'the pinned row number is dimmed as much as its row').toBeLessThanOrEqual(2);
    });
    // Brought into the band, the row number is clear again.
    await page.mouse.move(left.x + left.width / 2, on.row.y + on.row.height / 2);
    await frames(page);
    expect((await sample()).gutter.slice(0, 3)).toEqual([255, 255, 255]);
  });
});

test.describe('the Control + comma prefix (DEC-64)', () => {
  test('the second key is consumed through its release, repeats included', {
    tag: ['@DEC-64', '@UI-KEY-19'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, { width: 1280, height: 768 });
    await toggle(page);
    await expect(v.masks).toHaveCount(1);
    await checkRequirement('DEC-64', async () => {
      // Escape held after the prefix: the directions panel and the navigator stay open.
      await v.directions.click();
      await expect(v.panel).toBeVisible();
      await prefix(page);
      await hold(page, 'Escape');
      await expect(v.panel, 'a held Escape after the prefix leaves Directions open').toBeVisible();
      await pressCode(page, 'Escape');
      await expect(v.panel).toHaveCount(0);
      await v.position.click();
      await expect(v.popover).toBeVisible();
      await prefix(page);
      await hold(page, 'Escape');
      await expect(v.popover, 'a held Escape after the prefix leaves the navigator open').toBeVisible();
      await pressCode(page, 'Escape');
      await expect(v.popover).toHaveCount(0);
      // Enter and Space held on a focused button: nothing is activated.
      await v.next.focus();
      for (const key of ['Enter', 'Space']) {
        await prefix(page);
        await hold(page, key);
        await frames(page);
        await expect(v.position, `a held ${key} after the prefix does not press Next`).toHaveText(/^Question 10 of/);
      }
      await v.mark.focus();
      await prefix(page);
      await hold(page, 'Enter');
      await frames(page);
      await expect(v.mark, 'nor Mark for Review').toHaveAttribute('aria-pressed', 'false');
      expect((await storedRecord(page, ID))?.attempt?.questions[10]?.marked, 'and nothing is saved').toBe(false);
      // Down held in the reading pane: the band does not move.
      await v.left.focus();
      const top = (await measure(v.band)).y;
      await prefix(page);
      await hold(page, 'ArrowDown');
      await frames(page);
      expect((await measure(v.band)).y, 'a held Down after the prefix leaves the band').toBe(top);
      // A held Directions chord after the prefix: its repeats do not open the panel.
      const mac = await pagePlatform(page) === 'mac';
      const chord = mac ? ['Meta', 'Control', 'Shift'] : ['Control', 'Alt', 'Shift'];
      await prefix(page);
      for (const modifier of chord) await page.keyboard.down(modifier);
      await hold(page, 'KeyD');
      for (const modifier of [...chord].reverse()) await page.keyboard.up(modifier);
      await frames(page);
      await expect(v.panel, 'a held Directions chord after the prefix is consumed').toHaveCount(0);
      // After the release every key works again.
      await page.keyboard.press('ArrowDown');
      expect((await measure(v.band)).y - top).toBeCloseTo(22, 0);
      await toggle(page);
      await expect(v.masks).toHaveCount(0);
    });
  });

  test('focus moving inside the window cancels the prefix', {
    tag: ['@DEC-64'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, { width: 1280, height: 768 });
    await toggle(page);
    await checkRequirement('DEC-64', async () => {
      // Directions opened from a pane: focus moves into the panel, and the L that follows is an ordinary key.
      await v.right.focus();
      await prefix(page);
      await v.directions.click();
      await expect(v.panel).toBeVisible();
      await pressCode(page, 'KeyL');
      await expect(v.masks, 'L after focus moved does not toggle the reader').toHaveCount(1);
      await pressCode(page, 'Escape');
      await expect(v.panel, 'and Escape closes the panel as usual').toHaveCount(0);
      // The navigator opened from a pane: Escape after it closes the navigator rather than cancelling a prefix.
      await v.left.focus();
      await prefix(page);
      await v.position.click();
      await expect(v.popover).toBeVisible();
      await pressCode(page, 'Escape');
      await expect(v.popover).toHaveCount(0);
      await expect(v.masks).toHaveCount(1);
      // Focus moved from one pane to the other by the app, with no key pressed: the prefix is gone too.
      await v.left.focus();
      await prefix(page);
      await v.right.focus();
      await pressCode(page, 'KeyL');
      await expect(v.masks).toHaveCount(1);
    });
  });
});

test.describe('the focus ring in view (DEC-10, DEC-02)', () => {
  test('shrinking the window below the floor brings the focused control and its ring back into view', {
    tag: ['@DEC-10', '@DEC-02'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 10, { width: 1280, height: 768 });
    await toggle(page);
    for (let press = 0; press < 30; press += 1) {
      await page.keyboard.press('Tab');
      if (await v.next.evaluate(element => element === document.activeElement)) break;
    }
    await expect(v.next).toBeFocused();
    await checkRequirement('DEC-10', async () => {
      for (const viewport of [{ width: 1024, height: 614 }, { width: 853, height: 512 }, { width: 640, height: 384 }]) {
        await page.setViewportSize(viewport);
        await frames(page);
        await expect.poll(async () => { const now = await ringed(page); return now !== null && now.box.right <= now.view.right + 0.5 && now.box.bottom <= now.view.bottom + 0.5; },
          { message: `Next and its ring in a ${viewport.width}×${viewport.height} window`, timeout: 2_000 }).toBe(true);
        await expect(v.next).toBeFocused();
        const now = (await ringed(page))!;
        expect(now.visible).toBe(true);
        expect(now.ring).toBe(3);
        expectRingInView(now, `${viewport.width}×${viewport.height}`);
      }
    });
  });

  test('shrinking the window keeps pointer-focused Next in view without adding a ring', {
    tag: ['@DEC-10', '@DEC-02'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, 4, { width: 1280, height: 768 });
    await v.next.click();
    await expect(v.position).toHaveText(/^Question 5 of/);
    // Some hosts leave a clicked button unfocused. Reproduce WebKitGTK's active button in pointer modality.
    await v.next.focus();
    await expect(v.next).toBeFocused();
    expect((await ringed(page))!.visible).toBe(false);
    await checkRequirement('DEC-02', async () => {
      await page.setViewportSize({ width: 640, height: 384 });
      await frames(page);
      await expect(v.next).toBeFocused();
      const now = (await ringed(page))!;
      expect(now.ring).toBe(0);
      expectRingInView(now, 'pointer-focused Next at 640×384');
    });
  });

  for (const number of [10, 1]) {
    test(`at 640×384 every Tab and arrow stop of question ${number} shows its whole ring`, {
      tag: ['@DEC-10', '@DEC-02'],
    }, async ({ browser, appUrl }) => {
      const context = await browser.newContext({ viewport: { width: 640, height: 384 }, deviceScaleFactor: 2 });
      const page = await context.newPage();
      try {
        const v = await open(page, appUrl, number, { width: 640, height: 384 });
        await toggle(page);
        await checkRequirement('DEC-10', async () => {
          let stops = 0;
          const step = async (key: string) => {
            await page.keyboard.press(key);
            await frames(page);
            const now = await ringed(page);
            if (now) { stops += 1; expect(now.visible, `${now.name} shows the keyboard ring`).toBe(true); expectRingInView(now, `${key} to stop ${stops}`); }
            return now;
          };
          for (let press = 0; press < 30; press += 1) {
            const now = await step('Tab');
            if (!now) break;
            if (now.name.includes('Choice')) for (let arrow = 0; arrow < 3; arrow += 1) await step('ArrowDown');
            if (await v.next.evaluate(element => element === document.activeElement)) break;
          }
          await expect(v.next, 'the walk reached Next, the last stop of the frame').toBeFocused();
          expect(stops).toBeGreaterThanOrEqual(12);
        });
      } finally { await context.close(); }
    });
  }
});
