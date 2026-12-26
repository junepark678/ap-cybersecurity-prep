import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-sync-boundary.ts';
import { fill, programNames, trainerText } from '../src/text/trainer.ts';
import { startText } from '../src/text/trainer-start.ts';
import { syncDetails, syncStates, syncText } from '../src/text/trainer-sync.ts';

/**
 * Settings and Sync (#536). The harness mounts the real host over the real log, sync pass and sync setup; only the
 * private store, the folder and the system's folder chooser are fakes. Times are UTC and the clock stands at
 * 2026-12-25 09:00 until a test moves it.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const INDEX = readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled/index.js'), 'utf8');
const SIZES = [[360, 800], [412, 915], [960, 540], [1440, 900]] as const;
const MINUTE = 60_000;

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-sync-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
  });
  harness = script.text;
});

const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
const notice = (page: Page) => page.locator('.TrainerPage__notice');
const body = (page: Page) => page.locator('.TrainerPage__body');
const syncRow = (page: Page) => page.locator('.SettingsRow button', { hasText: syncText.title });
const program = (page: Page, name: string) => page.getByRole('switch', { name, exact: true });
const addDate = (page: Page, name: string) => button(page, `${syncText.addDate} ${name}`);
const examDate = (page: Page, name: string) => page.getByLabel(`${syncText.examDate} ${name}`, { exact: true });

async function start(page: Page, appUrl: string, state: string, options = '') {
  await page.addInitScript(INDEX);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?state=${state}${options}`);
  await expect(page.locator('html')).toHaveAttribute('data-ready', 'yes');
  await expect(heading(page, trainerText.area)).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}
const goTo = async (page: Page, place: 'start' | 'settings' | 'sync') => {
  await page.evaluate(to => window.sync!.nav!.go(to), place);
  await expect(page.getByRole('heading', { level: 1 })).toBeFocused();
};
async function openSync(page: Page, appUrl: string, state: string, options = '') {
  await start(page, appUrl, state, options);
  await goTo(page, 'sync');
}
/** A pass, as when the app comes to the foreground. */
const pass = (page: Page) => page.evaluate(() => window.sync!.pass());
const records = (page: Page, type: string) => page.evaluate(wanted => window.sync!.log().lines().map(line => JSON.parse(line.raw)).filter(record => record.type === wanted), type);
const folderFiles = (page: Page) => page.evaluate(() => [...window.sync!.folder.files]);

