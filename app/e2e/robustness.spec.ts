import type { Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test } from './fixtures.ts';
import {
  KEY, TOTAL, answer, answerRange, clockText, deadlineOf, endEarly, observe, onlyAttemptId, openHome, openResultsFromHome,
  pageNow, partsReview, reviewByMenu, saved, setUp, startSectionI, typeAtEnd, ui, useStandardKeys, watchPage,
} from './support/flow.ts';
import { readDistCatalogue } from './support/dist.ts';
import { distDir } from './support/paths.ts';
import { EPOCH, attemptRow, resumeFromHome } from './support/sitting.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The robustness cases ADR 0002 adds to 0001 section 9 (sections 4, 7 and 10), in both HTTP projects, through the
 * built app's own screens: a forced termination that skips every lifecycle event, a data script that fires `load`
 * without registering (the desktop host answers a missing asset with index.html), and a real attempt export.
 */
const VIEW = { width: 1366, height: 768 } as const;
test.use({ deviceScaleFactor: 1, viewport: VIEW, timezoneId: 'UTC', locale: 'en-US', acceptDownloads: true });

const ENTRY_HTML = () => readFileSync(join(distDir(), 'index.html'), 'utf8');
const entryOf = (id: string) => readDistCatalogue().find(entry => entry.id === id)!;
/** Answers a request for `path` the way the desktop host answers a missing asset: 200 with the entry document. */
async function answerWithEntry(page: Page, appUrl: string, path: string) {
  await page.route(new URL(path, appUrl).href, route => route.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: ENTRY_HTML() }));
}
/** Parsing index.html as a script throws a syntax error at its first `<`: the one error such a response may cause. */
const SYNTAX = /SyntaxError|Unexpected token|expected expression/i;

test.describe('forced termination (ADR 0002 section 4)', () => {
  test('a termination that skips every lifecycle event loses only the edit inside the coalescing window; the store opens and the clock reconciles', async ({ page, context, appUrl, browserName, shot }) => {
    test.setTimeout(90_000);
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await setUp(page, { name: 'Robin Crash' });
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    const deadline = await deadlineOf(page, id, 'I');
    // Questions 1 and 2, then Next: a position change flushes at once, so both answers are stored.
    await answerRange(page, 1, 2);
    await u.next.click();
    await expect.poll(async () => (await saved(page, id)).attempt!.questions[2].selected).toBe(KEY.get(2));
    expect((await saved(page, id)).phase).toEqual({ kind: 'question', section: 'I', index: 2 });
    // Stop time, so the coalesced write of the next edit cannot fire, and make every lifecycle event unseen by the app.
    const killedAt = await pageNow(page) + 1_000;
    await page.clock.pauseAt(killedAt);
    await answer(page, KEY.get(3)!, 'mouse');
    await page.evaluate(() => {
      const swallow = (event: Event) => event.stopImmediatePropagation();
      for (const type of ['pagehide', 'beforeunload', 'unload', 'visibilitychange', 'freeze', 'blur'])
        for (const target of [window, document]) target.addEventListener(type, swallow, { capture: true });
    });
    if (browserName === 'chromium') {
      // A real renderer crash: nothing in the page runs again.
      const crashed = page.waitForEvent('crash');
      const cdp = await context.newCDPSession(page);
      void cdp.send('Page.crash').catch(() => undefined);
      await crashed;
    }
    await page.close({ runBeforeUnload: false });

    const next = await context.newPage();
    const watch = watchPage(next, appUrl, shot);
    await useStandardKeys(next);
    await next.goto(appUrl);
    await next.clock.resume();
    const v = ui(next);
    await expect(v.home).toBeVisible();
    await expect(next.getByRole('heading', { name: text.problemsHeading })).toHaveCount(0);
    const stored = await saved(next, id);
    expect(stored.attempt!.questions[1].selected).toBe(KEY.get(1));
    expect(stored.attempt!.questions[2].selected).toBe(KEY.get(2));
    expect(stored.attempt!.questions[3].selected, 'the edit inside the 250 ms window was not written').toBeNull();
    expect(stored.phase).toEqual({ kind: 'question', section: 'I', index: 2 });
    expect(stored.attempt!.sections.I.timer).toEqual({ mode: 'deadline', deadline });
    // The fixture's `shot` belongs to the closed page; a locator target shoots this one.
    await watch.shot('forced-termination-home', next.locator('body'));
    await resumeFromHome(next, id);
    await expect(v.pane).toHaveAttribute('data-question', '3');
    await expect(next.locator('.Choice[aria-checked="true"]')).toHaveCount(0);
    const at = await pageNow(next) + 2_000;
    await next.clock.pauseAt(at);
    await observe(next, at);
    await expect(v.timer).toHaveText(clockText(Math.ceil((deadline - at) / 1000)));
    await next.clock.resume();
    await answer(next, KEY.get(3)!, 'chord');
    await expect.poll(async () => (await saved(next, id)).attempt!.questions[3].selected).toBe(KEY.get(3));
    // The next write carries the reconciled observation and leaves the deadline where it was.
    const after = await saved(next, id);
    expect(after.attempt!.lastObservedNow).toBeGreaterThanOrEqual(at);
    expect(after.attempt!.sections.I.timer).toEqual({ mode: 'deadline', deadline });
    watch.expectClean();
  });
});

