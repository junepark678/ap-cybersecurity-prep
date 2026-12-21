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
    // The suffix after the last /exams/, so the path holds under file:// too, where the app sits deeper than the root.
    const pathname = decodeURIComponent(new URL(route.request().url()).pathname);
    const path = pathname.slice(pathname.lastIndexOf('/exams/') + '/exams/'.length);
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

async function openBcToolPolicy(page: Page, appUrl: string, mode = '') {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e', 'support', 'bc-tool-policy.tsx')],
    bundle: true, write: false, loader: { '.css': 'empty' }
  });
  await routePlans(page);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script.text }));
  await page.goto(mode ? new URL(`?${mode}`, appUrl).href : appUrl);
}

test('a persistent first part publishes only the empty calculator reset', async ({ page, appUrl }) => {
  await openBcToolPolicy(page, appUrl, 'persistent');
  await expect(page.getByRole('heading', { name: 'Part 1', exact: true })).toBeVisible();
  expect(await page.evaluate(() => window.bcBoundary!.updates.map(update => update.rows))).toEqual([[]]);
  expect(await savedPlans(page)).toHaveLength(1);
});

for (const persistence of ['delayed transaction', 'held Web Lock', 'quota failure'] as const) {
  test(`calculator expiry withdraws access and discards queued work with a ${persistence}`, async ({ page, appUrl }) => {
    if (persistence === 'delayed transaction') {
      await page.addInitScript(() => Object.defineProperty(navigator, 'locks', { value: undefined }));
    }
    await openBcToolPolicy(page, appUrl, 'persistent');
    const calculatorPolicy = page.getByLabel('Calculator policy');
    await expect(page.getByRole('heading', { name: 'Part 1', exact: true })).toBeVisible();
    await page.evaluate(async () => {
      const { session } = window.bcBoundary!;
      await session.dispatch({ type: 'begin' });
      await session.dispatch({ type: 'review' });
      await session.dispatch({ type: 'finish', confirmed: true });
      await session.dispatch({ type: 'begin' });
    });
    await expect(calculatorPolicy).toHaveText('graphing / clear');

    const result = await page.evaluate(async mode => {
      const { session, calculator, updates, setTime } = window.bcBoundary!;
      let release: (() => void) | undefined;
      if (mode === 'held Web Lock') {
        await new Promise<void>(resolve => {
          void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(unlock => {
            release = unlock;
            resolve();
          }));
        });
      }
      const setItem = Storage.prototype.setItem;
      if (mode === 'quota failure') {
        Storage.prototype.setItem = function (key, value) {
          if (key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
          setItem.call(this, key, value);
        };
        const phase = session.getState().phase;
        if (phase.kind !== 'item') throw new Error('Expected the working part');
        await session.dispatch({ type: 'mark', id: phase.id, marked: true });
      }
      try {
        updates.length = 0;
        setTime(session.getState().deadline!);
        calculator.request([{ id: 'expiry', text: '6*7' }]);
        const tick = session.dispatch({ type: 'tick' });
        const modeAtDispatch = session.policy()?.tools.calculator.mode;
        await Promise.resolve();
        if (release) {
          // Give the sitting a render turn while the storage lock still blocks the tick.
          await new Promise<void>(resolve => requestAnimationFrame(() => resolve()));
        }
        const accessWhileSaving = !!document.querySelector('[aria-label="Calculator policy"]');
        release?.();
        const saved = await tick;
        return {
          modeAtDispatch, accessWhileSaving, saved, rows: updates.flatMap(update => update.rows),
          modeAfter: session.policy()?.tools.calculator.mode, phase: session.getState().phase.kind
        };
      } finally {
        release?.();
        Storage.prototype.setItem = setItem;
      }
    }, persistence);

    expect(result.modeAtDispatch).toBe('off');
    expect(result.rows).toEqual([]);
    if (persistence === 'held Web Lock') expect(result.accessWhileSaving).toBe(false);
    if (persistence === 'quota failure') {
      expect(result.saved).toBe(false);
      expect(result.modeAfter).toBe('off');
      await expect(calculatorPolicy).toHaveCount(0);
    } else {
      expect(result.saved).toBe(true);
      expect(result.phase).toBe('break');
    }
  });
}