/** Nothing leaves the window sideways, and every control is at least 44 px. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  const problems = await page.evaluate(() => {
    const wide = [...document.querySelectorAll('.Trainer, .Trainer *')].filter(element => {
      const box = element.getBoundingClientRect(), style = getComputedStyle(element);
      return style.clipPath === 'none' && box.width > 0 && (box.left < -0.5 || box.right > innerWidth + 0.5
        || (style.overflowX !== 'visible' && element.tagName !== 'INPUT' && element.scrollWidth > element.clientWidth + 1));
    });
    const small = [...document.querySelectorAll('.Trainer button, .Trainer label:has(input), .Trainer input:not([type=checkbox])')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 44 || box.height < 44);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  });
  expect(problems).toEqual({ wide: [], small: [] });
}

interface Case {
  /** The harness state to begin with, `alone` for a folder no other device has used. */
  from: string; options?: string;
  /** What goes wrong, or what the learner does. Runs in the page's test, before the Sync page is read. */
  make?: (page: Page) => Promise<unknown>;
  /** The first sentence of the Sync page and its button, if it has one. */
  says: string | RegExp; button?: string;
  /** The words in the Settings row, and whether Start says it too. */
  short: string; onStart: boolean;
}
const PIXEL = { name: 'Pixel' };
const breakFolder = (code: 'io' | 'no-space') => async (page: Page) => {
  await page.evaluate(async why => {
    window.sync!.folder.fail('append', why);
    window.sync!.folder.fail('replace', why);
    await window.sync!.answer();
  }, code);
  await pass(page);
};
const setFolder = (state: 'missing' | 'no-permission' | 'read-only') => async (page: Page) => {
  await page.evaluate(next => window.sync!.folder.setState(next), state);
  await pass(page);
};
/** Every row of the state table in ADR 0010 section 3.7, and the three the table leaves to this page. */
const STATES: Record<string, Case> = {
  off: { from: 'off', says: syncStates.off.words, button: syncText.chooseFolder, short: syncStates.off.short, onStart: false },
  ready: { from: 'ready', says: 'Up to date. Last answers from Pixel: today, 8:14 AM.', short: syncStates.ready.short, onStart: false },
  'ready-alone': { from: 'alone', says: syncStates.ready.words, short: syncStates.ready.short, onStart: false },
  unsynced: { from: 'alone', make: async page => { await page.evaluate(() => { window.sync!.marker = false; }); await pass(page); }, says: syncStates.unsynced.words, short: syncStates.unsynced.short, onStart: false },
  waiting: { from: 'ready', make: page => page.evaluate(() => window.sync!.answer()), says: syncStates.waiting.words, short: syncStates.waiting.short, onStart: false },
  gap: { from: 'gap', says: fill(syncStates.gap.words, { ...PIXEL, count: 3 }), short: syncStates.gap.short, onStart: false },
  // The folder was emptied: this device's own part is back at once, the other device's is not.
  lacks: { from: 'ready', make: async page => { await page.evaluate(() => window.sync!.folder.files.clear()); await pass(page); }, says: fill(syncStates.lacks.words, PIXEL), short: syncStates.lacks.short, onStart: false },
  missing: { from: 'ready', make: setFolder('missing'), says: syncStates.missing.words, button: syncStates.missing.action, short: syncStates.missing.short, onStart: true },
  'no-permission-android': { from: 'ready', options: '&platform=android', make: setFolder('no-permission'), says: syncStates.withdrawn.words, button: syncStates.withdrawn.action, short: syncStates.withdrawn.short, onStart: true },
  'no-permission-linux': { from: 'ready', make: setFolder('no-permission'), says: syncStates.denied.words, button: syncStates.denied.action, short: syncStates.denied.short, onStart: true },
  'read-only': { from: 'ready', make: setFolder('read-only'), says: syncStates.unwritten.words, button: syncStates.unwritten.action, short: syncStates.unwritten.short, onStart: true },
  'no-space': { from: 'ready', make: breakFolder('no-space'), says: syncStates.unwritten.words, button: syncStates.unwritten.action, short: syncStates.unwritten.short, onStart: true },
  io: { from: 'ready', make: breakFolder('io'), says: syncStates.unwritten.words, button: syncStates.unwritten.action, short: syncStates.unwritten.short, onStart: true },
  'own-storage': {
    from: 'ready', says: syncStates.ownStorage.words, button: syncStates.ownStorage.action, short: syncStates.ownStorage.short, onStart: true,
    make: async page => {
      await expect.poll(() => page.evaluate(() => window.sync!.log().lines().length)).toBeGreaterThan(40);
      await page.evaluate(async () => { await window.sync!.other('Tablet', 5, 4, Date.UTC(2026, 11, 25, 8)); window.sync!.store.fail('append', 'no-space'); });
      await pass(page);
    },
  },
  newer: { from: 'newer', says: syncStates.newer.words, short: syncStates.newer.short, onStart: false },
  clock: { from: 'ready', make: page => page.evaluate(async () => { await window.sync!.answer(); window.sync!.tick(-3 * 3_600_000); window.sync!.pass(); }), says: syncStates.clock.words, short: syncStates.clock.short, onStart: true },
  unsaved: {
    from: 'ready', says: syncStates.unsaved.words, button: syncStates.unsaved.action, short: syncStates.unsaved.short, onStart: true,
    make: page => page.evaluate(async () => { window.sync!.store.fail('append', 'no-space'); await window.sync!.answer().catch(() => {}); }),
  },
};

for (const [name, { from, options, make, says, button: action, short, onStart }] of Object.entries(STATES)) {
  test(`the state "${name}" has its own words and action`, async ({ page, appUrl, shot }) => {
    await start(page, appUrl, from, options);
    await goTo(page, 'settings');
    if (from !== 'off') await expect(syncRow(page)).not.toContainText(syncStates.checking.short);
    await make?.(page);
    await expect(syncRow(page)).toContainText(short);
    await syncRow(page).click();
    await expect(heading(page, syncText.title)).toBeFocused();
    const line = onStart ? notice(page).locator('p') : body(page).locator('.TrainerSync__lead').first();
    await expect(line).toHaveText(says);
    if (action) await expect(button(page, action)).toBeVisible();
    else await expect(notice(page).getByRole('button')).toHaveCount(0);
    if (!onStart) await expect(notice(page)).toBeEmpty();
    if (!says.toString().startsWith('Up to date')) await expect(page.locator('.TrainerPage')).not.toContainText('Up to date');
    for (const [width, height] of SIZES) {
      await page.setViewportSize({ width, height });
      await expectFits(page);
      await shot(`state-${name}-${width}x${height}`, 'viewport');
    }
    await goTo(page, 'start');
    if (onStart) await expect(notice(page).locator('p')).toHaveText(says);
    else await expect(notice(page)).toBeEmpty();
  });
}

const shots = async (page: Page, shot: (name: string, target?: 'viewport') => Promise<string>, name: string, end = false) => {
  for (const [width, height] of SIZES) {
    await page.setViewportSize({ width, height });
    await expectFits(page);
    await page.locator('.TrainerPage').evaluate(element => element.scrollTo(0, 0));
    await shot(`${name}-${width}x${height}`, 'viewport');
    if (!end) continue;
    const more = await page.locator('.TrainerPage').evaluate(element => { element.scrollTo(0, element.scrollHeight); return element.scrollTop > 0; });
    if (more) await shot(`${name}-end-${width}x${height}`, 'viewport');
  }
};

