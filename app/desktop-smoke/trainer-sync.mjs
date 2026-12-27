// Proof that progress syncs between a phone and a desktop (#540, #713): the AppImage in a container, the APK on an
// emulator, and between them either a real Syncthing on both sides (throwaway nodes on loopback, and Syncthing-Fork on
// the emulator) or, without --syncthing-apk, a carrier: a plain folder on each side, and this script copies over
// whatever changed, whole files at a time, as Syncthing would. Each step starts from new installations and an empty
// folder, so any one of them can run alone. Run it through tools/trainer-sync-proof.sh, which checks what it needs.
// Answers are synthetic: the script presses the app's own buttons, so every record is written by the app.
//
//   node desktop-smoke/trainer-sync.mjs --apk <APK> --appdir <extracted AppImage> --kit <smoke kit> [--release]
//     --bank <folder of the compiled bank that both builds hold> --scratch <dir, deleted> --out <dir, kept>
//     [--syncthing-apk <file>] [--image <name>] [--release-apk <signed APK>] [--release-appdir <extracted release AppImage>]
//     [--previous-appdir <extracted AppImage> --previous-kit <smoke kit>] [STEP...]
//   --release: --apk and --appdir are the release builds

import assert from 'node:assert/strict';
import { execFile, execFileSync, spawn } from 'node:child_process';
import { createHash, randomBytes, randomUUID } from 'node:crypto';
import { chmodSync, cpSync, existsSync, mkdirSync, openSync, readFileSync, readdirSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { request } from 'node:https';
import { createConnection } from 'node:net';
import { loadavg } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual, parseArgs, promisify } from 'node:util';

import * as esbuild from 'esbuild';

import { openApp } from '../e2e-android/app.mjs';
import { openDevice, PACKAGE, sleep } from '../e2e-android/device.mjs';
import { like, text } from '../e2e-android/words.mjs';
import { openBank } from '../e2e-android/year.mjs';
import { freePort } from './driver.mjs';
import { processesWithToken } from './procfs.mjs';
import { appFoldersIn, assertIsolated, createProfile, DEV_IDENTIFIER, isInside, realDataRoot, RELEASE_IDENTIFIER } from './profile.mjs';
import { inPage } from './trainer-controls.mjs';
import { releaseSteps } from './trainer-release.mjs';
import { WebDriverClient } from './webdriver.mjs';

const run = promisify(execFile);
const { values: options, positionals: wanted } = parseArgs({
  allowPositionals: true,
  options: { release: { type: 'boolean' }, ...Object.fromEntries(['apk', 'release-apk', 'appdir', 'kit', 'bank', 'release-appdir', 'previous-appdir', 'previous-kit', 'syncthing-apk', 'scratch', 'out', 'image'].map(name => [name, { type: 'string' }])) },
});
const serial = process.env.ANDROID_SERIAL;
for (const name of ['apk', 'appdir', 'kit', 'bank', 'scratch', 'out']) assert.ok(options[name], `--${name} is needed`);
const scratch = resolve(options.scratch), out = resolve(options.out), image = options.image ?? 'localhost/apcy-matrix-fedora45:1';
for (const dir of [scratch, out]) mkdirSync(dir, { recursive: true });
const tmpWas = process.env.TMPDIR;
process.env.TMPDIR = scratch;

const FORK = 'com.github.catfriend1.syncthingfork';
const ON_PHONE = '/sdcard/Documents/apcy-sync';
const FOLDER = 'apcy';
const tag = `apcy-sync-${randomBytes(4).toString('hex')}`;
const report = { steps: {}, environment: {} };
let current = null;
let stopping = null, cleaning = null;
/** Ends a step after a signal. Cleanup runs only once the step is over, so it never takes the phone from under one. */
const goOn = () => { if (stopping && !cleaning) throw new Error(`stopped by ${stopping}`); };

/** A number or a fact of the running step, printed and kept in the report. */
function note(name, value) {
  console.log(`  ${name}: ${typeof value === 'string' ? value : JSON.stringify(value)}`);
  if (current) current[name] = value;
}

async function until(test, what, within = 30_000, every = 200) {
  const end = Date.now() + within;
  for (;;) {
    goOn();
    const value = await test();
    if (value) return value;
    if (Date.now() > end) throw new Error(`timed out waiting for ${what}`);
    await sleep(every);
  }
}

// ---- The app's own engine, over the logs ----------------------------------------------------------------------------

const app = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const bundled = await esbuild.build({
  stdin: { contents: "export { foldLearner, dueReason } from './src/trainer/model.ts'; export { mergeLines, parseSegment } from './src/trainer/log.ts';", resolveDir: app, loader: 'ts' },
  bundle: true, format: 'esm', write: false,
});
const engine = await import(`data:text/javascript;base64,${Buffer.from(bundled.outputFiles[0].text).toString('base64')}`);

/** A private log as the app holds it: every line, and the records that count. */
function logOf(dev, text) {
  const lines = engine.parseSegment(text).lines;
  const records = engine.mergeLines([lines]);
  return { dev, lines, records, answers: records.filter(({ type }) => type === 'answer') };
}
const idsOf = records => records.map(({ id }) => id).sort();
/** `lines / records / answers by device`, the counts the report gives for each log. */
function counts({ lines, records, answers }) {
  const by = {};
  for (const { dev } of answers) by[dev.slice(0, 4)] = (by[dev.slice(0, 4)] ?? 0) + 1;
  return { lines: lines.length, records: records.length, answers: answers.length, byDevice: by };
}
const skillsOf = (log, index) => [...engine.foldLearner(log.records, index).skills.values()]
  .map(({ skill, n, strength, step, dueAt }) => ({ skill, n, strength, step, dueAt }));

// ---- What both sides are told and asked ------------------------------------------------------------------------------

/** One device. The desktop is driven through its page (trainer-controls.mjs), the phone by touch (e2e-android/app.mjs). */
class Side {
  /** `count` answers through the app's own buttons; every fourth is "I don't know". The last verdict stays on screen. */
  async answer(count, turn = 0) {
    await this.go('Start');
    for (let done = 0; done < count; done += 20) await this.answerSome(Math.min(20, count - done), turn + done);
  }
  async waitSays(words, what, within = 90_000) {
    await this.go('sync');
    return until(async () => { const said = await this.says(); return said && words.test(said) && said; }, `${this.name} to say ${what}`, within, 500);
  }
  /** The question index as the build ships it. The app forgets the registered value once read, so this reads the file again. */
  index() {
    return this.page(async () => {
      const script = document.createElement('script');
      script.src = 'trainer/index.js';
      await new Promise((done, failed) => { script.onload = done; script.onerror = () => failed(new Error('trainer/index.js did not load')); document.head.append(script); });
      script.remove();
      return globalThis.APCY_DATA['trainer/index'];
    });
  }
  /** What the Sync page counts on this device, once that is `held`. */
  async counts(held) {
    await this.go('sync');
    return until(async () => { const text = await this.counted(); return text && Number(text.replace(/\D/g, '')) === held && text; }, `${this.name}'s Sync page to count ${held} answers`, 90_000, 500);
  }
}

// ---- The phone ------------------------------------------------------------------------------------------------------

const quoted = text => `'${text.replaceAll("'", "'\\''")}'`;
// Every adb call, the shared helpers' too, goes through this: without a limit a dead or hung emulator holds the run.
const sdk = process.env.ANDROID_HOME ?? join(process.env.HOME, 'Android/Sdk');
const ADB_LIMIT = 240;
mkdirSync(join(scratch, 'sdk/platform-tools'), { recursive: true });
writeFileSync(join(scratch, 'sdk/platform-tools/adb'), `#!/bin/sh
timeout -k 5 ${ADB_LIMIT} ${quoted(join(sdk, 'platform-tools/adb'))} "$@"
status=$?
[ $status -ne 124 ] || echo "no answer from the emulator within ${ADB_LIMIT} s to: adb $*" >&2
exit $status
`, { mode: 0o755 });
process.env.ANDROID_HOME = join(scratch, 'sdk');

const device = openDevice(join(out, 'shots'), serial);
const { adb, sh } = device;
const AVD = adb(['emu', 'avd', 'name']).split('\n')[0].trim();
assert.match(AVD, /^apcy_/, 'the emulator must be one of the apcy_ ones');
const forwards = new Set();

/** `work`, or a failure that names what did not answer. */
function within(work, ms, what) {
  let timer;
  const late = new Promise((_, fail) => { timer = setTimeout(() => fail(new Error(`no answer within ${ms / 1000} s from ${what}`)), ms); });
  return Promise.race([work, late]).finally(() => clearTimeout(timer));
}

/** Whether the emulator's process is there: it holds its console port from start to end. */
const emulatorAlive = () => new Promise(done => {
  const socket = createConnection(Number(serial.slice('emulator-'.length)), '127.0.0.1');
  socket.once('connect', () => { socket.destroy(); done(true); });
  socket.once('error', () => done(false));
});

const booted = () => { try { return sh('getprop sys.boot_completed').trim() === '1'; } catch { return false; } };

/**
 * `adb reboot`. An emulator whose own process dies on the way is started again on the same disk, with no snapshot
 * loaded or saved and nothing wiped: to the apps that is a power-off and a start. Says which of the two happened.
 */
async function rebootEmulator() {
  adb(['reboot']);
  await until(() => !booted(), 'the reboot to begin', 60_000, 500);
  const end = Date.now() + 300_000;
  let down = 0;
  while (!booted()) {
    down = await emulatorAlive() ? 0 : down + 1;
    if (down >= 3) break;
    if (Date.now() > end) throw new Error('the emulator did not boot within 300 s of adb reboot, though its process is there');
    await sleep(2000);
  }
  if (down < 3) return 'adb reboot';
  const log = openSync(join(out, 'emulator.log'), 'a');
  // It outlives this run, so it must not write into the scratch directory, which the run deletes.
  const { TMPDIR: _scratch, ...outside } = process.env;
  spawn(join(sdk, 'emulator/emulator'), ['-avd', AVD, '-port', serial.slice('emulator-'.length), '-no-audio', '-no-window', '-no-metrics', '-gpu', 'auto', '-no-boot-anim', '-no-snapshot'],
    { detached: true, stdio: ['ignore', log, log], env: { ...outside, ...(tmpWas === undefined ? {} : { TMPDIR: tmpWas }), ANDROID_HOME: sdk } }).unref();
  await until(booted, 'the emulator, started again after it died, to boot (its output is in emulator.log)', 300_000, 2000);
  return 'the emulator process died during adb reboot and was started again on the same disk, without a snapshot: a power-off and start';
}

