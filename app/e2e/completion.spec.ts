import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { advanceExamClock, checkRequirement, expectNoHorizontalOverflow, expectPixel, expectStyle, measure, type Box } from './harness.ts';
import { EPOCH, questionPackage, sectionTwoRecord, seedSitting, storeRecord, storedRecord } from './support/sitting.ts';
import { LAYOUT_VIEWPORTS, REQUIRED_VIEWPORTS } from './viewports.ts';
import { TOKENS } from '../src/styles/tokens.ts';
import { text } from '../src/text/catalogue.ts';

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
  help: page.locator('.Completion__strip').getByRole('button', { name: text.help, exact: true }),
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

/** A finished attempt: a Section II record whose deadline passed before the page loads, so restore ends it. */
async function openFinished(page: Page, appUrl: string, viewport: Viewport, before?: () => Promise<void>) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sectionTwoRecord({ id: ID, at: EPOCH - II_MS - 60_000 }));
  await before?.();
  await page.goto(appUrl);
  const s = screen(page);
  await expect(s.root).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return s;
}

/** Makes every write of an attempt record throw QuotaExceededError until `window.__apcyRefuse` is set false. */
async function refuseAttemptWrites(page: Page) {
  await page.addInitScript(() => {
    const original = Storage.prototype.setItem;
    (window as unknown as { __apcyRefuse: boolean }).__apcyRefuse = true;
    Storage.prototype.setItem = function setItem(this: Storage, key: string, value: string) {
      if ((window as unknown as { __apcyRefuse: boolean }).__apcyRefuse && String(key).startsWith('apcy:v1:attempt:'))
        throw new DOMException('The quota has been exceeded.', 'QuotaExceededError');
      return original.call(this, key, value);
    };
  });
}
const allowWrites = (page: Page) => page.evaluate(() => { (window as unknown as { __apcyRefuse: boolean }).__apcyRefuse = false; });

test('the completion screen appears with no click when Section II time runs out under a fake clock', { tag: ['@UI-FLOW-19', '@UI-END-01', '@DEC-30'] }, async ({ page, appUrl, shot }) => {
  await page.setViewportSize(REQUIRED_VIEWPORTS[0]);
  await page.clock.install({ time: EPOCH });
  await storeRecord(page, sectionTwoRecord({ id: ID, at: EPOCH }));
  await page.goto(appUrl);
  // Section II's own screens are B3.4's; until then the running section shows the pending screen.
  await expect(page.getByText(text.screenPending)).toBeVisible();
  expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
  // Stop the fake clock five seconds in, so the real time the load took cannot reach the deadline, then jump to one
  // second before it: still Section II.
  await page.clock.pauseAt(EPOCH + 5_000);
  await advanceExamClock(page, II_MS - 6_000);
  await expect(page.getByText(text.screenPending)).toBeVisible();
  await expect(page.locator('.Completion')).toHaveCount(0);
  await checkRequirement('UI-FLOW-19', async () => {
    await advanceExamClock(page, 2_000);
    await expect(screen(page).root).toBeVisible();
    // Preact runs effects (the heading focus) on timers the fake clock holds while paused: let it run again.
    await page.clock.resume();
    await expect(screen(page).heading).toBeFocused();
    expect((await storedRecord(page, ID))?.phase, 'the finished attempt was written').toEqual({ kind: 'finished' });
    expect((await storedRecord(page, ID))?.attempt?.sections.II.endedBy).toBe('timeUp');
  });
  await checkRequirement('DEC-30', () => expect(screen(page).status).toHaveText(text.saveSaved));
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
    await expect(s.status).toHaveText(text.saveSaved);
    await checkRequirement(via === 'pill' ? 'UI-END-04' : 'DEC-31', async () => {
      await (via === 'pill' ? s.pill : s.home).click();
      await expect(s.root).toHaveCount(0);
      await expect(page.getByRole('heading', { level: 1, name: text.heading })).toBeVisible();
      const attempt = page.locator(`[data-attempt="${ID}"]`);
      await expect(attempt).toContainText('Robin · Completed');
      await expect(page.getByRole('button', { name: 'Results for Robin' })).toBeFocused();
      expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
      await expect(page.getByRole('alert')).toHaveCount(0);
    });
    if (via === 'pill') await shot('home-after-completion', 'viewport');
    // A later visit lists the attempt as completed too, and never reopens the completion screen.
    await page.reload();
    await expect(page.locator(`[data-attempt="${ID}"]`)).toContainText('Robin · Completed');
    await expect(page.locator('.Completion')).toHaveCount(0);
  });
}

test('a refused write is reported, never called saved, survives the way home and clears on a successful retry', { tag: ['@DEC-30', '@DEC-31'] }, async ({ page, appUrl, shot }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0], () => refuseAttemptWrites(page));
  const body = page.locator('body');
  await checkRequirement('DEC-30', async () => {
    await expect(page.getByRole('alert')).toContainText(text.saveFailed);
    await expect(s.retry).toBeVisible();
    await expect(body).not.toContainText(text.saveSaved);
    expect((await storedRecord(page, ID))?.phase, 'storage still holds the unfinished record').toEqual({ kind: 'question', section: 'II', index: 0 });
    // ADR 0002 section 13: nothing names an export result or a file.
    expect(await body.innerText()).not.toMatch(/export|download|\.json/i);
    await s.retry.click();
    await expect(page.getByRole('alert')).toContainText(text.saveFailed);
    await expect(body).not.toContainText(text.saveSaved);
  });
  await shot('save-failed-1920x1080', 'viewport');
  await checkRequirement('DEC-31', async () => {
    await s.pill.click();
    await expect(page.getByRole('alert')).toContainText(text.homeSaveWarning);
    await expect(page.locator(`[data-attempt="${ID}"]`)).toContainText('Robin · Completed');
    await expect(page.getByRole('button', { name: 'Results for Robin' })).toBeFocused();
  });
  await shot('home-save-warning-1920x1080', 'viewport');
  await allowWrites(page);
  await checkRequirement('DEC-30', async () => {
    await page.getByRole('button', { name: text.saveRetry, exact: true }).click();
    await expect(page.getByRole('alert')).toHaveCount(0);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
  });
});

test('a retry on the completion screen reports saved once storage accepts the write', { tag: ['@DEC-30'] }, async ({ page, appUrl }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0], () => refuseAttemptWrites(page));
  await expect(page.getByRole('alert')).toContainText(text.saveFailed);
  await allowWrites(page);
  await checkRequirement('DEC-30', async () => {
    await s.retry.click();
    await expect(s.status).toHaveText(text.saveSaved);
    await expect(page.getByRole('alert')).toHaveCount(0);
    expect((await storedRecord(page, ID))?.phase).toEqual({ kind: 'finished' });
  });
});

test('Section II that expired while the app was closed opens on the completion screen', { tag: ['@DEC-29'] }, async ({ page, appUrl }) => {
  const s = await openFinished(page, appUrl, REQUIRED_VIEWPORTS[0]);
  await checkRequirement('DEC-29', async () => {
    await expect(s.heading).toBeFocused();
    expect((await storedRecord(page, ID))?.attempt?.sections.II.endedBy).toBe('timeUp');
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
    await s.pill.scrollIntoViewIfNeeded();
    await expect(s.pill).toBeInViewport();
    await shot(`completion-${name(viewport)}`, 'viewport');
  });
}
