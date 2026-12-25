import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { measure } from './harness.ts';
import { breakStore, buildHarness, button, expectFits, openTrainer, primary, records, settle, SIZES, still, strength, title } from './support/trainer-page.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * The focus sheets (#533), over the real log, model and packs in the browser's storage. The test names the questions
 * that the picker would find; the quick checks are the sheet's own. The last test runs the built page as it is.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

/** The sheet of `bc-u3-chain`, its row in the list and its quick checks. */
const CHAIN = 'Chain rule', CHAIN_SKILL = 'bc-u3-chain', NUMERIC = 'x-fxtrainer-019', SINE = 'x-fxtrainer-020';
const WIDE = 'Implicit differentiation', PASSAGE = 'x-fxtrainer-037';
const NO_PROGRAMS = { type: 'prefs' as const, programs: { cy: { on: false, exam: null }, bc: { on: false, exam: null }, 'sat-rw': { on: false, exam: null }, 'sat-math': { on: false, exam: null } }, minutes: 5, stars: [] };

let harness: string;
test.beforeAll(async () => { harness = await buildHarness(); });

const row = (page: Page, name: string) => page.locator('.SheetRow').filter({ hasText: new RegExp(`^${name}`) });
const search = (page: Page) => page.getByRole('searchbox', { name: sheetText.search });
const list = (page: Page) => button(page, 'Sheets').click();
const back = (page: Page) => button(page, skillsText.back);
const step = (page: Page, n: number) => page.locator('.SheetSteps > li').nth(n - 1);
const scrolled = (page: Page) => page.locator('.TrainerPage').evaluate(element => element.scrollTop);
const showTop = (page: Page, selector: string) => page.locator(selector).first().evaluate(element => element.scrollIntoView({ block: 'start', behavior: 'instant' }));

async function openSheet(page: Page, name = CHAIN) {
  await list(page);
  await row(page, name).click();
  await expect(page.locator('.Sheet')).toBeVisible();
}

