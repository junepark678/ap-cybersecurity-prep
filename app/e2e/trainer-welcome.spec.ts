import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import { beginPlan, chooseProgram, endSection, questionButton, startSection } from './support/plan-flow.ts';
import { finishedRecord, questionPackage, recordKey } from './support/sitting.ts';
import { bankItems, releaseBank, serveBank } from './support/trainer-bank.ts';
import { enterTrainer } from './support/trainer-open.ts';
import { RELEASE_PROGRAMS } from '../scripts/trainer-packs.mjs';
import type {} from './support/trainer-native.ts';
import type { TrainerItem } from '../src/trainer/types.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { goalsText } from '../src/text/trainer-goals.ts';
import { setText } from '../src/text/trainer-set.ts';
import { skillsText } from '../src/text/trainer-skills.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncText } from '../src/text/trainer-sync.ts';

/**
 * The first run, placement, goals, reset and finished mock exams (#534), on the built pages over the fakes of the app's
 * native bridge. `phone` is the Trainer alone with the Reading and Writing questions of a release, so with one program; `desk` is the exam
 * app with the fixture questions, which has four. Every learner here is made up.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const NOW = Date.UTC(2027, 0, 15, 9), MINUTE = 60_000, DAY = 86_400_000;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;
const PHONE_SIZE = [412, 915] as const, DESK_SIZE = [1440, 900] as const;

let bank: string, items: Map<string, TrainerItem>, bridge: string;
test.beforeAll(async () => {
  test.setTimeout(600_000);
  // The tests of the release need its bank, which takes longer to compile than a test may take.
  releaseBank();
  bank = releaseBank(['sat-rw']);
  items = bankItems(bank);
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string | RegExp) => page.getByRole('button', { name, exact: true });
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });
const notice = (page: Page) => page.locator('.TrainerPage__notice');
const start = (page: Page) => button(page, /^Start 5 minutes: /);
const placement = (page: Page) => button(page, new RegExp(`^${goalsText.placement}: `));
const elsewhere = (page: Page) => button(page, new RegExp(`^${goalsText.elsewhere}`));
const setting = (page: Page, name: string) => page.locator('.TrainerSettings').getByRole('button', { name: new RegExp(`^${name}`) });
const question = (page: Page, n: number, of?: number) => heading(page, of ? fill(goalsText.questionOf, { n, of }) : fill(setText.question, { n }));
const asks = (page: Page) => page.getByRole('region', { name: new RegExp(`^(${[syncText.programs, ...Object.values(programNames)].join('|')})$`) });

type Record = { type: string; dev: string } & { [field: string]: unknown };
/** What this device has written itself. */
const own = (page: Page, type: string) => page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, text]) => text).join(''))
  .then(text => text.trimEnd().split('\n').map(line => JSON.parse(line) as Record).filter(record => record.type === type));

