import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { appRoot } from './support/paths.ts';
import { expectFits } from './support/trainer-page.ts';
import type {} from './support/trainer-native.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { chooseText } from '../src/text/trainer-choose.ts';
import { goalsText } from '../src/text/trainer-goals.ts';
import { comingText, nextText } from '../src/text/trainer-next.ts';
import { numbersText } from '../src/text/trainer-progress.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';
import { startText } from '../src/text/trainer-start.ts';

/**
 * Next up (#674), on the built pages over the fakes of the app's native bridge and the fixture bank: `phone` is the
 * Trainer alone as Android has it, `desk` the exam app. Opening the page again is the app opened after it was killed.
 * Every learner here is made up. The specs of Start and of timed sets hold for the other way.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const NOW = Date.UTC(2027, 0, 15, 9), MINUTE = 60_000, DAY = 86_400_000;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;
const OTHER = '00000000000000b1';
type Host = 'phone' | 'desk';
const HOSTS = [['phone', 412, 915], ['desk', 1440, 900]] as const;

let bridge: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

const button = (page: Page, name: string | RegExp) => page.getByRole('button', { name, exact: true });
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });
const title = (page: Page) => page.getByRole('heading', { level: 1 });
const move = (page: Page) => page.getByRole('switch', { name: nextText.name, exact: true });
const entry = (page: Page) => page.locator('.TrainerChoiceRow, .TrainerEntry').first();
const verdict = (page: Page) => page.getByRole('heading', { name: setText.explanation });
const primary = (page: Page) => page.locator('.TrainerButton--primary');
/** What there is to say: over the page, and of a question under its buttons. */
const notice = (page: Page) => page.locator('.TrainerPage:not(:has(.TrainerSet__notices)) .TrainerPage__notice, .TrainerSet__notices[role="status"]');
/** The button of the first page, which says nothing of a length while Next up is on. */
const begin = (page: Page) => button(page, `${startText.start}: ${startText.fresh}`);

type Record = { type: string; dev: string } & { [field: string]: unknown };
/** The records of that type that this device wrote itself, oldest first. */
const own = (page: Page, type?: string): Promise<Record[]> => page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, text]) => text).join(''))
  .then(text => text.trimEnd().split('\n').filter(Boolean).map(line => JSON.parse(line) as Record).filter(record => !type || record.type === type));

/** Lines of another device, three answers each on some skills of every program. */
function history(dev = OTHER, at = NOW - 4 * DAY): string {
  const set = 'ab'.repeat(16), skills = ['sat-rw-c-01', 'sat-rw-c-03', 'cy-3-4', 'bc-u3-chain', 'sat-m-a-01'];
  return [{ type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, { type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] },
    ...skills.flatMap((skill, s) => [0, 1, 2].map(k => ({ type: 'answer', set, n: s * 3 + k + 1, item: `x-old-${s}${k}1`, rev: 1, skill, d: 'e', kind: 'choice', given: 'a', ok: (s + k) % 2 === 0, ms: 20_000, why: 'new' }))),
    { type: 'set_end', set, reason: 'done', ms: 300_000 },
  ].map((record, k) => `${JSON.stringify({ v: 1, id: dev.repeat(2).slice(0, 30) + String(k + 10), dev, seq: k + 1, t: at + k * 1000, ...record })}\n`).join('');
}

const address = (appUrl: string, host: Host, next = 'default') => new URL(host === 'phone' ? `gallery-trainer.html?platform=android&next=${next}` : `index.html?next=${next}`, appUrl).href;
interface Made { files?: [string, string][]; shared?: [string, string][]; state?: string; kept?: { [key: string]: string }; pieces?: boolean }
/** The skills of the fixture bank that have something short to read, which is all of them. */
const SHEETS = ['cy-1-1', 'cy-1-2', 'cy-3-4', 'bc-u3-chain', 'bc-u3-implicit', 'bc-u6-ftc-evaluate', 'sat-rw-i-01', 'sat-rw-c-01', 'sat-rw-c-03', 'sat-m-a-01', 'sat-m-a-02', 'sat-m-am-01'];
/**
 * A device before the app is opened on it for the first time: one with a history, unless `files` says otherwise. The
 * answers of most tests are right or wrong as it happens, so that what a miss brings to read has been read on it already.
 */
async function device(page: Page, { files = [[`trainer/seen/${OTHER}.jsonl`, history()]], shared = [], state = 'off', kept = {}, pieces = false }: Made = {}) {
  if (!pieces) kept = { 'apcy:next-up-read': JSON.stringify({ on: null, had: Object.fromEntries(SHEETS.map(skill => [skill, NOW])) }), ...kept };
  await page.addInitScript(([native, kept]) => {
    if (!sessionStorage.getItem('e2e:native')) {
      sessionStorage.setItem('e2e:native', native);
      for (const [key, value] of Object.entries(kept)) localStorage.setItem(key, value);
    }
    // Every tap, by the browser's own count.
    addEventListener('pointerdown', event => { if (event.isTrusted) sessionStorage.setItem('e2e:taps', String(Number(sessionStorage.getItem('e2e:taps')) + 1)); }, true);
  }, [JSON.stringify({ files, shared, state }), kept] as const);
  await page.addInitScript(bridge);
  await page.clock.install({ time: NOW });
}
const taps = (page: Page) => page.evaluate(() => Number(sessionStorage.getItem('e2e:taps')));
const ON = { 'apcy:next-up': 'on', 'apcy:opens-in-trainer': '1' };

