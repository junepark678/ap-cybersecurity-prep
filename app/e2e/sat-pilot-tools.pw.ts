import { integratedRun } from './support/integrated-run.ts';
import { integratedSatCandidates } from './support/sat-pilot-ledger.ts';
import { expect, test } from './fixtures';
import { beginPlan, chooseProgram, confirmEnd, openReview, promptPane, savedPlans, startSection } from './support/plan-flow';

const title = 'Reading, Writing and Math Practice, form 1';
const button = (name: string) => ({ name, exact: true });

test('SAT-1 pilot Math tools: reference, regression, calculator modes and SPR', async ({ page, appUrl }, info) => {
  page.setDefaultTimeout(10_000);
  await page.clock.install({ time: new Date('2026-12-01T00:00:00Z') });
  await page.goto(appUrl);
  await chooseProgram(page, 'Reading, Writing and Math');
  await beginPlan(page, process.env.APCY_INTEGRATED === '1' ? 'Practice Exam 1' : title, 'Standard', title);

  await startSection(page);
  await expect(page.getByRole('button', button('Calculator'))).toHaveCount(0);
  await expect(page.getByRole('button', button('Reference'))).toHaveCount(0);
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
  await expect(page.locator('[data-entry="triangle-angles"]')).toContainText('180°');
  await page.getByRole('button', button('Close reference sheet')).press('Enter');

  for (let question = 1; question < 12; question += 1) {
    await page.getByRole('button', button('Next')).press('Enter');
  }
  await expect(promptPane(page)).toHaveAttribute('data-item', 'sat-1-m1-q12');
  await expect(promptPane(page)).toContainText('triangle');
  await page.getByRole('textbox').fill('42');
  await expect(page.getByRole('textbox')).toHaveValue('42');

  for (let question = 12; question < 20; question += 1) {
    await page.getByRole('button', button('Next')).press('Enter');
  }
  await expect(promptPane(page)).toHaveAttribute('data-item', 'sat-1-m1-q20');
  await expect(promptPane(page)).toContainText('greenhouse sunflower trial');
  await page.getByRole('button', button('Calculator')).press('Enter');
  const calculator = page.getByRole('region', { name: 'Calculator workspace' });
  const mode = page.getByRole('dialog', { name: 'Calculator' });
  await expect(mode.getByRole('radio', { name: 'Scientific', exact: true })).toBeChecked();
  await mode.getByRole('radio', { name: 'Graphing', exact: true }).check();
  await expect(calculator).toHaveAttribute('data-mode', 'graphing');
  await mode.getByRole('radio', { name: 'Scientific', exact: true }).check();
  await expect(calculator).toHaveAttribute('data-mode', 'scientific');
  await mode.getByRole('radio', { name: 'Graphing', exact: true }).check();
  await expect(calculator).toHaveAttribute('data-mode', 'graphing');

  const graph = calculator.locator('canvas.Graph__canvas');
  const expression = calculator.getByRole('textbox', { name: 'Expression 1', exact: true });
  await expression.fill('y=3*x+12');
  await expect(expression).toHaveAccessibleDescription(/^Graphed as y/);
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(graph).toHaveAccessibleName(/^Graph of/);
  await expression.clear();
  await calculator.locator('.CalcFit summary').click();
  const fit = calculator.getByRole('table', { name: 'Fit paired data' });
  const points = [[1, 14], [2, 18], [3, 20], [4, 26], [5, 28], [6, 31], [7, 32], [8, 35]];
  for (const [index, [x, y]] of points.entries()) {
    if (index > 0) await calculator.getByRole('button', button('Add data row')).click();
    await fit.getByRole('textbox', { name: `Row ${index + 1}, x` }).fill(String(x));
    await fit.getByRole('textbox', { name: `Row ${index + 1}, y` }).fill(String(y));
  }
  await calculator.getByText('Predict at x', { exact: true }).locator('..').getByRole('textbox').fill('4.5');
  const values = calculator.locator('.CalcFit__values dd');
  await expect(values.nth(0)).toHaveText('3');
  await expect(values.nth(1)).toHaveText('12');
  await expect(graph).toHaveAccessibleName(/Fitted curve.*8 data points/);
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(calculator.locator('output')).toHaveText('Predicted y = 25.5');
  if (process.env.APCY_INTEGRATED === '1') {
    const planHash = integratedSatCandidates(process.env.APCY_CANDIDATE_MANIFEST)['sat-1'];
    const candidateId = 'sat/1/sat-1';
    await expect.poll(async () => (await savedPlans(page))[0]?.snapshot).toMatchObject({ examId: candidateId, examHash: planHash });
    await info.attach('sat-1-tools', { contentType: 'application/json', body: JSON.stringify({
      ...integratedRun()?.metadata, project: info.project.name, form: 'sat-1', planHash, candidateId, predicted: 25.5,
    }) });
  }
});
