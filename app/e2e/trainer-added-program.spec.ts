import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import { bankItems, releaseBank, serveBank } from './support/trainer-bank.ts';
import { enterTrainer } from './support/trainer-open.ts';
import type {} from './support/trainer-native.ts';
import type { TrainerItem } from '../src/trainer/types.ts';
import { gradeAnswer } from '../src/trainer/grade.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncText } from '../src/text/trainer-sync.ts';

/**
 * Calculus BC comes to the Trainer (#666): a made-up learner of the three programs before it opens the build that holds
 * four, and a new learner takes it. The banks are those of a release, compiled from `trainer/content`.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const NOW = Date.UTC(2027, 0, 15, 9), DAY = 86_400_000;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;
const BEFORE = ['cy', 'sat-rw', 'sat-math'];
const added = fill(startText.added, { program: programNames.bc });

let before: string, after: string, items: Map<string, TrainerItem>, bridge: string;
test.beforeAll(async () => {
  test.setTimeout(600_000);
  before = releaseBank(BEFORE);
  after = releaseBank();
  items = bankItems(after);
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

type Host = 'android' | 'browser';
const SIZES = [['android', 412, 915], ['browser', 1440, 900]] as const;

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string | RegExp) => page.getByRole('button', { name, exact: true });
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });
const start = (page: Page) => button(page, /^Start 5 minutes: /);
const notice = (page: Page) => page.locator('.TrainerPage__notice');
const turnOff = (page: Page) => button(page, startText.addedOff);
const program = (page: Page, name: string) => page.getByRole('switch', { name, exact: true });

async function open(page: Page, appUrl: string, host: Host) {
  await page.goto(new URL(host === 'android' ? 'gallery-trainer.html?platform=android' : 'index.html', appUrl).href);
  if (host !== 'android') await enterTrainer(page);
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
async function begin(page: Page, appUrl: string, host: Host, bank: string) {
  if (host === 'android') await page.addInitScript(bridge);
  // WebKit gives what one page preloaded to the next without asking for it again, here the index of the build before. No
  // app meets that: the page with the preload is the phone's, whose web view is Chromium's.
  if (host === 'android' && page.context().browser()?.browserType().name() === 'webkit') await page.route('**/gallery-trainer.html*', async route => {
    const response = await route.fetch();
    await route.fulfill({ response, body: (await response.text()).replace(/<link rel="preload"[^>]*>/, '') });
  });
  await page.clock.install({ time: NOW });
  await serveBank(page, bank);
  await open(page, appUrl, host);
}
/** The next build takes the place of the one on the device. */
async function update(page: Page, appUrl: string, host: Host) {
  await page.unroute('**/trainer/**');
  await serveBank(page, after);
  await open(page, appUrl, host);
}

type Line = { type: string; [field: string]: unknown };
const ownFile = (page: Page, name: string) => page.evaluate(part => {
  const files: [string, string][] = window.native ? [...window.native.files] : Object.entries(localStorage).map(([key, value]) => [key, value.slice(value.indexOf(':') + 1)]);
  return files.filter(([path]) => path.includes(`trainer/${part}`)).map(([, text]) => text).join('');
}, name);
const records = async (page: Page) => (await ownFile(page, 'own/')).trimEnd().split('\n').map(line => JSON.parse(line) as Line);
const goals = async (page: Page) => (await records(page)).filter(({ type }) => type === 'prefs');