/** The question on screen: its skill, and its words. */
async function question(page: Page) {
  await expect(entry(page)).toBeVisible();
  await expect(verdict(page)).toHaveCount(0);
  return { skill: await title(page).innerText(), words: await wordsOf(page) };
}
/** What the question says, without what there is to say besides under its buttons. */
const wordsOf = (page: Page) => page.locator('.TrainerQuestion').evaluate(element => {
  const copy = element.cloneNode(true) as Element;
  for (const notices of copy.querySelectorAll('.TrainerSet__notices')) notices.remove();
  return copy.textContent;
});
/** The control that says what is asked. */
const asked = (page: Page, words: string) => button(page, fill(nextText.choose, { choice: words }));
/** Chooses the first option, or types a 1, with one tap, and leaves it unchecked. */
async function enter(page: Page) {
  if (await page.locator('.TrainerChoiceRow').count()) await page.locator('[data-option]').first().click();
  else {
    await page.locator('.TrainerEntry__field').click();
    await page.keyboard.type('1');
  }
}
async function check(page: Page) {
  await page.waitForTimeout(SETTLED);
  await button(page, setText.check).click();
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
}
/** The skill that comes next, which stands beside the button. The button's name says it too. */
async function coming(page: Page) {
  const skill = await page.locator('.Coming > span').first().innerText();
  await expect(primary(page)).toHaveAccessibleName(new RegExp(`^${fill(nextText.coming, { skill })}`));
  return skill;
}

for (const [host, width, height] of HOSTS) {
  test(`the opened app shows a question, and ten follow each other with one press between them: ${host}`, async ({ page, appUrl }) => {
    test.setTimeout(60_000);
    await page.setViewportSize({ width, height });
    await device(page, { kept: host === 'desk' ? ON : {} });
    await page.goto(address(appUrl, host));
    await question(page);
    expect(await taps(page), 'from the opened app to a question').toBe(0);
    for (let n = 1; n <= 10; n++) {
      await enter(page);
      await check(page);
      expect(await taps(page)).toBe(3 * n - 1);
      const named = await coming(page);
      await primary(page).click();
      await expect(verdict(page)).toHaveCount(0);
      expect((await question(page)).skill, 'the button named it').toBe(named);
    }
    expect(await taps(page), 'choose, Check and the next one, ten times').toBe(30);
    expect(await own(page, 'answer')).toHaveLength(10);
    for (const words of [setText.finish, setText.leave, skillsText.done]) await expect(button(page, words)).toHaveCount(0);
  });

  test(`opening and closing the app writes nothing, and the question stays the same: ${host}`, async ({ page, appUrl }) => {
    test.setTimeout(60_000);
    await page.setViewportSize({ width, height });
    await device(page, { kept: host === 'desk' ? ON : {} });
    await page.goto(address(appUrl, host));
    const first = await question(page);
    for (let k = 0; k < 10; k++) {
      await page.clock.fastForward(MINUTE);
      await page.goto(address(appUrl, host));
      expect(await question(page)).toEqual(first);
    }
    expect((await own(page)).filter(({ type }) => type !== 'device')).toEqual([]);
    expect(await taps(page)).toBe(0);
  });

  test(`a killed app comes back to the question, to what was entered and to the explanation: ${host}`, async ({ page, appUrl }) => {
    await page.setViewportSize({ width, height });
    await device(page, { kept: host === 'desk' ? ON : {} });
    const again = async () => { await page.goto(address(appUrl, host)); await expect(entry(page)).toBeVisible(); };
    await again();
    const first = await question(page);
    await again();
    expect(await question(page)).toEqual(first);

    await enter(page);
    const entered = () => page.evaluate(() => document.querySelector('.TrainerChoice--selected')?.closest('[data-row]')?.getAttribute('data-row') ?? document.querySelector<HTMLInputElement>('.TrainerEntry__field')?.value);
    const mine = await entered();
    expect(mine).toBeTruthy();
    await expect.poll(async () => (await own(page, 'set_start')).length).toBe(1);
    await again();
    expect((await question(page)).skill).toBe(first.skill);
    expect(await entered()).toBe(mine);

    await check(page);
    const named = await coming(page);
    await again();
    await expect(verdict(page)).toBeVisible();
    expect(await coming(page)).toBe(named);
    await page.waitForTimeout(SETTLED);
    await primary(page).click();
    await expect(verdict(page)).toHaveCount(0);
    expect((await question(page)).skill).toBe(named);
    // Going to another section and back is no different.
    const second = await question(page);
    await way(page, trainerText.skills).click();
    await way(page, trainerText.start).click();
    expect(await question(page)).toEqual(second);
    expect(await own(page, 'answer')).toHaveLength(1);
    expect(await own(page, 'set_start')).toHaveLength(1);
    expect(await own(page, 'set_end')).toHaveLength(0);
  });

  test(`the switch takes a question, an entry and an explanation from one way to the other: ${host}`, async ({ page, appUrl }) => {
    test.setTimeout(60_000);
    await page.setViewportSize({ width, height });
    await device(page, { kept: host === 'desk' ? ON : {} });
    await page.goto(address(appUrl, host));

    // Only looked at: nothing was begun, so Start offers a set.
    await question(page);
    await move(page).click();
    await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
    await expect(move(page)).not.toBeChecked();
    expect(await own(page, 'set_start')).toHaveLength(0);
    await move(page).click();

    // An entry stays, and its set goes on as a timed one.
    await question(page);
    const words = await wordsOf(page);
    await enter(page);
    await expect.poll(async () => (await own(page, 'set_start')).length).toBe(1);
    await move(page).click();
    await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));
    await expect.poll(() => wordsOf(page)).toBe(words);
    await expect(page.locator('.TrainerChoice--selected, .TrainerEntry__field')).toHaveCount(1);
    await expect(move(page), 'the switch is on Start and over the questions of Next up, nowhere else').toHaveCount(0);

    // Back on, from the middle of that set.
    await button(page, setText.leave).click();
    await expect(button(page, /^Continue, /)).toBeVisible();
    await move(page).click();
    await expect.poll(() => wordsOf(page)).toBe(words);
    await expect(page.locator('.TrainerChoice--selected, .TrainerEntry__field')).toHaveCount(1);

    // The explanation stays too, in both directions.
    await check(page);
    await move(page).click();
    await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));
    await expect(verdict(page)).toBeVisible();
    await expect(button(page, setText.next)).toBeVisible();
    await button(page, setText.leave).click();
    await move(page).click();
    await expect(verdict(page)).toBeVisible();
    await expect(primary(page)).toHaveAccessibleName(/^Next: /);
    expect(await own(page, 'answer')).toHaveLength(1);
    expect(await own(page, 'set_start')).toHaveLength(1);
    expect(await own(page, 'set_end')).toHaveLength(0);

    // And off survives a restart.
    await move(page).click();
    await page.goto(address(appUrl, host));
    await expect(title(page)).toHaveText(trainerText.area);
    await expect(move(page)).not.toBeChecked();
  });
}

