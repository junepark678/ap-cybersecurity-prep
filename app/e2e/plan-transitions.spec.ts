import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { runInNewContext } from 'node:vm';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { appRoot } from './support/paths';

// Refresh each directory with apcy compile-plan exams/fixtures/<form> -o app/e2e/fixtures/plans/<form>.
const fixtures = join(appRoot, 'e2e', 'fixtures', 'plans');
const forms = ['fx-branch', 'fx-paper4', 'fx-bc-timed'] as const;
const entries: { id: string; directory: string; hash: string; manifestHash: string; title: string }[] = [];

test.beforeAll(async () => {
  for (const form of forms) {
    const directory = join(fixtures, form);
    const registry: Record<string, { exam_hash: string; payload: { manifest_hash: string; plan: { title: string } } }> = {};
    runInNewContext(await readFile(join(directory, 'plan.js'), 'utf8'), { self: { APCY_DATA: registry } });
    const id = `${form === 'fx-bc-timed' ? 'calculus-bc/may-2027' : 'cyber/1'}/${form}`;
    const { exam_hash, payload } = registry[id + '/plan'];
    entries.push({ id, directory: `exams/${form}`, hash: exam_hash, manifestHash: payload.manifest_hash, title: payload.plan.title });
  }
});

async function routePlans(page: Page) {
  const requests: string[] = [];
  await page.route('**/exams/catalog.js', route => route.fulfill({
    contentType: 'application/javascript',
    body: `self.APCY_DATA={planCatalogue:${JSON.stringify(entries)}};`
  }));
  await page.route(/\/exams\/fx-(?:branch|paper4|bc-timed)\/.+\.js$/, route => {
    const path = new URL(route.request().url()).pathname.slice('/exams/'.length);
    requests.push(path);
    return route.fulfill({ contentType: 'application/javascript', path: join(fixtures, path) });
  });
  return requests;
}

async function open(page: Page, appUrl: string) {
  const requests = await routePlans(page);
  await page.goto(appUrl);
  await page.getByLabel('Timing').selectOption('untimed');
  return requests;
}

test('BC fixture preserves independent attempts', async ({ page, appUrl }) => {
  await open(page, appUrl);
  const launch = page.getByRole('button', { name: 'Start Synthetic Four Part Timing Plan' });
  await launch.press('Enter');
  await startPart(page);
  await expect(page.getByRole('heading', { name: 'Question 1' })).toBeFocused();
  const response = page.getByRole('radio', { name: 'Placeholder A', exact: true });
  await response.press('Space');
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  await launch.press('Enter');
  await startPart(page);
  await expect(response).not.toBeChecked();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  await page.getByRole('button', { name: 'Resume Synthetic Four Part Timing Plan (1)', exact: true }).press('Enter');
  await expect(response).toBeChecked();
});

for (const scale of [1, 2]) {
  test.describe(`BC timed sitting at ${scale * 100}% effective zoom`, () => {
    test.use({ viewport: { width: 320, height: 420 }, deviceScaleFactor: scale });

    test('walks four timed parts with part-local tools and a read-only include', async ({ page, appUrl }) => {
      const { outputFiles: [script] } = await build({
        entryPoints: [join(appRoot, 'e2e', 'support', 'bc-tool-policy.tsx')],
        bundle: true, write: false, loader: { '.css': 'empty' }
      });
      await routePlans(page);
      await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script.text }));
      await page.clock.install();
      await page.goto(appUrl);

      const calculator = page.getByLabel('Calculator policy');
      const reference = page.getByLabel('Reference policy');
      const timer = page.getByRole('timer', { name: 'Time remaining' });
      const paper = page.getByRole('checkbox', { name: 'I completed this question on paper' });
      async function assertTools(graphing: boolean) {
        if (graphing) await expect(calculator).toHaveText('graphing / clear');
        else await expect(calculator).toHaveCount(0);
        await expect(reference).toHaveCount(0);
      }

      const parts = [
        { minutes: 62, count: 29, graphing: false },
        { minutes: 38, count: 13, graphing: true },
        { minutes: 30, count: 2, graphing: true },
        { minutes: 60, count: 4, graphing: false }
      ];
      for (const [index, { minutes, count, graphing }] of parts.entries()) {
        await expect(page.getByRole('heading', { name: `Part ${index + 1}`, exact: true })).toBeFocused();
        await assertTools(false);
        await startPart(page);
        await expect(timer).toContainText(`${minutes}:00`);
        await assertTools(graphing);
        if (index === 2) await paper.check();
        if (index === 3) {
          const next = page.getByRole('button', { name: 'Next', exact: true });
          for (let question = 0; question < count; question++) await next.press('Enter');
          await expect(page.getByText('Earlier prompt · read only')).toBeVisible();
          await expect(paper).toBeChecked();
          await expect(paper).toBeDisabled();
          await assertTools(false);
        }
        await page.getByRole('button', { name: 'Review', exact: true }).press('Enter');
        await expect(page.getByRole('listitem')).toHaveCount(count);
        await expect(page.getByRole('button', { name: new RegExp(`^Part ${index + 1}, Question `) })).toHaveCount(count);
        await assertTools(graphing);
        expect(await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth, devicePixelRatio]))
          .toEqual([320, 320, scale]);
        await page.clock.fastForward(minutes * 60_000);
        if (index === 1) {
          await expect(page.getByRole('heading', { name: 'Take a short break.' })).toBeFocused();
          await expect(timer).toContainText('10:00');
          await assertTools(false);
          await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
        }
      }
      await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
      await assertTools(false);
    });
  });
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
    await page.getByRole('checkbox', { name: 'Mark for review' }).check();
    await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
    await expect(page.getByRole('heading', { name: 'Question 2' })).toBeFocused();
    await page.getByRole('radio', { name: 'B', exact: true }).press('Space');
    await page.getByRole('button', { name: 'Review', exact: true }).press('Enter');
    await expect(page.getByRole('heading', { name: 'Review' })).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Part 1, Question 1, Answered, Marked for review', exact: true })).toBeFocused();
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

test('timing controls, timer announcements and Resume stay consistent while opening another attempt', async ({ page, appUrl }) => {
  await open(page, appUrl);
  const timing = page.getByLabel('Timing');
  const early = page.getByRole('checkbox', { name: 'Allow early finish' });
  await expect(early).toBeChecked();
  await expect(early).toBeDisabled();
  await timing.selectOption('standard');
  await early.uncheck();
  await timing.selectOption('untimed');
  await expect(early).toBeChecked();
  await expect(early).toBeDisabled();
  await timing.selectOption('standard');
  await expect(early).not.toBeChecked();

  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await expect(page.getByRole('status')).toHaveText('Part 1');
  await startPart(page);
  const timer = page.getByRole('timer', { name: 'Time remaining' });
  await expect(timer).toBeVisible();
  await expect(page.getByRole('status')).toBeEmpty();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');

  const resume = page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)', exact: true });
  await expect(resume).toBeEnabled();
  let release!: () => void;
  const pending = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/exams/fx-branch/plan.js', async route => {
    await pending;
    await route.fallback();
  });
  try {
    await page.getByRole('button', { name: 'Start Synthetic Branching Plan' }).press('Enter');
    await expect(resume).toBeDisabled();
  } finally {
    release();
  }
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();
});