class Phone extends Side {
  name = 'the phone';
  app = openApp(device, { bank: openBank(resolve(options.bank)), serial });
  own = device.own;
  /** Runs `body` in the phone's web view, which shows the document alone. Only to look, or to call the engine. */
  page(body, ...args) {
    goOn();
    return within(this.app.evaluate(inPage(body, args)), 240_000, 'the Trainer\'s page on the phone');
  }
  install(apk = options.apk) { this.app.forget(); device.install(apk); }
  go(name) { goOn(); return this.app.go({ Start: 'Practice', sync: 'Sync' }[name] ?? name); }
  async launch() {
    this.app.forget();
    device.launch();
    await until(async () => { if (device.front() !== PACKAGE) device.launch(); return !['elsewhere', 'nothing yet'].includes(this.app.place(await this.app.nodes())); }, 'the Trainer on the phone', 60_000, 500);
    // A new learner: the same programs as the desktop has.
    if (this.app.place(await this.app.nodes()) === 'first run') await this.app.firstRun({ programs: ['Reading and Writing', 'Math', 'Calculus BC', 'Cybersecurity'] });
  }
  async relaunch() { await sleep(1000); await this.launch(); }
  async killNow() {
    const pid = device.pid();
    this.own(`kill -9 ${pid}`);
    await until(() => device.pid() !== pid, 'the app to be gone');
  }
  /** A finger on Check, and the kill `delay` ms after it, both from one shell on the phone. */
  async killAfterCheck(delay) {
    const pid = device.pid();
    await this.app.check(`sleep ${(delay / 1000).toFixed(3)}; su 0 kill -9 ${pid}`);
    await until(() => device.pid() !== pid, 'the app to be gone');
  }

  // ---- The question
  async answerSome(count, from) {
    for (let k = from; k < from + count; k += 1) {
      goOn();
      if (k % 4 === 3) await this.app.answer('unknown');
      else { await this.enter(k); await this.checkNow(); }
    }
  }
  async respond(kinds) { for (const kind of kinds) { goOn(); await this.app.answer(kind); } }
  /** Chooses or types an answer and leaves it unchecked. */
  async enter(turn) {
    const seen = await this.app.toQuestion(), wanted = seen.options.length ? seen.options[turn % seen.options.length].id : String(turn % 9 + 1);
    await this.app.enter(wanted, seen);
    return until(() => { const given = this.draft()?.given; return given === wanted && given; }, 'the entry in the draft');
  }
  async checkNow() { await this.app.check(); await this.app.verdict(); }
  resume() { return this.app.toQuestion(); }
  /** Next up as the length, or a set of five minutes. */
  async nextUp(on) {
    // Before its first answer the phone keeps Next up: a choice of minutes then brought the first run back (#713), which
    // e2e-android/phone.mjs checks as `first-run`.
    if (!on && !this.log().answers.length) return true;
    await this.app.length(on ? 'Next up' : 5);
    return on;
  }
  /** Three skills of the grid: a long press selects, further taps add, and the bar's button begins with them. */
  async choose3(picks) {
    await this.go('Skills');
    for (let left = Math.floor(picks[0] * 6); left; left -= 1) { sh('input swipe 540 1700 540 900 300'); await sleep(700); }
    const tiles = (await this.app.nodes()).filter(({ words, said, box }) => said.startsWith(`${words}, `) && box[1] > 350 && box[3] < 1950);
    assert.ok(tiles.length > 3, 'tiles of the grid are in view');
    const chosen = [...new Set(picks.map(pick => Math.floor(pick * tiles.length)))].map(k => tiles[k]);
    const [[x, y]] = chosen.map(({ box: [l, t, r, b] }) => [(l + r) >> 1, (t + b) >> 1]);
    sh(`input swipe ${x} ${y} ${x} ${y} 900`);
    await device.find(text.clear_selection);
    for (const tile of chosen.slice(1)) { device.touch(tile); await sleep(500); }
    // The first tab has the same word.
    device.touch((await this.app.nodes()).filter(({ words }) => words === text.practise).sort((a, b) => a.box[1] - b.box[1])[0]);
    await sleep(1200);
    return { by: 'the grid', skills: chosen.map(({ words }) => words) };
  }
  /** By the chip on Practice, which is gone where a set of everything has begun on the desktop since. */
  async chooseAll() {
    const chip = (await this.go('Start')).find(({ words }) => /^\d+ skills?$/.test(words));
    if (chip) { device.touch(chip); await sleep(600); }
  }

  // ---- What its pages say
  /** The words of the Sync page over its rows, or null away from it. */
  async says() {
    const all = await this.app.words(), end = all.findIndex(words => like('folder', 'choose_folder', 'in_this_folder').test(words));
    return all.includes(text.sync) || all.includes(text.run_folder) ? all.slice(0, end < 0 ? undefined : end).filter(words => words !== text.back).join(' / ') : null;
  }
  async counted() { const all = await this.app.words(), at = all.indexOf(text.on_this_device); return at < 0 ? null : all[at + 1]; }
  async devices() {
    await this.go('sync');
    await this.app.reveal(text.write_again);
    const all = await this.app.words();
    return all.slice(all.indexOf(text.devices) + 1, all.indexOf(text.write_again));
  }
  /** Every skill with its strength, and whether it is due. */
  async skillRows() { return Object.fromEntries(Object.entries(await this.app.skills()).map(([title, said]) => [title, said.replace(`, ${text.starred}`, '')])); }
  async progressWords() { await this.go('Progress'); await sleep(1500); return (await this.app.words()).join(' '); }

  log() {
    const dev = JSON.parse(this.own('cat trainer/device.json')).dev;
    return logOf(dev, this.own('cat trainer/own/*.jsonl trainer/seen/*.jsonl 2>/dev/null || true'));
  }
  draft() { return this.app.draft(); }
  /** Through the system's folder picker. A folder in use has no button: syncing is stopped first. */
  async choose(button = like('choose_folder')) {
    await this.go('sync');
    if (!(await this.app.words()).some(words => button.test(words))) { await this.app.press(text.stop_syncing); await device.tap(text.stop); }
    await this.app.chooseFolder(['Documents', 'apcy-sync'], button);
    return this.useReview();
  }
  async useReview() {
    const all = await until(async () => { const all = await this.app.words(); return (all.includes(text.on_this_device) || all.includes(text.use_folder)) && all; }, 'the folder to be looked at', 60_000, 500);
    if (!all.includes(text.use_folder)) return null;
    await this.app.press(text.use_folder);
    await device.find(text.on_this_device);
    return all.join(' / ');
  }
  shot(name) { return device.shot(name); }
  /** The path and hash of every file of the shared folder, without Syncthing's own marker and versions. */
  files() {
    const text = sh(`cd ${ON_PHONE} 2>/dev/null && find . -path ./.stfolder -prune -o -path ./.stversions -prune -o -type f -exec sha256sum {} + || true`);
    return Object.fromEntries(text.split('\n').filter(Boolean).map(line => [line.slice(66), line.slice(0, 64)]));
  }
  everyName() { return sh(`cd ${ON_PHONE} 2>/dev/null && find . -mindepth 1 || true`).split('\n').filter(Boolean).map(name => name.slice(2)).sort(); }
  text(path) { return adb(['exec-out', `cat ${quoted(`${ON_PHONE}/${path}`)}`]); }
  /** Whole at once: made elsewhere, and moved to its name. */
  write(path, text) { device.putFile(`${ON_PHONE}/${path}`, text); }
}

// ---- Syncthing ------------------------------------------------------------------------------------------------------

const QUIET = {
  globalAnnounceEnabled: false, localAnnounceEnabled: false, relaysEnabled: false, natEnabled: false, urAccepted: -1,
  crashReportingEnabled: false, autoUpgradeIntervalH: 0, stunKeepaliveStartS: 0, announceLANAddresses: false, reconnectionIntervalS: 5,
};

class Syncthing {
  async device(id, name, address) {
    await this.api('PUT', `/rest/config/devices/${id}`, { ...await this.api('GET', '/rest/config/defaults/device'), deviceID: id, name, addresses: [address] });
  }
  /** The shared folder, with this Syncthing's own defaults for everything but its id, path and devices. */
  async share(path, peers, more = {}) {
    const defaults = await this.api('GET', '/rest/config/defaults/folder');
    await this.api('PUT', `/rest/config/folders/${FOLDER}`, { ...defaults, id: FOLDER, label: 'apcy-sync', path, type: 'sendreceive', devices: [this.id, ...peers].map(deviceID => ({ deviceID })), ...more });
  }
  async unshare() { await this.api('DELETE', `/rest/config/folders/${FOLDER}`).catch(() => {}); }
  scan() { return this.api('POST', `/rest/db/scan?folder=${FOLDER}`).catch(() => {}); }
  pause() { return this.api('POST', '/rest/system/pause'); }
  resume() { return this.api('POST', '/rest/system/resume'); }
}

