import { expect, test } from '@playwright/test';

test('placeholder opens from file URL and rejects attempted network traffic', async ({ page }) => {
  const attempted: string[] = [];
  let seededBlocked = false;
  page.on('request', request => {
    if (!request.url().startsWith('file:') && request.url() !== 'https://example.invalid/seeded') attempted.push(request.url());
  });
  await page.route('**/*', async route => {
    const url = route.request().url();
    if (!url.startsWith('file:')) {
      if (url === 'https://example.invalid/seeded') seededBlocked = true;
      else attempted.push(url);
      await route.abort('blockedbyclient');
      return;
    }
    await route.continue();
  });
  await page.goto('file://' + process.env.APCY_FILE_FIXTURE + '/index.html');
  await expect(page.locator('body')).toBeVisible();
  await page.evaluate(() => fetch('https://example.invalid/seeded').catch(() => undefined));
  expect(seededBlocked, 'The seeded external request must be intercepted and aborted').toBe(true);
  expect(attempted, 'Any network request in file mode fails this test').toEqual([]);
});