test('the switch is one for the keyboard and a screen reader, and neither the log nor the folder hears of it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await device(page, { kept: { 'apcy:opens-in-trainer': '1' }, state: 'ready' });
  await page.goto(address(appUrl, 'desk'));
  await expect(move(page), 'off at the desk').not.toBeChecked();
  const place = await move(page).boundingBox();
  const heard = () => page.evaluate(() => JSON.stringify([...window.native!.files].filter(([path]) => path !== 'trainer/draft.json').concat([...window.native!.shared])).match(/next-up/)?.[0] ?? null);
  const prefs = (await own(page, 'prefs')).length;
  await move(page).focus();
  await page.keyboard.press('Space');
  await question(page);
  await expect(move(page)).toBeChecked();
  await expect(move(page), 'the focus stays on it').toBeFocused();
  const there = await move(page).boundingBox();
  expect(Math.abs(there!.x - place!.x), 'in the same place').toBeLessThanOrEqual(1);
  expect(Math.abs(there!.y - place!.y), 'in the same place').toBeLessThanOrEqual(1);
  await page.keyboard.press('Space');
  await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
  await expect(move(page)).toBeFocused();
  await page.keyboard.press('Space');
  await question(page);
  expect(await heard()).toBeNull();
  expect((await own(page, 'prefs')).length).toBe(prefs);
});

test('the desk has its keys: a number, Enter and Enter', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await device(page, { kept: { ...ON, 'apcy:trainer-choice': JSON.stringify({ program: null, skills: ['sat-rw-c-01', 'sat-rw-c-03'], t: NOW }) } });
  await page.goto(address(appUrl, 'desk'));
  for (let n = 1; n <= 3; n++) {
    await question(page);
    await page.waitForTimeout(SETTLED);
    if (n === 2) await page.keyboard.press('n');
    else {
      await page.keyboard.press('1');
      await page.keyboard.press('Enter');
    }
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await page.keyboard.press('Enter');
    await expect(verdict(page)).toHaveCount(0);
  }
  expect(await taps(page)).toBe(0);
  expect((await own(page, 'answer')).map(({ given }) => given === null)).toEqual([false, true, false]);
});

test('the phone has it on without a word about it, and one press switches it off', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await expect(move(page)).toBeChecked();
  await expect(notice(page).locator('.TrainerNotice'), 'only of the program that came').toHaveText([new RegExp(programNames.bc)]);
  await move(page).click();
  await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
  await expect(move(page)).not.toBeChecked();
  await page.goto(address(appUrl, 'phone'));
  await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
});

test('the first page of a new learner leads into it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { files: [] });
  await page.goto(address(appUrl, 'phone'));
  await begin(page).click();
  await question(page);
  await expect(title(page), 'whoever pressed Start hears what came').toBeFocused();
  await expect(notice(page), 'no program was added for who is new').not.toContainText(programNames.bc);
  expect(await own(page, 'set_start')).toHaveLength(0);
  // What nobody has touched is still there, and is not the first page again.
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await expect(title(page), 'nobody asked for this one').not.toBeFocused();
  await enter(page);
  await check(page);
  await page.goto(address(appUrl, 'phone'));
  await expect(verdict(page)).toBeVisible();
});

