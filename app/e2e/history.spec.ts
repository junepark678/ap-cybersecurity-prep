import { readFileSync } from 'node:fs';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import {
  EPOCH, attemptRow, finishedRecord, questionPackage, recordKey, resumeFromHome, seedRecords, sittingRecord
} from './support/sitting.ts';
import type { AttemptSnapshot } from '../src/engine/index.ts';
import { serializeAttempt } from '../src/storage/files.ts';
import { text } from '../src/text/catalogue.ts';

const id = 'shared';
const key = recordKey(id);
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const saved = (page: Page) => page.evaluate(key => localStorage.getItem(key), key);

async function otherHome(page: Page, url: string) {
  const other = await page.context().newPage();
  await other.clock.setFixedTime(EPOCH);
  await other.goto(url);
  await expect(other.locator('.Home')).toBeVisible();
  return other;
}

/** Fail only this window's writes to one attempt. Other attempts, the
 * availability probe, the derived index and the second window still work. */
async function failWrites(page: Page, blocked = key) {
  await page.evaluate(key => {
    const put = Storage.prototype.setItem;
    Storage.prototype.setItem = function (k, value) {
      if (k === key) throw new DOMException('full', 'QuotaExceededError');
      put.call(this, k, value);
    };
    window.addEventListener('allow-writes', () => { Storage.prototype.setItem = put; }, { once: true });
  }, blocked);
}

async function importFile(page: Page, snapshot: ReturnType<typeof sittingRecord>, memory = false) {
  await page.locator('.Home__file').setInputFiles({
    name: 'attempt.json', mimeType: 'application/json', buffer: Buffer.from(serializeAttempt(snapshot as AttemptSnapshot, 5))
  });
  await expect(page.locator('.Home__live')).toHaveText(memory ? text.importDoneMemory : text.importDone);
}

async function download(page: Page, action: RegExp, student: string) {
  await page.getByRole('button', { name: action }).click();
  return confirmDownload(page, student);
}

async function confirmDownload(page: Page, student: string) {
  const dialog = page.getByRole('dialog', { name: text.exportTitle });
  await expect(dialog).toContainText(student);
  await expect(dialog).toContainText(text.exportPrivacy);
  const file = page.waitForEvent('download');
  await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
  return JSON.parse(readFileSync(await (await file).path(), 'utf8'));
}

async function askDelete(page: Page) {
  await attemptRow(page, id).getByRole('button', { name: /^Delete,/ }).click();
  await page.getByRole('dialog').getByRole('checkbox').check();
}

test('another window’s first record loads its exam and a replacement invalidates deletion', async ({ page, appUrl }) => {
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  const other = await otherHome(page, appUrl);
  await importFile(other, sittingRecord({ id }));
  const row = attemptRow(page, id);
  await expect(row.getByRole('button', { name: /^Resume, .*Robin/ })).toBeVisible();
  await expect(page.locator('[data-exam="fx-full"]')).toHaveAttribute('data-status', 'inProgress');
  await askDelete(page);
  await askDelete(other);
  await button(other, text.deleteConfirm).click();
  await expect(attemptRow(other, id)).toHaveCount(0);
  // A running engine remembers prior locks even after reset. Import into a fresh session.
  await other.reload();
  await importFile(other, sittingRecord({ id, name: 'Morgan' }));
  await expect(row.locator('.Attempt__name')).toHaveText('Morgan');
  const replacement = await saved(other);
  await button(page, text.deleteConfirm).click();
  await expect(page.locator('.Home__live')).toHaveText(text.deleteFailed);
  expect(await saved(page)).toBe(replacement);
});

