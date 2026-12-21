import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { appRoot } from './support/paths';
import { ct } from '../src/text/calculator';
import { fitCell, fitText } from '../src/text/fit';
import { graphText } from '../src/text/graph';
import {
  backHome, beginPlan, chooseProgram, choosePlan, confirmEnd, endSection, exportFromMore, leavePlan, openReview, planCard,
  planEntry, promptPane, questionButton, resumeButton, routePlans, savedPlans, startSection, type PlanEntry,
} from './support/plan-flow';

// The framed plan sitting (#435) opened from Home: Choose on a versioned form's card, its setup, Begin, and the
// sections in the exam frame. Refresh each fixture with apcy compile-plan exams/fixtures/<form> -o app/e2e/fixtures/plans/<form>.
const forms = ['fx-branch', 'fx-paper4', 'fx-bc-timed'] as const;
const entries: PlanEntry[] = [];
const PAPER = 'Synthetic Paper Four';
const BRANCH = 'Synthetic Branching Plan';
const BC = 'Synthetic Four Part Timing Plan';
const BC_PROGRAM = 'Calculus BC';

test.beforeAll(async () => {
  for (const form of forms) entries.push(await planEntry(form));
});

async function open(page: Page, appUrl: string) {
  const requests = await routePlans(page, entries);
  await page.goto(appUrl);
  await expect(planCard(page, PAPER)).toBeVisible();
  return requests;
}

async function openBcToolPolicy(page: Page, appUrl: string, mode = '') {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e', 'support', 'bc-tool-policy.tsx')],
    bundle: true, write: false, loader: { '.css': 'empty' }
  });
  await routePlans(page, entries);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script.text }));
  await page.goto(mode ? new URL(`?${mode}`, appUrl).href : appUrl);
}

test('a persistent first part that offers no calculator publishes nothing to it, its `clear` unapplied (#350)', async ({ page, appUrl }) => {
  await openBcToolPolicy(page, appUrl, 'persistent');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
  expect(await page.evaluate(() => window.bcBoundary!.updates.map(update => update.rows))).toEqual([]);
  expect(await page.evaluate(() => window.bcBoundary!.session.policy()?.tools.calculator)).toEqual({ mode: 'off', onEnter: 'clear' });
  expect(await savedPlans(page)).toHaveLength(1);
});

for (const persistence of ['delayed transaction', 'held Web Lock', 'quota failure'] as const) {
  test(`calculator expiry withdraws access and discards queued work with a ${persistence}`, async ({ page, appUrl }) => {
    if (persistence === 'delayed transaction') {
      await page.addInitScript(() => Object.defineProperty(navigator, 'locks', { value: undefined }));
    }
    await openBcToolPolicy(page, appUrl, 'persistent');
    const calculatorPolicy = page.getByLabel('Calculator policy');
    await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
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
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
  await page.evaluate(async () => {
    const { session } = window.bcBoundary!;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'begin' });
  });
  await expect(calculatorPolicy).toHaveText('graphing / clear');
  await openReview(page);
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
  await confirmEnd(page);
  await expect(page.getByRole('alert')).toContainText('Could not save this attempt');
  expect(await savedPlans(page)).toEqual(before);

  await page.evaluate(() => { (window as Window & { quotaFull?: boolean }).quotaFull = false; });
  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await expect(page.getByRole('alert')).toHaveCount(0);
  await page.getByRole('button', { name: 'Back', exact: true }).press('Enter');
  await expect(page.getByRole('region', { name: 'Question 13', exact: true })).toBeVisible();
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
  await chooseProgram(page, BC_PROGRAM);
  await beginPlan(page, BC);
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  const response = page.getByRole('radio', { name: 'A Placeholder A', exact: true });
  await response.press('Space');
  await expect(response).toBeChecked();
  await leavePlan(page);
  await beginPlan(page, BC);
  await startSection(page);
  await expect(response).not.toBeChecked();
  await leavePlan(page);
  await resumeButton(page, BC, 1).press('Enter');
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
      const paper = page.getByRole('checkbox', { name: 'I have finished this question on paper' });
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
        await expect(page.getByRole('heading', { name: `Section ${index + 1}`, exact: true })).toBeFocused();
        await assertTools(false);
        await startSection(page);
        await expect(timer).toContainText(`${minutes}:00`);
        await assertTools(graphing);
        if (index === 2) await paper.check();
        if (index === 3) {
          const next = page.getByRole('button', { name: 'Next', exact: true });
          for (let question = 1; question < count; question++) await next.press('Enter');
          await expect(questionButton(page)).toHaveText(`Question ${count} of ${count}`);
          await next.press('Enter');
          // The included prompt is named with its own section, in the pane and on the question button (#341).
          await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 3');
          await expect(questionButton(page)).toHaveText('Earlier prompt 1 from Section 3');
          await expect(page.getByText('From Section 3, to read only')).toBeVisible();
          await expect(paper).toBeChecked();
          await expect(paper).toBeDisabled();
          await assertTools(false);
        }
        await openReview(page);
        await expect(page.locator('.ReviewCard').getByRole('button', { name: /^Question \d+, / })).toHaveCount(count);
        await assertTools(graphing);
        expect(await page.evaluate(() => [innerWidth, document.documentElement.scrollWidth, devicePixelRatio]))
          .toEqual([320, 320, scale]);
        await page.clock.fastForward(minutes * 60_000);
        if (index === 1) {
          await expect(page.getByRole('heading', { name: 'Take a short break.' })).toBeFocused();
          await expect(page.getByRole('timer')).toContainText('10:00');
          await assertTools(false);
          await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
        }
      }
      await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
      await assertTools(false);
    });
  });
}