test('the setup page says what is shared, what the app cannot do, and how to do it on each device', async ({ page, appUrl, shot }) => {
  for (const platform of ['linux', 'android'] as const) {
    await openSync(page, appUrl, 'off', `&platform=${platform}`);
    const text = (await body(page).innerText()).replace(/\s+/g, ' ');
    for (const words of [syncText.offLead, syncText.sharedText, syncText.notSharedText, syncText.apps]) expect(text).toContain(words);
    // Syncthing is a separate app, this app cannot see it, and this app sends nothing.
    expect(text).toMatch(/It sends nothing\. Syncthing is a separate app.*cannot see whether Syncthing is running/);
    for (const place of ['Documents/apcy-sync', 'Send & Receive', 'top level of the storage', 'Download', 'Android/data', 'Android/obb', 'Syncthing-Fork', 'BasicSync']) expect(text).toContain(place);
    expect(text).toContain(platform === 'linux' ? syncText.stepsLinux : syncText.stepsAndroid);
    await expect(page.getByRole('listitem')).toHaveCount(syncText[platform].length);
    await expect(button(page, syncText.chooseFolder)).toBeInViewport({ ratio: 1 });
    await shots(page, shot, `setup-${platform}`, true);
  }
});

test('an empty folder is used at once, and this device writes its answers there', async ({ page, appUrl }) => {
  await openSync(page, appUrl, 'off');
  await page.evaluate(() => window.sync!.answer());
  await button(page, syncText.chooseFolder).click();
  await expect(body(page)).toContainText(syncStates.ready.words);
  await expect(heading(page, syncText.title)).toBeFocused();
  await expect(body(page)).toContainText(syncText.noOthers);
  const files = await folderFiles(page);
  expect(files).toHaveLength(1);
  expect(files[0][1]).toContain('"type":"answer"');
  await expect(body(page)).toContainText(`${syncText.counted}1 answer`);
  await expect(body(page)).toContainText('/home/learner/Documents/apcy-sync');
});

test('Choose folder opens one chooser however often it is pressed, and a cancelled one changes nothing', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'off');
  await page.evaluate(() => { window.sync!.chooser = 'wait'; });
  const choose = page.locator('.TrainerButton--primary');
  await choose.dblclick();
  await expect(choose).toHaveText(syncText.choosing);
  await expect(choose).toHaveAttribute('aria-disabled', 'true');
  await expect(choose).toBeFocused();
  await choose.click({ force: true });
  await page.keyboard.press('Enter');
  // On a phone the chooser covers the app, which comes back to the foreground after it.
  await pass(page);
  expect(await page.evaluate(() => window.sync!.chooserOpen)).toBe(1);
  await shots(page, shot, 'choosing');
  await page.evaluate(() => { window.sync!.settle!('cancelled'); window.sync!.chooser = 'refuse'; });
  await expect(choose).toHaveText(syncText.chooseFolder);
  await expect(body(page)).toContainText(syncStates.off.words);
  await expect(notice(page)).toBeEmpty();
  // One that does not open says so and can be tried again.
  await choose.click();
  await expect(notice(page)).toContainText(syncText.chooseFailed);
  await page.evaluate(() => { window.sync!.chooser = 'picked'; });
  await button(page, trainerText.tryAgain).click();
  await expect(body(page)).toContainText(syncStates.ready.words);
});

test('a folder that holds progress says whose and how much before anything is imported', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'holds');
  const before = await page.evaluate(() => window.sync!.log().stored().length);
  await button(page, syncText.chooseFolder).click();
  await expect(heading(page, syncText.reviewTitle)).toBeFocused();
  await expect(page.getByRole('listitem').nth(0)).toContainText('Old laptop');
  await expect(page.getByRole('listitem').nth(0)).toContainText('212 answers');
  await expect(page.getByRole('listitem').nth(1)).toContainText('Pixel');
  await expect(page.getByRole('listitem').nth(1)).toContainText('40 answers');
  await shots(page, shot, 'review');

  // Neither coming back to the app nor an answer starts the import, and Start and Settings say it waits.
  const files = await folderFiles(page);
  await pass(page);
  await page.evaluate(() => window.sync!.answer());
  await goTo(page, 'settings');
  await expect(syncRow(page)).toContainText(syncStates.review.short);
  await goTo(page, 'start');
  await expect(notice(page)).toContainText(syncStates.review.words);
  expect(await page.evaluate(() => window.sync!.log().stored().length)).toBe(before + 1);
  expect(await folderFiles(page)).toEqual(files);
  // Closing the app with the question open does not answer it.
  await page.evaluate(() => window.sync!.relaunch());
  await expect(notice(page)).toContainText(syncStates.review.words);
  expect(await page.evaluate(() => window.sync!.log().stored().length)).toBe(before + 1);

  await notice(page).getByRole('button', { name: syncStates.review.action }).click();
  // A cancelled "Choose another" leaves this one waiting.
  await page.evaluate(() => { window.sync!.chooser = 'cancelled'; });
  await button(page, syncText.chooseAnother).click();
  await expect(heading(page, syncText.reviewTitle)).toBeVisible();
  await button(page, syncText.useFolder).click();
  await expect(body(page)).toContainText(/Up to date\. Last answers from Pixel: yesterday/);
  await expect(heading(page, syncText.title)).toBeFocused();
  await expect(body(page)).toContainText('253 answers');
  // Agreed to once, it is not asked about again.
  await page.evaluate(() => window.sync!.relaunch());
  await goTo(page, 'sync');
  await expect(body(page)).toContainText('Up to date.');
});

