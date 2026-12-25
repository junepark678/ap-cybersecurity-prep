import { readFileSync } from 'node:fs';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectNoHorizontalOverflow, expectStyle } from './harness.ts';
import { readDistCatalogue } from './support/dist.ts';
import {
  EPOCH, attemptRow, finishedRecord, questionPackage, recordKey, resumeFromHome, seedRecords, sittingRecord
} from './support/sitting.ts';
import type { Snapshot } from '../src/engine/index.ts';
import { t, text } from '../src/text/catalogue.ts';
import { trainerText } from '../src/text/trainer.ts';

/**
 * Home (S0), setup (S1) and Resume, #90, in the built app over HTTP in both browsers. Every sitting is written by the
 * real engine (support/sitting.ts) or started through the screens; the page clock is fixed so time on home is exact.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const FULL = questionPackage('fx-full');
const MINI = questionPackage('fx-mini');
const MINUTE = 60_000;
/**
 * R14 marks that `apcy guard` does not already refuse in app/ and the built output (it catches the spelled-out
 * marks, so they cannot be written here), and R11's administrative steps.
 */
const MARKS = /AP\s*®|\bAP\b/i;
const ENTRY_STEPS = /sign[ -]?in|log[ -]?in|check[ -]?in|room code|start code|pledge|proctor/i;

const card = (page: Page, id: string) => page.locator(`[data-exam="${id}"]`);
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const setup = (page: Page) => ({
  name: page.getByLabel(text.setupName),
  standard: page.getByRole('radio', { name: new RegExp(`^${text.timingStandard}`) }),
  extended: page.getByRole('radio', { name: new RegExp(`^${text.timingExtended}`) }),
  untimed: page.getByRole('radio', { name: new RegExp(`^${text.timingUntimed}`) }),
  practice: page.getByRole('switch', { name: new RegExp(`^${text.setupPractice}`) }),
  begin: button(page, text.setupBegin),
  back: button(page, text.setupBack),
});

/** Every attempt record in the page's storage, by id, as the engine saved it. */
async function storedAttempts(page: Page): Promise<Record<string, Snapshot>> {
  const raw = await page.evaluate(() => Object.fromEntries(Object.keys(localStorage).filter(key => key.startsWith('apcy:v1:attempt:'))
    .map(key => [key.slice('apcy:v1:attempt:'.length), localStorage.getItem(key)!])));
  return Object.fromEntries(Object.entries(raw).map(([id, value]) => { const record = JSON.parse(value); return [id, record.snapshot ?? record]; }));
}

async function openHome(page: Page, appUrl: string) {
  await page.goto(appUrl);
  await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

async function chooseExam(page: Page, id: string) {
  await card(page, id).getByRole('button', { name: /^Choose\b/ }).click();
  await expect(setup(page).begin).toBeVisible();
}

/** WCAG 2.x relative luminance contrast of two `rgb(...)` colours. */
function contrast(a: string, b: string): number {
  const luminance = (colour: string) => {
    const [r, g, b] = colour.match(/\d+(\.\d+)?/g)!.slice(0, 3).map(Number).map(value => {
      const c = value / 255;
      return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
    });
    return 0.2126 * r + 0.7152 * g + 0.0722 * b;
  };
  const [light, dark] = [luminance(a), luminance(b)].sort((x, y) => y - x);
  return (light + 0.05) / (dark + 0.05);
}
const css = (locator: ReturnType<Page['locator']>, property: string) =>
  locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);

/** Writes one more record into storage and reloads, as if it had been saved earlier. */
async function storeAndReload(page: Page, record: Snapshot) {
  await page.evaluate(([key, value]) => localStorage.setItem(key, value), [recordKey(record.attempt!.id), JSON.stringify(record)] as const);
  await page.reload();
  await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
}

