import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectStyle, measure, pressCode, type Box } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { EPOCH, questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { TIME_UP_MS } from '../src/screens/frame/timer-model.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The section timer of #82 in the built app, over HTTP in both browsers. Every measured or decided value comes from
 * specs/ui through the requirement helpers, so each assertion carries its requirement id. Geometry is asserted at the
 * 1909×951 shell reference viewport at device scale 1.
 *
 * Time is Playwright's installed clock. The page loads with the clock running, then `pauseAt` stops it; from there
 * `observe` sets an exact instant and fires the ticker's own `pageshow` path, so the engine reads the deadline at
 * exactly that millisecond and nothing depends on when a 250 ms interval happens to fire.
 */
const SHELL = { width: 1909, height: 951 } as const;
test.use({ deviceScaleFactor: 1, viewport: SHELL });

const PACK = questionPackage();
const MINUTE = 60_000;
const DEADLINE = { I: EPOCH + PACK.section1.minutes * MINUTE, II: EPOCH + PACK.section2.minutes * MINUTE } as const;
type Section = keyof typeof DEADLINE;

const timer = (page: Page) => ({
  root: page.locator('.Timer'),
  clock: page.getByRole('timer', { name: text.timeRemaining }),
  digits: page.locator('.Timer__digits'),
  hiddenIcon: page.getByRole('img', { name: text.timerHidden }),
  icon: page.locator('.Timer__hidden .Icon--clock'),
  pill: page.locator('.Timer > .Pill'),
  live: page.locator('.Timer__live'),
  notice: page.locator('.Timer__notice'),
  close: page.locator('.Timer__notice').getByRole('button', { name: text.close }),
  rule: page.locator('.ExamFrame__header > .Separator'),
  title: page.locator('.ExamFrame__title'),
});

/**
 * Every text a live region gains after the page has drawn: a node added inside a status, alert or aria-live element,
 * or text changed inside one. A region drawn together with its content (a reload) is not an announcement.
 */
async function recordAnnouncements(page: Page) {
  await page.addInitScript(() => {
    const log: string[] = [];
    (window as unknown as { __apcyLive: string[] }).__apcyLive = log;
    const live = '[role="status"], [role="alert"], [aria-live]:not([aria-live="off"])';
    new MutationObserver(records => {
      for (const record of records) {
        const nodes = record.type === 'characterData' ? [record.target] : Array.from(record.addedNodes);
        for (const node of nodes) {
          const parent = node.nodeType === Node.ELEMENT_NODE ? (node as Element).parentElement : node.parentElement;
          const words = node.textContent?.trim();
          if (words && parent?.closest(live)) log.push(words);
        }
      }
    }).observe(document, { childList: true, subtree: true, characterData: true });
  });
}
const announcements = (page: Page) => page.evaluate(() => (window as unknown as { __apcyLive: string[] }).__apcyLive.slice());

/**
 * Waits, with the clock still running, until the effects of the frame just drawn have run: Preact runs them after the
 * next animation frame and a zero timeout, both on the page clock, so a pause before then would leave the ticker and
 * the shortcut listener unstarted. A frame and two zero timeouts queued now run after Preact's own.
 */
async function afterEffects(page: Page) {
  await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => setTimeout(() => setTimeout(resolve, 0), 0))));
}

/** Opens a sitting with the page clock running from `start`, then pauses it at `pause`. */
async function openAt(page: Page, appUrl: string, start: number, pause: number, section: Section = 'I') {
  await recordAnnouncements(page);
  await seedSitting(page, sittingRecord({ section }), start, 'installed');
  await page.goto(appUrl);
  // Home lists the stored sitting; only Resume reopens it (#90, DEC-29).
  await resumeFromHome(page);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await afterEffects(page);
  await page.clock.pauseAt(pause);
  await observe(page, pause);
  return timer(page);
}

/** Sets the page clock to `time` and lets the shell's ticker read it once, through its `pageshow` listener. */
async function observe(page: Page, time: number) {
  await page.clock.setSystemTime(time);
  await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
}

/** Lets the coalesced storage write land, so a reload reads what the engine decided. */
async function settle(page: Page) {
  await page.clock.runFor(1_000);
}

