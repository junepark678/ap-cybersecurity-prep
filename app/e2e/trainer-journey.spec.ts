import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import { bankItems, releaseBank, serveBank } from './support/trainer-bank.ts';
import { enterTrainer } from './support/trainer-open.ts';
import { RELEASE_PROGRAMS } from '../scripts/trainer-packs.mjs';
import type {} from './support/trainer-native.ts';
import type { AnswerEvent, TrainerItem } from '../src/trainer/types.ts';
import { gradeAnswer } from '../src/trainer/grade.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { bandNames, skillsText } from '../src/text/trainer-skills.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncStates, syncText } from '../src/text/trainer-sync.ts';

/**
 * One made-up learner's way through the whole Trainer (#532), on the built pages as they are and with the questions of
 * a release: once as a browser keeps the progress, and once over the fakes of the app's native bridge.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const NOW = Date.UTC(2027, 0, 15, 9), MINUTE = 60_000;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;

let bank: string, items: Map<string, TrainerItem>, bridge: string;
test.beforeAll(async () => {
  test.setTimeout(600_000);
  bank = releaseBank();
  items = bankItems(bank);
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
/** A destination's button: a tab, or Settings in the heading's row of a narrow window. */
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });
const row = (page: Page, title: string) => page.locator('.SkillRow', { has: page.getByText(title, { exact: true }) });
const order = (page: Page) => page.locator('.TrainerChoiceRow').evaluateAll(rows => rows.map(element => (element as HTMLElement).dataset.row!));

type Host = 'browser' | 'linux' | 'android';
/** The Trainer as that host opens it: from the exam app's Home, or by itself on the phone. Opening the page again is a restart. */
async function open(page: Page, appUrl: string, host: Host) {
  await page.goto(new URL(host === 'android' ? 'gallery-trainer.html?platform=android' : 'index.html', appUrl).href);
  if (host !== 'android') await enterTrainer(page);
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
async function begin(page: Page, appUrl: string, host: Host) {
  if (host !== 'browser') await page.addInitScript(bridge);
  await page.clock.install({ time: NOW });
  await serveBank(page, bank);
  await open(page, appUrl, host);
}

/** The text of this device's own files, wherever this host keeps them. */
const ownFile = (page: Page, name: string) => page.evaluate(part => {
  const files: [string, string][] = window.native ? [...window.native.files] : Object.entries(localStorage).map(([key, value]) => [key, value.slice(value.indexOf(':') + 1)]);
  return files.filter(([path]) => path.includes(`trainer/${part}`)).map(([, text]) => text).join('');
}, name);
const answers = async (page: Page) => (await ownFile(page, 'own/')).trimEnd().split('\n').map(line => JSON.parse(line) as AnswerEvent).filter(({ type }) => type === 'answer');

/** The question on screen, which its draft names, with a right and a wrong answer to it: options to choose, or text to type. */
async function question(page: Page, n: number) {
  await expect(heading(page, fill(setText.question, { n }))).toBeFocused();
  await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
  const item = items.get((JSON.parse(await ownFile(page, 'draft.json')) as { item: string }).item)!;
  const { answer } = item;
  const all = answer.kind === 'choice' ? answer.options.map(({ id }) => id) : [answer.accept[0], '1', '2', '3'];
  const one = (status: 'right' | 'wrong') => all.find(given => gradeAnswer(answer, given).status === status)!;
  await page.waitForTimeout(SETTLED);
  return { item, typed: answer.kind !== 'choice', right: one('right'), wrong: one('wrong') };
}
type Question = Awaited<ReturnType<typeof question>>;
const option = (page: Page, id: string) => page.locator(`[data-option="${id}"]`);
const field = (page: Page) => page.getByLabel(setText.answer, { exact: true });
const give = (page: Page, { typed }: Question, answer: string) => typed ? field(page).fill(answer) : option(page, answer).click();
const expectGiven = (page: Page, { typed }: Question, answer: string) =>
  typed ? expect(field(page)).toHaveValue(answer) : expect(option(page, answer)).toHaveAttribute('aria-checked', 'true');
const verdict = (page: Page, status: 'right' | 'wrong') => page.locator(`.TrainerVerdict--${status}`);
const start = (page: Page) => page.getByRole('button', { name: /^Start 5 minutes/ });

/** The app goes out of sight or comes back, as the system tells the page. */
const see = (page: Page, visible: boolean) => page.evaluate(shown => {
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => !shown });
  Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => shown ? 'visible' : 'hidden' });
  document.dispatchEvent(new Event('visibilitychange'));
}, visible);