test('both fixtures show their status after a scripted start, exit and finish', { tag: ['@UI-FLOW-11', '@UI-FLOW-34', '@DEC-18', '@DEC-29'] }, async ({ page, appUrl, shot }) => {
  await page.clock.setFixedTime(EPOCH);
  await openHome(page, appUrl);
  await checkRequirement('UI-FLOW-11', async () => {
    // A development build also lists its fixture plan forms (#435); the legacy cards are these two.
    await expect(page.locator('.ExamCard:not(.ExamCard--plan)')).toHaveCount(2);
    for (const id of ['fx-mini', 'fx-full']) {
      await expect(card(page, id).locator('.ExamCard__status')).toHaveText(text.examNotStarted);
      await expect(card(page, id).getByRole('button', { name: text.choose })).toBeVisible();
    }
    await expect(page.getByRole('heading', { name: text.unfinishedHeading })).toHaveCount(0);
  });
  await shot('home-not-started');

  // fx-full started and left through the confirmed exit 25 minutes in; fx-mini finished.
  await storeAndReload(page, sittingRecord({ id: 'started', pack: FULL, index: 3, at: EPOCH - 25 * MINUTE, exit: true }));
  await storeAndReload(page, finishedRecord({ id: 'done', pack: MINI, at: EPOCH - 60 * MINUTE }));
  await checkRequirement('DEC-18', async () => {
    const unfinished = page.locator('section', { has: page.getByRole('heading', { name: text.unfinishedHeading }) });
    const exams = page.locator('section', { has: page.getByRole('heading', { name: text.heading }) });
    expect((await unfinished.boundingBox())!.y, 'unfinished attempts sit above the available exams').toBeLessThan((await exams.boundingBox())!.y);
    await expect(unfinished.locator('[data-attempt]')).toHaveCount(1);
    await expect(attemptRow(page, 'started').getByRole('button', { name: text.resume })).toBeVisible();
  });
  await checkRequirement('DEC-29', async () => {
    // The section started and was left 25 minutes ago; its clock ran on while the attempt was closed.
    const left = `${FULL.section1.minutes - 25}:00`;
    await expect(card(page, 'fx-full').locator('.ExamCard__status')).toHaveText(`In progress: ${text.sectionI}, ${left} left`);
    await expect(attemptRow(page, 'started').locator('.Attempt__status')).toHaveText(`${text.sectionI}, ${left} left`);
    await expect(attemptRow(page, 'started').locator('.Attempt__note--clock')).toHaveText(text.attemptClockRunning);
  });
  const finished = card(page, 'fx-mini');
  await expect(finished.locator('.ExamCard__status')).toHaveText('Completed, last active Dec 17, 2026, 8:02 AM');
  await expect(attemptRow(page, 'done').getByRole('button', { name: text.results })).toBeVisible();
  await expect(attemptRow(page, 'done').getByRole('button', { name: text.resume })).toHaveCount(0);
  await expect(attemptRow(page, 'done').locator('.Attempt__facts')).toContainText('Robin');
  await expect(attemptRow(page, 'done').locator('.Attempt__facts')).toContainText('done');
  expect(await page.locator('.Home').innerText(), 'home shows no score').not.toMatch(/%|\d+\s*\/\s*\d+|points|correct/i);
  await shot('home-in-progress', card(page, 'fx-full'));
  await shot('home-completed', finished);
  await shot('home-in-progress-and-completed');
});