/** Answers the question on screen, and says which it was. */
async function answer(page: Page, n: number, right = true): Promise<TrainerItem> {
  await expect(heading(page, fill(setText.question, { n }))).toBeFocused();
  await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
  const item = items.get((JSON.parse(await ownFile(page, 'draft.json')) as { item: string }).item)!;
  const { answer: key } = item;
  const all = key.kind === 'choice' ? key.options.map(({ id }) => id) : [key.accept[0], '1', '2', '3'];
  const given = all.find(value => gradeAnswer(key, value).status === (right ? 'right' : 'wrong'))!;
  await page.waitForTimeout(SETTLED);
  if (key.kind === 'choice') await page.locator(`[data-option="${given}"]`).click();
  else await page.getByLabel(setText.answer, { exact: true }).fill(given);
  await button(page, setText.check).click();
  await expect(page.locator(`.TrainerVerdict--${right ? 'right' : 'wrong'}`)).toBeVisible();
  await page.waitForTimeout(SETTLED);
  return item;
}
/** A set from Start to its end and back, the first answer wrong: each question takes long enough for four of them. */
async function playSet(page: Page): Promise<TrainerItem[]> {
  await start(page).click();
  const asked: TrainerItem[] = [];
  for (let n = 1; ; n += 1) {
    await expect(heading(page, fill(setText.question, { n }))).toBeFocused();
    await page.clock.fastForward(75_000);
    asked.push(await answer(page, n, n > 1));
    const last = await button(page, setText.finish).count() > 0;
    await button(page, last ? setText.finish : setText.next).click();
    if (last) break;
  }
  await expect(button(page, skillsText.done)).toBeVisible();
  await button(page, skillsText.done).click();
  await expect(heading(page, trainerText.area)).toBeVisible();
  return asked;
}

/** A learner of the build before: Cybersecurity off, a date for Math, two sets, and two days gone by. */
async function learnerOfThree(page: Page, appUrl: string, host: Host) {
  await begin(page, appUrl, host, before);
  await expect(program(page, programNames.bc)).toHaveCount(0);
  await program(page, programNames.cy).click();
  await button(page, `${syncText.addDate} ${programNames['sat-math']}`).click();
  await page.locator('#trainer-exam-sat-math').fill('2027-03-06');
  await page.locator('#trainer-exam-sat-math').blur();
  await playSet(page);
  await playSet(page);
  await page.clock.fastForward(2 * DAY);
  await open(page, appUrl, host);
  await expect(start(page)).toHaveAccessibleName(/due/);
}

/** What Start and Skills show of the programs that were there. */
async function seen(page: Page) {
  const name = await start(page).getAttribute('aria-label');
  const listed = await page.locator('.TrainerStart section').innerText();
  await way(page, trainerText.skills).click();
  const rows: string[] = [];
  for (const id of ['sat-rw', 'sat-math'] as const) {
    await page.getByRole('radio', { name: programNames[id] }).check({ force: true });
    rows.push(...await page.locator('.SkillRow').allInnerTexts());
  }
  await page.getByRole('radio', { name: skillsText.allPrograms }).check({ force: true });
  await way(page, trainerText.start).click();
  return { name, listed, rows };
}

