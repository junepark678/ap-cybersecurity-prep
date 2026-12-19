import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectPixel, expectStyle, measure, type Box } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { EPOCH, questionPackage, resumeFromHome, seedSitting, storedRecord } from './support/sitting.ts';
import { VIEWPORTS } from './viewports.ts';
import { createEngine, type Command, type PracticeOptions, type Snapshot } from '../src/engine/index.ts';
import { TIME_UP_MS } from '../src/screens/frame/timer-model.ts';
import { TOKENS } from '../src/styles/tokens.ts';
import { t, text } from '../src/text/catalogue.ts';

/**
 * The section transitions of #91 in the built app, over HTTP in both browsers: the early-end confirmation over the
 * Section I review page (S5), the scheduled break (S6) with Skip Break from its first instant and Resume Testing Now at
 * zero, and the one-way entry into Section II (S8) with no screen in between (R17 takes precedence over any intro).
 * Measured and decided values come from specs/ui through the requirement helpers, so each assertion carries its id.
 * Geometry is asserted at the flow reference viewport, 1920×1080 at device scale 1.
 *
 * Time is Playwright's installed clock: the page loads with it running, then `pauseAt` stops it and `observe` sets an
 * exact instant and fires the ticker's own `pageshow` path, so the engine reads the clock at that millisecond.
 */
const FLOW = { width: 1920, height: 1080 } as const;
test.use({ deviceScaleFactor: 1, viewport: FLOW });

const PACK = questionPackage();
const ID = 'e2e-break';
const NAME = 'Robin Example';
const MINUTE = 60_000;
const SECTION_I_END = EPOCH + PACK.section1.minutes * MINUTE;
const BREAK_MS = PACK.break_minutes * MINUTE;
/** A break started by a confirmed early end at EPOCH ends here. */
const BREAK_END = EPOCH + BREAK_MS;
const II_MS = PACK.section2.minutes * MINUTE;
const II_FULL = `${PACK.section2.minutes}:00`;
const PRACTICE: PracticeOptions = { timing: 'standard', allowEarlyEnd: true, breakMinutes: PACK.break_minutes, clockOnExit: 'runs' };
const STRICT: PracticeOptions = { ...PRACTICE, allowEarlyEnd: false };
const UNTIMED: PracticeOptions = { ...PRACTICE, timing: 'untimed' };
const token = (name: string) => TOKENS.find(entry => entry.name === name)!.value;
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const WHITE = rgb(token('--colour-page'));

type Stage = 'question' | 'review' | 'break';

/** A sitting written by the real engine at EPOCH: on question 60, on the review page, or on the break after an early end. */
function record(stage: Stage, options: PracticeOptions = PRACTICE): Snapshot {
  const engine = createEngine({ clock: { now: () => EPOCH }, newId: () => ID, getQuestions: exam => (exam === PACK.exam ? PACK : undefined) });
  const send = (command: Command) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(`${command.type}: ${result.reason}`); };
  send({ type: 'openSetup', examId: PACK.exam });
  send({ type: 'startAttempt', studentName: NAME, options });
  send({ type: 'beginSection' });
  send({ type: 'selectOption', question: 1, option: 'B' });
  send({ type: 'goToQuestion', index: PACK.section1.questions.length - 1 });
  if (stage === 'question') return engine.snapshot();
  send({ type: 'openReview' });
  if (stage === 'review') return engine.snapshot();
  send({ type: 'endSection', confirmed: true });
  return engine.snapshot();
}

const ui = (page: Page) => ({
  screen: page.locator('.BreakScreen'),
  box: page.locator('.BreakScreen__box'),
  caption: page.locator('.BreakScreen__caption'),
  digits: page.locator('.BreakScreen__digits'),
  heading: page.locator('.BreakScreen__heading'),
  tips: page.locator('.BreakScreen__tips > li'),
  name: page.locator('.BreakScreen__name'),
  status: page.locator('.BreakScreen__status'),
  control: page.locator('.BreakScreen__actions .Pill'),
  skip: page.getByRole('button', { name: text.skipBreak, exact: true }),
  resume: page.getByRole('button', { name: text.resumeTestingNow, exact: true }),
  frame: page.locator('.ExamFrame'),
  title: page.locator('.ExamFrame__title'),
  timer: page.locator('.ExamFrame .Timer__digits'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
  review: page.locator('.ReviewPage'),
  question: page.locator('.QuestionPane'),
  dialog: page.getByRole('dialog', { name: t('earlyEndTitle', { section: text.sectionI }) }),
  panel: page.locator('.Dialog__panel'),
  checkbox: page.locator('.Dialog__panel .Checkbox__input'),
  endSection: page.locator('.Dialog__actions .Pill'),
  returnLink: page.getByRole('button', { name: text.returnToSection, exact: true }),
  close: page.locator('.Dialog__titleRow').getByRole('button', { name: text.close, exact: true }),
});

/**
 * Waits, with the clock still running, until the effects of the screen just drawn have run (Preact runs them after
 * the next animation frame and a zero timeout, both on the page clock).
 */
async function afterEffects(page: Page) {
  await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => setTimeout(() => setTimeout(resolve, 0), 0))));
}
/** Sets the page clock to `time` and lets the shell's ticker read it once, through its `pageshow` listener. */
async function observe(page: Page, time: number) {
  await page.clock.setSystemTime(time);
  await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
}
/** Runs the paused page clock a little so effects (a dialog's focus trap) and coalesced saves happen. */
const flush = (page: Page, ms = 100) => page.clock.runFor(ms);