const OTHER = '00000000000000b1';
const goals = (changes: object = {}) => ({ type: 'prefs', programs: Object.fromEntries(['cy', 'bc', 'sat-rw', 'sat-math'].map(id => [id, { on: true, exam: id === 'sat-rw' ? '2027-03-13' : null }])), minutes: 10, stars: { 'sat-rw-c-01': true }, ...changes });
const given = (n: number, ok: boolean) => ({ type: 'answer', set: 'ab'.repeat(16), n, item: `sat-rw-i-01-s0${n}`, rev: 1, skill: 'sat-rw-i-01', d: 'e', kind: 'choice', given: 'a', ok, ms: 20_000, why: 'new' });
/** The records of another device, as they stand in the folder. */
function folderOf(records: object[], { dev = OTHER, at = NOW - DAY } = {}): [string, string] {
  const device = { type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' };
  return [`v1/${dev}/2027-01.jsonl`, [device, ...records].map((record, k) => `${JSON.stringify({ v: 1, id: dev.repeat(2).slice(0, 30) + String(k + 10), dev, seq: k + 1, t: at + k * 1000, ...record })}\n`).join('')];
}
const LAPTOP = [goals(), given(1, false), given(2, false), given(3, false)];

type Where = 'phone' | 'desk';
async function open(page: Page, appUrl: string, where: Where) {
  await page.goto(new URL(where === 'phone' ? 'gallery-trainer.html?platform=android' : 'index.html', appUrl).href);
  if (where === 'desk') await enterTrainer(page);
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
/** Opens the app for the first time, with what other devices have put into the folder that the learner will choose. */
async function first(page: Page, appUrl: string, where: Where, { size = where === 'phone' ? PHONE_SIZE : DESK_SIZE as readonly [number, number], folder = [] as [string, string][], release = where === 'phone' } = {}) {
  await page.setViewportSize({ width: size[0], height: size[1] });
  await page.addInitScript(shared => { if (!sessionStorage.getItem('e2e:native')) sessionStorage.setItem('e2e:native', JSON.stringify({ files: [], shared, state: 'off' })); }, folder);
  await page.addInitScript(bridge);
  await page.clock.install({ time: NOW });
  if (release) await serveBank(page, bank);
  await open(page, appUrl, where);
}
/** Types an exam date on the first page, where there is one program. */
async function typeDate(page: Page) {
  await asks(page).getByRole('button').first().click();
  await page.getByLabel(syncText.examDate).fill('2027-06-05');
  await page.getByLabel(syncText.examDate).blur();
}
/** The learner's taps, counted. */
function taps() {
  let count = 0;
  return { count: () => count, tap: async (target: ReturnType<Page['locator']>) => { count++; await target.click(); } };
}
const itemNow = (page: Page) => page.evaluate(() => (JSON.parse(window.native!.files.get('trainer/draft.json')!) as { item: string }).item);
async function answer(page: Page, right: boolean, last = false) {
  await expect(page.locator('.TrainerChoiceRow').first()).toBeVisible();
  const { answer: key } = items.get(await itemNow(page))!;
  if (key.kind !== 'choice') throw new Error('no choice question');
  await page.waitForTimeout(SETTLED);
  await page.locator(`[data-option="${key.options.find(({ correct }) => !!correct === right)!.id}"]`).click();
  await button(page, setText.check).click();
  await expect(page.locator('.TrainerChoiceRow--right')).toBeVisible();
  await page.waitForTimeout(SETTLED);
  await button(page, last ? setText.finish : setText.next).click();
}

const SIZES: [Where, readonly [number, number]][] = [['phone', PHONE_SIZE], ['phone', DESK_SIZE], ['phone', [360, 800]], ['desk', DESK_SIZE], ['desk', PHONE_SIZE], ['desk', [360, 800]]];
for (const [where, size] of SIZES) {
  test(`the first question is one tap away, and nothing had to be said: ${where} ${size.join('x')}`, async ({ page, appUrl, shot }) => {
    const violations = await recordCspViolations(page);
    await first(page, appUrl, where, { size });
    await expect(start(page)).toHaveAccessibleName(`Start 5 minutes: ${startText.fresh}`);
    // One program is no choice, so there it is not asked for.
    await expect(asks(page).getByRole('switch')).toHaveCount(where === 'phone' ? 0 : 4);
    await expectNoHorizontalOverflow(page);
    expect(await violations()).toEqual([]);
    await shot(`welcome-${where}-${size.join('x')}`, 'viewport');
    const small = await page.locator('.Trainer button, .Trainer label').evaluateAll(all => all.map(element => element.getBoundingClientRect()).filter(({ width, height }) => width && (width < 44 || height < 44)).length);
    expect(small).toBe(0);
    const { tap, count } = taps();
    await tap(start(page));
    await expect(question(page, 1)).toBeFocused();
    await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
    expect(count()).toBe(1);
    expect(await own(page, 'prefs'), 'nothing was chosen, so nothing is written').toEqual([]);
  });
}

for (const [where, wanted] of [['phone', 1], ['desk', 2]] as const) {
  test(`placement is ${wanted} tap(s) away where there is ${where === 'phone' ? 'one program' : 'a choice of them'}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, where);
    const { tap, count } = taps();
    await tap(placement(page));
    if (where === 'desk') {
      await expect(heading(page, goalsText.placement)).toBeFocused();
      await shot('placement-choice-1440x900', 'viewport');
      await tap(button(page, `${goalsText.placementStart} ${fill(goalsText.placementOf, { program: programNames['sat-rw'] })}`));
    }
    await expect(page.getByRole('heading', { level: 1 })).toContainText('Question 1 of');
    await expect(page.locator('.TrainerChoiceRow').first()).toBeVisible();
    expect(count()).toBe(wanted);
    await shot(`placement-question-${where}`, 'viewport');
  });
}

test('what is chosen on the first page is saved once, as the set starts, and is not asked again', async ({ page, appUrl, shot }) => {
  await first(page, appUrl, 'desk');
  for (const program of ['cy', 'bc', 'sat-math'] as const) await page.getByRole('switch', { name: programNames[program], exact: true }).click();
  await expect(placement(page)).toHaveAccessibleName(/questions over all units/);
  await button(page, `${syncText.addDate} ${programNames['sat-rw']}`).click();
  await page.getByLabel(syncText.examDate).fill('2027-03-13');
  await page.getByLabel(syncText.examDate).blur();
  expect(await own(page, 'prefs')).toEqual([]);
  await shot('welcome-chosen-1440x900', 'viewport');
  await page.getByRole('switch', { name: programNames['sat-rw'], exact: true }).click();
  await expect(page.getByText(goalsText.noneOn)).toBeVisible();
  await expect(start(page)).toHaveCount(0);
  await shot('welcome-none-on-1440x900', 'viewport');
  await page.getByRole('switch', { name: programNames['sat-rw'], exact: true }).click();

  await start(page).click();
  await expect(question(page, 1)).toBeFocused();
  const saved = await own(page, 'prefs');
  expect(saved).toHaveLength(1);
  expect(saved[0].programs).toEqual({ cy: { on: false }, bc: { on: false }, 'sat-rw': { exam: '2027-03-13' }, 'sat-math': { on: false } });
  expect(await itemNow(page)).toMatch(/^sat-rw|^x-/);
  await page.goBack();
  await expect(asks(page)).toHaveCount(0);
  await way(page, trainerText.settings).click();
  await expect(page.getByRole('switch', { name: programNames.cy, exact: true })).not.toBeChecked();
});

test('leaving the first page for Settings keeps what was chosen there', async ({ page, appUrl }) => {
  await first(page, appUrl, 'desk');
  await page.getByRole('switch', { name: programNames.bc, exact: true }).click();
  await way(page, trainerText.settings).click();
  await expect(page.getByRole('switch', { name: programNames.bc, exact: true })).not.toBeChecked();
  expect(await own(page, 'prefs')).toHaveLength(1);
  await way(page, trainerText.start).click();
  await expect(asks(page), 'the goals are set, so they are not asked').toHaveCount(0);
  await expect(start(page)).toBeVisible();
});

test('goals that cannot be saved stop the start, and trying again saves them once', async ({ page, appUrl, shot }) => {
  await first(page, appUrl, 'desk');
  await page.getByRole('switch', { name: programNames.bc, exact: true }).click();
  await page.evaluate(() => window.native!.fail('append', 'no-space'));
  await start(page).click();
  await expect(notice(page)).toBeVisible();
  await shot('welcome-unsaved-1440x900', 'viewport');
  // Changing one's mind before the second try is part of it.
  for (const program of ['cy', 'bc'] as const) await page.getByRole('switch', { name: programNames[program], exact: true }).click();
  await page.evaluate(() => window.native!.fail('append', null));
  await button(page, trainerText.tryAgain).click();
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Question 1');
  expect((await own(page, 'prefs')).map(({ programs }) => programs)).toEqual([{ cy: { on: false }, bc: { on: true } }]);
});

for (const [where, size] of [['phone', PHONE_SIZE], ['desk', DESK_SIZE]] as const) {
  test(`the folder of another device brings its progress and goals before anything is asked or written: ${where}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, where, { folder: [folderOf(LAPTOP)], release: true });
    const name = (label: string) => `${label}-${where}-${size.join('x')}`;
    // A date is typed first, so that there is something to compete with.
    await asks(page).getByRole('button').first().click();
    await page.getByLabel(syncText.examDate).fill('2027-06-05');
    const { tap, count } = taps();
    await tap(elsewhere(page));
    await expect(button(page, syncText.chooseFolder)).toBeVisible();
    await shot(name('join'), 'viewport');
    await tap(button(page, syncText.chooseFolder));
    await expect(button(page, syncText.useFolder)).toBeVisible();
    await shot(name('join-review'), 'viewport');
    await tap(button(page, syncText.useFolder));
    // Back at Start by itself, with the other device's progress and length.
    await expect(heading(page, trainerText.area)).toBeFocused();
    await expect(button(page, 'Start 10 minutes: 1 due')).toBeVisible();
    await expect(asks(page)).toHaveCount(0);
    await expect(elsewhere(page)).toHaveCount(0);
    await shot(name('joined'), 'viewport');
    expect(await own(page, 'prefs'), 'what was typed here gives way').toEqual([]);
    await tap(button(page, 'Start 10 minutes: 1 due'));
    await expect(question(page, 1)).toBeFocused();
    expect(count()).toBe(4);
    await page.goBack();
    await way(page, trainerText.settings).click();
    await expect(page.getByLabel(syncText.examDate)).toHaveValue('2027-03-13');
    await expect(setting(page, goalsText.stars)).toContainText('1');
    expect(await own(page, 'prefs')).toEqual([]);
  });

  test(`a folder that is still empty says so, lets the learner begin, and brings the goals when they arrive: ${where}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, where, { release: true });
    const name = (label: string) => `${label}-${where}-${size.join('x')}`;
    await elsewhere(page).click();
    await button(page, syncText.chooseFolder).click();
    await expect(heading(page, trainerText.area)).toBeFocused();
    await expect(page.getByRole('region', { name: goalsText.waitingTitle })).toContainText(goalsText.waiting);
    await expect(asks(page), 'what is not there yet keeps nothing from being chosen here').toBeVisible();
    await expectNoHorizontalOverflow(page);
    await shot(name('waiting'), 'viewport');
    await button(page, goalsText.waitingFolder).click();
    await expect(heading(page, syncText.title)).toBeFocused();
    await page.goBack();
    // Begun without them. Nothing about goals is written, so none of the other device's is lost.
    await start(page).click();
    await expect(question(page, 1)).toBeFocused();
    await page.goBack();
    expect(await own(page, 'prefs')).toEqual([]);
    await page.evaluate(([path, text]) => { window.native!.shared.set(path, text); }, folderOf(LAPTOP));
    await page.clock.fastForward(MINUTE);
    await expect(button(page, 'Start 10 minutes: 1 due')).toBeVisible();
    await way(page, trainerText.settings).click();
    await expect(page.getByLabel(syncText.examDate)).toHaveValue('2027-03-13');
  });
}

test('while the first page waits for the folder, what arrives turns it into Start by itself', async ({ page, appUrl }) => {
  await first(page, appUrl, 'phone');
  await elsewhere(page).click();
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByRole('region', { name: goalsText.waitingTitle })).toBeVisible();
  await typeDate(page);
  await page.evaluate(([path, text]) => { window.native!.shared.set(path, text); }, folderOf(LAPTOP));
  await page.clock.fastForward(MINUTE);
  await expect(button(page, 'Start 10 minutes: 1 due')).toBeVisible();
  await expect(page.getByRole('region', { name: goalsText.waitingTitle })).toHaveCount(0);
  await way(page, trainerText.settings).click();
  await expect(page.getByLabel(syncText.examDate)).toHaveValue('2027-03-13');
  expect(await own(page, 'prefs'), 'the goals that arrived win over the date typed here').toEqual([]);
});

test('a date typed on the first page is kept when the folder then holds nothing', async ({ page, appUrl, shot }) => {
  await first(page, appUrl, 'phone');
  await typeDate(page);
  await elsewhere(page).click();
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByRole('region', { name: goalsText.waitingTitle })).toBeVisible();
  await expect(page.getByLabel(syncText.examDate)).toHaveValue('2027-06-05');
  expect(await own(page, 'prefs')).toEqual([]);
  await shot('waiting-with-a-date-412x915', 'viewport');
  await start(page).click();
  await expect(question(page, 1)).toBeFocused();
  expect((await own(page, 'prefs')).map(({ programs, minutes, stars }) => ({ programs, minutes, stars }))).toEqual([{ programs: { 'sat-rw': { exam: '2027-06-05' } } }]);
  await page.goBack();
  await way(page, trainerText.settings).click();
  await expect(page.getByLabel(syncText.examDate)).toHaveValue('2027-06-05');
});

for (const size of [PHONE_SIZE, [360, 800], DESK_SIZE] as const) {
  test(`placement is left, resumed after a restart, and ends with a summary by unit: ${size.join('x')}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    await first(page, appUrl, 'phone', { size });
    const name = (label: string) => `${label}-${size.join('x')}`;
    await placement(page).click();
    for (let n = 1; n <= 3; n++) {
      await expect(question(page, n, 12)).toBeFocused();
      await answer(page, n !== 2);
    }
    await expect(question(page, 4, 12)).toBeFocused();
    await page.goBack();
    await expect(button(page, `${goalsText.placementResume}, 3 of 12 done`)).toBeVisible();
    await shot(name('placement-interrupted'), 'viewport');
    await open(page, appUrl, 'phone');
    // Its page offers to go on as well.
    await way(page, trainerText.settings).click();
    await setting(page, goalsText.placement).click();
    await expect(page.getByText('3 of 12 done')).toBeVisible();
    await shot(name('placement-page'), 'viewport');
    await button(page, goalsText.placementResume).click();
    for (let n = 4; n <= 12; n++) {
      await expect(question(page, n, 12)).toBeFocused();
      await answer(page, n % 3 !== 0, n === 12);
    }
    await expect(heading(page, goalsText.placementDone)).toBeFocused();
    const units = page.getByRole('region', { name: goalsText.units });
    // Each unit of the questions, with what the log holds of it.
    const answers = await own(page, 'answer');
    const byUnit = new Map<string, [number, number]>();
    for (const { skill, ok } of answers) {
      const unit = String(skill).replace(/-\d+$/, ''), [right, all] = byUnit.get(unit) ?? [0, 0];
      byUnit.set(unit, [right + (ok ? 1 : 0), all + 1]);
    }
    expect(answers).toHaveLength(12);
    expect(byUnit.size).toBeGreaterThan(1);
    for (const [right, count] of byUnit.values()) await expect(units).toContainText(fill(goalsText.unitRight, { right, count }));
    await expect(units.getByRole('listitem')).toHaveCount(byUnit.size);
    await expect(units).toContainText(goalsText.placementMeans);
    await expect(page.locator('.TrainerPage')).not.toContainText(/%|score/i);
    await expectNoHorizontalOverflow(page);
    await shot(name('placement-summary'), 'viewport');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
    await shot(name('placement-summary-end'), 'viewport');
    // Done goes back to where the set was opened.
    await button(page, skillsText.done).click();
    await expect(heading(page, goalsText.placement)).toBeFocused();
    await way(page, trainerText.start).click();
    await expect(start(page)).toBeVisible();
    // Placement stays in Settings, with what it found.
    await way(page, trainerText.settings).click();
    await setting(page, goalsText.placement).click();
    await shot(name('placement-again'), 'viewport');
    await button(page, goalsText.placementView).click();
    await expect(heading(page, goalsText.placementDone)).toBeFocused();
    await button(page, 'Start 5 minutes').click();
    await expect(question(page, 1)).toBeFocused();
    expect((await own(page, 'set_start')).map(({ mode, program }) => [mode, program])).toEqual([['placement', 'sat-rw'], ['quick', null]]);
  });
}