for (const [host, width, height] of SIZES) {
  test(`a learner of three programs keeps everything, is told of Calculus BC and can turn it off: ${host} ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    await learnerOfThree(page, appUrl, host);
    await expect(page.getByText(added)).toHaveCount(0);
    const was = await seen(page), written = await records(page);

    await update(page, appUrl, host);
    await expect(notice(page)).toContainText(added);
    await expectNoHorizontalOverflow(page);
    await shot(`updated-${width}x${height}`, 'viewport');
    expect(await seen(page), 'the plan, what is due and every strength are as they were').toEqual(was);
    expect(await records(page), 'opening the new build writes nothing').toEqual(written);
    await way(page, trainerText.settings).click();
    await expect(program(page, programNames.cy)).not.toBeChecked();
    for (const id of ['bc', 'sat-rw', 'sat-math'] as const) await expect(program(page, programNames[id])).toBeChecked();
    await expect(page.locator('#trainer-exam-sat-math')).toHaveValue('2027-03-06');
    await way(page, trainerText.start).click();

    // A change that cannot be saved says so and is written once when it can.
    if (host === 'android') {
      await page.evaluate(() => window.native!.fail('append', 'no-space'));
      await turnOff(page).click();
      await expect(notice(page)).toContainText(startText.changeFailed);
      await page.evaluate(() => window.native!.fail('append', null));
      await button(page, trainerText.tryAgain).click();
    } else await turnOff(page).click();
    await expect(page.getByText(added)).toHaveCount(0);
    await expect(heading(page, trainerText.area)).toBeFocused();
    expect((await goals(page)).map(({ programs }) => programs).pop()).toEqual({ bc: { on: false } });
    expect((await records(page)).length).toBe(written.length + 1);
    expect(await seen(page)).toEqual(was);
    expect((await playSet(page)).filter(({ skill }) => skill.startsWith('bc-'))).toEqual([]);
    await open(page, appUrl, host);
    await expect(start(page)).toBeVisible();
    await expect(page.getByText(added)).toHaveCount(0);

    // It is not gone for good.
    await way(page, trainerText.settings).click();
    await expect(program(page, programNames.bc)).not.toBeChecked();
    await program(page, programNames.bc).click();
    await expect(program(page, programNames.bc)).toBeChecked();
    await way(page, trainerText.start).click();
    await expect(start(page)).toBeVisible();
    await expect(page.getByText(added)).toHaveCount(0);
  });

  test(`a learner who keeps Calculus BC gets it, and the line goes with the first answer: ${host} ${width}x${height}`, async ({ page, appUrl }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    await learnerOfThree(page, appUrl, host);
    await update(page, appUrl, host);
    await expect(notice(page)).toContainText(added);
    await start(page).click();
    // The program furthest below its share of the last answers comes first (ADR 0010 section 3.9).
    expect((await answer(page, 1)).skill).toMatch(/^bc-/);
    await button(page, setText.next).click();
    await expect(heading(page, fill(setText.question, { n: 2 }))).toBeFocused();
    await button(page, setText.leave).click();
    await expect(start(page)).toBeVisible();
    await expect(page.getByText(added)).toHaveCount(0);
  });

  test(`a new learner takes Calculus BC: a graph, a typed answer and a study sheet: ${host} ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(180_000);
    await page.setViewportSize({ width, height });
    await begin(page, appUrl, host, after);
    for (const id of ['cy', 'bc', 'sat-rw', 'sat-math'] as const) await expect(program(page, programNames[id])).toBeChecked();
    await expect(page.getByText(added), 'the first page asks by itself').toHaveCount(0);
    for (const id of ['cy', 'sat-rw', 'sat-math'] as const) await program(page, programNames[id]).click();
    expect((await playSet(page)).every(({ skill }) => skill.startsWith('bc-'))).toBe(true);
    await expect(page.getByText(added)).toHaveCount(0);

    const skills = [...items.values()].filter(({ skill }) => skill === 'bc-u7-slope-field').length;
    await way(page, trainerText.skills).click();
    await expect(page.locator('.SkillRow')).toHaveCount(74);
    await page.getByRole('button', { name: /Slope fields/i }).click();
    await button(page, skillsText.practise).click();
    let graph = false, typed = false;
    for (let n = 1; n <= skills && !(graph && typed); n += 1) {
      await expect(heading(page, fill(setText.question, { n }))).toBeFocused();
      const image = page.locator('.PlanFigure__image');
      if (await image.count() && !graph) {
        await expect.poll(() => image.first().evaluate((element: HTMLImageElement) => element.naturalWidth)).toBeGreaterThan(0);
        await expectNoHorizontalOverflow(page);
        await shot(`graph-${width}x${height}`, 'viewport');
        graph = true;
      }
      const item = await answer(page, n);
      if (item.answer.kind !== 'choice') typed = true;
      await button(page, setText.next).click();
    }
    expect({ graph, typed }).toEqual({ graph: true, typed: true });
    await button(page, setText.leave).click();

    await button(page, skillsText.sheet).click();
    await expect(page.locator('.Sheet')).toBeVisible();
    while (await button(page, sheetText.allSteps).count()) await button(page, sheetText.allSteps).first().click();
    await expect(page.locator('.SheetExample__answer').first()).toBeVisible();
    await button(page, sheetText.moreExamples).click();
    await expect(page.getByRole('region', { name: sheetText.moreExamples }).getByRole('listitem').first()).toBeVisible();
    await expectNoHorizontalOverflow(page);
    await shot(`sheet-${width}x${height}`);
  });
}
