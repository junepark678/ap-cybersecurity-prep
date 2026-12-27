import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { measure } from './harness.ts';
import { breakStore, buildHarness, button, expectFits, openTrainer, primary, records, setHidden, settle, SIZES, still, title } from './support/trainer-page.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { reasonText, setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * Focus sessions (#533), over the real log, model, set controller and packs in the browser's storage, so a reload is
 * what closing the app is. The quick checks are the sheets' own; the test names what the picker finds after them.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

/** The first skill that is proposed, its sheet and the two quick checks on it. */
const SKILL = 'cy-1-1', SKILL_TITLE = 'Understanding Social Engineering', SHEET = 'Spotting pressure', CHECKS = ['x-fxtrainer-001', 'x-fxtrainer-002'];
const SECOND = 'sat-rw-i-01', SECOND_TITLE = 'Central Ideas and Details', SECOND_SHEET = 'Main idea';
/** What the picker finds once the quick checks of one sheet are answered. */
const AFTER = ['x-fxtrainer-003', 'x-fxtrainer-004', 'x-fxtrainer-005', 'x-fxtrainer-006'];
const ASK = `ask=${[...CHECKS, ...AFTER]}&why=weak`;
const MINUTE = 60_000;

let harness: string;
test.beforeAll(async () => { harness = await buildHarness(); });

const question = (page: Page, n: number) => title(page, fill(setText.question, { n }));
/** The end of a session is the page that every set ends with (#535). */
const ending = (page: Page, right: number, count: number) => title(page, fill(skillsText.result, { right, count }));
const clock = (page: Page) => page.getByRole('timer', { name: sheetText.timeLeft });
const pause = (page: Page) => button(page, sheetText.pause);
const skill = (page: Page, name: string) => page.getByRole('checkbox', { name: new RegExp(`^${name}`) });
/** Taps the row, which holds more than the box. */
const choose = (page: Page, name: string) => page.locator('.FocusSkill').filter({ hasText: name }).click();
const resume = (page: Page) => button(page, /^Continue/).click();
const toChecks = (page: Page) => button(page, fill(sheetText.goToChecks, { count: 2 }));
/** A tap in the first moment of a page was meant for the one before, and does nothing. */
const goToChecks = async (page: Page) => { await settle(page); await toChecks(page).click(); };
const stop = async (page: Page) => { await settle(page); await button(page, sheetText.stop).click(); };
const addMinutes = async (page: Page) => { await settle(page); await button(page, fill(sheetText.addMinutes, { minutes: 5 })).click(); };

async function setup(page: Page) {
  await button(page, 'Sheets').click();
  await button(page, sheetText.session).click();
  await expect(title(page, sheetText.session)).toBeFocused();
}
async function begin(page: Page, minutes = 15) {
  await setup(page);
  if (minutes !== 15) await page.getByRole('radio', { name: `${minutes} min` }).check({ force: true });
  await button(page, new RegExp(`^${fill(sheetText.startNamed, { minutes })}`)).click();
  await expect(title(page, SHEET)).toBeFocused();
  await expect(page.locator('.Sheet')).toBeVisible();
}
/** Answers the question on screen with "I don't know" and goes on. */
async function answer(page: Page) {
  await settle(page);
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
}
async function goOn(page: Page) {
  await settle(page);
  await primary(page).click();
}
/** Lets that many minutes go by with the session on screen, a few at a time: no single step of the clock counts for more. */
async function pass(page: Page, minutes: number) {
  for (let left = minutes; left > 0; left -= 4) { await page.clock.fastForward(Math.min(4, left) * MINUTE); await page.clock.runFor(1100); }
}
const now = (page: Page) => page.evaluate(() => Date.now());
const seconds = async (page: Page) => { const [minutes, rest] = (await clock(page).textContent())!.split(':').map(Number); return minutes * 60 + rest; };

/** A session shows its own page alone: no navigation, no streak, no word about syncing or anything else. */
async function expectAlone(page: Page) {
  await expect(page.getByRole('navigation')).toHaveCount(0);
  await expect(button(page, trainerText.settings)).toHaveCount(0);
  await expect(page.locator('.TrainerNotice')).toHaveCount(0);
  await expect(page.locator('.Trainer')).not.toContainText(/streak|sync/i);
}

