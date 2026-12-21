import { expect, test } from './fixtures';
import { beginPlan, chooseProgram, endSection, promptPane, resumeButton, startSection } from './support/plan-flow';

const TITLE = 'Calculus BC practice form 1';
const DISPLAY_TITLE = 'Practice Exam 1';
const modules = [
  { id: 'mcq-a', count: 29, kind: 'choice' }, { id: 'mcq-b', count: 13, kind: 'choice' },
  { id: 'frq-a', count: 2, kind: 'paper' }, { id: 'frq-b', count: 4, kind: 'paper' },
] as const;

test('bc-1 full sitting, no early keys, saved answers and independent scoring control', async ({ page, appUrl }) => {
  test.setTimeout(300_000);
  const answerRequests: string[] = [];
  page.on('request', request => { if (/\/answers\//.test(request.url())) answerRequests.push(new URL(request.url()).pathname); });
  await page.goto(appUrl);
  await expect(page.locator('.Home')).toContainText(DISPLAY_TITLE);
  await chooseProgram(page, 'Calculus BC');
  await beginPlan(page, TITLE, 'Standard');
  let choices = 0;
  let written = 0;
  for (const [index, module] of modules.entries()) {
    if (index === 2) {
      await expect(page.getByRole('heading', { name: 'Section 2 is over. Take a short break.' })).toBeVisible();
      await page.getByRole('button', { name: 'Skip Break' }).click();
    }
    await startSection(page);
    const calculator = page.getByRole('button', { name: 'Calculator', exact: true });
    if (module.id === 'mcq-a' || module.id === 'frq-b') await expect(calculator).toHaveCount(0);
    else {
      await expect(calculator).toBeVisible();
      await calculator.click();
      await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
      await page.keyboard.press('Escape');
    }
    for (let n = 1; n <= module.count; n++) {
      const expected = `bc-1-${module.id}-q${String(n).padStart(2, '0')}`;
      await expect(promptPane(page)).toHaveAttribute('data-item', expected);
      if (module.kind === 'choice') {
        choices++;
        await page.getByRole('radio', { name: /^(A|B|C|D) / }).first().check();
      } else {
        written++;
        await expect(promptPane(page)).toBeVisible();
        for (const answerLeak of ['Worked answer', 'Scoring guide']) await expect(page.locator('body')).not.toContainText(answerLeak);
      }
      if (n < module.count) await page.getByRole('button', { name: 'Next', exact: true }).click();
    }
    await endSection(page);
  }
  expect(choices).toBe(42);
  expect(written).toBe(6);
  expect(answerRequests).toEqual([]); // Answer keys and rubrics stay unloaded throughout all 48 prompts.
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeVisible();
  await expect(page.getByRole('tab', { name: 'Mark written questions' })).toBeVisible();
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  const criteria = page.locator('[data-criterion]');
  const questions = page.getByRole('tab').filter({ hasText: /^Section [34], question / });
  await expect(questions).toHaveCount(6);
  let judged = 0;
  for (let q = 0; q < 6; q++) {
    await questions.nth(q).click();
    await expect(criteria).toHaveCount(9);
    for (let i = 0; i < 9; i++, judged++) {
      const earned = judged % 2 === 0;
      const row = criteria.nth(i);
      await row.getByRole('radio', { name: earned ? 'Earned' : 'Not earned', exact: true }).check();
      await expect(row).toHaveAttribute('data-judgment', earned ? 'earned' : 'not');
    }
  }
  expect(judged).toBe(54);
  await page.reload();
  await chooseProgram(page, 'Calculus BC');
  await resumeButton(page, TITLE, 1).click();
  await expect(page.getByRole('tab', { name: 'Mark written questions' })).toBeVisible();
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  const reloadedQuestions = page.getByRole('tab').filter({ hasText: /^Section [34], question / });
  await reloadedQuestions.first().click();
  await expect(criteria).toHaveCount(9);
  await expect(criteria.first().getByRole('radio', { name: 'Earned', exact: true })).toBeChecked();
  await page.getByRole('tab', { name: 'Summary' }).click();
  const keyedCorrect = 11; // Fixed A selections against this compiled BC-1 key set.
  const score = Math.round((50 * keyedCorrect / 42 + 50 * 27 / 54) * 10) / 10;
  await expect(page.getByRole('region', { name: 'Rubric-scored work' })).toContainText('54/54 criteria scored');
  await expect(page.getByRole('region', { name: 'Practice composite (local estimate)' })).toContainText(`${score.toFixed(1)}%`);
  await expect(page.getByRole('region', { name: 'Keyed questions by section' })).toContainText('11/42');
  await expect(page.getByRole('region', { name: 'Rubric-scored work' })).toContainText('27/54');
  expect([...new Set(answerRequests)].sort()).toEqual([
    '/exams/bc-1/answers/frq-a.js', '/exams/bc-1/answers/frq-b.js',
    '/exams/bc-1/answers/mcq-a.js', '/exams/bc-1/answers/mcq-b.js',
  ]); // Results alone loads every answer script; repeated render loads are browser-cache misses only.
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  await reloadedQuestions.first().click();
  await criteria.first().getByRole('radio', { name: 'Not earned', exact: true }).check();
  await page.getByRole('tab', { name: 'Summary' }).click();
  await expect(page.getByRole('region', { name: 'Rubric-scored work' })).toContainText('26/54');
  await expect(page.getByRole('region', { name: 'Practice composite (local estimate)' })).toContainText('37.2%');
  await page.reload();
  await chooseProgram(page, 'Calculus BC');
  await resumeButton(page, TITLE, 1).click();
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  await page.getByRole('tab', { name: 'Summary' }).click();
  await expect(page.getByRole('region', { name: 'Keyed questions by section' })).toContainText('11/42');
  await expect(page.getByRole('region', { name: 'Rubric-scored work' })).toContainText('26/54');
  await expect(page.getByRole('region', { name: 'Practice composite (local estimate)' })).toContainText('37.2%');
});

test('simulated clock proves all four BC-1 limits, break, sleep/resume and return after reload', async ({ page, appUrl }) => {
  await page.clock.install();
  await page.goto(appUrl);
  await chooseProgram(page, 'Calculus BC');
  await beginPlan(page, TITLE, 'Standard');
  await startSection(page);
  await page.clock.runFor(62 * 60_000);
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
  await startSection(page);
  // Simulate sleep/resume on the real second timed module. The section clock keeps advancing.
  await page.evaluate(() => { document.dispatchEvent(new Event('visibilitychange')); });
  await page.clock.runFor(60_000);
  await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
  await page.clock.runFor(37 * 60_000);
  await expect(page.getByRole('heading', { name: 'Section 2 is over. Take a short break.' })).toBeVisible();
  await expect(page.getByRole('button', { name: 'Skip Break' })).toBeVisible();
  await page.clock.runFor(10 * 60_000);
  await expect(page.getByRole('button', { name: 'Resume Testing' })).toBeVisible();
  await page.reload();
  await chooseProgram(page, 'Calculus BC');
  await resumeButton(page, TITLE, 1).click();
  await expect(page.getByRole('button', { name: 'Resume Testing' })).toBeVisible();
  await page.getByRole('button', { name: 'Resume Testing' }).click();
  await expect(page.getByRole('heading', { name: 'Section 3', exact: true })).toBeFocused();
  await startSection(page);
  const calculator = page.getByRole('button', { name: 'Calculator', exact: true });
  await calculator.focus();
  await page.keyboard.press('Enter');
  await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
  await page.keyboard.press('Escape');
  await page.clock.runFor(30 * 60_000 - 1_000);
  await calculator.focus();
  await page.keyboard.press('Enter'); // Open the graphing control by keyboard at the Section 3 deadline.
  await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
  await page.clock.runFor(1_000);
  await expect(page.getByRole('heading', { name: 'Section 4', exact: true })).toBeFocused();
  await expect(page.getByRole('dialog', { name: 'Calculator' })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Calculator', exact: true })).toHaveCount(0);
  await startSection(page);
  await page.clock.runFor(60 * 60_000);
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
});

test('opt-in negative seed fails at the keyed scoring assertion', async ({ page, appUrl }) => {
  test.skip(process.env.APCY_BC_NEGATIVE_SEED !== '1', 'opt-in negative scoring seed');
  await page.goto(appUrl);
  await chooseProgram(page, 'Calculus BC');
  await beginPlan(page, TITLE, 'Standard');
  for (let section = 0; section < modules.length; section++) {
    if (section === 2) await page.getByRole('button', { name: 'Skip Break' }).click();
    await startSection(page);
    if (modules[section].kind === 'choice') {
      for (let q = 0; q < modules[section].count; q++) {
        await page.getByRole('radio', { name: /^(A|B|C|D) / }).first().check();
        if (q + 1 < modules[section].count) await page.getByRole('button', { name: 'Next', exact: true }).click();
      }
    }
    await endSection(page);
  }
  await page.getByRole('tab', { name: 'Mark written questions' }).click();
  const questions = page.getByRole('tab').filter({ hasText: /^Section [34], question / });
  for (let q = 0; q < 6; q++) {
    await questions.nth(q).click();
    const criteria = page.locator('[data-criterion]');
    for (let i = 0; i < 9; i++) await criteria.nth(i).getByRole('radio', { name: 'Earned', exact: true }).check();
  }
  await page.getByRole('tab', { name: 'Summary' }).click();
  // A deliberately false expected tally makes both browser engines demonstrate the keyed scoring assertion itself.
  await expect(page.getByRole('region', { name: 'Keyed questions by section' })).toContainText('12/42');
});