test.describe('plan at 200% effective zoom in a narrow window', () => {
  // Same effective CSS viewport and device density representation as the reader zoom tests.
  test.use({ viewport: { width: 320, height: 420 }, deviceScaleFactor: 2 });

  test('keyboard review, focus and route commit stay inside the selected branch', async ({ page, appUrl, shot }) => {
    const requests = await open(page, appUrl);
    await beginPlan(page, BRANCH);
    await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
    await startSection(page);
    const first = page.getByRole('radio', { name: /^A /, exact: false });
    await expect(promptPane(page)).toHaveAccessibleName('Question 1');
    await first.focus();
    await page.keyboard.press('Space');
    await expect(first).toBeChecked();
    await page.getByRole('button', { name: 'Mark for Review' }).press('Enter');
    await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 2');
    await page.getByRole('radio', { name: /^B / }).press('Space');
    await openReview(page);
    await page.keyboard.press('Tab');
    await expect(page.getByRole('button', { name: 'Question 1, answered, marked for review', exact: true })).toBeFocused();
    await page.keyboard.press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 1');
    await expect(first).toBeChecked();
    // Back from the review card, the question button holds focus (#341's return target).
    await expect(questionButton(page)).toBeFocused();

    const metrics = await page.evaluate(() => ({
      viewport: innerWidth, width: document.documentElement.scrollWidth, scale: devicePixelRatio
    }));
    expect(metrics).toEqual({ viewport: 320, width: 320, scale: 2 });
    const sourceRequests = ['fx-branch/plan.js', 'fx-branch/questions/r1.js'];
    expect(requests).toEqual(sourceRequests);
    const before = (await savedPlans(page))[0].snapshot;
    await leavePlan(page);
    await page.reload();
    await resumeButton(page, BRANCH, 1).press('Enter');
    await expect(promptPane(page)).toHaveAccessibleName('Question 1');
    await expect(first).toBeChecked();
    await expect(page.getByRole('button', { name: 'Mark for Review' })).toHaveAttribute('aria-pressed', 'true');
    const after = (await savedPlans(page))[0].snapshot;
    expect(after.state).toEqual({ ...before.state, now: after.state.now });
    expect(requests).toEqual([...sourceRequests, ...sourceRequests]);
    requests.length = 0;
    await shot('keyboard-at-200-percent', 'viewport');
    await endSection(page);
    // The routing and loading pages carry the section's heading too: the intro's Start marks the module loaded.
    await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
    expect(requests).toEqual([
      'fx-branch/route-keys/r1.js', 'fx-branch/questions/r2-upper.js'
    ]);
    const [saved] = await savedPlans(page);
    expect(saved.snapshot.state.routes.r1).toEqual({ branch: 'upper', rule: { kind: 'min-correct', v: 1, threshold: 2 } });
  });
});