test('setup needs a nonblank name, shows the options and puts the name in the exam footer', { tag: ['@UI-FLOW-12', '@UI-FLOW-36', '@DEC-18', '@UI-FOOT-02'] }, async ({ page, appUrl, shot }) => {
  await page.clock.setFixedTime(EPOCH);
  await openHome(page, appUrl);
  await chooseExam(page, 'fx-full');
  const s = setup(page);
  await checkRequirement('UI-FLOW-36', async () => {
    await expect(page.getByRole('heading', { level: 1 })).toHaveText(FULL.title);
    await expect(page.locator('.Setup__fact--I')).toHaveText(`Section I: ${FULL.section1.questions.length} multiple-choice questions, ${FULL.section1.minutes} minutes`);
    await expect(page.locator('.Setup__fact--break')).toHaveText(`Break: ${FULL.break_minutes} minutes, which you can skip`);
    await expect(page.locator('.Setup__fact--II')).toHaveText(`Section II: 5 written parts, ${FULL.section2.minutes} minutes`);
    await expect(s.name).toBeFocused();
    await expect(s.name).toHaveValue('');
    await expect(s.standard).toBeChecked();
    await expect(s.practice).toBeChecked();
    await expect(page.getByText(text.homeStorage)).toBeVisible();
  });
  await test.step('the name is marked required and each hint is a description, read once', async () => {
    await expect(s.name).toHaveAttribute('required', '');
    await expect(s.name).toHaveJSProperty('required', true);
    await expect(s.name).toHaveAccessibleName(`${text.setupName} ${text.setupRequired}`);
    await expect(s.name).toHaveAccessibleDescription(text.setupNameHint);
    await expect(s.standard).toHaveAccessibleName(text.timingStandard);
    await expect(s.standard).toHaveAccessibleDescription(text.setupStandardHint);
    await expect(s.untimed).toHaveAccessibleName(text.timingUntimed);
    await expect(s.untimed).toHaveAccessibleDescription(text.setupUntimedHint);
    await expect(s.practice).toHaveAccessibleName(text.setupPractice);
    await expect(s.practice).toHaveAccessibleDescription(text.setupPracticeOn);
  });
  await test.step('the unchecked radio ring and the off switch track keep 3:1 against the page (WCAG 1.4.11)', async () => {
    const page_ = await css(page.locator('.Setup'), 'background-color');
    expect(contrast(await css(s.extended, 'border-top-color'), page_), 'unchecked radio ring').toBeGreaterThanOrEqual(3);
    expect(contrast(await css(s.standard, 'border-top-color'), page_), 'checked radio ring').toBeGreaterThanOrEqual(3);
    await s.practice.uncheck();
    expect(contrast(await css(s.practice, 'background-color'), page_), 'off switch track').toBeGreaterThanOrEqual(3);
    await expect(s.practice).toHaveAccessibleDescription(text.setupPracticeOff);
    await shot('setup-practice-off', 'viewport');
    await s.untimed.check();
    await expect(s.practice).toBeChecked();
    await expect(s.practice).toBeDisabled();
    await expect(s.practice).toHaveAccessibleDescription(text.setupPracticeUntimed);
    await expect(page.locator('.Setup__fact--I')).toContainText(text.durationUntimed);
    await shot('setup-untimed', 'viewport');
    await s.standard.check();
    await expect(s.practice).not.toBeChecked();
    await s.practice.check();
  });
  await checkRequirement('DEC-18', async () => {
    await expect(s.begin).toHaveAttribute('aria-disabled', 'true');
    await s.name.fill('   ');
    await expect(s.begin).toHaveAttribute('aria-disabled', 'true');
    // A press on the disabled control and Enter in the field both do nothing.
    await s.begin.click({ force: true });
    await s.name.press('Enter');
    await expect(s.begin).toBeVisible();
    expect(await storedAttempts(page)).toEqual({});
    await s.name.fill('  Robin Q  ');
    await expect(s.begin).not.toHaveAttribute('aria-disabled');
  });
  await shot('setup', 'viewport');
  // Zooming a 1280×800 window to 125% leaves a 1024×640 CSS viewport. The advisory follows it live, and the name survives.
  const advisory = page.getByText(text.setupSmallWindow);
  await expect(advisory).toHaveCount(0);
  await page.setViewportSize({ width: 1024, height: 640 });
  await expect(advisory).toBeVisible();
  await advisory.scrollIntoViewIfNeeded();
  await shot('setup-small-window', 'viewport');
  await page.setViewportSize({ width: 1280, height: 800 });
  await expect(advisory).toHaveCount(0);
  await expect(s.name).toHaveValue('  Robin Q  ');
  await s.name.focus();
  // Enter in the name field is Begin; the name is trimmed.
  await s.name.press('Enter');
  await checkRequirement('UI-FLOW-12', async () => {
    await expect(page.locator('.SectionIntro')).toBeVisible();
    const [record] = Object.values(await storedAttempts(page));
    expect(record.phase).toEqual({ kind: 'sectionIntro', section: 'I' });
    expect(record.attempt!.studentName).toBe('Robin Q');
  });
  await button(page, text.introStart).click();
  await checkRequirement('UI-FOOT-02', async () => {
    await expect(page.locator('.ExamFrame__name')).toHaveText('Robin Q');
  });
  await expect(page.locator('.Timer__digits')).toHaveText(`${FULL.section1.minutes}:00`);
});

test('each setup option reaches the engine options of the new attempt', { tag: ['@UI-FLOW-37', '@DEC-19'] }, async ({ page, appUrl }) => {
  await page.clock.setFixedTime(EPOCH);
  await openHome(page, appUrl);
  const s = setup(page);
  const common = { breakMinutes: FULL.break_minutes, clockOnExit: 'runs' };
  const cases: [string, (s: ReturnType<typeof setup>) => Promise<void>, object, string][] = [
    ['defaults', async () => {}, { timing: 'standard', allowEarlyEnd: true }, `${FULL.section1.minutes} minutes`],
    ['practice off', async () => { await s.practice.uncheck(); }, { timing: 'standard', allowEarlyEnd: false }, `${FULL.section1.minutes} minutes`],
    ['time and a half, practice off', async () => { await s.extended.check(); await s.practice.uncheck(); },
      { timing: 'extended', allowEarlyEnd: false, extendedMinutes: { I: Math.ceil(FULL.section1.minutes * 1.5), II: Math.ceil(FULL.section2.minutes * 1.5) } }, `${Math.ceil(FULL.section1.minutes * 1.5)} minutes`],
    ['untimed', async () => {
      await s.practice.uncheck();
      await s.untimed.check();
      await expect(s.practice).toBeChecked();
      await expect(s.practice).toBeDisabled();
    }, { timing: 'untimed', allowEarlyEnd: true }, text.durationUntimed],
    ['untimed and back restores the timed setting', async () => {
      await s.practice.uncheck();
      await s.untimed.check();
      await s.standard.check();
      await expect(s.practice).not.toBeChecked();
      await expect(s.practice).toBeEnabled();
    }, { timing: 'standard', allowEarlyEnd: false }, `${FULL.section1.minutes} minutes`],
  ];
  await checkRequirement('DEC-19', async () => {
    for (const [label, act, expected, duration] of cases) {
      await test.step(label, async () => {
        const before = Object.keys(await storedAttempts(page));
        await chooseExam(page, 'fx-full');
        await expect(s.name, 'every visit starts with an empty name').toHaveValue('');
        await act(s);
        await expect(page.locator('.Setup__fact--I')).toContainText(duration);
        await s.name.fill(label);
        await s.begin.click();
        await expect(page.locator('.SectionIntro')).toBeVisible();
        const after = await storedAttempts(page);
        const added = Object.keys(after).filter(id => !before.includes(id));
        expect(added, 'Begin adds one attempt and keeps the earlier ones').toHaveLength(1);
        expect(after[added[0]].attempt!.options).toEqual({ ...expected, ...common });
        await page.reload();
        await expect(attemptRow(page, added[0])).toBeVisible();
      });
    }
  });
  await checkRequirement('UI-FLOW-37', async () => {
    await expect(page.locator('[data-attempt]')).toHaveCount(cases.length);
  });
});