for (const [where, size] of [['phone', PHONE_SIZE], ['desk', DESK_SIZE]] as const) {
  test(`goals are changed in Settings, and another device sees the latest: ${where}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, where, { folder: [folderOf(LAPTOP)] });
    const name = (label: string) => `${label}-${where}-${size.join('x')}`;
    await elsewhere(page).click();
    await button(page, syncText.chooseFolder).click();
    await button(page, syncText.useFolder).click();
    await expect(heading(page, trainerText.area)).toBeFocused();
    await way(page, trainerText.settings).click();
    await expectNoHorizontalOverflow(page);
    await shot(name('settings'), 'viewport');
    await setting(page, goalsText.stars).click();
    await expect(heading(page, goalsText.stars)).toBeFocused();
    const starred = page.locator('.StarRow[aria-pressed="true"]');
    await expect(starred).toHaveCount(where === 'phone' ? 1 : await starred.count());
    await page.locator('.StarRow').last().click();
    await expect(page.locator('.StarRow').last()).toHaveAttribute('aria-pressed', 'true');
    await expectNoHorizontalOverflow(page);
    await shot(name('stars'), 'viewport');
    await expect.poll(() => own(page, 'prefs')).toHaveLength(1);
    const [mine] = await own(page, 'prefs');
    expect(Object.values(mine.stars as object), 'the one star, and nothing else').toEqual([true]);
    expect([mine.minutes, mine.programs]).toEqual([undefined, undefined]);
    // It is in the folder, for the other device to read.
    await page.clock.fastForward(MINUTE);
    await expect.poll(() => page.evaluate(id => [...window.native!.shared.values()].join('').includes(id), String(mine.id))).toBe(true);
    // Later, the other device takes both stars away.
    await page.evaluate(([path, text]) => { window.native!.shared.set(path, text); }, folderOf([...LAPTOP, goals({ stars: { 'sat-rw-c-01': false, ...Object.fromEntries(Object.keys(mine.stars as object).map(skill => [skill, false])) }, t: NOW + 10 * MINUTE })]));
    await page.clock.fastForward(MINUTE);
    await expect(starred).toHaveCount(0);
  });

  test(`a reset says what stops counting, asks once and deletes nothing: ${where}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, where, { folder: [folderOf(LAPTOP)], release: true });
    const name = (label: string) => `${label}-${where}-${size.join('x')}`;
    await way(page, trainerText.settings).click();
    await setting(page, goalsText.reset).click();
    await expect(page.getByText(goalsText.resetNone)).toBeVisible();
    await shot(name('reset-nothing'), 'viewport');
    await way(page, trainerText.start).click();
    await elsewhere(page).click();
    await button(page, syncText.chooseFolder).click();
    await button(page, syncText.useFolder).click();
    await start(page).or(button(page, /^Start 10 minutes/)).click();
    await answer(page, true);
    await page.goBack();
    await way(page, trainerText.settings).click();
    await setting(page, goalsText.reset).click();
    await expectNoHorizontalOverflow(page);
    await shot(name('reset'), 'viewport');
    const held = await page.evaluate(() => [...window.native!.files].filter(([path]) => /own|seen/.test(path)).map(([, text]) => text));

    const row = page.getByRole('button', { name: /^Central Ideas and Details/ });
    await row.click();
    const dialog = page.getByRole('dialog', { name: fill(goalsText.resetAsk, { skill: 'Central Ideas and Details' }) });
    await expect(dialog).toContainText(/\d answers will stop counting\. The skill becomes new\./);
    await expect(dialog.getByRole('button', { name: goalsText.resetNo, exact: true }).last()).toBeFocused();
    await shot(name('reset-ask'), 'viewport');
    await dialog.getByRole('button', { name: goalsText.resetNo, exact: true }).last().click();
    await expect(dialog).toHaveCount(0);
    await expect(row).toBeFocused();
    expect(await own(page, 'reset')).toEqual([]);

    await row.click();
    await page.evaluate(() => window.native!.fail('append', 'no-space'));
    await dialog.getByRole('button', { name: goalsText.resetYes, exact: true }).click();
    await expect(notice(page)).toContainText(goalsText.resetFailed);
    await shot(name('reset-failed'), 'viewport');
    await button(page, trainerText.tryAgain).click();
    await expect(notice(page)).toContainText(goalsText.resetFailed);
    await page.evaluate(() => window.native!.fail('append', null));
    await button(page, trainerText.tryAgain).click();
    await expect(row).toHaveCount(0);
    await expect(page.getByText(/no longer counts?\.$/)).toBeVisible();
    await expect(heading(page, goalsText.reset)).toBeFocused();
    expect(await own(page, 'reset'), 'tried three times, written once').toHaveLength(1);

    await button(page, goalsText.resetAll).or(page.locator('.TrainerPage__body', { hasText: goalsText.resetNone })).first().waitFor();
    if (await button(page, goalsText.resetAll).count()) {
      await button(page, goalsText.resetAll).click();
      await page.getByRole('dialog').getByRole('button', { name: goalsText.resetYes, exact: true }).click();
      await expect(page.getByText(/no longer counts?\.$/)).toBeVisible();
    }
    await expect(page.getByText(goalsText.resetNone)).toBeVisible();
    await shot(name('reset-done'), 'viewport');
    const after = await page.evaluate(() => [...window.native!.files].filter(([path]) => /own|seen/.test(path)).map(([, text]) => text).join(''));
    for (const text of held) expect(after).toContain(text);
    expect((await own(page, 'reset'))[0]).toMatchObject({ scope: 'sat-rw-i-01', upto: { [OTHER]: 5 } });
    await way(page, trainerText.start).click();
    await expect(button(page, `Start 10 minutes: ${startText.fresh}`)).toBeVisible();
  });
}