for (const [width, height] of SIZES) {
  test(`every state of a focus session fits ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(150_000);
    await page.setViewportSize({ width, height });
    await page.clock.install();
    const picture = async (name: string) => { await still(page); await expectFits(page); await shot(`${name}-${width}x${height}`, 'viewport'); };

    await openTrainer(page, appUrl, harness, `all&${ASK}`);
    await setup(page);
    await picture('01-setup');
    await choose(page, SECOND_TITLE);
    await picture('02-two-skills');
    await page.getByRole('searchbox', { name: sheetText.findSkill }).fill('linear');
    await picture('03-found');
    await page.getByRole('searchbox', { name: sheetText.findSkill }).fill('');
    await choose(page, SECOND_TITLE);
    await choose(page, SKILL_TITLE);
    await picture('04-none-chosen');
    await choose(page, SKILL_TITLE);
    await page.evaluate(() => { window.trainerSet!.packFails = true; });
    await button(page, /^Start 15 minutes/).click();
    await expect(page.getByText(sheetText.startFailed)).toBeVisible();
    await picture('05-not-started');
    await page.evaluate(() => { window.trainerSet!.packFails = false; });
    await button(page, trainerText.tryAgain).click();

    await expect(title(page, SHEET)).toBeFocused();
    await expect(page.locator('.Sheet')).toBeVisible();
    await picture('06-sheet');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
    await picture('07-end-of-sheet');
    await goToChecks(page);
    await expect(page.locator('[data-option]').first()).toBeVisible();
    await picture('08-quick-check');
    await button(page, sheetText.hideClock).click();
    await picture('09-clock-hidden');
    await button(page, sheetText.showClock).click();
    await pause(page).click();
    await picture('10-paused');
    await button(page, sheetText.goOn).click();
    await settle(page);
    await page.locator('[data-option="d"]').click();
    await breakStore(page, 'no-space');
    await button(page, setText.check).click();
    await expect(page.getByText(setText.unsaved)).toBeVisible();
    await picture('11-not-saved');
    await breakStore(page, null);
    await button(page, trainerText.tryAgain).click();
    await expect(page.getByText(setText.unsaved)).toHaveCount(0);
    await picture('12-answered');
    await button(page, setText.trap).click();
    await expect(page.locator('.SheetTrap--yours')).toBeFocused();
    await picture('13-trap');
    await button(page, sheetText.toQuestion).click();
    await goOn(page);
    await answer(page);
    await goOn(page);
    await expect(question(page, 3)).toBeVisible();
    await expect(page.locator('.TrainerSet__reason'), 'a question the picker found says why').toHaveText(reasonText.weak);
    await picture('14-question');
    await pass(page, 16);
    await expect(clock(page)).toHaveText('0:00');
    await answer(page);
    await goOn(page);
    await expect(title(page, sheetText.timeUp)).toBeFocused();
    await picture('15-time-up');
    await breakStore(page, 'no-space');
    await stop(page);
    await expect(page.getByText(setText.unsavedEnd)).toBeVisible();
    await expect(ending(page, 0, 3)).toBeFocused();
    await picture('16-end-not-saved');
    await breakStore(page, null);
    await button(page, trainerText.tryAgain).click();
    await expect(page.getByText(setText.unsavedEnd)).toHaveCount(0);
    await picture('17-finished');
    await button(page, skillsText.done).click();
    await expect(title(page, trainerText.sheets)).toBeFocused();
  });
}

test('a session goes from sheet to quick checks for each skill, then to questions, then to a short end', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await openTrainer(page, appUrl, harness, `ask=-,-,-,-,${AFTER[0]}&why=chosen`);
  await setup(page);
  await expect(skill(page, SKILL_TITLE), 'one skill is chosen already').toBeChecked();
  await choose(page, SECOND_TITLE);
  for (const other of await page.getByRole('checkbox', { checked: false }).all()) await expect(other, 'two are the most').toBeDisabled();
  await page.getByRole('radio', { name: '25 min' }).check({ force: true });
  await button(page, /^Start 25 minutes/).click();

  await expect(title(page, SHEET)).toBeFocused();
  await expect(clock(page)).toHaveText(/^(25:00|24:5\d)$/);
  await expectAlone(page);
  await goToChecks(page);
  for (const n of [1, 2]) { await expect(question(page, n)).toBeFocused(); await expectAlone(page); await answer(page); await expectAlone(page); await goOn(page); }
  await expect(title(page, SECOND_SHEET)).toBeFocused();
  await expectAlone(page);
  await goToChecks(page);
  for (const n of [3, 4]) { await expect(question(page, n)).toBeFocused(); await answer(page); await goOn(page); }
  await expect(question(page, 5)).toBeFocused();
  await settle(page);
  await page.locator('[data-option]').first().click();
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerExplanation')).toBeAttached();
  await expect(primary(page)).toHaveText(setText.finish);
  await goOn(page);
  const answers = await records(page, 'answer'), [start] = await records(page, 'set_start');
  await expect(ending(page, answers.filter(({ ok }) => ok).length, 5)).toBeFocused();
  expect(start).toMatchObject({ mode: 'focus', minutes: 25, program: null, skills: [SKILL, SECOND] });
  expect(answers.map(({ item }) => item)).toEqual([...CHECKS, 'x-fxtrainer-037', 'x-fxtrainer-038', AFTER[0]]);
  expect(answers.every(({ set, why }) => set === start.set && why === 'chosen'), 'one set, one log').toBe(true);
  expect(await records(page, 'set_start')).toHaveLength(1);
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ set: start.set, reason: 'done' })]);
  await button(page, skillsText.done).click();
  await expect(title(page, trainerText.sheets)).toBeFocused();
  await expect(page.getByRole('navigation')).toBeVisible();
});

test('nothing but “not saved” interrupts a session, and it cannot be paused away', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, ASK);
  await begin(page);
  await goToChecks(page);
  await settle(page);
  await breakStore(page, 'no-space');
  await button(page, setText.dontKnow).click();
  await expect(page.getByRole('alert')).toContainText(setText.unsaved);
  await expect(page.locator('.TrainerNotice')).toHaveCount(1);
  await expect(page.getByRole('navigation')).toHaveCount(0);
  await expect(pause(page)).toHaveAttribute('aria-disabled', 'true');
  await pause(page).click({ force: true });
  await expect(page.getByRole('alert')).toContainText(setText.unsaved);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog', { name: setText.leaveUnsaved })).toBeVisible();
  await page.getByRole('dialog').getByRole('button', { name: setText.stay }).last().click();
  await breakStore(page, null);
  await button(page, trainerText.tryAgain).click();
  await expectAlone(page);
  await expect(pause(page)).not.toHaveAttribute('aria-disabled', 'true');
  expect(await records(page, 'answer')).toHaveLength(1);
});

test('the clock stands while the app is hidden or the session is paused, and the time recorded is the active time', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.clock.install();
  await openTrainer(page, appUrl, harness, ASK);
  await begin(page);
  const started = (await records(page, 'set_start'))[0].t;
  let away = 0;
  const leaveFor = async (ms: number, go: () => Promise<unknown>, comeBack: () => Promise<unknown>) => {
    await go();
    const left = await now(page);
    await page.clock.fastForward(ms);
    away += await now(page) - left;
    await comeBack();
  };

  // On the sheet.
  await pass(page, 2);
  const before = await seconds(page);
  await leaveFor(20 * MINUTE, () => setHidden(page, true), () => setHidden(page, false));
  expect(before - await seconds(page), 'twenty minutes away cost nothing').toBeLessThanOrEqual(3);
  await page.clock.fastForward(30_000);
  await expect.poll(async () => before - await seconds(page), 'and it goes on').toBeGreaterThanOrEqual(30);

  // On a question, paused, and hidden while paused.
  await goToChecks(page);
  await expect(question(page, 1)).toBeFocused();
  const asked = await now(page), awayBefore = away;
  await page.clock.fastForward(40_000);
  await leaveFor(7 * MINUTE, async () => { await pause(page).click(); await expect(title(page, sheetText.paused)).toBeFocused(); await setHidden(page, true); },
    async () => { await setHidden(page, false); await page.clock.fastForward(1000); away += 1000; await button(page, sheetText.goOn).click(); });
  await expect(question(page, 1)).toBeFocused();
  await settle(page);
  const answered = await now(page);
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  const [first] = await records(page, 'answer');
  expect(Math.abs(first.ms - (answered - asked - (away - awayBefore))), 'the time of the question').toBeLessThan(2000);

  await goOn(page);
  await answer(page);
  await goOn(page);
  await expect(question(page, 3)).toBeFocused();
  await settle(page);
  // Reading about the trap of a question is time in the session as well, but not while the app is hidden.
  await page.locator('[data-option="d"]').click();
  await button(page, setText.check).click();
  await button(page, setText.trap).click();
  await expect(page.locator('.SheetTrap--yours')).toBeFocused();
  await settle(page);
  await page.clock.fastForward(2 * MINUTE);
  await leaveFor(9 * MINUTE, () => setHidden(page, true), () => setHidden(page, false));
  await button(page, sheetText.toQuestion).click();
  await pass(page, 12);
  await goOn(page);
  // The time was up only after the check, so one more question comes first.
  await expect(question(page, 4)).toBeVisible();
  await answer(page);
  await goOn(page);
  await expect(title(page, sheetText.timeUp)).toBeFocused();
  const stopped = await now(page);
  await page.clock.fastForward(4 * MINUTE);
  await stop(page);
  await expect(ending(page, 0, 4)).toBeFocused();
  const [end] = await records(page, 'set_end');
  test.info().annotations.push({ type: 'active time', description: `recorded ${end.ms} ms, active ${stopped - started - away} ms` });
  expect(Math.abs(end.ms - (stopped - started - away)), 'the time of the session').toBeLessThan(2000);
  expect(end.reason).toBe('time');
});

test('the last question can be finished after the time ran out, and then the learner stops or adds five minutes', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.clock.install();
  await openTrainer(page, appUrl, harness, ASK);
  await begin(page);
  await goToChecks(page);
  for (const n of [1, 2]) { await expect(question(page, n)).toBeFocused(); await answer(page); await goOn(page); }
  await expect(question(page, 3)).toBeFocused();
  await pass(page, 16);
  await expect(clock(page)).toHaveText('0:00');
  await expect(question(page, 3), 'the question stays').toBeVisible();
  await settle(page);
  await page.locator('[data-option="a"]').click();
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerExplanation')).toBeAttached();
  await expect(primary(page)).toHaveText(setText.next);
  await goOn(page);

  await expect(title(page, sheetText.timeUp)).toBeFocused();
  await expectAlone(page);
  await addMinutes(page);
  await expect(question(page, 4)).toBeFocused();
  await expect(clock(page)).toHaveText(/^(5:00|4:5\d)$/);
  await pass(page, 3);
  await answer(page);
  await goOn(page);
  await expect(question(page, 5), 'three of the five minutes are gone').toBeFocused();
  await pass(page, 3);
  await answer(page);
  await goOn(page);
  await expect(title(page, sheetText.timeUp), 'it asks again').toBeFocused();
  await stop(page);
  await expect(title(page, /^\d of 5 right$/)).toBeFocused();
  expect(await records(page, 'answer')).toHaveLength(5);
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'time' })]);
});

test('a second tap on Next does not choose for the learner, when the time is up or a sheet follows', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await page.clock.install();
  /** Two taps on the same spot, faster than anyone reads. */
  const tapTwice = async () => {
    await settle(page);
    await primary(page).scrollIntoViewIfNeeded();
    const { x, y, width, height } = (await primary(page).boundingBox())!;
    await page.mouse.dblclick(x + width / 2, y + height / 2, { delay: 40 });
    await settle(page);
  };
  await openTrainer(page, appUrl, harness, ASK);
  await setup(page);
  await choose(page, SECOND_TITLE);
  await button(page, /^Start 15 minutes/).click();
  await expect(title(page, SHEET)).toBeFocused();
  await goToChecks(page);
  await answer(page);
  await goOn(page);
  await answer(page);
  await tapTwice();
  await expect(title(page, SECOND_SHEET), 'the sheet is not skipped').toBeVisible();
  await goToChecks(page);
  await pass(page, 16);
  await answer(page);
  await tapTwice();
  await expect(title(page, sheetText.timeUp), 'the question stays').toBeVisible();
  expect(await records(page, 'set_end')).toEqual([]);
  await addMinutes(page);
  await expect(question(page, 4)).toBeFocused();
});

test('on a sheet the clock and the pause stay in view where there is room, and it opens at its top', async ({ page, appUrl }) => {
  test.setTimeout(90_000);
  for (const [width, height, size, stays] of [[360, 640, '100%', true], [412, 915, '100%', true], [915, 412, '100%', true], [1440, 900, '100%', true], [412, 915, '130%', true],
    [320, 640, '200%', false], [640, 300, '100%', false]] as const) {
    await test.step(`${width}x${height} at ${size}`, async () => {
      await page.setViewportSize({ width, height });
      await openTrainer(page, appUrl, harness, ASK);
      await page.evaluate(value => { document.documentElement.style.fontSize = value; localStorage.clear(); }, size);
      // Read before, on its own and to the end.
      await button(page, 'Sheets').click();
      await page.locator('.SheetRow').filter({ hasText: SKILL_TITLE }).click();
      await button(page, sheetText.allSteps).click();
      const toEnd = () => page.locator('.TrainerPage').evaluate(element => { element.scrollTo({ top: element.scrollHeight, behavior: 'instant' }); return element.scrollTop; });
      await toEnd();
      await still(page);
      await button(page, skillsText.back).click();
      await button(page, sheetText.session).click();
      await button(page, /^Start 15 minutes/).click();
      await expect(title(page, SHEET)).toBeFocused();
      await expect(page.locator('.Sheet')).toBeVisible();
      await still(page);
      const scrolled = () => page.locator('.TrainerPage').evaluate(element => element.scrollTop);
      expect(await scrolled(), 'a session opens its sheet at the top').toBe(0);

      const end = await toEnd(), header = page.locator('.TrainerPage__header');
      await still(page);
      if (stays) {
        await expect(clock(page)).toBeInViewport({ ratio: 1 });
        await expect(pause(page)).toBeInViewport({ ratio: 1 });
        expect((await measure(header)).height, 'a fifth of the height at most').toBeLessThanOrEqual(height / 5);
        // What takes focus is not under it.
        for (const step of (await page.locator('.SheetSteps > li').all()).reverse()) {
          await step.evaluate(element => element.focus());
          await still(page);
          const { y, height: tall } = await measure(header);
          expect((await measure(step)).y).toBeGreaterThanOrEqual(y + tall - 1);
        }
        await toEnd();
        await still(page);
      } else if (end > 0) await expect(header).not.toBeInViewport({ ratio: 0.5 });
      // Pausing keeps the place.
      await pause(page).click();
      await button(page, sheetText.goOn).click();
      await expect(title(page, SHEET)).toBeFocused();
      await still(page);
      if (stays) expect(Math.abs(await scrolled() - end)).toBeLessThanOrEqual(1);
    });
  }
});

test('a session interrupted by closing the app goes on at the same stage, with its time', async ({ page, appUrl }) => {
  test.setTimeout(90_000);
  await page.clock.install();
  await openTrainer(page, appUrl, harness, ASK);
  await begin(page);
  await pass(page, 3);
  await expect.poll(() => seconds(page)).toBeLessThanOrEqual(12 * 60);
  /** Closes the app without a word to it, and opens it an hour later. */
  const reopen = async () => {
    const left = await clock(page).count() ? await seconds(page) : null;
    // What the app does on its own every ten seconds of counted time.
    await page.reload();
    await page.clock.fastForward(60 * MINUTE);
    await resume(page);
    return left;
  };

  let left = await reopen();
  await expect(title(page, SHEET), 'on the sheet').toBeFocused();
  await expectAlone(page);
  expect(Math.abs(await seconds(page) - left!)).toBeLessThanOrEqual(12);

  await goToChecks(page);
  await expect(question(page, 1)).toBeFocused();
  await page.locator('[data-option="b"]').click();
  await expect(page.locator('[data-option="b"]')).toHaveAttribute('aria-checked', 'true');
  left = await reopen();
  await expect(question(page, 1), 'on the question, with what was chosen').toBeFocused();
  await expect(page.locator('[data-option="b"]')).toHaveAttribute('aria-checked', 'true');
  expect(Math.abs(await seconds(page) - left!)).toBeLessThanOrEqual(12);

  await pause(page).click();
  await button(page, sheetText.leave).click();
  await expect(title(page, trainerText.area)).toBeFocused();
  await resume(page);
  await expect(question(page, 1), 'after Leave as well').toBeFocused();
  await settle(page);
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  await reopen();
  await expect(question(page, 2), 'an answered question is behind it').toBeFocused();
  expect(await records(page, 'answer')).toHaveLength(1);

  await answer(page);
  await goOn(page);
  await expect(question(page, 3)).toBeFocused();
  await pass(page, 16);
  await answer(page);
  await goOn(page);
  await expect(title(page, sheetText.timeUp)).toBeFocused();
  await reopen();
  await expect(title(page, sheetText.timeUp), 'at the choice').toBeFocused();
  await addMinutes(page);
  await expect(question(page, 4)).toBeFocused();
  await button(page, sheetText.hideClock).click();
  await expect(clock(page)).toHaveCount(0);
  await reopen();
  await expect(question(page, 4), 'and in the added minutes').toBeFocused();
  await expect(clock(page), 'a clock that was put away stays away').toHaveCount(0);
  await button(page, sheetText.showClock).click();
  expect(await seconds(page)).toBeGreaterThan(4 * 60 + 30);
  expect(await records(page, 'set_start')).toHaveLength(1);

  // Stopping after a restart at the choice is an end on time.
  await pass(page, 6);
  await answer(page);
  await goOn(page);
  await expect(title(page, sheetText.timeUp)).toBeFocused();
  await reopen();
  await expect(title(page, sheetText.timeUp)).toBeFocused();
  await stop(page);
  await expect.poll(() => records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'time' })]);
});

test('the sheet keeps its steps through the session, and a trap leads there and back', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openTrainer(page, appUrl, harness, ASK);
  await begin(page);
  await button(page, sheetText.allSteps).click();
  const shown = await page.locator('.SheetSteps > li').count();
  await goToChecks(page);
  await settle(page);
  await page.locator('[data-option="d"]').click();
  await button(page, setText.check).click();
  await button(page, setText.trap).click();
  const trap = page.locator('[data-trap="known-name"]');
  await expect(trap).toBeFocused();
  await expect(trap).toBeInViewport({ ratio: 1 });
  await expect(page.locator('.SheetSteps > li')).toHaveCount(shown);
  await expectAlone(page);
  await button(page, sheetText.toQuestion).click();
  await expect(question(page, 1)).toBeVisible();
  await expect(clock(page)).toBeVisible();
  await expect(page.locator('.TrainerVerdict')).toBeInViewport({ ratio: 0.9 });
});

test('the clock can be put away for the whole session, and everything works by keyboard', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, ASK);
  await button(page, 'Sheets').focus();
  await page.keyboard.press('Enter');
  await button(page, sheetText.session).focus();
  await page.keyboard.press('Enter');
  await skill(page, SECOND_TITLE).focus();
  await page.keyboard.press('Space');
  await expect(skill(page, SECOND_TITLE)).toBeChecked();
  await button(page, /^Start 15 minutes/).focus();
  await page.keyboard.press('Enter');
  await expect(title(page, SHEET)).toBeFocused();
  await button(page, sheetText.hideClock).focus();
  await page.keyboard.press('Enter');
  await expect(clock(page)).toHaveCount(0);
  await expect(button(page, sheetText.showClock)).toBeFocused();
  await settle(page);
  await toChecks(page).focus();
  await page.keyboard.press('Enter');
  await expect(question(page, 1)).toBeFocused();
  await expect(button(page, sheetText.showClock), 'it stays away').toBeVisible();
  await settle(page);
  await page.keyboard.press('1');
  await page.keyboard.press('Enter');
  await expect(page.locator('.TrainerExplanation')).toBeAttached();
  await settle(page);
  await page.keyboard.press('Enter');
  await expect(question(page, 2)).toBeFocused();
  await pause(page).focus();
  await page.keyboard.press('Enter');
  await expect(title(page, sheetText.paused)).toBeFocused();
  await page.keyboard.press('1');
  await button(page, sheetText.goOn).focus();
  await page.keyboard.press('Enter');
  await expect(question(page, 2)).toBeFocused();
  await expect(page.locator('[data-option][aria-checked="true"]'), 'no key reaches the question behind the pause').toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(title(page, trainerText.sheets)).toBeVisible();
});

test('a session fits 320 px with text at 200%, and a phone on its side', async ({ page, appUrl, shot }) => {
  test.setTimeout(60_000);
  for (const [width, height, size] of [[320, 640, '200%'], [915, 412, '100%']] as const) {
    await page.setViewportSize({ width, height });
    await openTrainer(page, appUrl, harness, `all&${ASK}`);
    await page.evaluate(value => { document.documentElement.style.fontSize = value; }, size);
    const picture = async (name: string) => { await still(page); await expectFits(page); await shot(`${name}-${width}`, 'viewport'); };
    await setup(page);
    await picture('narrow-setup');
    await button(page, /^Start 15 minutes/).click();
    await expect(page.locator('.Sheet')).toBeVisible();
    await picture('narrow-sheet');
    expect((await measure(page.locator('.TrainerPage__header'))).height, 'the heading leaves room to read').toBeLessThan(height / 2);
    await goToChecks(page);
    await expect(page.locator('[data-option]').first()).toBeVisible();
    await picture('narrow-question');
    await pause(page).click();
    await picture('narrow-paused');
    await button(page, sheetText.leave).click();
    await expect(title(page, trainerText.sheets)).toBeVisible();
  }
});