for (const action of ['Resume', 'Results']) {
  test(`${action} refuses the same key reused before the storage event arrives`, async ({ page, appUrl }) => {
    const snapshot = action === 'Resume' ? sittingRecord({ id }) : finishedRecord({ id });
    const wrap = (recordId: string) => JSON.stringify({ recordId, snapshot, writerId: 'other', revision: 3 });
    await seedRecords(page, { [id]: wrap('a'.repeat(32)) });
    await page.goto(appUrl);
    const requests: string[] = [];
    page.on('request', request => { if (request.url().endsWith('.answers.js')) requests.push(request.url()); });
    const replacement = wrap('b'.repeat(32));
    await attemptRow(page, id).getByRole('button', { name: new RegExp('^' + action + ',') })
      .evaluate((button, { key, replacement }) => {
        localStorage.setItem(key, replacement);
        (button as HTMLButtonElement).click();
      }, { key, replacement });
    await expect(page.locator('.Home__live')).toContainText(action === 'Resume' ? text.openChanged : text.openInvalid);
    await expect(page.locator('.Home__title')).toBeFocused();
    expect(await saved(page)).toBe(replacement);
    expect(requests).toEqual([]);
  });
}

test('replacing the attempt while answers load keeps focus and retry away from the new record', async ({ page, appUrl }) => {
  await seedRecords(page, { [id]: finishedRecord({ id }) });
  let release!: () => void;
  const blocked = new Promise<void>(resolve => { release = resolve; });
  await page.route('**/*.answers.js', async route => { await blocked; await route.continue(); });
  await page.goto(appUrl);
  const requested = page.waitForRequest('**/*.answers.js');
  await attemptRow(page, id).getByRole('button', { name: /^Results,/ }).press('Enter');
  await requested;
  const other = await otherHome(page, appUrl);
  await askDelete(other);
  await button(other, text.deleteConfirm).click();
  await importFile(other, finishedRecord({ id, name: 'Morgan' }));
  await expect(attemptRow(page, id).locator('.Attempt__name')).toHaveText('Morgan');
  const replacement = await saved(other);
  release();
  await expect(page.locator('.Home__live')).toContainText(text.openInvalid);
  await expect(page.locator('.Home__title')).toBeFocused();
  await button(page, text.retry).press('Enter');
  await expect(page.locator('.Home__title')).toBeFocused();
  await expect(page.locator('.Results')).toHaveCount(0);
  expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA: object }).APCY_DATA))).not.toContain('fx-full/answers');
  expect(await saved(page)).toBe(replacement);
});

for (const change of ['exam', 'hash']) {
  test(`a retained record ID cannot redirect Results focus after a changed ${change}`, async ({ page, appUrl }) => {
    const wrap = (snapshot: ReturnType<typeof finishedRecord>) =>
      JSON.stringify({ recordId: 'a'.repeat(32), writerId: 'other', revision: 3, snapshot });
    await seedRecords(page, { [id]: wrap(finishedRecord({ id })) });
    let release!: () => void;
    const blocked = new Promise<void>(resolve => { release = resolve; });
    await page.route('**/*.answers.js', async route => { await blocked; await route.continue(); });
    await page.goto(appUrl);
    const requested = page.waitForRequest('**/*.answers.js');
    await attemptRow(page, id).getByRole('button', { name: /^Results,/ }).press('Enter');
    await requested;
    const other = await otherHome(page, appUrl);
    const next = finishedRecord({ id, name: 'Morgan', pack: questionPackage(change === 'exam' ? 'fx-mini' : 'fx-full') });
    if (change === 'hash') next.attempt!.examHash = 'f'.repeat(64);
    await other.evaluate(({ key, value }) => localStorage.setItem(key, value), { key, value: wrap(next) });
    release();
    await expect(page.locator('.Home__live')).toContainText(text.openInvalid);
    await expect(page.locator('.Home__title')).toBeFocused();
    expect(await saved(page)).toBe(wrap(next));
  });
}