test('finished mock exams are used once, on the desktop, and stay as they are', async ({ page, appUrl, shot }) => {
  test.setTimeout(120_000);
  await page.setViewportSize({ width: DESK_SIZE[0], height: DESK_SIZE[1] });
  await page.addInitScript(bridge);
  await page.clock.install({ time: NOW });
  const pack = questionPackage('fx-mini');
  const pick = (number: number, option: 'A' | 'B' | 'C' | 'D') => ({ type: 'selectOption', question: number, option }) as const;
  const record = JSON.stringify(finishedRecord({ id: 'mock-one', pack, at: NOW - 2 * DAY, section1: [pick(1, 'B'), pick(2, 'A'), pick(3, 'A'), pick(6, 'A')], minutes: [5, 5] }));
  await page.addInitScript(([key, value]) => { if (!localStorage.getItem(key)) localStorage.setItem(key, value); }, [recordKey('mock-one'), record]);
  await page.goto(new URL('index.html', appUrl).href);

  // The adaptive form is sat in the exam app itself, so that its own store writes the attempt.
  await chooseProgram(page, 'Reading, Writing and Math');
  await beginPlan(page, 'Synthetic Adaptive Routing');
  for (let section = 1; section <= 4; section++) {
    await startSection(page);
    if (section < 3) for (const [k, option] of ['A', 'A', 'B'].entries()) {
      await page.locator(`[role="radio"][data-option="${option}"]`).check();
      await button(page, 'Next').press('Enter');
      await expect(questionButton(page)).toHaveAccessibleName(`Question ${k + 2} of 27`);
    }
    await endSection(page);
    if (section === 2) await button(page, /^Skip Break/).or(button(page, 'Resume Testing')).first().click();
  }
  await expect.poll(() => page.evaluate(() => Object.entries(localStorage).filter(([key]) => key.startsWith('apcy:v2:attempt:')).map(([, raw]) => (JSON.parse(raw) as { snapshot: { state: { phase: { kind: string } } } }).snapshot.state.phase.kind))).toEqual(['finished']);
  const stored = () => page.evaluate(() => Object.fromEntries(Object.entries(localStorage).filter(([key]) => /^apcy:v[12]:/.test(key))));

  await page.goto(new URL('index.html', appUrl).href);
  const before = await stored();
  await button(page, trainerText.homeOpen).click();
  const row = button(page, new RegExp(`^${goalsText.mocks}`));
  await expect(row).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await shot('welcome-mocks-1440x900', 'viewport');
  await row.click();
  await expect(heading(page, goalsText.mocks)).toBeFocused();
  const list = page.locator('.GoalsPage .TrainerList > li');
  await expect(list).toHaveCount(2);
  await expect(list.first()).toContainText(goalsText.mocksNew);
  await expectNoHorizontalOverflow(page);
  await shot('mocks-1440x900', 'viewport');
  await page.setViewportSize({ width: PHONE_SIZE[0], height: PHONE_SIZE[1] });
  await expectNoHorizontalOverflow(page);
  await shot('mocks-412x915', 'viewport');
  await page.evaluate(() => window.native!.fail('append', 'no-space'));
  await button(page, goalsText.mocksUse).click();
  await expect(notice(page)).toContainText(goalsText.mocksUnsaved);
  await page.evaluate(() => window.native!.fail('append', null));
  await button(page, trainerText.tryAgain).click();
  await expect(page.getByText(goalsText.mocksDone)).toBeVisible();
  await expect(heading(page, goalsText.mocks)).toBeFocused();
  await expect(button(page, goalsText.mocksUse)).toHaveCount(0);
  await expect(list.filter({ hasText: new RegExp(`${goalsText.mocksUsed}$`) })).toHaveCount(2);
  await shot('mocks-used-412x915', 'viewport');
  await page.setViewportSize({ width: DESK_SIZE[0], height: DESK_SIZE[1] });
  const evidence = await own(page, 'evidence');
  expect(evidence.filter(({ attempt }) => attempt === 'mock-one').map(({ question: of, skill, ok }) => [of, skill, ok])).toEqual([['q01', 'cy-1-1', true], ['q02', 'cy-1-2', false], ['q03', 'cy-2-1', true], ['q06', 'cy-5-3', true]]);
  expect(new Set(evidence.map(({ attempt }) => attempt)).size).toBe(2);
  // Cybersecurity: the level and the end of the attempt. SAT: neither is known.
  const known = (of: Record[]) => new Set(of.map(({ form, d, taken }) => `${String(form)} ${d === null ? 'no level' : 'level'} ${String(taken)}`));
  expect(known(evidence.filter(({ attempt }) => attempt === 'mock-one'))).toEqual(new Set([`fx-mini level ${NOW - 2 * DAY + 10 * MINUTE}`]));
  expect([...known(evidence.filter(({ attempt }) => attempt !== 'mock-one'))]).toEqual([expect.stringMatching(/^\S+ no level null$/)]);
  expect(new Set(evidence.map(({ id }) => id)).size).toBe(evidence.length);

  // Asked again, there is nothing left to use, and no attempt was touched.
  await way(page, trainerText.start).click();
  await expect(row).toHaveCount(0);
  await expect(start(page)).toBeVisible();
  await shot('welcome-after-mocks-1440x900', 'viewport');
  await way(page, trainerText.settings).click();
  await setting(page, goalsText.mocks).click();
  await expect(list).toHaveCount(2);
  await expect(button(page, goalsText.mocksUse)).toHaveCount(0);
  expect(await stored()).toEqual(before);
  expect(before[recordKey('mock-one')]).toBe(record);
  // The files of the exams were let go, so the exam app reads its results as ever.
  await way(page, trainerText.home).click();
  await expect(button(page, trainerText.homeOpen)).toBeFocused();
});