test('a folder that was not wanted is let go without a trace', async ({ page, appUrl }) => {
  await openSync(page, appUrl, 'holds');
  const before = await page.evaluate(() => [window.sync!.log().stored().length, ...window.sync!.folder.files]);
  await button(page, syncText.chooseFolder).click();
  await button(page, syncText.doNotSync).click();
  await expect(button(page, syncText.chooseFolder)).toBeVisible();
  await expect(body(page)).toContainText(syncStates.off.words);
  expect(await page.evaluate(() => [window.sync!.log().stored().length, ...window.sync!.folder.files])).toEqual(before);
});

test('the wrong level and an unreadable folder are explained, and nothing is written there', async ({ page, appUrl, shot }) => {
  const cases = [
    ['inside', { label: '/home/learner/Documents/apcy-sync/v1' }, syncText.wrongTitle, 'Choose the folder that contains v1'],
    ['inside-device', { label: 'primary:Documents/apcy-sync/v1/a1a1a1a1a1a1a1a1' }, syncText.wrongTitle, 'Choose the folder that contains v1'],
    ['above', { label: '/home/learner/Documents', nested: 'apcy-sync' }, syncText.wrongTitle, 'Choose apcy-sync instead'],
    ['own', { label: '/home/learner/Documents/apcy-sync/.stfolder' }, syncText.wrongTitle, 'Choose apcy-sync instead'],
    ['own-inside', { label: 'Documents/apcy-sync/.stversions/v1' }, syncText.wrongTitle, 'Choose apcy-sync instead'],
  ] as const;
  for (const [name, found, title, words] of cases) {
    await openSync(page, appUrl, 'off');
    await page.evaluate(value => { Object.assign(window.sync!, value); }, found);
    await button(page, syncText.chooseFolder).click();
    await expect(heading(page, title)).toBeFocused();
    await expect(body(page)).toContainText(words);
    await pass(page);
    expect(await folderFiles(page)).toEqual([]);
    // Closing the app with the warning open does not turn the folder into the right one.
    await page.evaluate(() => window.sync!.relaunch());
    await goTo(page, 'settings');
    await expect(syncRow(page)).toContainText(syncStates.review.short);
    await syncRow(page).click();
    await expect(heading(page, title)).toBeFocused();
    await expect(body(page)).toContainText(words);
    await pass(page);
    expect(await folderFiles(page)).toEqual([]);
    if (!['inside-device', 'own-inside'].includes(name)) await shots(page, shot, `review-${name}`);
    // The right one, chosen from here, is used.
    await page.evaluate(() => { Object.assign(window.sync!, { label: 'Documents/apcy-sync', nested: null }); });
    await button(page, syncText.chooseAnother).click();
    await expect(body(page)).toContainText(syncStates.ready.words);
  }
  await openSync(page, appUrl, 'holds');
  await page.evaluate(() => window.sync!.folder.fail('read', 'io'));
  await button(page, syncText.chooseFolder).click();
  await expect(heading(page, syncText.unreadableTitle)).toBeFocused();
  await expect(body(page)).toContainText(syncText.unreadableText);
  await shots(page, shot, 'review-unreadable');
});

test('"Up to date" goes while a write is under way, waiting or failed, and comes back after a pass that worked', async ({ page, appUrl }) => {
  await openSync(page, appUrl, 'ready');
  const lead = body(page).locator('.TrainerSync__lead');
  await expect(lead).toHaveText(/^Up to date/);
  // A private write that has not ended.
  await page.evaluate(() => {
    const { store } = window.sync!, append = store.append;
    (window as unknown as { finish: () => void }).finish = () => {};
    store.append = (...args) => new Promise((done, fail) => { (window as unknown as { finish: () => void }).finish = () => { store.append = append; append(...args).then(done, fail); }; });
  });
  await page.evaluate(() => { void window.sync!.answer(901); });
  await expect(lead).toHaveText(syncStates.waiting.words);
  await pass(page);
  await expect(lead).toHaveText(syncStates.waiting.words);
  await page.evaluate(() => (window as unknown as { finish: () => void }).finish());
  await expect(lead).toHaveText(syncStates.waiting.words);
  await pass(page);
  await expect(lead).toHaveText(/^Up to date/);

  // One that failed: the button saves the same answer, once.
  await page.evaluate(async () => { window.sync!.store.fail('append', 'no-space'); await window.sync!.answer(902).catch(() => {}); });
  await expect(notice(page)).toContainText(syncStates.unsaved.words);
  await expect(page.locator('.TrainerPage')).not.toContainText('Up to date');
  await pass(page);
  await expect(notice(page)).toContainText(syncStates.unsaved.words);
  await page.evaluate(() => window.sync!.store.fail('append', null));
  await button(page, syncStates.unsaved.action).click();
  await expect(notice(page)).toBeEmpty();
  await pass(page);
  await expect(lead).toHaveText(/^Up to date/);
  expect((await records(page, 'answer')).filter(({ set }) => set.endsWith((902).toString(16)))).toHaveLength(1);

  // A folder that cannot be written, then can.
  await breakFolder('io')(page);
  await expect(notice(page)).toContainText(syncStates.unwritten.words);
  await expect(page.locator('.TrainerPage')).not.toContainText('Up to date');
  await page.evaluate(() => { window.sync!.folder.fail('append', null); window.sync!.folder.fail('replace', null); });
  await pass(page);
  await expect(lead).toHaveText(/^Up to date/);
});

