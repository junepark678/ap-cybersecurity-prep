import { expect, test } from './fixtures';
import { beginPlan, chooseProgram, confirmEnd, openReview, startSection } from './support/plan-flow';

const title = 'Reading, Writing and Math Practice, form 1';
const button = (name: string) => ({ name, exact: true });

test.skip(process.env.APCY_STUDY_SAT !== '1', 'opt-in SAT study pilot');

test('untimed SAT-1 study: reference, graphing, and paired-data regression', async ({ page, appUrl }) => {
  page.setDefaultTimeout(10_000);
  await page.goto(appUrl);
  await chooseProgram(page, 'Reading, Writing and Math');
  await beginPlan(page, title, 'Standard');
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
  await expect(page.locator('[data-entry="pythagorean"]')).toContainText('c');
  await expect(page.locator('[data-entry="pythagorean"]')).toContainText('a');
  await expect(page.locator('[data-entry="pythagorean"]')).toContainText('b');
  await expect(page.locator('[data-entry="triangle"]')).toBeVisible();
  await expect(page.locator('[data-entry="cylinder"]')).toContainText('πr');
  await expect(page.locator('[data-entry="cone"]')).toContainText('πr');
  await page.getByRole('button', button('Close reference sheet')).press('Enter');

  for (let question = 1; question < 12; question += 1) {
    await page.getByRole('button', button('Next')).press('Enter');
  }
  for (let question = 12; question < 20; question += 1) {
    await page.getByRole('button', button('Next')).press('Enter');
  }
  await page.getByRole('button', button('Calculator')).press('Enter');
  const calculator = page.getByRole('region', { name: 'Calculator workspace' });
  const mode = page.getByRole('dialog', { name: 'Calculator' });
  await mode.getByRole('radio', { name: 'Graphing', exact: true }).check();
  await expect(calculator).toHaveAttribute('data-mode', 'graphing');
  const graph = calculator.locator('canvas.Graph__canvas');
  const firstExpression = calculator.getByRole('textbox', { name: 'Expression 1', exact: true });
  await firstExpression.fill('y=18+4*x');
  await firstExpression.press('Enter');
  await calculator.getByRole('textbox', { name: 'Expression 2', exact: true }).fill('y=6+6*x');
  const bounds = calculator.getByRole('form', { name: 'Bounds' });
  await bounds.getByRole('textbox', { name: 'x min', exact: true }).fill('0');
  await bounds.getByRole('textbox', { name: 'x max', exact: true }).fill('12');
  await bounds.getByRole('textbox', { name: 'y min', exact: true }).fill('0');
  await bounds.getByRole('textbox', { name: 'y max', exact: true }).fill('100');
  await bounds.getByRole('button', button('Apply bounds')).click();
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(graph).toHaveAccessibleName(/x from 0 to 12, y from 0 to 100/);
  const points = calculator.getByRole('combobox', { name: 'Show', exact: true });
  await points.selectOption({ label: 'Intersections' });
  await expect(calculator.getByRole('listbox', { name: 'Points found' })).toContainText('(6, 42)');

  await calculator.locator('.CalcFit summary').click();
  const fit = calculator.getByRole('table', { name: 'Fit paired data' });
  const pairs = [[1, 2.5], [2, 2.75], [4, 4.25], [5, 5.5]];
  for (const [index, [x, y]] of pairs.entries()) {
    if (index > 0) await calculator.getByRole('button', button('Add data row')).click();
    await fit.getByRole('textbox', { name: `Row ${index + 1}, x` }).fill(String(x));
    await fit.getByRole('textbox', { name: `Row ${index + 1}, y` }).fill(String(y));
  }
  const values = calculator.locator('.CalcFit__values dd');
  await expect(values.nth(0)).toHaveText('0.75');
  await expect(values.nth(1)).toHaveText('1.5');
  const predictAt = calculator.getByRole('textbox', { name: 'Predict at x', exact: true });
  await predictAt.fill('3.5');
  await expect(calculator.locator('.CalcFit output')).toHaveText('Predicted y = 4.125');
  await predictAt.fill('4');
  await expect(calculator.locator('.CalcFit output')).toHaveText('Predicted y = 4.5');
});