test('Resume returns to the same question with the time the exit ruling leaves', { tag: ['@UI-FLOW-34', '@DEC-29', '@UI-EXT-04'] }, async ({ page, appUrl, shot }) => {
  await seedRecords(page, { 'e2e-frame': sittingRecord({ index: 6, exit: true }) });
  await openHome(page, appUrl);
  const row = attemptRow(page, 'e2e-frame');
  await expect(row.locator('.Attempt__status')).toHaveText(`${text.sectionI}, ${FULL.section1.minutes}:00 left`);
  await expect(page.locator('.ExamFrame')).toHaveCount(0);
  // Three minutes pass while the student is at home.
  await page.clock.setFixedTime(EPOCH + 3 * MINUTE);
  await checkRequirement('UI-EXT-04', async () => {
    await expect(row.locator('.Attempt__status')).toHaveText(`${text.sectionI}, ${FULL.section1.minutes - 3}:00 left`);
  });
  await checkRequirement('DEC-29', async () => {
    await resumeFromHome(page);
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(`Question 7 of ${FULL.section1.questions.length}`);
    await expect(page.locator('.Timer__digits')).toHaveText(`${FULL.section1.minutes - 3}:00`);
    const stored = (await storedAttempts(page))['e2e-frame'];
    expect(stored.phase).toEqual({ kind: 'question', section: 'I', index: 6 });
    expect(stored.attempt!.lastObservedNow).toBe(EPOCH + 3 * MINUTE);
    expect(stored.attempt!.sections.I.remainingSeconds).toBe((FULL.section1.minutes - 3) * 60);
  });
  await shot('resumed-question-7', 'viewport');
});

test('Resume after an exit from review opens the last question; a reload on review restores review', { tag: ['@UI-FLOW-34'] }, async ({ page, appUrl }) => {
  const last = FULL.section1.questions.length;
  await seedRecords(page, {
    exited: sittingRecord({ id: 'exited', index: last - 1, review: true, exit: true, at: EPOCH - 2000 }),
    reloaded: sittingRecord({ id: 'reloaded', index: last - 1, review: true, at: EPOCH - 1000 }),
  });
  await openHome(page, appUrl);
  await checkRequirement('UI-FLOW-34', async () => {
    await expect(page.locator('[data-attempt]')).toHaveCount(2);
    await expect(page.locator('[data-attempt]').first()).toHaveAttribute('data-attempt', 'reloaded');
    await resumeFromHome(page, 'exited');
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(`Question ${last} of ${last}`);
    await page.reload();
    await resumeFromHome(page, 'reloaded');
    await expect(page.locator('.ExamFrame')).toBeVisible();
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveCount(0);
    expect((await storedAttempts(page)).reloaded.phase).toEqual({ kind: 'review', section: 'I' });
  });
});

