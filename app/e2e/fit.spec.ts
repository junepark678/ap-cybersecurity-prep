import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { calculatorText, ct } from '../src/text/calculator';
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

test('keyboard undo removes the added row without changing existing pairs, and redo restores it', async ({ page, appUrl }) => {
  await page.goto(new URL('gallery-calculator.html?fit&policy=graphing', appUrl).href);
  await typeThreePairs(page);
  const addRow = page.getByRole('button', { name: fitText.addRow });
  const redo = page.getByRole('button', { name: calculatorText.redo, exact: true });
  const lastCell = cell(page, 4, 'x');
  await expect(addRow).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(lastCell).toBeFocused();

  await page.keyboard.press('Control+z');
  await expect(lastCell).toHaveCount(0);
  await expect(cell(page, 3, 'y')).toHaveValue('8');
  await expect(result(page)).toHaveText(['3', '1.66666666667', '0.981980506062', '0.964285714286']);
  await expect(redo).toBeEnabled();
  await expect(addRow).toBeFocused();

  await page.keyboard.press('Control+Shift+z');
  await expect(lastCell).toHaveValue('');
  await expect(redo).toBeDisabled();
  await lastCell.press('Control+z');
  await expect(lastCell).toHaveCount(0);
  await page.keyboard.press('Control+y');
  await expect(lastCell).toHaveValue('');
  await expect(cell(page, 3, 'y')).toHaveValue('8');
  await expect(redo).toBeDisabled();
});

test('prediction and paired cells route beforeinput history through workspace undo and redo', async ({ page, appUrl }) => {
  await page.goto(new URL('gallery-calculator.html?fit&policy=graphing', appUrl).href);
  await typeThreePairs(page);
  const predictAt = page.getByRole('textbox', { name: fitText.predictAt });
  await predictAt.pressSequentially('3');
  await expect(prediction(page)).toHaveText('Predicted y = 10.6666666667');
  await predictAt.press('Control+z');
  await expect(predictAt).toHaveValue('');
  await predictAt.press('Control+y');
  await expect(predictAt).toHaveValue('3');

  const dispatchHistory = (inputType: 'historyUndo' | 'historyRedo') => predictAt.evaluate((field, type) =>
    field.dispatchEvent(new InputEvent('beforeinput', { bubbles: true, cancelable: true, inputType: type })), inputType);
  expect(await dispatchHistory('historyUndo')).toBe(false);
  await expect(prediction(page)).toBeEmpty();

  const pairedCell = cell(page, 3, 'y');
  await pairedCell.focus();
  expect(await pairedCell.evaluate(field => field.dispatchEvent(new InputEvent('beforeinput', {
    bubbles: true, cancelable: true, inputType: 'historyRedo'
  })))).toBe(false);
  await expect(pairedCell).toHaveValue('8');
  await expect(prediction(page)).toHaveText('Predicted y = 10.6666666667');
});

test('says a fitted line that is the row it fits is equal to it across the view, not crossing it at every rounding (review round 3 of #460)', async ({ page, appUrl, shot }) => {
  await page.goto(new URL('gallery-calculator.html?fit&policy=graphing', appUrl).href);
  const row = page.getByRole('textbox', { name: ct('expressionLabel', { number: 1 }), exact: true });
  await row.fill('x');
  await row.press('Enter');
  await disclosure(page).press('Enter');
  await page.getByRole('button', { name: fitText.addRow }).click();
  for (const number of [1, 2, 3, 4]) {
    await cell(page, number, 'x').fill(String(number));
    await cell(page, number, 'y').fill(String(number));
  }
  // The least-squares line through (1, 1) to (4, 4) is y = x exactly: m = 1, b = 0, r = 1.
  await expect(result(page)).toHaveText(['1', '0', '1', '1']);
  await ready(page);
  const list = page.getByRole('listbox', { name: graphText.pointsList });
  await expect(page.locator('.Graph__pointsStatus')).toHaveText('2 points found.');
  await expect(list.getByRole('option')).toHaveText(['Root of y1(0, 0)', 'Root of Fitted curve(0, 0)']);
  await expect(page.locator('.Graph__notes li')).toHaveText([
    'y1 and Fitted curve are equal from x = -10 to 10: every x there is an intersection, so none is listed.'
  ]);
  await shot('fitted-line-equal-to-row', page.locator('.Graph__points'));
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