/**
 * Reloads with the clock running (the loader and the shell's effects need their timers), waits for the frame, then
 * pauses at `pause` and reads it there.
 */
async function reloadAt(page: Page, pause: number) {
  await page.clock.resume();
  await page.reload();
  await resumeFromHome(page);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await afterEffects(page);
  await page.clock.pauseAt(pause);
  await observe(page, pause);
}

const css = (locator: Locator, property: string) => locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
const centreX = (box: Box) => box.x + box.width / 2;
const centreY = (box: Box) => box.y + box.height / 2;
const requirement = (id: string) => readRequirement(requirementsDir(), id);
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const glyphHeight = (locator: Locator, glyph: string) => locator.evaluate((element, sample) => {
  const style = getComputedStyle(element);
  const context = document.createElement('canvas').getContext('2d')!;
  context.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
  const metrics = context.measureText(sample);
  return metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent;
}, glyph);
function near(id: string, actual: number, what: string, expected?: number) {
  const record = requirement(id);
  const value = expected ?? record.value as number;
  expect(Math.abs(actual - value), `${id}: ${what} is ${actual}, expected ${value} ± ${record.tolerance}`).toBeLessThanOrEqual(record.tolerance!);
}

/** UI-HEAD-05, UI-HEAD-06, UI-TYPE-07: the clock and pill on the page axis at their measured lines and sizes. */
async function expectTimerGeometry(page: Page) {
  const f = timer(page);
  const [clock, pill, rule] = await Promise.all([f.clock, f.pill, f.rule].map(measure));
  await checkRequirement('UI-HEAD-05', () => {
    for (const [what, box] of [['timer', clock], ['Hide', pill]] as const)
      expect(Math.abs(centreX(box) - SHELL.width / 2), `${what} on the page axis`).toBeLessThanOrEqual(requirement('UI-HEAD-05').tolerance!);
  });
  await expectBox(f.pill, 'UI-HEAD-06');
  await checkRequirement('UI-HEAD-06', async () => {
    near('UI-HEAD-06', rule.y - centreY(pill), 'the pill centre line above the rule', 22);
    expect(await css(f.pill, 'border-top-width')).toBe('1px');
    expect(Number.parseFloat(await css(f.pill, 'border-top-left-radius'))).toBeGreaterThanOrEqual(pill.height / 2);
    expect(await css(f.pill, 'font-weight')).toBe('700');
    expect(await css(f.pill, 'font-size')).toBe('12px');
  });
  await checkRequirement('UI-HEAD-02', () => expect(Math.abs(rule.y - centreY(clock) - 56), 'timer centre line 56 px above the rule').toBeLessThanOrEqual(requirement('UI-HEAD-02').tolerance!));
}

