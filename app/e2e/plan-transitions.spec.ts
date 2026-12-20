import { execFileSync } from 'node:child_process';
import { mkdtemp, readFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { repoRoot } from './support/paths';

let work: string;
const forms = ['fx-branch', 'fx-paper4'] as const;
const entries: { id: string; directory: string; hash: string; manifestHash: string; title: string }[] = [];

test.beforeAll(async () => {
  work = await mkdtemp(join(tmpdir(), 'apcy-plan-e2e-'));
  for (const form of forms) {
    const directory = join(work, form);
    execFileSync('uv', ['run', '--offline', '--locked', 'apcy', 'compile-plan', `exams/fixtures/${form}`, '-o', directory], {
      cwd: repoRoot, stdio: 'pipe'
    });
    const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string; plan: { title: string } } }> = {};
    runInNewContext(await readFile(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
    const id = `cyber/1/${form}`;
    const { exam_hash, payload } = registry[id + '/plan'];
    entries.push({ id, directory: `exams/${form}`, hash: exam_hash, manifestHash: payload.manifest_hash, title: payload.plan.title });
  }
});

test.afterAll(async () => { if (work) await rm(work, { recursive: true, force: true }); });

async function open(page: Page, appUrl: string) {
  const requests: string[] = [];
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript',
    body: `self.APCY_DATA={planCatalogue:${JSON.stringify(entries)}};`
  }));
  await page.route(/\/exams\/fx-(?:branch|paper4)\/.+\.js$/, route => {
    const path = new URL(route.request().url()).pathname.slice('/exams/'.length);
    requests.push(path);
    return route.fulfill({ contentType: 'application/javascript', path: join(work, path) });
  });
  await page.goto(appUrl);
  await page.getByLabel('Timing').selectOption('untimed');
  return requests;
}

async function finish(page: Page) {
  await page.getByRole('button', { name: 'Review', exact: true }).press('Enter');
  await page.getByRole('button', { name: 'End Part', exact: true }).press('Enter');
  await page.getByRole('button', { name: 'Confirm End Part' }).press('Enter');
}

async function startPart(page: Page) {
  await page.getByRole('button', { name: 'Start', exact: true }).press('Enter');
}

test.describe('plan at 200% effective zoom in a narrow window', () => {
  // Same effective CSS viewport and device density representation as the reader zoom tests.
  test.use({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 2 });

  test('keyboard review, focus and route commit stay inside the selected branch', async ({ page, appUrl, shot }) => {
    const requests = await open(page, appUrl);
    await page.getByRole('button', { name: 'Start Synthetic Branching Plan' }).press('Enter');
    await startPart(page);
    await expect(page.getByRole('heading', { name: 'Question 1' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.locator('summary')).toBeFocused();
    await page.keyboard.press('Tab');
    const first = page.getByRole('radio', { name: 'A', exact: true });
    await expect(first).toBeFocused();
    await page.keyboard.press('Space');
    await expect(first).toBeChecked();
    await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
    await expect(page.getByRole('heading', { name: 'Question 2' })).toBeFocused();
    await page.getByRole('radio', { name: 'B', exact: true }).press('Space');
    await page.getByRole('button', { name: 'Review', exact: true }).press('Enter');
    await expect(page.getByRole('heading', { name: 'Review' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Question 1', exact: true })).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(first).toBeChecked();

    const metrics = await page.evaluate(() => ({
      viewport: innerWidth, width: document.documentElement.scrollWidth, scale: devicePixelRatio
    }));
    expect(metrics).toEqual({ viewport: 320, width: 320, scale: 2 });
    await page.getByRole('button', { name: 'Review', exact: true }).scrollIntoViewIfNeeded();
    await expect(page.getByRole('button', { name: 'Review', exact: true })).toBeInViewport();
    await shot('keyboard-at-200-percent', 'viewport');
    await finish(page);
    await expect(page.getByRole('heading', { name: 'Part 2' })).toBeFocused();
    expect(requests).toEqual([
      'fx-branch/plan.js', 'fx-branch/questions/r1.js', 'fx-branch/route-keys/r1.js', 'fx-branch/questions/r2-upper.js'
    ]);
    const checkpoint = await page.evaluate(() => Object.entries(localStorage).find(([key]) => key.startsWith('apcy:v2:route:'))?.[1]);
    expect(JSON.parse(checkpoint ?? 'null')).toEqual({ branch: 'upper', rule: { kind: 'min-correct', v: 1, threshold: 2 } });
  });
});

test('reopening preserves work between independent attempts and includes are readable without editing', async ({ page, appUrl }) => {
  await open(page, appUrl);
  const begin = page.getByRole('button', { name: 'Start Synthetic Paper Four' });
  const done = page.getByRole('checkbox', { name: 'I completed this question on paper' });
  const mark = page.getByRole('checkbox', { name: 'Mark for review' });
  const leave = page.getByRole('button', { name: 'Leave Attempt' });
  await begin.press('Enter');
  await startPart(page);
  await done.check();
  await mark.check();
  await leave.press('Enter');

  await begin.press('Enter');
  await startPart(page);
  await expect(done).not.toBeChecked();
  await expect(mark).not.toBeChecked();
  await leave.press('Enter');

  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)', exact: true }).press('Enter');
  await expect(done).toBeChecked();
  await expect(mark).toBeChecked();
  await finish(page);
  await startPart(page);
  await finish(page);
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await startPart(page);
  await finish(page);
  await startPart(page);

  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  await expect(page.getByText('Earlier prompt · read only')).toBeVisible();
  await expect(done).toBeChecked();
  await expect(done).toBeDisabled();
  await leave.press('Enter');
  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (2)', exact: true }).press('Enter');
  await expect(done).toBeEnabled();
  await expect(done).not.toBeChecked();
  await expect(mark).not.toBeChecked();
});