test('reopening preserves work between independent attempts and includes are readable without editing', async ({ page, appUrl }) => {
  await open(page, appUrl);
  const done = page.getByRole('checkbox', { name: 'I have finished this question on paper' });
  const mark = page.getByRole('button', { name: 'Mark for Review' });
  await beginPlan(page, PAPER);
  await startSection(page);
  await done.check();
  await mark.press('Enter');
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
  await leavePlan(page);

  await beginPlan(page, PAPER);
  await startSection(page);
  await expect(done).not.toBeChecked();
  await expect(mark).toHaveAttribute('aria-pressed', 'false');
  await leavePlan(page);

  const otherBefore = (await savedPlans(page)).find(row => Object.values(row.snapshot.state.items)
    .every(item => !(item as { marked: boolean }).marked));
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(done).toBeChecked();
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await startSection(page);
  await endSection(page);
  await startSection(page);

  await page.getByRole('button', { name: 'Next', exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 1');
  await expect(page.getByText('From Section 1, to read only')).toBeVisible();
  await expect(done).toBeChecked();
  await expect(done).toBeDisabled();
  // A read-only include has no Mark for Review of its own.
  await expect(mark).toHaveCount(0);
  await leavePlan(page);
  expect((await savedPlans(page)).find(row => row.snapshot.id === otherBefore.snapshot.id)).toEqual(otherBefore);
  await resumeButton(page, PAPER, 2).press('Enter');
  await expect(done).toBeEnabled();
  await expect(done).not.toBeChecked();
  await expect(mark).toHaveAttribute('aria-pressed', 'false');
});

test('setup timing controls, timer announcements and Resume stay consistent while opening another attempt', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await choosePlan(page, PAPER);
  const timing = (name: string) => page.getByRole('radio', { name, exact: true });
  const early = page.getByRole('switch', { name: 'Allow ending a section early' });
  await expect(timing('Standard')).toBeChecked();
  await expect(early).toBeChecked();
  await expect(early).toBeEnabled();
  await timing('Untimed').check();
  await expect(early).toBeChecked();
  await expect(early).toBeDisabled();
  await timing('Standard').check();
  await early.uncheck();
  await timing('Untimed').check();
  await expect(early).toBeChecked();
  await expect(early).toBeDisabled();
  await timing('Standard').check();
  await expect(early).not.toBeChecked();
  // Back returns to Home with focus on the card's Choose.
  await page.getByRole('button', { name: 'Back', exact: true }).press('Enter');
  await expect(planCard(page, PAPER).getByRole('button', { name: /^Choose / })).toBeFocused();

  await beginPlan(page, PAPER, 'Standard');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
  await expect(page.getByText('Time for this section: 62:00')).toBeVisible();
  await startSection(page);
  const timer = page.getByRole('timer', { name: 'Time remaining' });
  await expect(timer).toBeVisible();
  await leavePlan(page);

  const resume = resumeButton(page, PAPER, 1);
  await expect(resume).toBeEnabled();
  // Back from the sitting, focus is on its Resume.
  await expect(resume).toBeFocused();
  let release!: () => void;
  const pending = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/exams/fx-branch/plan.js', async route => {
    await pending;
    await route.fallback();
  });
  try {
    await planCard(page, BRANCH).getByRole('button', { name: /^Choose / }).press('Enter');
    await expect(resume).toBeDisabled();
  } finally {
    release();
  }
  await expect(page.getByRole('heading', { level: 1, name: BRANCH })).toBeFocused();
});

