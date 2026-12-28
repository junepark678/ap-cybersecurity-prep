import { expect, test } from './fixtures';
import { beginPlan, chooseProgram, confirmEnd, openReview, startSection } from './support/plan-flow';

const title = 'Reading, Writing and Math Practice, form 1';
const button = (name: string) => ({ name, exact: true });

// Keep the fifteen-case pilot qualification inventory unchanged.
if (process.env.APCY_STUDY_SAT === '1') test('untimed SAT-1 study: reference, graphing, and paired-data regression', async ({ page, appUrl }) => {
  page.setDefaultTimeout(10_000);
  await page.goto(appUrl);
  await chooseProgram(page, 'Reading, Writing and Math');
  await beginPlan(page, title, 'Untimed');
  await startSection(page);
  await openReview(page);
  await confirmEnd(page);
  await expect(page.getByRole('heading', { name: /^Section 2$/ })).toBeVisible();
  await startSection(page);
  await openReview(page);
  await confirmEnd(page);
  await expect(page.getByRole('heading', { name: 'Section 2 is over. Take a short break.' })).toBeVisible();
  await page.getByRole('button', button('Skip Break')).press('Enter');
  await startSection(page);
  await page.getByRole('button', button('Reference')).press('Enter');
  await expect(page.getByRole('heading', { name: 'Reference Sheet' })).toBeVisible();
  const formulas = {
    pythagorean: 'a squared plus b squared equals c squared',
    triangle: 'capital A equals 1 over 2 b h',
    cylinder: 'capital V equals pi r squared h',
    cone: 'capital V equals 1 over 3 pi r squared h',
  };
  for (const [id, formula] of Object.entries(formulas)) {
    const math = page.locator(`[data-entry="${id}"] .RefSheet__formula math`).first();
    await expect(math).toBeVisible();
    await expect(math).toHaveAttribute('aria-label', formula);
  }
  await page.getByRole('button', button('Close reference sheet')).press('Enter');

  // The two labs of the SAT worksheets (study-sat/sets), done as they are written.
  await page.getByRole('button', button('Calculator')).press('Enter');
  const calculator = page.getByRole('dialog', { name: 'Calculator' }).locator('.Wk');
  const graph = calculator.locator('.Wk__graph canvas');
  await expect(calculator.getByRole('textbox', { name: 'Row 1', exact: true })).toBeFocused();
  await page.keyboard.type('y=18+4*x');
  await page.keyboard.press('Enter');
  await page.keyboard.type('y=6+6*x');
  await calculator.locator('.WkBar [data-part="menu"]').click();
  for (const [name, edge] of [['x from', '0'], ['x to', '12'], ['y from', '0'], ['y to', '100']] as const) {
    await page.getByRole('textbox', { name, exact: true }).fill(edge);
  }
  await page.keyboard.press('Escape');
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(graph).toHaveAccessibleName(/x from 0 to 12, y from 0 to 100/);
  await graph.focus();
  await page.keyboard.press('Tab');
  await expect(calculator.locator('.GraphSurface__live')).toHaveText(/^Intersection of .+: \(6, 42\)$/);

  await calculator.locator('[data-part="add"]').click();
  await page.getByRole('menuitem', { name: 'Table', exact: true }).click();
  for (const cell of [1, 2.5, 2, 2.75, 4, 4.25, 5, 5.5]) {
    await page.keyboard.type(String(cell));
    await page.keyboard.press('Enter');
  }
  await calculator.locator('[data-part="fit"]').click();
  await page.getByRole('menuitemradio', { name: 'Line', exact: true }).click();
  await expect(calculator.locator('[data-part="equation"]')).toContainText('f(x) = 0.75x + 1.5');
  await calculator.locator('[data-part="add"]').click();
  await page.getByRole('menuitem', { name: 'Expression', exact: true }).click();
  const value = calculator.locator('.WkRow').last().locator('.WkResult');
  await page.keyboard.type('f(3.5)');
  await expect(value).toHaveAttribute('data-value', '4.125');
  await page.keyboard.press('Enter');
  await page.keyboard.type('f(4)');
  await expect(value).toHaveAttribute('data-value', '4.5');
});