test('Details says what is wrong and when it last worked', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'ready');
  await breakFolder('no-space')(page);
  await button(page, syncStates.unwritten.action).click();
  await expect(body(page)).toContainText(syncDetails['no-space']);
  await expect(body(page)).toContainText(syncDetails.safe);
  await expect(body(page)).toContainText('Last time it worked: today, 9:00 AM.');
  await shots(page, shot, 'details');
  await button(page, syncText.hideDetails).click();
  await expect(body(page)).not.toContainText(syncDetails.safe);
});

test('a folder that was deleted and made again is not called up to date until Syncthing has it', async ({ page, appUrl }) => {
  for (const platform of ['linux', 'android']) for (const back of ['the marker', 'a file of another device']) {
    await openSync(page, appUrl, 'ready', `&platform=${platform}`);
    await page.evaluate(() => { window.sync!.folder.files.clear(); window.sync!.folder.setState('missing'); });
    await pass(page);
    await expect(notice(page)).toContainText(syncStates.missing.words);
    await page.evaluate(() => { window.sync!.marker = false; });
    await button(page, syncText.chooseFolder).click();
    const state = page.locator('.TrainerSync__state');
    await expect(state).toHaveText(`${syncStates.unsynced.words}${syncText.unsyncedHow}`);
    await expect(notice(page)).toBeEmpty();
    // It keeps no answer out of the folder, and does not say that one is there before it is.
    await page.evaluate(() => window.sync!.answer());
    await expect(state).toHaveText(syncStates.unsynced.words);
    await pass(page);
    await expect(state).toHaveText(`${syncStates.unsynced.words}${syncText.unsyncedHow}`);
    expect((await folderFiles(page)).some(([, text]) => text.includes('"type":"answer"'))).toBe(true);
    if (back === 'the marker') await page.evaluate(() => { window.sync!.marker = true; });
    else await page.evaluate(at => window.sync!.other('Tablet', 9, 1, at), Date.UTC(2026, 11, 25, 8));
    await pass(page);
    // Syncthing has the folder. What it lost of the other device is still not there, and that is said until it is (#687).
    await expect(state).toContainText(fill(syncStates.lacks.words, PIXEL));
    await expect(state).not.toContainText(syncStates.unsynced.words);
    await expect(state).not.toContainText('Up to date');
    await state.getByRole('button', { name: syncText.writeAll, exact: true }).click();
    await expect(state).toContainText('Up to date.');
  }
});

test('a device without answers is not listed beside one of the same name that has some, unless it is this one', async ({ page, appUrl, shot }) => {
  const at = Date.UTC(2026, 11, 25, 8);
  const add = (name: string, seed: number, count: number) => page.evaluate(args => window.sync!.other(...args), [name, seed, count, at] as [string, number, number, number]);
  await openSync(page, appUrl, 'ready');
  const mine = (await records(page, 'device'))[0].name;
  // Two names that a copied profile left behind, and a new device with a name of its own.
  await add('Pixel', 21, 0);
  await add(mine, 22, 0);
  await add('Tablet', 23, 0);
  await pass(page);
  const rows = page.locator('#trainer-sync-devices ~ ul > li');
  await expect(rows).toHaveCount(3);
  await expect(rows.nth(0)).toContainText(`${mine}${syncText.thisDevice}Last answer`);
  await expect(rows.filter({ hasText: 'Pixel' })).toContainText('Last answer');
  await expect(rows.filter({ hasText: 'Tablet' })).toContainText(syncText.noAnswers);
  await shots(page, shot, 'devices');

  // This device stays, without answers of its own beside the one it was copied from. So it does before the folder is in use.
  await openSync(page, appUrl, 'off');
  await add(mine, 24, 5);
  await add(mine, 25, 0);
  await button(page, syncText.chooseFolder).click();
  await expect(page.getByRole('listitem')).toHaveCount(1);
  await expect(page.getByRole('listitem')).toContainText('5 answers');
  await button(page, syncText.useFolder).click();
  await expect(rows).toHaveCount(2);
  await expect(rows.nth(0)).toContainText(`${syncText.thisDevice}${syncText.noAnswers}`);
  await expect(rows.nth(1)).toContainText('Last answer');
});

