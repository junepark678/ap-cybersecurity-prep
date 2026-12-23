import type { Page } from '@playwright/test';
import { expect } from '../fixtures';
import { expectNoHorizontalOverflow } from '../harness';

// As in ADR 0002, use the effective CSS viewport of a 1280 × 768 window at 200%.
export async function checkIntegratedZoom(page: Page) {
  if (process.env.APCY_INTEGRATED !== '1') return;
  const viewport = page.viewportSize();
  if (!viewport) throw new Error('Zoom check needs a fixed viewport');
  try {
    await page.setViewportSize({ width: 640, height: 384 });
    await expect(page.locator('.QuestionPane')).toBeVisible();
    await expectNoHorizontalOverflow(page);
    const next = page.getByRole('button', { name: 'Next', exact: true });
    await next.focus();
    await expect(next).toBeFocused();
    await expect(next).toBeInViewport();
  } finally {
    await page.setViewportSize(viewport);
  }
}