for (const [host, width, height] of [['phone', 360, 640], ['phone', 412, 915], ['desk', 1440, 900]] as const) {
  test(`the first page has the switch, also after a look at the first question: ${host} ${width}x${height}`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    await device(page, { files: [], kept: host === 'desk' ? { 'apcy:opens-in-trainer': '1' } : {} });
    await page.goto(address(appUrl, host));
    if (host === 'desk') {
      await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
      await expect(move(page)).not.toBeChecked();
      await move(page).focus();
      await page.keyboard.press('Space');
      await expect(move(page)).toBeFocused();
    }
    await expect(begin(page)).toBeVisible();
    await expect(move(page)).toBeChecked();
    await expectFits(page);
    await shot(`next-up-first-page-${width}x${height}`, 'viewport');
    await begin(page).click();
    await question(page);

    await move(page).click();
    await expect(button(page, /^Start 5 minutes: /)).toBeVisible();
    await expect(move(page)).not.toBeChecked();
    await expect(move(page)).toBeInViewport({ ratio: 1 });
    await expectFits(page);
    await shot(`next-up-first-page-off-${width}x${height}`, 'viewport');
    await move(page).click();
    await expect(move(page)).toBeChecked();
    await begin(page).click();
    await question(page);
    expect(await own(page, 'set_start')).toHaveLength(0);
  });
}

test('with nothing left of the chosen skills it says so and leads to the grid', async ({ page, appUrl, shot }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { kept: about('sat-rw-i-01') });
  await page.goto(address(appUrl, 'phone'));
  const dry = page.getByText(nextText.noneLeft);
  // Its three questions are flagged one after the other.
  for (let n = 0; n < 3; n++) {
    await question(page);
    await enter(page);
    await check(page);
    await button(page, setText.flag).click();
    await page.getByRole('button', { name: setText.flagReasons.unclear }).or(page.getByRole('radio', { name: setText.flagReasons.unclear })).first().click();
    await page.waitForTimeout(SETTLED);
    await primary(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  await expect(dry).toBeVisible();
  await shot('next-up-nothing-left-412x915', 'viewport');
  await expect(button(page, startText.openSettings)).toHaveCount(0);
  await button(page, chooseText.title).click();
  await expect(title(page)).toHaveText(chooseText.title);
  await button(page, chooseText.all).click();
  await page.goBack();
  await question(page);
});

test('twenty questions are of the chosen program, after a restart and on the other device too', async ({ page, context, appUrl }) => {
  test.setTimeout(90_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await asked(page, chooseText.all).click();
  await page.getByRole('checkbox', { name: fill(chooseText.allOf, { name: programNames['sat-rw'] }), exact: true }).uncheck({ force: true });
  await button(page, chooseText.all).click();
  await page.getByRole('checkbox', { name: fill(chooseText.allOf, { name: programNames['sat-rw'] }), exact: true }).check({ force: true });
  await way(page, trainerText.start).click();
  await expect(asked(page, programNames['sat-rw'])).toBeVisible();
  for (let n = 1; n <= 20; n++) {
    if (n === 8) {
      // The note goes, and the log remembers.
      await page.evaluate(() => { localStorage.removeItem('apcy:trainer-choice'); });
      await page.goto(address(appUrl, 'phone'));
    }
    await question(page);
    await page.waitForTimeout(SETTLED);
    await button(page, setText.dontKnow).click();
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await page.clock.fastForward(MINUTE / 2);
    await primary(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  const answers = await own(page, 'answer'), sets = await own(page, 'set_start');
  expect(answers).toHaveLength(20);
  expect(answers.filter(({ skill }) => !String(skill).startsWith('sat-rw-'))).toEqual([]);
  expect(sets.length, 'the time ran out in between').toBeGreaterThan(1);
  for (const set of sets) expect(set).toMatchObject({ mode: 'quick', minutes: 5, program: 'sat-rw', skills: [] });

  const [log] = await page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')));
  const other = await context.newPage();
  await other.setViewportSize({ width: 1440, height: 900 });
  await device(other, { files: [[`trainer/seen/${sets[0].dev}.jsonl`, log[1]]] });
  await other.evaluate(() => { localStorage.clear(); }).catch(() => {});
  await other.goto(address(appUrl, 'desk'));
  await button(other, trainerText.homeOpen).or(title(other)).first().waitFor();
  if (await button(other, trainerText.homeOpen).isVisible()) await button(other, trainerText.homeOpen).click();
  if (!await move(other).isChecked()) await move(other).click();
  await question(other);
  await other.waitForTimeout(SETTLED);
  await button(other, setText.dontKnow).click();
  await expect(verdict(other)).toBeVisible();
  expect(await own(other, 'set_start')).toMatchObject([{ program: 'sat-rw' }]);
});

test('the choice changes an untouched question at once and leaves one that is begun, in both ways', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  const tile = (name: string) => page.locator('.SkillTile', { hasText: name });
  await asked(page, chooseText.all).click();
  await expect(title(page)).toHaveText(chooseText.title);
  await tile('Words in Context').click();
  await button(page, chooseText.goOne).click();
  expect((await question(page)).skill).toBe('Words in Context');
  await expect(asked(page, 'Words in Context')).toBeVisible();
  expect(await own(page, 'set_start'), 'only looked at so far').toHaveLength(0);

  await enter(page);
  await asked(page, 'Words in Context').click();
  await tile('Words in Context').click();
  await tile('Central Ideas and Details').click();
  await page.goBack();
  expect((await question(page)).skill, 'begun, so it stays').toBe('Words in Context');
  await check(page);
  expect(await coming(page)).toBe('Central Ideas and Details');

  // The same control is on Start with the switch off.
  await move(page).click();
  await button(page, setText.leave).click();
  await asked(page, 'Central Ideas and Details').click();
  await button(page, chooseText.all).click();
  await page.goBack();
  await expect(asked(page, chooseText.all)).toBeVisible();
});

/** With the switch off and that choice made on the grid. */
const timed = (...skills: string[]) => ({ 'apcy:next-up': 'off', 'apcy:trainer-choice': JSON.stringify({ program: null, skills, t: NOW }) });
const begun = async (page: Page) => (await own(page, 'set_start')).map(({ mode, program, skills }) => ({ mode, program, skills }));
const quick = (...skills: string[]) => ({ mode: 'quick', program: null, skills });
/** Lets five minutes go by on a question. The clock takes no more than five minutes for one step, so it goes a minute at a time. */
const outstay = async (page: Page) => { for (let k = 0; k < 6; k++) await page.clock.fastForward(MINUTE); };

test('the first set of a new learner, and the first question of Next up, are of what was chosen on the grid', async ({ page, context, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { files: [], kept: timed('cy-1-2') });
  await page.goto(address(appUrl, 'phone'));
  await button(page, /^Start 5 minutes: /).click();
  await question(page);
  expect(await begun(page)).toEqual([quick('cy-1-2')]);

  const other = await context.newPage();
  await other.setViewportSize({ width: 412, height: 915 });
  await device(other, { files: [], kept: { ...about('cy-1-2') } });
  await other.goto(address(appUrl, 'phone'));
  await begin(other).click();
  expect((await question(other)).skill).toBe('Suspicious Website Logins');
  await enter(other);
  await expect.poll(() => begun(other)).toEqual([quick('cy-1-2')]);
});

test('what Start has loaded is there at the tap, drawing and all', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  // Its questions without a drawing have been asked.
  const asked = history().replace(/x-old-3(\d)1/g, (_, k: string) => `x-fxtrainer-03${Number(k) * 2 + 1}`).replace(/bc-u3-chain/g, 'bc-u6-ftc-evaluate');
  await device(page, { files: [[`trainer/seen/${OTHER}.jsonl`, asked]], kept: timed('bc-u6-ftc-evaluate') });
  // A drawing is loaded with an image of its own, before the page has one.
  await page.addInitScript(() => {
    const { Image } = window;
    window.Image = class extends Image { constructor() { super(); sessionStorage.setItem('e2e:drawings', String(Number(sessionStorage.getItem('e2e:drawings')) + 1)); } };
  });
  const drawings = () => page.evaluate(() => Number(sessionStorage.getItem('e2e:drawings')));
  await page.goto(address(appUrl, 'phone'));
  await expect.poll(drawings, 'its drawing is loaded ahead').toBe(1);
  await page.waitForTimeout(SETTLED);
  await button(page, /^Start 5 minutes: /).click();
  await expect(page.locator('.TrainerQuestion .PlanFigure__image').first()).toBeVisible();
  await expect(entry(page)).toBeVisible();
  expect(await drawings(), 'and not asked for again').toBe(1);
});

test('Start counts what is chosen, and another set at the end of one is of what is chosen by then', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { kept: timed() });
  await page.goto(address(appUrl, 'phone'));
  await expect(button(page, /^Start 5 minutes: \d+ .*(due|weak)/)).toBeVisible();
  await button(page, /^Start 5 minutes: /).click();
  await miss(page);
  await button(page, setText.leave).click();
  await asked(page, chooseText.all).click();
  for (const name of ['Understanding Social Engineering', 'Suspicious Website Logins']) await page.locator('.SkillTile', { hasText: name }).click();
  await page.goBack();
  await button(page, /^Continue, /).click();
  await expect(verdict(page).or(entry(page)).first()).toBeVisible();
  if (await verdict(page).count()) await onward(page);
  await question(page);
  await outstay(page);
  await miss(page);
  await button(page, setText.finish).click();
  await button(page, 'Another 5 minutes').click();
  await question(page);
  const [first, second] = await begun(page);
  expect(first).toEqual(quick());
  expect({ ...second, skills: [...second.skills as string[]].sort() }).toEqual(quick('cy-1-1', 'cy-1-2'));

  // With no more to say than that it is new, and nothing of what is due elsewhere.
  await button(page, setText.leave).click();
  await expect(asked(page, chooseText.all)).toHaveCount(0);
});