for (const locking of ['Web Locks', 'IndexedDB'] as const) {
  test(`another tab claims the attempt using ${locking} and damaged imports preserve the saved work`, async ({ page, appUrl }) => {
    if (locking === 'IndexedDB') {
      await page.context().addInitScript(() => {
        Object.defineProperty(navigator, 'locks', { value: undefined });
      });
    }
    await open(page, appUrl);
    await beginPlan(page, PAPER);
    await startSection(page);
    const mark = page.getByRole('button', { name: 'Mark for Review' });
    await mark.press('Enter');
    await expect(mark).toHaveAttribute('aria-pressed', 'true');

    const other = await page.context().newPage();
    try {
      await open(other, appUrl);
      await resumeButton(other, PAPER, 1).press('Enter');
      const takeover = page.getByRole('alert');
      await expect(takeover).toContainText('This attempt was resumed in another window.');
      await expect(page.getByRole('heading', { name: PAPER })).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: 'Export', exact: true })).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(page.getByRole('button', { name: 'Back to Home' })).toBeFocused();
      await page.keyboard.press('Enter');
      await expect(resumeButton(page, PAPER, 1)).toBeVisible();
      await expect(other.getByRole('button', { name: 'Mark for Review' })).toHaveAttribute('aria-pressed', 'true');
      const download = other.waitForEvent('download');
      await exportFromMore(other);
      const path = await (await download).path();
      const exported = JSON.parse(await readFile(path!, 'utf8'));
      expect(exported).toMatchObject({ version: 2, examId: entries[1].id, examHash: entries[1].hash });
      await leavePlan(other);

      await expect(other.getByRole('button', { name: 'Import an attempt file' })).toBeVisible();
      const before = await savedPlans(other);
      const input = other.locator('.Home__file');
      const upload = (body: string) => input.setInputFiles({
        name: 'practice-attempt.json', mimeType: 'application/json', buffer: Buffer.from(body)
      });
      await upload(JSON.stringify({ ...exported, version: 99 }));
      await expect(other.locator('#home-outcome .Notice--warning')).toBeVisible();
      expect(await savedPlans(other)).toEqual(before);
      await upload(JSON.stringify({ ...exported, snapshot: { ...exported.snapshot, id: 'imported' } }));
      await expect(other.getByText('The attempt file was imported.')).toBeVisible();
      expect((await savedPlans(other)).find(row => row.snapshot.id === before[0].snapshot.id)).toEqual(before[0]);
      await expect(resumeButton(other, PAPER, 2)).toBeFocused();
      await resumeButton(other, PAPER, 2).press('Enter');
      await expect(other.getByRole('button', { name: 'Mark for Review' })).toHaveAttribute('aria-pressed', 'true');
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
  await planCard(page, BRANCH).getByRole('button', { name: /^Choose / }).press('Enter');
  await expect(planCard(page, BRANCH).getByRole('alert')).toHaveText('Could not open this exam.');
  await beginPlan(page, PAPER);
  await startSection(page);
  const mark = page.getByRole('button', { name: 'Mark for Review' });
  await mark.press('Enter');
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
  await leavePlan(page);
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
});

test('a restored intro keeps Start unavailable until its prompts recover', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER, 'Standard');
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();

  await page.reload();
  await page.route('**/exams/fx-paper4/questions/*.js', route => route.abort(), { times: 1 });
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(page.getByRole('alert')).toContainText('Could not prepare this section');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeFocused();
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toHaveCount(0);
  await expect(page.getByRole('button', { name: 'Export', exact: true })).toBeEnabled();
  await expect(page.getByRole('button', { name: 'Leave Attempt' })).toBeEnabled();
  expect((await savedPlans(page))[0].snapshot.state.deadline).toBeNull();

  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await startSection(page);
  await expect(page.getByRole('timer')).toBeVisible();
  await expect(page.getByRole('checkbox', { name: 'I have finished this question on paper' })).toBeEnabled();
});

for (const lifecycle of ['visibilitychange', 'pagehide'] as const) {
  test(`${lifecycle} saves observed time before a backwards-clock reload`, async ({ page, appUrl }) => {
    const beginning = 1_800_000_000_000;
    await page.clock.setFixedTime(new Date(beginning));
    await open(page, appUrl);
    await beginPlan(page, PAPER, 'Standard');
    await startSection(page);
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
    await resumeButton(page, PAPER, 1).press('Enter');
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
  await beginPlan(page, PAPER);
  await expect(page.getByRole('alert')).toContainText('Could not prepare this section');
  await page.getByRole('button', { name: 'Retry' }).press('Enter');
  await startSection(page);
  const mark = page.getByRole('button', { name: 'Mark for Review' });
  await mark.press('Enter');
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
  await leavePlan(page);
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(mark).toHaveAttribute('aria-pressed', 'true');
});

/** Hold the attempts' Web Lock until the page fires `release-plan-lock`. */
async function holdLock(page: Page) {
  await page.evaluate(() => new Promise<void>(held => {
    void navigator.locks.request('apcy:v2:attempts', () => new Promise<void>(release => {
      window.addEventListener('release-plan-lock', () => release(), { once: true });
      held();
    }));
  }));
}
const releaseLock = (page: Page) => page.evaluate(() => window.dispatchEvent(new Event('release-plan-lock')));

test('Export includes a mark queued behind a held Web Lock', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await holdLock(page);

  const download = page.waitForEvent('download');
  try {
    await page.getByRole('button', { name: 'Mark for Review' }).press('Enter');
    await exportFromMore(page);
    expect(Object.values((await savedPlans(page))[0].snapshot.state.items)).not.toContainEqual(
      expect.objectContaining({ marked: true })
    );
  } finally {
    await releaseLock(page);
  }
  const path = await (await download).path();
  const exported = JSON.parse(await readFile(path!, 'utf8'));
  expect(Object.values(exported.snapshot.state.items)).toContainEqual(expect.objectContaining({ marked: true }));
});