for (const [width, height] of SIZES) {
  test(`every state of the sheets fits ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    const picture = async (name: string) => { await still(page); await expectFits(page); await shot(`${name}-${width}x${height}`, 'viewport'); };

    await openTrainer(page, appUrl, harness, `ask=${PASSAGE}`);
    await list(page);
    await picture('01-list');
    await search(page).fill('rule');
    await expect(row(page, CHAIN)).toBeVisible();
    await picture('02-found');
    await search(page).fill('photosynthesis');
    await expect(page.getByText(fill(sheetText.noMatch, { query: 'photosynthesis' }))).toBeVisible();
    await picture('03-nothing-found');
    await search(page).fill('');

    await openSheet(page);
    await picture('04-sheet');
    await button(page, sheetText.firstStep).click();
    await picture('05-first-step');
    await button(page, fill(sheetText.nextStep, { n: 2, count: 2 })).click();
    await picture('06-all-steps');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
    await picture('07-end-of-sheet');
    await breakStore(page, 'no-space');
    await button(page, skillsText.practise).click();
    await expect(page.getByText(sheetText.startFailed)).toBeVisible();
    await picture('08-not-started');
    await breakStore(page, null);
    await button(page, trainerText.tryAgain).click();
    await expect(title(page, fill(setText.question, { n: 1 }))).toBeVisible();
    await settle(page);
    await page.locator('[data-option="b"]').click();
    await button(page, setText.check).click();
    await button(page, setText.trap).click();
    await expect(page.locator('.SheetTrap--yours')).toBeFocused();
    await picture('09-trap');

    await openTrainer(page, appUrl, harness, `all&ask=${PASSAGE}`);
    await list(page);
    await expect(page.locator('.SheetRow')).toHaveCount(128);
    await picture('10-list-of-128');
    await page.getByRole('radio', { name: 'Math' }).check({ force: true });
    await picture('11-one-program');
    await page.getByRole('radio', { name: skillsText.allPrograms, exact: true }).check({ force: true });
    await search(page).fill('evaluating');
    await expect(row(page, 'Evaluating statistical claims')).toBeVisible();
    await picture('12-found-in-128');
    await row(page, 'Evaluating statistical claims').click();
    await expect(page.getByText(sheetText.missing)).toBeVisible();
    await picture('13-missing');
    await back(page).click();
    await search(page).fill('');
    await page.evaluate(() => { window.trainerSet!.packDelay = 60_000; });
    await row(page, CHAIN).click();
    await expect(page.getByText(sheetText.loading)).toBeVisible();
    await picture('14-loading');
    await back(page).click();
    await page.evaluate(() => { window.trainerSet!.packDelay = 0; window.trainerSet!.packFails = true; });
    await row(page, CHAIN).click();
    await expect(page.getByText(sheetText.loadFailed)).toBeVisible();
    await picture('15-not-loaded');
    await page.evaluate(() => { window.trainerSet!.packFails = false; });
    await button(page, trainerText.tryAgain).click();
    await expect(page.locator('.Sheet')).toBeVisible();
    await back(page).click();
    await page.evaluate(prefs => window.trainerRun!.log.append(prefs), NO_PROGRAMS);
    await expect(page.locator('.SheetRow')).toHaveCount(0);
    await picture('16-no-program');
  });
}

test('a sheet opens from the list, from Skills and from a wrong answer, and Back returns there', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openTrainer(page, appUrl, harness, `all&ask=${NUMERIC},${SINE}`);
  await list(page);
  await expect(title(page, trainerText.sheets)).toBeFocused();
  const target = row(page, CHAIN);
  await target.scrollIntoViewIfNeeded();
  await still(page);
  const place = await scrolled(page), at = await measure(target);
  expect(place, 'the row is far down a long list').toBeGreaterThan(1000);

  // From the list, and back by the button, by Escape and by the browser.
  for (const way of [() => back(page).click(), () => page.keyboard.press('Escape'), () => page.goBack()]) {
    await target.click();
    await expect(title(page, CHAIN)).toBeFocused();
    expect(await scrolled(page), 'a sheet opens at its top').toBe(0);
    await way();
    await expect(title(page, trainerText.sheets)).toBeVisible();
    await expect(target).toBeFocused();
    expect(await scrolled(page)).toBe(place);
    expect(await measure(target)).toEqual(at);
  }
  // What was searched for is still there too.
  await search(page).fill('chain');
  await target.click();
  await back(page).click();
  await expect(search(page)).toHaveValue('chain');
  await expect(target).toBeFocused();

  // From a skill's page.
  await button(page, 'Skills').click();
  const skillRow = page.locator('.SkillRow').filter({ hasText: CHAIN });
  await skillRow.click();
  await button(page, skillsText.sheet).click();
  await expect(title(page, CHAIN)).toBeFocused();
  await expect(page.locator('.Sheet')).toBeVisible();
  await back(page).click();
  await expect(button(page, skillsText.sheet)).toBeVisible();
  await back(page).click();
  await expect(skillRow, 'the list of skills is as it was left').toBeFocused();
  // Another destination ends the visit: the list of sheets begins at its top again.
  await list(page);
  await expect(search(page)).toHaveValue('');
  expect(await scrolled(page)).toBe(0);

  // From a wrong answer: at the trap it ran into, with nothing there that would start another set.
  await button(page, 'Start').click();
  await button(page, /^Start 5 minutes/).click();
  await settle(page);
  await page.getByLabel(setText.answer, { exact: true }).fill('1/4');
  await button(page, setText.check).click();
  for (const way of [() => button(page, sheetText.toQuestion).click(), () => page.keyboard.press('Escape'), () => back(page).click()]) {
    await button(page, setText.trap).click();
    await expect(title(page, CHAIN)).toBeVisible();
    const trap = page.locator('[data-trap="outer-only"]');
    await expect(trap).toBeFocused();
    await expect(trap).toBeInViewport({ ratio: 1 });
    await expect(trap).toContainText(sheetText.yourTrap);
    await expect(page.locator('.SheetTrap--yours')).toHaveCount(1);
    await expect(page.getByRole('navigation')).toHaveCount(0);
    await expect(button(page, skillsText.practise)).toHaveCount(0);
    await expect(button(page, /quick checks/)).toHaveCount(0);
    await way();
    await expect(title(page, fill(setText.question, { n: 1 }))).toBeVisible();
    await expect(page.locator('.TrainerVerdict')).toBeInViewport({ ratio: 0.9 });
  }
  expect(await records(page, 'answer'), 'going there and back answers nothing').toHaveLength(1);
  await settle(page);
  await primary(page).click();
  await expect(title(page, fill(setText.question, { n: 2 }))).toBeFocused();
});

test('steps come one at a time or all at once, and stay when the sheet is opened again', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await openTrainer(page, appUrl, harness, `ask=${NUMERIC}`);
  await openSheet(page);
  await expect(page.locator('.SheetSteps > li')).toHaveCount(0);
  await expect(page.locator('.SheetExample__answer')).toHaveCount(0);
  await button(page, sheetText.firstStep).click();
  await expect(page.locator('.SheetSteps > li')).toHaveCount(1);
  await expect(page.locator('.SheetExample__answer'), 'the answer waits for the last step').toHaveCount(0);
  const more = button(page, fill(sheetText.nextStep, { n: 2, count: 2 }));
  await still(page);
  await expect(step(page, 1)).toBeInViewport({ ratio: 1 });
  await expect(more, 'the next step is one tap away, without scrolling').toBeInViewport({ ratio: 1 });

  await back(page).click();
  await row(page, CHAIN).click();
  await expect(page.locator('.SheetSteps > li')).toHaveCount(1);
  await more.click();
  await expect(step(page, 2), 'the button is gone, so focus goes to what it showed').toBeFocused();
  await expect(page.locator('.SheetExample__answer')).toBeVisible();

  // Kept through a set as well, and where the reading was.
  await button(page, skillsText.practise).scrollIntoViewIfNeeded();
  await still(page);
  const end = await scrolled(page);
  await button(page, skillsText.practise).click();
  await expect(title(page, fill(setText.question, { n: 1 }))).toBeVisible();
  await button(page, setText.leave).click();
  await expect(title(page, CHAIN)).toBeFocused();
  await expect(page.locator('.SheetSteps > li')).toHaveCount(2);
  expect(await scrolled(page)).toBe(end);
  expect(await records(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'skill', skills: [CHAIN_SKILL], minutes: 5 })]);
});

test('the steps work by keyboard alone, and Show all shows every one', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, `ask=${NUMERIC}`);
  await button(page, 'Sheets').focus();
  await page.keyboard.press('Enter');
  await search(page).focus();
  await page.keyboard.type('chain');
  await page.keyboard.press('Tab');
  await expect(row(page, CHAIN)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(title(page, CHAIN)).toBeFocused();
  await button(page, sheetText.firstStep).focus();
  await page.keyboard.press('Enter');
  await expect(button(page, fill(sheetText.nextStep, { n: 2, count: 2 })), 'the same button goes on').toBeFocused();
  await page.keyboard.press('Space');
  await expect(step(page, 2)).toBeFocused();

  await page.keyboard.press('Escape');
  await expect(row(page, CHAIN)).toBeFocused();
  // Escape empties the search first, and only then leaves.
  await search(page).focus();
  await page.keyboard.press('Escape');
  await expect(search(page)).toHaveValue('');
  await expect(title(page, trainerText.sheets)).toBeVisible();
  await row(page, WIDE).click();
  await button(page, sheetText.allSteps).focus();
  await page.keyboard.press('Enter');
  await expect(step(page, 1), 'reading goes on at the first of them').toBeFocused();
  await expect(page.locator('.SheetExample__answer')).toBeVisible();
  await expect(button(page, sheetText.allSteps)).toHaveCount(0);
});

test.describe('by touch', () => {
  test.use({ hasTouch: true, viewport: { width: 412, height: 915 } });
  test('the steps, the traps and the way back answer to a tap', async ({ page, appUrl }) => {
    await openTrainer(page, appUrl, harness, `ask=${NUMERIC}`);
    await button(page, 'Sheets').tap();
    await row(page, CHAIN).tap();
    await button(page, sheetText.firstStep).tap();
    await expect(page.locator('.SheetSteps > li')).toHaveCount(1);
    await button(page, fill(sheetText.nextStep, { n: 2, count: 2 })).tap();
    await expect(page.locator('.SheetSteps > li')).toHaveCount(2);
    await back(page).tap();
    await row(page, WIDE).tap();
    await button(page, sheetText.allSteps).tap();
    await expect(page.locator('.SheetExample__answer')).toBeVisible();
    await back(page).tap();
    await row(page, CHAIN).tap();
    await expect(page.locator('.SheetSteps > li')).toHaveCount(2);
  });
});

test('quick checks are ordinary answers that move the strength of the skill, and lead back to the sheet', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, `ask=${PASSAGE}`);
  await openSheet(page);
  const before = await strength(page, CHAIN_SKILL);
  await button(page, fill(sheetText.answerChecks, { count: 2 })).click();
  await expect(title(page, fill(setText.question, { n: 1 }))).toBeFocused();
  await settle(page);
  await page.getByLabel(setText.answer, { exact: true }).fill('3/2');
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerVerdict')).toContainText(setText.right);
  const after = await strength(page, CHAIN_SKILL);
  expect(after).toBeGreaterThan(before);
  await settle(page);
  await primary(page).click();
  await expect(title(page, fill(setText.question, { n: 2 }))).toBeFocused();
  await settle(page);
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toContainText(setText.notKnown);
  expect(await strength(page, CHAIN_SKILL)).toBeLessThan(after);
  await expect(primary(page), 'after the sheet’s own questions there are no others').toHaveText(setText.finish);

  const [start] = await records(page, 'set_start');
  expect(start).toMatchObject({ mode: 'skill', skills: [CHAIN_SKILL] });
  expect(await records(page, 'answer')).toEqual([
    expect.objectContaining({ set: start.set, n: 1, item: NUMERIC, skill: CHAIN_SKILL, given: '3/2', ok: true, why: 'chosen' }),
    expect.objectContaining({ set: start.set, n: 2, item: SINE, skill: CHAIN_SKILL, given: null, ok: false, why: 'chosen' }),
  ]);
  await settle(page);
  await primary(page).click();
  await expect(title(page, fill(skillsText.result, { right: 1, count: 2 }))).toBeFocused();
  await button(page, skillsText.done).click();
  await expect(title(page, CHAIN)).toBeFocused();
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ set: start.set, reason: 'done' })]);
});

/** Opens the quick checks from the sheet. */
const checks = (page: Page, count: 1 | 2) => button(page, count === 1 ? sheetText.answerCheck : fill(sheetText.answerChecks, { count }));

test('quick checks begun again go on where they were, and wait an hour once they are answered', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.clock.install({ time: new Date('2026-12-25T10:00:00Z') });
  await openTrainer(page, appUrl, harness, `ask=${PASSAGE}`);
  await openSheet(page);
  const begin = page.locator('.Sheet__checks button');
  await begin.click();
  await settle(page);
  await page.getByLabel(setText.answer, { exact: true }).fill('3/2');
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerVerdict')).toContainText(setText.right);
  const once = await strength(page, CHAIN_SKILL);
  await page.keyboard.press('Escape');
  await expect(title(page, CHAIN)).toBeFocused();
  await expect(checks(page, 1), 'the one just answered is not offered again').toBeVisible();
  await begin.click();
  await expect(title(page, fill(setText.question, { n: 2 })), 'it goes on with the other one').toBeFocused();
  await page.keyboard.press('Escape');

  // Also when the app was closed in between.
  await page.reload();
  await openSheet(page);
  await begin.click();
  await expect(title(page, fill(setText.question, { n: 2 }))).toBeFocused();
  expect(await strength(page, CHAIN_SKILL), 'strength moved by one answer').toBe(once);
  await settle(page);
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  await settle(page);
  await primary(page).click();
  await button(page, skillsText.done).click();
  await expect(title(page, trainerText.area), 'a set continued after a restart was opened from the sheet').toHaveCount(0);
  await expect(title(page, CHAIN)).toBeFocused();
  expect((await records(page, 'answer')).map(({ item }) => item)).toEqual([NUMERIC, SINE]);
  expect(await records(page, 'set_start')).toHaveLength(1);

  // Answered: nothing to begin, and the way on is the questions of the skill.
  await expect(begin).toHaveCount(0);
  await expect(page.locator('.Sheet__checks')).toContainText(/They come back at 11:0\d\sAM\. Until then/);
  await expect(button(page, skillsText.practise)).toBeVisible();
  await page.clock.fastForward(61 * 60_000);
  await expect(checks(page, 2), 'an hour later they are back, with the sheet still open').toBeVisible();
  await begin.click();
  await expect(title(page, fill(setText.question, { n: 1 }))).toBeFocused();
  expect(await records(page, 'set_start')).toHaveLength(2);
});

test('a quick check that is hidden is not counted, and with none left there is no button for them', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, `ask=${PASSAGE}`);
  await openSheet(page);
  await expect(checks(page, 2)).toBeVisible();
  const hide = (item: string) => page.evaluate(id => window.trainerRun!.log.append({ type: 'flag', item: id, rev: 1, reason: 'hide', on: true }), item);
  await hide(NUMERIC);
  await expect(checks(page, 1)).toBeVisible();
  await hide(SINE);
  await expect(page.locator('.Sheet__checks')).toHaveCount(0);
  await expect(button(page, skillsText.practise)).toBeVisible();
});

test('reading a sheet to its end is recorded once, with the time it was on screen', async ({ page, appUrl }) => {
  await page.clock.install();
  await openTrainer(page, appUrl, harness, `ask=${NUMERIC}`);
  await page.setViewportSize({ width: 360, height: 640 });
  await openSheet(page);
  await settle(page);
  await page.clock.fastForward(60_000);
  await button(page, sheetText.allSteps).click();
  await page.waitForTimeout(100);
  expect(await records(page, 'sheet'), 'the end was not seen yet').toEqual([]);
  await showTop(page, '.Sheet__checks');
  await expect.poll(() => records(page, 'sheet')).toEqual([expect.objectContaining({ skill: CHAIN_SKILL, rev: 1 })]);
  const [{ ms }] = await records(page, 'sheet');
  expect(ms).toBeGreaterThanOrEqual(60_000);
  expect(ms).toBeLessThan(75_000);
  await back(page).click();
  await row(page, CHAIN).click();
  await expect(page.locator('.Sheet')).toBeVisible();
  await page.waitForTimeout(200);
  expect(await records(page, 'sheet')).toHaveLength(1);
});

test('a sheet reads well at 320 px with text at 200%, and a long formula scrolls inside its own box', async ({ page, appUrl, shot }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 320, height: 640 });
  await openTrainer(page, appUrl, harness, `ask=${NUMERIC}`);
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
  await list(page);
  await expectFits(page);
  await shot('320-list', 'viewport');
  await row(page, WIDE).click();
  await button(page, sheetText.allSteps).click();
  await still(page);
  await expectFits(page);
  expect(parseFloat(await page.locator('.Sheet__idea p').first().evaluate(element => getComputedStyle(element).fontSize)), 'the text did grow').toBeGreaterThanOrEqual(32);
  const boxes = page.locator('.Sheet .Math__scroll');
  // The key idea, the example, its first step and its answer.
  expect(await boxes.count()).toBeGreaterThanOrEqual(4);
  for (const box of await boxes.all()) {
    const size = await box.evaluate(element => { element.scrollLeft = 9999; return { over: element.scrollWidth - element.clientWidth, at: element.scrollLeft, right: element.getBoundingClientRect().right }; });
    expect(size.right).toBeLessThanOrEqual(320);
    if (size.over > 0) expect(size.at, 'its end can be reached').toBeGreaterThan(0);
  }
  for (const [name, selector] of [['idea', '.Sheet__idea'], ['steps', '.SheetSteps'], ['traps', '.Sheet__traps'], ['checks', '.Sheet__checks']] as const) {
    await showTop(page, selector);
    await expectFits(page);
    await shot(`320-${name}`, 'viewport');
  }
  // The reading is not squeezed by what stays on screen.
  await expect(button(page, skillsText.practise)).toBeVisible();
});

test('the longest title, forced colours and no motion leave a sheet and the list whole', async ({ page, appUrl, shot }) => {
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await page.setViewportSize({ width: 360, height: 640 });
  await openTrainer(page, appUrl, harness, `all&ask=${NUMERIC}`);
  await list(page);
  await expectFits(page);
  await shot('forced-colours-list', 'viewport');
  await openSheet(page);
  await button(page, sheetText.firstStep).click();
  await expectFits(page);
  await shot('forced-colours-sheet', 'viewport');
  await back(page).click();
  await row(page, 'Evaluating statistical claims').click();
  await expect(title(page, 'Evaluating statistical claims (observational studies and experiments)')).toBeVisible();
  await expectFits(page);
});

test('the built page shows a sheet and stays within the policy', async ({ page, appUrl }) => {
  const violations = await recordCspViolations(page);
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await openSheet(page);
  await button(page, sheetText.allSteps).click();
  await button(page, fill(sheetText.answerChecks, { count: 2 })).click();
  await expect(title(page, fill(setText.question, { n: 1 }))).toBeFocused();
  await expect(page.locator('.TrainerQuestion .Blocks').first()).toBeVisible();
  await settle(page);
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toContainText(setText.notKnown);
  expect(await records(page, 'answer')).toEqual([expect.objectContaining({ item: NUMERIC, skill: CHAIN_SKILL })]);
  expect(await violations()).toEqual([]);
});