test('what was chosen follows a placement', async ({ page, appUrl }) => {
  test.setTimeout(90_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { files: [], kept: timed('cy-1-2') });
  await page.goto(address(appUrl, 'phone'));
  await button(page, new RegExp(`^${goalsText.placement}: `)).click();
  await button(page, new RegExp(fill(goalsText.placementOf, { program: programNames['sat-rw'] }))).click();
  for (let n = 1; n <= 40 && !await page.getByRole('heading', { name: goalsText.placementDone }).count(); n++) {
    await miss(page);
    await button(page, setText.next).or(button(page, setText.finish)).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  await button(page, 'Start 5 minutes').click();
  await question(page);
  expect((await begun(page)).slice(1)).toEqual([quick('cy-1-2')]);
});

test('a set of one skill keeps its end and its summary, and that leads back', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await way(page, trainerText.skills).click();
  await page.locator('.SkillRow').first().click();
  await button(page, skillsText.practise).click();
  await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));

  // Left open, it is named under the question of Next up, and one press goes back.
  await button(page, setText.leave).click();
  await way(page, trainerText.start).click();
  await question(page);
  await notice(page).getByRole('button', { name: /^Continue: / }).click();
  await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));

  await enter(page);
  await check(page);
  await page.clock.fastForward(MINUTE);
  await button(page, setText.next).click();
  // The clock takes no more than five minutes for one step, so it goes a minute at a time.
  for (let k = 0; k < 6; k++) { await page.clock.fastForward(MINUTE); }
  await enter(page);
  await check(page);
  await button(page, setText.finish).click();
  await expect(title(page)).not.toHaveText(/^Question/);
  await expect(primary(page)).toHaveText(nextText.name);
  await expect(button(page, skillsText.done)).toBeVisible();
  await primary(page).click();
  await question(page);
  await expect(notice(page).getByRole('button', { name: /^Continue: / })).toHaveCount(0);
});