/** A node on this computer, with its own home and loopback ports. */
class Node extends Syncthing {
  constructor(name) {
    super();
    this.name = name;
    this.dir = join(scratch, `node-${name}`);
    this.home = join(this.dir, 'home');
    this.data = join(this.dir, 'apcy-sync');
    mkdirSync(this.data, { recursive: true });
  }
  env = () => ({ PATH: process.env.PATH, HOME: join(this.dir, 'fakehome'), STNOUPGRADE: '1' });
  async init() {
    execFileSync('syncthing', ['generate', `--home=${this.home}`, '--no-port-probing'], { env: this.env(), stdio: 'ignore' });
    this.id = execFileSync('syncthing', ['device-id', `--home=${this.home}`], { env: this.env(), encoding: 'utf8' }).trim();
    [this.gui, this.port] = [await freePort(), await freePort()];
    this.key = randomBytes(16).toString('hex');
    const settings = Object.entries({ listenAddress: `tcp://127.0.0.1:${this.port}`, ...QUIET, startBrowser: false }).map(([k, v]) => `<${k}>${v}</${k}>`).join('');
    writeFileSync(join(this.home, 'config.xml'), `<configuration version="51"><gui enabled="true" tls="false"><address>127.0.0.1:${this.gui}</address><apikey>${this.key}</apikey></gui><options>${settings}</options></configuration>\n`);
    await this.start();
    return this;
  }
  async start() {
    const log = openSync(join(out, `syncthing-${this.name}.log`), 'a');
    this.child = spawn('syncthing', ['serve', `--home=${this.home}`, '--no-browser', '--no-restart', '--no-upgrade'], { env: this.env(), stdio: ['ignore', log, log] });
    await until(() => this.api('GET', '/rest/system/ping').catch(() => false), `Syncthing ${this.name}`);
  }
  async kill(signal = 'SIGTERM') {
    if (!this.child || this.child.exitCode !== null || this.child.signalCode) return;
    const gone = new Promise(done => this.child.once('exit', done));
    this.child.kill(signal);
    await gone;
  }
  async api(method, path, body) {
    const reply = await fetch(`http://127.0.0.1:${this.gui}${path}`, { method, headers: { 'X-API-Key': this.key }, body: body && JSON.stringify(body) });
    const text = await reply.text();
    if (!reply.ok) throw new Error(`Syncthing ${this.name} ${method} ${path}: ${reply.status} ${text}`);
    return text.startsWith('{') || text.startsWith('[') ? JSON.parse(text) : true;
  }
  files(dir = '') {
    const found = {};
    if (!existsSync(join(this.data, dir))) return found;
    for (const entry of readdirSync(join(this.data, dir), { withFileTypes: true })) {
      const path = dir ? `${dir}/${entry.name}` : entry.name;
      if (entry.name === '.stfolder' || entry.name === '.stversions') continue;
      if (entry.isDirectory()) Object.assign(found, this.files(path));
      else {
        try {
          found[`./${path}`] = createHash('sha256').update(readFileSync(join(this.data, path))).digest('hex');
        } catch (error) {
          // A receiving Syncthing moves the old version away before the new file takes its name.
          if (error.code !== 'ENOENT') throw error;
          found[`./${path}`] = 'being replaced';
        }
      }
    }
    return found;
  }
  everyName() { return existsSync(this.data) ? readdirSync(this.data, { recursive: true }).map(String).sort() : []; }
  text(path) { return readFileSync(join(this.data, path), 'utf8'); }
  /** Whole at once: made elsewhere, and moved to its name. */
  write(path, text) {
    mkdirSync(dirname(join(this.data, path)), { recursive: true });
    writeFileSync(join(this.dir, 'arriving'), text);
    renameSync(join(this.dir, 'arriving'), join(this.data, path));
  }
}

/** Syncthing-Fork on the emulator, set up through its own screens and then through its REST API. */
class Fork extends Syncthing {
  name = 'the phone';
  async install() {
    try { adb(['uninstall', FORK]); } catch { /* not installed */ }
    adb(['install', resolve(options['syncthing-apk'])]);
    sh(`appops set ${FORK} MANAGE_EXTERNAL_STORAGE allow; pm grant ${FORK} android.permission.ACCESS_LOCAL_NETWORK; pm grant ${FORK} android.permission.POST_NOTIFICATIONS; cmd deviceidle whitelist +${FORK}`);
    this.open();
    for (const [words, picture] of [['Continue', 'fork-1-welcome'], ['Continue', 'fork-2-location'], ['Finish', 'fork-3-keys']]) {
      await device.find(words, { within: 60_000 });
      await device.shot(picture);
      await device.tap(words);
      await sleep(1500);
    }
    await device.find('FOLDERS', { within: 60_000 });
    // Its API key is in its private files, which only root reads on this emulator.
    const config = sh(`su 0 cat /data/data/${FORK}/files/config.xml`);
    this.key = /<apikey>([^<]+)</.exec(config)[1];
    this.gui = await freePort();
    await this.connect();
    this.id = (await this.api('GET', '/rest/system/status')).myID;
    await this.api('PATCH', '/rest/config/options', { ...QUIET, listenAddresses: ['tcp://127.0.0.1:23999'] });
    note('Syncthing on the phone', (await this.api('GET', '/rest/system/version')).version);
  }
  open() { sh(`am start -W -a android.intent.action.MAIN -c android.intent.category.LAUNCHER -p ${FORK}`); }
  stop() { sh(`am force-stop ${FORK}`); }
  async connect(within = 90_000) {
    adb(['forward', `tcp:${this.gui}`, 'tcp:8384']);
    forwards.add(this.gui);
    await until(() => this.api('GET', '/rest/system/ping').catch(() => false), 'Syncthing-Fork to answer', within, 1000);
  }
  api(method, path, body) {
    return new Promise((done, fail) => {
      const call = request({ host: '127.0.0.1', port: this.gui, path, method, rejectUnauthorized: false, headers: { 'X-API-Key': this.key }, timeout: 20_000 }, reply => {
        let text = '';
        reply.on('data', part => { text += part; });
        reply.on('end', () => reply.statusCode >= 300 ? fail(new Error(`Syncthing-Fork ${method} ${path}: ${reply.statusCode} ${text}`))
          : done(text.startsWith('{') || text.startsWith('[') ? JSON.parse(text) : true));
      });
      call.on('timeout', () => call.destroy(new Error('timeout')));
      call.on('error', fail);
      call.end(body && JSON.stringify(body));
    });
  }
}

// ---- The desktop ----------------------------------------------------------------------------------------------------

const containers = new Set();
const zone = sh('getprop persist.sys.timezone').trim();

/** Puts the page's clock `ms` from the computer's. The computer's own stays as it is, and so does the app's code. */
const SHIFT_CLOCK = `(ms => {
  if (window.__shifted) { window.__shifted.ms = ms; return true; }
  const Real = Date, now = Real.now.bind(Real), at = window.__shifted = { ms };
  window.Date = class extends Real {
    constructor(...args) { if (args.length) super(...args); else super(now() + at.ms); }
    static now() { return now() + at.ms; }
  };
  return true;
})`;

/**
 * An AppImage in its own container, profile, X server and session bus; `node` is its Syncthing. `isolated`: the container
 * has no network but its own loopback, and WebDriver is spoken to from inside it. `shift`: how far the page's clock is
 * from the computer's, or null. `release`: the release build, in a throwaway home under its own identifier.
 */
