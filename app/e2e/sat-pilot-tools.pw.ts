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
  // A part that allows both kinds has one calculator: rows, and a graph as soon as a row can be drawn.
  const calculator = page.getByRole('dialog', { name: 'Calculator' }).locator('.Wk');
  const graph = calculator.locator('.Wk__graph canvas');
  await expect(calculator.getByRole('textbox', { name: 'Row 1', exact: true })).toBeFocused();
  await expect(graph).toHaveCount(0);
  await page.keyboard.type('y=3*x+12');
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(graph).toHaveAccessibleName(/^Graph of/);
  await calculator.locator('.WkBar [data-part="menu"]').click();
  await page.locator('[data-part="clear"]').click();
  await expect(calculator.locator('.WkRow')).toHaveCount(1);

  await calculator.locator('[data-part="add"]').click();
  await page.getByRole('menuitem', { name: 'Table', exact: true }).click();
  const points = [[1, 14], [2, 18], [3, 20], [4, 26], [5, 28], [6, 31], [7, 32], [8, 35]];
  for (const cell of points.flat()) {
    await page.keyboard.type(String(cell));
    await page.keyboard.press('Enter');
  }
  await calculator.locator('[data-part="fit"]').click();
  await page.getByRole('menuitemradio', { name: 'Line', exact: true }).click();
  await expect(calculator.locator('[data-part="equation"]')).toContainText('f(x) = 3x + 12');
  await expect(graph).toHaveAttribute('data-render', 'done');
  await expect(graph).toHaveAccessibleName(/^Graph of f\(x\)/);
  await calculator.getByRole('textbox', { name: 'Row 1', exact: true }).focus();
  await page.keyboard.type('f(4.5)');
  await expect(calculator.locator('.WkRow').first().locator('.WkResult')).toHaveAttribute('data-value', '25.5');
  if (process.env.APCY_INTEGRATED === '1') {
    const planHash = integratedSatCandidates(process.env.APCY_CANDIDATE_MANIFEST)['sat-1'];
    const candidateId = 'sat/1/sat-1';
    await expect.poll(async () => (await savedPlans(page))[0]?.snapshot).toMatchObject({ examId: candidateId, examHash: planHash });
    await info.attach('sat-1-tools', { contentType: 'application/json', body: JSON.stringify({
      ...integratedRun()?.metadata, project: info.project.name, form: 'sat-1', planHash, candidateId, predicted: 25.5,
    }) });
  }
});