test('a failed early finish leaves graphing available after Retry and Back', async ({ page, appUrl }) => {
  await openBcToolPolicy(page, appUrl, 'persistent');
  const calculatorPolicy = page.getByLabel('Calculator policy');
  await expect(page.getByRole('heading', { name: 'Part 1', exact: true })).toBeVisible();
  await page.evaluate(async () => {
    const { session } = window.bcBoundary!;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'begin' });
  });
  await expect(calculatorPolicy).toHaveText('graphing / clear');
  await page.getByRole('button', { name: 'Review', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Review', exact: true })).toBeFocused();
  await expect.poll(async () => (await savedPlans(page))[0]?.snapshot.state.phase.kind).toBe('review');
  const before = await savedPlans(page);

  await page.evaluate(() => {
    const quota = Object.assign(window, { quotaFull: true }) as Window & { quotaFull: boolean };
    const setItem = Storage.prototype.setItem;
    Storage.prototype.setItem = function (key, value) {
      if (quota.quotaFull && key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
      setItem.call(this, key, value);
    };
  });
  await page.getByRole('button', { name: 'End Part', exact: true }).press('Enter');
  await page.getByRole('button', { name: 'Confirm End Part' }).press('Enter');
  await expect(page.getByRole('alert')).toContainText('Could not save this attempt');
  expect(await savedPlans(page)).toEqual(before);

  await page.evaluate(() => { (window as Window & { quotaFull?: boolean }).quotaFull = false; });
  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await expect(page.getByRole('alert')).toHaveCount(0);
  await page.getByRole('button', { name: 'Back', exact: true }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Question 13' })).toBeVisible();
  await expect(page.getByRole('timer', { name: 'Time remaining' })).toContainText('38:00');
  await expect(calculatorPolicy).toHaveText('graphing / clear');
  expect(await page.evaluate(async () => window.bcBoundary!.session.dispatch({
    type: 'calculator', value: {
      v: 1, angle: 'radians', mode: 'graphing', expressions: [{ id: 'row', text: 'x^2', visible: true }],
      viewport: { x: [-1, 1], y: [-2, 2] }, tables: []
    }
  }))).toBe(true);
  expect((await savedPlans(page))[0].snapshot.state.tools.calculator.expressions).toEqual([{ id: 'row', text: 'x^2', visible: true }]);
});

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
      await page.clock.install();
      await openBcToolPolicy(page, appUrl);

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

async function savedPlans(page: Page) {
  return page.evaluate(() => Object.entries(localStorage)
    .filter(([key]) => key.startsWith('apcy:v2:attempt:')).map(([, raw]) => JSON.parse(raw)));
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
    const sourceRequests = ['fx-branch/plan.js', 'fx-branch/questions/r1.js'];
    expect(requests).toEqual(sourceRequests);
    const before = (await savedPlans(page))[0].snapshot;
    await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
    await page.reload();
    await page.getByRole('button', { name: 'Resume Synthetic Branching Plan (1)', exact: true }).press('Enter');
    await expect(page.getByRole('heading', { name: 'Question 1' })).toBeFocused();
    await expect(first).toBeChecked();
    await expect(page.getByRole('checkbox', { name: 'Mark for review' })).toBeChecked();
    const after = (await savedPlans(page))[0].snapshot;
    expect(after.state).toEqual({ ...before.state, now: after.state.now });
    expect(requests).toEqual([...sourceRequests, ...sourceRequests]);
    requests.length = 0;
    await shot('keyboard-at-200-percent', 'viewport');
    await finish(page);
    await expect(page.getByRole('heading', { name: 'Part 2' })).toBeFocused();
    expect(requests).toEqual([
      'fx-branch/route-keys/r1.js', 'fx-branch/questions/r2-upper.js'
    ]);
    const [saved] = await savedPlans(page);
    expect(saved.snapshot.state.routes.r1).toEqual({ branch: 'upper', rule: { kind: 'min-correct', v: 1, threshold: 2 } });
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

  await expect(begin).toBeVisible();
  const otherBefore = (await savedPlans(page)).find(row => Object.values(row.snapshot.state.items)
    .every(item => !(item as { marked: boolean }).marked));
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
  expect((await savedPlans(page)).find(row => row.snapshot.id === otherBefore.snapshot.id)).toEqual(otherBefore);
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

for (const locking of ['Web Locks', 'IndexedDB'] as const) {
  test(`another tab claims the attempt using ${locking} and damaged imports preserve the saved work`, async ({ page, appUrl }) => {
    if (locking === 'IndexedDB') {
      await page.context().addInitScript(() => {
        Object.defineProperty(navigator, 'locks', { value: undefined });
      });
    }
    await open(page, appUrl);
    await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
    await startPart(page);
    const workingControl = page.getByRole('checkbox', { name: 'Mark for review' });
    await workingControl.check();
    await workingControl.focus();

    const other = await page.context().newPage();
    try {
      await open(other, appUrl);
      await other.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
      const takeover = page.getByRole('alert');
      await expect(takeover).toContainText('This attempt was resumed in another window.');
      await expect(takeover).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: 'Export', exact: true })).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: 'Leave Attempt' })).toBeFocused();
      await page.keyboard.press('Enter');
      await expect(page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' })).toBeVisible();
      await expect(other.getByRole('checkbox', { name: 'Mark for review' })).toBeChecked();
      const download = other.waitForEvent('download');
      await other.getByRole('button', { name: 'Export', exact: true }).click();
      const path = await (await download).path();
      const exported = JSON.parse(await readFile(path!, 'utf8'));
      expect(exported).toMatchObject({ version: 2, examId: entries[1].id, examHash: entries[1].hash });
      await other.getByRole('button', { name: 'Leave Attempt' }).press('Enter');

      await expect(other.getByLabel('Import an attempt file')).toBeVisible();
      const before = await savedPlans(other);
      const input = other.getByLabel('Import an attempt file');
      const upload = (body: string) => input.setInputFiles({
        name: 'practice-attempt.json', mimeType: 'application/json', buffer: Buffer.from(body)
      });
      await upload(JSON.stringify({ ...exported, version: 99 }));
      await expect(other.getByRole('alert')).toBeVisible();
      expect(await savedPlans(other)).toEqual(before);
      await upload(JSON.stringify({ ...exported, snapshot: { ...exported.snapshot, id: 'imported' } }));
      await expect(other.getByText('The attempt file was imported.')).toBeVisible();
      expect((await savedPlans(other)).find(row => row.snapshot.id === before[0].snapshot.id)).toEqual(before[0]);
      await other.getByRole('button', { name: 'Resume Synthetic Paper Four (2)' }).press('Enter');
      await expect(other.getByRole('checkbox', { name: 'Mark for review' })).toBeChecked();
    } finally {
      await other.close();
    }
  });
}