/** Opens a stored sitting with the page clock running from `start`, then pauses it at `pause` and reads it there. */
async function openAt(page: Page, appUrl: string, sitting: Snapshot, start: number, pause: number) {
  await seedSitting(page, sitting, start, 'installed');
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.ExamFrame, .BreakScreen').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await afterEffects(page);
  await page.clock.pauseAt(pause);
  await observe(page, pause);
  // Park the pointer where no control is, so no hover state colours what is measured.
  await page.mouse.move(FLOW.width - 4, 4);
  return ui(page);
}
/** Reloads with the clock running (the loader and the shell's effects need their timers), then pauses at `pause`. */
async function reloadAt(page: Page, pause: number, ready = '.BreakScreen') {
  await page.clock.resume();
  await page.reload();
  await resumeFromHome(page, ID);
  await expect(page.locator(ready)).toBeVisible();
  await afterEffects(page);
  await page.clock.pauseAt(pause);
  await observe(page, pause);
}
const pageNow = (page: Page) => page.evaluate(() => Date.now());

const css = (locator: Locator, property: string) => locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
const requirement = (id: string) => readRequirement(requirementsDir(), id);
function near(actual: number, expected: number, tolerance: number, what: string) {
  expect(Math.abs(actual - expected), `${what} is ${actual}, expected ${expected} ± ${tolerance}`).toBeLessThanOrEqual(tolerance);
}
const centreY = (box: Box) => box.y + box.height / 2;

/** Section II is open at part A with its full time counted from `start`, and nothing else came in between. */
async function expectSectionIIFrom(page: Page, start: number, skipped: boolean) {
  const u = ui(page);
  await expect(u.frame).toBeVisible();
  await expect(u.title).toHaveText(text.sectionII);
  await expect(page.locator('.SectionIntro')).toHaveCount(0);
  await expect(u.screen).toHaveCount(0);
  await flush(page, 0);
  const saved = (await storedRecord(page, ID))!;
  expect(saved.phase).toEqual({ kind: 'question', section: 'II', index: 0 });
  expect(saved.attempt!.sections.II.status).toBe('running');
  expect(saved.attempt!.sections.II.timer).toEqual({ mode: 'deadline', deadline: start + II_MS });
  expect(saved.attempt!.break.skipped).toBe(skipped);
  expect(saved.attempt!.sections.I.status).toBe('ended');
}

/** Both S6 controls must go straight to an editable part A without advancing the paused clock. */
async function enterSectionII(page: Page, control: 'skip' | 'resume', start: number) {
  const u = ui(page);
  await checkRequirement('R17', async () => {
    await u[control].click();
    await checkRequirement('UI-BRK-08', () => expectSectionIIFrom(page, start, control === 'skip'));
    await expect(page.locator('.Workspace #part-A-box')).toBeEditable();
    await expect(u.timer).toHaveText(II_FULL);
    expect(await pageNow(page)).toBe(start);
  });
}