class Desktop extends Side {
  constructor(node, from = null, { appdir = options.appdir, kit = options.kit, isolated = false, shift = null, release = !!options.release } = {}) {
    super();
    Object.assign(this, { node, appdir: resolve(appdir), kit: resolve(kit), isolated, shift, release });
    this.name = `desktop ${node.name}`;
    this.profile = createProfile({ identifier: release ? RELEASE_IDENTIFIER : DEV_IDENTIFIER, token: randomUUID(), base: scratch, requireDev: !release });
    // The container sees this profile and no other; the release identifier is at home only there.
    if (release) assert.ok(isInside(scratch, this.profile.root) && isInside(this.profile.root, this.profile.data), 'a throwaway profile');
    else assertIsolated(this.profile);
    // A copy of a profile sits where the original sat, inside its own container.
    this.seen = from ? from.seen : this.profile.root;
    this.env = from ? { ...from.env, APCY_SMOKE_TOKEN: this.profile.token } : this.profile.env;
    this.dataFolder = join(this.profile.root, this.profile.dataFolder.slice(this.profile.root.length));
    const sockets = from && join(from.profile.root, 'runtime/');
    if (from) cpSync(from.profile.root, this.profile.root, { recursive: true, verbatimSymlinks: true, filter: path => !path.startsWith(sockets) });
  }
  async start() {
    this.port = await freePort();
    this.display = `:${150 + Math.floor(Math.random() * 800)}`;
    this.container = `${tag}-${this.node.name}-${randomBytes(3).toString('hex')}`;
    const env = Object.entries({ ...this.env, TAURI_WEBVIEW_AUTOMATION: 'true', TZ: zone })
      .filter(([name]) => /^(HOME|XDG_|GDK_|NO_AT|LIBGL|APCY_|TAURI_|TZ$)/.test(name)).flatMap(([name, value]) => ['-e', `${name}=${value}`]);
    // Its own user, so that the folder's permissions count; `-nolisten local` keeps the X server's socket inside.
    const script = `Xvfb ${this.display} -screen 0 1440x900x24 -nolisten tcp -nolisten local >/dev/null 2>&1 &
      for i in $(seq 200); do [ -S /tmp/.X11-unix/X${this.display.slice(1)} ] && break; sleep 0.1; done
      export DISPLAY=${this.display}; exec dbus-run-session -- /kit/webdriver --port=${this.port} --host=127.0.0.1`;
    await run('podman', ['run', '-d', '--rm', '--pull=never', '--name', this.container, ...(this.isolated ? ['--network=none', '--cap-add=SYS_PTRACE'] : ['--network=host']), '--userns=keep-id',
      // The app takes the host's name as the device's, and this computer's own is not for a report.
      '--hostname', 'computer',
      '--security-opt', 'label=disable', '-v', `${this.profile.root}:${this.seen}`, '-v', `${this.node.dir}:/sync-root`,
      '-v', `${this.appdir}:/app:ro`, '-v', `${this.kit}:/kit:ro`, ...env, image, 'bash', '-c', script]);
    containers.add(this.container);
    this.client = new WebDriverClient(`http://127.0.0.1:${this.port}`, this.isolated ? { fetch: this.fetchInside } : {});
    await this.client.waitReady(30_000);
    await this.client.newSession({ 'webkitgtk:browserOptions': { binary: '/app/AppRun', args: [] } }, { timeoutMs: 120_000 });
    await this.client.setTimeouts({ script: 180_000, pageLoad: 60_000, implicit: 0 });
    await this.ready();
    if (this.shift === null) return;
    // The Trainer keeps the clock it finds when it opens, so it must not be open yet.
    if (await this.client.execute('return !!document.querySelector(".TrainerPage")')) {
      await this.page(async () => { await press(NAMES.home); await wait(500); });
      await this.client.refresh();
      await this.ready();
    }
    await this.moveDay();
  }
  ready() {
    return until(() => this.client.execute('return document.readyState === "complete" && !!document.querySelector("h1")'), 'the app', 60_000);
  }
  moveDay() {
    return this.client.execute(`return ${SHIFT_CLOCK}(arguments[0])`, [this.shift]);
  }
  /** `fetch` for a driver that only the container's own loopback reaches. */
  fetchInside = (url, { method, headers, body, signal }) => new Promise((done, failed) => {
    const child = execFile('podman', ['exec', '-i', this.container, 'curl', '-sS', '--noproxy', '*', '-X', method, '-w', '\n%{http_code}',
      ...Object.entries(headers ?? {}).flatMap(([name, value]) => ['-H', `${name}: ${value}`]), ...(body === undefined ? [] : ['--data-binary', '@-']), url],
    { maxBuffer: 1 << 28, signal }, (error, stdout) => {
      if (error) return failed(error);
      const cut = stdout.lastIndexOf('\n');
      done({ status: Number(stdout.slice(cut + 1)), text: async () => stdout.slice(0, cut) });
    });
    child.stdin.end(body ?? '');
  });
  async stop() {
    if (!this.container) return;
    await this.client?.deleteSession().catch(() => {});
    await run('podman', ['rm', '-f', '-t', '3', this.container]).catch(() => {});
    containers.delete(this.container);
    this.container = null;
  }
  /** The app and its web processes, which carry this profile's token. */
  pids() {
    return processesWithToken(this.profile.token).filter(({ cmdline }) => /practice-exam|WebKit(Web|Network)Process/.test(cmdline.join(' '))).map(({ pid }) => pid);
  }
  /** SIGKILL to them. */
  kill(pids = this.pids()) {
    assert.ok(pids.length, 'the app is running');
    for (const pid of pids) try { process.kill(pid, 'SIGKILL'); } catch { /* gone already */ }
  }
  async killNow() { this.kill(); }
  async killAfterCheck(delay) {
    const pids = this.pids();
    await this.page(async () => { const check = await until(() => find(/^Check$/), 'Check'); setTimeout(() => check.click(), 50); });
    await sleep(50 + delay);
    this.kill(pids);
  }
  async relaunch() { await this.stop(); await this.start(); }
  async page(body, ...args) {
    goOn();
    const result = await this.client.executeAsync(`const done = arguments[arguments.length - 1];
      ${inPage(body, args)}.then(value => done({ value }), error => done({ failed: String(error.message ?? error) + ' ' + error.stack }));`, [], { timeoutMs: 200_000 });
    if (result.failed) throw new Error(result.failed);
    return result.value;
  }
  log() {
    const dir = join(this.dataFolder, 'trainer');
    const text = ['own', 'seen'].filter(name => existsSync(join(dir, name)))
      .flatMap(name => readdirSync(join(dir, name)).filter(file => file.endsWith('.jsonl')).map(file => readFileSync(join(dir, name, file), 'utf8'))).join('');
    return logOf(JSON.parse(readFileSync(join(dir, 'device.json'), 'utf8')).dev, text);
  }
  draft() { return JSON.parse(readFileSync(join(this.dataFolder, 'trainer/draft.json'), 'utf8')); }
  async xdotool(...args) {
    return (await run('podman', ['exec', '-e', `DISPLAY=${this.display}`, this.container, 'xdotool', ...args], { timeout: 30_000 })).stdout;
  }
  /** Through the GTK folder chooser, with real key events. */
  async choose(button = like('choose_folder')) {
    await this.go('sync');
    await this.pressChoose(button);
    const window = (await this.xdotool('search', '--sync', '--onlyvisible', '--name', '^Choose the sync folder$')).split('\n')[0];
    // Delete drops what the location bar would complete the path with, here the marker folder inside it.
    for (const args of [['windowfocus', '--sync', window], ['key', 'ctrl+l'], ['type', '--delay', '20', '/sync-root/apcy-sync/'], ['key', 'Delete'], ['key', 'Return']]) {
      await sleep(500);
      await this.xdotool(...args);
    }
    const review = await this.useReview();
    assert.equal((await this.page(() => window.__TAURI_INTERNALS__.invoke('trainer_folder_status'))).label, '/sync-root/apcy-sync', 'the folder itself is chosen');
    return review;
  }
  /** The button that opens the chooser. A folder in use has none: syncing is stopped first. */
  pressChoose(button) {
    return this.page(async words => {
      await wait(500);
      if (!find(new RegExp(words))) await press(/^Stop syncing$/);
      await press(new RegExp(words));
    }, button.source);
  }
  async useReview() {
    await until(() => this.page(() => !!document.querySelector('.TrainerSync__facts') || heading() === 'Use this folder?'), 'the folder to be looked at', 60_000);
    return this.page(async () => {
      if (heading() !== 'Use this folder?') return null;
      const shown = document.querySelector('.TrainerPage__body').innerText;
      await press(/^Use this folder$/);
      await until(() => document.querySelector('.TrainerSync__facts'), 'the folder to be used');
      return shown;
    });
  }
  go(name) {
    return this.page(async name => {
      find(NAMES.openTrainer)?.click();
      await wait(200);
      // A set has no tabs and is left first. A question of Next up has them, and no Leave.
      find(NAMES.leave)?.click();
      await wait(200);
      if (name === 'sync') {
        if (heading() === 'Sync' || heading() === 'Use this folder?') return;
        await press(/^Settings$/);
        await press(/^Sync/, '.SettingsRow button');
        await until(() => heading() === 'Sync' || heading() === 'Use this folder?', 'the Sync page');
      } else await press(new RegExp(`^${name}$`));
      await wait(200);
    }, name);
  }

  // ---- The question
  answerSome(count, from) {
    return this.page(async (some, from) => {
      for (let k = from; k < from + some; k += 1) {
        if (k % 4 === 3) { await atQuestion(); await press(NAMES.dontKnow); }
        else { await enter(k); await press(NAMES.check); }
        await until(explained, 'the verdict');
      }
    }, count, from);
  }
  /** Answers of these kinds. `fresh`: with a new set where one could be gone on with. */
  respond(kinds, fresh = false) { return this.page(async (kinds, fresh) => { for (const [k, kind] of kinds.entries()) await respond(kind, fresh && k === 0); }, kinds, fresh); }
  enter(turn) { return this.page(async turn => enter(turn), turn); }
  checkNow() { return this.page(async () => { await press(NAMES.check); await until(explained, 'the verdict'); }); }
  resume() { return this.page(async () => { await press(NAMES.resume); await until(() => asking() || explained(), 'the set to go on'); }); }
  /** Moves the Next up switch. */
  async nextUp(on) {
    await this.go('Start');
    return this.page(async on => {
      await wait(300);
      const found = await until(nextUpSwitch, 'the Next up switch');
      if (found.checked !== on) { found.click(); await wait(800); }
      return nextUpSwitch()?.checked ?? on;
    }, on);
  }
  async program(name, on) {
    await this.go('Settings');
    return this.page(async (name, on) => {
      const found = await until(() => find(new RegExp(`^${name}$`), 'input[role="switch"]'), name);
      if (found.checked !== on) { found.click(); await wait(800); }
    }, name, on);
  }
  /** Three skills of the page that chooses, and a set of them. */
  async choose3(picks) {
    await this.go('Skills');
    return this.page(async picks => {
      await press(NAMES.choose);
      await press(NAMES.allSkills);
      await wait(300);
      const tiles = [...document.querySelectorAll('input[type="checkbox"]')].filter(box => /, (Shaky|Building|Solid|New)/.test(label(box)));
      const chosen = [...new Set(picks.map(pick => Math.floor(pick * tiles.length)))].map(k => tiles[k]);
      for (const box of chosen) { box.click(); await wait(100); }
      await press(NAMES.practiseChosen);
      await wait(800);
      return { by: 'the grid', skills: chosen.map(box => label(box).split(', ').slice(0, -1).join(', ')) };
    }, picks);
  }
  async chooseAll() {
    await this.go('Skills');
    return this.page(async () => { await press(NAMES.choose); await press(NAMES.allSkills); await wait(300); await press(/^Back$/); });
  }

  // ---- What its pages say
  /** What the Sync page says, or null away from it. */
  says() {
    return this.page(() => heading() !== 'Sync' && heading() !== 'Use this folder?' ? null
      : [heading(), document.querySelector('.TrainerPage__notice')?.innerText, ...[...document.querySelectorAll('.TrainerSync__state p, .TrainerSync__quiet')].map(p => p.textContent)].filter(Boolean).join(' / '));
  }
  counted() {
    return this.page(() => [...document.querySelectorAll('.TrainerSync__facts li')].find(row => row.firstElementChild.textContent === 'On this device')?.lastElementChild.textContent ?? null);
  }
  async devices() {
    await this.go('sync');
    return this.page(() => [...document.querySelectorAll('#trainer-sync-devices ~ ul li')].map(li => li.innerText.replace(/\s+/g, ' ')));
  }
  /** Every skill with its strength, and whether it is due, in the words of the phone's grid. */
  async skillRows() {
    await this.go('Skills');
    return this.page(async () => {
      await wait(1000);
      return Object.fromEntries([...document.querySelectorAll('.SkillRow')].map(row => {
        const words = name => row.querySelector(`.SkillRow__${name}`)?.textContent;
        return [words('title'), [words('band'), words('due') === 'Due' ? 'Due' : null].filter(Boolean).join(', ')];
      }).sort(([a], [b]) => a < b ? -1 : 1));
    });
  }
  async progressWords() {
    await this.go('Progress');
    return this.page(async () => {
      // Parts of it wait for questions to load.
      let text = '';
      for (let again = 0, same = 0; again < 120 && same < 2; again += 1) {
        await wait(700);
        const now = document.querySelector('.TrainerPage__body').innerText.replace(/\s+/g, ' ').trim();
        same = now && now === text && !now.includes('Looking…') ? same + 1 : 0;
        text = now;
      }
      return text;
    });
  }
  async shot(name) { writeFileSync(join(out, 'shots', `${name}.png`), await this.client.screenshot()); }
}

