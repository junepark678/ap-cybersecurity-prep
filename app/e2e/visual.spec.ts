import { expect, test } from './fixtures.ts';
import { expectInside, expectNoHorizontalOverflow, measure } from './harness.ts';
import { VIEWPORTS } from './viewports.ts';

/**
 * The same visual assertions at every viewport, in both HTTP projects. They describe the development catalogue screen
 * that #71 ships (no requirement ids exist for it yet); screens with certified requirements use expectBox and expectStyle.
 */
for (const { width, height } of VIEWPORTS) {
  test(`catalogue screen fits a ${width}×${height} viewport`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    await page.goto(appUrl);
    const heading = page.getByRole('heading', { level: 1, name: 'Available practice exams' });
    await expect(heading).toBeVisible();
    expect(await page.evaluate(() => [window.innerWidth, window.innerHeight])).toEqual([width, height]);

    const items = page.locator('.ExamList__item');
    await expect(items).toHaveCount(2);
    await expectNoHorizontalOverflow(page);
    for (let index = 0; index < 2; index += 1) {
      await expectInside(items.nth(index), page.locator('.App'));
      const box = await measure(items.nth(index));
      expect(box.x, `item ${index} starts inside the viewport`).toBeGreaterThanOrEqual(0);
      expect(box.x + box.width, `item ${index} ends inside the viewport`).toBeLessThanOrEqual(width);
    }
    const [head, first, second] = [await measure(heading), await measure(items.nth(0)), await measure(items.nth(1))];
    expect(head.y + head.height, 'the heading sits above the list').toBeLessThanOrEqual(first.y);
    expect(first.y + first.height, 'the list keeps its order').toBeLessThanOrEqual(second.y);
    await shot(`catalogue-${width}x${height}`);
  });
}