async function replaceBeforeNotification(page: Page, appUrl: string) {
  await page.addInitScript(key => {
    window.addEventListener('storage', event => { if (event.key === key) event.stopImmediatePropagation(); }, true);
  }, key);
  await seedRecords(page, { [id]: finishedRecord({ id }) });
  await page.goto(appUrl);
  await attemptRow(page, id).getByRole('button', { name: /^Results,/ }).click();
  await page.getByRole('tab', { name: text.resultsTabScoring }).click();
  await failWrites(page);
  await page.locator('[data-criterion="A.a-r1"] input[value="earned"]').click();
  await expect(page.locator('.ResultsNotice')).toContainText(text.resultsSaveFailed);

  const other = await otherHome(page, appUrl);
  await askDelete(other);
  await button(other, text.deleteConfirm).click();
  await importFile(other, finishedRecord({ id, name: 'Morgan', decisions: [0, 1] }));
  const replacement = await saved(other);
  // An unrelated event refreshes history while the original Results remain open.
  await importFile(other, finishedRecord({ id: 'another', name: 'Casey' }));
  await expect(page.locator('.Results__name')).toHaveText('Robin');
  return replacement;
}

test('export confirmation survives discovery of a replacement while saving', async ({ page, appUrl }) => {
  const replacement = await replaceBeforeNotification(page, appUrl);
  // The flush discovers the replacement after the confirmation opens.
  await page.locator('[data-criterion="A.a-r2"] input[value="not"]').evaluate(radio => {
    (radio as HTMLInputElement).click();
    document.querySelector<HTMLButtonElement>('.ResultsNotice--warning .TextButton')!.click();
  });
  await expect(page.locator('.ReadOnlyNotice')).toBeVisible();
  const file = await confirmDownload(page, 'Robin');
  expect(file.snapshot.attempt.studentName).toBe('Robin');
  expect(file.results).toEqual({ decisions: { 'A.a-r1': 1, 'A.a-r2': 0 } });
  expect(await saved(page)).toBe(replacement);
});

test('a delayed replacement event cannot redirect Results recovery or Return to Home', async ({ page, appUrl }) => {
  const replacement = await replaceBeforeNotification(page, appUrl);
  const file = await download(page, /^Export,/, 'Robin');
  expect(file.snapshot.attempt.studentName).toBe('Robin');
  expect(file.results).toEqual({ decisions: { 'A.a-r1': 1 } });
  await page.evaluate(() => window.dispatchEvent(new Event('allow-writes')));
  await button(page, text.resultsHome).click();
  await expect(page.locator('.Home__title')).toBeFocused();
  await expect(page.locator('.Home__live')).toHaveText(text.homeSaveConflicts);
  expect((await download(page, /^Export unsaved copy 1, Robin,/, 'Robin')).snapshot).toEqual(file.snapshot);
  expect(await saved(page)).toBe(replacement);
});

test('a failed import keeps its warning across another save and clears it on deletion', async ({ page, appUrl }) => {
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  await failWrites(page);
  await importFile(page, sittingRecord({ id }), true);
  await importFile(page, sittingRecord({ id: 'other' }));
  await expect(button(page, text.saveRetry)).toBeVisible();
  await expect(attemptRow(page, id)).toContainText(text.attemptMemoryOnly);
  await expect(attemptRow(page, 'other')).not.toContainText(text.attemptMemoryOnly);
  expect(await saved(page)).toBeNull();
  await askDelete(page);
  await button(page, text.deleteConfirm).click();
  await expect(page.locator('.Home__live')).toHaveText(text.deleted);
  await expect(page.locator('.Notice--save')).toHaveCount(0);
  await expect(attemptRow(page, 'other')).toBeVisible();
});

