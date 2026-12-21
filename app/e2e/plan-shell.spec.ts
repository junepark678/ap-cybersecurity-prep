import { readFileSync } from 'node:fs';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { text } from '../src/text/catalogue';
import { attemptRow, sittingRecord } from './support/sitting';
import {
  backHome, beginPlan, endSection, leavePlan, planCard, planEntry, resumeButton, routePlans, savedPlans, startSection,
  type PlanEntry,
} from './support/plan-flow';

/**
 * The framed plan sitting's shell in the built app (#435, PR #453 review): what Home, the plan host and the sitting do
 * around the frame. A judgment whose save failed keeps the sitting open; rubric and worked-answer formulas are drawn
 * as MathML; an oversized version 2 file is refused before it is read; Export and Leave stay offered between sections;
 * the next prompt opens at the top; warnings stack; one launch at a time; a plan's return focus is used once; a
 * memory-only attempt says so; and the leave warning follows the attempt's own clock policy.
 */
test.use({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const MATH = 'Synthetic Math Notation';
const PAPER = 'Synthetic Paper Four';
const entries: PlanEntry[] = [];

test.beforeAll(async () => {
  for (const form of ['fx-math', 'fx-paper4'] as const) entries.push(await planEntry(form));
});

/** Home over a catalogue of the two plan fixtures alone. */
async function open(page: Page, appUrl: string) {
  await routePlans(page, entries);
  await page.goto(appUrl);
  await expect(planCard(page, MATH)).toBeVisible();
}

/** Fill local storage for v2 attempt records, or empty it again: every save of a plan attempt fails meanwhile. */
async function fillQuota(page: Page, full: boolean) {
  await page.evaluate(value => {
    const quota = window as Window & { quotaFull?: boolean; quotaPatched?: boolean };
    quota.quotaFull = value;
    if (quota.quotaPatched) return;
    quota.quotaPatched = true;
    const setItem = Storage.prototype.setItem;
    Storage.prototype.setItem = function (key, item) {
      if (quota.quotaFull && key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
      setItem.call(this, key, item);
    };
  }, full);
}

/** Skip the break: the next section's intro opens with its title focused. */
async function skipBreak(page: Page) {
  await page.getByRole('button', { name: 'Skip Break' }).press('Enter');
  await expect(page.getByRole('heading', { name: 'Section 2', exact: true })).toBeFocused();
}

/** Sit the formula fixture through to its results, untimed, answering nothing. */
async function finishMath(page: Page) {
  await beginPlan(page, MATH);
  await startSection(page);
  await endSection(page);
  await skipBreak(page);
  await startSection(page);
  await endSection(page);
  await expect(page.getByRole('heading', { name: text.planFinished })).toBeFocused();
}

const markTab = (page: Page) => page.getByRole('tab', { name: 'Mark written questions' });
const exportButton = (page: Page) => page.getByRole('button', { name: text.exportAttempt, exact: true });
const leaveButton = (page: Page) => page.getByRole('button', { name: text.planMoreLeave, exact: true });
const homeButton = (page: Page) => page.getByRole('button', { name: text.planHome, exact: true });
const leftHeading = (page: Page) => page.getByRole('heading', { name: text.planLeftHeading });

/** A version 2 attempt file holding `snapshot`, as Export writes one. */
const planFile = (snapshot: Record<string, any>) =>
  JSON.stringify({ format: 'apcy-attempt', version: 2, examId: snapshot.examId, examHash: snapshot.examHash, snapshot });

async function importFile(page: Page, json: string) {
  await page.locator('.Home__file').setInputFiles({ name: 'attempt.json', mimeType: 'application/json', buffer: Buffer.from(json) });
  await expect(page.locator('.Notice--action')).toBeVisible();
}

/** Two boxes share no area. */
const apart = (a: { x: number; y: number; width: number; height: number }, b: typeof a) =>
  a.x + a.width <= b.x || b.x + b.width <= a.x || a.y + a.height <= b.y || b.y + b.height <= a.y;

/** The element a pointer at the centre of `locator` would reach is inside it: nothing covers it there. */
async function uncovered(locator: Locator) {
  return locator.evaluate(element => {
    const box = element.getBoundingClientRect();
    const hit = document.elementFromPoint(box.left + box.width / 2, box.top + box.height / 2);
    return !!hit && element.contains(hit);
  });
}

test('R1: a judgment whose save failed keeps the finished sitting open until it is saved, and is kept on return Home', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await finishMath(page);
  await markTab(page).click();
  const difference = page.locator('[data-criterion="difference"]');
  await fillQuota(page, true);
  await difference.getByRole('radio', { name: 'Earned', exact: true }).check();
  await expect(page.getByRole('alert').filter({ hasText: text.planSaveError })).toBeVisible();
  await expect(difference).toHaveAttribute('data-judgment', 'earned');
  // Home would close the only copy of the judgment: it waits for the save. Retry and Export stay offered.
  await expect(homeButton(page)).toBeDisabled();
  await expect(page.getByRole('button', { name: text.planRetry, exact: true })).toBeEnabled();
  await expect(exportButton(page)).toBeEnabled();
  await expect(page.locator('[data-plan-screen="finished"]')).toBeVisible();

  await fillQuota(page, false);
  await page.getByRole('button', { name: text.planRetry, exact: true }).press('Enter');
  await expect(page.getByRole('alert')).toHaveCount(0);
  await homeButton(page).press('Enter');
  await expect(resumeButton(page, MATH, 1)).toBeFocused();
  expect((await savedPlans(page))[0].snapshot.state.decisions).toEqual({ 'fx-math-m2-q01': { difference: 1 } });
  await resumeButton(page, MATH, 1).press('Enter');
  await markTab(page).click();
  await expect(difference).toHaveAttribute('data-judgment', 'earned');
});

test('R1: leaving a sitting whose save failed is refused from the frame too, until Retry saves it', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await expect(page.getByRole('button', { name: 'Mark for Review' })).toBeVisible();
  await fillQuota(page, true);
  await page.getByRole('button', { name: 'Mark for Review' }).press('Enter');
  await expect(page.getByRole('alert').filter({ hasText: text.planSaveError })).toBeVisible();
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await expect(page.getByRole('menuitem', { name: text.planMoreLeave })).toBeDisabled();
  await page.keyboard.press('Escape');
  await fillQuota(page, false);
  await page.getByRole('button', { name: text.planRetry, exact: true }).press('Enter');
  await expect(page.getByRole('alert')).toHaveCount(0);
  await leavePlan(page);
  await resumeButton(page, PAPER, 1).press('Enter');
  await expect(page.getByRole('button', { name: 'Mark for Review' })).toHaveAttribute('aria-pressed', 'true');
});

test.describe('the results\' formulas', () => {
  for (const width of [1280, 320]) {
    test.describe(`at ${width} pixels wide`, () => {
      test.use({ viewport: { width, height: 800 } });

      test('R2: rubric criteria and the worked answer draw their formulas as MathML, and a wide one scrolls by keyboard', async ({ page, appUrl, shot }) => {
        await open(page, appUrl);
        await finishMath(page);
        await markTab(page).click();
        const results = page.locator('[data-results="plan"]');
        const criteria = results.locator('.PlanMark__criterion');
        await expect(criteria).toHaveCount(3);
        for (let index = 0; index < 3; index++) expect(await criteria.nth(index).locator('math').count()).toBeGreaterThan(0);
        await page.getByRole('button', { name: text.planMarkWorkedShow }).press('Enter');
        const worked = page.getByRole('region', { name: text.planMarkWorked });
        expect(await worked.locator('math').count()).toBeGreaterThan(0);
        // No formula source shows anywhere on the finished page: not a delimiter, not a command.
        for (const source of ['\\(', '\\)', '\\[', '\\int', '\\min', '\\max', '\\to', '\\,']) await expect(page.locator('body')).not.toContainText(source);
        await expect(results.locator('.Math__fallback')).toHaveCount(0);
        // A formula wider than its line is a scroll region in the tab order; every one is reached by Tab in turn.
        const wide = results.locator('[data-wide]');
        const count = await wide.count();
        if (width === 320) expect(count, 'a formula too wide for a 320 pixel window').toBeGreaterThan(0);
        for (let index = 0; index < count; index++) {
          await expect(wide.nth(index)).toHaveAttribute('tabindex', '0');
          await expect(wide.nth(index)).toHaveAttribute('role', 'region');
        }
        await markTab(page).focus();
        const reached = new Set<number>();
        for (let step = 0; step < 40 && reached.size < count; step++) {
          await page.keyboard.press('Tab');
          const index = await wide.evaluateAll(boxes => boxes.indexOf(document.activeElement as HTMLElement));
          if (index >= 0) reached.add(index);
        }
        expect(reached.size).toBe(count);
        await shot(`marking-formulas-${width}`);
      });

      test('R14: the worked answer keeps its authored line breaks and indentation beside its formulas', async ({ page, appUrl, shot }) => {
        await open(page, appUrl);
        await finishMath(page);
        await markTab(page).click();
        await page.getByRole('button', { name: text.planMarkWorkedShow }).press('Enter');
        const worked = page.getByRole('region', { name: text.planMarkWorked });
        // fx-math's worked answer is three authored lines, the second indented by four spaces, with two formulas on each.
        await expect(worked.locator('math')).toHaveCount(6);
        await expect(worked.locator('.Math__fallback')).toHaveCount(0);
        const starts = await worked.evaluate(region => ['The quotient', 'it lies', 'so it tends'].map(words => {
          const walker = document.createTreeWalker(region, NodeFilter.SHOW_TEXT);
          for (let node = walker.nextNode(); node; node = walker.nextNode()) {
            const at = node.textContent!.indexOf(words);
            if (at < 0) continue;
            const range = document.createRange();
            range.setStart(node, at);
            range.setEnd(node, at + 1);
            const { left, top, bottom } = range.getBoundingClientRect();
            return { left, top, bottom };
          }
          return null;
        }));
        const [first, second, third] = starts;
        expect(first && second && third, 'each line\'s first words are drawn').toBeTruthy();
        expect(second!.top, 'the second line starts below the first').toBeGreaterThanOrEqual(first!.bottom - 1);
        expect(third!.top, 'the third line starts below the second').toBeGreaterThanOrEqual(second!.bottom - 1);
        expect(second!.left - first!.left, 'the second line keeps its indentation').toBeGreaterThan(8);
        expect(Math.abs(third!.left - first!.left), 'the third line starts at the margin').toBeLessThan(2);
        // A long line still wraps in the window: nothing scrolls sideways.
        expect(await worked.evaluate(region => region.scrollWidth <= region.clientWidth)).toBe(true);
        await shot(`worked-lines-${width}`);
      });
    });
  }
});

/** Record the size of every Blob or File the page reads, however it reads it. */
function recordReads() {
  const reads: number[] = [];
  (window as Window & { fileReads?: number[] }).fileReads = reads;
  for (const name of ['text', 'arrayBuffer', 'stream'] as const) {
    const original = Blob.prototype[name] as (this: Blob) => unknown;
    Object.defineProperty(Blob.prototype, name, { configurable: true, writable: true, value(this: Blob) { reads.push(this.size); return original.call(this); } });
  }
  for (const name of ['readAsText', 'readAsArrayBuffer', 'readAsDataURL', 'readAsBinaryString'] as const) {
    const original = FileReader.prototype[name] as (this: FileReader, blob: Blob, ...rest: unknown[]) => void;
    Object.defineProperty(FileReader.prototype, name, {
      configurable: true, writable: true, value(this: FileReader, blob: Blob, ...rest: unknown[]) { reads.push(blob.size); return original.call(this, blob, ...rest); },
    });
  }
}
const reads = (page: Page) => page.evaluate(() => [...(window as Window & { fileReads?: number[] }).fileReads ?? []]);
const clearReads = (page: Page) => page.evaluate(() => { (window as Window & { fileReads?: number[] }).fileReads!.length = 0; });

/** A saved plan attempt of `form` as a new attempt with another id, ready to write as a file. */
async function copyOfSaved(page: Page, id: string, change: (snapshot: Record<string, any>) => Record<string, any> = snapshot => snapshot) {
  const [record] = await savedPlans(page);
  return change({ ...record.snapshot, id });
}

test('R3: Home refuses a version 2 file over 2 MiB before reading it, and reads one within the limit once', async ({ page, appUrl }) => {
  await page.addInitScript(recordReads);
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await leavePlan(page);
  const small = planFile(await copyOfSaved(page, '0123456789abcdef0123456789abcdef'));
  const big = planFile(await copyOfSaved(page, 'fedcba9876543210fedcba9876543210'));
  const oversized = big + ' '.repeat(2_100_048 - Buffer.byteLength(big));
  expect(Buffer.byteLength(oversized)).toBe(2_100_048);

  await clearReads(page);
  await importFile(page, oversized);
  // At most the first bytes, to tell a legacy file from any other: never the file itself.
  expect((await reads(page)).filter(size => size > 64)).toEqual([]);
  await expect(page.locator('.Notice--action')).toHaveText(text.importTooLarge);
  await expect(resumeButton(page, PAPER, 2)).toHaveCount(0);

  await clearReads(page);
  await importFile(page, small);
  await expect(page.locator('.Notice--action')).toHaveText(text.importDone);
  // The accepted file is read once, whole.
  expect(await reads(page)).toEqual([Buffer.byteLength(small)]);
  await expect(resumeButton(page, PAPER, 2)).toBeVisible();
});

test('R3: a legacy attempt file over 2 MiB, which has no limit, is still imported through Home as before', async ({ page, appUrl }) => {
  await page.addInitScript(recordReads);
  await openBuilt(page, appUrl);
  // As the legacy export writes one (src/storage/files.ts), padded past 2 MiB with whitespace JSON allows.
  const snapshot = sittingRecord({ id: 'legacy-large', exit: true });
  const json = JSON.stringify({ format: 'apcy-attempt', version: 1, revision: null, examId: snapshot.attempt!.examId, examHash: snapshot.attempt!.examHash, snapshot });
  const padded = json + ' '.repeat(2_100_048 - Buffer.byteLength(json));
  await clearReads(page);
  await importFile(page, padded);
  await expect(page.locator('.Notice--action')).toHaveText(text.importDone);
  expect((await reads(page)).filter(size => size > 64)).toEqual([2_100_048]);
  await expect(attemptRow(page, 'legacy-large')).toBeVisible();
});

test('R4: the intro, the breaks and a loading section keep Export and Leave Attempt, and Start, Skip Break and Resume come first', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, MATH);
  // The intro: Start, then Export and Leave Attempt.
  const intro = page.getByRole('heading', { name: 'Section 1', exact: true });
  await expect(intro).toBeFocused();
  await expect(page.locator('.SectionIntro__actions button')).toHaveText(['Start', text.exportAttempt, text.planMoreLeave]);
  await expect(exportButton(page)).toBeEnabled();
  let download = page.waitForEvent('download');
  await exportButton(page).press('Enter');
  expect(JSON.parse(readFileSync(await (await download).path(), 'utf8'))).toMatchObject({ format: 'apcy-attempt', version: 2 });
  await leaveButton(page).press('Enter');
  await expect(leftHeading(page)).toBeFocused();
  await page.getByRole('button', { name: `Resume ${MATH}`, exact: true }).press('Enter');
  await expect(intro).toBeFocused();

  // The scheduled break: Skip Break is the first stop, and the break stays skippable.
  await startSection(page);
  await endSection(page);
  const rest = page.getByRole('heading', { name: 'Take a short break.' });
  await expect(rest).toBeFocused();
  await expect(page.locator('.BreakScreen__actions button')).toHaveText(['Skip Break', text.exportAttempt, text.planMoreLeave]);
  await page.keyboard.press('Tab');
  await expect(page.getByRole('button', { name: 'Skip Break' })).toBeFocused();
  download = page.waitForEvent('download');
  await exportButton(page).press('Enter');
  await download;
  await leaveButton(page).press('Enter');
  await expect(leftHeading(page)).toBeFocused();
  await page.getByRole('button', { name: `Resume ${MATH}`, exact: true }).press('Enter');
  await expect(rest).toBeFocused();
  await skipBreak(page);
  await startSection(page);

  // The unscheduled break: Resume Testing has focus; Leave Attempt asks first, as in the frame.
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await page.getByRole('menuitem', { name: 'Unscheduled Break' }).click();
  const pause = page.getByRole('dialog', { name: 'Take an unscheduled break?' });
  await pause.getByRole('checkbox').check();
  await pause.getByRole('button', { name: 'Take Unscheduled Break' }).press('Enter');
  await expect(page.getByRole('button', { name: 'Resume Testing' })).toBeFocused();
  await expect(page.locator('.UnscheduledBreak button')).toHaveText(['Resume Testing', text.exportAttempt, text.planMoreLeave]);
  download = page.waitForEvent('download');
  await exportButton(page).press('Enter');
  await download;
  await leaveButton(page).press('Enter');
  const leaving = page.getByRole('dialog', { name: text.exitTitle });
  await expect(leaving).toContainText(text.exitClockUntimed);
  await leaving.getByRole('button', { name: text.cancel, exact: true }).press('Enter');
  await page.getByRole('button', { name: 'Resume Testing' }).press('Enter');
  await expect(page.getByRole('textbox')).toBeVisible();
});

