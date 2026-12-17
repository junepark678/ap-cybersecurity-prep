import { readFileSync } from 'node:fs';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { advanceExamClock, checkRequirement, expectNoHorizontalOverflow, expectPixel, expectStyle, measure, type Box } from './harness.ts';
import { EPOCH, attemptRow, finishedRecord, questionPackage, recordKey, resumeFromHome, seedRecords, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { TIME_UP_MS } from '../src/screens/frame/timer-model.ts';
import { LAYOUT_VIEWPORTS, REQUIRED_VIEWPORTS } from './viewports.ts';
import { TOKENS } from '../src/styles/tokens.ts';
import { text } from '../src/text/catalogue.ts';
import { serializeAttempt } from '../src/storage/files.ts';
import type { AttemptSnapshot } from '../src/engine';

/**
 * The completion screen S10 of #94 in the built app, over HTTP in both browsers. Section II ends on the clock with no
 * click (UI-FLOW-19, a fake clock), the screen's colour, card and pill are asserted against UI-END-01 to UI-END-04,
 * and its save line is checked against what storage actually did (DEC-30). Return to Homepage and Home open home
 * with the attempt listed as completed and its Results control focused (DEC-31; practice-and-results "Results").
 */
test.use({ deviceScaleFactor: 1 });

const ID = 'e2e-finish';
const II_MS = questionPackage().section2.minutes * 60_000;
type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;
const token = (tokenName: string) => TOKENS.find(entry => entry.name === tokenName)!.value;
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const css = (locator: Locator, property: string) => locator.evaluate((element, prop) => getComputedStyle(element).getPropertyValue(prop), property);
const centreX = (box: Box) => box.x + box.width / 2;

const screen = (page: Page) => ({
  root: page.locator('.Completion'),
  strip: page.locator('.Completion__strip'),
  stage: page.locator('.Completion__stage'),
  help: page.locator('.Completion__strip').getByRole('button', { name: text.helpTitle, exact: true }),
  home: page.locator('.Completion__strip').getByRole('button', { name: text.home, exact: true }),
  heading: page.getByRole('heading', { level: 1, name: text.completionHeading }),
  status: page.locator('.Completion__status'),
  card: page.locator('.Completion__card'),
  illustration: page.locator('.Completion__card .Artwork--completion-illustration'),
  guidance: page.locator('.Completion__guidance'),
  groups: page.locator('.Completion__group'),
  pill: page.getByRole('button', { name: text.returnHome, exact: true }),
  retry: page.getByRole('button', { name: text.saveRetry, exact: true }),
});

const results = (page: Page) => attemptRow(page, ID).getByRole('button', { name: /^Results,/ });
const revision = (page: Page) => page.evaluate(key => JSON.parse(localStorage.getItem(key)!).revision, recordKey(ID));

/** Resume an expired sitting from Home (DEC-29). A different attempt with the same name sorts first. */
async function openFinished(page: Page, appUrl: string, viewport: Viewport, before?: () => Promise<void>) {
  await page.setViewportSize(viewport);
  await seedRecords(page, {
    [ID]: sittingRecord({ id: ID, section: 'II', at: EPOCH - II_MS - 60_000 }),
    another: finishedRecord({ id: 'another', at: EPOCH - 120_000 }),
  });
  await page.goto(appUrl);
  await expect(attemptRow(page, ID)).toContainText(text.attemptTimeUp);
  await before?.();
  await resumeFromHome(page, ID);
  const s = screen(page);
  await expect(s.root).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return s;
}

/** Refuse this attempt's writes after seeding. The probe and any other window still work. */
async function refuseAttemptWrites(page: Page, ids = [ID]) {
  await page.evaluate(keys => {
    const original = Storage.prototype.setItem;
    Storage.prototype.setItem = function (k, value) {
      if (keys.includes(k)) throw new DOMException('Full', 'QuotaExceededError');
      original.call(this, k, value);
    };
    window.addEventListener('allow-writes', () => { Storage.prototype.setItem = original; }, { once: true });
  }, ids.map(recordKey));
}
const allowWrites = (page: Page) => page.evaluate(() => window.dispatchEvent(new Event('allow-writes')));

test('the completion screen appears with no click when Section II time runs out under a fake clock', { tag: ['@UI-FLOW-19', '@UI-END-01', '@DEC-30'] }, async ({ page, appUrl, shot }) => {
  await page.setViewportSize(REQUIRED_VIEWPORTS[0]);
  await seedSitting(page, sittingRecord({ id: ID, section: 'II' }), EPOCH, 'installed');
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.Workspace')).toBeVisible();
  await page.locator('#part-A-box').click();
  await page.keyboard.type('Final response');
  expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
  // Stop the fake clock five seconds in, so the real time the load took cannot reach the deadline, then jump to one
  // second before it: still Section II.
  await page.clock.pauseAt(EPOCH + 5_000);
  await advanceExamClock(page, II_MS - 6_000);
  await expect(page.locator('.Workspace')).toBeVisible();
  await expect(page.locator('.Completion')).toHaveCount(0);
  await checkRequirement('UI-FLOW-19', async () => {
    await advanceExamClock(page, 1_000);
    await expect(page.locator('.TimeUp')).toBeVisible();
    await page.clock.runFor(TIME_UP_MS.II + 100);
    await expect(screen(page).root).toBeVisible();
    await expect(screen(page).heading).toBeFocused();
    expect((await storedRecord(page, ID))?.phase, 'the finished attempt was written').toEqual({ kind: 'finished' });
    expect((await storedRecord(page, ID))?.attempt?.sections.II.endedBy).toBe('timeUp');
    expect((await storedRecord(page, ID))?.attempt?.responses.A.paragraphs[0].runs[0].text).toBe('Final response');
  });
  await checkRequirement('DEC-30', () => expect(screen(page).status).toHaveText(text.completionSaved));
  await shot('time-up-1920x1080', 'viewport');
});

for (const viewport of REQUIRED_VIEWPORTS) {
  test(`background, card and pill conform at ${name(viewport)}`, {
    tag: ['@UI-END-01', '@UI-END-02', '@UI-END-03', '@UI-END-04', '@UI-END-06', '@DEC-31'],
  }, async ({ page, appUrl, shot }) => {
    const s = await openFinished(page, appUrl, viewport);
    const [strip, stage, heading, status, card, illustration, guidance, pill, help, home] =
      await Promise.all([s.strip, s.stage, s.heading, s.status, s.card, s.illustration, s.guidance, s.pill, s.help, s.home].map(measure));

    // UI-END-02: the dark blue background, as a computed style and as rendered beside the heading.
    await expectStyle(s.root, 'background-color', 'UI-END-02');
    await expectStyle(s.stage, 'background-color', 'UI-END-02');
    await expectPixel(page, { x: Math.round(viewport.width / 2), y: Math.round(stage.y + 12) }, 'UI-END-02');
    await expectPixel(page, { x: Math.round(card.x - 16), y: Math.round(card.y + card.height / 2) }, 'UI-END-02');

    // UI-END-01: strip, centred heading and line above a white rounded card; illustration at the left of three groups.
    await checkRequirement('UI-END-01', async () => {
      expect([strip.x, strip.y, strip.width]).toEqual([0, 0, viewport.width]);
      expect(strip.height, 'a thin strip').toBeLessThanOrEqual(56);
      expect(await css(s.strip, 'background-color')).toBe(rgb(token('--colour-page')));
      expect([stage.x, stage.y, stage.width]).toEqual([0, strip.height, viewport.width]);
      expect(stage.y + stage.height, 'full-bleed to the bottom').toBeGreaterThanOrEqual(viewport.height - 0.5);
      for (const [label, box] of [['heading', heading], ['save line', status], ['card', card]] as const)
        expect(Math.abs(centreX(box) - viewport.width / 2), `${label} centred`).toBeLessThanOrEqual(1);
      expect(await css(s.heading, 'text-align')).toBe('center');
      expect(heading.y + heading.height, 'heading above the line').toBeLessThanOrEqual(status.y + 0.5);
      expect(status.y + status.height, 'line above the card').toBeLessThanOrEqual(card.y + 0.5);
      expect(await css(s.card, 'background-color')).toBe(rgb(token('--colour-page')));
      expect(Number.parseFloat(await css(s.card, 'border-top-left-radius')), 'rounded').toBeGreaterThanOrEqual(8);
      expect(illustration.x, 'illustration inside the card').toBeGreaterThanOrEqual(card.x);
      expect(illustration.x + illustration.width, 'illustration left of the guidance').toBeLessThanOrEqual(guidance.x);
      expect(guidance.x + guidance.width).toBeLessThanOrEqual(card.x + card.width + 0.5);
      await expect(page.locator('.Completion .Artwork--completion-motif')).toHaveCount(1);
      await expect(page.locator('.Completion img, .Completion image')).toHaveCount(0);
    });

    // UI-END-03: our heading, one status line and three guidance groups.
    await checkRequirement('UI-END-03', async () => {
      await expect(s.heading).toHaveText(text.completionHeading);
      await expect(s.status).toHaveCount(1);
      await expect(s.groups).toHaveCount(3);
      expect(await s.groups.count()).toBe(3);
      await expect(s.groups.nth(1)).toContainText(text.guideResultsTitle);
    });

    // UI-END-04: one yellow pill with a dark bold label, below the card and outside it, centred.
    await checkRequirement('UI-END-04', async () => {
      await expect(page.locator('.Completion .Pill--attention')).toHaveCount(1);
      expect(await css(s.pill, 'background-color')).toBe(rgb(token('--colour-attention')));
      expect(await css(s.pill, 'color')).toBe(rgb(token('--colour-ink')));
      expect(await css(s.pill, 'font-weight')).toBe('700');
      expect(Number.parseFloat(await css(s.pill, 'border-top-left-radius'))).toBeGreaterThanOrEqual(pill.height / 2);
      expect(pill.y, 'below the card').toBeGreaterThanOrEqual(card.y + card.height);
      expect(Math.abs(centreX(pill) - viewport.width / 2)).toBeLessThanOrEqual(1);
      expect(pill.y + pill.height, 'in the window').toBeLessThanOrEqual(viewport.height);
    });

    // DEC-31 (UI-END-06): Help at the left of the strip and Home at the right; no Results control on this screen.
    await checkRequirement('DEC-31', async () => {
      expect(help.x, 'Help at the left').toBeLessThan(viewport.width / 4);
      expect(home.x + home.width, 'Home at the right').toBeGreaterThan(viewport.width * 3 / 4);
      await expect(page.getByRole('button', { name: text.results })).toHaveCount(0);
    });
    await checkRequirement('UI-END-06', () => expect(page.locator('.Completion__strip button')).toHaveCount(2));
    await expectNoHorizontalOverflow(page);
    await shot(`completion-${name(viewport)}`, 'viewport');
  });
}

for (const via of ['pill', 'home'] as const) {
  test(`${via === 'pill' ? 'Return to Homepage' : 'the Home link'} saves, opens home and focuses Results on this attempt`, { tag: ['@UI-END-04', '@DEC-31'] }, async ({ page, appUrl, shot }) => {
    const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0]);
    await expect(s.status).toHaveText(text.completionSaved);
    const before = await revision(page);
    await checkRequirement(via === 'pill' ? 'UI-END-04' : 'DEC-31', async () => {
      await (via === 'pill' ? s.pill : s.home).click();
      await expect(s.root).toHaveCount(0);
      await expect(page.getByRole('heading', { level: 1, name: text.windowTitle })).toBeVisible();
      await expect(page.locator('[data-exam="fx-full"]')).toHaveAttribute('data-status', 'completed');
      await expect(attemptRow(page, ID).locator('.Attempt__status')).toHaveText(text.attemptFinished);
      await expect(page.getByRole('button', { name: /^Results,/ })).toHaveCount(2);
      await expect(results(page)).toBeFocused();
      expect(await revision(page)).toBeGreaterThan(before);
      expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
      await expect(page.getByRole('alert')).toHaveCount(0);
    });
    if (via === 'pill') await shot('home-after-completion', 'viewport');
    // A later visit lists the attempt as completed too, and never reopens the completion screen.
    await page.reload();
    await expect(results(page)).toBeVisible();
    await expect(attemptRow(page, ID).getByRole('button', { name: /^Resume,/ })).toHaveCount(0);
    await expect(page.locator('.Completion')).toHaveCount(0);
  });
}