/** The break screen against UI-BRK-01 to UI-BRK-04 and the measured countdown box, at the reference viewport. */
async function expectBreakLayout(page: Page) {
  const u = ui(page);
  await expectStyle(u.screen, 'background-color', 'UI-BRK-02');
  await expectPixel(page, { x: 8, y: 8 }, 'UI-BRK-02');
  await checkRequirement('UI-BRK-01', async () => {
    await expect(u.frame).toHaveCount(0);
    await expect(page.locator('header, footer, .Separator')).toHaveCount(0);
    const screen = await measure(u.screen);
    expect(screen).toEqual({ x: 0, y: 0, width: FLOW.width, height: FLOW.height });
    const name = await measure(u.name);
    await expect(u.name).toHaveText(NAME);
    near(name.x, Number.parseFloat(token('--name-inset')), 1, 'the name\'s left edge');
    expect(FLOW.height - (name.y + name.height), 'the name sits at the bottom').toBeLessThanOrEqual(60);
    expect(await css(u.name, 'color')).toBe(WHITE);
  });
  await expectBox(u.box, 'UI-UBK-05');
  await expectBox(u.box, 'UI-UBK-06', { property: 'x', box: box => ({ ...box, x: box.x / FLOW.width * 100 }) });
  await checkRequirement('UI-BRK-03', async () => {
    for (const side of ['top', 'right', 'bottom', 'left']) {
      expect(await css(u.box, `border-${side}-width`)).toBe('1px');
      expect(await css(u.box, `border-${side}-style`)).toBe('solid');
      expect(await css(u.box, `border-${side}-color`)).toBe(WHITE);
    }
    await expect(u.box).toHaveAttribute('role', 'timer');
    await expect(u.caption).toHaveText(text.breakCaption);
    // The caption sits above the very large countdown, both inside the box.
    const [box, caption, digits] = [await measure(u.box), await measure(u.caption), await measure(u.digits)];
    expect(caption.y + caption.height).toBeLessThanOrEqual(digits.y + 0.5);
    expect(Number.parseFloat(await css(u.digits, 'font-size'))).toBeGreaterThanOrEqual(48);
    for (const inner of [caption, digits]) expect(inner.x >= box.x && inner.x + inner.width <= box.x + box.width).toBe(true);
    // Left centre: the box is centred on the window's height, at the left (UI-UBK-06 places its edge).
    near(centreY(box), FLOW.height / 2, 40, 'the box\'s vertical centre');
  });
  await checkRequirement('UI-BRK-04', async () => {
    await expect(u.heading.locator('.BreakScreen__line')).toHaveText([text.breakHeadingFirst, text.breakHeadingSecond]);
    const lines = await u.heading.locator('.BreakScreen__line').all();
    expect((await measure(lines[1])).y).toBeGreaterThan((await measure(lines[0])).y);
    await expect(page.locator('.BreakScreen__note')).toHaveText(text.breakResumeNote);
    await expect(page.locator('.BreakScreen__lead')).toHaveText(text.breakLeadIn);
    await expect(u.tips).toHaveCount(requirement('UI-BRK-04').value as number);
    await expect(u.tips).toHaveText([text.breakTip1, text.breakTip2, text.breakTip3, text.breakTip4, text.breakTip5]);
    // The right group lies to the right of the box, and the control below the guidance.
    const [box, group, list, control] = [await measure(u.box), await measure(page.locator('.BreakScreen__group')), await measure(page.locator('.BreakScreen__tips')), await measure(u.control)];
    expect(group.x).toBeGreaterThan(box.x + box.width);
    expect(control.y).toBeGreaterThan(list.y + list.height);
    await expect(page.locator('.BreakScreen__group')).toHaveCSS('color', WHITE);
  });
}

/** DEC-26: Skip Break is a 44 px pill with a white outline and bold white text on the dark screen. */
async function expectSkipPill(page: Page) {
  const u = ui(page);
  await checkRequirement('DEC-26', async () => {
    const box = await measure(u.skip);
    near(box.height, Number.parseFloat(token('--pill-resume-height')), 0.5, 'the Skip Break height');
    for (const side of ['top', 'right', 'bottom', 'left']) {
      expect(await css(u.skip, `border-${side}-color`)).toBe(WHITE);
      expect(await css(u.skip, `border-${side}-width`)).toBe('1px');
    }
    expect(await css(u.skip, 'color')).toBe(WHITE);
    expect(await css(u.skip, 'font-weight')).toBe('700');
    expect(await css(u.skip, 'background-color')).toBe('rgba(0, 0, 0, 0)');
    expect(Number.parseFloat(await css(u.skip, 'border-top-left-radius'))).toBeGreaterThanOrEqual(box.height / 2);
  });
}

/** DEC-26, UI-BRK-05: at zero Resume Testing Now is a 44 px #ffd832 pill with bold dark text, where Skip Break was. */
async function expectResumePill(page: Page, skipBox: Box) {
  const u = ui(page);
  await expectStyle(u.resume, 'background-color', 'UI-UBK-12');
  await checkRequirement('DEC-26', async () => {
    const box = await measure(u.resume);
    near(box.height, Number.parseFloat(token('--pill-resume-height')), 0.5, 'the Resume Testing Now height');
    near(box.x, skipBox.x, 0.5, 'the resume control replaces Skip Break in place (left edge)');
    near(box.y, skipBox.y, 0.5, 'the resume control replaces Skip Break in place (top edge)');
    expect(await css(u.resume, 'color')).toBe(rgb(token('--colour-ink')));
    expect(await css(u.resume, 'font-weight')).toBe('700');
    await expect(u.digits).toHaveText('0:00');
  });
}