test('R4: a section still loading offers Export but not Leave, and a failed save holds Leave back on the intro', async ({ page, appUrl }) => {
  await open(page, appUrl);
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/exams/fx-paper4/questions/m2.js', async route => { await held; await route.fallback(); }, { times: 1 });
  await beginPlan(page, PAPER);
  await startSection(page);
  await endSection(page);
  await expect(page.getByRole('status')).toHaveText(text.planLoadingPart);
  await expect(exportButton(page)).toBeEnabled();
  await expect(leaveButton(page)).toHaveCount(0);
  const download = page.waitForEvent('download');
  await exportButton(page).press('Enter');
  await download;
  release();
  await expect(page.getByRole('button', { name: 'Start', exact: true })).toBeVisible();

  await fillQuota(page, true);
  await page.getByRole('button', { name: 'Start', exact: true }).press('Enter');
  await expect(page.getByRole('alert').filter({ hasText: text.planSaveError })).toBeVisible();
  await expect(leaveButton(page)).toBeDisabled();
  await expect(exportButton(page)).toBeEnabled();
  await fillQuota(page, false);
  await page.getByRole('button', { name: text.planRetry, exact: true }).press('Enter');
  await expect(page.getByRole('alert')).toHaveCount(0);
  await expect(leaveButton(page)).toBeEnabled();
});