test('a refused write is reported, never called saved, survives the way home and clears on a successful retry', { tag: ['@DEC-30', '@DEC-31'] }, async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0], () => refuseAttemptWrites(page));
  const body = page.locator('body');
  await checkRequirement('DEC-30', async () => {
    await expect(page.getByRole('alert')).toHaveText(text.completionFailed);
    await expect(s.heading).toHaveAccessibleDescription(text.completionFailed);
    await expect(s.retry).toBeVisible();
    await expect(body).not.toContainText(text.completionSaved);
    expect((await storedRecord(page, ID))?.phase, 'storage still holds the unfinished record').toEqual({ kind: 'question', section: 'II', index: 0 });
    // ADR 0002 section 13: nothing names an export result or a file.
    expect(await body.innerText()).not.toMatch(/exported|downloaded|\.json/i);
    await s.retry.press('Enter');
    await expect(s.retry).toBeFocused();
    await expect(page.getByRole('alert')).toHaveText(text.completionFailed);
    await expect(body).not.toContainText(text.completionSaved);
  });
  await shot('save-failed-1920x1080', 'viewport');
  await checkRequirement('DEC-31', async () => {
    await s.pill.click();
    await expect(page.getByRole('alert')).toContainText(text.homeSaveFailed);
    await expect(attemptRow(page, ID)).toContainText(text.attemptMemoryOnly);
    await expect(results(page)).toBeFocused();
  });
  await shot('home-save-warning-1920x1080', 'viewport');
  await allowWrites(page);
  await checkRequirement('DEC-30', async () => {
    await page.getByRole('button', { name: text.saveRetry, exact: true }).press('Enter');
    await expect(page.getByRole('alert')).toHaveCount(0);
    await expect(page.locator('.Home__live')).toHaveText(text.homeSaveRetried);
    await expect(results(page)).toBeFocused();
    await expect(attemptRow(page, ID)).not.toContainText(text.attemptMemoryOnly);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
  });
});