/** Through the first three sections of Synthetic Paper Four to its numeric prompt. */
async function toNumeric(page: Page) {
  await beginPlan(page, PAPER);
  await startSection(page);
  await endSection(page);
  await startSection(page);
  await endSection(page);
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await startSection(page);
}

test('an oversized numeric paste preserves the previous value on resume', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await toNumeric(page);

  const response = page.getByRole('textbox');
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
  await leavePlan(page);
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(response).toHaveValue('0.125');
});

test('Export offers a retry when the edit lock stays held without stacking timer requests', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await holdLock(page);

  try {
    await page.getByRole('button', { name: 'Mark for Review' }).press('Enter');
    await exportFromMore(page);
    await expect(page.getByRole('alert')).toHaveText('Some edits are still waiting to be applied. Retry export to include them.');
    const pending = await page.evaluate(async () => (await navigator.locks.query()).pending
      ?.filter(lock => lock.name === 'apcy:v2:attempts').length);
    expect(pending).toBeGreaterThan(0);
    expect(pending).toBeLessThanOrEqual(3);
  } finally {
    await releaseLock(page);
  }
  const download = page.waitForEvent('download');
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await page.getByRole('menuitem', { name: 'Retry Export' }).click();
  const exported = JSON.parse(await readFile((await (await download).path())!, 'utf8'));
  expect(Object.values(exported.snapshot.state.items)).toContainEqual(expect.objectContaining({ marked: true }));
});

/** Through the first section of Synthetic Paper Four to its typed prompt. */
async function toTyped(page: Page) {
  await beginPlan(page, PAPER);
  await startSection(page);
  await endSection(page);
  await startSection(page);
}

test('a quota failure does not hide a later typed response rejected by the value budget', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await toTyped(page);
  const response = page.getByRole('textbox');
  await expect(response).toBeVisible();
  await expect(response).toHaveAccessibleDescription('Up to 20,000 characters.');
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
  await exportFromMore(page);
  const exported = await readFile((await (await download).path())!, 'utf8');
  expect(exported).toContain('Held response');
});