test.describe('at 960 by 540', () => {
  test.use({ viewport: { width: 960, height: 540 } });

  test('R5: Next opens the next prompt at the top of the content band, and a timer tick keeps the place scrolled to', async ({ page, appUrl }) => {
    await page.clock.install();
    await open(page, appUrl);
    await beginPlan(page, MATH, 'Standard');
    await startSection(page);
    const band = page.locator('.ExamFrame__content');
    const top = () => band.evaluate(element => element.scrollTop);
    const room = () => band.evaluate(element => element.scrollHeight - element.clientHeight);
    // In a 540 pixel window the first two prompts both scroll.
    expect(await room()).toBeGreaterThan(40);
    await band.evaluate(element => { element.scrollTop = element.scrollHeight; });
    expect(await top()).toBeGreaterThan(40);
    await page.getByRole('button', { name: 'Next', exact: true }).click();
    await expect(page.locator('.QuestionPane[data-item="fx-math-m1-q02"]')).toBeVisible();
    expect(await room()).toBeGreaterThan(40);
    expect(await top()).toBe(0);
    // The clock redraws the frame each second; the place the student scrolled to stays.
    await band.evaluate(element => { element.scrollTop = 30; });
    const timer = page.getByRole('timer', { name: 'Time remaining' });
    const before = await timer.textContent();
    await page.clock.runFor(3000);
    await expect(timer).not.toHaveText(before!);
    expect(await top()).toBe(30);
    // Back opens the earlier prompt at its top too.
    await page.getByRole('button', { name: 'Back', exact: true }).click();
    await expect(page.locator('.QuestionPane[data-item="fx-math-m1-q01"]')).toBeVisible();
    expect(await top()).toBe(0);
  });
});