// ---- What carries files between the two -----------------------------------------------------------------------------

/** Syncthing on both sides. `part` and `join` end and begin the connection: by a pause, or by stopping one side's. */
class BySyncthing {
  name = 'Syncthing';
  async init() {
    await nodeA.init();
    await fork.install();
  }
  async fresh() {
    // A step that failed may have left Syncthing on the phone stopped.
    fork.open();
    await fork.connect();
    await nodeA.unshare();
    await fork.unshare();
    newFolders();
    await nodeA.device(fork.id, 'phone', 'dynamic');
    await fork.device(nodeA.id, 'desktop', `tcp://10.0.2.2:${nodeA.port}`);
    await this.share();
    await nodeA.resume();
    await connected();
  }
  async share() {
    await nodeA.share(nodeA.data, [fork.id], { versioning: { type: 'simple', params: { keep: '5' } } });
    await fork.share('/storage/emulated/0/Documents/apcy-sync', [nodeA.id]);
  }
  /** After the folder was deleted. Syncthing does not make it again by itself: it is added anew, as on its screens. */
  async again() {
    const errors = async one => (await one.api('GET', `/rest/db/status?folder=${FOLDER}`)).error || null;
    await nodeA.scan();
    await fork.scan();
    await sleep(3000);
    note('Syncthing says', { desktop: await errors(nodeA), phone: await errors(fork) });
    await nodeA.unshare();
    await fork.unshare();
    newFolders();
    await this.share();
    await connected();
  }
  async part(where) {
    if (where === 'phone') return fork.stop();
    if (where === 'desktop') return nodeA.kill();
    await nodeA.pause();
    await until(async () => !(await nodeA.api('GET', '/rest/system/connections')).connections[fork.id]?.connected, 'the two Syncthing to part');
  }
  async join(where) {
    if (where === 'phone') { fork.open(); await fork.connect(); return phone.launch(); }
    if (where === 'desktop') return nodeA.start();
    await nodeA.resume();
    await connected();
  }
  scan() { return nodeA.scan(); }
  async state() {
    const state = async one => ({ folder: await one.api('GET', `/rest/db/status?folder=${FOLDER}`).then(({ state, error, globalFiles, localFiles, needFiles }) => ({ state, error, globalFiles, localFiles, needFiles }), String), peers: await one.api('GET', '/rest/system/connections').then(({ connections }) => Object.values(connections).map(peer => peer.connected), String) });
    return { desktop: await state(nodeA), phone: await state(fork) };
  }
  end() { return nodeA?.kill(); }
}

/** A plain folder on each side, and this script between them. A file goes over whole when it changed on one side since the last time. */
class ByHand {
  name = 'a carrier between two plain folders';
  /** What both sides held when a path was last looked at. */
  held = new Map();
  apart = true;
  carried = { toPhone: 0, toDesktop: 0 };
  trouble = null;
  async init() { this.work = this.carry(); }
  async fresh() {
    await this.part();
    this.held.clear();
    newFolders();
    this.apart = false;
  }
  async again() { newFolders(); this.held.clear(); }
  /** Waits for what is under way. */
  async part() { this.apart = true; await until(() => !this.busy, 'the carrier to rest', 60_000, 50); }
  async join() { this.apart = false; }
  async scan() {}
  state() { return { carried: this.carried, apart: this.apart, trouble: this.trouble && String(this.trouble) }; }
  async carry() {
    while (!this.over) {
      await sleep(2000);
      if (this.apart) continue;
      this.busy = true;
      try { await this.once(); } catch (error) { this.trouble = error; } finally { this.busy = false; }
    }
  }
  async once() {
    // Without its folder on one side nothing is carried, as Syncthing stops there too.
    if (!existsSync(nodeA.data) || !sh(`ls -d ${ON_PHONE} 2>/dev/null || true`).trim()) return;
    const here = nodeA.files(), there = phone.files();
    for (const path of new Set([...Object.keys(here), ...Object.keys(there)])) {
      if (here[path] === there[path]) { this.held.set(path, here[path]); continue; }
      const was = this.held.get(path), [from, to, way] = there[path] === was ? [nodeA, phone, 'toPhone'] : here[path] === was ? [phone, nodeA, 'toDesktop'] : [];
      // Each device writes files of its own alone, so this is a fault of the app or of a step.
      if (!from) throw new Error(`${path} changed on both sides`);
      const text = from.text(path.slice(2));
      to.write(path.slice(2), text);
      this.held.set(path, createHash('sha256').update(text).digest('hex'));
      this.carried[way] += 1;
      // Its writes to the phone hold everything else up.
      await sleep(0);
    }
  }
  async end() { this.over = true; await this.work; }
}

// ---- A pair of new installations ------------------------------------------------------------------------------------

const phone = new Phone(), fork = new Fork(), nodeA = new Node('a');
const link = options['syncthing-apk'] ? new BySyncthing() : new ByHand();
let desktop;
const extras = [];
function newFolders() {
  rmSync(nodeA.data, { recursive: true, force: true });
  mkdirSync(nodeA.data, { recursive: true });
  sh(`rm -rf ${ON_PHONE}; mkdir -p ${ON_PHONE}`);
}

/** New installations on both sides, an empty folder shared by the two, and the folder chosen in both apps. */
async function fresh({ choose = true, desktop: setup = {} } = {}) {
  for (const one of [desktop, ...extras.splice(0)]) {
    await one?.stop();
    if (one?.node !== nodeA) await one?.node.kill();
    one?.profile.cleanup();
  }
  sh(`am force-stop ${PACKAGE}`);
  phone.install();
  await link.fresh();
  desktop = new Desktop(nodeA, null, setup);
  await desktop.start();
  await phone.launch();
  if (!choose) return;
  await phone.choose();
  await desktop.choose();
  // The steps drive timed sets; two-days and two-weeks move Next up themselves.
  for (const side of [phone, desktop]) await side.nextUp(false);
}

const connected = () => until(async () => (await nodeA.api('GET', '/rest/system/connections')).connections[fork.id]?.connected, 'the two Syncthing to connect', 90_000, 500);
const disconnect = () => link.part(), reconnect = () => link.join();

/** Until both private logs hold the same records and both folders the same files. A pass of each app runs each minute. */
async function converge(sides = [desktop, phone], within = 240_000) {
  const start = Date.now();
  const folders = sides.map(side => side.node ?? phone);
  let logs, files;
  await until(async () => {
    logs = sides.map(side => side.log());
    files = folders.map(folder => folder.files());
    return logs.every(log => isDeepStrictEqual(idsOf(log.records), idsOf(logs[0].records)))
      && files.every(one => isDeepStrictEqual(one, files[0]) && !Object.keys(one).some(name => name.includes('.syncthing.')));
  }, 'the logs and folders to agree', within, 2000).catch(async error => {
    const what = { logs: logs.map(counts), files: files.map(one => Object.fromEntries(Object.entries(one).map(([name, hash]) => [name, hash.slice(0, 8)]))), link: await link.state() };
    throw new Error(`${error.message}: ${JSON.stringify(what)}`);
  });
  return (Date.now() - start) / 1000;
}

/** Counts, strengths and due dates of the two logs by the app's own engine, and every record byte for byte. */
async function compare(sides = [desktop, phone]) {
  const indexes = [], logs = [];
  for (const side of sides) { await side.go('Start'); indexes.push(await side.index()); logs.push(side.log()); }
  for (const [k, side] of sides.entries()) note(`log of ${side.name}`, counts(logs[k]));
  const skills = skillsOf(logs[0], indexes[0]);
  for (let k = 1; k < sides.length; k += 1) {
    assert.equal(indexes[k].content_version, indexes[0].content_version, 'the same questions on both sides');
    assert.deepEqual(logs[k].records.map(({ raw }) => raw), logs[0].records.map(({ raw }) => raw), `${sides[k].name} holds the same records`);
    assert.deepEqual(skillsOf(logs[k], indexes[k]), skills, `strengths and due dates on ${sides[k].name}`);
  }
  for (const [k, { lines, records }] of logs.entries()) assert.equal(lines.length, records.length, `${sides[k].name} stores no record twice`);
  note('skills with answers, strength and due date equal', skills.filter(({ n }) => n).length);
  return logs;
}

/** The answers of `ids` are each in every log once, and no file of the folder holds a line twice. */
function noneLostOrDoubled(ids, sides = [desktop, phone]) {
  for (const side of sides) {
    // The stored lines: `records` and `answers` are merged by id, so they could not show one twice.
    const { lines, records } = side.log();
    const held = lines.filter(({ type }) => type === 'answer').map(({ id }) => id);
    assert.equal(new Set(held).size, held.length, `${side.name} holds no answer twice`);
    assert.equal(lines.length, records.length, `${side.name} stores no record twice`);
    assert.deepEqual(ids.filter(id => !held.includes(id)), [], `${side.name} holds every answer`);
    const folder = side.node ?? phone;
    for (const name of Object.keys(folder.files())) {
      const lines = folder.text(name).split('\n').filter(Boolean);
      assert.equal(new Set(lines).size, lines.length, `${name} has no line twice`);
    }
  }
}
/** The ids of the answers a side made itself, whatever it has imported meanwhile. */
const ownAnswers = side => {
  const { dev, answers } = side.log();
  return answers.filter(answer => answer.dev === dev).map(({ id }) => id);
};
const conflictCopies = folder => folder.everyName().filter(name => name.includes('.sync-conflict-') && !name.startsWith('.stversions'));