test.describe('a data script that fires load without registering (ADR 0002 section 10, loader bullet)', () => {
  test('missing questions: Choose reports the absent key on the card, and the other exam still opens', async ({ page, appUrl, shot }) => {
    const errors: string[] = [];
    page.on('pageerror', error => errors.push(error.message));
    const entry = entryOf('fx-full');
    await answerWithEntry(page, appUrl, entry.questions);
    const u = await openHome(page, appUrl);
    await u.card('fx-full').getByRole('button', { name: /^Choose\b/ }).click();
    const error = u.card('fx-full').locator('.ExamCard__error');
    await expect(error).toHaveText(t('examLoadFailed', { detail: t('dataNotRegistered', { path: entry.questions, key: 'fx-full/questions' }) }));
    await expect(u.begin).toHaveCount(0);
    await shot('missing-questions', 'viewport');
    expect(errors.length, 'the entry document parsed as a script').toBeGreaterThan(0);
    for (const message of errors) expect(message).toMatch(SYNTAX);
    await u.card('fx-mini').getByRole('button', { name: /^Choose\b/ }).click();
    await expect(u.begin).toBeVisible();
  });

  test('missing answers: a finished attempt stays locked and Results says why; a later visit with the file opens them', async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    const errors: string[] = [];
    page.on('pageerror', error => errors.push(error.message));
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await setUp(page, { name: 'Robin Answers' });
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    await answerRange(page, 1, 2);
    await reviewByMenu(page);
    await endEarly(page, 'I');
    await u.skip.click();
    await typeAtEnd(page, 'A', 'Locked response.');
    await partsReview(page);
    await endEarly(page, 'II');
    await expect(u.completion).toBeVisible();
    await u.returnHome.click();
    await expect(u.home).toBeVisible();
    const before = await saved(page, id);
    const entry = entryOf('fx-full');
    await answerWithEntry(page, appUrl, entry.answers);
    await attemptRow(page, id).getByRole('button', { name: new RegExp(`^${text.results},`) }).click();
    await expect(page.locator('.Notice--action')).toContainText(t('resultsFailed', { detail: t('dataNotRegistered', { path: entry.answers, key: 'fx-full/answers' }) }));
    await expect(u.results).toHaveCount(0);
    await shot('missing-answers', 'viewport');
    expect(await saved(page, id), 'the locked work is kept as it was').toEqual(before);
    for (const message of errors) expect(message).toMatch(SYNTAX);
    await page.unroute(new URL(entry.answers, appUrl).href);
    await openResultsFromHome(page, id);
    await expect(u.figure('mcq-correct')).toHaveText(t('summaryCorrect', { correct: 2, total: TOTAL }));
  });

  test('missing catalogue: the page ends in the catalogue sentence and draws no exam', async ({ page, appUrl, shot }) => {
    const errors: string[] = [];
    page.on('pageerror', error => errors.push(error.message));
    await answerWithEntry(page, appUrl, 'exams/catalog.js');
    await page.goto(appUrl);
    await expect(page.getByRole('alert')).toHaveText(text.loadError);
    await expect(page.locator('.ExamCard')).toHaveCount(0);
    await shot('missing-catalogue', 'viewport');
    for (const message of errors) expect(message).toMatch(SYNTAX);
  });
});

