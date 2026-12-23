import { integratedRun } from './support/integrated-run.ts';
import { checkIntegratedZoom } from './support/integrated-zoom';
import { readFileSync, writeFileSync } from 'node:fs';
import { expect, test } from './fixtures';
import type { TestInfo } from '@playwright/test';
import { beginPlan, chooseProgram, endSection, exportFromMore, leavePlan, planCard, promptPane, resumeButton, savedPlans, startSection } from './support/plan-flow';
import { integratedCandidates } from './support/integrated-candidates.ts';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';

const modules = [
  { id: 'mcq-a', count: 29, kind: 'choice' }, { id: 'mcq-b', count: 13, kind: 'choice' },
  { id: 'frq-a', count: 2, kind: 'paper' }, { id: 'frq-b', count: 4, kind: 'paper' },
] as const;
// Frozen in this browser spec from the approved item keys. The rendered production grader is checked against this list.
const KEYS: Record<string, [string, string]> = {
  'bc-1': ['DABBCCBDBDCDDBCCABABDAACACADA', 'ADDABDCACBCCB'],
  'bc-2': ['BBACABADDCACBACABDBDDBBCDCCAD', 'CDCDBABDDCBAA'],
  'bc-3': ['CDDBACDBDBCBABCAACBCDBCDADAAC', 'CBADCDABCABDA'],
  'bc-4': ['CACDAADDBCDBBCBBDCADCABCDABAD', 'DAACBBCDBBDAC'],
  'bc-5': ['ABACDACDADCDCBDCBACADBDBBAACB', 'CBDAACCDDBBCA'],
};
const FORMS = process.env.APCY_INTEGRATED === '1' ? Object.keys(KEYS) : ['bc-1'];
const candidates = process.env.APCY_INTEGRATED === '1'
  ? integratedCandidates(process.env.APCY_CANDIDATE_MANIFEST, 'calculus-bc/may-2027/', FORMS, 'BC') : undefined;
const displayTitle = (form: string) => `Practice Exam ${form.slice(-1)}`;
const setupTitle = (form: string) => `Calculus BC practice form ${form.slice(-1)}`;
const TITLE = setupTitle('bc-1');
async function beginForm(page: import('@playwright/test').Page, form: string) {
  await planCard(page, displayTitle(form)).getByRole('button', { name: /^Choose / }).press('Enter');
  await expect(page.getByRole('heading', { level: 1, name: setupTitle(form), exact: true })).toBeFocused();
  await page.getByRole('radio', { name: 'Standard', exact: true }).check();
  await page.getByRole('button', { name: 'Begin', exact: true }).press('Enter');
  if (candidates) {
    expect(process.env.APCY_INTEGRATED_REVISION).toMatch(/^[a-f0-9]{40}$/);
    await expect.poll(async () => {
      const record = (await savedPlans(page))[0] as { snapshot: PlanSnapshot } | undefined;
      return [record?.snapshot.examId, record?.snapshot.examHash];
    }).toEqual([`calculus-bc/may-2027/${form}`, candidates[form]]);
  }
}
const expectedKey = (form: string, module: string, q: number) => {
  const keyIndex = module === 'mcq-a' ? 0 : 1;
  return KEYS[form][keyIndex][q - 1];
};
const report = async (testInfo: TestInfo, form: string, mode: string, details: object) => {
  const path = testInfo.outputPath(`${form}-${mode}-coverage-score.json`);
  const identity = candidates ? {
    ...integratedRun()?.metadata, project: testInfo.project.name, planId: `calculus-bc/may-2027/${form}`, planHash: candidates[form], revision: process.env.APCY_INTEGRATED_REVISION,
  } : {};
  writeFileSync(path, JSON.stringify({ form, mode, ...identity, ...details }, null, 2));
  await testInfo.attach(`${form}-${mode}-coverage-score`, { path, contentType: 'application/json' });
};