test('a set of several skills that was left open is named by their number', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await way(page, trainerText.progress).click();
  const practise = page.getByRole('button', { name: new RegExp(`^${fill(numbersText.practise, { count: '\\d+' })}$`) });
  const count = Number((await practise.innerText()).match(/\d+/)![0]);
  await practise.click();
  await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));
  await button(page, setText.leave).click();
  await way(page, trainerText.start).click();
  await question(page);
  await expect(notice(page)).toContainText(fill(nextText.other.skills, { count }));
});

test('a question that waited while its skill was practised elsewhere begins a set of its own', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { files: [], kept: about('cy-1-1') });
  await page.goto(address(appUrl, 'phone'));
  await begin(page).click();
  const { skill } = await question(page);
  await way(page, trainerText.skills).click();
  await page.getByRole('button', { name: new RegExp(skill) }).first().click();
  await button(page, skillsText.practise).click();
  await expect(title(page)).toHaveText(fill(setText.question, { n: 1 }));
  // Often the one that waited, and sometimes another: the id of the set decides.
  const { words } = await question(page);
  await miss(page);
  await button(page, setText.leave).click();
  await way(page, trainerText.start).click();
  expect((await question(page)).words, 'that one has its answer').not.toBe(words);
  await enter(page);
  await check(page);
  const answers = await own(page, 'answer'), sets = await own(page, 'set_start');
  expect(sets.map(({ mode }) => mode)).toEqual(['skill', 'quick']);
  expect(answers.map(({ set, n }) => [set, n])).toEqual(sets.map(({ set }) => [set, 1]));
  expect(sets[0].set).not.toBe(sets[1].set);
  await expect(page.locator('.TrainerExplanation__skill')).toHaveText(/^2 today/);
});

test('what sync brings does not change the question on screen', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { state: 'ready' });
  await page.goto(address(appUrl, 'phone'));
  const before = await question(page);
  const late = '00000000000000b2';
  await page.evaluate(([path, text]) => { window.native!.shared.set(path, text); }, [`v1/${late}/2027-01.jsonl`, history(late, NOW - DAY)] as const);
  await page.clock.fastForward(MINUTE);
  await page.evaluate(() => { document.dispatchEvent(new Event('visibilitychange')); });
  await expect.poll(() => page.evaluate(dev => [...window.native!.files.keys()].some(path => path.includes(dev)), late)).toBe(true);
  expect(await question(page)).toEqual(before);
  // Nor does going to another section and back.
  await way(page, trainerText.sheets).click();
  await way(page, trainerText.start).click();
  expect(await question(page)).toEqual(before);
});

test('an answer that cannot be saved stays on screen, and the switch waits for it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  await question(page);
  await page.evaluate(() => { window.native!.fail('append', 'no-space'); });
  await enter(page);
  await check(page);
  await expect(page.getByText(setText.unsaved)).toBeVisible();
  await expect(primary(page)).toHaveAttribute('aria-disabled', 'true');
  await move(page).click();
  await expect(page.getByText(nextText.unsavedSwitch)).toBeVisible();
  await expect(move(page)).toBeChecked();
  await expect(verdict(page)).toBeVisible();
  expect(await own(page, 'answer')).toHaveLength(0);
  await page.evaluate(() => { window.native!.fail('append', null); });
  await button(page, trainerText.tryAgain).first().click();
  await expect(page.getByText(setText.unsaved)).toHaveCount(0);
  expect(await own(page, 'answer')).toHaveLength(1);
  const named = await coming(page);
  await primary(page).click();
  await expect(verdict(page)).toHaveCount(0);
  expect((await question(page)).skill).toBe(named);
});

test('a question that does not load can be tried again or passed over', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  let broken: string | null = null;
  await page.route('**/trainer/packs/**', route => {
    broken ??= route.request().url();
    return route.request().url() === broken ? route.abort() : route.fallback();
  });
  await page.goto(address(appUrl, 'phone'));
  await expect(page.getByText(setText.loadFailed)).toBeVisible();
  await button(page, trainerText.tryAgain).click();
  await expect(page.getByText(setText.loadFailed)).toBeVisible();
  // The other question may be in the same file.
  await expect(async () => {
    if (await button(page, nextText.another).isVisible()) await button(page, nextText.another).click();
    await expect(entry(page)).toBeVisible({ timeout: 500 });
  }).toPass();
  expect(await own(page, 'set_start')).toHaveLength(0);
});