test.describe('export (ADR 0002 section 3)', () => {
  test('a real export downloads the attempt from a marked own-origin blob; the page never navigates and the sitting and its clock carry on', async ({ page, appUrl, shot: fixtureShot }) => {
    test.setTimeout(90_000);
    const watch = watchPage(page, appUrl, fixtureShot);
    // Test side only: note each anchor the page activates, then let the click go on as normal.
    await page.addInitScript(() => {
      const clicks: { href: string; download: string }[] = [];
      (window as unknown as { __apcyLinks: typeof clicks }).__apcyLinks = clicks;
      const click = HTMLAnchorElement.prototype.click;
      HTMLAnchorElement.prototype.click = function (this: HTMLAnchorElement) { clicks.push({ href: this.href, download: this.download }); click.call(this); };
    });
    await useStandardKeys(page);
    await page.clock.install({ time: EPOCH });
    const u = await openHome(page, appUrl);
    await setUp(page, { name: 'Robin Export' });
    await startSectionI(page);
    const id = await onlyAttemptId(page);
    const deadline = await deadlineOf(page, id, 'I');
    await answerRange(page, 1, 2);
    await u.more.click();
    await u.row(text.moreExit).click();
    const leave = page.getByRole('dialog', { name: text.exitTitle });
    await leave.getByRole('checkbox', { name: text.exitAcknowledge }).check();
    await leave.getByRole('button', { name: text.moreExit }).click();
    await expect(u.home).toBeVisible();
    const row = attemptRow(page, id);
    await row.getByRole('button', { name: new RegExp(`^${text.exportAttempt},`) }).click();
    const dialog = page.getByRole('dialog', { name: text.exportTitle });
    await expect(dialog).toContainText(text.exportWhere);
    await watch.shot('export-dialog', 'viewport');
    const download = page.waitForEvent('download');
    await dialog.getByRole('button', { name: text.exportAttempt, exact: true }).click();
    const file = await download;
    const links = await page.evaluate(() => (window as unknown as { __apcyLinks: { href: string; download: string }[] }).__apcyLinks);
    expect(links).toHaveLength(1);
    const origin = new URL(appUrl).origin;
    // ADR 0002 section 3 (b): own origin, a canonical lowercase UUID path, the exact `#attempt-export` marker.
    expect(links[0].href).toMatch(new RegExp(`^blob:${origin.replace(/[.]/g, '\\.')}/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}#attempt-export$`));
    expect(links[0].download).toBe('practice-attempt.json');
    expect(file.suggestedFilename()).toBe('practice-attempt.json');
    const exported = JSON.parse(readFileSync(await file.path(), 'utf8'));
    expect(exported).toMatchObject({ format: 'apcy-attempt', version: 1, examId: 'fx-full', snapshot: await saved(page, id) });
    // The page claims no result (the text says where to look), stays on Home, and the attempt is still resumable.
    await expect(page.getByText(/download (finished|complete)|saved to/i)).toHaveCount(0);
    expect(page.url()).toBe(appUrl);
    await resumeFromHome(page, id);
    await expect(u.pane).toHaveAttribute('data-question', '2');
    const at = await pageNow(page) + 2_000;
    await page.clock.pauseAt(at);
    await observe(page, at);
    await expect(u.timer).toHaveText(clockText(Math.ceil((deadline - at) / 1000)));
    watch.expectClean();
  });

  // ADR 0002 section 3 "Tests of the rule": these four need the shell's `on_navigation` guard, which exists only in the
  // Tauri build. The browser build has no guard by design (CSP does not govern navigation), so a Playwright result is
  // no evidence either way; the desktop smoke owns them (B0.7 #132, B0.8 #133).
  for (const blob of ['a marked own-origin blob', 'an unmarked blob', 'a blob of another origin', 'a blob with a non-UUID path'])
    test(`${blob} opened as a document by link, script or drop does not replace the UI`, () => {
      test.fixme(true, 'Needs the Tauri navigation guard (ADR 0002 section 3); covered by the desktop smoke, not by a browser project.');
    });
});