test('every export names and downloads its exact copy, even after Results', async ({ page, appUrl }) => {
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  const other = await otherHome(page, appUrl);
  await failWrites(page);
  const mine = finishedRecord({ id, decisions: [1, 0] });
  const theirs = finishedRecord({ id, name: 'Morgan', decisions: [0, 1] });
  await importFile(page, mine, true);
  await importFile(other, theirs);
  await expect(attemptRow(page, id).locator('.Attempt__name')).toHaveText('Morgan');
  expect((await download(page, /^Export,/, 'Morgan')).snapshot).toEqual(theirs);
  expect((await download(page, /^Export unsaved copy 1,/, 'Robin')).snapshot).toEqual(mine);
  await page.evaluate(() => window.dispatchEvent(new Event('allow-writes')));
  await attemptRow(page, id).getByRole('button', { name: /^Results,/ }).click();
  await button(page, text.resultsHome).click();
  const recovered = await download(page, /^Export unsaved copy 1,/, 'Robin');
  expect(recovered.snapshot).toEqual(mine);
  expect(recovered.results.decisions).toEqual(mine.attempt!.decisions);
});

for (const conflict of [false, true]) {
  test(`failed takeover keeps another attempt's ${conflict ? 'conflict' : 'pending'} copy exportable`, async ({ page, appUrl }) => {
    await seedRecords(page, { [id]: sittingRecord({ id, intro: true }) });
    await page.goto(appUrl);
    const other = await otherHome(page, appUrl);
    await failWrites(page, recordKey('work'));
    const mine = sittingRecord({ id: 'work', name: 'Casey' });
    await importFile(page, mine, true);
    if (conflict) {
      await importFile(other, sittingRecord({ id: 'work', name: 'Morgan' }));
      await expect(attemptRow(page, 'work').locator('.Attempt__name')).toHaveText('Morgan');
    }
    await resumeFromHome(page, id);
    await expect(button(page, text.introStart)).toBeVisible();
    await askDelete(other);
    await button(other, text.deleteConfirm).click();
    await button(page, text.continueHere).press('Enter');
    await expect(page.locator('.ReadOnlyNotice')).toContainText(text.continueFailed);
    const copy = await download(page, /^Export unsaved copy 1, Casey, .*attempt ID work$/, 'Casey');
    expect(copy.snapshot).toEqual(mine);
    expect(await saved(page)).toBeNull();
  });
}

test('read-only recovery exports a failed edit after the owner disappears', async ({ page, appUrl }) => {
  await seedRecords(page, { [id]: sittingRecord({ id }) });
  await page.goto(appUrl);
  await resumeFromHome(page, id);
  const other = await otherHome(page, appUrl);
  await failWrites(page);
  await page.locator('[data-option="B"]').click();
  await page.evaluate(() => window.dispatchEvent(new Event('blur')));
  expect(JSON.parse((await saved(page))!).snapshot.attempt.questions[1].selected).toBeNull();
  await askDelete(other);
  await button(other, text.deleteConfirm).click();
  await button(page, text.continueHere).press('Enter');
  await expect(page.locator('.ReadOnlyNotice')).toContainText(text.continueFailed);
  const copy = await download(page, /^Export unsaved copy 1,/, 'Robin');
  expect(copy.snapshot.attempt.questions[1].selected).toBe('B');
  expect(await saved(page)).toBeNull();
});

for (const section of ['I', 'II'] as const) {
  test(`takeover after Section ${section} expiry focuses the interactive destination`, async ({ page, appUrl }) => {
    await seedRecords(page, { [id]: sittingRecord({ id, section }) });
    await page.goto(appUrl);
    await resumeFromHome(page, id);
    await expect(page.locator('.ExamFrame')).toBeVisible();
    const other = await otherHome(page, appUrl);
    await resumeFromHome(other, id);
    const claim = button(page, text.continueHere);
    await expect(claim).toBeFocused();
    // Playwright's clock is shared by the context. Stop the owner before
    // moving time so only Continue here can reconcile the section deadline.
    await other.close();
    const pack = questionPackage();
    const minutes = section === 'I' ? pack.section1.minutes : pack.section2.minutes;
    await page.clock.setFixedTime(EPOCH + (minutes + 4) * 60_000);
    await claim.press('Enter');
    await expect(page.locator('.TimeUp')).toBeVisible();
    await expect(page.locator(section === 'I' ? '.BreakScreen__heading' : '.Completion__heading')).toBeFocused();
  });
}