for (const [host, width, height] of [['browser', 412, 915], ['browser', 1440, 900], ['android', 412, 915], ['linux', 1440, 900]] as const) {
  test(`a set, its end, the skill, the old question and back, over a reload: ${host} ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    const violations = await recordCspViolations(page);
    await page.setViewportSize({ width, height });
    // In WebKit, Playwright adds a style sheet of its own for each picture, and the page's policy refuses it. Of what a
    // picture brings, only refusals of `style-src` are left out.
    const pictures: unknown[] = [];
    const refusals = async () => (await violations()).filter(refusal => !pictures.includes(refusal));
    const keep = async (name: string) => {
      await expectNoHorizontalOverflow(page);
      expect(await refusals()).toEqual([]);
      const before = (await violations()).length;
      await shot(`${host}-${width}x${height}-${name}`, 'viewport');
      pictures.push(...(await violations()).slice(before).filter(({ directive }) => directive.startsWith('style-src')));
    };
    await begin(page, appUrl, host);
    const native = host !== 'browser';

    await expect(start(page)).toHaveAccessibleName(`Start 5 minutes: ${startText.fresh}`);
    await keep('01-start');
    if (native) {
      // The folder is chosen first, so that every answer below goes there as well.
      await way(page, trainerText.settings).click();
      await page.getByRole('button', { name: new RegExp(`^${syncText.title}`) }).click();
      await button(page, syncText.chooseFolder).click();
      await expect(page.getByText(syncText.lastPass)).toBeVisible();
      await keep('02-sync');
      // Back goes through the pages of sync to Start.
      await page.goBack();
      await expect(heading(page, trainerText.settings)).toBeFocused();
      await page.goBack();
      await expect(heading(page, trainerText.area)).toBeFocused();
    }

    await start(page).click();
    const first = await question(page, 1), shown = await order(page);
    await give(page, first, first.wrong);
    await expect.poll(() => ownFile(page, 'draft.json')).toContain(`"given":"${first.wrong}"`);
    await keep('03-question');
    // In the middle of a question the app is closed and opened again.
    await open(page, appUrl, host);
    await page.getByRole('button', { name: `${startText.resume}, ${startText.noneDone}` }).click();
    expect((await question(page, 1)).item.id).toBe(first.item.id);
    expect(await order(page)).toEqual(shown);
    await expectGiven(page, first, first.wrong);
    await button(page, setText.check).click();
    await expect(verdict(page, 'wrong')).toContainText(setText.wrong);
    await keep('04-wrong');
    await page.waitForTimeout(SETTLED);
    await button(page, setText.next).click();

    const second = await question(page, 2);
    await give(page, second, second.right);
    await page.clock.fastForward(5 * MINUTE);
    await button(page, setText.check).click();
    await expect(verdict(page, 'right')).toContainText(setText.right);
    await page.waitForTimeout(SETTLED);
    await button(page, setText.finish).click();

    const end = heading(page, fill(skillsText.result, { right: 1, count: 2 }));
    await expect(end).toBeFocused();
    await keep('05-summary');
    expect((await answers(page)).map(({ item, given, ok, n }) => [n, item, given, ok])).toEqual([[1, first.item.id, first.wrong, false], [2, second.item.id, second.right, true]]);

    // The missed question, as it was: the same order, the same answer, its feedback.
    const review = async () => {
      await expect(verdict(page, 'wrong')).toBeVisible();
      expect(await order(page)).toEqual(shown);
      if (first.typed) await expect(field(page)).toHaveValue(first.wrong);
      else {
        await expect(page.locator('.TrainerChoiceRow--wrong')).toHaveAttribute('data-row', first.wrong);
        await expect(page.locator('.TrainerChoiceRow--right')).toHaveAttribute('data-row', first.right);
      }
      await expect(page.getByRole('region', { name: setText.explanation })).toBeVisible();
    };
    await page.getByRole('region', { name: skillsText.missed }).getByRole('button').click();
    await review();
    await page.goBack();
    await expect(end).toBeFocused();

    await way(page, trainerText.skills).click();
    // Only programs with questions are offered: a row for each of their skills, and a filter for each beside the one for all.
    await expect(page.locator('.SkillRow')).toHaveCount(new Set([...items.values()].map(({ skill }) => skill)).size);
    await expect(page.getByRole('radio')).toHaveCount(RELEASE_PROGRAMS.length > 1 ? RELEASE_PROGRAMS.length + 1 : 0);
    await keep('06-skills');
    const titles = await page.locator('.SkillRow__title').allTextContents();
    let missed = '';
    for (const title of titles) {
      await row(page, title).click();
      const wrong = page.locator('.AnswerRow', { hasText: skillsText.wrong });
      await expect(heading(page, title)).toBeFocused();
      if (await wrong.count()) { missed = title; break; }
      await page.goBack();
      await expect(row(page, title)).toBeFocused();
    }
    await expect(page.locator('.SkillPage__state')).toContainText(skillsText.dueNow);
    await keep('07-skill');
    await page.locator('.AnswerRow', { hasText: skillsText.wrong }).click();
    await review();
    await keep('08-old-question');
    await page.goBack();
    await expect(heading(page, missed)).toBeFocused();
    await page.goBack();
    await expect(row(page, missed)).toBeFocused();

    // Its focus sheet, read to the end, with its quick checks.
    await row(page, missed).click();
    await button(page, skillsText.sheet).click();
    await expect(heading(page, missed)).toBeFocused();
    await expect(page.locator('.Sheet')).toBeVisible();
    await expect.poll(async () => native && await page.evaluate(() => window.native!.awake())).toBe(native);
    await keep('09-sheet');
    while (await button(page, sheetText.allSteps).count()) await button(page, sheetText.allSteps).first().click();
    await page.locator('.Sheet__checks').scrollIntoViewIfNeeded();
    await expect.poll(() => ownFile(page, 'own/')).toContain('"type":"sheet"');
    await keep('10-sheet-end');
    await page.locator('.Sheet__checks').getByRole('button').click();
    for (let n = 1; ; n += 1) {
      const check = await question(page, n);
      await give(page, check, check.right);
      await button(page, setText.check).click();
      await expect(verdict(page, 'right')).toContainText(setText.right);
      await page.waitForTimeout(SETTLED);
      const last = await button(page, setText.finish).count() > 0;
      await button(page, last ? setText.finish : setText.next).click();
      if (!last) continue;
      await expect(heading(page, fill(skillsText.result, { right: n, count: n }))).toBeFocused();
      expect((await answers(page)).slice(2).map(({ ok, why }) => [ok, why])).toEqual(Array(n).fill([true, 'chosen']));
      break;
    }
    // Back: the sheet as it was left, the skill, the list, Start.
    await page.goBack();
    await expect(heading(page, missed)).toBeFocused();
    await expect(page.locator('.SheetExample__answer').first()).toBeAttached();
    await expect(button(page, sheetText.allSteps)).toHaveCount(0);
    await page.goBack();
    await expect(button(page, skillsText.sheet)).toBeVisible();
    await page.goBack();
    await expect(row(page, missed)).toBeFocused();
    await page.goBack();
    await expect(start(page)).toBeVisible();
    await expect(start(page), 'the skill that was missed has been dealt with').not.toHaveAccessibleName(/due/);
    await keep('11-start-after');

    await way(page, trainerText.settings).click();
    await expect(page.getByRole('switch')).toHaveCount(RELEASE_PROGRAMS.length);
    for (const program of RELEASE_PROGRAMS) await expect(page.getByRole('switch', { name: programNames[program as keyof typeof programNames] })).toBeChecked();
    await keep('12-settings');
    await page.getByRole('button', { name: new RegExp(`^${syncText.title}`) }).click();
    await expect(page.getByText(native ? syncText.lastPass : syncText.inBrowser)).toBeVisible();

    // It all counts after another start, and a set that is over is not offered again.
    await open(page, appUrl, host);
    await expect(start(page)).toBeVisible();
    await expect(start(page)).not.toHaveAccessibleName(/due/);
    await expect(page.getByRole('button', { name: new RegExp(`^${startText.resume}`) })).toHaveCount(0);
    const stored = await page.evaluate(() => Object.keys(localStorage).filter(key => key.includes('trainer/')).length);
    expect(stored > 0, 'the app never writes progress to the storage of the browser').toBe(!native);

    // The file of answers is marked for the desktop shell, which names it. The phone app has no such button.
    await way(page, trainerText.progress).click();
    await expect(heading(page, trainerText.progress)).toBeVisible();
    if (host === 'android') await expect(button(page, skillsText.exportAction)).toHaveCount(0);
    else {
      const [download] = await Promise.all([page.waitForEvent('download'), button(page, skillsText.exportAction).click()]);
      expect(download.url()).toMatch(/#trainer-log-export$/);
    }
    expect(await refusals()).toEqual([]);
  });
}

test('a set started hours after the last one runs, for only time away from it counts', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await begin(page, appUrl, 'browser');
  await start(page).click();
  for (const n of [1, 2]) {
    const asked = await question(page, n);
    await give(page, asked, asked.right);
    await page.clock.fastForward(5 * MINUTE);
    await button(page, setText.check).click();
    await expect(verdict(page, 'right')).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await button(page, n === 1 ? setText.next : setText.finish).click();
  }
  await expect(heading(page, fill(skillsText.result, { right: 2, count: 2 }))).toBeFocused();
  // The app stays open overnight.
  await page.clock.fastForward(13 * 60 * MINUTE);
  await page.goBack();
  await start(page).click();
  const next = await question(page, 1);
  await give(page, next, next.right);
  await expectGiven(page, next, next.right);
  await expect(heading(page, fill(setText.question, { n: 1 }))).toBeVisible();
});

test('in the exam’s window its keys for striking out reach the Trainer’s question, by the chord and by the fallback', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await begin(page, appUrl, 'browser');
  await start(page).click();
  let n = 1;
  while ((await question(page, n)).typed) {
    await button(page, setText.dontKnow).click();
    await page.waitForTimeout(SETTLED);
    await button(page, setText.next).click();
    n += 1;
  }
  await expect(page.locator('.ChoiceControl')).toHaveCount(0);
  await page.keyboard.press('Control+Alt+Digit2');
  await expect(page.locator('.ChoiceControl'), 'the key turns the mode on first').toHaveCount(4);
  await expect(page.locator('.TrainerChoiceRow').nth(1)).toHaveClass(/ChoiceRow--eliminated/);
  await page.keyboard.press('Control+Comma');
  await page.keyboard.press('KeyO');
  await expect(page.locator('.ChoiceControl')).toHaveCount(0);
  await expect(page.locator('.ChoiceRow--eliminated')).toHaveCount(1);
  expect((await answers(page)).filter(({ given }) => given !== null)).toEqual([]);
});

test('inside the app an answer saved by the "Try again" on Start is not written again by the set', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await begin(page, appUrl, 'linux');
  await start(page).click();
  const asked = await question(page, 1);
  await give(page, asked, asked.wrong);
  // The disk is full.
  await page.evaluate(() => window.native!.fail('append', 'no-space'));
  await button(page, setText.check).click();
  await expect(page.getByRole('alert')).toContainText(setText.unsaved);
  await button(page, setText.leave).click();
  await page.getByRole('dialog', { name: setText.leaveUnsaved }).getByRole('button', { name: setText.leave }).click();
  await expect(page.getByText(syncStates.unsaved.words)).toBeVisible();
  await page.evaluate(() => window.native!.fail('append', null));
  await button(page, syncStates.unsaved.action).click();
  await expect(page.getByText(syncStates.unsaved.words)).toHaveCount(0);
  await page.getByRole('button', { name: `${startText.resume}, 1 done` }).click();
  await expect(verdict(page, 'wrong')).toBeVisible();
  await expect(page.getByText(setText.unsaved)).toHaveCount(0);
  await expect(page.getByRole('button', { name: trainerText.tryAgain })).toHaveCount(0);
  expect(await answers(page)).toHaveLength(1);
});

test('inside the app an answer of another device appears in Skills and Start by itself, and sync goes on at Home', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await begin(page, appUrl, 'linux');
  await way(page, trainerText.settings).click();
  await page.getByRole('button', { name: new RegExp(`^${syncText.title}`) }).click();
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByText(syncText.lastPass)).toBeVisible();
  await way(page, trainerText.skills).click();
  await expect(row(page, 'Central Ideas and Details')).toContainText(bandNames.new);

  /** Three answers of the phone to one skill, as Syncthing puts them into the folder. */
  const receive = (skill: string, dev: string, ok: boolean) => page.evaluate(given => {
    const line = (n: number) => JSON.stringify({
      v: 1, id: given.dev.repeat(2).slice(0, 30) + String(n).padStart(2, '0'), dev: given.dev, seq: n, t: Date.now() - 60_000 + n, type: 'answer',
      set: given.dev.repeat(2), n, item: `${given.skill}-s0${n}`, rev: 1, skill: given.skill, d: 'e', kind: 'choice', given: 'a', ok: given.ok, ms: 20_000, why: 'new',
    });
    window.native!.shared.set(`v1/${given.dev}/2027-01.jsonl`, [1, 2, 3].map(n => `${line(n)}\n`).join(''));
  }, { skill, dev, ok });
  await receive('sat-rw-i-01', '00000000000000b1', false);
  // The pass of each minute finds them.
  await page.clock.fastForward(MINUTE);
  await expect(row(page, 'Central Ideas and Details')).toContainText(bandNames.shaky);
  await expect(row(page, 'Central Ideas and Details')).toContainText(skillsText.due);
  await shot('other-device-1440x900', 'viewport');
  await way(page, trainerText.start).click();
  await expect(start(page)).toHaveAccessibleName('Start 5 minutes: 1 due');

  // At Home the Trainer is closed, and its sync is not.
  await way(page, trainerText.home).click();
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
  await receive('sat-rw-i-02', '00000000000000b2', false);
  await page.clock.fastForward(MINUTE);
  await expect.poll(() => ownFile(page, 'seen/')).toContain('00000000000000b2');
  await button(page, trainerText.homeOpen).click();
  await expect(start(page)).toHaveAccessibleName('Start 5 minutes: 2 due');
});

test('inside the app the screen stays on only for a question, and going out of sight keeps the draft and sends the last answer', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await begin(page, appUrl, 'android');
  await way(page, trainerText.settings).click();
  await page.getByRole('button', { name: new RegExp(`^${syncText.title}`) }).click();
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByText(syncText.lastPass)).toBeVisible();
  await page.goBack();
  await page.goBack();
  const awake = () => page.evaluate(() => window.native!.awake());
  const sent = () => page.evaluate(() => [...window.native!.shared.values()].join('').split('\n').filter(line => line.includes('"type":"answer"')).length);
  expect(await awake()).toBe(false);
  await start(page).click();
  const asked = await question(page, 1);
  expect(await awake()).toBe(true);
  await see(page, false);
  await expect.poll(awake).toBe(false);
  await see(page, true);
  await expect.poll(awake).toBe(true);

  await give(page, asked, asked.wrong);
  // Time stands still, so that only going out of sight can bring the answer into the folder.
  await page.clock.pauseAt(await page.evaluate(() => Date.now() + 1000));
  await button(page, setText.check).click();
  await expect(verdict(page, 'wrong')).toBeVisible();
  expect(await sent()).toBe(0);
  await see(page, false);
  await expect.poll(sent).toBe(1);
  await page.clock.resume();
  await see(page, true);
  await page.waitForTimeout(SETTLED);
  await button(page, setText.next).click();
  const second = await question(page, 2);
  await give(page, second, second.right);
  await see(page, false);
  await expect.poll(() => ownFile(page, 'draft.json')).toContain(`"given":"${second.right}"`);
  await see(page, true);

  // An answer that is not saved: Back opens the question about it, closes it again, and leaves nothing half done.
  await page.evaluate(() => window.native!.fail('append', 'no-space'));
  await button(page, setText.check).click();
  await expect(page.getByRole('alert')).toContainText(setText.unsaved);
  const dialog = page.getByRole('dialog', { name: setText.leaveUnsaved });
  await page.goBack();
  await expect(dialog).toBeVisible();
  await page.goBack();
  await expect(dialog).toHaveCount(0);
  await page.evaluate(() => window.native!.fail('append', null));
  await button(page, trainerText.tryAgain).click();
  await expect(page.getByRole('alert')).toBeEmpty();
  await page.goBack();
  await expect(heading(page, trainerText.area)).toBeFocused();
  await expect.poll(awake).toBe(false);
});

test('a store of the app that does not open says so, can be tried again, and is never replaced by the browser’s', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await page.addInitScript(bridge);
  await page.addInitScript(() => window.native!.fail('list', 'io'));
  await page.goto(new URL('gallery-trainer.html?platform=android', appUrl).href);
  await expect(page.getByText(trainerText.openFailed)).toBeVisible();
  await button(page, trainerText.tryAgain).click();
  await expect(page.getByText(trainerText.openFailed)).toBeVisible();
  await shot('store-failed-412x915', 'viewport');
  // The notes of this device are there, such as the switch of Next up, and nothing of the log.
  expect(await page.evaluate(() => Object.keys(localStorage).filter(key => !key.startsWith('apcy:')))).toEqual([]);
  await page.evaluate(() => window.native!.fail('list', null));
  await button(page, trainerText.tryAgain).click();
  await expect(start(page)).toBeVisible();
  expect(await page.evaluate(() => Object.keys(localStorage).filter(key => !key.startsWith('apcy:')))).toEqual([]);
});