test('a damaged form leaves the other form available with storage blocked', async ({ page, appUrl }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', {
      get() { throw new DOMException('Storage disabled for this test', 'SecurityError'); }
    });
  });
  await open(page, appUrl);
  await page.route('**/exams/fx-branch/plan.js', route => route.fulfill({
    contentType: 'application/javascript', body: 'self.APCY_DATA["cyber/1/fx-branch/plan"] = {};'
  }));
  await expect(page.getByText(/Saving is unavailable in this window/)).toBeVisible();
  await page.getByRole('button', { name: 'Start Synthetic Branching Plan' }).press('Enter');
  await expect(page.getByRole('alert')).toHaveText('Could not open this exam.');
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await startPart(page);
  await page.getByRole('checkbox', { name: 'Mark for review' }).check();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
  await expect(page.getByRole('checkbox', { name: 'Mark for review' })).toBeChecked();
});

test('a restored intro keeps Start unavailable until its prompts recover', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByLabel('Timing').selectOption('standard');
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');

  await page.reload();
  await page.route('**/exams/fx-paper4/questions/*.js', route => route.abort(), { times: 1 });
  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
  await expect(page.getByRole('alert')).toContainText('Could not prepare this part');
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Export', exact: true })).toBeEnabled();
  await expect(page.getByRole('button', { name: 'Leave Attempt' })).toBeEnabled();
  expect((await savedPlans(page))[0].snapshot.state.deadline).toBeNull();

  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await startPart(page);
  await expect(page.getByRole('timer')).toBeVisible();
  await expect(page.getByRole('checkbox', { name: 'I completed this question on paper' })).toBeEnabled();
});

for (const lifecycle of ['visibilitychange', 'pagehide'] as const) {
  test(`${lifecycle} saves observed time before a backwards-clock reload`, async ({ page, appUrl }) => {
    const beginning = 1_800_000_000_000;
    await page.clock.setFixedTime(new Date(beginning));
    await open(page, appUrl);
    await page.getByLabel('Timing').selectOption('standard');
    await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
    await startPart(page);
    const timer = page.getByRole('timer');
    const initial = await timer.innerText();
    const observed = beginning + 5000;
    await page.clock.setFixedTime(new Date(observed));
    await expect(timer).not.toHaveText(initial);
    const beforeReload = await timer.innerText();
    if (lifecycle === 'visibilitychange') {
      await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
      await expect.poll(async () => (await savedPlans(page))[0].snapshot.state.now).toBe(observed);
    }

    await page.clock.setFixedTime(new Date(beginning + 1000));
    await page.reload();
    await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
    await expect(timer).toHaveText(beforeReload);
  });
}

