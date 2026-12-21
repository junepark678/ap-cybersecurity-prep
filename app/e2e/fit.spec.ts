import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { fitCell, fitText } from '../src/text/fit';
import { graphText } from '../src/text/graph';

const disclosure = (page: Page) => page.locator('summary').filter({ hasText: fitText.title });
const cell = (page: Page, row: number, column: 'x' | 'y') => page.getByRole('textbox', { name: fitCell(row, column) });
const canvas = (page: Page) => page.locator('canvas.Graph__canvas');
const result = (page: Page) => page.locator('.CalcFit__values dd');
const prediction = (page: Page) => page.locator('.CalcFit output');

async function typeThreePairs(page: Page) {
  await disclosure(page).press('Enter');
  await page.keyboard.press('Tab');
  for (const [index, value] of ['0', '2', '1', '4', '2', '8'].entries()) {
    await expect(cell(page, Math.floor(index / 2) + 1, index % 2 === 0 ? 'x' : 'y')).toBeFocused();
    await page.keyboard.type(value);
    await page.keyboard.press('Tab');
  }
}

const ready = (page: Page) => expect(canvas(page)).toHaveAttribute('data-render', 'done');

test('fits all three models, predicts, and updates the canvas as cells change by keyboard', async ({ page, appUrl, shot }) => {
  await page.goto(new URL('gallery-calculator.html?fit&policy=graphing', appUrl).href);
  await typeThreePairs(page);
  const addRow = page.getByRole('button', { name: fitText.addRow });
  await expect(addRow).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(cell(page, 4, 'x')).toBeFocused();
  await expect(result(page)).toHaveText(['3', '1.66666666667', '0.981980506062', '0.964285714286']);
  await ready(page);
  await expect(canvas(page)).toHaveAccessibleName(/Graph of Fitted curve.*3 data points/);
  await shot('linear', page.locator('.CalcFit'));

  const model = page.getByRole('combobox', { name: fitText.model });
  await model.selectOption('quadratic');
  await expect(result(page)).toHaveText(['1', '1', '2', '1']);
  await shot('quadratic', page.locator('.CalcFit'));

  await model.selectOption('exponential');
  await expect(result(page)).toHaveText(['2', '2', '1']);
  await expect(page.getByText(fitText.logR2, { exact: true })).toBeVisible();
  await page.getByRole('textbox', { name: fitText.predictAt }).pressSequentially('3');
  await expect(prediction(page)).toHaveText('Predicted y = 16');
  await ready(page);
  await shot('exponential', page.locator('.CalcFit'));
  await shot('scatter-and-curve', canvas(page));

  const before = await canvas(page).evaluate(element => (element as HTMLCanvasElement).toDataURL());
  const edited = cell(page, 3, 'y');
  await edited.press('End');
  await edited.press('Backspace');
  await expect(page.getByText('Row 3 needs a value in column y.')).toBeVisible();
  await expect(result(page)).toHaveCount(0);
  await edited.pressSequentially('6');
  await ready(page);
  await expect(result(page)).toHaveText(['2.09823012684', '1.73205080757', '0.977653958518']);
  await expect(prediction(page)).not.toHaveText('Predicted y = 16');
  await expect.poll(() => canvas(page).evaluate(element => (element as HTMLCanvasElement).toDataURL())).not.toBe(before);

  await edited.press('End');
  await edited.press('Backspace');
  await edited.pressSequentially('bad');
  await expect(page.getByText('Row 3, column y: enter a finite number.')).toBeVisible();
  await expect(result(page)).toHaveCount(0);
  await expect(prediction(page)).toBeEmpty();
  await ready(page);
  await expect(canvas(page)).toHaveAccessibleName(/^Empty graph/);
});

for (const view of [
  { name: 'narrow-320', viewport: { width: 320, height: 850 }, deviceScaleFactor: 1 },
  { name: 'zoom-200', viewport: { width: 640, height: 450 }, deviceScaleFactor: 2 }
]) {
  test.describe(view.name, () => {
    test.use({ viewport: view.viewport, deviceScaleFactor: view.deviceScaleFactor });
    test('keeps the editor and plot inside the window and usable', async ({ page, appUrl, shot }) => {
      await page.goto(new URL('gallery-graph.html?fit', appUrl).href);
      await typeThreePairs(page);
      await expect(result(page)).toHaveText(['3', '1.66666666667', '0.981980506062', '0.964285714286']);
      await page.getByRole('button', { name: graphText.zoomIn, exact: true }).press('Enter');
      await ready(page);
      await expect(canvas(page)).toHaveAccessibleName(/Fitted curve.*3 data points/);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(view.viewport.width);
      const editor = (await page.locator('.CalcFit').boundingBox())!;
      const plot = (await canvas(page).boundingBox())!;
      expect(editor.x + editor.width).toBeLessThanOrEqual(view.viewport.width);
      expect(plot.x + plot.width).toBeLessThanOrEqual(view.viewport.width);
      await shot(view.name, page.locator('.GraphLab__body'));
    });
  });
}
