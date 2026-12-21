import { expect, test } from './fixtures';
import { FIXTURE_PLANS } from '../scripts/plan-catalogue.mjs';
import { text } from '../src/text/catalogue';
import { beginPlan, chooseProgram, leavePlan, planCard, planEntry, startSection } from './support/plan-flow';
import { EPOCH, resumeFromHome } from './support/sitting';

const isKeyScript = (pathname: string) => /[/.-](?:answers|route-keys)[/.]/.test(pathname);

test('same-numbered legacy and plan prompts keep independent work on reload @qualification-file', async ({ page, appUrl }) => {
  test.skip(!process.env.APCY_SWEEP_QUALIFICATION, 'requires the mixed qualification build');
  const plans = [
    { program: 'Cybersecurity', title: 'Synthetic Paper Four', answer: null },
    { program: 'Cybersecurity', title: 'Synthetic Branching Plan', answer: 'D' },
    { program: 'Calculus BC', title: 'Synthetic Four Part Timing Plan', answer: 'C' },
  ];
  const keys: string[] = [];
  page.on('request', request => {
    if (isKeyScript(new URL(request.url()).pathname)) keys.push(request.url());
  });
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  const option = (id: string) => page.locator(`[data-option="${id}"]`);
  const done = page.getByRole('checkbox', { name: 'I have finished this question on paper' });
  const mark = page.getByRole('button', { name: 'Mark for Review' });
  const checkBlank = async () => {
    await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', '1');
    await expect(page.locator('[data-option][aria-checked="true"]')).toHaveCount(0);
    await expect(mark).toHaveAttribute('aria-pressed', 'false');
  };
  const legacyIds = [];
  for (const [form, answer] of [['exam-1', 'A'], ['exam-2', 'B']]) {
    const card = page.locator(`[data-exam="${form}"]`);
    await card.getByRole('button', { name: /^Choose/ }).click();
    await page.getByLabel(text.setupName).fill(form);
    await page.getByRole('button', { name: text.setupBegin, exact: true }).click();
    await page.getByRole('button', { name: text.introStart, exact: true }).click();
    await checkBlank();
    await option(answer).click();
    await mark.click();
    await page.getByRole('button', { name: 'More', exact: true }).click();
    await page.getByRole('menuitem', { name: text.moreExit, exact: true }).click();
    const dialog = page.getByRole('dialog', { name: text.exitTitle });
    await dialog.getByRole('checkbox').check();
    await dialog.getByRole('button', { name: text.moreExit, exact: true }).click();
    legacyIds.push(await page.locator('[data-attempt]').filter({ hasText: form }).getAttribute('data-attempt'));
  }

  for (const { program, title, answer } of plans) {
    await chooseProgram(page, program);
    await beginPlan(page, title);
    await startSection(page);
    await checkBlank();
    if (answer) await option(answer).click();
    else {
      await expect(done).not.toBeChecked();
      await done.check();
    }
    await mark.click();
    await leavePlan(page);
  }

  for (const { program, title, answer } of plans) {
    await page.reload();
    await chooseProgram(page, program);
    const resume = planCard(page, title).getByRole('button', { name: /^Resume / });
    await expect(resume).toBeVisible();
    await resume.click();
    if (answer) await expect(option(answer)).toHaveAttribute('aria-checked', 'true');
    else await expect(done).toBeChecked();
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
    await leavePlan(page);
  }
  for (const [index, answer] of ['A', 'B'].entries()) {
    await page.reload();
    await resumeFromHome(page, legacyIds[index]!);
    await expect(option(answer)).toHaveAttribute('aria-checked', 'true');
    await expect(mark).toHaveAttribute('aria-pressed', 'true');
  }
  expect(keys).toEqual([]);
});


for (const form of FIXTURE_PLANS) {
  test(`installed plan opens its first prompt offline: ${form} @qualification-file`, async ({ page, appUrl }) => {
    test.skip(!process.env.APCY_SWEEP_QUALIFICATION, 'requires the mixed qualification build');
    const entry = await planEntry(form);
    const requests: string[] = [];
    page.on('request', request => { requests.push(new URL(request.url()).pathname); });
    await page.goto(appUrl);
    await chooseProgram(page, entry.program_title!);
    await beginPlan(page, entry.title);
    await startSection(page);
    await expect(page.locator('.QuestionPane')).toHaveAttribute('data-question', '1');
    expect(requests.some(path => path.endsWith(`/exams/${form}/plan.js`))).toBe(true);
    expect(requests.filter(isKeyScript)).toEqual([]);
  });
}
