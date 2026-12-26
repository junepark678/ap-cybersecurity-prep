import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { buildHarness, button, expectFits, openTrainer, primary, records, settle, still, title } from './support/trainer-page.ts';
import { fill } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * The worked examples a sheet holds beside its own (#610): closed under the quick checks, and offered at the end of a
 * focus session whose time is not up. Over the real log, model, set controller and packs, as the specs of #533.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

/** The sheet of `bc-u3-chain` has one example of its own and four more. */
const CHAIN = 'Chain rule', FIREWALL = 'Protecting Networks: Firewalls', IMPLICIT = 'Implicit differentiation';
const ROWS = ['Example 2 Easy', 'Example 3 Medium', 'Example 4 Hard', 'Example 5 Hard'];
const WINDOWS = [[360, 800], [412, 915], [960, 540], [1440, 900]] as const;
const MINUTE = 60_000;

let harness: string;
test.beforeAll(async () => { harness = await buildHarness(); });

const section = (page: Page) => page.getByRole('region', { name: sheetText.moreExamples });
const opener = (page: Page) => button(page, sheetText.moreExamples);
const rows = (page: Page) => page.locator('.SheetMore');
const row = (page: Page, n: number) => rows(page).nth(n - 2);
const toggle = (page: Page, n: number) => row(page, n).locator('.SheetMore__open');
const within = (page: Page, n: number, name: string) => row(page, n).getByRole('button', { name, exact: true });
const steps = (page: Page, n: number) => row(page, n).locator('.SheetSteps > li');

async function openSheet(page: Page, name = CHAIN) {
  await button(page, 'Sheets').click();
  await page.locator('.SheetRow').filter({ hasText: name }).click();
  await expect(page.locator('.Sheet')).toBeVisible();
}
/** A session, on the chain rule if nothing else is said. Its two quick checks are all there is to ask. */
async function begin(page: Page, names = [CHAIN]) {
  await button(page, 'Sheets').click();
  await button(page, sheetText.session).click();
  for (const on of await page.getByRole('checkbox', { checked: true }).all()) await on.uncheck({ force: true });
  for (const name of names) {
    await page.getByRole('searchbox', { name: sheetText.findSkill }).fill(name);
    await page.locator('.FocusSkill').filter({ hasText: name }).click();
  }
  await button(page, /^Start 15 minutes/).click();
  await expect(title(page, CHAIN)).toBeFocused();
  await settle(page);
  await button(page, fill(sheetText.goToChecks, { count: 2 })).click();
}
async function answer(page: Page, minutes = 0) {
  await settle(page);
  if (minutes) for (let left = minutes; left > 0; left -= 4) { await page.clock.fastForward(Math.min(4, left) * MINUTE); await page.clock.runFor(1100); }
  await button(page, setText.dontKnow).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  await settle(page);
}
const spare = (page: Page) => title(page, sheetText.spare);

for (const [width, height] of WINDOWS) for (const colorScheme of ['light', 'dark'] as const) {
  test(`every state of the examples fits ${width}x${height} in ${colorScheme}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    await page.setViewportSize({ width, height });
    await page.emulateMedia({ colorScheme });
    const picture = async (name: string) => { await still(page); await expectFits(page); await shot(`${name}-${width}x${height}-${colorScheme}`, 'viewport'); };
    await openTrainer(page, appUrl, harness, 'ask=-,-');
    await openSheet(page);
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo({ top: element.scrollHeight, behavior: 'instant' }));
    await picture('01-closed');
    await opener(page).click();
    await picture('02-open');
    await toggle(page, 3).click();
    await picture('03-example');
    await within(page, 3, sheetText.firstStep).click();
    await picture('04-first-step');
    await within(page, 3, sheetText.allSteps).click();
    await within(page, 3, sheetText.hideSteps).scrollIntoViewIfNeeded();
    await picture('05-all-steps');
    await toggle(page, 4).click();
    await picture('06-example-with-a-table');

    await begin(page);
    await answer(page);
    await primary(page).click();
    await answer(page);
    await primary(page).click();
    await expect(spare(page)).toBeFocused();
    await expect(rows(page)).toHaveCount(4);
    expect((await rows(page).first().boundingBox())!.width, 'they take the whole column').toBeCloseTo((await page.locator('.TrainerPage__header').boundingBox())!.width, 0);
    await picture('07-session');
    await toggle(page, 2).click();
    await within(page, 2, sheetText.firstStep).click();
    await picture('08-session-example');
  });
}

test('the sheet reads as before until the section is opened, and is read without it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await openSheet(page);
  await expect(page.locator('.SheetPage__about'), 'the time does not count the added examples').toHaveText(/^6 minutes\./);
  await expect(page.locator('.SheetExample')).toHaveCount(1);
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
  await expect(rows(page)).toHaveCount(0);
  const [checks, more] = await Promise.all([page.locator('.Sheet__checks').boundingBox(), section(page).boundingBox()]);
  expect(more!.y, 'below the quick checks').toBeGreaterThan(checks!.y + checks!.height);
  await button(page, sheetText.allSteps).click();
  await page.locator('.Sheet__checks').scrollIntoViewIfNeeded();
  await expect.poll(async () => (await records(page, 'sheet')).length, 'read with the section closed').toBe(1);

  await opener(page).click();
  await expect(opener(page)).toHaveAttribute('aria-expanded', 'true');
  expect(await rows(page).getByRole('heading', { level: 3 }).allTextContents().then(names => names.map(name => name.replace(/(\d)/, '$1 ')))).toEqual(ROWS);
  await toggle(page, 2).click();
  await within(page, 2, sheetText.allSteps).click();
  expect(await records(page, 'sheet'), 'the examples write nothing').toHaveLength(1);
  expect(await records(page, 'answer')).toEqual([]);
  await opener(page).click();
  await expect(rows(page)).toHaveCount(0);
});

test('a sheet without more examples, and one opened from a question, have no such section', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, 'ask=x-fxtrainer-019');
  await openSheet(page, IMPLICIT);
  await expect(page.locator('.Sheet__checks')).toBeVisible();
  await expect(section(page)).toHaveCount(0);
  await button(page, skillsText.back).click();
  await button(page, 'Start').click();
  await button(page, /^Start 5 minutes/).click();
  await settle(page);
  await page.getByLabel(setText.answer, { exact: true }).fill('1/4');
  await button(page, setText.check).click();
  await button(page, setText.trap).click();
  await expect(title(page, CHAIN)).toBeVisible();
  await expect(section(page)).toHaveCount(0);
});

test('each example is tried first, shows its steps one by one or all together, and hides them again', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await openSheet(page);
  await opener(page).click();
  await toggle(page, 3).click();
  await still(page);
  await expect(within(page, 3, sheetText.firstStep), 'an opened example comes into view').toBeInViewport({ ratio: 1 });
  await expect(row(page, 3)).toContainText(sheetText.tryFirst);
  await expect(steps(page, 3)).toHaveCount(0);
  await expect(row(page, 3).locator('.SheetExample__answer')).toHaveCount(0);
  await within(page, 3, sheetText.firstStep).click();
  await expect(steps(page, 3)).toHaveCount(1);
  await expect(row(page, 3).locator('.SheetExample__answer'), 'the answer waits for the last step').toHaveCount(0);
  await within(page, 3, fill(sheetText.nextStep, { n: 2, count: 3 })).click();
  await within(page, 3, fill(sheetText.nextStep, { n: 3, count: 3 })).click();
  await expect(steps(page, 3).nth(2)).toBeFocused();
  await expect(row(page, 3).locator('.SheetExample__answer')).toBeVisible();

  // Each is on its own.
  await toggle(page, 4).click();
  await expect(steps(page, 4)).toHaveCount(0);
  await within(page, 4, sheetText.allSteps).click();
  await expect(steps(page, 4)).toHaveCount(3);
  await expect(steps(page, 4).first()).toBeFocused();
  await expect(steps(page, 3), 'opening one closes no other').toHaveCount(3);

  await within(page, 3, sheetText.hideSteps).click();
  await expect(steps(page, 3)).toHaveCount(0);
  await expect(within(page, 3, sheetText.firstStep), 'its button is gone, so focus goes to what took its place').toBeFocused();
  await still(page);
  await expect(within(page, 3, sheetText.firstStep)).toBeInViewport({ ratio: 1 });

  // Kept while the Trainer is open.
  await button(page, skillsText.back).click();
  await page.locator('.SheetRow').filter({ hasText: CHAIN }).click();
  await expect(rows(page)).toHaveCount(4);
  await expect(steps(page, 4)).toHaveCount(3);
  await expect(toggle(page, 2)).toHaveAttribute('aria-expanded', 'false');
});

test('the examples work by keyboard alone, with names a screen reader can tell apart', async ({ page, appUrl }) => {
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await openSheet(page);
  await page.locator('.Sheet__checks button').focus();
  await page.keyboard.press('Tab');
  await expect(opener(page)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(section(page)).toMatchAriaSnapshot(`
    - region "More worked examples":
      - heading "More worked examples" [level=2]:
        - button "More worked examples" [expanded]
      - paragraph: ${sheetText.moreAbout}
      - list:
        - listitem:
          - heading "Example 2 Easy" [level=3]:
            - button "Example 2 Easy"
        - listitem:
          - heading "Example 3 Medium" [level=3]:
            - button "Example 3 Medium"
        - listitem:
          - heading "Example 4 Hard" [level=3]:
            - button "Example 4 Hard"
        - listitem:
          - heading "Example 5 Hard" [level=3]:
            - button "Example 5 Hard"
  `);
  await expect(opener(page), 'focus stays on what was pressed').toBeFocused();
  await page.keyboard.press('Tab');
  await expect(toggle(page, 2)).toBeFocused();
  await page.keyboard.press('Space');
  await expect(toggle(page, 2)).toHaveAttribute('aria-expanded', 'true');
  await page.keyboard.press('Tab');
  await expect(within(page, 2, sheetText.firstStep)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(within(page, 2, fill(sheetText.nextStep, { n: 2, count: 2 }))).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(steps(page, 2).nth(1)).toBeFocused();
  await page.keyboard.press('Tab');
  await expect(within(page, 2, sheetText.hideSteps)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(within(page, 2, sheetText.firstStep)).toBeFocused();
});

test.describe('by touch', () => {
  test.use({ hasTouch: true, viewport: { width: 412, height: 915 } });
  test('the section, its examples and their steps answer to a tap', async ({ page, appUrl }) => {
    await openTrainer(page, appUrl, harness, 'ask=-,-');
    await button(page, 'Sheets').tap();
    await page.locator('.SheetRow').filter({ hasText: FIREWALL }).tap();
    await opener(page).tap();
    await toggle(page, 2).tap();
    await expect(row(page, 2).locator('img, svg').first(), 'a figure in one is drawn').toBeVisible();
    await within(page, 2, sheetText.firstStep).tap();
    await expect(row(page, 2).locator('.SheetExample__answer')).toBeVisible();
    await within(page, 2, sheetText.hideSteps).tap();
    await expect(steps(page, 2)).toHaveCount(0);
    await toggle(page, 2).tap();
    await expect(within(page, 2, sheetText.firstStep)).toHaveCount(0);
  });
});

test('a session offers them when its questions are done before its time, also after a restart', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.clock.install();
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await begin(page);
  await answer(page);
  await primary(page).click();
  await answer(page, 3);
  await expect(primary(page)).toHaveText(setText.next);
  await primary(page).click();
  await expect(spare(page)).toBeFocused();
  await expect(page.getByRole('region', { name: CHAIN }).locator('.SheetMore')).toHaveCount(4);
  const clock = page.getByRole('timer', { name: sheetText.timeLeft });
  await expect(clock, 'the time goes on').toHaveText(/^1[12]:\d\d$/);
  await page.reload();
  await button(page, /^Continue/).click();
  await expect(spare(page)).toBeFocused();
  await toggle(page, 5).click();
  await within(page, 5, sheetText.allSteps).click();
  // Its time runs out over the examples. Nothing interrupts them.
  for (let n = 0; n < 4; n++) { await page.clock.fastForward(4 * MINUTE); await page.clock.runFor(1100); }
  await expect(clock).toHaveText('0:00');
  await expect(steps(page, 5)).toHaveCount(2);
  await button(page, sheetText.pause).click();
  await expect(title(page, sheetText.paused)).toBeFocused();
  await button(page, sheetText.goOn).click();
  await expect(steps(page, 5), 'a pause keeps them as they were').toHaveCount(2);
  await settle(page);
  await button(page, setText.finish).click();
  await expect(title(page, fill(skillsText.result, { right: 0, count: 2 }))).toBeFocused();
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'done' })]);
  expect(await records(page, 'answer')).toHaveLength(2);
});

for (const [width, height] of [[360, 800], [960, 540]] as const) test(`a pause comes back to the place in the examples of both sheets at ${width}x${height}`, async ({ page, appUrl }) => {
  test.setTimeout(90_000);
  await page.setViewportSize({ width, height });
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await begin(page, [CHAIN, FIREWALL]);
  for (let n = 0; n < 40 && !await spare(page).isVisible(); n++) {
    if (await button(page, setText.dontKnow).isVisible()) await answer(page);
    await settle(page);
    await primary(page).click();
    await settle(page);
  }
  await expect(spare(page)).toBeFocused();
  await expect(rows(page)).toHaveCount(5);
  for (let n = 0; n < 5; n++) {
    await rows(page).nth(n).locator('.SheetMore__open').click();
    // All of its steps, or the only one.
    await rows(page).nth(n).getByRole('button').last().click();
  }
  await still(page);
  const place = () => page.locator('.TrainerPage').evaluate(box => box.scrollTop);
  // The very end, which is there only when both sheets are.
  await page.locator('.TrainerPage').evaluate(box => { box.scrollTop = box.scrollHeight; });
  await still(page);
  const left = await place();
  expect(left).toBeGreaterThan(height);
  await button(page, sheetText.pause).click();
  await settle(page);
  await button(page, sheetText.goOn).click();
  await expect(spare(page)).toBeFocused();
  await expect.poll(place, 'after a pause').toBe(left);
  await settle(page);
  await button(page, sheetText.pause).click();
  await settle(page);
  await button(page, sheetText.leave).click();
  await button(page, 'Start').click();
  await button(page, /^Continue/).click();
  await expect(spare(page)).toBeVisible();
  await expect.poll(place, 'after leaving it for a while').toBe(left);
});

test('a session whose time is up does not offer them', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.clock.install();
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await begin(page);
  await answer(page);
  await primary(page).click();
  await answer(page, 16);
  await expect(primary(page)).toHaveText(setText.finish);
  await primary(page).click();
  await expect(title(page, fill(skillsText.result, { right: 0, count: 2 }))).toBeFocused();
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'time' })]);
});

test('they fit 320 px with text at 200%, and stay whole in forced colours', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 320, height: 640 });
  await openTrainer(page, appUrl, harness, 'ask=-,-');
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
  await openSheet(page);
  await opener(page).click();
  await toggle(page, 4).click();
  await within(page, 4, sheetText.allSteps).click();
  await still(page);
  await expectFits(page);
  await shot('320', 'viewport');
  await page.evaluate(() => { document.documentElement.style.fontSize = ''; });
  await page.setViewportSize({ width: 412, height: 915 });
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await opener(page).scrollIntoViewIfNeeded();
  await expectFits(page);
  await shot('forced-colours', 'viewport');
});