/** Kills the app with a chosen entry, `delay` ms after Check, or once the verdict shows. Returns whether it was saved. */
async function killAround(side, delay, turn) {
  const entry = await side.enter(turn);
  const before = ownAnswers(side);
  if (delay === 'verdict') {
    await side.checkNow();
    await side.killNow();
  } else await side.killAfterCheck(delay);
  const after = ownAnswers(side);
  assert.ok(after.length === before.length + 1 || (delay !== 'verdict' && after.length === before.length), `${side.name}, ${delay}: ${before.length} answers before, ${after.length} after`);
  assert.deepEqual(after.slice(0, before.length), before, `${side.name}, ${delay}: the earlier answers are kept`);
  const saved = after.length > before.length;
  if (!saved) assert.equal(side.draft().given, entry, 'the entry of the unchecked question is kept');
  await side.relaunch();
  await side.go('Start');
  await side.resume();
  assert.deepEqual(ownAnswers(side), after, `${side.name}, ${delay}: the same answers after the next start`);
  return saved;
}

/** A month of another device: its `device` record and `count` answers with new ids, copied from `side`'s own. */
function thirdDevice(side, name, count) {
  const dev = randomBytes(8).toString('hex'), now = Date.now();
  const own = side.log().answers.filter(answer => answer.dev === side.log().dev).map(({ raw }) => JSON.parse(raw));
  const ids = [];
  const line = (record, seq) => {
    const id = randomBytes(16).toString('hex');
    if (record.type !== 'device') ids.push(id);
    return `${JSON.stringify({ ...record, v: 1, id, dev, seq, t: now - 600_000 + seq })}\n`;
  };
  const text = line({ type: 'device', name, platform: 'linux', app: '0.1.0', tz: zone }, 1) + Array.from({ length: count }, (_, k) => line(own[k % own.length], k + 2)).join('');
  return { dev, text, ids };
}

/** Waits until a file of Syncthing's temporary name is there, which is while a file is being received. */
const temporary = folder => until(() => folder.everyName().find(name => /(^|\/)\.syncthing\.[^/]*\.jsonl\.tmp$/.test(name)), 'a file under transfer', 120_000, 100);

// ---- The steps ------------------------------------------------------------------------------------------------------