/** Paste `length` characters into `field` as the clipboard would, so the field's own paste guard decides. */
async function paste(field: Locator, length: number) {
  await field.evaluate((element, size) => {
    const data = new DataTransfer();
    data.setData('text/plain', 'x'.repeat(size));
    element.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
  }, length);
}

test('R6: the save warning and the refused-edit warning stack, each in full view with its action reachable', async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await beginPlan(page, MATH);
  await startSection(page);
  await endSection(page);
  await skipBreak(page);
  await startSection(page);
  const response = page.getByRole('textbox');
  // The section has begun, and its start is saved, before storage fills.
  await expect(response).toBeVisible();
  await fillQuota(page, true);
  await response.fill('An answer the window cannot save.');
  const saveAlert = page.getByRole('alert').filter({ hasText: text.planSaveError });
  await expect(saveAlert).toBeVisible();
  // A paste that would take the answer past its limit is refused whole, and says so, while the save still fails.
  await paste(response, 20_001);
  const refused = page.getByRole('alert').filter({ hasText: text.planEditRejected });
  await expect(refused).toBeVisible();
  const boxes = [await saveAlert.boundingBox(), await refused.boundingBox()];
  expect(boxes.every(Boolean)).toBe(true);
  expect(apart(boxes[0]!, boxes[1]!), 'the two warnings overlap').toBe(true);
  const viewport = page.viewportSize()!;
  for (const box of boxes) {
    expect(box!.x).toBeGreaterThanOrEqual(0);
    expect(box!.y).toBeGreaterThanOrEqual(0);
    expect(box!.x + box!.width).toBeLessThanOrEqual(viewport.width);
    expect(box!.y + box!.height).toBeLessThanOrEqual(viewport.height);
  }
  expect(await uncovered(saveAlert.locator('.PlanAlert__text'))).toBe(true);
  expect(await uncovered(refused.locator('.PlanAlert__text'))).toBe(true);
  const retry = saveAlert.getByRole('button', { name: text.planRetry, exact: true });
  expect(await uncovered(retry)).toBe(true);
  await shot('warnings-stacked', 'viewport');
  await fillQuota(page, false);
  await retry.click();
  await expect(saveAlert).toHaveCount(0);
});

