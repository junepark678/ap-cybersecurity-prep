import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { text } from '../src/text/catalogue';
import { beginPlan, endSection, planEntry, resumeButton, routePlans, startSection, type PlanEntry } from './support/plan-flow';

// #361: a form whose parts hold pretest items opens its results. fx-branch has one in every module, and the loader
// forbids a key for one. Both routes are sat, since each takes different modules. Refresh the compiled copy with
// `uv run apcy compile-plan exams/fixtures/fx-branch -o app/e2e/fixtures/plans/fx-branch`.
let entry: PlanEntry;

test.beforeAll(async () => { entry = await planEntry('fx-branch'); });

async function open(page: Page, appUrl: string) {
  await routePlans(page, [entry]);
  await page.goto(appUrl);
}

/** The scored questions of each part by the key to choose, for a sitting that takes the upper branch of both routes. */
const UPPER: Record<string, string[]> = { r1: ['A', 'B', 'B'], 'r2-upper': ['A', 'B'], m1: ['A', 'B', 'C'], 'm2-upper': ['A'] };
const LOWER = ['r1', 'r2-lower', 'm1', 'm2-lower'];
const COUNTS: Record<string, number> = { r1: 4, 'r2-upper': 3, 'r2-lower': 3, m1: 4, 'm2-upper': 2, 'm2-lower': 2 };

async function sit(page: Page, parts: string[], answers: (part: string) => string[]) {
  await beginPlan(page, entry.title);
  for (const [index, part] of parts.entries()) {
    await startSection(page);
    const given = answers(part);
    for (let number = 1; number <= COUNTS[part]; number++) {
      const letter = given[number - 1];
      if (letter) await page.locator(`[role="radio"][data-option="${letter}"]`).check();
      if (number < COUNTS[part]) {
        await page.getByRole('button', { name: 'Next', exact: true }).click();
        await expect(page.locator(`.QuestionPane[data-item="${entry.id.split('/').pop()}-${part}-q0${number + 1}"]`)).toBeVisible();
      }
    }
    await endSection(page);
    if (index === 1) await page.getByRole('button', { name: 'Skip Break' }).click();
  }
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
}

for (const [route, parts, answers] of [
  ['upper', Object.keys(UPPER), (part: string) => UPPER[part]],
  ['lower', LOWER, () => []],
] as const) {
  test(`${route} route: results open, say pretest questions are left out, and offer nothing to mark`, async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    await sit(page, parts, answers);
    const results = page.locator('[data-results="plan"]');
    await expect(results).toBeVisible();
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(results).toContainText(text.summaryPretest);
    await expect(page.getByRole('tab', { name: 'Mark written questions' })).toHaveCount(0);
    await expect(page.getByRole('tab', { name: 'Summary' })).toBeVisible();
    await shot(`pretest-results-${route}`);
    // Reopening reads the saved attempt again and gets the same results.
    await page.reload();
    await resumeButton(page, entry.title, 1).click();
    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(page.locator('[data-results="plan"]')).toContainText(text.summaryPretest);
  });
}