for (const change of ['resume', 'delete', 'replace']) {
  test(`Home retry preserves the unsaved response after another window chooses ${change}`, {
    tag: ['@DEC-30', '@DEC-31'],
  }, async ({ page, appUrl }) => {
    const other = 'other-finish';
    await seedRecords(page, {
      [ID]: sittingRecord({ id: ID, section: 'II' }),
      [other]: sittingRecord({ id: other, section: 'II', at: EPOCH - II_MS - 1000 }),
    });
    await page.goto(appUrl);
    await expect(attemptRow(page, ID)).toBeVisible();
    await refuseAttemptWrites(page, [other, ID]);
    await resumeFromHome(page, other);
    await screen(page).home.click();
    await resumeFromHome(page, ID);
    await page.locator('#part-A-box').click();
    await page.keyboard.type('Final unsaved response');
    await page.locator('.ExamFrame__foot .ExamFrame__zone--centre button').click();
    await page.getByRole('button', { name: text.goToReview }).click();
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await page.getByRole('dialog').getByRole('checkbox').check();
    await page.getByRole('button', { name: text.endSection }).click();
    await expect(screen(page).status).toContainText(text.completionFailed);
    await screen(page).pill.click();
    await expect(results(page)).toBeFocused();

    const second = await page.context().newPage();
    await second.goto(appUrl);
    if (change === 'resume') {
      await resumeFromHome(second, ID);
      await expect(second.locator('.Workspace')).toBeVisible();
    } else {
      await attemptRow(second, ID).getByRole('button', { name: /^Delete,/ }).click();
      await second.getByRole('checkbox').check();
      await second.getByRole('button', { name: text.deleteConfirm, exact: true }).click();
      await expect(attemptRow(second, ID)).toHaveCount(0);
      if (change === 'replace') {
        const replacement = finishedRecord({ id: ID, name: 'Morgan' }) as AttemptSnapshot;
        await second.locator('.Home__file').setInputFiles({
          name: 'new.json', mimeType: 'application/json', buffer: Buffer.from(serializeAttempt(replacement, 3)),
        });
        await expect(attemptRow(page, ID).locator('.Attempt__name')).toHaveText('Morgan');
      }
    }
    await expect(attemptRow(page, ID)).toContainText(text.attemptConflicts);
    const stored = () => page.evaluate(key => localStorage.getItem(key), recordKey(ID));
    const before = await stored();
    await allowWrites(page);
    await screen(page).retry.press('Enter');
    await checkRequirement('DEC-31', async () => {
      await expect(page.locator('.Home__title')).toBeFocused();
    });
    await checkRequirement('DEC-30', async () => {
      await expect(page.locator('.Home__live')).toHaveText(text.homeSaveConflicts);
      expect(await stored()).toBe(before);
      expect((await storedRecord(page, other))?.phase.kind).toBe('finished');
      await attemptRow(page, ID).getByRole('button', { name: /^Export unsaved copy 1, Robin/ }).click();
      const download = page.waitForEvent('download');
      await page.getByRole('dialog').getByRole('button', { name: text.exportAttempt, exact: true }).click();
      const file = JSON.parse(readFileSync(await (await download).path(), 'utf8'));
      expect(file.snapshot.attempt.responses.A.paragraphs[0].runs[0].text).toBe('Final unsaved response');
    });
  });
}

