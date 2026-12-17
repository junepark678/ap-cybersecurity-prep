import { expect, test } from '@playwright/test';
import { shot } from './harness';

test('placeholder opens over HTTP', async ({ page }, testInfo) => {
  await page.goto('/');
  await expect(page.locator('body')).toBeVisible();
  await shot(page, `placeholder-${testInfo.project.name}`);
});