test('the exam app opens where it was used last', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await device(page, { kept: { 'apcy:next-up': 'on' } });
  await page.goto(address(appUrl, 'desk'));
  await button(page, trainerText.homeOpen).click();
  const first = await question(page);
  await page.goto(address(appUrl, 'desk'));
  expect(await question(page)).toEqual(first);
  await way(page, trainerText.home).click();
  await expect(button(page, trainerText.homeOpen)).toBeVisible();
  await page.goto(address(appUrl, 'desk'));
  await expect(button(page, trainerText.homeOpen)).toBeVisible();
  await expect(page.locator('.Trainer')).toHaveCount(0);
});

/** Next up on, asking about these skills alone. */
const about = (...skills: string[]) => ({ ...ON, 'apcy:trainer-choice': JSON.stringify({ program: null, skills, t: NOW }) });
const piece = (page: Page) => page.locator('.NextPiece');
async function miss(page: Page) {
  await question(page);
  await page.waitForTimeout(SETTLED);
  await button(page, setText.dontKnow).click();
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
}
const onward = async (page: Page) => { await page.waitForTimeout(SETTLED); await primary(page).click(); };
/** Whether the button that goes on says that something is read first. */
const reads = async (page: Page) => (await primary(page).getAttribute('aria-label'))!.includes(comingText.read);
/** Misses until the next press brings something to read, which the second miss in a row on a skill does. */
async function missed(page: Page) {
  for (let n = 0; n < 8; n++) {
    await miss(page);
    if (await reads(page)) return;
    await onward(page);
  }
  throw new Error('nothing came to read');
}

for (const [host, width, height] of HOSTS) {
  test(`the second miss in a row on a skill brings an example once, and then a question on it: ${host}`, async ({ page, appUrl }) => {
    await page.setViewportSize({ width, height });
    await device(page, { kept: about('cy-1-1', 'cy-1-2'), pieces: true });
    const again = () => page.goto(address(appUrl, host));
    await again();
    // The first miss brings nothing: its explanation has just been read.
    await miss(page);
    await expect(primary(page)).not.toHaveAccessibleName(new RegExp(comingText.read));
    await onward(page);
    await expect(piece(page)).toHaveCount(0);
    await missed(page);
    const skill = await coming(page);
    await expect(primary(page)).toHaveAccessibleName(new RegExp(comingText.read));
    await expect(piece(page)).toHaveCount(0);
    const written = await own(page), draft = () => page.evaluate(() => window.native!.files.get('trainer/draft.json'));
    const kept = await draft(), before = await taps(page);

    await onward(page);
    await expect(piece(page)).toContainText(nextText.toRead);
    await expect(title(page)).toHaveText(skill);
    await expect(piece(page).getByRole('heading', { name: sheetText.example })).toBeVisible();
    await expect(piece(page).getByRole('heading', { name: sheetText.keyIdea }), 'the key idea is the sheet’s').toHaveCount(0);
    await expect(entry(page), 'it asks nothing').toHaveCount(0);
    await expect(button(page, setText.check)).toHaveCount(0);
    const words = (await piece(page).textContent())!;
    // Closed or left on it, the app comes back to it.
    await page.clock.fastForward(MINUTE);
    await again();
    await expect(piece(page)).toBeVisible();
    await expect(piece(page)).toHaveText(words);
    await way(page, trainerText.skills).click();
    await way(page, trainerText.start).click();
    await expect(piece(page)).toHaveText(words);
    await expect(primary(page)).toHaveText(nextText.ask);
    const between = await taps(page);
    await onward(page);
    expect((await question(page)).skill).toBe(skill);
    expect(await taps(page) - between).toBe(1);
    expect(before).toBeLessThan(between);
    expect(await own(page), 'nothing of it is written').toEqual(written);
    expect(await draft()).not.toBe(kept);

    // Missed again, it had its piece already.
    await miss(page);
    await expect(primary(page)).not.toHaveAccessibleName(new RegExp(comingText.read));
    await onward(page);
    await question(page);
    await expect(piece(page)).toHaveCount(0);
  });
}

test('one press skips what there is to read, and the question is the one that would have come', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { kept: about('cy-1-1', 'cy-1-2'), pieces: true });
  await page.goto(address(appUrl, 'phone'));
  await missed(page);
  const before = await taps(page);
  await onward(page);
  await expect(piece(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
  await button(page, nextText.skip).click();
  // Which question that is, is the picker's: after two misses it may well be the same skill (`next-up.test.ts`).
  await question(page);
  await expect(piece(page)).toHaveCount(0);
  expect(await taps(page) - before).toBe(2);
});

test('the second miss in a row brings an example with every step, and Enter goes on from it', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await device(page, { kept: about('bc-u3-chain'), pieces: true });
  await page.goto(address(appUrl, 'desk'));
  await miss(page);
  await expect(primary(page), 'asked before, and missed once in this sitting').not.toHaveAccessibleName(new RegExp(comingText.read));
  await onward(page);
  await miss(page);
  await page.keyboard.press('Enter');
  await expect(piece(page).getByRole('heading', { name: sheetText.example })).toBeVisible();
  await expect(piece(page).locator('.SheetSteps > li').last()).toBeVisible();
  await expect(piece(page).getByRole('heading', { name: sheetText.answer })).toBeVisible();
  await expect(title(page)).toBeFocused();
  await page.waitForTimeout(SETTLED);
  await page.keyboard.press('Enter');
  expect((await question(page)).skill).toBe('Chain rule');
  expect(await own(page, 'answer')).toHaveLength(2);
});