test('export, delete and import bring back a finished attempt and its results', async ({ page, appUrl, shot }) => {
  const original = finishedRecord({ id: 'kept', pack: MINI, decisions: [1, 0] });
  expect(Object.keys(original.attempt!.decisions)).toHaveLength(2);
  await seedRecords(page, { kept: original });
  const requested: string[] = [];
  page.on('request', request => requested.push(request.url()));
  await openHome(page, appUrl);
  const row = attemptRow(page, 'kept');

  await row.getByRole('button', { name: text.exportAttempt }).click();
  const exportDialog = page.getByRole('dialog', { name: text.exportTitle });
  await expect(exportDialog).toContainText(text.exportPrivacy);
  await expect(exportDialog).toContainText(text.exportWhere);
  await shot('export-warning', 'viewport');
  const download = page.waitForEvent('download');
  await exportDialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
  const file = await download;
  const buffer = readFileSync(await file.path());
  expect(JSON.parse(buffer.toString())).toMatchObject({ format: 'apcy-attempt', snapshot: original, results: { decisions: original.attempt!.decisions } });
  await expect(row.getByRole('button', { name: text.exportAttempt })).toBeFocused();

  // Delete needs a fresh acknowledgment; Escape cancels and changes nothing.
  await row.getByRole('button', { name: text.deleteAttempt }).click();
  let deleteDialog = page.getByRole('dialog', { name: text.deleteTitle });
  await expect(deleteDialog).toContainText(`${MINI.title}, Robin, attempt ID kept.`);
  await expect(deleteDialog.getByRole('button', { name: text.deleteConfirm })).toHaveAttribute('aria-disabled', 'true');
  // The dialog's key and focus handling start in an effect, after the next frame: it has run once focus is inside.
  await expect.poll(() => deleteDialog.evaluate(element => element.contains(document.activeElement))).toBe(true);
  await page.keyboard.press('Escape');
  await expect(deleteDialog).toHaveCount(0);
  await expect(row.getByRole('button', { name: text.deleteAttempt })).toBeFocused();
  expect(Object.keys(await storedAttempts(page))).toEqual(['kept']);
  await row.getByRole('button', { name: text.deleteAttempt }).click();
  deleteDialog = page.getByRole('dialog', { name: text.deleteTitle });
  await deleteDialog.getByRole('checkbox', { name: text.deleteAcknowledge }).check();
  await shot('delete-confirmation', 'viewport');
  await deleteDialog.getByRole('button', { name: text.deleteConfirm }).click();
  await expect(row).toHaveCount(0);
  await expect(page.locator('.Notice--action')).toHaveText(text.deleted);
  await expect(card(page, 'fx-mini').locator('.ExamCard__status')).toHaveText(text.examNotStarted);
  expect(await storedAttempts(page)).toEqual({});

  await page.locator('.Home__file').setInputFiles({ name: file.suggestedFilename(), mimeType: 'application/json', buffer });
  await expect(page.locator('.Notice--action')).toHaveText(text.importDone);
  await expect(row.getByRole('button', { name: text.results })).toBeFocused();
  expect((await storedAttempts(page)).kept).toEqual(original);

  // Results loads the answers only now, rebuilds from the restored judgments, and releases them on leaving.
  expect(requested.filter(url => url.includes('.answers.js'))).toEqual([]);
  await row.getByRole('button', { name: text.results }).click();
  await expect(page.getByRole('heading', { level: 1, name: text.resultsTitle })).toBeFocused();
  await expect(page.locator('[data-figure="frq-scored"]').first()).toHaveText(/^2\/\d+ criteria scored$/);
  expect(requested.filter(url => url.includes('.answers.js'))).toHaveLength(1);
  await button(page, text.resultsHome).click();
  await expect(row.getByRole('button', { name: text.results })).toBeFocused();
  expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA: object }).APCY_DATA).filter(key => key.endsWith('/answers')))).toEqual([]);
  expect((await storedAttempts(page)).kept).toEqual(original);

  // The same file again is not newer: refused with a reason, history untouched.
  await page.locator('.Home__file').setInputFiles({ name: file.suggestedFilename(), mimeType: 'application/json', buffer });
  await expect(page.locator('.Notice--action')).toHaveText(text.attemptRevision);
  await page.locator('.Home__file').setInputFiles({ name: 'other.json', mimeType: 'application/json', buffer: Buffer.from('{"format":"other"}') });
  await expect(page.locator('.Notice--action')).toHaveText(text.attemptInvalid);
  expect((await storedAttempts(page)).kept).toEqual(original);
});

test('with storage blocked, home and setup say so and a sitting runs in memory', async ({ page, appUrl, shot }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', { configurable: true, get() { throw new DOMException('Blocked for the test', 'SecurityError'); } });
  });
  await openHome(page, appUrl);
  await expect(page.locator('.Notice--storage')).toHaveText(text.storageUnavailable);
  await shot('storage-notice');
  await chooseExam(page, 'fx-mini');
  await expect(page.locator('.Notice--storage')).toHaveText(text.storageUnavailable);
  await shot('storage-notice-setup', 'viewport');
  await shot('setup-storage-unavailable', page.locator('.Setup__notices'));
  await setup(page).name.fill('Memo');
  await setup(page).begin.click();
  await button(page, text.introStart).click();
  await expect(page.locator('.ExamFrame__name')).toHaveText('Memo');
  await button(page, text.next).click();
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toHaveText(`Question 2 of ${MINI.section1.questions.length}`);
});