for (const form of FORMS) {
  if (form === 'bc-1' && process.env.APCY_INTEGRATED === '1') {
    test('bc-1 exported attempt rejects a damaged file and recovers in a clean context', async ({ page, appUrl, browser }, info) => {
      await page.clock.install();
      await page.goto(appUrl);
      await chooseProgram(page, 'Calculus BC');
      await beginForm(page, form);
      await startSection(page);
      const response = page.getByRole('radio', { name: new RegExp(`^${expectedKey(form, 'mcq-a', 1)}\\s`) });
      await response.check();
      await expect(page.getByRole('timer', { name: 'Time remaining' })).toHaveText('62:00');

      const download = page.waitForEvent('download');
      await exportFromMore(page);
      const exported = JSON.parse(readFileSync((await (await download).path())!, 'utf8'));
      expect(exported).toMatchObject({ format: 'apcy-attempt', version: 2, examId: 'calculus-bc/may-2027/bc-1', examHash: expect.any(String) });
      if (candidates) expect(exported.examHash).toBe(candidates[form]);
      const exportedState = exported.snapshot.state;
      const firstItem = `${form}-mcq-a-q01`;
      expect(exportedState.items[firstItem].response).toBe(expectedKey(form, 'mcq-a', 1));
      expect(exportedState.phase).toMatchObject({ kind: 'item', id: firstItem });

      await leavePlan(page);
      const savedBefore = await savedPlans(page);
      await page.locator('.Home__file').setInputFiles({
        name: 'damaged-attempt.json', mimeType: 'application/json',
        buffer: Buffer.from(JSON.stringify({ ...exported, version: 99 })),
      });
      await expect(page.locator('#home-outcome .Notice--warning')).toBeVisible();
      expect(await savedPlans(page)).toEqual(savedBefore);

      const cleanContext = await browser.newContext();
      try {
        const recovery = await cleanContext.newPage();
        await recovery.clock.install();
        await recovery.goto(appUrl);
        await recovery.locator('.Home__file').setInputFiles({
          name: 'bc-1-attempt.json', mimeType: 'application/json', buffer: Buffer.from(JSON.stringify(exported)),
        });
        await expect(recovery.getByText('The attempt file was imported.')).toBeVisible();
        await chooseProgram(recovery, 'Calculus BC');
        await resumeButton(recovery, setupTitle(form), 1).click();
        await expect(recovery.getByRole('timer', { name: 'Time remaining' })).toHaveText(/^(62:00|61:[0-5]\d)$/);
        await expect(recovery.getByRole('radio', { name: new RegExp(`^${expectedKey(form, 'mcq-a', 1)}\\s`) })).toBeChecked();
        const recovered = await savedPlans(recovery);
        expect(recovered).toHaveLength(1);
        expect(recovered[0].snapshot.id).toBe(exported.snapshot.id);
        expect(recovered[0].snapshot.examId).toBe(exported.examId);
        expect(recovered[0].snapshot.examHash).toBe(exported.examHash);
        expect(recovered[0].snapshot.state.items).toEqual(exportedState.items);
        expect(recovered[0].snapshot.state.phase).toEqual(exportedState.phase);
        expect(recovered[0].snapshot.state.deadline).toBe(exportedState.deadline);
        expect(recovered[0].snapshot.state.left).toBe(exportedState.left);
      } finally {
        await cleanContext.close();
      }
      await report(info, form, 'recovery', { rejectedMalformed: true, restored: true });
    });
  }

  test(`${form} full sitting: every item, frozen-key tally, FRQ marks, tools, save and score`, async ({ page, appUrl }, testInfo) => {
    test.setTimeout(300_000);
    const answerRequests: string[] = [];
    page.on('request', request => { if (/\/answers\//.test(request.url())) answerRequests.push(new URL(request.url()).pathname); });
    await page.goto(appUrl);
    await expect(page.locator('.Home')).toContainText(displayTitle(form));
    await chooseProgram(page, 'Calculus BC');
    if (candidates) await beginForm(page, form);
    else await beginPlan(page, TITLE, 'Standard');
    const visited: string[] = [];
    let earlyAnswerRequestCount = 0;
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
        await calculator.focus();
        await page.keyboard.press('Enter');
        await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
        await page.keyboard.press('Escape');
      }
      for (let n = 1; n <= module.count; n++) {
        const item = `${form}-${module.id}-q${String(n).padStart(2, '0')}`;
        visited.push(item);
        await expect(promptPane(page)).toHaveAttribute('data-item', item);
        if (module.kind === 'choice') {
          const choice = candidates
            ? page.getByRole('radio', { name: new RegExp(`^${expectedKey(form, module.id, n)}\\s`) })
            : page.getByRole('radio', { name: /^(A|B|C|D) / }).first();
          if (candidates && n === 1 && module.id === 'mcq-a') {
            await choice.focus(); await page.keyboard.press('Space');
            await expect(choice).toBeChecked();
            await checkIntegratedZoom(page);
          } else await choice.check();
        } else {
          await expect(promptPane(page)).toBeVisible();
          const parts = page.getByRole('checkbox');
          const partCount = await parts.count();
          expect(partCount).toBeGreaterThan(0);
          for (let part = 0; part < partCount; part++) await parts.nth(part).check();
        }
        if (n < module.count) await page.getByRole('button', { name: 'Next', exact: true }).click();
      }
      // Check the full pre-submission boundary, including the last module, using the observed count.
      earlyAnswerRequestCount = answerRequests.length;
      expect(earlyAnswerRequestCount).toBe(0);
      await endSection(page);
    }
    expect(visited).toHaveLength(48);
    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeVisible();
    await expect(page.getByRole('tab', { name: 'Mark written questions' })).toBeVisible();
    await page.getByRole('tab', { name: 'Mark written questions' }).click();
    const criteria = page.locator('[data-criterion]');
    const questions = page.getByRole('tab').filter({ hasText: /^Section [34], question / });
    await expect(questions).toHaveCount(6);
    let criterionCount = 0;
    for (let q = 0; q < 6; q++) {
      await questions.nth(q).click();
      const count = await criteria.count();
      expect(count).toBeGreaterThan(0);
      for (let i = 0; i < count; i++) {
        const earned = candidates ? true : criterionCount % 2 === 0;
        await criteria.nth(i).getByRole('radio', { name: earned ? 'Earned' : 'Not earned', exact: true }).check();
        criterionCount++;
      }
    }
    expect(criterionCount).toBe(54);
    await expect(page.getByRole('status').first()).toBeVisible();
    await page.reload();
    await chooseProgram(page, 'Calculus BC');
    await resumeButton(page, setupTitle(form), 1).click();
    await expect(page.getByRole('tab', { name: 'Mark written questions' })).toBeVisible();
    await page.getByRole('tab', { name: 'Summary' }).click();
    const keyedCorrect = candidates ? 42 : 11;
    const rubricPoints = candidates ? 54 : 27;
    const score = Math.round((50 * keyedCorrect / 42 + 50 * rubricPoints / 54) * 10) / 10;
    const expectedTally = !candidates && process.env.APCY_BC_NEGATIVE_SEED === '1' ? '12/42' : `${keyedCorrect}/42`;
    await expect(page.getByRole('region', { name: 'Keyed questions by section' })).toContainText(expectedTally);
    await expect(page.getByRole('region', { name: 'Rubric-scored work' })).toContainText(`${rubricPoints}/54`);
    await expect(page.getByRole('region', { name: 'Practice composite (local estimate)' })).toContainText(`${score.toFixed(1)}%`);
    expect([...new Set(answerRequests)].sort()).toEqual([
      `/exams/${form}/answers/frq-a.js`, `/exams/${form}/answers/frq-b.js`,
      `/exams/${form}/answers/mcq-a.js`, `/exams/${form}/answers/mcq-b.js`,
    ]);
    await report(testInfo, form, process.env.APCY_INTEGRATED === '1' ? 'integrated' : 'pilot', {
      itemIds: visited, itemCount: visited.length, frozenKeyCounts: { correct: keyedCorrect, total: 42 },
      frqQuestions: 6, frqCriteriaMarked: criterionCount, composite: `${score.toFixed(1)}%`, earlyAnswerRequests: earlyAnswerRequestCount,
      answerAssetsAfterCompletion: [...new Set(answerRequests)].sort(),
    });
    if (!candidates) {
      await page.getByRole('tab', { name: 'Mark written questions' }).click();
      await questions.first().click();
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
    }
  });

  test(`${form} simulated timing: limits, sleep recovery, return after reload, and locked tools`, async ({ page, appUrl }, testInfo) => {
    await page.clock.install();
    await page.goto(appUrl);
    await chooseProgram(page, 'Calculus BC');
    if (candidates) await beginForm(page, form);
    else await beginPlan(page, TITLE, 'Standard');
    await startSection(page);
    const timer = page.getByRole('timer', { name: 'Time remaining' });
    await expect(timer).toHaveText('62:00');
    await page.clock.runFor(62 * 60_000);
    await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
    await startSection(page);
    await expect(timer).toHaveText('38:00');
    await page.evaluate(() => { document.dispatchEvent(new Event('visibilitychange')); });
    await page.clock.fastForward(60_000);
    await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
    await expect(timer).toHaveText(/^(37:00|36:5[0-9])$/);
    await page.clock.runFor(37 * 60_000);
    await expect(page.getByRole('heading', { name: 'Section 2 is over. Take a short break.' })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Skip Break' })).toBeVisible();
    await page.clock.runFor(10 * 60_000 - 1_000);
    await expect(page.getByRole('button', { name: 'Skip Break' })).toBeVisible();
    await page.clock.runFor(1_000);
    await expect(page.getByRole('button', { name: 'Resume Testing' })).toBeVisible();
    await page.reload();
    await chooseProgram(page, 'Calculus BC');
    await resumeButton(page, candidates ? setupTitle(form) : TITLE, 1).click();
    await page.getByRole('button', { name: 'Resume Testing' }).click();
    await expect(page.getByRole('heading', { name: 'Section 3', exact: true })).toBeFocused();
    await startSection(page);
    const calculator = page.getByRole('button', { name: 'Calculator', exact: true });
    await calculator.focus();
    await page.keyboard.press('Enter');
    await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
    await page.keyboard.press('Escape');
    await page.clock.runFor(30 * 60_000 - 5_000);
    await calculator.focus();
    await page.keyboard.press('Enter');
    await expect(page.getByRole('dialog', { name: 'Calculator' })).toBeVisible();
    await page.clock.runFor(5_000);
    await expect(page.getByRole('heading', { name: 'Section 4', exact: true })).toBeFocused();
    await expect(page.getByRole('dialog', { name: 'Calculator' })).toHaveCount(0);
    await expect(page.getByRole('button', { name: 'Calculator', exact: true })).toHaveCount(0);
    await startSection(page);
    await expect(timer).toHaveText('60:00');
    await page.clock.runFor(60 * 60_000);
    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    await report(testInfo, form, 'timing', { sectionMinutes: [62, 38, 30, 60], breakMinutes: 10, reloadVerified: true, toolAccessVerified: true });
  });
}
