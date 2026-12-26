import type { Page } from '@playwright/test';
import { trainerText } from '../../src/text/trainer.ts';

/** From the exam app's first page into the Trainer. It opens there by itself when the Trainer was used last (#674). */
export async function enterTrainer(page: Page): Promise<void> {
  const home = page.getByRole('button', { name: trainerText.homeOpen, exact: true });
  await home.or(page.locator('.Trainer')).first().waitFor();
  if (await home.isVisible()) await home.click();
}