test('a superseded window shows the read-only notice and Continue here takes the attempt back', async ({ page, appUrl, shot }) => {
  await seedRecords(page, { 'e2e-frame': sittingRecord({ index: 2, exit: true }) });
  await openHome(page, appUrl);
  await resumeFromHome(page);
  const position = (target: Page) => target.locator('.ExamFrame__foot .Pill--question');
  await expect(position(page)).toHaveText(`Question 3 of ${FULL.section1.questions.length}`);

  const other = await page.context().newPage();
  await openHome(other, appUrl);
  await resumeFromHome(other);
  await expect(position(other)).toHaveText(`Question 3 of ${FULL.section1.questions.length}`);
  await button(other, text.next).click();
  await expect(position(other)).toHaveText(`Question 4 of ${FULL.section1.questions.length}`);

  const notice = page.locator('.ReadOnlyNotice');
  await expect(notice).toContainText(text.readOnlyNotice);
  // Superseded, the window moves focus to the one control that still does something.
  await expect(notice.getByRole('button', { name: text.continueHere })).toBeFocused();
  await shot('read-only-notice', 'viewport');
  await button(page, text.next).click();
  await expect(position(page), 'a read-only window changes nothing').toHaveText(`Question 3 of ${FULL.section1.questions.length}`);
  await notice.getByRole('button', { name: text.continueHere }).focus();
  await page.keyboard.press('Enter');
  await expect(notice).toHaveCount(0);
  // Taken back, focus lands on the sitting again, never on the page body.
  await expect.poll(() => page.evaluate(() => {
    const active = document.activeElement;
    return !!active && active !== document.body && !!active.closest('.ExamFrame');
  })).toBe(true);
  await expect(position(page), 'the newest record is restored').toHaveText(`Question 4 of ${FULL.section1.questions.length}`);
  await button(page, text.next).click();
  await expect(position(page)).toHaveText(`Question 5 of ${FULL.section1.questions.length}`);
  await expect(other.locator('.ReadOnlyNotice')).toContainText(text.readOnlyNotice);
  expect((await storedAttempts(page))['e2e-frame'].phase).toEqual({ kind: 'question', section: 'I', index: 4 });
  await other.close();
});

test('unreadable, changed and unmatched records are listed with their status and cannot be opened', async ({ page, appUrl, shot }) => {
  const changed = sittingRecord({ id: 'changed', exit: true });
  changed.attempt!.examHash = 'f'.repeat(64);
  await seedRecords(page, {
    broken: '{not json',
    changed,
    stranger: sittingRecord({ id: 'stranger', pack: { ...FULL, exam: 'exam-9' }, exit: true }),
  });
  await openHome(page, appUrl);
  const problems = page.locator('.Attempt--problem');
  await expect(problems).toHaveCount(3);
  await expect(attemptRow(page, 'broken').locator('.Attempt__status')).toHaveText(text.recordUnreadable);
  await expect(attemptRow(page, 'changed').locator('.Attempt__status')).toHaveText(`This attempt was made with a different version of ${FULL.title}.`);
  await expect(attemptRow(page, 'stranger').locator('.Attempt__status')).toHaveText(text.recordUnknownExam);
  await expect(problems.getByRole('button', { name: text.resume })).toHaveCount(0);
  await expect(problems.getByRole('button', { name: text.results })).toHaveCount(0);
  await expect(card(page, 'fx-full').locator('.ExamCard__status')).toHaveText(text.examNotStarted);
  // A record that can still be read keeps a recovery export with its own exam id and hash; an unreadable one cannot.
  await expect(attemptRow(page, 'broken').getByRole('button', { name: /^Export\b/ })).toHaveCount(0);
  for (const [id, examId, examHash] of [['changed', FULL.exam, 'f'.repeat(64)], ['stranger', 'exam-9', undefined]] as const) {
    const exportButton = attemptRow(page, id).getByRole('button', { name: /^Export\b/ });
    await expect(exportButton).toHaveAccessibleName(t('recordAction', { action: text.exportAttempt, form: id === 'changed' ? FULL.title : text.recordUnknownForm, id }));
    await exportButton.click();
    const dialog = page.getByRole('dialog', { name: text.exportTitle });
    await expect(dialog).toContainText(`attempt ID ${id}.`);
    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
    const file = JSON.parse(readFileSync(await (await download).path()).toString());
    expect(file).toMatchObject({ format: 'apcy-attempt', examId, snapshot: { attempt: { id, studentName: 'Robin' } } });
    if (examHash) expect(file.examHash).toBe(examHash);
    await expect(exportButton).toBeFocused();
  }
  await shot('home-problem-records');
  await attemptRow(page, 'broken').getByRole('button', { name: text.deleteAttempt }).click();
  const dialog = page.getByRole('dialog', { name: text.deleteTitle });
  await dialog.getByRole('checkbox').check();
  await dialog.getByRole('button', { name: text.deleteConfirm }).click();
  await expect(attemptRow(page, 'broken')).toHaveCount(0);
  await expect(page.locator('.Notice--action')).toHaveText(text.deleted);
  expect(Object.keys(await storedAttempts(page)).sort()).toEqual(['changed', 'stranger']);
});