test('several things at once are all said, one record is one record, and a folder chosen again is used', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'gap', '&gap=1');
  await expect(body(page)).toContainText(fill(syncStates.gapOne.words, PIXEL));
  await setFolder('missing')(page);
  await expect(notice(page)).toContainText(syncStates.missing.words);
  await expect(body(page)).toContainText(fill(syncStates.gapOne.words, PIXEL));
  await shots(page, shot, 'missing-and-gap');
  // With one answer this device does not have, it is shown first. With nothing new, it is used at once.
  const added = await page.evaluate(() => window.sync!.other('Tablet', 5, 1, Date.UTC(2026, 11, 25, 8)));
  await button(page, syncStates.missing.action).click();
  await expect(heading(page, syncText.reviewTitle)).toBeFocused();
  await expect(page.getByRole('listitem').filter({ hasText: syncText.thisDevice })).toContainText('6 answers');
  await button(page, syncText.useFolder).click();
  await expect(notice(page)).toBeEmpty();
  await expect(page.getByRole('listitem').filter({ hasText: 'Tablet' })).toBeVisible();
  expect((await folderFiles(page)).some(([path]) => path.includes(added))).toBe(true);
  await setFolder('no-permission')(page);
  await button(page, syncStates.denied.action).click();
  await expect(notice(page)).toBeEmpty();
  await expect(body(page)).toContainText(fill(syncStates.gapOne.words, PIXEL));
  await expect(heading(page, syncText.title)).toBeFocused();
});

test('a page that takes the place of another starts at its top', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await openSync(page, appUrl, 'off');
  const scroller = page.locator('.TrainerPage');
  const toEnd = () => scroller.evaluate(element => { element.scrollTo(0, element.scrollHeight); return element.scrollTop; });
  expect(await toEnd()).toBeGreaterThan(100);
  await button(page, syncText.chooseFolder).click();
  await expect(body(page).locator('.TrainerSync__lead')).toHaveText(syncStates.ready.words);
  expect(await scroller.evaluate(element => element.scrollTop)).toBe(0);
  expect(await toEnd()).toBeGreaterThan(100);
  await button(page, syncText.stop).click();
  await expect(body(page).locator('.TrainerSync__lead')).toHaveText(syncStates.off.words);
  expect(await scroller.evaluate(element => element.scrollTop)).toBe(0);
});

test('"Write everything I have" puts back what the folder lost', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'ready');
  await expect(body(page)).toContainText('46 answers');
  await expect(body(page)).toContainText(syncText.writeAllText);
  await shots(page, shot, 'folder', true);
  await page.evaluate(() => window.sync!.folder.files.clear());
  await button(page, syncText.writeAll).click();
  await expect(body(page)).toContainText(syncText.wroteAll);
  const files = await folderFiles(page);
  expect(files.map(([path]) => path.replace(/[0-9a-f]{16}/g, 'dev')).sort()).toEqual(['v1/dev/2026-12.jsonl', 'v1/dev/carry-dev.jsonl']);
  expect(files.flatMap(([, text]) => text.match(/"type":"answer"/g) ?? [])).toHaveLength(46);
  await page.evaluate(() => { window.sync!.folder.files.clear(); window.sync!.folder.fail('append', 'io'); });
  await button(page, syncText.writeAll).click();
  await expect(body(page)).toContainText(syncText.notAllWritten);
});

test('a folder that lacks what another device wrote has "Write everything I have" beside the words, which ends it (#687)', async ({ page, appUrl }) => {
  await openSync(page, appUrl, 'ready');
  await expect(body(page)).toContainText('46 answers');
  const state = body(page).locator('.TrainerSync__state');
  await expect(state.locator('.TrainerSync__lead')).toHaveText(STATES.ready.says);
  await expect(state.getByRole('button')).toHaveCount(0);
  await page.evaluate(() => window.sync!.folder.files.clear());
  await pass(page);
  await expect(state.locator('.TrainerSync__lead')).toHaveText(fill(syncStates.lacks.words, PIXEL));
  await expect(page.locator('.TrainerPage')).not.toContainText('Up to date');
  await expect(notice(page)).toBeEmpty();
  expect((await folderFiles(page)).map(([path]) => path.replace(/[0-9a-f]{16}/g, 'dev'))).toEqual(['v1/dev/2026-12.jsonl']);
  await state.getByRole('button', { name: syncText.writeAll, exact: true }).click();
  await expect(state.locator('.TrainerSync__lead')).toHaveText(STATES.ready.says);
  await expect(state.getByRole('button')).toHaveCount(0);
  expect((await folderFiles(page)).map(([path]) => path.replace(/[0-9a-f]{16}/g, 'dev')).sort()).toEqual(['v1/dev/2026-12.jsonl', 'v1/dev/carry-dev.jsonl']);
});