test.describe('Section I ends', () => {
  test('immediate keys after opening the confirmation cannot reach Back', {
    tag: ['@UI-DLG-08', '@DEC-14'],
  }, async ({ page, appUrl }) => {
    await seedSitting(page, record('review'));
    await page.goto(appUrl);
    await resumeFromHome(page, ID);
    const u = ui(page);
    await u.next.focus();
    await checkRequirement('UI-DLG-08', async () => {
      for (const keys of [['Escape'], ['Shift+Tab', 'Enter']]) {
        await page.keyboard.press('Enter');
        for (const key of keys) await page.keyboard.press(key);
        await expect(u.dialog).toHaveCount(0);
        await expect(u.review).toBeVisible();
        await expect(u.next).toBeFocused();
      }
    });
    await checkRequirement('DEC-14', async () => {
      await page.keyboard.press('Enter');
      await expect(u.checkbox).toBeFocused();
      for (const band of ['header', 'content', 'footer']) {
        await expect(page.locator('.ExamFrame__' + band)).toHaveAttribute('inert', '');
      }
      await page.locator('.ExamFrame__footer button').first().evaluate(button => (button as HTMLElement).click());
      await expect(u.checkbox).toBeFocused();
      await expect(u.review).toBeVisible();
    });
  });

  test('when Section I reaches 0:00 the break screen appears with no click, Skip Break already on it', {
    tag: ['@UI-FLOW-05', '@UI-FLOW-16', '@UI-TIMER-20', '@UI-BRK-07', '@DEC-26'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openAt(page, appUrl, record('question'), SECTION_I_END - 5_000, SECTION_I_END - 1_000);
    await expect(u.timer).toHaveText('0:01');
    await observe(page, SECTION_I_END);
    await expect(page.locator('.TimeUp')).toBeVisible();
    // The hand-off of #82 holds the ended frame for TIME_UP_MS; the break then draws with no press at any point.
    await page.clock.runFor(TIME_UP_MS.I + 100);
    await checkRequirement('UI-FLOW-05', async () => {
      await expect(u.screen).toBeVisible();
      await expect(page.locator('.TimeUp')).toHaveCount(0);
      await expect(u.frame).toHaveCount(0);
      const saved = (await storedRecord(page, ID))!;
      expect(saved.phase).toEqual({ kind: 'break', ended: false });
      expect(saved.attempt!.sections.I.endedBy).toBe('timeUp');
      expect(saved.attempt!.break.deadline, 'the break counts from Section I\'s deadline').toBe(SECTION_I_END + BREAK_MS);
    });
    await checkRequirement('UI-BRK-07', async () => {
      await expect(u.skip).toBeVisible();
      await expect(u.digits).toHaveText('10:00');
    });
    await expectBreakLayout(page);
    await expectSkipPill(page);
    await checkRequirement('UI-FLOW-16', async () => {
      // S6: the countdown from 10:00 runs on its own, with the skip control there throughout.
      await observe(page, SECTION_I_END + 2_000);
      await expect(u.digits).toHaveText('9:58');
      await expect(u.skip).toBeVisible();
    });
    await shot('break-after-time-up', 'viewport');
  });

  test('by default review Next opens the early-end dialog; End Section stays disabled until the box is ticked', {
    tag: ['@DEC-25', '@R10', '@UI-DEV-02', '@UI-FLOW-15', '@UI-DLG-02', '@UI-DLG-03', '@UI-DLG-04', '@UI-DLG-05', '@UI-DLG-06', '@UI-DLG-07', '@UI-DLG-08', '@UI-DLG-09', '@UI-DLG-12', '@UI-DLG-14', '@UI-FLOW-06', '@UI-FLOW-16', '@UI-BRK-07', '@UI-BRK-08', '@UI-FLOW-17', '@UI-DEV-01', '@R17'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openAt(page, appUrl, record('review'), EPOCH, EPOCH + 4_000);
    await expect(u.review).toBeVisible();
    await expect(u.next).toHaveAttribute('aria-haspopup', 'dialog');
    // Reopen by keyboard after testing the pointer path.
    const openDialog = async () => {
      await u.next.focus();
      await page.keyboard.press('Enter');
      await expect(u.dialog).toBeVisible();
      await flush(page);
      await expect(u.checkbox).toBeFocused();
    };

    await u.next.click();
    await flush(page);
    await expect(u.checkbox).toBeFocused();
    await checkRequirement('UI-DLG-06', async () => {
      await expect(u.checkbox).not.toBeChecked();
      await expect(u.endSection).toHaveText(text.endSection);
      await expect(u.endSection).toHaveAttribute('aria-disabled', 'true');
      await u.endSection.click({ force: true });
      await u.endSection.focus();
      await page.keyboard.press('Enter');
      await expect(u.dialog).toBeVisible();
      await flush(page);
      expect((await storedRecord(page, ID))!.phase).toEqual({ kind: 'review', section: 'I' });
    });
    await expectBox(u.panel, 'UI-DLG-02');
    await expectBox(u.panel, 'UI-DLG-03', { property: 'height' });
    await expectBox(u.panel, 'UI-DLG-04', { property: 'y', box: box => ({ ...box, y: box.y / FLOW.height * 100 }) });
    await expectPixel(page, { x: 6, y: Math.round(FLOW.height / 2) }, 'UI-DLG-05');
    await checkRequirement('UI-DLG-07', async () => {
      const icon = page.locator('.Dialog__titleRow .Dialog__icon');
      await expect(icon).toBeVisible();
      expect(await css(icon, 'color')).toBe(rgb(token('--colour-timer-warning')));
      expect((await measure(icon)).x).toBeLessThan((await measure(page.locator('.Dialog__title'))).x);
      // Body paragraphs, then the acknowledgment, then the link and the primary pill, left to right.
      const [body, check, link, pill] = [await measure(page.locator('.Dialog__body > p').last()), await measure(page.locator('.Dialog__body .Checkbox')), await measure(u.returnLink), await measure(u.endSection)];
      expect(check.y).toBeGreaterThan(body.y);
      expect(link.x + link.width).toBeLessThan(pill.x);
      await expect(u.endSection).toHaveClass(/Pill--primary/);
    });
    await checkRequirement('UI-DLG-09', async () => {
      await expect(page.locator('.Dialog__body > p')).toHaveText([t('earlyEndBodyTimed', { section: text.sectionI }), text.earlyEndLock]);
      await expect(page.locator('.Dialog__body .Checkbox__label')).toHaveText(t('earlyEndCheckbox', { section: text.sectionI }));
    });
    await checkRequirement('UI-DLG-12', async () => {
      await expect(u.returnLink).toHaveClass(/TextButton--link/);
      expect(await css(u.returnLink, 'color')).toBe(rgb(token('--colour-accent')));
      expect(await css(u.returnLink, 'border-top-width')).toBe('0px');
    });
    await shot('early-end-dialog', 'viewport');

    // Return to section, Close and Escape each cancel to the review page with Next focused, and each opening starts unchecked.
    await checkRequirement('DEC-25', async () => {
      for (const cancel of [() => u.returnLink.click(), () => u.close.click(), () => page.keyboard.press('Escape')]) {
        await u.checkbox.check();
        await cancel();
        // The dialog hands focus back from an effect, which runs on the paused page clock only when it is advanced.
        await flush(page);
        await expect(u.dialog).toHaveCount(0);
        await expect(u.review).toBeVisible();
        await expect(u.next).toBeFocused();
        await openDialog();
        await expect(u.checkbox).not.toBeChecked();
        await expect(u.endSection).toHaveAttribute('aria-disabled', 'true');
      }
      await flush(page);
      const saved = (await storedRecord(page, ID))!;
      expect(saved.phase).toEqual({ kind: 'review', section: 'I' });
      expect(saved.attempt!.sections.I.status).toBe('running');
    });

    await checkRequirement('R10', async () => {
      await expect(u.dialog).toBeVisible();
      await expect(u.checkbox).not.toBeChecked();
      await expect(u.endSection).toBeDisabled();
      await checkRequirement('UI-DLG-14', async () => {
        await page.keyboard.press('Space');
        await expect(u.checkbox).toBeChecked();
        await expect(u.endSection).not.toHaveAttribute('aria-disabled', /.*/);
      });
      await expect(u.endSection).toBeEnabled();
      expect((await storedRecord(page, ID))!.phase).toEqual({ kind: 'review', section: 'I' });
    });
    await shot('early-end-dialog-checked', 'viewport');

    // Confirming ends Section I at this instant and opens the break at its full length, Skip Break already present.
    const ended = await pageNow(page);
    await checkRequirement('UI-DEV-02', async () => {
      expect((await storedRecord(page, ID))!.attempt!.options.allowEarlyEnd).toBe(true);
      await expect(u.checkbox).toBeChecked();
      await u.endSection.click();
      await checkRequirement('UI-FLOW-15', async () => {
        await expect(u.dialog).toHaveCount(0);
        await expect(u.screen).toBeVisible();
        await flush(page, 0);
        const saved = (await storedRecord(page, ID))!;
        expect(saved.phase).toEqual({ kind: 'break', ended: false });
        expect(saved.attempt!.sections.I).toMatchObject({ status: 'ended', endedBy: 'student' });
      });
    });
    await checkRequirement('UI-FLOW-06', async () => {
      await expect(u.digits).toHaveText('10:00');
      expect((await storedRecord(page, ID))!.attempt!.break.deadline).toBe(ended + (requirement('UI-FLOW-06').value as number) * 1000);
    });
    await checkRequirement('UI-BRK-07', async () => {
      await expect(u.skip).toBeVisible();
      await expect(u.control).toHaveCount(1);
      await expect(u.heading).toBeFocused();
    });
    await expectBreakLayout(page);
    await expectSkipPill(page);
    await page.mouse.move(FLOW.width - 4, 4);
    await shot('break-start-skip', 'viewport');

    // One press at the first instant: Section II at part A at once, with its full time and no screen between.
    await checkRequirement('UI-DEV-01', async () => {
      await expect(u.digits).toHaveText('10:00');
      await enterSectionII(page, 'skip', ended);
      await expect(u.title).toHaveText(text.sectionII);
    });
    await checkRequirement('UI-FLOW-17', async () => {
      await expect(u.timer).toHaveText(II_FULL);
      await expect(page.locator('[role="dialog"]')).toHaveCount(0);
    });
    await shot('section-ii-after-skip', 'viewport');
  });

  test('untimed sittings confirm too, with no warning about lost time', { tag: ['@DEC-25', '@UI-DLG-09'] }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('review', UNTIMED), EPOCH, EPOCH + 4_000);
    await u.next.click();
    await flush(page);
    await checkRequirement('UI-DLG-09', async () => {
      await expect(page.locator('.Dialog__body > p')).toHaveText([t('earlyEndBodyUntimed', { section: text.sectionI }), text.earlyEndLock]);
    });
    await u.checkbox.check();
    await u.endSection.click();
    await checkRequirement('DEC-25', async () => {
      await expect(u.screen).toBeVisible();
      await expect(u.digits).toHaveText('10:00');
    });
  });

  test('with Practice mode off the review page offers no way to end the section', {
    tag: ['@DEC-19', '@DEC-25', '@UI-DEV-02', '@UI-REVIEW-06'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openAt(page, appUrl, record('review', STRICT), EPOCH, EPOCH + 4_000);
    await expect(u.review).toBeVisible();
    await checkRequirement('UI-DEV-02', async () => {
      await expect(u.next).toHaveCount(0);
      await expect(page.locator('[aria-haspopup="dialog"]').filter({ hasText: text.next })).toHaveCount(0);
      await expect(u.back).toHaveCount(1);
      // Every control the keyboard reaches on the review page, once round, offers no early end.
      await page.locator('.ReviewPage__title').focus();
      const seen: string[] = [];
      for (let step = 0; step < 30; step += 1) {
        await page.keyboard.press('Tab');
        seen.push(await page.evaluate(() => `${document.activeElement?.tagName}:${(document.activeElement?.textContent ?? '').trim()}`));
      }
      expect(seen).toContain(`BUTTON:${text.back}`);
      expect(seen).not.toContain(`BUTTON:${text.next}`);
      expect(seen.join('|')).not.toContain(text.endSection);
      await page.keyboard.press('Escape');
      await expect(page.locator('[role="dialog"][aria-modal="true"]')).toHaveCount(0);
    });
    await checkRequirement('DEC-19', async () => {
      await flush(page);
      const saved = (await storedRecord(page, ID))!;
      expect(saved.attempt!.sections.I.status).toBe('running');
      expect(saved.phase.kind === 'question' || saved.phase.kind === 'review').toBe(true);
    });
    await shot('review-strict-no-end', 'viewport');
  });

  test('if Section I runs out while the early-end dialog is open, the dialog closes and the break shows', {
    tag: ['@UI-FLOW-05', '@DEC-25', '@UI-TIMER-20'],
  }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('review'), SECTION_I_END - 6_000, SECTION_I_END - 3_000);
    await u.next.click();
    await flush(page);
    await u.checkbox.check();
    await expect(u.endSection).not.toHaveAttribute('aria-disabled', /.*/);
    await observe(page, SECTION_I_END);
    await checkRequirement('UI-FLOW-05', async () => {
      await expect(u.dialog).toHaveCount(0);
      await expect(page.locator('.TimeUp')).toBeVisible();
      await page.clock.runFor(TIME_UP_MS.I + 100);
      await expect(u.screen).toBeVisible();
      await expect(u.dialog).toHaveCount(0);
      await expect(page.locator('[role="dialog"]')).toHaveCount(0);
      const saved = (await storedRecord(page, ID))!;
      expect(saved.attempt!.sections.I.endedBy).toBe('timeUp');
      expect(saved.attempt!.break.deadline).toBe(SECTION_I_END + BREAK_MS);
    });
    await expect(u.skip).toBeVisible();
  });
});

