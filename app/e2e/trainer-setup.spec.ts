import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import type {} from './support/trainer-native.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { text } from '../src/text/catalogue.ts';
import { goalsText } from '../src/text/trainer-goals.ts';
import { licencesText } from '../src/text/trainer-licences.ts';
import { packsText } from '../src/text/trainer-packs.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncStates, syncText } from '../src/text/trainer-sync.ts';

/**
 * What a first setup meets (#606), on the built pages over the fakes of the app's native bridge: the order of the setup
 * steps, what "Up to date" means, whose progress arrived, a pack that is still arriving, the version and the licences.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const NOW = Date.UTC(2027, 0, 15, 9), MINUTE = 60_000, DAY = 86_400_000;
const PHONES = [[360, 800], [412, 915]] as const, DESK = [1440, 900] as const;

let bridge: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const button = (page: Page, name: string | RegExp) => page.getByRole('button', { name, exact: true });
const notice = (page: Page) => page.locator('.TrainerPage__notice');
const setting = (page: Page, name: string) => page.locator('.SettingsRow button', { hasText: name });
const way = (page: Page, name: string) => page.locator('.Trainer').getByRole('button', { name, exact: true });

/** What another device wrote: a made-up learner's answers to the fixture's questions. */
function from(dev: string, name: string): [string, string] {
  const records = [{ type: 'device', name, platform: 'linux', app: '0.1.0', tz: 'UTC' },
    ...[1, 2, 3].map(n => ({ type: 'answer', set: dev.repeat(2), n, item: `x-fxtrainer-04${n}`, rev: 1, skill: 'sat-rw-c-01', d: 'e', kind: 'choice', given: 'a', ok: n > 1, ms: 20_000, why: 'new' }))];
  return [`v1/${dev}/2027-01.jsonl`, records.map((record, k) => `${JSON.stringify({ v: 1, id: dev.repeat(2).slice(0, 30) + String(k + 10), dev, seq: k + 1, t: NOW - DAY + k * 1000, ...record })}\n`).join('')];
}
const LAPTOP = from('00000000000000b1', 'Laptop'), TABLET = from('00000000000000c2', 'Tablet');

/** Opens the app for the first time, with what is already in the folder that the learner will choose. */
async function first(page: Page, appUrl: string, platform: 'android' | 'linux', folder: [string, string][] = [], state = 'off') {
  await page.addInitScript(kept => { if (!sessionStorage.getItem('e2e:native')) sessionStorage.setItem('e2e:native', JSON.stringify(kept)); }, { files: [], shared: folder, state });
  // First, so that the files of the fake folder are as old as the page takes them to be.
  await page.clock.install({ time: NOW });
  await page.addInitScript(bridge);
  await page.goto(new URL(platform === 'android' ? 'gallery-trainer.html?platform=android' : 'index.html', appUrl).href);
  if (platform === 'linux') await button(page, trainerText.homeOpen).click();
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

type Shot = (name: string, target?: 'viewport') => Promise<string>;
/** The page at the sizes of the phone and the computer, light and dark, and on the phone with text at twice its size. `to` scrolls to what the picture is about. */
async function look(page: Page, shot: Shot, name: string, to?: () => Promise<unknown>) {
  const was = page.viewportSize()!;
  for (const [width, height] of [...PHONES, DESK]) for (const large of width < 720 ? [false, true] : [false]) {
    await page.setViewportSize({ width, height });
    await page.evaluate(on => { document.documentElement.style.fontSize = on ? '200%' : ''; }, large);
    await to?.();
    await expectNoHorizontalOverflow(page);
    const small = await page.locator('.Trainer :is(button, label:has(input))').evaluateAll(all => all.filter(element => element.checkVisibility())
      .map(element => ({ name: element.textContent, box: element.getBoundingClientRect().toJSON() })).filter(({ box }) => box.width < 44 || box.height < 44 || box.right > innerWidth + 0.5));
    expect(small, `controls that are too small or cut off at ${width}`).toEqual([]);
    for (const colorScheme of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme });
      await shot(`${name}-${width}x${height}${large ? '-large' : ''}-${colorScheme}`, 'viewport');
    }
  }
  await page.emulateMedia({ colorScheme: 'light' });
  await page.setViewportSize(was);
}
const toEnd = (page: Page) => page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, element.scrollHeight));

