import { expect, test } from '@playwright/test';
import { advanceExamClock, expectBox } from './harness';

test('expectBox reports out-of-tolerance fixture values with the requirement id', async ({ page }) => {
  await page.setContent('<div id="box" style="width: 25px"></div>');
  await expect(expectBox(page.locator('#box'), 'FIXTURE-BOX')).rejects.toThrow(/FIXTURE-BOX/);
});

test('clock helper advances a countdown by 80 minutes in under one second', async ({ page }) => {
  await page.clock.install();
  await page.setContent('<output id="remaining">4800000</output><script>const deadline=Date.now()+4800000;setInterval(() => { document.querySelector("#remaining").textContent=String(Math.max(0, deadline-Date.now())); }, 1000)</script>');
  const started = performance.now();
  await advanceExamClock(page);
  expect(await page.locator('#remaining').textContent()).toBe('0');
  expect(performance.now() - started).toBeLessThan(1000);
});
