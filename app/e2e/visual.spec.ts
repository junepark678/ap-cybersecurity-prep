import { expect, test } from './fixtures.ts';
import { expectInside, expectNoHorizontalOverflow, measure } from './harness.ts';
import { VIEWPORTS } from './viewports.ts';

/**
 * The same visual assertions at every viewport, in both HTTP projects: home (S0, #90) is our own screen under R11,
 * with no measured requirement of its own, so these check that it fits; home.spec.ts covers its behaviour.
 */
for (const { width, height } of VIEWPORTS) {
  test(`home fits a ${width}×${height} viewport`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    await page.goto(appUrl);
    const heading = page.getByRole('heading', { level: 1, name: 'Practice Exam' });
    await expect(heading).toBeVisible();
    expect(await page.evaluate(() => [window.innerWidth, window.innerHeight])).toEqual([width, height]);

    // The two legacy fixtures first, then the development build's fixture plan forms in this program (#435).
    await expect(page.locator('.ExamCard:not(.ExamCard--plan)')).toHaveCount(2);
    const items = page.locator('.ExamCard');
    const count = await items.count();
    await expectNoHorizontalOverflow(page);
    for (let index = 0; index < count; index += 1) {
      await expectInside(items.nth(index), page.locator('.Home__main'));
      const box = await measure(items.nth(index));
      expect(box.x, `item ${index} starts inside the viewport`).toBeGreaterThanOrEqual(0);
      expect(box.x + box.width, `item ${index} ends inside the viewport`).toBeLessThanOrEqual(width);
      await expectInside(items.nth(index).getByRole('button', { name: /^Choose\b/ }), items.nth(index));
    }
    const [head, first, second] = [await measure(heading), await measure(items.nth(0)), await measure(items.nth(1))];
    expect(head.y + head.height, 'the heading sits above the list').toBeLessThanOrEqual(first.y);
    expect(first.y + first.height, 'the list keeps its order').toBeLessThanOrEqual(second.y);
    await shot(`home-${width}x${height}`);
  });
}