test.describe('the break', () => {
  test('at 0:00 Resume Testing Now replaces Skip Break, and Section II waits until it is pressed', {
    tag: ['@UI-BRK-05', '@UI-BRK-09', '@UI-FLOW-07', '@UI-UBK-12', '@DEC-26', '@UI-BRK-08', '@R17'],
  }, async ({ page, appUrl, shot }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, EPOCH + 4_000);
    await expect(u.digits).toHaveText('9:56');
    await observe(page, BREAK_END - 1);
    await expect(u.digits).toHaveText('0:01');
    await expect(u.skip).toBeVisible();
    const skipBox = await measure(u.skip);
    await observe(page, BREAK_END);
    await checkRequirement('UI-BRK-05', async () => {
      await expect(u.resume).toBeVisible();
      await expect(u.skip).toHaveCount(0);
      await expect(u.control).toHaveCount(1);
      await expect(u.status).toHaveText(text.breakEnded);
    });
    await expectResumePill(page, skipBox);
    // Waiting at zero never starts Section II and never moves the digits.
    await observe(page, BREAK_END + 5 * MINUTE);
    await checkRequirement('UI-FLOW-07', async () => {
      await page.clock.runFor(1_000);
      await expect(u.screen).toBeVisible();
      await expect(u.frame).toHaveCount(0);
      const saved = (await storedRecord(page, ID))!;
      expect(saved.phase).toEqual({ kind: 'break', ended: true });
      expect(saved.attempt!.sections.II.status).toBe('notStarted');
    });
    await checkRequirement('UI-BRK-09', () => expect(u.digits).toHaveText('0:00'));
    await expect(u.screen).not.toContainText(text.skipBreak);
    await expectBreakLayout(page);
    await page.mouse.move(FLOW.width - 4, 4);
    await shot('break-ended-resume', 'viewport');
    const pressed = await pageNow(page);
    await enterSectionII(page, 'resume', pressed);
  });

  test('pressing Skip twice starts Section II once, with the full section time', { tag: ['@DEC-26', '@UI-BRK-07'] }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, EPOCH + 4_000);
    const pressed = await pageNow(page);
    // Two activations in one task, before the screen can redraw, then a real double click on the same spot.
    await u.skip.evaluate(element => { (element as HTMLElement).click(); (element as HTMLElement).click(); });
    await checkRequirement('DEC-26', () => expectSectionIIFrom(page, pressed, true));
    const spot = await measure(page.locator('.ExamFrame__content'));
    await page.mouse.dblclick(spot.x + 40, spot.y + 40);
    await observe(page, pressed + 3_000);
    await expect(u.timer).toHaveText(`${PACK.section2.minutes - 1}:57`);
    await flush(page);
    expect((await storedRecord(page, ID))!.attempt!.sections.II.timer).toEqual({ mode: 'deadline', deadline: pressed + II_MS });
  });

  test('Skip pressed twice at the instant the countdown reaches zero starts Section II once with the full time', {
    tag: ['@DEC-26', '@UI-BRK-05', '@UI-BRK-07'],
  }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, BREAK_END - 1_000);
    await observe(page, BREAK_END - 1);
    await expect(u.skip).toBeVisible();
    // The engine reaches zero while Skip Break is still drawn: the break has ended, and Resume Testing Now is due to
    // replace it. Skip is pressed at that instant, twice in the same task: the skip still works and starts Section II
    // once, as Resume would. (The unit tests press Skip's and Resume's own handlers against one engine at zero.)
    await page.clock.setSystemTime(BREAK_END);
    await u.skip.evaluate(element => {
      window.dispatchEvent(new Event('pageshow'));
      (element as HTMLElement).click();
      (element as HTMLElement).click();
    });
    await checkRequirement('DEC-26', () => expectSectionIIFrom(page, BREAK_END, false));
    await expect(u.timer).toHaveText(II_FULL);
  });

  test('Resume pressed twice at zero starts Section II once with the full time', { tag: ['@DEC-26', '@UI-BRK-05'] }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, BREAK_END + 2_000);
    await expect(u.resume).toBeVisible();
    const pressed = await pageNow(page);
    await u.resume.evaluate(element => { (element as HTMLElement).click(); (element as HTMLElement).click(); });
    await checkRequirement('DEC-26', () => expectSectionIIFrom(page, pressed, false));
    await expect(u.timer).toHaveText(II_FULL);
  });

  test('the break control is reached and operated by keyboard alone', { tag: ['@UI-BRK-07', '@UI-BRK-05', '@DEC-10'] }, async ({ page, appUrl, browser }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, EPOCH + 4_000);
    await checkRequirement('UI-BRK-07', async () => {
      await expect(u.heading).toBeFocused();
      await page.keyboard.press('Tab');
      await expect(u.skip).toBeFocused();
      expect(await css(u.skip, 'outline-style')).toBe('solid');
      expect(await css(u.skip, 'outline-color')).toBe(rgb(token('--colour-focus')));
    });
    const pressed = await pageNow(page);
    await page.keyboard.press('Enter');
    await expectSectionIIFrom(page, pressed, true);

    // At zero the focused control becomes Resume Testing Now in place and keeps focus; Space starts Section II.
    const context = await browser.newContext({ viewport: FLOW, deviceScaleFactor: 1 });
    try {
      const other = await context.newPage();
      const o = await openAt(other, appUrl, record('break'), EPOCH, BREAK_END - 2_000);
      await other.keyboard.press('Tab');
      await expect(o.skip).toBeFocused();
      await observe(other, BREAK_END);
      await checkRequirement('UI-BRK-05', async () => {
        await expect(o.resume).toBeVisible();
        await expect(o.resume).toBeFocused();
      });
      await other.keyboard.press('Space');
      await expectSectionIIFrom(other, BREAK_END, false);
    } finally { await context.close(); }
  });

  test('reload keeps the break: the time left while it runs, 0:00 with Resume after it, Section II once started', {
    tag: ['@DEC-29', '@UI-BRK-09', '@UI-FLOW-07'],
  }, async ({ page, appUrl }) => {
    const u = await openAt(page, appUrl, record('break'), EPOCH, EPOCH + 4 * MINUTE);
    await expect(u.digits).toHaveText('6:00');
    await reloadAt(page, EPOCH + 4 * MINUTE + 10_000);
    await checkRequirement('DEC-29', async () => {
      await expect(u.digits).toHaveText('5:50');
      await expect(u.skip).toBeVisible();
    });
    await reloadAt(page, BREAK_END + 2 * MINUTE);
    await checkRequirement('UI-BRK-09', async () => {
      await expect(u.digits).toHaveText('0:00');
      await expect(u.resume).toBeVisible();
      await flush(page);
      expect((await storedRecord(page, ID))!.attempt!.sections.II.status).toBe('notStarted');
    });
    const pressed = await pageNow(page);
    await u.resume.click();
    await expectSectionIIFrom(page, pressed, false);
    await reloadAt(page, pressed + MINUTE, '.ExamFrame');
    await checkRequirement('UI-FLOW-07', async () => {
      await expect(u.title).toHaveText(text.sectionII);
      await expect(u.timer).toHaveText(`${PACK.section2.minutes - 1}:00`);
      await expect(u.screen).toHaveCount(0);
    });
  });
});