test('a retry on the completion screen reports saved once storage accepts the write', { tag: ['@DEC-30'] }, async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0], () => refuseAttemptWrites(page));
  await expect(page.getByRole('alert')).toHaveText(text.completionFailed);
  const live = await s.status.getByRole('status').elementHandle();
  await allowWrites(page);
  await checkRequirement('DEC-30', async () => {
    await s.retry.press('Enter');
    await expect(s.status).toHaveText(text.completionSaved);
    expect(await live!.evaluate(node => node.isConnected && node.textContent)).toBe(text.completionSaved);
    await expect(s.pill).toBeFocused();
    await expect(page.getByRole('alert')).toHaveCount(0);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
  });
  await shot('save-retried', 'viewport');
});

test('Help opens the guide and returns focus to the strip', { tag: ['@DEC-31', '@DEC-17'] }, async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[1]);
  await checkRequirement('DEC-31', async () => {
    await s.help.click();
    const guide = page.getByRole('dialog', { name: text.helpTitle });
    await expect(guide).toContainText(text.helpFinished);
    await expect(guide).not.toContainText(text.helpIntro);
    await expect(guide).toContainText(text.helpMovingBody);
    await expect(guide).toContainText(text.helpLicencesHeading);
    await expect(guide.getByRole('region')).toBeFocused();
    await shot('completion-help', 'viewport');
    await page.keyboard.press('Escape');
    await expect(s.help).toBeFocused();
    await s.help.press('Enter');
    await guide.getByRole('button', { name: text.close }).click();
    await expect(s.help).toBeFocused();
  });
});