/** Home over the development build's own catalogue: the legacy fixture forms and the fixture plans together. */
async function openBuilt(page: Page, appUrl: string) {
  await page.goto(appUrl);
  await expect(page.locator('.ExamCard[data-exam="fx-mini"]')).toBeVisible();
}
const card = (page: Page, id: string) => page.locator(`.ExamCard[data-exam="${id}"]`);
const chooseOn = (page: Page, id: string) => card(page, id).getByRole('button', { name: /^Choose |^Loading/ });
const legacySetup = (page: Page) => page.locator('.Setup:not(.Setup--plan)');

test('R7: while a legacy form loads no other form can be launched, and Back from its setup returns Home', async ({ page, appUrl }) => {
  let release!: () => void;
  const held = new Promise<void>(resolve => { release = resolve; });
  // Released straight to the app's server: the request is the app's own, which the network guard allows.
  await page.route('**/exams/fx-mini.questions.js', async route => { await held; await route.continue(); }, { times: 1 });
  await openBuilt(page, appUrl);
  await chooseOn(page, 'fx-mini').click();
  await expect(chooseOn(page, 'fx-mini')).toHaveText(text.loadingExam);
  // One opening at a time: the plan's Choose waits too.
  await expect(chooseOn(page, 'cyber/1/fx-math')).toBeDisabled();
  release();
  await expect(legacySetup(page)).toBeVisible();
  await page.getByRole('button', { name: text.setupBack, exact: true }).press('Enter');
  await expect(page.locator('.Home')).toBeVisible();
  await expect(chooseOn(page, 'fx-mini')).toBeFocused();

  // And the plan opens as before; Back from its setup returns Home, not to any legacy screen.
  await chooseOn(page, 'cyber/1/fx-math').press('Enter');
  await expect(page.getByRole('heading', { level: 1, name: MATH, exact: true })).toBeFocused();
  await page.getByRole('button', { name: text.back, exact: true }).press('Enter');
  await expect(page.locator('.Home')).toBeVisible();
  await expect(legacySetup(page)).toHaveCount(0);
  await expect(chooseOn(page, 'cyber/1/fx-math')).toBeFocused();
});