test('Setup keeps the timing ring on arrow navigation and clears it on pointer selection', { tag: ['@DEC-10', '@UI-FOCUS-01'] }, async ({ page, appUrl, shot }) => {
  await openHome(page, appUrl);
  await chooseExam(page, 'fx-full');
  const s = setup(page);
  await expect(s.name).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(s.standard).toBeFocused();
  for (const next of [s.extended, s.untimed]) {
    await page.keyboard.press('ArrowDown');
    await expect(next).toBeFocused();
    await expect(next).toBeChecked();
    await expectStyle(next, 'outline-color', 'UI-FOCUS-01');
    await checkRequirement('DEC-10', () => expect(next).toHaveCSS('outline-width', '3px'));
  }
  await shot('setup-timing-arrow', page.locator('.Setup__timing'));
  await page.getByText(text.timingStandard, { exact: true }).click();
  await expect(s.standard).toBeChecked();
  await checkRequirement('DEC-10', () => expect(s.standard).toHaveCSS('outline-style', 'none'));
});

test('home and setup work from the keyboard and focus returns where the student was', async ({ page, appUrl, browserName }) => {
  await page.clock.setFixedTime(EPOCH);
  await openHome(page, appUrl);
  const focused = () => page.evaluate(() => document.activeElement?.textContent?.trim() ?? '');
  // The Trainer's button (#531) is in the header. The development build's fixture plan forms (#435) add programs, so
  // the program choice comes next, and this program's plan cards follow its legacy cards.
  await page.keyboard.press('Tab');
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(page.getByRole('radio', { name: text.programLegacy })).toBeFocused();
  await page.keyboard.press('Tab');
  expect(await focused()).toBe(text.choose);
  await expect(card(page, 'fx-mini').getByRole('button', { name: text.choose })).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(card(page, 'fx-full').getByRole('button', { name: text.choose })).toBeFocused();
  for (const plan of await page.locator('.ExamCard--plan').all()) {
    await page.keyboard.press('Tab');
    await expect(plan.getByRole('button', { name: text.choose })).toBeFocused();
  }
  await page.keyboard.press('Tab');
  await expect(button(page, text.importAttempt)).toBeFocused();

  await card(page, 'fx-full').getByRole('button', { name: text.choose }).focus();
  await page.keyboard.press('Enter');
  const s = setup(page);
  await expect(s.name).toBeFocused();
  await page.keyboard.type('Keys');
  await page.keyboard.press('Tab');
  await expect(s.standard).toBeFocused();
  await page.keyboard.press('ArrowDown');
  await expect(s.extended).toBeChecked();
  await page.keyboard.press('Tab');
  await expect(s.practice).toBeFocused();
  await page.keyboard.press('Space');
  await expect(s.practice).not.toBeChecked();
  if (browserName === 'chromium') {
    await page.emulateMedia({ forcedColors: 'active' });
    const contrastWith = (selector: string, pseudo: string) => page.locator(selector).evaluate((control, pseudo) => [
      getComputedStyle(control).backgroundColor, getComputedStyle(control, pseudo).backgroundColor
    ] as const, pseudo);
    await expect.poll(async () => contrast(...await contrastWith('.Setup__radio:checked', '::before'))).toBeGreaterThanOrEqual(3);
    await expect.poll(async () => contrast(...await contrastWith('.Setup__switch', '::after'))).toBeGreaterThanOrEqual(3);
  }
  await page.keyboard.press('Tab');
  await expect(s.back).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(s.begin).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await page.keyboard.press('Enter');
  await expect(card(page, 'fx-full').getByRole('button', { name: text.choose })).toBeFocused();
  expect(await storedAttempts(page)).toEqual({});
});