test('recover the locked attempt from memory after an early finish and a refused save', {
  tag: ['@DEC-25', '@DEC-30', '@UI-FLOW-35'],
}, async ({ page, appUrl, shot }) => {
  await seedSitting(page, sittingRecord({ id: ID, section: 'II' }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await page.locator('#part-A-box').click();
  await page.keyboard.type('Keep this response');
  await page.locator('.ExamFrame__foot .ExamFrame__zone--centre button').click();
  await page.getByRole('button', { name: text.goToReview }).click();
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await page.getByRole('dialog').getByRole('checkbox').check();
  await refuseAttemptWrites(page);
  await page.getByRole('button', { name: text.endSection }).click();
  const s = screen(page);
  await expect(s.heading).toBeFocused();
  await expect(s.heading).toHaveAccessibleDescription(text.completionFailed);
  await checkRequirement('UI-FLOW-35', async () => {
    const exportButton = s.root.getByRole('button', { name: /^Export,/ });
    await exportButton.press('Enter');
    const dialog = page.getByRole('dialog', { name: text.exportTitle });
    await expect(dialog).toContainText(text.exportPrivacy);
    await expect(dialog).toContainText(text.exportWhere);
    await expect(dialog).toContainText(ID);
    await shot('recovery-export', 'viewport');
    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
    const file = JSON.parse(readFileSync(await (await download).path(), 'utf8'));
    expect(file.snapshot.phase).toEqual({ kind: 'finished' });
    expect(file.snapshot.attempt.id).toBe(ID);
    expect(file.snapshot.attempt.sections.II.endedBy).toBe('student');
    expect(file.snapshot.attempt.responses.A.paragraphs[0].runs[0].text).toBe('Keep this response');
    expect(file.revision).toBeNull();
    await expect(exportButton).toBeFocused();
    await expect(s.root).not.toContainText(/downloaded|exported|\.json/i);
    await expect(page.getByRole('alert')).toHaveText(text.completionFailed);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'review', section: 'II' });
  });
  await allowWrites(page);
  await s.home.click();
  await expect(results(page)).toBeFocused();
  expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
  await expect(page.getByRole('alert')).toHaveCount(0);
});