test('after Section II starts, neither the browser\'s back action nor any control shows a Section I question', {
  tag: ['@UI-FLOW-17', '@UI-BRK-08'],
}, async ({ page, appUrl }) => {
  await seedSitting(page, record('break'), EPOCH, 'installed');
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  const u = ui(page);
  await expect(u.screen).toBeVisible();
  const entries = await page.evaluate(() => history.length);
  await u.skip.click();
  await expect(u.title).toHaveText(text.sectionII);
  await checkRequirement('UI-FLOW-17', async () => {
    expect(await page.evaluate(() => history.length), 'the app adds no history entries').toBe(entries);
    // Every in-app control: Next walks the five parts to Section II's own review page (S9, #92) and Back walks back
    // to part A; nothing leads to a Section I question, Section I's review or the break.
    const stillSectionII = async () => {
      await expect(u.title).toHaveText(text.sectionII);
      await expect(u.question).toHaveCount(0);
      await expect(page.locator('.ReviewPage:not(.ReviewPage--parts)')).toHaveCount(0);
      await expect(u.screen).toHaveCount(0);
    };
    for (let step = 0; step < 12 && !(await u.review.count()); step += 1) { await u.next.click(); await stillSectionII(); }
    await expect(u.review).toHaveClass(/ReviewPage--parts/);
    for (let step = 0; step < 12 && await u.back.count(); step += 1) { await u.back.click(); await stillSectionII(); }
    await expect(u.back).toHaveCount(0);
    // The browser's back action leaves the app rather than reopening an earlier screen; coming forward again restores
    // Section II from storage.
    await page.goBack().catch(() => null);
    await expect(u.question).toHaveCount(0);
    await expect(u.review).toHaveCount(0);
    await page.goForward().catch(() => null);
    if (!(await page.url()).startsWith(appUrl)) await page.goto(appUrl);
    if (!await u.frame.isVisible()) await resumeFromHome(page, ID);
    await expect(u.frame).toBeVisible();
    await expect(u.title).toHaveText(text.sectionII);
    await expect(u.question).toHaveCount(0);
    await expect(u.screen).toHaveCount(0);
    const saved = (await storedRecord(page, ID))!;
    expect(saved.phase).toMatchObject({ kind: 'question', section: 'II' });
    expect(saved.attempt!.sections.I.status).toBe('ended');
  });
});