test('R8: after a plan sitting, Back from a legacy form\'s setup focuses that form\'s Choose', async ({ page, appUrl }) => {
  await openBuilt(page, appUrl);
  await beginPlan(page, MATH);
  await startSection(page);
  await leavePlan(page);
  await expect(resumeButton(page, MATH, 1)).toBeFocused();
  await chooseOn(page, 'fx-mini').press('Enter');
  await expect(legacySetup(page)).toBeVisible();
  await page.getByRole('button', { name: text.setupBack, exact: true }).press('Enter');
  await expect(chooseOn(page, 'fx-mini')).toBeFocused();
  // Nothing moves it later: two frames on, it is still there.
  await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  await expect(chooseOn(page, 'fx-mini')).toBeFocused();
  // A plan round trip still returns to the plan.
  await resumeButton(page, MATH, 1).press('Enter');
  await leavePlan(page);
  await expect(resumeButton(page, MATH, 1)).toBeFocused();
});

test('R10: with storage blocked, the left page and Home say a plan attempt lasts only while this window is open', async ({ page, appUrl }) => {
  await page.addInitScript(() => Object.defineProperty(window, 'localStorage', {
    configurable: true, get() { throw new DOMException('Blocked for the test', 'SecurityError'); },
  }));
  await open(page, appUrl);
  await beginPlan(page, PAPER);
  await startSection(page);
  await leavePlan(page, { stay: true });
  const left = page.locator('[data-plan-screen="left"]');
  await expect(left).not.toContainText('on this device');
  await expect(left).toContainText(text.planLeftLeadMemory);
  await expect(exportButton(page)).toBeEnabled();
  await backHome(page);
  const status = planCard(page, PAPER).locator('.ExamCard__status');
  await expect(status).not.toContainText('on this device');
  await expect(status).toHaveText(text.planCardMemoryOne);
});