for (const trigger of ['Export', 'an oversized paste']) {
  test(`preserves typing across ${trigger} while the Web Lock is held`, async ({ page, appUrl }) => {
    await open(page, appUrl);
    await toTyped(page);
    const response = page.getByRole('textbox');
    await expect(response).toBeVisible();
    await holdLock(page);

    try {
      await response.fill('First sentence.');
      if (trigger === 'Export') {
        await exportFromMore(page);
        await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
        await expect(page.getByRole('menuitem', { name: 'Export Attempt' })).toBeDisabled();
        await page.keyboard.press('Escape');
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
      await releaseLock(page);
    }
    await leavePlan(page);
    await resumeButton(page, PAPER, 1).press('Enter');
    await expect(response).toHaveValue('First sentence. Second sentence.');
  });
}

test('paired data and predictions survive leaving and resuming a timed graphing part', async ({ page, appUrl }) => {
  await openBcToolPolicy(page, appUrl, 'fit');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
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
  await leavePlan(page, { stay: true });
  const resume = page.getByRole('button', { name: `Resume ${BC}`, exact: true });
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

test('in a graphing part the calculator\'s own graph draws a fitted table, finds its points, and keeps the table, the fit and the plot through leaving and resuming (#349 with #375)', async ({ page, appUrl, shot }) => {
  await openBcToolPolicy(page, appUrl, 'fit');
  await expect(page.getByRole('heading', { name: 'Section 1', exact: true })).toBeVisible();
  await page.evaluate(async () => {
    const { session } = window.bcBoundary!;
    await session.dispatch({ type: 'begin' });
    await session.dispatch({ type: 'review' });
    await session.dispatch({ type: 'finish', confirmed: true });
    await session.dispatch({ type: 'begin' });
  });
  const timer = page.getByRole('timer', { name: 'Time remaining' });
  await expect(timer).toContainText('38:00');
  const workspace = page.locator('.Calc');
  await expect(workspace).toHaveAttribute('data-mode', 'graphing');
  const row = page.getByRole('textbox', { name: ct('expressionLabel', { number: 1 }), exact: true });
  const disclosure = page.locator('summary').filter({ hasText: fitText.title });
  const cell = (number: number, column: 'x' | 'y') => page.getByRole('textbox', { name: fitCell(number, column), exact: true });
  const fitValues = page.locator('.CalcFit__values dd');
  const canvas = page.locator('canvas.Graph__canvas');
  const legend = page.locator('.Graph__legend');
  const view = page.locator('.Graph__view');
  const list = page.getByRole('listbox', { name: graphText.pointsList });
  const status = page.locator('.Graph__pointsStatus');
  const readout = page.locator('.Graph__readout');
  const POINTS = ['Root of y1(0, 0)', 'Root of Fitted curve(1, 0)', 'Intersection of y1 and Fitted curve(2, 2)'];

  // An equation, and a table of three pairs on the line y = 2x - 2, typed as the student would.
  await row.fill('x');
  await row.press('Enter');
  await disclosure.press('Enter');
  for (const [number, x, y] of [[1, '0', '-2'], [2, '1', '0'], [3, '2', '2']] as const) {
    await cell(number, 'x').pressSequentially(x);
    await cell(number, 'y').pressSequentially(y);
  }
  // The fit: m, b, r and r squared.
  await expect(fitValues).toHaveText(['2', '-2', '1', '1']);
  // The fitted curve and the data points, drawn by the graph and named in its legend.
  await expect(canvas).toHaveAttribute('data-render', 'done');
  await expect(canvas).toHaveAccessibleName(/Graph of y1, Fitted curve, 3 data points/);
  await expect(legend).toContainText(fitText.curve);
  await expect(legend).toContainText(fitText.scatter);
  // Points on the fitted curve are found and checked like any other, and one is chosen from the list by keyboard.
  await page.getByRole('button', { name: graphText.zoomIn, exact: true }).click();
  await expect(view).toContainText('x from -6.66667 to 6.66667');
  await expect(status).toHaveText('3 points found.');
  await expect(list.getByRole('option')).toHaveText(POINTS);
  await list.focus();
  await page.keyboard.press('End');
  await expect(list.locator('[role="option"][aria-selected="true"]')).toHaveText(POINTS[2]!);
  await expect(readout).toHaveText('Intersection of y1 and Fitted curve: x = 2, y = 2.');
  await shot('fit-points-in-sitting', canvas);
  await shot('fit-points-list-in-sitting', page.locator('.Graph__points'));
  const stored = () => page.evaluate(() => window.bcBoundary!.session.getState().tools.calculator);
  const before = await stored();

  // Leave, reload the window and resume: the attempt's calculator state is what comes back.
  await leavePlan(page, { stay: true });
  const resume = page.getByRole('button', { name: `Resume ${BC}`, exact: true });
  await expect(resume).toBeVisible();
  await page.reload();
  await resume.press('Enter');
  await expect(timer).toContainText('38:00');
  const after = await stored();
  expect(after).toEqual(before);
  expect(after?.tables).toEqual([
    expect.objectContaining({ start: expect.any(Number), step: expect.any(Number) }),
    { kind: 'paired-data', rows: [['0', '-2'], ['1', '0'], ['2', '2']], model: 'linear', prediction: '' }
  ]);
  await expect(row).toHaveValue('x');
  await disclosure.press('Enter');
  for (const [number, x, y] of [[1, '0', '-2'], [2, '1', '0'], [3, '2', '2']] as const) {
    await expect(cell(number, 'x')).toHaveValue(x);
    await expect(cell(number, 'y')).toHaveValue(y);
  }
  await expect(fitValues).toHaveText(['2', '-2', '1', '1']);
  await expect(canvas).toHaveAttribute('data-render', 'done');
  await expect(canvas).toHaveAccessibleName(/Graph of y1, Fitted curve, 3 data points/);
  await expect(view).toContainText('x from -6.66667 to 6.66667');
  await expect(status).toHaveText('3 points found.');
  await expect(list.getByRole('option')).toHaveText(POINTS);
  await shot('fit-points-resumed', canvas);
  await shot('fit-table-resumed', page.locator('.CalcFit'));
});

test('the left page resumes in place and Back to Home lists the attempt', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await page.getByRole('checkbox', { name: 'I have finished this question on paper' }).check();
  await leavePlan(page, { stay: true });
  await page.getByRole('button', { name: `Resume ${PAPER}`, exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
  await expect(page.getByRole('checkbox', { name: 'I have finished this question on paper' })).toBeChecked();
  await leavePlan(page, { stay: true });
  await backHome(page);
  await expect(resumeButton(page, PAPER, 1)).toBeFocused();
});