test('Retry reopens IndexedDB after a transient open failure', async ({ page, appUrl }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'locks', { value: undefined });
    const open = IDBFactory.prototype.open;
    let fail = true;
    IDBFactory.prototype.open = function (name, version) {
      if (name !== 'apcy:v2:attempts' || !fail) return open.call(this, name, version);
      fail = false;
      const request = { error: new DOMException('Temporary failure', 'UnknownError'), onerror: () => {} };
      queueMicrotask(() => request.onerror());
      return request as unknown as IDBOpenDBRequest;
    };
  });
  await open(page, appUrl);
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await expect(page.getByRole('alert')).toContainText('Could not prepare this part');
  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await startPart(page);
  await page.getByRole('checkbox', { name: 'Mark for review' }).check();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
  await expect(page.getByRole('checkbox', { name: 'Mark for review' })).toBeChecked();
});

test('Export includes a mark queued behind a held Web Lock', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await startPart(page);
  await page.evaluate(() => new Promise<void>(held => {
    void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(release => {
      window.addEventListener('release-plan-lock', () => release(), { once: true });
      held();
    }));
  }));

  const download = page.waitForEvent('download');
  try {
    await page.getByRole('checkbox', { name: 'Mark for review' }).check();
    await page.getByRole('button', { name: 'Export', exact: true }).click();
    expect(Object.values((await savedPlans(page))[0].snapshot.state.items)).not.toContainEqual(
      expect.objectContaining({ marked: true })
    );
  } finally {
    await page.evaluate(() => window.dispatchEvent(new Event('release-plan-lock')));
  }
  const path = await (await download).path();
  const exported = JSON.parse(await readFile(path!, 'utf8'));
  expect(Object.values(exported.snapshot.state.items)).toContainEqual(expect.objectContaining({ marked: true }));
});

test('an oversized numeric paste preserves the previous value on resume', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await startPart(page);
  await finish(page);
  await startPart(page);
  await finish(page);
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await startPart(page);

  const response = page.getByRole('textbox');
  await expect(response).toHaveAccessibleDescription('Up to 64,000 characters.');
  await response.fill('0.125');
  await response.evaluate(input => {
    const field = input as HTMLInputElement;
    field.select();
    const clipboardData = new DataTransfer();
    const pasted = '1'.repeat(64_001);
    clipboardData.setData('text/plain', pasted);
    // Synthetic clipboard events have no browser default action.
    if (field.dispatchEvent(new ClipboardEvent('paste', { clipboardData, bubbles: true, cancelable: true })))
      document.execCommand('insertText', false, pasted);
  });
  await expect(response).toHaveValue('0.125');
  await expect(page.getByRole('alert')).toContainText('Check the response length');
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
  await expect(response).toHaveValue('0.125');
});

test('Export offers a retry when the edit lock stays held without stacking timer requests', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await startPart(page);
  await page.evaluate(() => new Promise<void>(held => {
    void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(release => {
      window.addEventListener('release-plan-lock', () => release(), { once: true });
      held();
    }));
  }));

  try {
    await page.getByRole('checkbox', { name: 'Mark for review' }).check();
    await page.getByRole('button', { name: 'Export', exact: true }).click();
    await expect(page.getByRole('alert')).toHaveText('Some edits are still waiting to be applied. Retry export to include them.');
    const pending = await page.evaluate(async () => (await navigator.locks.query()).pending
      ?.filter(lock => lock.name === 'apcy:v2:attempts').length);
    expect(pending).toBeGreaterThan(0);
    expect(pending).toBeLessThanOrEqual(3);
  } finally {
    await page.evaluate(() => window.dispatchEvent(new Event('release-plan-lock')));
  }
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Retry Export' }).click();
  const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8'));
  expect(Object.values(exported.snapshot.state.items)).toContainEqual(expect.objectContaining({ marked: true }));
});

