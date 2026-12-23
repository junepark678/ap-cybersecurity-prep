import { join } from 'node:path';
import { expect, type Page } from '@playwright/test';
import { FIXTURE_DISPLAY, readCompiledPlan, readPlanDisplay } from '../../scripts/plan-catalogue.mjs';
import { appRoot } from './paths';

// The versioned-form flow of #435 as a student meets it: Home lists the form, Choose opens its setup, Begin opens the
// sitting in the exam frame, and More holds Leave Attempt. The compiled fixtures live in e2e/fixtures/plans; refresh
// each with `uv run apcy compile-plan exams/fixtures/<form> -o app/e2e/fixtures/plans/<form>`.

export const planFixtures = join(appRoot, 'e2e', 'fixtures', 'plans');

export interface PlanEntry {
  id: string; title: string; directory: string; hash: string; manifestHash: string; profile: string; sections: number;
  program_title?: string; edition_title?: string; number?: number;
}

/** A compiled fixture's plan catalogue entry, as the development build lists it: named by the fixtures' display input. */
export const planEntry = async (form: string): Promise<PlanEntry> =>
  readCompiledPlan(join(planFixtures, form), `exams/${form}`, await readPlanDisplay(join(appRoot, FIXTURE_DISPLAY)));

/**
 * Serve a plan catalogue of `entries` alone and their forms' assets and figure files (ADR 0008) from the compiled
 * fixtures. Returns the paths requested, relative to exams/, in order.
 */
export async function routePlans(page: Page, entries: readonly PlanEntry[]) {
  const requests: string[] = [];
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript', body: `self.APCY_DATA={planCatalogue:${JSON.stringify(entries)}};`,
  }));
  const forms = entries.map(entry => entry.directory.slice('exams/'.length));
  await page.route(new RegExp(`/exams/(?:${forms.join('|')})/.+\\.(?:js|svg)$`), route => {
    // The suffix after the last /exams/, so the path holds under file:// too, where the app sits deeper than the root.
    const pathname = decodeURIComponent(new URL(route.request().url()).pathname);
    const path = pathname.slice(pathname.lastIndexOf('/exams/') + '/exams/'.length);
    requests.push(path);
    const contentType = path.endsWith('.svg') ? 'image/svg+xml' : 'application/javascript';
    return route.fulfill({ contentType, path: join(planFixtures, path) });
  });
  return requests;
}

/** A versioned form's card on Home, found by its title. */
export const planCard = (page: Page, title: string) =>
  page.locator('.ExamCard--plan').filter({ has: page.getByRole('heading', { name: title, exact: true }) });

/** Show the forms of `program` on Home where the catalogue holds more than one program. */
export async function chooseProgram(page: Page, program: string) {
  await page.getByRole('group', { name: 'Program' }).getByRole('radio', { name: program, exact: true }).check();
}

export type PlanTiming = 'Standard' | 'Time and a half' | 'Untimed';

/** Choose on a form's card: its setup opens with the title focused. */
export async function choosePlan(page: Page, title: string, setupTitle = title) {
  await planCard(page, title).getByRole('button', { name: /^Choose / }).press('Enter');
  await expect(page.getByRole('heading', { level: 1, name: setupTitle, exact: true })).toBeFocused();
}

/** Choose a form on Home, pick its timing in the setup and Begin: the first section's intro opens. */
export async function beginPlan(page: Page, title: string, timing: PlanTiming = 'Untimed', setupTitle = title) {
  await choosePlan(page, title, setupTitle);
  await page.getByRole('radio', { name: timing, exact: true }).check();
  await page.getByRole('button', { name: 'Begin', exact: true }).press('Enter');
}

/** Start the open section from its intro. */
export async function startSection(page: Page) {
  await page.getByRole('button', { name: 'Start', exact: true }).press('Enter');
}

/** The open prompt in the frame: its pane is a region named "Question N", or the included prompt's name. */
export const promptPane = (page: Page) => page.locator('.QuestionPane');

/** The footer's question button, which opens the navigator: "Question N of M". */
export const questionButton = (page: Page) => page.getByRole('contentinfo').locator('.Pill--question');

/** Go to the section's review page through the navigator. */
export async function openReview(page: Page) {
  await questionButton(page).press('Enter');
  await page.getByRole('button', { name: 'Go to Review Page' }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Check Your Work' })).toBeFocused();
}

/** On the review page, Next, then confirm the early end: the section ends. */
export async function confirmEnd(page: Page, beforeSubmit?: () => void) {
  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  const dialog = page.getByRole('dialog');
  await dialog.getByRole('checkbox').check();
  beforeSubmit?.();
  await dialog.getByRole('button', { name: 'End Section', exact: true }).press('Enter');
}

/** End the open section from any prompt: review, Next, and the early-end confirmation. */
export async function endSection(page: Page, beforeSubmit?: () => void) {
  await openReview(page);
  await confirmEnd(page, beforeSubmit);
}

/** Leave from the frame: More, Leave Attempt, its acknowledgment and Leave Attempt. Back to Home unless `stay`. */
export async function leavePlan(page: Page, { stay = false } = {}) {
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  // The menu acts on its own active row: a click picks the row itself.
  await page.getByRole('menuitem', { name: 'Leave Attempt' }).click();
  const dialog = page.getByRole('dialog', { name: 'Leave this attempt?' });
  await dialog.getByRole('checkbox').check();
  await dialog.getByRole('button', { name: 'Leave Attempt', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'You left this attempt' })).toBeFocused();
  if (!stay) await backHome(page);
}

/** Back to Home from a page of the sitting outside the frame. */
export async function backHome(page: Page) {
  await page.getByRole('button', { name: 'Back to Home', exact: true }).press('Enter');
  await expect(page.locator('.Home')).toBeVisible();
  // Home moves focus to the control that opened what closed (the attempt's Resume, B3.1) once it is drawn. Wait for it
  // to land, as a student sees it, before acting on Home: a key pressed earlier would follow focus to that control.
  await expect(page.locator('.Home :focus')).toHaveCount(1);
}

/** A saved attempt's Resume control on its form's card, numbered in the order the attempts were made. */
export const resumeButton = (page: Page, title: string, number: number) =>
  page.getByRole('button', { name: `Resume ${title} (${number})`, exact: true });

/** Export from the frame's More menu. */
export async function exportFromMore(page: Page) {
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await page.getByRole('menuitem', { name: 'Export Attempt' }).click();
}

/** Every saved v2 attempt record in local storage. */
export async function savedPlans(page: Page) {
  return page.evaluate(() => Object.entries(localStorage)
    .filter(([key]) => key.startsWith('apcy:v2:attempt:')).map(([, raw]) => JSON.parse(raw)));
}