test('finished mock exams are not offered on the phone, nor for a program without questions', async ({ page, appUrl }) => {
  const record = JSON.stringify(finishedRecord({ id: 'mock-one', pack: questionPackage('fx-mini'), at: NOW - DAY, section1: [{ type: 'selectOption', question: 1, option: 'B' }], minutes: [5, 5] }));
  await page.addInitScript(([key, value]) => { localStorage.setItem(key, value); }, [recordKey('mock-one'), record]);
  await first(page, appUrl, 'desk', { release: true });
  await expect(start(page)).toBeVisible();
  await expect(button(page, new RegExp(`^${goalsText.mocks}`))).toHaveCount(0);
  await open(page, appUrl, 'phone');
  await expect(button(page, new RegExp(`^${goalsText.mocks}`))).toHaveCount(0);
  await way(page, trainerText.settings).click();
  await expect(setting(page, goalsText.placement)).toBeVisible();
  await expect(setting(page, goalsText.mocks)).toHaveCount(0);
});

test('works at 200% zoom, with forced colours and with reduced motion', async ({ page, appUrl, shot }) => {
  test.setTimeout(90_000);
  await first(page, appUrl, 'phone');
  await start(page).click();
  await answer(page, false);
  await page.goBack();
  const pages = async (label: string) => {
    await way(page, trainerText.settings).click();
    for (const name of [goalsText.stars, goalsText.placement, goalsText.reset]) {
      await setting(page, name).click();
      await expect(heading(page, name)).toBeFocused();
      await expectNoHorizontalOverflow(page);
      await shot(`${label}-${name.split(' ')[0].toLowerCase()}`, 'viewport');
      if (name !== goalsText.reset) await page.goBack();
    }
    await button(page, goalsText.resetAll).click();
    const dialog = page.getByRole('dialog'), keep = dialog.getByRole('button', { name: goalsText.resetNo, exact: true }).last();
    await expect(keep).toBeFocused();
    await expect(dialog.getByRole('heading')).toBeInViewport({ ratio: 1 });
    await shot(`${label}-ask`, 'viewport');
    for (const target of [dialog.getByRole('button', { name: goalsText.resetYes, exact: true }), keep]) {
      await target.scrollIntoViewIfNeeded();
      await expect(target).toBeInViewport({ ratio: 1 });
    }
    await keep.click();
    await way(page, trainerText.start).click();
  };
  for (const [width, height, name] of [[480, 270, '960x540'], [720, 450, '1440x900'], [320, 458, '640x916']] as const) {
    await page.setViewportSize({ width, height });
    await pages(`zoom-200-${name}`);
  }
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await page.setViewportSize({ width: PHONE_SIZE[0], height: PHONE_SIZE[1] });
  await pages('forced-colours');
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

test('the first page works at 200% zoom, with forced colours and with reduced motion', async ({ page, appUrl, shot }) => {
  await first(page, appUrl, 'phone');
  await typeDate(page);
  const field = page.getByLabel(syncText.examDate), remove = asks(page).getByRole('button', { name: new RegExp(`^${syncText.removeDate}`) });
  for (const [width, height, name] of [[480, 270, '960x540'], [720, 450, '1440x900'], [320, 458, '640x916']] as const) {
    await page.setViewportSize({ width, height });
    await expectNoHorizontalOverflow(page);
    for (const target of [start(page), placement(page), elsewhere(page), field, remove]) {
      await target.scrollIntoViewIfNeeded();
      await expect(target).toBeInViewport({ ratio: 1 });
    }
    const [a, b] = [(await field.boundingBox())!, (await remove.boundingBox())!];
    expect(Math.abs(a.y + a.height / 2 - b.y - b.height / 2), 'beside its field').toBeLessThan(2);
    await shot(`zoom-200-welcome-${name}`, 'viewport');
  }
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await page.setViewportSize({ width: PHONE_SIZE[0], height: PHONE_SIZE[1] });
  await expectNoHorizontalOverflow(page);
  await shot('forced-colours-welcome', 'viewport');
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});

test('at twice the text size, as a phone’s settings can make it, nothing stays over the first page', async ({ page, appUrl, shot }) => {
  await first(page, appUrl, 'phone', { release: false });
  await serveBank(page, releaseBank());
  await open(page, appUrl, 'phone');
  const scroller = page.locator('.TrainerPage'), action = page.locator('.TrainerPage__action'), header = page.locator('.TrainerPage__header');
  const top = async (target: typeof action) => (await target.boundingBox())!.y;
  // At the usual size the buttons wait under the thumb.
  await expect(start(page)).toBeInViewport({ ratio: 1 });
  await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
  await expectNoHorizontalOverflow(page);
  // The introduction can be read to its end, and the buttons come after everything else.
  await expect(action).not.toBeInViewport();
  expect(await top(action)).toBeGreaterThanOrEqual(await page.locator('.TrainerPage__body').evaluate(element => element.getBoundingClientRect().bottom) - 1);
  await shot('text-200-welcome', 'viewport');
  const [before, title] = [await top(action), await top(header)];
  await scroller.evaluate(element => { element.scrollTop = 200; });
  expect([before - await top(action), title - await top(header)]).toEqual([200, 200]);
  for (const target of [placement(page), start(page)]) {
    await target.scrollIntoViewIfNeeded();
    await expect(target).toBeInViewport({ ratio: 1 });
  }
  await shot('text-200-welcome-end', 'viewport');
  await start(page).click();
  await expect(question(page, 1)).toBeFocused();
});

for (const size of [PHONE_SIZE, DESK_SIZE] as const) {
  test(`the first page of the release asks which of its programs are wanted: ${size.join('x')}`, async ({ page, appUrl, shot }) => {
    await first(page, appUrl, 'phone', { size, release: false });
    await serveBank(page, releaseBank());
    await open(page, appUrl, 'phone');
    // With one program there is nothing to choose.
    const several = RELEASE_PROGRAMS.length > 1;
    await expect(asks(page)).toBeVisible();
    await expect(asks(page).getByRole('switch', { checked: true })).toHaveCount(several ? RELEASE_PROGRAMS.length : 0);
    await expect(asks(page).getByText(syncText.programsAsk)).toHaveCount(several ? 1 : 0);
    await shot(`welcome-release-${size.join('x')}`, 'viewport');
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));
    await shot(`welcome-release-${size.join('x')}-end`, 'viewport');
  });
}