test('a second window can claim the finished attempt and release it back to completion', async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[1]);
  const other = await page.context().newPage();
  await other.goto(appUrl);
  await results(other).click();
  const claim = page.getByRole('button', { name: text.continueHere });
  await expect(claim).toBeFocused();
  await expect(s.root).toHaveAttribute('inert', '');
  await expect(s.status).toHaveText(text.completionSuperseded);
  await shot('completion-read-only', 'viewport');
  await other.close();
  await claim.press('Enter');
  await expect(s.heading).toBeFocused();
  await expect(s.status).toHaveText(text.completionSaved);
  await s.pill.press('Enter');
  await expect(results(page)).toBeFocused();
});

test('a memory-only sitting keeps retry and export available through completion', { tag: ['@DEC-30', '@DEC-31'] }, async ({ page, appUrl, shot }) => {
  await page.addInitScript(() => {
    Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('Blocked', 'SecurityError'); } });
  });
  await page.clock.setFixedTime(EPOCH);
  await page.goto(appUrl);
  await page.locator('[data-exam="fx-mini"]').getByRole('button', { name: /^Choose/ }).click();
  await page.getByLabel(text.setupName).fill('Memo');
  await page.getByRole('button', { name: text.setupBegin }).click();
  await page.getByRole('button', { name: text.introStart, exact: true }).click();
  const pack = questionPackage('fx-mini');
  await expect(page.locator('.ExamFrame')).toBeVisible();
  const firstEnd = EPOCH + pack.section1.minutes * 60_000;
  await page.clock.setFixedTime(firstEnd);
  await page.getByRole('button', { name: text.skipBreak }).click();
  await expect(page.locator('.Workspace')).toBeVisible();
  await page.clock.setFixedTime(firstEnd + pack.section2.minutes * 60_000);
  const s = screen(page);
  await checkRequirement('DEC-30', async () => {
    await expect(s.heading).toBeFocused();
    await expect(s.heading).toHaveAccessibleDescription(text.completionUnavailable);
    await s.retry.press('Enter');
    await expect(s.retry).toBeFocused();
    await expect(s.root.getByRole('button', { name: /^Export,/ })).toBeVisible();
    await expect(s.status).not.toContainText(text.completionSaved);
    await shot('storage-unavailable', 'viewport');
  });
  await checkRequirement('DEC-31', async () => {
    await s.home.click();
    await expect(page.locator('.Notice--storage')).toHaveText(text.storageUnavailable);
    await expect(page.getByRole('button', { name: /^Results, .*Memo/ })).toBeFocused();
    await expect(page.getByRole('button', { name: /^Export, .*Memo/ })).toBeVisible();
  });
});