test('cards are named by form, titles are drawn as text and no screen carries a mark', { tag: ['@UI-DEV-03', '@R11'] }, async ({ page, appUrl }) => {
  // A catalogue of five released forms and one hostile fixture title, served in place of the built one.
  const [mini] = readDistCatalogue();
  const hostile = '<img src=x onerror="document.title=1">';
  const exams = [...[1, 2, 3, 4, 5].map(number => ({ ...mini, id: `exam-${number}`, title: 'A package title', order: number })), { ...mini, id: 'fx-hostile', title: hostile, order: 6 }];
  const body = `(function(r){r["catalog"]=JSON.parse(${JSON.stringify(JSON.stringify({ schema_version: 1, exams }))});})(self.APCY_DATA=self.APCY_DATA||{});`;
  await page.route('**/exams/catalog.js', route => route.fulfill({ status: 200, contentType: 'text/javascript', body }));
  await openHome(page, appUrl);
  await expect(page.locator('.ExamCard__title')).toHaveText(['Practice Exam 1', 'Practice Exam 2', 'Practice Exam 3', 'Practice Exam 4', 'Practice Exam 5', hostile]);
  await expect(page.locator('.ExamCard img')).toHaveCount(0);
  await expect(page).toHaveTitle(text.windowTitle);
  const screens = [await page.locator('body').innerText()];
  await page.unroute('**/exams/catalog.js');

  await page.clock.setFixedTime(EPOCH);
  await openHome(page, appUrl);
  screens.push(await page.locator('body').innerText());
  await chooseExam(page, 'fx-full');
  screens.push(await page.locator('body').innerText());
  await setup(page).name.fill('Robin');
  await setup(page).begin.click();
  screens.push(await page.locator('body').innerText());
  await button(page, text.introStart).click();
  await expect(page.locator('.ExamFrame')).toBeVisible();
  screens.push(await page.locator('body').innerText());
  await checkRequirement('R11', () => {
    for (const screen of screens) expect(screen).not.toMatch(ENTRY_STEPS);
  });
  await checkRequirement('UI-DEV-03', async () => {
    for (const screen of screens) expect(screen, 'no owner mark on any screen (R14)').not.toMatch(MARKS);
    await expect(page.locator('input:not([type=file])')).toHaveCount(0);
  });
  await expectNoHorizontalOverflow(page);
});

test('repeated controls name their exam or attempt, and the outcome region is always present', { tag: ['@R11'] }, async ({ page, appUrl }) => {
  await seedRecords(page, {
    first: sittingRecord({ id: 'first', exit: true }),
    second: sittingRecord({ id: 'second', index: 3, exit: true }),
    done: finishedRecord({ id: 'done' }),
  });
  await openHome(page, appUrl);
  const live = page.locator('.Home__live');
  await test.step('the outcome region is in the accessibility tree before any action', async () => {
    await expect(live).toHaveCount(1);
    await expect(live).toHaveAttribute('role', 'status');
    await expect(live).toBeEmpty();
    expect(await css(live, 'display')).not.toBe('none');
  });
  await test.step('every button on home has its own name, and each starts with its visible label', async () => {
    const buttons = page.locator('.Home button');
    const names = await buttons.evaluateAll(elements => elements.map(element => [element.getAttribute('aria-label') ?? element.textContent!.trim(), element.textContent!.trim()]));
    expect(new Set(names.map(([name]) => name)).size, names.map(([name]) => name).join('\n')).toBe(names.length);
    for (const [name, label] of names) expect(name.startsWith(label), `${name} starts with ${label}`).toBe(true);
    await expect(card(page, 'fx-full').getByRole('button', { name: /^Choose\b/ })).toHaveAccessibleName(t('examAction', { action: text.choose, exam: FULL.title }));
    await expect(attemptRow(page, 'second').getByRole('button', { name: /^Resume\b/ }))
      .toHaveAccessibleName(t('attemptAction', { action: text.resume, form: FULL.title, name: 'Robin', id: 'second' }));
    await expect(attemptRow(page, 'done').getByRole('button', { name: /^Results\b/ }))
      .toHaveAccessibleName(t('attemptAction', { action: text.results, form: FULL.title, name: 'Robin', id: 'done' }));
  });
  await test.step('an outcome is written into the same region, which stays mounted after it clears', async () => {
    const handle = await live.elementHandle();
    await attemptRow(page, 'first').getByRole('button', { name: /^Delete\b/ }).click();
    const dialog = page.getByRole('dialog', { name: text.deleteTitle });
    await dialog.getByRole('checkbox').check();
    await dialog.getByRole('button', { name: text.deleteConfirm }).click();
    await expect(live).toHaveText(text.deleted);
    expect(await live.evaluate((element, original) => element === original, handle), 'the same element').toBe(true);
    await attemptRow(page, 'second').getByRole('button', { name: /^Resume\b/ }).click();
    await expect(page.locator('.ExamFrame')).toBeVisible();
  });
});
