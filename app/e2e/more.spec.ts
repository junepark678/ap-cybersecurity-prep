import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectPixel, expectStyle, measure } from './harness.ts';
import { distDir, requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { EPOCH, questionPackage, recordKey, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { REQUIRED_VIEWPORTS } from './viewports.ts';
import { text, t } from '../src/text/catalogue.ts';

/**
 * The More menu of #86 in the built app, over HTTP in both browsers. Measured and decided values come from specs/ui
 * through the requirement helpers, so each assertion carries its id; geometry is taken at the 1920×1080 flow reference
 * at device scale 1. The page clock is fixed and moved by hand: the app's own 250 ms ticker reads it, so moving it
 * is the student's time passing (ADR 0001 section 6).
 */
const FLOW = REQUIRED_VIEWPORTS[0];
const MINUTES = questionPackage().section1.minutes;
const MIN = 60_000;
test.use({ deviceScaleFactor: 1 });

const ui = (page: Page) => ({
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  menu: page.getByRole('menu', { name: text.moreMenu }),
  rows: page.getByRole('menu', { name: text.moreMenu }).getByRole('menuitem'),
  row: (label: string) => page.getByRole('menuitem', { name: label, exact: true }),
  dialog: page.getByRole('dialog'),
  panel: page.locator('.Dialog__panel'),
  timer: page.locator('.Timer__digits'),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  content: page.locator('.ExamFrame__content'),
  pause: page.locator('.UnscheduledBreak'),
  pauseClock: page.locator('.UnscheduledBreak__clock'),
  resumeTesting: page.getByRole('button', { name: text.breakResume, exact: true }),
});

async function openSitting(page: Page, appUrl: string, sitting: SittingOptions = {}) {
  await page.setViewportSize(FLOW);
  await seedSitting(page, sittingRecord(sitting));
  await page.goto(appUrl);
  await resumeFromHome(page, sitting.id);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return ui(page);
}

/** Moves the page clock to `ms` after the seeded time; the next tick of the app's ticker observes it. */
const at = (page: Page, ms: number) => page.clock.setFixedTime(EPOCH + ms);
const clock = (minutes: number, seconds = 0) => `${minutes}:${String(seconds).padStart(2, '0')}`;
const css = (locator: Locator, property: string, pseudo?: string) => locator.evaluate((element, [name, after]) => getComputedStyle(element, after ?? null).getPropertyValue(name!), [property, pseudo] as const);
const requirement = (id: string) => readRequirement(requirementsDir(), id);
function near(id: string, actual: number, what: string) {
  const { value, tolerance } = requirement(id);
  expect(Math.abs(actual - (value as number)), `${id}: ${what} is ${actual}, expected ${value} ± ${tolerance}`).toBeLessThanOrEqual(tolerance!);
}
const focusedInside = (page: Page, selector: string) => page.evaluate(sel => Boolean(document.activeElement?.closest(sel)), selector);

async function chooseFromMenu(page: Page, label: string) {
  const u = ui(page);
  await u.more.click();
  await expect(u.menu).toBeVisible();
  await u.row(label).click();
}

test.describe('the More menu (#86)', () => {
  test('opens under its control with five rows, takes arrow keys, and closes on Escape and outside presses', {
    tag: ['@UI-MORE-01', '@UI-MORE-02', '@UI-MORE-03', '@UI-MORE-04', '@UI-MORE-05', '@UI-MORE-08', '@UI-UBK-01', '@UI-EXT-01', '@DEC-08', '@DEC-16'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl);
    await expect(u.more).toHaveAttribute('aria-expanded', 'false');
    await u.more.focus();
    await page.keyboard.press('Enter');
    await expect(u.menu).toBeVisible();
    await expect(u.more).toHaveAttribute('aria-expanded', 'true');
    await expect(u.rows.first()).toBeFocused();

    await checkRequirement('UI-MORE-02', async () => {
      await expect(u.rows).toHaveText([text.moreHelp, text.moreShortcuts, text.moreAssistive, text.moreUnscheduledBreak, text.moreExit]);
      expect(await u.rows.count()).toBe(requirement('UI-MORE-02').value);
      for (const row of await u.rows.all()) await expect(row.locator('svg.Icon, .Icon')).toHaveCount(1);
    });
    await checkRequirement('DEC-16', () => expect(u.rows.nth(2)).toHaveText(text.moreAssistive));
    await checkRequirement('UI-UBK-01', () => expect(u.rows.nth(3)).toHaveText(text.moreUnscheduledBreak));
    await checkRequirement('UI-EXT-01', () => expect(u.rows.nth(4)).toHaveText(text.moreExit));
    await checkRequirement('DEC-08', () => expect(u.rows.last()).toHaveText('Exit the Exam'));
    await checkRequirement('UI-MORE-01', async () => expect(await css(u.more.locator('.ToolButton__label'), 'height', '::after')).toBe('2px'));
    for (let index = 0; index < 5; index += 1) await expectBox(u.rows.nth(index), 'UI-MORE-04', { property: 'height' });
    const [list, button] = [await measure(u.menu), await measure(u.more)];
    await checkRequirement('UI-MORE-03', async () => {
      near('UI-MORE-03', FLOW.width - (list.x + list.width), 'the menu right edge inside the window edge');
      const underlineEnd = await u.more.locator('.ToolButton__label').evaluate(label =>
        label.getBoundingClientRect().right - parseFloat(getComputedStyle(label, '::after').right));
      expect(Math.abs(underlineEnd - list.x - list.width)).toBeLessThanOrEqual(2);
      expect(list.y, 'the menu opens below its control').toBeGreaterThanOrEqual(button.y + button.height);
      expect(await css(u.menu, 'box-shadow')).not.toBe('none');
      expect(await css(u.menu, 'border-top-width')).toBe('0px');
      // Our width (the spec measures none): 264 px, wide enough that no row label is cut.
      expect(list.width).toBe(264);
      for (const label of await u.menu.locator('.Menu__label').all()) expect(await label.evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true);
    });

    // Up and Down wrap, Home and End reach the ends (the menu pattern of #73).
    await page.keyboard.press('ArrowDown');
    await expect(u.rows.nth(1)).toBeFocused();
    await page.keyboard.press('ArrowUp');
    await page.keyboard.press('ArrowUp');
    await expect(u.rows.nth(4)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(u.rows.nth(0)).toBeFocused();
    await page.keyboard.press('End');
    await expect(u.rows.nth(4)).toBeFocused();
    await page.keyboard.press('Home');
    await expect(u.rows.nth(0)).toBeFocused();
    await u.rows.nth(3).hover();
    await expectStyle(u.rows.nth(3), 'background-color', 'UI-MORE-05');
    expect(await css(u.rows.nth(3).locator('.Menu__label'), 'text-decoration-line')).toBe('underline');
    await shot('menu', 'viewport');

    await page.keyboard.press('Escape');
    await expect(u.menu).toHaveCount(0);
    await expect(u.more).toBeFocused();
    await expect(u.more).toHaveAttribute('aria-expanded', 'false');

    // A press outside closes it; the press still reaches its target. The More button itself toggles it.
    await u.more.click();
    await expect(u.menu).toBeVisible();
    await u.content.click({ position: { x: 400, y: 300 } });
    await expect(u.menu).toHaveCount(0);
    await u.more.click();
    await expect(u.menu).toBeVisible();
    await u.more.click();
    await expect(u.menu).toHaveCount(0);
    // Tab leaves the menu and closes it, with focus back on More.
    await u.more.click();
    await expect(u.rows.first()).toBeFocused();
    await page.keyboard.press('Tab');
    await expect(u.menu).toHaveCount(0);
    await expect(u.more).toBeFocused();
    // Focus that lands anywhere else closes it too (UI-MORE-01).
    await u.more.click();
    await expect(u.rows.first()).toBeFocused();
    await u.content.focus();
    await expect(u.menu).toHaveCount(0);
  });

  test('Help and Shortcuts allow keyboard scrolling and restore the original selection', {
    tag: ['@DEC-17', '@DEC-10'],
  }, async ({ page, appUrl }) => {
    const u = await openSitting(page, appUrl);
    await page.setViewportSize({ width: 1366, height: 768 });
    await u.content.evaluate(band => {
      const sample = document.createElement('p');
      sample.textContent = 'Selected question words';
      band.prepend(sample);
      document.getSelection()!.selectAllChildren(sample);
    });
    for (const label of [text.moreHelp, text.moreShortcuts]) {
      await chooseFromMenu(page, label);
      const body = u.dialog.locator('.Dialog__body');
      await expect(body).toBeFocused();
      await page.keyboard.press('Tab');
      await page.keyboard.press('Shift+Tab');
      await expect(body).toBeFocused();
      await page.keyboard.press('End');
      await checkRequirement('DEC-10', async () => {
        await expect(body).toHaveCSS('outline-width', '3px');
        await expect(body).toHaveAccessibleName(label === text.moreHelp ? text.helpTitle : text.shortcutsTitle);
      });
      await checkRequirement('DEC-17', async () => {
        await expect.poll(() => body.evaluate(node => node.scrollTop)).toBeGreaterThan(0);
      });
      await body.evaluate(node => document.getSelection()!.selectAllChildren(node));
      await page.keyboard.press('Escape');
      await expect(u.more).toBeFocused();
      await checkRequirement('DEC-17', async () => {
        expect(await page.evaluate(() => document.getSelection()?.toString().trim())).toBe('Selected question words');
      });
    }
  });

  test('Help, Shortcuts and Assistive Technology open scrollable views that return focus to More', {
    tag: ['@UI-MORE-06', '@UI-MORE-07', '@UI-MORE-11', '@DEC-16', '@DEC-17', '@DEC-64'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl, { index: 2 });
    const before = await u.timer.textContent();

    await chooseFromMenu(page, text.moreHelp);
    const help = page.getByRole('dialog', { name: text.helpTitle });
    await expect(help).toBeVisible();
    await checkRequirement('UI-MORE-06', async () => {
      for (const heading of [text.helpMovingHeading, text.helpClockHeading, text.helpToolsHeading, text.helpLeavingHeading, text.helpLicencesHeading])
        await expect(help.getByRole('heading', { name: heading })).toBeVisible();
    });
    // ADR 0002 section 13: the licence notices, every line from the catalogue; quitting is the window's own control.
    await checkRequirement('UI-MORE-06', async () => {
      const notices = help.locator('.MoreHelp__licences li');
      await expect(notices).toHaveText([text.licenceTauriApi, text.licenceAjv, text.licenceFastDeepEqual, text.licenceFastUri, text.licenceJsonSchemaTraverse,
        text.licencePreact, text.licenceRequireFromString,
        text.licenceOrderedmap, text.licenceProsemirrorCommands, text.licenceProsemirrorHistory, text.licenceProsemirrorKeymap,
        text.licenceProsemirrorModel, text.licenceProsemirrorState, text.licenceProsemirrorTransform, text.licenceProsemirrorView,
        text.licenceRopeSequence, text.licenceW3cKeyname,
        text.licenceRoboto, text.licenceNotoSerif, text.licenceRobotoMono, text.licenceNotoSansMath]);
      await expect(help.getByText(text.helpLicencesBody)).toBeVisible();
    });
    await checkRequirement('DEC-17', async () => {
      const body = help.locator('.Dialog__body');
      expect(await css(body, 'overflow-y')).toBe('auto');
      const panel = await measure(u.panel);
      expect(panel.y + panel.height, 'the view fits the window').toBeLessThanOrEqual(FLOW.height);
      await body.evaluate(el => { el.scrollTop = el.scrollHeight; });
      await expect(help.locator('.MoreHelp__licences')).toBeInViewport();
      await expect(help.getByRole('button', { name: text.close })).toBeInViewport();
    });
    await shot('help-view', 'viewport');
    await checkRequirement('UI-MORE-06', async () => {
      const summary = help.getByText(text.helpNoticesSummary);
      await summary.focus();
      await page.keyboard.press('Enter');
      const full = help.locator('.MoreHelp__licences pre');
      await expect(full).toBeVisible();
      expect(await full.textContent()).toBe(await readFile(join(distDir(), 'THIRD-PARTY-LICENSES.txt'), 'utf8'));
      expect(await help.locator('.Dialog__body').evaluate(el => el.scrollWidth - el.clientWidth)).toBe(0);
    });
    await page.keyboard.press('Escape');
    await expect(help).toHaveCount(0);
    await expect(u.more).toBeFocused();
    await expect(u.position).toHaveText(`Question 3 of ${questionPackage().section1.questions.length}`);

    await chooseFromMenu(page, text.moreShortcuts);
    const list = page.getByRole('dialog', { name: text.shortcutsTitle });
    await checkRequirement('DEC-64', async () => {
      await expect(list.locator('thead th')).toHaveText([text.shortcutsAction, text.shortcutsKeys, text.shortcutsFallback]);
      const annotate = list.locator('tr[data-requirement="UI-KEY-07"]');
      await expect(annotate.locator('th')).toHaveText(text.shortcutAnnotate);
      await expect(annotate.locator('td').first()).toHaveText('Ctrl+H');
      await expect(annotate.locator('td').last()).toHaveText('H');
      await expect(list.locator('tr[data-requirement="UI-KEY-20"]')).toHaveCount(0);
      await expect(list.locator('tr[data-requirement="UI-KEY-12"] td').last()).toHaveText(text.shortcutsNoFallback);
    });
    await checkRequirement('UI-MORE-07', async () => {
      // The column of the system in use: the test browsers run on Linux, which follows Windows (DEC-64).
      const mac = await page.evaluate(() => /Mac|iPhone|iPad/i.test(navigator.platform || navigator.userAgent));
      await expect(list.locator('tr[data-requirement="UI-KEY-01"] td').first()).toHaveText(mac ? 'Cmd+Ctrl+B / Cmd+Ctrl+X' : 'Ctrl+Alt+B / Ctrl+Alt+X');
      await expect(list.locator('tr[data-requirement="UI-KEY-06"] td').first()).toHaveText(mac ? 'Cmd+Shift+V' : 'Ctrl+Alt+V / Alt+P');
    });
    await shot('shortcuts-view', 'viewport');
    await checkRequirement('UI-MORE-11', async () => {
      await list.getByRole('button', { name: text.close }).click();
      await expect(list).toHaveCount(0);
      await expect(u.more).toBeFocused();
    });

    await chooseFromMenu(page, text.moreAssistive);
    const aids = page.getByRole('dialog', { name: text.assistiveTitle });
    await checkRequirement('DEC-16', async () => {
      await expect(aids.getByText(text.assistiveUnavailable)).toBeVisible();
      await expect(aids.getByText(text.assistiveZoom)).toBeVisible();
      const reader = aids.getByRole('checkbox', { name: text.assistiveLineReader });
      await expect(reader).not.toBeChecked();
      await reader.check();
      await expect(reader).toBeChecked();
      await expect.poll(async () => (await storedRecord(page))?.attempt?.prefs.lineReader).toBe(true);
    });
    await shot('assistive-view', 'viewport');
    await page.keyboard.press('Escape');
    await expect(aids).toHaveCount(0);
    await expect(u.more).toBeFocused();
    await checkRequirement('DEC-17', () => expect(u.timer).toHaveText(before!));
  });
});

test.describe('the unscheduled break (#86)', () => {
  test('the confirmation waits for its checkbox, and the dialog and break view match the spec', {
    tag: ['@UI-UBK-02', '@UI-UBK-03', '@UI-UBK-04', '@UI-UBK-05', '@UI-UBK-06', '@UI-UBK-07', '@UI-UBK-08', '@UI-UBK-12', '@UI-UBK-13', '@UI-UBK-14',
      '@UI-DLG-01', '@UI-DLG-02', '@UI-DLG-03', '@UI-DLG-04', '@UI-DLG-05', '@UI-DLG-06', '@UI-DLG-08', '@UI-DLG-11', '@DEC-13', '@DEC-27'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl);
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    const dialog = page.getByRole('dialog', { name: text.ubkTitle });
    await expect(dialog).toBeVisible();
    const box = dialog.getByRole('checkbox', { name: text.ubkAcknowledge });
    const take = dialog.getByRole('button', { name: text.ubkConfirm });
    const cancel = dialog.getByRole('button', { name: text.cancel });
    await checkRequirement('UI-DLG-08', () => expect(box).toBeFocused());

    // The geometry of the confirmation (UI-DLG-02 to UI-DLG-05, UI-DLG-11).
    await expectBox(u.panel, 'UI-DLG-02', { property: 'width' });
    await expectBox(u.panel, 'UI-DLG-03', { property: 'height' });
    const panel = await measure(u.panel);
    await checkRequirement('UI-DLG-04', () => near('UI-DLG-04', panel.y / FLOW.height * 100, 'the top edge as a share of the height'));
    await checkRequirement('UI-DLG-11', () => expect(Math.abs(panel.x - (FLOW.width - panel.x - panel.width))).toBeLessThanOrEqual(requirement('UI-DLG-11').value as number));
    await expectPixel(page, { x: 200, y: 300 }, 'UI-DLG-05');
    await checkRequirement('UI-UBK-02', async () => {
      // Checkbox first, then the one device line; title, Cancel and the confirm pill in the pattern's places.
      const order = await dialog.locator('.Dialog__body > *').evaluateAll(all => all.map(el => el.tagName.toLowerCase()));
      expect(order).toEqual(['label', 'p']);
      await expect(dialog.locator('.Dialog__body > p')).toHaveText(text.ubkDevice);
    });
    await checkRequirement('UI-DLG-06', async () => {
      const [left, right] = [await measure(cancel), await measure(take)];
      expect(left.x + left.width).toBeLessThan(right.x);
      expect(await css(cancel, 'background-color')).toBe('rgb(255, 255, 255)');
    });

    // UI-UBK-14, DEC-13: disabled until ticked; a press on it does nothing.
    await checkRequirement('UI-UBK-14', async () => {
      await expect(take).toHaveAttribute('aria-disabled', 'true');
      expect(await css(take, 'background-color')).toBe('rgb(230, 230, 230)');
      // Playwright will not press an aria-disabled control on its own: force the press, then try the keyboard.
      await take.click({ force: true });
      await take.focus();
      await page.keyboard.press('Enter');
      await page.keyboard.press('Space');
      await expect(dialog).toBeVisible();
      await expect(u.pause).toHaveCount(0);
      expect((await storedRecord(page))?.phase.kind).toBe('question');
    });
    await shot('unscheduled-break-dialog', 'viewport');
    await box.check();
    await expect(take).not.toHaveAttribute('aria-disabled', 'true');
    await box.uncheck();
    await expect(take).toHaveAttribute('aria-disabled', 'true');

    // UI-UBK-13: Cancel returns to the screen it came from, focus on its opener; a reopened dialog starts unticked.
    await checkRequirement('UI-UBK-13', async () => {
      await cancel.click();
      await expect(dialog).toHaveCount(0);
      await expect(u.more).toBeFocused();
    });
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    await expect(box).not.toBeChecked();
    await box.check();
    await take.click();

    await expect(u.pause).toBeVisible();
    await expectStyle(u.pause, 'background-color', 'UI-UBK-03');
    const counter = page.locator('.UnscheduledBreak__box');
    await expectBox(counter, 'UI-UBK-05');
    await checkRequirement('UI-UBK-06', async () => near('UI-UBK-06', (await measure(counter)).x / FLOW.width * 100, 'the box left edge as a share of the width'));
    await checkRequirement('UI-UBK-04', async () => {
      expect(await css(counter, 'border-top-width')).toBe('1px');
      expect(await css(counter, 'border-top-color')).toBe('rgb(255, 255, 255)');
      await expect(counter.locator('.UnscheduledBreak__caption')).toHaveText(t('ubkCaption', { section: text.sectionI }));
      await expect(u.pauseClock).toHaveText(clock(MINUTES));
    });
    await checkRequirement('UI-UBK-07', async () => {
      await expect(u.pause.getByRole('heading', { name: text.breakHeading })).toBeVisible();
      await expect(u.pause.locator('li')).toHaveCount(requirement('UI-UBK-07').value as number);
      await expect(u.pause.locator('li')).toHaveText([text.breakBulletDevice, text.breakBulletTime]);
    });
    await expectBox(u.resumeTesting, 'UI-UBK-08');
    await expectStyle(u.resumeTesting, 'background-color', 'UI-UBK-12');
    await checkRequirement('DEC-27', async () => {
      await expect(u.resumeTesting).toBeFocused();
      expect(await page.locator('.SittingFrame').evaluate(el => (el as HTMLElement).inert), 'the screen beneath is inert').toBe(true);
    });
    await shot('unscheduled-break-view', 'viewport');
  });

  test('the section clock keeps running: three minutes away, three minutes less, back on the same screen', {
    tag: ['@UI-UBK-09', '@DEC-27', '@UI-FLOW-20'],
  }, async ({ page, appUrl }) => {
    const u = await openSitting(page, appUrl, { index: 6 });
    // The screen beneath keeps its scroll: a tall block stands in for the question column (B1.3).
    await u.content.evaluate(element => {
      const tall = document.createElement('div');
      tall.style.height = '3000px';
      element.append(tall);
      element.scrollTop = 900;
    });
    await expect(u.timer).toHaveText(clock(MINUTES));
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    await page.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
    await page.getByRole('button', { name: text.ubkConfirm }).click();
    await expect(u.pauseClock).toHaveText(clock(MINUTES));
    await expect.poll(async () => (await storedRecord(page))?.phase).toEqual({ kind: 'unscheduledBreak', section: 'I', returnTo: 'question' });

    await at(page, 3 * MIN);
    await checkRequirement('UI-UBK-09', async () => {
      await expect(u.pauseClock).toHaveText(clock(MINUTES - 3));
      await u.resumeTesting.click();
      await expect(u.pause).toHaveCount(0);
      await expect(u.timer).toHaveText(clock(MINUTES - 3));
    });
    await checkRequirement('DEC-27', async () => {
      await expect(u.position).toHaveText(`Question 7 of ${questionPackage().section1.questions.length}`);
      expect(await u.content.evaluate(element => element.scrollTop)).toBe(900);
      await expect(u.more).toBeFocused();
      expect(await page.locator('.SittingFrame').evaluate(el => (el as HTMLElement).inert)).toBe(false);
    });
  });

  test('from the review page it returns to the review page', { tag: ['@DEC-27'] }, async ({ page, appUrl }) => {
    const u = await openSitting(page, appUrl, { review: true });
    await expect(u.position).toHaveCount(0);
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    await page.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
    await page.getByRole('button', { name: text.ubkConfirm }).click();
    await u.resumeTesting.click();
    await checkRequirement('DEC-27', async () => {
      await expect.poll(async () => (await storedRecord(page))?.phase).toEqual({ kind: 'review', section: 'I' });
      await expect(u.position).toHaveCount(0);
      await expect(page.getByRole('button', { name: text.back, exact: true })).toBeVisible();
    });
  });

  test('if the section time runs out during the break, the flow moves on as the engine says', {
    tag: ['@UI-UBK-10', '@UI-FLOW-21', '@DEC-27'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl, { commands: [{ type: 'selectOption', question: 1, option: 'B' }] });
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    await page.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
    await page.getByRole('button', { name: text.ubkConfirm }).click();
    await expect(u.pause).toBeVisible();
    await at(page, MINUTES * MIN);
    await checkRequirement('UI-UBK-10', async () => {
      const next = page.locator('.BreakScreen__heading');
      await expect(next).toBeVisible();
      await expect(next).toBeFocused();
      await expect(u.pause).toHaveCount(0);
      await expect(page.locator('.ExamFrame')).toHaveCount(0);
      const saved = await storedRecord(page);
      expect(saved?.phase).toEqual({ kind: 'break', ended: false });
      expect(saved?.attempt?.sections.I).toMatchObject({ status: 'ended', endedBy: 'timeUp' });
      expect(saved?.attempt?.questions[1].selected).toBe('B');
    });
    await shot('time-up-during-break', 'viewport');
  });

  test('an untimed section breaks without a countdown or lost-time wording', { tag: ['@DEC-27', '@UI-UBK-04'] }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl, { options: { timing: 'untimed', allowEarlyEnd: true, breakMinutes: questionPackage().break_minutes, clockOnExit: 'runs' } });
    await chooseFromMenu(page, text.moreUnscheduledBreak);
    const dialog = page.getByRole('dialog', { name: text.ubkTitleUntimed });
    await expect(dialog).toBeVisible();
    await dialog.getByRole('checkbox', { name: text.ubkAcknowledgeUntimed }).check();
    await dialog.getByRole('button', { name: text.ubkConfirm }).click();
    await checkRequirement('UI-UBK-04', async () => {
      await expect(u.pauseClock).toHaveText(text.breakUntimed);
      await expect(page.locator('.UnscheduledBreak__caption')).toHaveText(t('breakCaptionUntimed', { section: text.sectionI }));
      await expect(u.pause.locator('li')).toHaveText([text.breakBulletDevice, text.breakBulletUntimed]);
    });
    await shot('unscheduled-break-view-untimed', 'viewport');
    await at(page, 6 * 60 * MIN);
    await page.waitForTimeout(400);
    await expect(u.pause).toBeVisible();
    await u.resumeTesting.click();
    await expect(u.pause).toHaveCount(0);
  });
});

test.describe('exit (#86)', () => {
  test('the exit dialog needs a fresh acknowledgment; Exit returns home and Resume restores position, answers and the running clock', {
    tag: ['@UI-EXT-02', '@UI-EXT-03', '@UI-EXT-04', '@UI-EXT-05', '@DEC-28', '@DEC-29', '@UI-DLG-08'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openSitting(page, appUrl, { index: 4, commands: [{ type: 'selectOption', question: 5, option: 'C' }, { type: 'selectOption', question: 2, option: 'A' }] });
    await chooseFromMenu(page, text.moreExit);
    const dialog = page.getByRole('dialog', { name: text.exitTitle });
    const box = dialog.getByRole('checkbox', { name: text.exitAcknowledge });
    const leave = dialog.getByRole('button', { name: text.moreExit });
    await checkRequirement('UI-EXT-05', async () => {
      // The move-on order: two body lines, then the checkbox; Cancel left of the confirm pill.
      const order = await dialog.locator('.Dialog__body > *').evaluateAll(all => all.map(el => el.tagName.toLowerCase()));
      expect(order).toEqual(['p', 'p', 'label']);
      await expect(dialog.locator('.Dialog__body > p')).toHaveText([text.exitResume, text.exitClock]);
      await expect(leave).toHaveAttribute('aria-disabled', 'true');
    });
    await expectBox(u.panel, 'UI-DLG-02', { property: 'width' });
    await shot('exit-dialog', 'viewport');
    await checkRequirement('DEC-28', async () => {
      await leave.click({ force: true });
      await expect(dialog).toBeVisible();
      expect((await storedRecord(page))?.phase).toEqual({ kind: 'question', section: 'I', index: 4 });
      await page.keyboard.press('Escape');
      await expect(dialog).toHaveCount(0);
      await expect(u.more).toBeFocused();
      await chooseFromMenu(page, text.moreExit);
      await expect(box).not.toBeChecked();
      await box.check();
      await leave.click();
    });

    const resume = page.getByRole('button', { name: /^Resume, .*Robin, attempt ID e2e-frame$/ });
    await checkRequirement('UI-EXT-02', async () => {
      await expect(page.locator('.ExamFrame')).toHaveCount(0);
      await expect(page.getByRole('heading', { level: 1, name: text.windowTitle, exact: true })).toBeVisible();
      await expect(resume).toBeVisible();
      await expect(resume).toBeFocused();
      await expect(page.getByRole('menuitem', { name: text.moreExit })).toHaveCount(0);
    });
    await checkRequirement('UI-EXT-03', async () => {
      const saved = await storedRecord(page);
      expect(saved?.phase).toEqual({ kind: 'question', section: 'I', index: 4 });
      expect(saved?.attempt?.questions[5].selected).toBe('C');
    });
    await shot('home-after-exit', 'viewport');

    // B3.1: a running section keeps its saved deadline while the attempt is closed.
    await at(page, 3 * MIN);
    await resume.click();
    await expect(page.locator('.ExamFrame')).toBeVisible();
    await checkRequirement('UI-EXT-04', async () => {
      await expect(u.position).toHaveText(`Question 5 of ${questionPackage().section1.questions.length}`);
      await expect(u.timer).toHaveText(clock(MINUTES - 3));
      const saved = await storedRecord(page);
      expect(saved?.attempt?.questions[5].selected).toBe('C');
      expect(saved?.attempt?.questions[2].selected).toBe('A');
    });
  });

  test('exit and resume keep unsaved progress and preferences in this window', {
    tag: ['@UI-EXT-04', '@DEC-29'],
  }, async ({ page, appUrl }) => {
    const u = await openSitting(page, appUrl, { index: 4 });
    await page.evaluate(key => {
      const write = Storage.prototype.setItem;
      Storage.prototype.setItem = function (name, value) {
        if (name === key) throw new DOMException('full', 'QuotaExceededError');
        write.call(this, name, value);
      };
    }, recordKey('e2e-frame'));
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await chooseFromMenu(page, text.moreAssistive);
    await u.dialog.getByRole('checkbox', { name: text.assistiveLineReader }).check();
    await u.dialog.getByRole('button', { name: text.close }).click();
    await chooseFromMenu(page, text.moreExit);
    await u.dialog.getByRole('checkbox', { name: text.exitAcknowledge }).check();
    await u.dialog.getByRole('button', { name: text.moreExit }).click();
    await expect(page.locator('.Notice--save')).toBeVisible();
    expect((await storedRecord(page))?.attempt?.prefs.lineReader).toBe(false);
    await resumeFromHome(page);
    await checkRequirement('DEC-29', async () => {
      await expect(u.position).toHaveText(`Question 6 of ${questionPackage().section1.questions.length}`);
    });
    await chooseFromMenu(page, text.moreAssistive);
    await checkRequirement('UI-EXT-04', async () => {
      await expect(u.dialog.getByRole('checkbox', { name: text.assistiveLineReader })).toBeChecked();
    });
  });

  test('exit from the review page resumes at the last working question', { tag: ['@DEC-29', '@UI-EXT-04'] }, async ({ page, appUrl }) => {
    const u = await openSitting(page, appUrl, { index: 9, review: true });
    await chooseFromMenu(page, text.moreExit);
    await page.getByRole('checkbox', { name: text.exitAcknowledge }).check();
    await page.getByRole('button', { name: text.moreExit }).click();
    await at(page, MIN);
    await page.getByRole('button', { name: /^Resume, .*Robin, attempt ID e2e-frame$/ }).click();
    await checkRequirement('DEC-29', async () => {
      await expect(u.position).toHaveText(`Question 10 of ${questionPackage().section1.questions.length}`);
      await expect(u.timer).toHaveText(clock(MINUTES - 1));
    });
  });

  test('untimed exit wording leaves out lost time', { tag: ['@DEC-28'] }, async ({ page, appUrl }) => {
    await openSitting(page, appUrl, { options: { timing: 'untimed', allowEarlyEnd: true, breakMinutes: questionPackage().break_minutes, clockOnExit: 'runs' } });
    await chooseFromMenu(page, text.moreExit);
    const dialog = page.getByRole('dialog', { name: text.exitTitle });
    await checkRequirement('DEC-28', async () => {
      await expect(dialog.locator('.Dialog__body > p')).toHaveText([text.exitResume, text.exitClockUntimed]);
      await expect(dialog.getByRole('checkbox', { name: text.exitAcknowledgeUntimed })).toBeVisible();
      await expect(dialog.getByText(text.exitClock)).toHaveCount(0);
    });
  });
});

test.describe('a deadline while a confirmation is open (#86)', () => {
  for (const [label, title] of [[text.moreExit, text.exitTitle], [text.moreUnscheduledBreak, text.ubkTitle]] as const) {
    test(`the ${label} dialog closes and focus lands on the next screen`, { tag: ['@DEC-24', '@DEC-27', '@DEC-28', '@UI-FLOW-21'] }, async ({ page, appUrl }) => {
      const u = await openSitting(page, appUrl, { index: 3 });
      await chooseFromMenu(page, label);
      const dialog = page.getByRole('dialog', { name: title });
      await expect(dialog).toBeVisible();
      await dialog.getByRole('checkbox').check();
      await at(page, MINUTES * MIN);
      await checkRequirement('DEC-24', async () => {
        const next = page.locator('.BreakScreen__heading');
        await expect(next).toBeVisible();
        await expect(dialog).toHaveCount(0);
        await expect(next).toBeFocused();
        expect(await focusedInside(page, '.BreakScreen')).toBe(true);
        await expect(u.pause).toHaveCount(0);
        expect((await storedRecord(page))?.phase).toEqual({ kind: 'break', ended: false });
      });
    });
  }

  test('Help closes too when the time runs out', { tag: ['@DEC-17'] }, async ({ page, appUrl }) => {
    await openSitting(page, appUrl);
    await chooseFromMenu(page, text.moreHelp);
    await expect(page.getByRole('dialog', { name: text.helpTitle })).toBeVisible();
    await at(page, MINUTES * MIN);
    await checkRequirement('DEC-17', async () => {
      await expect(page.locator('.BreakScreen__heading')).toBeFocused();
      await expect(page.getByRole('dialog')).toHaveCount(0);
    });
  });
});