/** Open Leave Attempt from More and return its words: the clock line and the acknowledgment; then cancel. */
async function leaveWords(page: Page) {
  await page.getByRole('button', { name: 'More', exact: true }).press('Enter');
  await page.getByRole('menuitem', { name: text.planMoreLeave }).click();
  const dialog = page.getByRole('dialog', { name: text.exitTitle });
  await expect(dialog).toBeVisible();
  const words = { body: await dialog.innerText(), acknowledge: await dialog.getByRole('checkbox').evaluate(box => box.closest('label')?.textContent ?? '') };
  await dialog.getByRole('button', { name: text.cancel, exact: true }).press('Enter');
  return words;
}

test('R11: the leave warning follows the attempt\'s own clock policy: running, frozen after an import, and untimed', async ({ page, appUrl }) => {
  await open(page, appUrl);
  await beginPlan(page, PAPER, 'Standard');
  await startSection(page);
  const running = await leaveWords(page);
  expect(running.body).toContain(text.exitClock);
  expect(running.acknowledge).toContain(text.exitAcknowledge);

  // The same sitting, imported as an attempt whose clock stops while it is left.
  const frozen = await copyOfSaved(page, 'aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa', snapshot => ({ ...snapshot, options: { ...snapshot.options, clockOnExit: 'freezes' } }));
  await leavePlan(page);
  await importFile(page, planFile(frozen));
  await expect(page.locator('.Notice--action')).toHaveText(text.importDone);
  await resumeButton(page, PAPER, 2).press('Enter');
  await expect(page.getByRole('timer', { name: 'Time remaining' })).toBeVisible();
  const stops = await leaveWords(page);
  expect(stops.body).toContain(text.exitClockFrozen);
  expect(stops.body).not.toContain(text.exitClock);
  expect(stops.acknowledge).toContain(text.exitAcknowledgeFrozen);
  await leavePlan(page);
  const imported = (await savedPlans(page)).find(record => record.snapshot.id === frozen.id);
  expect(imported.snapshot.state.frozen).toBeGreaterThan(0);

  await beginPlan(page, PAPER, 'Untimed');
  await startSection(page);
  const untimed = await leaveWords(page);
  expect(untimed.body).toContain(text.exitClockUntimed);
  expect(untimed.acknowledge).toContain(text.exitAcknowledgeUntimed);
});