test('a quota failure does not hide a later typed response rejected by the value budget', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
  await startPart(page);
  await finish(page);
  await startPart(page);
  const response = page.getByRole('textbox');
  await expect(response).toBeVisible();
  await page.evaluate(() => {
    const setItem = Storage.prototype.setItem;
    Storage.prototype.setItem = function (key, value) {
      if (key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
      setItem.call(this, key, value);
    };
  });

  await response.fill('Held response');
  await expect(page.getByRole('alert')).toContainText('Could not save this attempt');
  await response.evaluate(field => {
    (field as HTMLTextAreaElement).value = 'x\n'.repeat(9_999);
    field.dispatchEvent(new Event('input', { bubbles: true }));
  });
  await expect(page.getByText('Could not apply this edit.', { exact: false })).toBeVisible();
  await expect(response).toHaveValue('Held response');
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'Export', exact: true }).click();
  const exported = await readFile((await (await download).path())!, 'utf8');
  expect(exported).toContain('Held response');
});

for (const trigger of ['Export', 'an oversized paste']) {
  test(`preserves typing across ${trigger} while the Web Lock is held`, async ({ page, appUrl }) => {
    await open(page, appUrl);
    await page.getByRole('button', { name: 'Start Synthetic Paper Four' }).press('Enter');
    await startPart(page);
    await finish(page);
    await startPart(page);
    const response = page.getByRole('textbox');
    await expect(response).toBeVisible();
    await page.evaluate(() => new Promise<void>(held => {
      void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(release => {
        window.addEventListener('release-plan-lock', () => release(), { once: true });
        held();
      }));
    }));

    try {
      await response.fill('First sentence.');
      if (trigger === 'Export') {
        const exportButton = page.getByRole('button', { name: 'Export', exact: true });
        await exportButton.click();
        await expect(exportButton).toBeDisabled();
      } else {
        const prevented = await response.evaluate(field => {
          const clipboardData = new DataTransfer();
          clipboardData.setData('text/plain', 'x'.repeat(20_001));
          return !field.dispatchEvent(new ClipboardEvent('paste', { clipboardData, bubbles: true, cancelable: true }));
        });
        expect(prevented).toBe(true);
        await expect(page.getByRole('alert')).toContainText('Check the response length');
      }
      await response.press('End');
      await page.keyboard.insertText(' Second sentence.');
    } finally {
      await page.evaluate(() => window.dispatchEvent(new Event('release-plan-lock')));
    }
    await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
    await page.getByRole('button', { name: 'Resume Synthetic Paper Four (1)' }).press('Enter');
    await expect(response).toHaveValue('First sentence. Second sentence.');
  });
}

test('paired data and predictions survive leaving and resuming a timed graphing part', async ({ page, appUrl }) => {
  await openBcToolPolicy(page, appUrl, 'fit');
  await expect(page.getByRole('heading', { name: 'Part 1', exact: true })).toBeVisible();
  await page.evaluate(async () => {
    const { session } = window.bcBoundary!;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'begin' });
  });
  const timer = page.getByRole('timer', { name: 'Time remaining' });
  await expect(timer).toContainText('38:00');
  const disclosure = page.locator('summary').filter({ hasText: 'Fit paired data' });
  await disclosure.press('Enter');
  for (const [label, value] of [['Row 1, x', '0'], ['Row 1, y', '2'], ['Row 2, x', '1'], ['Row 2, y', '4'], ['Predict at x', '3']]) {
    await page.getByRole('textbox', { name: label }).pressSequentially(value);
  }
  await expect(page.getByText('Predicted y = 8', { exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Leave Attempt' }).press('Enter');
  const resume = page.getByRole('button', { name: 'Resume Synthetic Four Part Timing Plan' });
  await expect(resume).toBeVisible();
  await page.reload();
  await resume.press('Enter');
  await expect(timer).toContainText('38:00');
  await disclosure.press('Enter');
  await expect(page.getByRole('textbox', { name: 'Row 1, x' })).toHaveValue('0');
  await expect(page.getByRole('textbox', { name: 'Row 1, y' })).toHaveValue('2');
  await expect(page.getByRole('textbox', { name: 'Row 2, x' })).toHaveValue('1');
  await expect(page.getByRole('textbox', { name: 'Row 2, y' })).toHaveValue('4');
  await expect(page.getByRole('textbox', { name: 'Predict at x' })).toHaveValue('3');
  await expect(page.getByText('Predicted y = 8', { exact: true })).toBeVisible();
  await expect(page.getByRole('img', { name: /Fitted curve.*2 data points/ })).toBeVisible();
});
