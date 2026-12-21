import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { beginPlan, endSection, planEntry, promptPane, routePlans, startSection } from './support/plan-flow';

const FORM = 'fx-sat-routing';
const TITLE = 'Synthetic Adaptive Routing';

test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const button = (scope: Page | Locator, name: string) => scope.getByRole('button', { name, exact: true });
const sheetOf = (page: Page) => page.getByRole('dialog', { name: 'Reference Sheet' });
const calculatorOf = (page: Page) => page.getByRole('dialog', { name: 'Calculator' });

async function toMath(page: Page, appUrl: string) {
  await routePlans(page, [await planEntry(FORM)]);
  await page.goto(appUrl);
  await beginPlan(page, TITLE);
  await startSection(page);
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await button(page, 'Skip Break').press('Enter');
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
}

test('explore', async ({ page, appUrl, shot }) => {
  await toMath(page, appUrl);
  await button(page, 'Reference').click();
  await expect(sheetOf(page)).toBeVisible();
  await shot('explore-sheet', 'viewport');
  await button(page, 'Calculator').click();
  await expect(calculatorOf(page)).toBeVisible();
  await shot('explore-both', 'viewport');
  await calculatorOf(page).locator('.Segmented__option').filter({ hasText: /^Graphing$/ }).click();
  await shot('explore-graphing', 'viewport');
  await shot('explore-sheet-only', sheetOf(page));
});