const steps = {
  /** 200 answers made offline on each side arrive on the other, with equal counts, strengths and due dates. */
  async offline() {
    await fresh();
    await converge();
    await disconnect();
    const start = Date.now();
    await Promise.all([desktop.answer(200), phone.answer(200, 1)]);
    note('seconds to answer 200 on each side', (Date.now() - start) / 1000);
    const [mineD, mineP] = [ownAnswers(desktop), ownAnswers(phone)];
    assert.equal(mineD.length, 200);
    assert.equal(mineP.length, 200);
    for (const side of [desktop, phone]) assert.equal(side.log().answers.length, 200, `${side.name} has only its own answers while offline`);
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) { note(`offline, ${name} log`, counts(side.log())); await side.go('sync'); }
    note('offline, desktop says', await desktop.says());
    note('offline, phone says', await phone.says());
    await phone.shot('offline-phone-sync');
    const said = { desktop: new Set(), phone: new Set() };
    const names = new Set();
    const at = {};
    const since = Date.now();
    await reconnect();
    await until(async () => {
      for (const [name, side] of [['desktop', desktop], ['phone', phone]]) {
        said[name].add((await side.says())?.replace(/\d{1,2}:\d{2}( [AP]M)?/g, 'H:MM'));
        for (const file of (side.node ?? phone).everyName()) if (/\.syncthing\.|sync-conflict|stversions/.test(file)) names.add(`${name}: ${file.replace(/[0-9a-f]{16}/g, '<dev>')}`);
      }
      const logs = [desktop.log(), phone.log()];
      if (!at.phone && logs[1].answers.length === 400) at.phone = (Date.now() - since) / 1000;
      if (!at.desktop && logs[0].answers.length === 400) at.desktop = (Date.now() - since) / 1000;
      return at.phone && at.desktop;
    }, 'both sides to hold 400 answers', 300_000, 500);
    note('seconds from reconnecting until the app had the other side\'s 200', at);
    await converge();
    noneLostOrDoubled([...mineD, ...mineP]);
    note('desktop said meanwhile', [...said.desktop]);
    note('phone said meanwhile', [...said.phone]);
    note('temporary, conflict and version names seen', [...names]);
    await phone.shot('offline-phone-after');
    await desktop.shot('offline-desktop-after');
    await compare();
    // The Skills rows show a band and "Due", which could match without any merge: the count of the Sync page cannot.
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) {
      const held = side.log().lines.filter(({ type }) => type === 'answer').length;
      assert.equal(held, 400);
      note(`${name}'s Sync page, On this device`, await side.counts(held));
    }
    const rows = {};
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) rows[name] = await side.skillRows();
    await phone.shot('offline-phone-skills');
    await desktop.shot('offline-desktop-skills');
    assert.ok(Object.keys(rows.desktop).length, 'the Skills pages list skills');
    assert.deepEqual(rows.phone, rows.desktop, 'the Skills pages show the same');
    note('skills equal on both screens', Object.keys(rows.phone).length);
  },

  /** Both sides answering at the same time, connected: no lost or doubled answer. */
  async concurrent() {
    await fresh();
    await converge();
    const start = Date.now();
    await Promise.all([desktop.answer(100), phone.answer(100, 2)]);
    note('seconds of answering at the same time', (Date.now() - start) / 1000);
    const ids = [...ownAnswers(desktop), ...ownAnswers(phone)];
    assert.equal(ids.length, 200);
    note('seconds to agree after the last answer', await converge());
    noneLostOrDoubled(ids);
    note('conflict copies', [...conflictCopies(nodeA), ...conflictCopies(phone)]);
    note('versions kept by Syncthing', { desktop: nodeA.everyName().filter(name => name.startsWith('.stversions/') && name.endsWith('.jsonl')).length, phone: phone.everyName().filter(name => name.startsWith('.stversions/') && name.endsWith('.jsonl')).length });
    await compare();
  },

  /** A killed app loses at most the question not yet checked. */
  async 'kill-apps'() {
    await fresh();
    await converge();
    for (const side of [phone, desktop]) {
      await side.answer(3);
      const outcome = {};
      for (const [turn, delay] of [0, 10, 25, 50, 100, 200, 'verdict', 'verdict'].entries()) outcome[`${turn}: ${delay}`] = await killAround(side, delay, turn) ? 'saved' : 'not saved, entry kept';
      note(`${side.name}, killed at least this many ms after Check`, outcome);
      // The set goes on after all of it.
      await side.answer(1);
    }
    const ids = [...ownAnswers(desktop), ...ownAnswers(phone)];
    await converge();
    noneLostOrDoubled(ids);
    await compare();
  },

  /** Syncthing killed during a transfer, in each direction. */
  async 'kill-syncthing'() {
    await fresh();
    await converge();
    // An answer file of this app is one Syncthing block and arrives at once. So a third device's long month, made from
    // the sender's own records, goes with them: it is large enough to be half way when Syncthing dies.
    // Syncthing lets half a MiB through before a limit holds.
    const limit = kib => nodeA.api('PATCH', '/rest/config/options', { maxSendKbps: kib, maxRecvKbps: kib, limitBandwidthInLan: true });
    const month = new Date().toISOString().slice(0, 7);
    const made = [];
    try {
      for (const [from, to] of [[phone, desktop], [desktop, phone]]) {
        const sender = from.node ?? phone, receiving = to.node ?? phone;
        const killed = to === desktop ? 'the desktop Syncthing' : 'Syncthing-Fork';
        await disconnect();
        await from.answer(20);
        const long = thirdDevice(from, 'Old laptop', 4000);
        made.push(...long.ids);
        sender.write(`v1/${long.dev}/${month}.jsonl`, long.text);
        await sleep(8000);
        await (to === desktop ? fork : nodeA).scan();
        await sleep(3000);
        const before = to.log().records.length;
        await limit(16);
        await nodeA.resume();
        await temporary(receiving);
        await (to === desktop ? nodeA.kill('SIGKILL') : fork.stop());
        const cut = receiving.everyName().filter(name => name.includes('.syncthing.'));
        assert.ok(cut.length, 'the transfer was cut with a temporary file there');
        note(`${from.name} to ${to.name}: killed ${killed} with`, cut.map(name => name.replace(/[0-9a-f]{16}/g, '<dev>')));
        await to.answer(1);
        await sleep(65_000);
        assert.equal(to.log().records.filter(({ dev }) => dev === long.dev).length, 0, 'nothing was taken from the temporary file');
        note(`records on ${to.name} before the transfer and a pass after the kill`, [before, to.log().records.length]);
        await to.go('sync');
        note(`${to.name} says with the transfer cut`, await to.says());
        if (to === desktop) await nodeA.start();
        else { fork.open(); await fork.connect(); await phone.launch(); } // the Trainer passes only while in front
        await limit(0);
        await reconnect();
        await converge();
        assert.equal(to.log().records.filter(({ dev }) => dev === long.dev).length, long.ids.length + 1, 'the whole file arrived');
        note(`temporary files left after ${from.name} to ${to.name}`, receiving.everyName().filter(name => name.includes('.syncthing.')));
      }
    } finally {
      await limit(0).catch(() => {});
    }
    const ids = [...ownAnswers(desktop), ...ownAnswers(phone), ...made];
    noneLostOrDoubled(ids);
    await compare();
  },

  /** The emulator rebooted in the middle of a set. */
  async reboot() {
    await fresh();
    await phone.answer(5);
    await converge();
    const entry = await phone.enter(2);
    await sleep(1500);
    const before = ownAnswers(phone);
    note('how the emulator was rebooted', await rebootEmulator());
    sh('wm dismiss-keyguard');
    await sleep(15_000);
    const processes = () => sh('ps -A -o NAME').split('\n').filter(name => /syncthing/i.test(name));
    note('Syncthing processes after the reboot, before anything is opened', processes());
    const alone = await fork.connect(60_000).then(() => true, () => false);
    note('Syncthing on the phone answered after the reboot without being opened', alone);
    if (!alone) {
      await phone.shot('reboot-syncthing-not-running');
      fork.open();
      await fork.connect();
    }
    await until(async () => { try { sh('wm dismiss-keyguard'); await phone.launch(); return true; } catch { return false; } }, 'the Trainer after the reboot', 120_000, 3000);
    assert.deepEqual(ownAnswers(phone), before, 'every checked answer, and no other');
    await phone.go('Start');
    const seen = await phone.resume(), back = seen.options.length ? seen.options.find(({ chosen }) => chosen)?.id : seen.typed;
    assert.equal(back, entry, 'the unchecked entry is back');
    note('checked answers before and after the reboot', [before.length, ownAnswers(phone).length]);
    await phone.shot('reboot-question-back');
    await phone.checkNow();
    await reconnect();
    await converge();
    await compare();
  },

  /** The shared folder deleted on both, then made and chosen again: every record of both is back. */
  async 'folder-deleted'() {
    await fresh();
    await Promise.all([desktop.answer(12), phone.answer(12, 1)]);
    await converge();
    rmSync(nodeA.data, { recursive: true, force: true });
    sh(`rm -rf ${ON_PHONE}`);
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) {
      note(`${name} says without the folder`, await side.waitSays(/not there|withdrew|may not open|Could not/, 'that the folder is gone'));
      await side.shot(`deleted-${name}`);
    }
    await Promise.all([desktop.answer(3, 5), phone.answer(3, 6)]);
    await link.again();
    await sleep(65_000);
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) {
      await side.go('sync');
      note(`${name} says a minute after the folder is back, not yet chosen`, await side.says());
    }
    await desktop.choose(/^Choose folder$/);
    await phone.choose(like('choose_folder', 'allow_again'));
    await converge();
    const ids = [...ownAnswers(desktop), ...ownAnswers(phone)];
    assert.equal(ids.length, 30);
    noneLostOrDoubled(ids);
    const [log] = await compare();
    const inFolder = new Set(Object.keys(nodeA.files()).flatMap(name => nodeA.text(name).split('\n')));
    assert.deepEqual(log.records.filter(({ raw }) => !inFolder.has(raw)), [], 'every record is in the folder again');
    note('records in the restored folder', log.records.length);
  },

  /** The Android app uninstalled and installed again brings everything back under a new device id. */
  async reinstall() {
    await fresh();
    await Promise.all([desktop.answer(20), phone.answer(20, 1)]);
    await converge();
    const before = desktop.log(), old = phone.log().dev;
    phone.install();
    await phone.launch();
    assert.equal(phone.log().answers.length, 0);
    note('the review of the folder said', await phone.choose());
    await until(() => phone.log().answers.length === before.answers.length, 'every answer back', 120_000, 1000);
    const now = phone.log();
    assert.notEqual(now.dev, old);
    note('device id before and after', [`${old.slice(0, 4)}…`, `${now.dev.slice(0, 4)}…`]);
    await converge();
    noneLostOrDoubled(before.answers.map(({ id }) => id));
    await compare();
    await phone.go('sync');
    note('phone says', await phone.says());
    await phone.shot('reinstall-phone');
    await phone.answer(1);
    await converge();
    assert.equal(desktop.log().answers.length, before.answers.length + 1);
  },

  /** A copy of the desktop profile, used beside the original: every answer once, and one of the two takes a new id. */
  async copy() {
    await fresh();
    await Promise.all([desktop.answer(5), phone.answer(5, 1)]);
    await converge();
    await desktop.stop();
    const nodeB = await new Node('b').init();
    const second = new Desktop(nodeB, desktop);
    extras.push(second);
    await nodeA.device(nodeB.id, 'second computer', `tcp://127.0.0.1:${nodeB.port}`);
    await fork.device(nodeB.id, 'second computer', `tcp://10.0.2.2:${nodeB.port}`);
    await nodeB.device(nodeA.id, 'desktop', `tcp://127.0.0.1:${nodeA.port}`);
    await nodeB.device(fork.id, 'phone', 'dynamic');
    await nodeA.share(nodeA.data, [fork.id, nodeB.id], { versioning: { type: 'simple', params: { keep: '5' } } });
    await fork.share('/storage/emulated/0/Documents/apcy-sync', [nodeA.id, nodeB.id]);
    await nodeB.share(nodeB.data, [nodeA.id, fork.id]);
    await until(() => isDeepStrictEqual(nodeB.files(), nodeA.files()), 'the second computer to have the folder', 120_000, 1000);
    // Both are used before they meet again.
    await nodeB.pause();
    await desktop.start();
    await second.start();
    const id = desktop.log().dev;
    assert.equal(second.log().dev, id);
    await Promise.all([desktop.answer(5, 2), second.answer(5, 3)]);
    await sleep(8000);
    const ids = [...new Set([...desktop.log().answers, ...second.log().answers].map(answer => answer.id))];
    assert.equal(ids.length, 20);
    await nodeB.resume();
    await converge([desktop, second, phone], 360_000);
    noneLostOrDoubled(ids, [desktop, second, phone]);
    const now = [desktop.log().dev, second.log().dev];
    assert.notEqual(now[0], now[1], 'the two no longer share an id');
    note('device ids after, original and copy', now.map(dev => dev === id ? 'kept' : 'new'));
    note('conflict copies', [...new Set([nodeA, nodeB].flatMap(conflictCopies))].map(name => name.replace(/[0-9a-f]{16}/g, '<dev>')));
    await compare([desktop, second, phone]);
    for (const [name, side] of [['original', desktop], ['copy', second], ['phone', phone]]) { await side.go('sync'); note(`${name} says`, await side.says()); }
    note('devices listed on the phone', await phone.devices());
    await phone.shot('copy-phone');
    await second.shot('copy-second-desktop');
  },

  /** The phone's clock a year ahead, then set right. */
  async clock() {
    await fresh();
    await Promise.all([desktop.answer(4), phone.answer(4, 1)]);
    await converge();
    const year = 365 * 86_400_000;
    const set = ahead => sh(`cmd alarm set-time ${Date.now() + ahead}`);
    const stampsOf = (side, since) => side.log().answers.filter(({ dev }) => dev === side.log().dev).map(({ t }) => t).filter(t => t >= since);
    sh('settings put global auto_time 0');
    try {
      set(year);
      await phone.relaunch();
      const before = ownAnswers(phone);
      await phone.answer(5, 2);
      const future = phone.log().answers.filter(({ dev, id }) => dev === phone.log().dev && !before.includes(id));
      assert.ok(future.every(({ t }) => t > Date.now() + year - 3_600_000), 'stamped a year ahead');
      await converge();
      const from = Date.now();
      await desktop.answer(2, 3);
      assert.ok(stampsOf(desktop, from).length === 2 && stampsOf(desktop, from).every(t => t < Date.now() + 1000), 'the desktop keeps its own time');
      await converge();
      set(0);
      await phone.relaunch();
      note('phone says on Sync', await phone.waitSays(/clock looks wrong/, 'the clock message'));
      await phone.shot('clock-phone-sync');
      await desktop.go('sync');
      const said = await desktop.says();
      assert.doesNotMatch(said, /clock/);
      note('desktop says', said);
      const at = Date.now();
      await phone.answer(1);
      assert.ok(stampsOf(phone, at).some(t => t < Date.now() + 1000), 'a new answer has the right time again');
      await converge();
      const [log] = await compare();
      const state = engine.foldLearner(log.records, await desktop.index());
      note('skills due because a clock was fast', [...state.skills.values()].filter(skill => engine.dueReason(skill, Date.now()) === 'clock').length);
      noneLostOrDoubled([...ownAnswers(desktop), ...ownAnswers(phone)]);
    } finally {
      set(0);
      sh('settings put global auto_time 1');
    }
  },

  /** The folder taken away from each app, then given back. */
  async revoke() {
    await fresh();
    await Promise.all([desktop.answer(3), phone.answer(3, 1)]);
    await converge();
    // Android's way to take a folder grant back without the app: clearing the data of the storage provider.
    sh('pm clear com.android.externalstorage');
    await phone.relaunch();
    note('phone says without the grant', await phone.waitSays(/withdrew access/, 'that access is gone'));
    await phone.shot('revoke-phone');
    await phone.answer(2, 4);
    await phone.go('sync');
    await phone.choose(like('choose_folder', 'allow_again'));
    await converge();
    note('phone says after allowing again', await phone.says());
    const modes = (dir, folders, files) => {
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const path = join(dir, entry.name);
        if (entry.isDirectory()) modes(path, folders, files);
        else chmodSync(path, files);
      }
      chmodSync(dir, folders);
    };
    for (const [what, away, back, words] of [
      ['no permission', () => chmodSync(nodeA.data, 0), () => chmodSync(nodeA.data, 0o755), /may not open/],
      ['read only', () => modes(nodeA.data, 0o555, 0o444), () => modes(nodeA.data, 0o755, 0o644), /Could not write/],
    ]) {
      away();
      try {
        await desktop.answer(1, 5);
        note(`desktop says with ${what}`, await desktop.waitSays(words, what));
        await desktop.shot(`revoke-desktop-${what.replace(' ', '-')}`);
      } finally { back(); }
      await link.scan();
      await converge();
      note(`desktop says after ${what} ends`, await desktop.says());
    }
    const ids = [...ownAnswers(desktop), ...ownAnswers(phone)];
    assert.equal(ids.length, 10);
    noneLostOrDoubled(ids);
    await compare();
  },

  /** A file changed on both sides while they were apart: Syncthing keeps a conflict copy, and both apps read it. */
  async conflict() {
    await fresh();
    await Promise.all([desktop.answer(4), phone.answer(4, 1)]);
    await converge();
    await disconnect();
    // A third device's month, two versions of it, made from the desktop's own records.
    const third = randomBytes(8).toString('hex'), now = Date.now();
    const answers = desktop.log().answers.filter(({ dev }) => dev === desktop.log().dev).map(({ raw }) => JSON.parse(raw));
    const line = (record, seq) => `${JSON.stringify({ ...record, v: 1, id: randomBytes(16).toString('hex'), dev: third, seq, t: now - 60_000 + seq })}\n`;
    const shared = line({ type: 'device', name: 'Old tablet', platform: 'android', app: '0.1.0', tz: zone }, 1) + line(answers[0], 2);
    const path = `v1/${third}/${new Date(now).toISOString().slice(0, 7)}.jsonl`;
    nodeA.write(path, shared + line(answers[1], 3));
    phone.write(path, shared + line(answers[2], 3) + line(answers[3], 4));
    await nodeA.scan();
    await fork.scan();
    await sleep(3000);
    await reconnect();
    await until(() => conflictCopies(nodeA).length && conflictCopies(phone).length, 'a conflict copy on both sides', 120_000, 1000);
    note('conflict copy', conflictCopies(nodeA).map(name => name.replace(third, '<third>')));
    await until(() => [desktop, phone].every(side => side.log().lines.filter(({ dev }) => dev === third).length === 5), 'all five lines of the third device on both', 180_000, 2000);
    await converge();
    const [log] = await compare();
    assert.equal(log.answers.filter(({ dev }) => dev === third).length, 4);
    for (const [name, side] of [['desktop', desktop], ['phone', phone]]) {
      await side.go('sync');
      note(`${name} says`, await side.says());
      note(`devices listed on the ${name}`, await side.devices());
      await side.shot(`conflict-${name}`);
    }
  },

  /** 24 months from 4 devices, listed and read through the app's own folder commands. */
  async 'saf-time'() {
    // The development APK holds unoptimised native code, so the figure that counts is the release APK's.
    const release = options['release-apk'];
    // A figure taken on a computer this busy says little about the folder.
    if (loadavg()[0] > 15) {
      note('load when the step began, so it waited for 15 or less', +loadavg()[0].toFixed(1));
      await until(() => loadavg()[0] <= 15, 'the load to fall to 15', 3_600_000, 10_000);
    }
    const devices = [1, 2, 3, 4].map(k => `f${k}`.padEnd(16, '0'));
    const months = Array.from({ length: 24 }, (_, k) => new Date(Date.UTC(2025, k, 1)).toISOString().slice(0, 7));
    const measure = () => phone.page(async devices => {
      const invoke = window.__TAURI_INTERNALS__.invoke;
      const t0 = performance.now();
      const list = (await invoke('trainer_folder_list')).filter(({ path }) => devices.includes(path.split('/')[1])); // not its own file
      const t1 = performance.now();
      let bytes = 0;
      for (const { path, size } of list) bytes += (await invoke('trainer_folder_read', { path, offset: 0, max: size + 65536 })).text.length;
      return { files: list.length, bytes, list: t1 - t0, read: performance.now() - t1 };
    }, devices);
    const medians = {};
    for (const [build, apk] of [['development', options.apk], ...(release ? [['release', release]] : [])]) {
      await fresh({ choose: false });
      if (build === 'release') { phone.install(release); await phone.launch(); }
      await phone.choose();
      fork.stop();
      await phone.launch();
      medians[build] = [];
      // 600 kB is the ADR's month at 100 answers a day; 150 kB is a month at 25.
      for (const size of [150_000, 600_000]) {
        // Lines the app reads and cannot use, so that the measure is of the folder and the app's log stays small.
        const text = `${'x'.repeat(299)}\n`.repeat(size / 300);
        const local = join(scratch, 'months', 'v1');
        rmSync(dirname(local), { recursive: true, force: true });
        for (const dev of devices) {
          mkdirSync(join(local, dev), { recursive: true });
          for (const month of months) writeFileSync(join(local, dev, `${month}.jsonl`), text);
        }
        sh(`rm -rf ${ON_PHONE}/v1`);
        adb(['push', local, `${ON_PHONE}/`]);
        await sleep(70_000);
        const runs = [];
        for (let k = 0; k < 7; k += 1) runs.push(await measure());
        for (const one of runs) assert.deepEqual([one.files, one.bytes], [96, 96 * size]);
        const totals = runs.map(({ list, read }) => Math.round(list + read)).sort((a, b) => a - b);
        const median = key => Math.round(runs.map(one => one[key]).sort((a, b) => a - b)[3]);
        note(`${build} build, 96 files of ${size / 1000} kB`, { medianMs: totals[3], allMs: totals, listMs: median('list'), readMs: median('read'), load: loadavg().map(value => +value.toFixed(1)) });
        medians[build].push(totals[3]);
      }
    }
    // How soon the folder API shows what another program changed.
    const path = `v1/${devices[0]}/${months[0]}.jsonl`;
    const sizeNow = () => phone.page(async path => (await window.__TAURI_INTERNALS__.invoke('trainer_folder_list')).find(entry => entry.path === path).size, path);
    const delays = [];
    for (let k = 0; k < 5; k += 1) {
      const was = await sizeNow();
      sh(`echo x >> ${ON_PHONE}/${path}`);
      const start = Date.now();
      await until(async () => await sizeNow() > was, 'the new size', 30_000, 0);
      delays.push(Date.now() - start);
    }
    note('ms until the folder API listed a changed size, with the time to ask', delays);
    sh(`rm -rf ${ON_PHONE}/v1`);
    fork.open();
    await fork.connect();
    for (const ms of medians[release ? 'release' : 'development']) assert.ok(ms < 2000, `listing and reading takes under 2 seconds: ${ms} ms`);
  },
};