test.describe('Section I timer', () => {
  test('normal: DEC-22 digits at the measured type size, colour and pill size', {
    tag: ['@UI-TIMER-01', '@UI-TIMER-02', '@UI-TIMER-03', '@UI-TIMER-10', '@UI-TIMER-14', '@UI-TYPE-07', '@UI-HEAD-02', '@UI-HEAD-05', '@UI-HEAD-06', '@DEC-22', '@DEC-23'],
  }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, EPOCH, EPOCH + 10_000);
    await checkRequirement('UI-TIMER-01', () => expect(f.clock).toHaveCount(1));
    await checkRequirement('DEC-22', async () => {
      // Allow ten seconds for fonts and effects before pausing the running clock.
      await checkRequirement('UI-TIMER-19', () => expect(f.digits).toHaveText(`${PACK.section1.minutes - 1}:50`));
      await observe(page, DEADLINE.I - 60 * MINUTE);
      await expect(f.digits).toHaveText('60:00');
      await observe(page, DEADLINE.I - 60 * MINUTE + 1);
      await expect(f.digits).toHaveText('60:00');
      await observe(page, DEADLINE.I - 59 * MINUTE - 59_000);
      await expect(f.digits).toHaveText('59:59');
    });
    await checkRequirement('UI-TIMER-10', () => expect(f.digits).toHaveText(/^[1-9]\d*:[0-5]\d$/));
    await checkRequirement('UI-TIMER-02', () => expect(f.digits).not.toHaveText(/^\d+:\d\d:\d\d$/));
    for (const id of ['UI-TIMER-09', 'UI-TIMER-14'])
      await checkRequirement(id, () => expect(page.getByRole('button', { name: /pause/i })).toHaveCount(0));
    await checkRequirement('DEC-23', async () => {
      await expect(f.root).toHaveClass(/Timer--normal/);
      await expect(f.pill).toHaveText(text.hideTimer);
      await expect(f.pill).not.toHaveAttribute('aria-disabled');
    });
    await expectStyle(f.digits, 'color', 'UI-TIMER-03');
    await checkRequirement('UI-TYPE-07', async () => {
      near('UI-TYPE-07', await glyphHeight(f.digits, '8'), 'the timer digit height');
      expect(await css(f.digits, 'font-size')).toBe('22px');
      expect(await css(f.digits, 'font-weight')).toBe('400');
    });
    await expectTimerGeometry(page);
    await shot('timer-normal', 'viewport');
    await shot('timer-normal-header', page.locator('.ExamFrame__header'));
  });

  test('hidden: the icon replaces the digits, Show restores them, and the deadline never moves', {
    tag: ['@UI-TIMER-08', '@UI-TIMER-11', '@UI-TIMER-12', '@UI-TIMER-13', '@UI-TIMER-21', '@UI-HEAD-06', '@UI-KEY-05', '@DEC-23'],
  }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, EPOCH, EPOCH + 10_000);
    await expect(f.digits).toHaveText('89:50');
    const deadline = (await storedRecord(page))!.attempt!.sections.I.timer;
    expect(deadline).toEqual({ mode: 'deadline', deadline: DEADLINE.I });

    await f.pill.click();
    await checkRequirement('UI-TIMER-12', async () => {
      await expect(f.digits).toHaveCount(0);
      await expect(f.hiddenIcon).toBeVisible();
      await expect(f.icon).toHaveCount(1);
    });
    await checkRequirement('DEC-23', async () => {
      const [icon, clock, rule] = await Promise.all([f.icon, f.clock, f.rule].map(measure));
      expect([icon.width, icon.height], 'our 16 px timer icon').toEqual([16, 16]);
      expect(Math.abs(centreX(icon) - SHELL.width / 2)).toBeLessThanOrEqual(1);
      expect(Math.abs(centreY(icon) - centreY(clock)), 'on the digits\u2019 centre line').toBeLessThanOrEqual(1);
      expect(Math.abs(rule.y - centreY(icon) - 56)).toBeLessThanOrEqual(requirement('UI-HEAD-02').tolerance!);
    });
    await checkRequirement('UI-TIMER-11', () => expect(f.pill).toHaveText(text.showTimer));
    await expectTimerGeometry(page);
    await shot('timer-hidden', 'viewport');
    await shot('timer-hidden-header', page.locator('.ExamFrame__header'));

    // Time passes while hidden; the visibility survives navigation and a reload (DEC-23).
    await page.clock.fastForward(125_000);
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await expect(f.hiddenIcon).toBeVisible();
    await settle(page);
    await reloadAt(page, EPOCH + 145_000);
    await expect(f.hiddenIcon).toBeVisible();

    await checkRequirement('UI-TIMER-13', async () => {
      await f.pill.click();
      // 90:00 less 2:25 of elapsed time: the countdown kept running while hidden.
      await expect(f.digits).toHaveText('87:35');
      await expect(f.pill).toHaveText(text.hideTimer);
    });
    for (const id of ['UI-TIMER-08', 'UI-TIMER-21'])
      await checkRequirement(id, async () => expect((await storedRecord(page))!.attempt!.sections.I.timer, 'hiding never moved the deadline').toEqual(deadline));

    // The timer shortcut toggles the same way (UI-KEY-05, UI-HEAD-06).
    await checkRequirement('UI-KEY-05', async () => {
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.hiddenIcon).toBeVisible();
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.digits).toHaveText('87:35');
    });
  });

  test('the state changes exactly at 5:00: 5:01, then 5:00 and 4:59', {
    tag: ['@UI-TIMER-04', '@UI-TIMER-05', '@UI-TIMER-06', '@UI-TIMER-15', '@UI-TIMER-16', '@UI-TIMER-17', '@UI-TIMER-18', '@UI-HEAD-06', '@DEC-24'],
  }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, DEADLINE.I - 310_000, DEADLINE.I - 302_000);
    await expect(f.digits).toHaveText('5:02');
    await expectStyle(f.digits, 'color', 'UI-TIMER-03');
    await f.pill.click();
    await expect(f.hiddenIcon).toBeVisible();

    // 5:01: one millisecond over five minutes still reads 5:01 (ADR 0001 section 6 rounds up) and is not the warning.
    await observe(page, DEADLINE.I - 300_001);
    await checkRequirement('UI-TIMER-04', async () => {
      await expect(f.root).toHaveClass(/Timer--hidden/);
      await expect(f.pill).toHaveText(text.showTimer);
      await expect(f.pill).not.toHaveAttribute('aria-disabled');
      await expect(f.notice).toHaveCount(0);
    });
    await f.pill.click();
    await expect(f.digits).toHaveText('5:01');
    await expectStyle(f.digits, 'color', 'UI-TIMER-03');
    await f.pill.click();
    await expect(f.hiddenIcon).toBeVisible();
    expect(await announcements(page), 'nothing announced above 5:00').toEqual([]);

    // 5:00: red digits, visible although hidden, Hide disabled in place, and the notice.
    await observe(page, DEADLINE.I - 300_000);
    await checkRequirement('UI-TIMER-04', async () => {
      await expect(f.digits).toHaveText('5:00');
      await expect(f.root).toHaveClass(/Timer--warning/);
    });
    await expectStyle(f.digits, 'color', 'UI-TIMER-05');
    await expectStyle(f.digits, 'color', 'UI-TIMER-16');
    await checkRequirement('UI-TIMER-15', async () => expect(await css(f.digits, 'color')).toBe(rgb('#c0213e')));
    await checkRequirement('UI-TIMER-06', async () => {
      await expect(f.hiddenIcon).toHaveCount(0);
      await expect(f.pill).toHaveText(text.hideTimer);
      await expect(f.pill).toHaveAttribute('aria-disabled', 'true');
      // A press on the disabled pill reaches it (force skips Playwright's wait for an enabled control) and does nothing.
      await f.pill.click({ force: true });
      await expect(f.digits).toHaveText('5:00');
      expect((await storedRecord(page).then(record => record!.attempt!.sections.I)).timerHidden, 'refused by the engine').toBe(false);
    });
    await expectBox(f.pill, 'UI-HEAD-06');
    await checkRequirement('DEC-24', async () => {
      expect(await css(f.pill, 'background-color'), 'disabled pill fill (DEC-11)').toBe(rgb('#e6e6e6'));
      expect(await css(f.pill, 'color'), 'disabled pill text (DEC-11)').toBe(rgb('#767676'));
    });

    // The notice: white, centred under the timer, 8 px below the rule, at most 320 px, 1 px red border, 8 px corners.
    await checkRequirement('UI-TIMER-17', () => expect(f.notice).toBeVisible());
    await expectStyle(f.notice, 'max-width', 'UI-TIMER-18');
    await checkRequirement('DEC-24', async () => {
      await expect(f.notice).toContainText(text.fiveMinuteNotice);
      const [notice, clock, rule] = await Promise.all([f.notice, f.clock, f.rule].map(measure));
      expect(Math.abs(notice.y - (rule.y + rule.height) - 8), 'top 8 px below the header rule').toBeLessThanOrEqual(0.5);
      expect(Math.abs(centreX(notice) - centreX(clock)), 'centred under the timer').toBeLessThanOrEqual(1);
      expect(notice.width).toBeLessThanOrEqual(320);
      expect(await css(f.notice, 'border-top-width')).toBe('1px');
      expect(await css(f.notice, 'border-top-color')).toBe(rgb('#c0213e'));
      expect(await css(f.notice, 'border-top-left-radius')).toBe('8px');
      expect(await css(f.notice, 'background-color')).toBe(rgb('#ffffff'));
      expect(await f.notice.evaluate(element => element.closest('[aria-modal]')), 'nonmodal').toBeNull();
    });
    await shot('timer-warning-message', 'viewport');
    await shot('timer-warning-message-header', page.locator('.ExamFrame__header'));

    // 4:59: still the warning; the notice is not raised again.
    await observe(page, DEADLINE.I - 299_000);
    await expect(f.digits).toHaveText('4:59');
    await expect(f.root).toHaveClass(/Timer--warning/);
    await expectStyle(f.digits, 'color', 'UI-TIMER-05');
    await expect(f.notice).toHaveCount(1);

    // Announced once, through a polite live region, as the accessibility tree shows it.
    await checkRequirement('DEC-24', async () => {
      await observe(page, DEADLINE.I - 290_000);
      expect(await announcements(page)).toEqual([`${text.fiveMinuteNotice}`]);
      await expect(page.locator('.ExamFrame__header')).toMatchAriaSnapshot(`
        - status:
          - paragraph: ${text.fiveMinuteNotice}
          - button "${text.close}"
      `);
      await expect(page.getByRole('status').filter({ hasText: text.fiveMinuteNotice })).toHaveCount(1);
    });
  });

  for (const section of ['I', 'II'] as const) {
    test(`Section ${section} announces a new warning on restore only once and hands off shortcut focus`, async ({ page, appUrl }) => {
      const deadline = DEADLINE[section];
      const f = await openAt(page, appUrl, deadline - 299_000, deadline - 295_000, section);
      await expect(f.notice).toBeVisible();
      expect(await announcements(page)).toEqual([text.fiveMinuteNotice]);
      await reloadAt(page, deadline - 285_000);
      await expect(f.notice).toBeVisible();
      expect(await announcements(page)).toEqual([]);
      await f.close.focus();
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.notice).toHaveCount(0);
      await expect(f.pill).toBeFocused();
    });

    test(`Section ${section} keeps the caret in the editor when Close is clicked`, async ({ page, appUrl }) => {
      const deadline = DEADLINE[section];
      const f = await openAt(page, appUrl, deadline - 310_000, deadline - 301_000, section);
      // Section II has its real response boxes (#92); Section I has no editing field, so a stand-in is added there.
      const field = section === 'II' ? page.locator('#part-A-box') : page.locator('.e2e-editor');
      if (section === 'II') await field.click();
      else await page.locator('.ExamFrame__content').evaluate(element => {
        const stand = document.createElement('div');
        stand.contentEditable = 'true';
        stand.className = 'e2e-editor';
        element.prepend(stand);
        stand.focus();
      });
      await page.keyboard.type('abc');
      await page.keyboard.press('ArrowLeft');
      await observe(page, deadline - 300_000);
      await f.close.click();
      await expect(f.notice).toHaveCount(0);
      await expect(field).toBeFocused();
      await page.keyboard.type('d');
      await expect(field).toHaveText('abdc');
    });
  }

  test('the notice closes by its control and stays closed after a reload', {
    tag: ['@UI-TIMER-06', '@UI-TIMER-07', '@UI-TIMER-18', '@DEC-24'],
  }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, DEADLINE.I - 305_000, DEADLINE.I - 300_000);
    await expect(f.notice).toBeVisible();
    await checkRequirement('DEC-24', async () => {
      await f.close.click();
      await expect(f.notice).toHaveCount(0);
      await expect(f.root).toHaveClass(/Timer--warning/);
      await expect(f.pill).toHaveAttribute('aria-disabled', 'true');
      await expect(f.pill, 'focus goes to the pill beside it, not the page').toBeFocused();
    });
    await expectStyle(f.digits, 'color', 'UI-TIMER-05');
    await shot('timer-warning-dismissed', 'viewport');
    await shot('timer-warning-dismissed-header', page.locator('.ExamFrame__header'));
    await settle(page);
    expect((await storedRecord(page))!.attempt!.sections.I.fiveMinuteNoticeDismissed).toBe(true);

    await reloadAt(page, DEADLINE.I - 290_000);
    await checkRequirement('UI-TIMER-06', async () => {
      await expect(f.digits).toHaveText('4:50');
      await expect(f.notice).toHaveCount(0);
      await expect(f.root).toHaveClass(/Timer--warning/);
      await expect(f.pill).toHaveAttribute('aria-disabled', 'true');
      expect(await announcements(page), 'nothing announced again after the reload').toEqual([]);
    });
    await checkRequirement('UI-TIMER-07', () => expect(page.getByText(text.fiveMinuteNotice)).toHaveCount(0));
  });

  test('the shortcut closes the notice first and then does nothing, and focus stays in the typing field', {
    tag: ['@UI-TIMER-17', '@UI-TIMER-22', '@UI-KEY-05', '@DEC-24'],
  }, async ({ page, appUrl }) => {
    // The decision record's check: hide at 5:01, cross 5:00 while typing, press the timer shortcut twice.
    const f = await openAt(page, appUrl, DEADLINE.I - 310_000, DEADLINE.I - 301_000);
    await f.pill.click();
    await expect(f.hiddenIcon).toBeVisible();
    // A typing field in the content band: what a Section II editor will be, stood in for by an input.
    await page.locator('.ExamFrame__content').evaluate(element => {
      const field = document.createElement('input');
      field.className = 'e2e-field';
      field.setAttribute('aria-label', 'Practice field');
      element.append(field);
    });
    const field = page.locator('.e2e-field');
    await field.click();
    await page.keyboard.type('abc');
    await observe(page, DEADLINE.I - 300_000);
    await expect(f.notice).toBeVisible();
    await expect(field, 'the notice takes no focus').toBeFocused();
    await page.keyboard.type('d');

    await checkRequirement('UI-TIMER-22', async () => {
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.notice).toHaveCount(0);
      await expect(f.digits).toHaveText('5:00');
      await expect(field).toBeFocused();
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.digits).toHaveText('5:00');
      await expect(f.hiddenIcon).toHaveCount(0);
      await expect(f.pill).toHaveAttribute('aria-disabled', 'true');
      await expect(f.notice).toHaveCount(0);
      await expect(field).toBeFocused();
      await expect(field).toHaveValue('abcd');
    });
    await checkRequirement('UI-KEY-05', async () => {
      await settle(page);
      const section = (await storedRecord(page))!.attempt!.sections.I;
      expect([section.fiveMinuteNoticeDismissed, section.timerHidden]).toEqual([true, false]);
    });
  });

  test('at 0:00 the screen moves on to the break without any press', { tag: ['@UI-TIMER-20', '@DEC-24'] }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, DEADLINE.I - 5_000, DEADLINE.I - 1_000);
    await expect(f.digits).toHaveText('0:01');
    await observe(page, DEADLINE.I);
    await checkRequirement('UI-TIMER-20', async () => {
      const handOff = page.locator('.TimeUp');
      await expect(handOff).toBeVisible();
      await expect(handOff.locator('.Timer__digits')).toHaveText('0:00');
      await expect(handOff.locator('.Timer__digits')).toHaveCSS('color', rgb('#c0213e'));
      await expect(handOff.locator('.TimeUp__frame')).toHaveAttribute('inert', '');
      await expect(page.locator('.SittingScreen__announcer')).toHaveText(t('timeUp', { section: text.sectionI }));
      // Nothing on the ended frame can be operated: focus cannot enter it and a press lands on the veil.
      await handOff.getByRole('button', { name: text.next, exact: true, includeHidden: true }).evaluate(element => (element as HTMLElement).focus());
      expect(await page.evaluate(() => document.activeElement?.closest('.TimeUp__frame') ?? null)).toBeNull();
      const next = await measure(handOff.locator('.ExamFrame__foot .Pill--primary').last());
      expect(await page.evaluate(([x, y]) => document.elementFromPoint(x, y)?.className, [centreX(next), centreY(next)])).toBe('TimeUp__scrim');
      expect((await storedRecord(page))!.phase, 'the engine moved on by itself').toEqual({ kind: 'break', ended: false });
    });
    await shot('time-up-section-i', 'viewport');
    // The hand-off's timer is set by an effect after the next frame; run a little past it.
    await page.clock.runFor(TIME_UP_MS.I + 100);
    await checkRequirement('UI-TIMER-20', async () => {
      await expect(page.locator('.TimeUp')).toHaveCount(0);
      await expect(page.locator('.ExamFrame')).toHaveCount(0);
      // The scheduled break of #91 follows, with no press.
      await expect(page.locator('.BreakScreen')).toBeVisible();
      await expect(page.getByRole('button', { name: text.skipBreak, exact: true })).toBeVisible();
      expect((await storedRecord(page))!.attempt!.sections.I.endedBy).toBe('timeUp');
    });
  });
});

