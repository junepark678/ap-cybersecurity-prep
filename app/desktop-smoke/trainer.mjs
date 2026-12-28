#!/usr/bin/env node
// The Trainer's commands in the real development AppImage (ADR 0010 section 3.7): the message fallback under the
// unchanged policy, the private store, the GTK folder chooser, the folder, and what survives a relaunch from another
// AppDir. Then a learner's first answer through the screens themselves, over a restart, and the file of answers saved to Downloads. Run it beside smoke.mjs, under Xvfb and a D-Bus session bus; `tools/desktop-linux.sh smoke` does.
//
//   node desktop-smoke/trainer.mjs --appdir <extracted AppImage> --webkit-driver <wrapper> [--artifacts-dir <dir>]
//
// The app runs in a throwaway profile and the "sync folder" is a directory inside it. No Syncthing is involved.

import assert from 'node:assert/strict';
import { execFile } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import {
  cpSync, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, rmSync, symlinkSync, writeFileSync,
} from 'node:fs';
import { join, resolve } from 'node:path';
import { parseArgs, promisify } from 'node:util';

import { killLeftovers, startDriver } from './driver.mjs';
import { installViolationLog, takeViolations } from './probes.mjs';
import { processesWithToken } from './procfs.mjs';
import { appFoldersIn, assertIsolated, createProfile, DEV_IDENTIFIER, realDataRoot } from './profile.mjs';

const run = promisify(execFile);
const sleep = (ms) => new Promise((done) => setTimeout(done, ms));
const { values } = parseArgs({
  options: { appdir: { type: 'string' }, 'webkit-driver': { type: 'string' }, 'artifacts-dir': { type: 'string' } },
});
if (!values.appdir || !values['webkit-driver']) {
  console.error('usage: node desktop-smoke/trainer.mjs --appdir <path> --webkit-driver <path> [--artifacts-dir <dir>]');
  process.exit(2);
}
const appDir = resolve(values.appdir);
if (!readFileSync(join(appDir, 'usr/bin/practice-exam')).includes(Buffer.from(DEV_IDENTIFIER))) {
  console.error(`${appDir} is not the development build`);
  process.exit(2);
}

const token = randomUUID();
const profile = createProfile({ identifier: DEV_IDENTIFIER, token });
assertIsolated(profile);
const realBefore = appFoldersIn(realDataRoot());
const logDir = values['artifacts-dir'] && resolve(values['artifacts-dir']);
if (logDir) mkdirSync(logDir, { recursive: true });

const MINE = 'a1a1a1a1a1a1a1a1';
const OTHER = 'b2b2b2b2b2b2b2b2';
const DEVICE = `{"v":1,"dev":"${MINE}"}`;
const MONTH = `v1/${MINE}/2026-12.jsonl`;
const synced = join(profile.root, 'synced');
mkdirSync(synced);

let driver = null;
let client = null;
let launches = 0;

/** Script errors of the page, and each launch's policy violations, gathered before the app exits. */
const problems = { errors: [], violations: [] };

async function launch(from) {
  launches += 1;
  driver = await startDriver({
    driverBin: resolve(values['webkit-driver']),
    webKitDriver: true,
    env: { ...profile.env, TAURI_WEBVIEW_AUTOMATION: 'true' },
    logDir,
    label: `trainer-driver-${launches}`,
  });
  client = driver.client;
  await client.newSession({ 'webkitgtk:browserOptions': { binary: join(from, 'AppRun'), args: [] } }, { timeoutMs: 90_000 });
  await client.setTimeouts({ script: 60_000, pageLoad: 60_000, implicit: 0 });
  await until(() => client.execute('return document.readyState === "complete"'), 'the page to load');
  await client.execute(`return (${installViolationLog.toString()})()`);
  await client.execute(`
    window.__apcyErrors = [];
    addEventListener('error', (event) => window.__apcyErrors.push(String(event.message)));
    addEventListener('unhandledrejection', (event) => window.__apcyErrors.push(String(event.reason)));`);
}

async function close() {
  if (client?.sessionId) {
    problems.errors.push(...await client.execute('return window.__apcyErrors.splice(0)'));
    problems.violations.push(await violations());
    await client.deleteSession().catch(() => {});
  }
  await driver?.stop();
  driver = null;
  client = null;
  await until(() => !processesWithToken(token).some((entry) => entry.cmdline.join(' ').includes('usr/bin/practice-exam')), 'the app to exit');
}

