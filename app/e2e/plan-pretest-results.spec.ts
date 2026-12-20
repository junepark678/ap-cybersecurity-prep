import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { text } from '../src/text/catalogue';
import { appRoot } from './support/paths';

// #361: a form whose parts hold pretest items opens its results. fx-branch has one in every module, and the loader
// forbids a key for one. Both routes are sat, since each takes different modules. Refresh the compiled copy with
// `uv run apcy compile-plan exams/fixtures/fx-branch -o app/e2e/fixtures/plans/fx-branch`.
const directory = join(appRoot, 'e2e', 'fixtures', 'plans', 'fx-branch');
let entry: { id: string; directory: string; hash: string; manifestHash: string; title: string };

test.beforeAll(async () => {
  const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string; plan: { title: string } } }> = {};
  runInNewContext(await readFile(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
  const id = 'cyber/1/fx-branch';
  const { exam_hash, payload } = registry[`${id}/plan`];
  entry = { id, directory: 'exams/fx-branch', hash: exam_hash, manifestHash: payload.manifest_hash, title: payload.plan.title };
});

async function open(page: Page, appUrl: string) {
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript', body: `self.APCY_DATA={planCatalogue:${JSON.stringify([entry])}};`
  }));
  await page.route(/\/exams\/fx-branch\/.+\.js$/, route => {
    const pathname = decodeURIComponent(new URL(route.request().url()).pathname);
    return route.fulfill({ contentType: 'application/javascript', path: join(directory, '..', pathname.slice(pathname.lastIndexOf('/exams/') + '/exams/'.length)) });
  });
  await page.goto(appUrl);
  await page.getByLabel('Timing').selectOption('untimed');
}

/** The scored questions of each part by the key to choose, for a sitting that takes the upper branch of both routes. */
const UPPER: Record<string, string[]> = { r1: ['A', 'B', 'B'], 'r2-upper': ['A', 'B'], m1: ['A', 'B', 'C'], 'm2-upper': ['A'] };
const LOWER = ['r1', 'r2-lower', 'm1', 'm2-lower'];
const COUNTS: Record<string, number> = { r1: 4, 'r2-upper': 3, 'r2-lower': 3, m1: 4, 'm2-upper': 2, 'm2-lower': 2 };

async function sit(page: Page, parts: string[], answers: (part: string) => string[]) {
  await page.getByRole('button', { name: `Start ${entry.title}`, exact: true }).click();
  for (const [index, part] of parts.entries()) {
    await page.getByRole('button', { name: 'Start', exact: true }).click();
    const given = answers(part);
    for (let number = 1; number <= COUNTS[part]; number++) {
      const letter = given[number - 1];
      if (letter) await page.getByRole('radio', { name: letter, exact: true }).check();
      if (number < COUNTS[part]) await page.getByRole('button', { name: 'Next', exact: true }).click();
    }
    await page.getByRole('button', { name: 'Review', exact: true }).click();
    await page.getByRole('button', { name: 'End Part', exact: true }).click();
    await page.getByRole('button', { name: 'Confirm End Part' }).click();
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
    await page.getByRole('button', { name: `Resume ${entry.title} (1)`, exact: true }).click();
    await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(page.locator('[data-results="plan"]')).toContainText(text.summaryPretest);
  });
}