test.describe('Section II timer', () => {
  test('the same timer runs in Section II, with its own once-per-section notice', {
    tag: ['@UI-TIMER-01', '@UI-TIMER-03', '@UI-TIMER-05', '@UI-TIMER-11', '@UI-TIMER-12', '@UI-TIMER-15', '@UI-TIMER-16', '@UI-TIMER-22', '@UI-TYPE-07', '@UI-HEAD-05', '@UI-HEAD-06', '@DEC-07', '@DEC-22', '@DEC-23', '@DEC-24'],
  }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, EPOCH, EPOCH + 10_000, 'II');
    await checkRequirement('DEC-07', () => expect(f.title).toHaveText(text.sectionII));
    await checkRequirement('UI-TIMER-01', () => expect(f.digits).toHaveText(`${PACK.section2.minutes - 1}:50`));
    await expectStyle(f.digits, 'color', 'UI-TIMER-03');
    await checkRequirement('UI-TYPE-07', async () => near('UI-TYPE-07', await glyphHeight(f.digits, '8'), 'the timer digit height'));
    await expectTimerGeometry(page);
    await shot('section-ii-timer-normal', page.locator('.ExamFrame__header'));

    await f.pill.click();
    await checkRequirement('UI-TIMER-12', () => expect(f.hiddenIcon).toBeVisible());
    await checkRequirement('UI-TIMER-11', () => expect(f.pill).toHaveText(text.showTimer));
    await expectTimerGeometry(page);
    await shot('section-ii-timer-hidden', page.locator('.ExamFrame__header'));

    await page.clock.pauseAt(DEADLINE.II - 300_001);
    await observe(page, DEADLINE.II - 300_001);
    await expect(f.hiddenIcon).toBeVisible();
    await observe(page, DEADLINE.II - 300_000);
    await checkRequirement('DEC-24', async () => {
      await expect(f.digits).toHaveText('5:00');
      await expect(f.pill).toHaveAttribute('aria-disabled', 'true');
      await expect(f.notice).toBeVisible();
      expect(await announcements(page)).toEqual([text.fiveMinuteNotice]);
    });
    await expectStyle(f.digits, 'color', 'UI-TIMER-16');
    await checkRequirement('UI-TIMER-15', async () => expect(await css(f.digits, 'color')).toBe(rgb('#c0213e')));
    await expectTimerGeometry(page);
    await shot('section-ii-timer-warning-message', 'viewport');
    await checkRequirement('UI-TIMER-22', async () => {
      await pressCode(page, 'KeyT', ['Control', 'Alt']);
      await expect(f.notice).toHaveCount(0);
      await expect(f.digits).toHaveText('5:00');
    });
    await shot('section-ii-timer-warning-dismissed', 'viewport');
    await settle(page);
    expect((await storedRecord(page))!.attempt!.sections.II.fiveMinuteNoticeDismissed).toBe(true);
    await reloadAt(page, DEADLINE.II - 280_000);
    await expect(f.digits).toHaveText('4:40');
    await expect(f.notice).toHaveCount(0);
  });

  test('at 0:00 Section II moves on to completion without any press', { tag: ['@UI-TIMER-20'] }, async ({ page, appUrl, shot }) => {
    const f = await openAt(page, appUrl, DEADLINE.II - 5_000, DEADLINE.II - 1_000, 'II');
    await expect(f.digits).toHaveText('0:01');
    await observe(page, DEADLINE.II);
    await checkRequirement('UI-TIMER-20', async () => {
      await expect(page.locator('.TimeUp')).toBeVisible();
      await expect(page.locator('.SittingScreen__announcer')).toHaveText(t('timeUp', { section: text.sectionII }));
      expect((await storedRecord(page))!.phase).toEqual({ kind: 'finished' });
    });
    await shot('time-up-section-ii', 'viewport');
    // The hand-off's timer is set by an effect after the next frame; run a little past it.
    await page.clock.runFor(TIME_UP_MS.II + 100);
    await expect(page.locator('.TimeUp')).toHaveCount(0);
    await expect(page.locator('.Completion__heading')).toBeFocused();
    await expect(page.locator('#completion-status')).toHaveText(text.completionSaved);
  });
});