for (const platform of ['linux', 'android'] as const) {
  test(`the Sync page leads from installing to connecting to sharing, and says what "Up to date" means: ${platform}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    await first(page, appUrl, platform);
    await way(page, trainerText.settings).click();
    await setting(page, syncText.title).click();
    const steps = page.locator('.TrainerSync ol > li');
    await expect(steps).toHaveCount(6);
    for (const [n, does] of [/^Install .*access to all files.*Android 17, the local network/, /^Connect the two: each has to be added in the other\. .*Show ID.*scan the code.*accept the phone/,
      /make the folder.*Send & Receive.*share it with the phone/, /accept the folder.*in a notification.*Send & Receive/, /^Keep Syncthing running.*Autostart.*Unrestricted.*after each restart/, /^Press Choose folder here/].entries())
      await expect(steps.nth(n)).toHaveText(does);
    await look(page, shot, `setup-${platform}`);
    await look(page, shot, `setup-${platform}-steps`, () => steps.nth(1).evaluate(element => element.scrollIntoView()));

    await button(page, syncText.chooseFolder).click();
    await expect(page.locator('.TrainerSync__state')).toHaveText(`${syncStates.ready.words}${syncText.readyMeans}`);
    await look(page, shot, `folder-${platform}`);
    await page.goBack();
    await expect(setting(page, syncText.title)).toContainText('Folder up to date');
    await look(page, shot, `settings-${platform}`, async () => {
      // As long as a release writes it.
      await page.locator('.SettingsVersion .TrainerList__state').evaluate(element => { element.textContent = '0.1.0-29970106 (a1c2e9a)'; });
      const broken = await page.locator('.SettingsRow button > span, .SettingsVersion > span').evaluateAll(all => all.filter(element => element.textContent).filter(element => {
        const range = document.createRange(), node = element.firstChild!;
        return [...node.textContent!.matchAll(/[^\s-]+/g)].some(({ index, 0: word }) => { range.setStart(node, index); range.setEnd(node, index + word.length); return range.getClientRects().length > 1; });
      }).map(element => element.textContent));
      expect(broken, 'words that break').toEqual([]);
      await toEnd(page);
    });
  });
}

const line = fill(startText.arrived, { names: 'Laptop and Tablet' });
/** The arrival line, whoever it names. These made-up devices have no Calculus BC, so Start also says that it is there. */
const arrival = (page: Page) => notice(page).getByText(startText.arrived.split('{')[0]);
async function joinFolder(page: Page, appUrl: string) {
  await page.setViewportSize({ width: 412, height: 915 });
  await first(page, appUrl, 'android', [LAPTOP, TABLET]);
  await expect(notice(page)).toBeEmpty();
  await button(page, new RegExp(`^${goalsText.elsewhere}`)).click();
  await button(page, syncText.chooseFolder).click();
  await button(page, syncText.useFolder).click();
  await expect(notice(page)).toContainText(line);
}

test('after a join Start names the devices whose progress arrived, and not again at the next start', async ({ page, appUrl }) => {
  await joinFolder(page, appUrl);
  await page.reload();
  await expect(heading(page, trainerText.area)).toBeVisible();
  await expect(page.locator('.TrainerStart')).toContainText('Words in Context');
  await expect(arrival(page)).toHaveCount(0);
});

test('the line about arrived progress goes for good when it is dismissed', async ({ page, appUrl, shot }) => {
  test.setTimeout(90_000);
  await joinFolder(page, appUrl);
  await look(page, shot, 'joined');
  await button(page, startText.arrivedSeen).click();
  await expect(arrival(page)).toHaveCount(0);
  await expect(heading(page, trainerText.area)).toBeFocused();
  await way(page, trainerText.skills).click();
  await way(page, trainerText.start).click();
  await expect(arrival(page)).toHaveCount(0);
});

test('progress that arrives later is named too, and the first set ends the line', async ({ page, appUrl }) => {
  await first(page, appUrl, 'android');
  await button(page, new RegExp(`^${goalsText.elsewhere}`)).click();
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByRole('region', { name: goalsText.waitingTitle })).toBeVisible();
  await expect(notice(page)).toBeEmpty();
  await page.evaluate(([path, words]) => { window.native!.shared.set(path, words); }, LAPTOP);
  await page.clock.fastForward(MINUTE);
  await expect(notice(page)).toContainText(fill(startText.arrived, { names: 'Laptop' }));
  await button(page, /^Start \d+ minutes/).click();
  await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
  await page.goBack();
  await expect(heading(page, trainerText.area)).toBeVisible();
  await expect(arrival(page)).toHaveCount(0);
});

test('a device with progress of its own is told nothing of the kind', async ({ page, appUrl }) => {
  await first(page, appUrl, 'android');
  await button(page, /^Start \d+ minutes/).click();
  await expect(page.locator('.TrainerChoiceRow, .TrainerEntry').first()).toBeVisible();
  await page.goBack();
  await page.evaluate(([path, words]) => { window.native!.shared.set(path, words); }, LAPTOP);
  await way(page, trainerText.settings).click();
  await setting(page, syncText.title).click();
  await button(page, syncText.chooseFolder).click();
  await button(page, syncText.useFolder).click();
  await expect(page.locator('.TrainerSync')).toContainText('Laptop');
  await way(page, trainerText.start).click();
  await expect(heading(page, trainerText.area)).toBeVisible();
  await expect(arrival(page)).toHaveCount(0);
});

test('a pack that is cut short shows as still arriving, and is then loaded or refused', async ({ page, appUrl, shot }) => {
  test.setTimeout(90_000);
  const pack = JSON.stringify({ format: 1, id: 'tonight', sheets: [], items: [{
    id: 'x-tonight-001', rev: 1, skill: 'cy-1-1', difficulty: 'easy', est_seconds: 30, tags: { lo: [], code: null }, passage: null, stem: [{ type: 'paragraph', text: 'One?' }],
    answer: { kind: 'numeric', accept: ['1'], tolerance: null, entry: 'plain', unit: null, near: [] }, explanation: [{ type: 'paragraph', text: 'One.' }],
    origin: { kind: 'llm', author: 'made up' }, check: null }] });
  await first(page, appUrl, 'android', [['packs/tonight.json', pack.slice(0, 200)], ['packs/week.json', '{"format": 1,,}']], 'ready');
  await way(page, trainerText.settings).click();
  await expect(setting(page, packsText.title)).toContainText('2 arriving');
  await setting(page, packsText.title).click();
  const arriving = page.getByRole('region', { name: packsText.arriving });
  await expect(arriving.getByRole('listitem')).toHaveText([`tonight.json${packsText.arrivingText}`, `week.json${packsText.arrivingText}`]);
  await look(page, shot, 'packs-arriving');
  await page.evaluate(whole => { window.native!.shared.set('packs/tonight.json', whole); }, pack);
  await page.clock.fastForward(MINUTE);
  await expect(arriving.getByRole('listitem')).toHaveText([`week.json${packsText.arrivingText}`]);
  await expect(page.locator('.TrainerPacks')).toContainText('tonight.json');
  await page.clock.fastForward(10 * MINUTE);
  await expect(arriving).toHaveCount(0);
  await expect(page.locator('.TrainerPacks__refused', { hasText: 'week.json' })).toContainText(packsText.cutShort);
});

for (const platform of ['linux', 'android'] as const) {
  test(`Settings shows the version and every licence, under the unchanged policy: ${platform}`, async ({ page, appUrl, shot, browserName }) => {
    test.setTimeout(90_000);
    const violations = await recordCspViolations(page);
    if (platform === 'android') await page.setViewportSize({ width: 412, height: 915 });
    await first(page, appUrl, platform);
    await way(page, trainerText.settings).click();
    const version = await page.locator('.SettingsVersion .TrainerList__state').textContent();
    expect(version).toMatch(/^\d+\.\d+\.\d+ \(development\)$/);
    // The device's record carries the same.
    expect(await page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, words]) => words).join(''))).toContain(`"app":"${version}"`);

    const asked: string[] = [];
    page.on('request', request => { asked.push(new URL(request.url()).pathname); });
    await setting(page, licencesText.title).click();
    await expect(heading(page, licencesText.title)).toBeFocused();
    const rows = page.locator('.LicenceRow__name');
    await expect(rows.filter({ hasText: 'preact' })).toContainText('MIT');
    await expect(rows.filter({ hasText: 'Roboto Mono' })).toContainText('OFL-1.1');
    await expect(rows.filter({ hasText: 'Rust standard library' })).toBeVisible();
    await expect(page.locator('.TrainerLicences')).toContainText(platform === 'linux' ? 'usr/share/doc' : licencesText.lead);
    if (platform === 'android') await expect(page.locator('.TrainerLicences')).not.toContainText('AppImage');
    expect(asked, 'the texts wait until one is wanted').toEqual(['/licences/index.js']);
    if (platform === 'android') await look(page, shot, 'licences');
    else await shot('licences-linux-1440x900', 'viewport');

    // Closed from its end, a text gives focus back to its name.
    const name = rows.filter({ hasText: 'Roboto Mono' });
    await name.click();
    const words = page.locator('.LicenceText pre').first();
    await expect(words).toContainText('SIL OPEN FONT LICENSE');
    expect(asked).toEqual(['/licences/index.js', '/licences/texts.js']);
    if (platform === 'android') await look(page, shot, 'licence-open', () => name.evaluate(element => element.scrollIntoView()));
    // A second text opens where its name stands: the long one above it stays.
    const second = rows.filter({ hasText: 'Rust standard library' }), wasAt = await second.evaluate(element => { element.scrollIntoView({ block: 'center' }); return element.getBoundingClientRect().top; });
    await second.click();
    await expect(page.locator('.LicenceText')).toHaveCount(2);
    await expect(page.locator('.LicenceText').last()).toContainText('Apache License');
    expect(Math.abs(await second.evaluate(element => element.getBoundingClientRect().top) - wasAt)).toBeLessThan(1);
    expect(await page.locator('.LicenceText').evaluateAll(all => all.map(element => element.clientHeight > innerHeight)), 'both are long').toEqual([true, true]);
    if (platform === 'android') await look(page, shot, 'licences-two-open', () => second.evaluate(element => element.scrollIntoView({ block: 'center' })));
    await button(page, fill(licencesText.close, { name: 'Roboto Mono' })).click();
    await expect(page.locator('.LicenceText')).toHaveCount(1);
    await expect(name).toBeFocused();
    await expect(name).toBeInViewport();
    await page.keyboard.press('Escape');
    await expect(heading(page, trainerText.settings)).toBeFocused();
    // To hide the caret a picture adds a style sheet, which WebKit refuses and reports.
    expect((await violations()).filter(({ directive }) => browserName !== 'webkit' || directive !== 'style-src-elem')).toEqual([]);
  });
}

test('a list of licences that does not load says so, and loads on a second try', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 412, height: 915 });
  let missing = true;
  await page.route('**/licences/index.js', route => missing ? route.abort() : route.continue());
  await first(page, appUrl, 'android');
  await way(page, trainerText.settings).click();
  await setting(page, licencesText.title).click();
  await expect(notice(page)).toContainText(licencesText.failed);
  await shot('licences-failed-412x915', 'viewport');
  missing = false;
  await button(page, trainerText.tryAgain).click();
  await expect(notice(page)).toBeEmpty();
  await expect(page.locator('.LicenceRow__name').first()).toBeVisible();
});

test('the exam Home says that exams stay here, beside the way to the Trainer', async ({ page, appUrl, shot }) => {
  await page.goto(appUrl);
  await expect(page.getByText(text.homePrivacy)).toBeVisible();
  await expect(button(page, trainerText.homeOpen)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  for (const [width, height] of [...PHONES, DESK]) for (const colorScheme of ['light', 'dark'] as const) {
    await page.setViewportSize({ width, height });
    await page.emulateMedia({ colorScheme });
    await shot(`home-${width}x${height}-${colorScheme}`, 'viewport');
  }
});