async function until(test, what, timeoutMs = 10_000) {
  const end = Date.now() + timeoutMs;
  for (;;) {
    const value = await test();
    if (value) return value;
    if (Date.now() > end) throw new Error(`timed out waiting for ${what}`);
    await sleep(100);
  }
}

const violations = () => client.execute(`return (${takeViolations.toString()})()`);

/** `{value}` or `{error}`, exactly as the page sees the command settle. */
const settle = (command, args = {}) => client.executeAsync(`
  const done = arguments[arguments.length - 1];
  window.__TAURI_INTERNALS__.invoke(arguments[0], arguments[1]).then(
    (value) => done({ value: value === undefined ? null : value }),
    (error) => done({ error }));`, [command, args]);

async function call(command, args) {
  const result = await settle(command, args);
  assert.ok(!('error' in result), `${command} ${JSON.stringify(args)}: ${JSON.stringify(result.error)}`);
  return result.value;
}

async function refused(code, command, args) {
  const result = await settle(command, args);
  assert.equal(result.error?.code, code, `${command} ${JSON.stringify(args)}: ${JSON.stringify(result)}`);
}

const text = async (kind, path) => (await call(`trainer_${kind}_read`, { path, offset: 0, max: 10_000 })).text;
const sizes = async (kind) => Object.fromEntries((await call(`trainer_${kind}_list`)).map((entry) => [entry.path, entry.size]));

/** Answer the open folder chooser with real key events. */
async function answerChooser(keys) {
  const { stdout } = await run('xdotool', ['search', '--sync', '--onlyvisible', '--name', '^Choose the sync folder$'], { env: profile.env, timeout: 15_000 });
  const window = stdout.split('\n')[0];
  await sleep(500);
  await run('xdotool', ['windowfocus', '--sync', window], { env: profile.env, timeout: 5000 });
  for (const [verb, ...rest] of keys) {
    await run('xdotool', [verb, ...rest], { env: profile.env, timeout: 15_000 });
    await sleep(500);
  }
}

async function pick(keys) {
  await client.execute(`
    window.__apcyPick = null;
    window.__TAURI_INTERNALS__.invoke('trainer_folder_pick').then(
      (value) => { window.__apcyPick = { value }; }, (error) => { window.__apcyPick = { error }; });`);
  await answerChooser(keys);
  return until(() => client.execute('return window.__apcyPick'), 'the folder chooser to answer');
}

/** The element that XPath finds, once it is there. */
const shown = (xpath) => until(async () => (await client.findElements('xpath', xpath))[0], xpath);
const click = async (xpath) => client.clickElement(await shown(xpath));
const heading = (words) => shown(`//h1[normalize-space()="${words}"]`);
const button = (words) => `//button[normalize-space()="${words}"]`;
// The app opens there by itself when the Trainer was used last.
const openTrainer = async () => { await click(`${button('Open the Trainer')} | //h1[normalize-space()="Trainer"]`); await heading('Trainer'); };

/** The answers in the learner's own log, read from the disk. */
function answersOnDisk() {
  const own = join(profile.dataFolder, 'trainer/own');
  const lines = readdirSync(own).flatMap((name) => readFileSync(join(own, name), 'utf8').trimEnd().split('\n'));
  return lines.map((line) => JSON.parse(line)).filter(({ type }) => type === 'answer');
}

const results = [];
async function check(id, body) {
  try {
    await body();
    results.push({ id, status: 'pass' });
    console.log(`PASS ${id}`);
  } catch (error) {
    results.push({ id, status: 'fail', detail: String(error.stack ?? error) });
    console.log(`FAIL ${id} - ${error.message}`);
    throw error;
  }
}

