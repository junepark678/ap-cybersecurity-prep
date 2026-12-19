import type { Locator, Page } from '@playwright/test';
import { t, text } from '../src/text/catalogue.ts';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectStyle } from './harness.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';

const pack = questionPackage();
const id = 'e2e-mark-focus';
test.use({ viewport: { width: 1280, height: 768 }, deviceScaleFactor: 1 });

async function open(page: Page, appUrl: string, item: 5 | 10 | 'source 2') {
  const where = item === 'source 2' ? { section: 'II' as const } : { index: pack.section1.questions.findIndex(q => q.number === item) };
  await seedSitting(page, sittingRecord({ id, ...where }));
  await page.goto(appUrl);
  await resumeFromHome(page, id);
  if (item === 'source 2') {
    const name = t('sourceName', { number: 2, title: pack.section2.sources[1].title });
    await page.getByRole('tab', { name, exact: true }).click();
  }
  const box = page.locator(item === 'source 2' ? '.Table__scroll' : '.Log__rows');
  await expect(box).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return box;
}

/** A platform selection can span text beyond the scrollport. Save it through the annotation sheet. */
async function saveMark(box: Locator, run: Locator, from: number, to: number) {
  const words = await run.evaluate((element, [start, end]) => {
    const range = document.createRange();
    range.setStart(element.firstChild!, start);
    range.setEnd(element.firstChild!, end);
    const selection = getSelection()!;
    selection.removeAllRanges();
    selection.addRange(range);
    return range.toString();
  }, [from, to]);
  await box.page().keyboard.press('Control+h');
  await box.page().getByRole('button', { name: text.save, exact: true }).click();
  await expect(box.locator('mark')).toHaveText(words);
  await box.focus();
  await box.evaluate(node => { node.scrollLeft = 0; });
}

/** Measure from the painted row number, independently of the CSS scroll padding. */
const geometry = (box: Locator) => box.evaluate(node => {
  const mark = node.querySelector('mark')!;
  const rect = mark.getBoundingClientRect();
  const gutter = mark.closest('.Log__row, tr')!.querySelector('.Log__n, .Table__n')!.getBoundingClientRect();
  const right = node.getBoundingClientRect().left + node.clientLeft + node.clientWidth;
  return {
    leftGap: rect.left - gutter.right, rightGap: right - rect.right, fits: rect.width + 6 <= right - gutter.right,
    startVisible: document.elementFromPoint(rect.left + 1, rect.top + rect.height / 2) === mark,
  };
});

async function expectRing(box: Locator, fits: boolean) {
  const mark = box.locator('mark');
  await expect(mark).toBeFocused();
  await expectStyle(mark, 'outline-color', 'UI-FOCUS-01');
  await expect(mark).toHaveCSS('outline-width', '3px');
  await checkRequirement('DEC-10', async () => {
    const view = await geometry(box);
    expect(view.fits).toBe(fits);
    expect(view.leftGap).toBeGreaterThanOrEqual(3);
    expect(view.startVisible).toBe(true);
    if (fits) expect(view.rightGap).toBeGreaterThanOrEqual(3);
    else expect(view.leftGap, 'show as much of the mark as whole-pixel scrolling allows').toBeLessThanOrEqual(4);
  });
}

test.describe('Saved marks beside pinned row numbers', { tag: ['@DEC-41', '@DEC-10', '@UI-FOCUS-01'] }, () => {
  for (const kind of ['log', 'table'] as const) {
    test(`Right then Tab clears the ${kind} gutter, even when only the ring is covered`, async ({ page, appUrl }) => {
      const box = await open(page, appUrl, kind === 'log' ? 10 : 'source 2');
      if (kind === 'log') await saveMark(box, box.locator('.Log__text').first(), 1, 6);
      else await saveMark(box, box.locator('td .Blocks__text').first(), 0, 2);

      await page.keyboard.press('ArrowRight');
      // Wait for the keyboard scroll to finish before tabbing into the obscured mark.
      let last = 0;
      await expect.poll(async () => {
        const now = await box.evaluate(node => node.scrollLeft);
        const settled = now > 0 && now === last;
        last = now;
        return settled;
      }, { intervals: [100] }).toBe(true);
      expect((await geometry(box)).leftGap).toBeLessThan(0);
      await page.keyboard.press('Tab');
      await expectRing(box, true);

      await page.keyboard.press('Shift+Tab');
      await expect(box).toBeFocused();
      const gap = (await geometry(box)).leftGap;
      await box.evaluate((node, shift) => { node.scrollLeft += shift; }, gap - 1);
      expect((await geometry(box)).leftGap).toBeCloseTo(1, 0);
      // Exercise the app's correction even on engines that honour scroll padding natively.
      await box.locator('mark').evaluate(mark => mark.focus({ preventScroll: true }));
      await expectRing(box, true);
    });
  }

  test('the last column keeps its right ring and a fully visible mark keeps the chosen offset', async ({ page, appUrl }) => {
    await page.setViewportSize({ width: 960, height: 540 });
    const box = await open(page, appUrl, 'source 2');
    await page.getByRole('separator', { name: text.resizePanes }).press('Home');
    await saveMark(box, box.locator('td:last-child .Blocks__text').first(), 0, 11);
    expect((await geometry(box)).rightGap).toBeLessThan(0);
    await page.keyboard.press('Tab');
    await expectRing(box, true);

    await page.keyboard.press('Shift+Tab');
    await expect(box).toBeFocused();
    const offset = await box.evaluate(node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft; });
    await page.keyboard.press('Tab');
    await checkRequirement('DEC-41', async () => {
      expect(await box.evaluate(node => node.scrollLeft)).toBe(offset);
      await expectRing(box, true);
    });
  });

  for (const question of [5, 10] as const) {
    test(`Tab shows the start of an oversized mark on question ${question} and leaves further scrolling to the reader`, async ({ page, appUrl }) => {
      await page.setViewportSize({ width: 960, height: 540 });
      const box = await open(page, appUrl, question);
      if (question === 10) {
        await page.getByRole('separator', { name: text.resizePanes }).press('Home');
        await saveMark(box, box.locator('.Log__text').first(), 0, 66);
      } else {
        // This mark starts at a fractional pixel in WebKit, partway across a 200-character row.
        await saveMark(box, box.locator('.Log__text').nth(1), 60, 150);
      }
      await page.keyboard.press('Tab');
      await expectRing(box, false);
      await box.evaluate(node => { node.scrollLeft = node.scrollWidth; });
      await page.evaluate(() => new Promise<void>(done => requestAnimationFrame(() => requestAnimationFrame(() => done()))));
      expect((await geometry(box)).leftGap).toBeLessThan(0);
      await expect(box.locator('mark')).toBeFocused();
      await page.keyboard.press('Tab');
      await page.keyboard.press('Shift+Tab');
      await expectRing(box, false);
    });
  }
});