test('Stop syncing keeps the progress here and the files there, and says both', async ({ page, appUrl }) => {
  await openSync(page, appUrl, 'ready');
  await expect(body(page)).toContainText('46 answers');
  await expect(body(page)).toContainText(syncText.stopText);
  const files = await folderFiles(page);
  await page.evaluate(() => window.sync!.folder.fail('forget', 'io'));
  await button(page, syncText.stop).click();
  await expect(notice(page)).toContainText(syncText.stopFailed);
  await page.evaluate(() => window.sync!.folder.fail('forget', null));
  await button(page, trainerText.tryAgain).click();
  await expect(button(page, syncText.chooseFolder)).toBeVisible();
  await expect(heading(page, syncText.title)).toBeFocused();
  await page.evaluate(() => window.sync!.answer());
  await pass(page);
  expect(await folderFiles(page)).toEqual(files);
  expect(await records(page, 'answer')).toHaveLength(47);
});

test('this device can be renamed, by keyboard alone, and the name is a record that stays', async ({ page, appUrl, shot }) => {
  await openSync(page, appUrl, 'ready');
  await button(page, syncText.rename).focus();
  await page.keyboard.press('Enter');
  const field = page.getByLabel(syncText.renameLabel);
  await expect(field).toBeFocused();
  await expect(field).toHaveValue('Laptop');
  await shots(page, shot, 'rename');
  // Escape ends the renaming and stays on the page.
  await page.keyboard.press('Escape');
  await expect(button(page, syncText.rename)).toBeFocused();
  await expect(heading(page, syncText.title)).toBeVisible();

  await page.keyboard.press('Enter');
  await field.fill('Study laptop');
  await page.evaluate(() => window.sync!.store.fail('append', 'no-space'));
  await page.keyboard.press('Enter');
  await expect(page.getByRole('alert')).toHaveText(syncText.renameFailed);
  await page.evaluate(() => window.sync!.store.fail('append', null));
  await button(page, syncText.save).click();
  await expect(page.locator('.OwnDevice')).toContainText('Study laptop');
  await expect(button(page, syncText.rename)).toBeFocused();
  const own = async () => (await records(page, 'device')).filter(({ platform }) => platform === 'linux').map(({ name }) => name);
  expect(await own()).toEqual(['Laptop', 'Study laptop']);
  await pass(page);
  await expect.poll(async () => (await folderFiles(page)).some(([, text]) => text.includes('Study laptop'))).toBe(true);
  await page.evaluate(() => window.sync!.relaunch());
  await goTo(page, 'sync');
  await expect(page.locator('.OwnDevice')).toContainText('Study laptop');
  expect(await own()).toEqual(['Laptop', 'Study laptop']);
});

test('Settings switches programs and takes exam dates, each saved at once, and Start follows', async ({ page, appUrl, shot }) => {
  await start(page, appUrl, 'off');
  await goTo(page, 'settings');
  await expect(body(page)).toContainText(syncText.programsNote);
  await shots(page, shot, 'settings');
  await program(page, programNames.bc).click();
  await expect(program(page, programNames.bc)).not.toBeChecked();
  await expect(addDate(page, programNames.bc)).toHaveCount(0);
  await addDate(page, programNames.cy).click();
  await expect(examDate(page, programNames.cy)).toBeFocused();
  await examDate(page, programNames.cy).fill('2027-05-12');
  await expect.poll(async () => (await records(page, 'prefs')).length).toBe(2);
  // Each record holds what was changed and nothing else.
  expect((await records(page, 'prefs')).map(({ programs }) => programs)).toEqual([{ bc: { on: false } }, { cy: { exam: '2027-05-12' } }]);
  await shots(page, shot, 'settings-changed');

  // The length chosen on Start and the programs do not undo each other. Start offers the lengths once there is an answer.
  await page.evaluate(() => window.sync!.answer());
  await goTo(page, 'start');
  await page.getByRole('radio', { name: fill(startText.minutes, { minutes: 10 }), exact: true }).check();
  await goTo(page, 'settings');
  await expect(examDate(page, programNames.cy)).toHaveValue('2027-05-12');
  await button(page, `${syncText.removeDate} ${programNames.cy}`).click();
  await expect(addDate(page, programNames.cy)).toBeFocused();
  for (const name of [programNames.cy, programNames['sat-rw'], programNames['sat-math']]) {
    await program(page, name).focus();
    await page.keyboard.press('Space');
    await expect(program(page, name)).not.toBeChecked();
  }
  await expect.poll(async () => (await records(page, 'prefs')).slice(2).map(({ programs, minutes }) => programs ?? minutes))
    .toEqual([10, { cy: { exam: null } }, { cy: { on: false } }, { 'sat-rw': { on: false } }, { 'sat-math': { on: false } }]);
  await goTo(page, 'start');
  await expect(page.getByText(startText.noProgram)).toBeVisible();
  await button(page, startText.openSettings).click();
  await program(page, programNames['sat-math']).click();
  await goTo(page, 'start');
  await expect(page.getByRole('button', { name: /^Start 10 minutes/ })).toBeVisible();
});