async function main() {
  await launch(appDir);

  await check('trainer.message-fallback', async () => {
    const info = await call('trainer_device_info');
    assert.equal(info.platform, 'linux');
    assert.equal(info.app, '0.1.0');
    assert.match(info.webview, /^\d+\.\d+/);
    assert.ok(info.name);
    await sleep(300);
    const first = await violations();
    assert.ok(first.length >= 1 && first.length <= 2, JSON.stringify(first));
    for (const violation of first) {
      assert.equal(violation.directive, 'connect-src');
      assert.equal(violation.blocked, 'ipc://localhost/trainer_device_info');
    }
    await call('trainer_device_info');
    await sleep(300);
    assert.deepEqual(await violations(), [], 'later commands go straight to postMessage');
  });

  await check('trainer.private-store', async () => {
    assert.deepEqual(await call('trainer_private_list'), []);
    assert.equal(await call('trainer_private_append', { path: 'trainer/device.json', text: DEVICE, expectedSize: 0 }), DEVICE.length);
    assert.equal(await call('trainer_private_append', { path: 'trainer/own/2026-12.jsonl', text: 'one\n', expectedSize: 0 }), 4);
    await refused('size-mismatch', 'trainer_private_append', { path: 'trainer/own/2026-12.jsonl', text: 'two\n', expectedSize: 3 });
    assert.equal(await text('private', 'trainer/own/2026-12.jsonl'), 'one\n');
    await call('trainer_private_replace', { path: 'trainer/draft.json', text: '{}' });
    await refused('missing', 'trainer_private_read', { path: 'trainer/sync.json', offset: 0, max: 9 });
    assert.deepEqual(await sizes('private'), { 'trainer/device.json': DEVICE.length, 'trainer/draft.json': 2, 'trainer/own/2026-12.jsonl': 4 });
    for (const path of ['../x', '/etc/passwd', 'sync-folder', 'trainer/../sync-folder', 'localstorage/tauri_localhost_0.localstorage']) {
      await refused('bad-path', 'trainer_private_read', { path, offset: 0, max: 9 });
      await refused('bad-path', 'trainer_private_replace', { path, text: 'x' });
      await refused('bad-path', 'trainer_private_append', { path, text: 'x', expectedSize: 0 });
    }
  });

  await check('trainer.folder-off', async () => {
    assert.deepEqual(await call('trainer_folder_status'), { state: 'off', label: null, nested: null, marker: false });
    await refused('missing', 'trainer_folder_list');
    await refused('missing', 'trainer_folder_append', { path: MONTH, text: 'x', expectedSize: 0 });
  });

  await check('trainer.chooser-cancel', async () => {
    assert.deepEqual(await pick([['key', 'Escape']]), { value: 'cancelled' });
    assert.deepEqual(await call('trainer_folder_status'), { state: 'off', label: null, nested: null, marker: false });
  });

  await check('trainer.chooser-pick', async () => {
    assert.deepEqual(await pick([['key', 'ctrl+l'], ['type', '--delay', '20', synced], ['key', 'Return']]), { value: 'picked' });
    assert.deepEqual(await call('trainer_folder_status'), { state: 'ready', label: synced, nested: null, marker: false });
  });

  await check('trainer.folder', async () => {
    assert.equal(await call('trainer_folder_append', { path: MONTH, text: 'one\n', expectedSize: 0 }), 4);
    assert.equal(await call('trainer_folder_append', { path: MONTH, text: 'two\n', expectedSize: 4 }), 8);
    await call('trainer_folder_replace', { path: `reports/${MINE}.json`, text: '{}', expectedSize: 0 });
    await refused('size-mismatch', 'trainer_folder_replace', { path: MONTH, text: 'x', expectedSize: 4 });
    for (const path of [`v1/${OTHER}/2026-12.jsonl`, `reports/${OTHER}.json`, 'packs/a.json', `v1/${MINE}/../${OTHER}/2026-12.jsonl`, `${synced}/${MONTH}`]) {
      await refused('bad-path', 'trainer_folder_append', { path, text: 'x', expectedSize: 0 });
      await refused('bad-path', 'trainer_folder_replace', { path, text: 'x' });
    }
    await refused('bad-path', 'trainer_folder_read', { path: '.stignore', offset: 0, max: 9 });
    mkdirSync(join(synced, 'v1', OTHER));
    writeFileSync(join(synced, 'v1', OTHER, '2026-11.jsonl'), 'theirs\n');
    symlinkSync('/etc/hostname', join(synced, 'v1', OTHER, '2026-12.jsonl'));
    await refused('bad-path', 'trainer_folder_read', { path: `v1/${OTHER}/2026-12.jsonl`, offset: 0, max: 99 });
    assert.deepEqual(await sizes('folder'), { [MONTH]: 8, [`reports/${MINE}.json`]: 2, [`v1/${OTHER}/2026-11.jsonl`]: 7 });
    assert.equal(await text('folder', MONTH), 'one\ntwo\n');
    assert.equal(readFileSync(join(synced, MONTH), 'utf8'), 'one\ntwo\n');
  });

  await check('trainer.folder-away', async () => {
    renameSync(synced, `${synced}.away`);
    assert.equal((await call('trainer_folder_status')).state, 'missing');
    await refused('missing', 'trainer_folder_list');
    await refused('missing', 'trainer_folder_append', { path: MONTH, text: 'x', expectedSize: 0 });
    assert.ok(!existsSync(synced), 'the folder is not made again');
    renameSync(`${synced}.away`, synced);
  });

  await check('trainer.keep-awake', async () => {
    await call('trainer_keep_awake', { on: true });
    await call('trainer_keep_awake', { on: false });
  });

  // A temporary file of ours left by a kill, and one Syncthing is still writing.
  const leftovers = [join(profile.dataFolder, 'trainer/own'), join(synced, 'v1', MINE)].map((dir) => join(dir, '.syncthing.apcy-1-1.tmp'));
  const theirs = join(synced, 'v1', MINE, '.syncthing.2026-12.jsonl.tmp');

  await check('trainer.survives-an-update', async () => {
    await client.execute('localStorage.setItem("apcy:v1:smoke-trainer", "kept")');
    await sleep(1000);
    const before = await sizes('private');
    await close();
    for (const path of [...leftovers, theirs]) writeFileSync(path, 'half');
    // An updated AppImage is the same identifier run from another AppDir.
    const updated = join(profile.root, 'updated.AppDir');
    cpSync(appDir, updated, { recursive: true, verbatimSymlinks: true });
    await launch(updated);
    assert.deepEqual(await sizes('private'), before);
    assert.equal(await text('private', 'trainer/own/2026-12.jsonl'), 'one\n');
    assert.deepEqual(await call('trainer_folder_status'), { state: 'ready', label: synced, nested: null, marker: false });
    assert.equal(await client.execute('return localStorage.getItem("apcy:v1:smoke-trainer")'), 'kept');
  });

  await check('trainer.temporary-files', async () => {
    await until(() => !leftovers.some(existsSync), 'our temporary files to be removed');
    assert.ok(existsSync(theirs), 'Syncthing\'s own temporary file stays');
  });

  await check('trainer.forget', async () => {
    await call('trainer_folder_forget');
    assert.deepEqual(await call('trainer_folder_status'), { state: 'off', label: null, nested: null, marker: false });
    assert.equal(readFileSync(join(synced, MONTH), 'utf8'), 'one\ntwo\n');
    assert.deepEqual(readdirSync(join(profile.dataFolder, 'trainer')).sort(), ['device.json', 'draft.json', 'own']);
  });

  // From here on the screens write the files, for a learner who has none yet.
  await close();
  rmSync(join(profile.dataFolder, 'trainer'), { recursive: true });
  await launch(appDir);

  await check('trainer.journey-no-folder', async () => {
    await openTrainer();
    await click(button('Settings'));
    await click('//li[@class="SettingsRow"]/button[starts-with(normalize-space(), "Sync")]');
    await heading('Sync');
    await click(button('Choose folder'));
    await answerChooser([['key', 'Escape']]);
    await shown(button('Choose folder'));
    assert.deepEqual(await call('trainer_folder_status'), { state: 'off', label: null, nested: null, marker: false });
    await click(button('Start'));
    await heading('Trainer');
  });

  await check('trainer.calculator-key', async () => {
    await click(button('Settings'));
    for (const program of ['Cybersecurity', 'Calculus BC', 'Reading and Writing']) {
      const label = `//label[contains(@class,"Program__switch")][.//span[normalize-space()="${program}"]]`;
      const control = await shown(`${label}//input[@role="switch"]`);
      if (await client.elementProperty(control, 'checked')) await client.clickElement(control);
    }
    await click(button('Start'));
    await heading('Trainer');
    await click('//button[starts-with(@aria-label, "Start 5 minutes")]');
    await heading('Question 1');
    await sleep(500);
    await run('xdotool', ['key', 'k'], { env: profile.env, timeout: 5000 });
    const field = await shown('//div[contains(@class,"CalcPanel")]//input[@aria-label="Row 1"]');
    await client.sendKeys(field, 'sec(pi/3)');
    await until(() => client.execute('return document.querySelector(".CalcPanel .WkResult")?.getAttribute("data-value") === "2"'), 'calculator result 2');
    // In the field k is a letter. Escape closes the calculator and gives the question its keys back.
    await run('xdotool', ['key', 'Escape'], { env: profile.env, timeout: 5000 });
    await until(() => client.execute('return !document.querySelector(".CalcPanel")'), 'calculator to close');
    await heading('Question 1');

    // Opened again it keeps the row and gives the keys to a new one under it. Table must leave them in the calculator.
    await run('xdotool', ['key', 'k'], { env: profile.env, timeout: 5000 });
    const row = await shown('//div[contains(@class,"CalcPanel")]//input[@aria-label="Row 2"]');
    await until(() => client.execute('return document.activeElement?.getAttribute("aria-label") === "Row 2"'), 'the new row to have the keys');
    await client.sendKeys(row, 'y=x');
    await click('//button[@aria-label="Row 2 menu"]');
    await click('//button[@data-choice="table"]');
    assert.equal(await client.execute('return !!document.activeElement?.closest(".CalcPanel")'), true, 'focus remains in the calculator after Table');
    await run('xdotool', ['key', 'n', 'b'], { env: profile.env, timeout: 5000 });
    await sleep(150);
    await heading('Question 1');
    assert.equal((await client.findElements('xpath', '//div[@class="TrainerQuestion"]//*[@aria-checked="true"]')).length, 0);
    assert.equal((await client.findElements('xpath', '//*[normalize-space()="Not known yet"]')).length, 0);
    assert.equal((await client.findElements('xpath', '//h2[normalize-space()="Explanation"]')).length, 0);
    await click(button('Leave'));
    await heading('Trainer');
  });

  let answered;
  await check('trainer.journey-answer', async () => {
    await click('//button[starts-with(@aria-label, "Start 5 minutes")]');
    await heading('Question 1');
    const field = '//*[@role="radio" and @data-option] | //div[@class="TrainerQuestion"]//input';
    const answer = await shown(field);
    // The screen takes a tap this soon after a new question for a slip.
    await sleep(500);
    if (await client.elementProperty(answer, 'tagName') === 'INPUT') await client.sendKeys(answer, '1');
    else await client.clickElement(answer);
    await click(button('Check'));
    // The explanation comes once the answer is saved.
    await shown('//h2[normalize-space()="Explanation"]');
    answered = answersOnDisk();
    assert.equal(answered.length, 1);
  });

  await check('trainer.journey-restart', async () => {
    await close();
    await launch(appDir);
    await openTrainer();
    await click('//button[@aria-label="Continue, 1 done"]');
    await heading('Question 2');
    assert.deepEqual(answersOnDisk(), answered);
    assert.deepEqual(await call('trainer_folder_status'), { state: 'off', label: null, nested: null, marker: false });
  });

  await check('trainer.journey-export', async () => {
    await click(button('Leave'));
    await heading('Trainer');
    await click(button('Progress'));
    await click(button('Save'));
    // The shell's stage in Downloads is hidden, and the file appears under its public name only when it is whole.
    const saved = () => readdirSync(profile.downloads).filter((name) => !name.startsWith('.'));
    await until(() => saved().length, 'the file in Downloads');
    const [name, ...others] = saved();
    assert.match(name, /^trainer-log-\d{4}-\d{2}-\d{2}\.jsonl$/);
    assert.deepEqual(others, []);
    const own = join(profile.dataFolder, 'trainer/own');
    const log = readdirSync(own).sort().map((file) => readFileSync(join(own, file), 'utf8')).join('');
    assert.equal(readFileSync(join(profile.downloads, name), 'utf8'), log);
  });

  await check('trainer.no-page-error', async () => {
    await close();
    const [first, ...later] = problems.violations;
    assert.deepEqual(first, [], 'the first launch logged its one refusal before the fallback check, and nothing after');
    // Each later launch logs the refused ipc:// request of its first command, and nothing else. One that opens in the
    // Trainer by itself makes that request before anybody listens here.
    assert.equal(later.length, 3);
    for (const refusals of later) {
      assert.ok(refusals.length <= 2, JSON.stringify(refusals));
      for (const violation of refusals) {
        assert.equal(violation.directive, 'connect-src');
        assert.match(violation.blocked, /^ipc:\/\/localhost\/trainer_/);
      }
    }
    assert.deepEqual(problems.errors, []);
  });
}

let failed = false;
try {
  await main();
} catch (error) {
  failed = true;
  if (!results.some((result) => result.status === 'fail')) console.log(`FAIL run - ${error.stack ?? error}`);
} finally {
  await close().catch(() => {});
  const left = await killLeftovers(token);
  const strays = appFoldersIn(realDataRoot()).filter((name) => !realBefore.includes(name));
  if (left.length || strays.length) {
    failed = true;
    console.log(`FAIL trainer.teardown - ${JSON.stringify({ left, strays })}`);
  }
  if (logDir) writeFileSync(join(logDir, 'trainer-report.json'), `${JSON.stringify({ failed, results }, null, 2)}\n`);
  profile.cleanup();
}
console.log(`${results.filter((result) => result.status === 'pass').length} passed, ${failed ? 'FAILED' : 'none failed'}`);
process.exit(failed ? 1 : 0);