test('a long sitting without a right answer has one piece for a skill at most, and timed sets have none', async ({ page, appUrl }) => {
  test.setTimeout(120_000);
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page, { pieces: true });
  await page.goto(address(appUrl, 'phone'));
  const seen: string[] = [];
  for (let n = 1; n <= 24; n++) {
    await miss(page);
    const skill = await coming(page), read = await reads(page);
    await onward(page);
    if (read) {
      await expect(piece(page)).toBeVisible();
      seen.push(skill);
      await page.waitForTimeout(SETTLED);
      if (n % 2) await button(page, nextText.skip).click();
      else await primary(page).click();
    }
    await expect(piece(page)).toHaveCount(0);
  }
  expect(seen.length).toBeGreaterThan(0);
  expect(new Set(seen).size).toBe(seen.length);
  expect(await own(page, 'answer')).toHaveLength(24);

  // Switched off over a piece, the set goes on with a question.
  await page.evaluate(() => { localStorage.removeItem('apcy:next-up-read'); });
  await page.goto(address(appUrl, 'phone'));
  for (let n = 0; n < 24 && !await piece(page).count(); n++) { await miss(page); await onward(page); await page.waitForTimeout(100); }
  await expect(piece(page)).toBeVisible();
  await move(page).click();
  await expect(piece(page)).toHaveCount(0);
  await expect(title(page)).toHaveText(/^Question/);
  for (let n = 0; n < 4; n++) {
    if (!await verdict(page).count()) await miss(page);
    if (!await button(page, setText.next).count()) break;
    await onward(page);
    await expect(piece(page)).toHaveCount(0);
  }
});

test('one quiet line counts the questions of today', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  await device(page);
  await page.goto(address(appUrl, 'phone'));
  const line = page.locator('.TrainerExplanation__skill');
  await question(page);
  await expect(page.getByText(/\btoday\b/)).toHaveCount(0);
  await miss(page);
  await expect(line).toHaveText('1 today');
  await onward(page);
  for (let n = 2; n <= 6; n++) {
    await question(page);
    await enter(page);
    await check(page);
    const right = (await own(page, 'answer')).filter(({ ok }) => ok).length;
    await expect(line).toHaveText(right ? `${n} today, ${right} right` : `${n} today`);
    await onward(page);
  }
  // The next day begins again.
  await question(page);
  await page.clock.fastForward(DAY);
  await page.goto(address(appUrl, 'phone'));
  await miss(page);
  await expect(line).toHaveText('1 today');
});

for (const [skill, kind] of [['cy-1-1', 'example-cy'], ['bc-u3-chain', 'example']] as const) for (const [width, height] of [[360, 640], [412, 915], [960, 540], [1440, 900]] as const) for (const text of [1, 2]) {
  test(`the ${kind} to read fits ${width}x${height}${text === 2 ? ' with the text at twice its size' : ''}`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    if (text === 2) await page.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = '200%'; }); });
    await device(page, { kept: about(skill), pieces: true });
    await page.goto(address(appUrl, width > 600 ? 'desk' : 'phone'));
    for (let misses = 2; misses > 0; misses--) { await miss(page); await onward(page); }
    await expect(piece(page).getByRole('heading', { name: sheetText.example })).toBeVisible();
    await shot(`next-up-${kind}-${width}x${height}${text === 2 ? '-text200' : ''}`, 'viewport');
    await expectFits(page);
    for (const target of [primary(page), button(page, nextText.skip)]) {
      await target.scrollIntoViewIfNeeded();
      await expect(target).toBeInViewport({ ratio: 1 });
    }
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, 0));
    // An example is about a screen of a phone long: on the smallest one, one with a message to read is a little more.
    if (text === 1 && height > (kind === 'example' ? 600 : 640)) await expect(piece(page), 'one screen').toBeInViewport({ ratio: 1 });
  });
}

for (const [width, height] of [[360, 640], [412, 915], [960, 540], [1440, 900]] as const) for (const text of [1, 2]) {
  test(`it fits ${width}x${height}${text === 2 ? ' with the text at twice its size' : ''}`, async ({ page, appUrl, shot }) => {
    await page.setViewportSize({ width, height });
    if (text === 2) await page.addInitScript(() => { document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = '200%'; }); });
    await device(page, { kept: { ...ON, 'apcy:trainer-choice': JSON.stringify({ program: 'sat-rw', skills: [], t: NOW }) } });
    await page.goto(address(appUrl, width > 600 ? 'desk' : 'phone'));
    const name = (state: string) => `next-up-${state}-${width}x${height}${text === 2 ? '-text200' : ''}`;
    const sections = page.getByRole('navigation', { name: trainerText.sections });
    await question(page);
    await expectFits(page);
    await expect(sections, 'the other sections are one tap away').toBeInViewport({ ratio: 1 });
    await shot(name('question'), 'viewport');
    await enter(page);
    await check(page);
    await expectFits(page);
    await expect(sections).toBeInViewport({ ratio: 1 });
    await shot(name('feedback'), 'viewport');
    await move(page).click();
    await button(page, setText.leave).click();
    await expect(move(page)).toBeInViewport({ ratio: 1 });
    await expectFits(page);
    await shot(name('start-off'), 'viewport');
  });
}