test('a setting that is not saved says so and is saved on a second try', async ({ page, appUrl, shot }) => {
  await start(page, appUrl, 'off');
  await goTo(page, 'settings');
  await page.evaluate(() => window.sync!.store.fail('append', 'no-space'));
  await program(page, programNames.cy).click();
  await expect(notice(page)).toContainText(syncText.unsavedChange);
  await expect(program(page, programNames.cy)).not.toBeChecked();
  expect(await records(page, 'prefs')).toEqual([]);
  await shots(page, shot, 'settings-unsaved');
  await page.evaluate(() => window.sync!.store.fail('append', null));
  await button(page, trainerText.tryAgain).click();
  await expect(notice(page)).toBeEmpty();
  expect(await records(page, 'prefs')).toHaveLength(1);
});

test('a date typed by hand is saved once, and half a date or a past one is not', async ({ page, appUrl, browserName }) => {
  test.skip(browserName === 'webkit', 'The order in which this engine takes typed parts of a date differs; `fill` covers saving there.');
  await start(page, appUrl, 'off');
  await goTo(page, 'settings');
  const field = examDate(page, programNames.cy);
  // Left empty, the field goes again: nothing on the page looks like a date that is not there.
  await addDate(page, programNames.cy).click();
  await program(page, programNames.bc).focus();
  await expect(field).toHaveCount(0);
  await addDate(page, programNames.cy).click();
  await expect(field).toBeFocused();
  await page.keyboard.type('05122027');
  await expect.poll(async () => (await records(page, 'prefs')).map(({ programs }) => programs.cy?.exam)).toEqual(['2027-05-12']);
  await field.focus();
  await page.keyboard.press('Backspace');
  await program(page, programNames.cy).focus();
  await expect(field).toHaveValue('2027-05-12');
  await field.fill('2026-12-01');
  await program(page, programNames.cy).focus();
  await expect(field).toHaveValue('2027-05-12');
  expect(await records(page, 'prefs')).toHaveLength(1);
});

test('Back leads from Sync to where it was opened, and a browser build says why it cannot sync', async ({ page, appUrl, shot }) => {
  await start(page, appUrl, 'ready');
  await goTo(page, 'settings');
  await syncRow(page).click();
  for (const back of [() => button(page, syncText.back).click(), () => page.keyboard.press('Escape'), () => page.goBack()]) {
    await expect(heading(page, syncText.title)).toBeFocused();
    await back();
    await expect(heading(page, trainerText.settings)).toBeFocused();
    await syncRow(page).click();
  }
  await setFolder('missing')(page);
  await goTo(page, 'start');
  await notice(page).getByRole('button').click();
  await expect(heading(page, syncText.title)).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(heading(page, trainerText.area)).toBeFocused();

  await openSync(page, appUrl, 'off', '&browser=1');
  await expect(body(page)).toContainText(syncText.inBrowser);
  await shots(page, shot, 'browser');
});

test('a busy button is grey in forced colours', async ({ page, appUrl, shot, browserName }) => {
  test.skip(browserName === 'webkit', 'This engine has no forced colours.');
  await page.emulateMedia({ forcedColors: 'active' });
  await openSync(page, appUrl, 'off');
  await page.evaluate(() => { window.sync!.chooser = 'wait'; });
  await button(page, syncText.chooseFolder).click();
  const colours = await button(page, syncText.choosing).evaluate(element => {
    const probe = document.body.appendChild(document.createElement('i'));
    probe.style.color = 'GrayText';
    const { color, borderTopColor } = getComputedStyle(element);
    return { grey: getComputedStyle(probe).color, color, borderTopColor };
  });
  expect(colours).toEqual({ grey: colours.grey, color: colours.grey, borderTopColor: colours.grey });
  await shots(page, shot, 'busy-forced-colours');
});

test('works at 200% zoom, with safe areas, forced colours and reduced motion', async ({ page, appUrl, shot }) => {
  for (const [width, height, name] of [[480, 270, '960x540'], [720, 450, '1440x900'], [320, 458, '640x916']] as const) {
    await page.setViewportSize({ width, height });
    for (const [state, place] of [['off', 'sync'], ['ready', 'sync'], ['ready', 'settings']] as const) {
      await start(page, appUrl, state);
      await goTo(page, place);
      await expectFits(page);
      const last = page.locator('.TrainerPage button').last();
      await last.focus();
      await expect(last).toBeInViewport({ ratio: 1 });
      await shot(`zoom-200-${name}-${state}-${place}`, 'viewport');
    }
  }
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  await page.setViewportSize({ width: 360, height: 800 });
  for (const place of ['settings', 'sync'] as const) {
    await start(page, appUrl, 'ready');
    await goTo(page, place);
    await shot(`forced-colours-${place}`, 'viewport');
  }
  expect(await page.evaluate(() => document.getAnimations().length)).toBe(0);
});