Object.assign(steps, releaseSteps({
  options, sdk, image, zone, phone, link, nodeA, device, adb, sh, note, until, sleep, fresh, converge, compare, noneLostOrDoubled, ownAnswers, counts, run, spawn, Desktop,
  get desktop() { return desktop; },
  set desktop(one) { desktop = one; },
  current: () => current,
}));

// ---- Run and clean up -----------------------------------------------------------------------------------------------

// two-days is the short form of two-weeks. Without the builds they need, the release steps are left out of a run of all steps, and fail when asked for.
const NEEDS_SYNCTHING = ['kill-syncthing', 'reboot', 'copy', 'conflict', 'saf-time'];
const names = wanted.length ? wanted : Object.keys(steps).filter(name => name !== 'two-days' && (name !== 'update' || options['previous-appdir']) && (name !== 'no-network' || options['release-appdir'])
  && (options['syncthing-apk'] || !NEEDS_SYNCTHING.includes(name)));
for (const name of names) {
  assert.ok(steps[name], `no step ${name}: ${Object.keys(steps).join(' ')}`);
  assert.ok(options['syncthing-apk'] || !NEEDS_SYNCTHING.includes(name), `${name} needs --syncthing-apk`);
}

const realBefore = appFoldersIn(realDataRoot());
const clockWas = sh('settings get global auto_time').trim();
const cleanup = () => cleaning ??= cleanUp();
async function cleanUp() {
  const problems = [];
  const attempt = async work => { try { await work(); } catch (error) { problems.push(String(error.message)); } };
  for (const one of [desktop, ...extras]) await attempt(async () => { await one?.stop(); if (one?.node !== nodeA) await one?.node.kill(); });
  for (const name of containers) await attempt(() => run('podman', ['rm', '-f', '-t', '3', name]));
  await attempt(() => link.end());
  await attempt(() => phone.app.close());
  await attempt(() => sh(`cmd alarm set-time ${Date.now()}; settings put global auto_time ${clockWas}`));
  for (const name of [PACKAGE, FORK]) await attempt(() => sh(`pm uninstall ${name} || true`));
  await attempt(() => sh(`rm -rf ${ON_PHONE}; cmd deviceidle whitelist -${FORK} || true`));
  for (const port of forwards) await attempt(() => adb(['forward', '--remove', `tcp:${port}`]));
  // A phone that cannot be asked is not a clean one.
  const ask = command => { try { return sh(command); } catch (error) { problems.push(String(error.message)); return 'the emulator did not answer'; } };
  const apps = ask('pm list packages').split('\n').filter(line => [`package:${PACKAGE}`, `package:${FORK}`, 'the emulator did not answer'].includes(line.trim()));
  const folder = ask(`ls -d ${ON_PHONE} 2>/dev/null || true`).trim();
  rmSync(scratch, { recursive: true, force: true });
  const left = {
    apps, folder,
    containers: (await run('podman', ['ps', '-a', '--filter', `name=${tag}`, '--format', '{{.Names}}'])).stdout.trim(),
    scratch: existsSync(scratch),
    realProfile: appFoldersIn(realDataRoot()).filter(name => !realBefore.includes(name)),
  };
  report.cleanup = { left, problems };
  const clean = !left.apps.length && !left.folder && !left.containers && !left.scratch && !left.realProfile.length;
  console.log(`${clean ? 'PASS' : 'FAIL'} cleanup ${JSON.stringify(report.cleanup)}`);
  if (!clean) process.exitCode = 1;
}
for (const signal of ['SIGINT', 'SIGTERM', 'SIGHUP']) process.on(signal, () => {
  console.log(`${signal}: stopping at the next wait, then cleaning up`);
  stopping ??= signal;
});

let failed = 0;
try {
  report.environment = {
    android: sh('getprop ro.build.version.release').trim(), api: sh('getprop ro.build.version.sdk').trim(), avd: adb(['emu', 'avd', 'name']).split('\n')[0].trim(),
    webview: /versionName=(\S+)/.exec(sh('dumpsys package com.android.webview'))?.[1], link: link.name,
    ...(options['syncthing-apk'] ? { syncthing: execFileSync('syncthing', ['--version'], { encoding: 'utf8' }).split(' ').slice(0, 2).join(' ') } : {}),
    zone, load: loadavg().map(value => +value.toFixed(1)),
  };
  console.log(JSON.stringify(report.environment));
  await link.init();
  for (const name of names) {
    if (stopping) break;
    current = report.steps[name] = {};
    const start = Date.now();
    console.log(`STEP ${name}`);
    try {
      await steps[name]();
      current.result = 'pass';
    } catch (error) {
      failed += 1;
      current.result = 'fail';
      current.error = String(error.stack ?? error).slice(0, 4000);
      console.log(current.error);
      await phone.shot(`failed-${name}`).catch(() => {});
      await desktop?.shot(`failed-${name}-desktop`).catch(() => {});
    }
    current.seconds = Math.round((Date.now() - start) / 1000);
    current.load = +loadavg()[0].toFixed(1);
    console.log(`${current.result.toUpperCase()} ${name} (${current.seconds} s, load ${current.load})`);
    writeFileSync(join(out, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
  }
} finally {
  current = null;
  await cleanup();
  writeFileSync(join(out, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
}
process.exit(failed || stopping || process.exitCode ? 1 : 0);