test('Home checks ownership even before a storage event and keeps the displaced completion exportable', async ({ page, appUrl }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[1], () => refuseAttemptWrites(page));
  await expect(s.retry).toBeVisible();
  await allowWrites(page);
  const replacement = finishedRecord({ id: ID, name: 'Morgan' });
  await s.home.evaluate((button, { key, record }) => {
    localStorage.setItem(key, JSON.stringify(record));
    (button as HTMLButtonElement).click();
  }, { key: recordKey(ID), record: replacement });
  const notice = page.locator('.ReadOnlyNotice');
  await expect(notice.getByRole('button', { name: text.continueHere })).toBeFocused();
  await expect(notice.getByRole('button', { name: /^Export unsaved copy 1, Robin/ })).toBeVisible();
  await expect(s.root).toHaveAttribute('inert', '');
  expect(await storedRecord(page, ID)).toEqual(replacement);
});

test('Resume reconciles an expired Section II, then reload starts at Home with Results', { tag: ['@DEC-29'] }, async ({ page, appUrl }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0]);
  await checkRequirement('DEC-29', async () => {
    await expect(s.heading).toBeFocused();
    await expect(s.heading).toHaveAccessibleDescription(text.completionSaved);
    expect((await storedRecord(page, ID))?.attempt?.sections.II.endedBy).toBe('timeUp');
    await page.reload();
    await expect(results(page)).toBeVisible();
    await expect(s.root).toHaveCount(0);
  });
});

test('Tab reaches the pill, Home and Help, with the focus ring', { tag: ['@DEC-10'] }, async ({ page, appUrl }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0]);
  await expect(s.heading).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(s.pill).toBeFocused();
  await checkRequirement('DEC-10', async () => {
    expect(await s.pill.evaluate(element => element.matches(':focus-visible'))).toBe(true);
    expect(await css(s.pill, 'outline-style')).toBe('solid');
  });
  await page.keyboard.press('Shift+Tab');
  await expect(s.home).toBeFocused();
  await page.keyboard.press('Shift+Tab');
  await expect(s.help).toBeFocused();
});

for (const viewport of LAYOUT_VIEWPORTS) {
  test(`the completion screen fits ${name(viewport)} without sideways scrolling`, async ({ page, appUrl, shot }) => {
    const s = await openFinished(page, appUrl, viewport);
    await expectNoHorizontalOverflow(page);
    await expect(s.pill).toBeInViewport({ ratio: 1 });
    await expect(s.strip).toBeInViewport({ ratio: 1 });
    expect(await s.stage.evaluate(stage => stage.scrollTop)).toBe(0);
    await shot(`completion-${name(viewport)}`, 'viewport');
  });
}

test('the strip stays visible above a scrolling save warning at the window floor', async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, { width: 960, height: 540 }, () => refuseAttemptWrites(page));
  await expect(s.retry).toBeInViewport({ ratio: 1 });
  await expect(s.pill).toBeInViewport({ ratio: 1 });
  await shot('save-failed-960x540', 'viewport');
  await s.guidance.evaluate(node => { node.style.minHeight = '900px'; });
  await s.pill.scrollIntoViewIfNeeded();
  expect(await s.stage.evaluate(stage => stage.scrollTop)).toBeGreaterThan(0);
  await expect(s.strip).toBeInViewport({ ratio: 1 });
  await expect(s.pill).toBeInViewport({ ratio: 1 });
});