for (const viewport of VIEWPORTS) {
  test(`the break screen fits ${viewport.width}×${viewport.height}`, { tag: ['@UI-BRK-01', '@UI-BRK-03'] }, async ({ page, appUrl, shot }) => {
    await page.setViewportSize(viewport);
    await seedSitting(page, record('break'), EPOCH);
    await page.goto(appUrl);
    await resumeFromHome(page, ID);
    const u = ui(page);
    await expect(u.screen).toBeVisible();
    await page.evaluate(() => document.fonts.ready);
    await page.mouse.move(viewport.width - 4, 4);
    await expectNoHorizontalOverflow(page);
    await checkRequirement('UI-BRK-01', async () => {
      const [box, name, control, group] = [await measure(u.box), await measure(u.name), await measure(u.control), await measure(page.locator('.BreakScreen__group'))];
      expect(box.x).toBeGreaterThan(0);
      expect(group.x).toBeGreaterThan(box.x + box.width);
      expect(group.x + group.width).toBeLessThanOrEqual(viewport.width);
      expect(name.x).toBeLessThan(box.x);
      expect(name.y + name.height).toBeLessThanOrEqual(viewport.height);
      expect(await u.screen.evaluate(screen => screen.scrollTop)).toBe(0);
      expect(control.y).toBeGreaterThanOrEqual(0);
      expect(control.y + control.height).toBeLessThanOrEqual(viewport.height);
      await expect(u.skip).toBeInViewport({ ratio: 1 });
      expect(control.width).toBeGreaterThan(0);
    });
    await shot(`break-${viewport.width}x${viewport.height}`, 'viewport');
    if (viewport.width === 960) {
      await observe(page, BREAK_END);
      await checkRequirement('UI-BRK-09', async () => {
        await expect(u.resume).toBeInViewport({ ratio: 1 });
        expect(await u.screen.evaluate(screen => screen.scrollTop)).toBe(0);
      });
      await shot('break-ended-960x540', 'viewport');
    }
  });
}
