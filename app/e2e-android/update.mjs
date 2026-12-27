// The new phone app over the one before it, on an emulator: a record of a year from two devices, a sync folder in use,
// and an open question with an answer chosen but not checked. Once with Next up on, once in a set of ten minutes.
// Both are release builds, or any two that carry the same signature. The app's progress on the emulator is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/update.mjs OLD.apk NEW.apk BANK OUT [next-up|set]
// OLD is the app of version code 29971768, whose pages were a web page. BANK is the compiled bank of both.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { createHash } from 'node:crypto';
import { readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { loadavg } from 'node:os';
import { join } from 'node:path';

import { openApp } from './app.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';
import { like, text } from './words.mjs';
import { engine, openBank, yearRecord } from './year.mjs';

const [oldApk, newApk, bankDir, out, ...only] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/update.mjs OLD.apk NEW.apk BANK OUT [next-up|set]');
const phone = openDevice(out), bank = openBank(bankDir), app = openApp(phone, { bank });
const { sh, find, tap, touch, screen, shot } = phone;
const FOLDER = '/sdcard/Documents/apcy-sync', OTHER = 'c3c3c3c3c3c3c3c3';
const report = { old: about(oldApk), new: about(newApk), cases: {} };
function about(apk) { return { sha256: createHash('sha256').update(readFileSync(apk)).digest('hex'), bytes: statSync(apk).size }; }

async function until(test, what, within = 30_000) {
  for (const end = Date.now() + within; ;) {
    const value = await test();
    if (value) return value;
    if (Date.now() > end) throw new Error(`timed out waiting for ${what}, there is: ${(await screen()).map(({ words }) => words).filter(Boolean).join(' | ')}`);
    await sleep(300);
  }
}
const linesIn = texts => engine.parseSegment(texts.join('')).lines.map(({ raw }) => raw);
/** The stored lines, own and seen, as they are on the disk. */
const lines = () => linesIn([...phone.recordFiles()].filter(([path]) => /\/(own|seen)\//.test(path)).map(([, text]) => text));
const inFolder = dev => linesIn([sh(`cat ${FOLDER}/v1/${dev}/*.jsonl 2>/dev/null || true`)]);
/** A file of the folder, as syncing would bring it. */
function put(dev, month, list) {
  const file = join(out, 'to-folder.jsonl');
  writeFileSync(file, list.map(line => `${line}\n`).join(''));
  sh(`mkdir -p ${FOLDER}/v1/${dev}`);
  phone.adb(['push', file, `${FOLDER}/v1/${dev}/${month}.jsonl`]);
  rmSync(file);
}
const parsed = list => list.map(raw => JSON.parse(raw));
const equal = (a, b) => assert.deepEqual([...a].sort(), [...b].sort());

// ---- The old app: a web page, by its words in the accessibility tree -------------------------------------------------------

/** Scrolls its page until the node is clear of the tabs at the bottom. */
async function low(words, kind) {
  for (let left = 10; left; left -= 1) {
    const nodes = await screen(), floor = nodes.find(node => node.words === 'Skills' && node.kind === 'Button')?.box[1] ?? 2100;
    const found = nodes.find(node => words.test(node.words) && (!kind || node.kind === kind) && node.box[3] - node.box[1] > 40 && node.box[3] < floor);
    if (found) return found;
    sh('input swipe 540 1500 540 900 400');
    await sleep(700);
  }
  throw new Error(`the old app has no ${words} on this page`);
}
async function oldFolder() {
  await tap('Settings', { kind: 'Button' });
  await find('Programs');
  touch(await low(/^Sync/, 'Button'));
  sh('pm clear com.android.documentsui');
  await tap('Choose folder');
  await until(() => phone.front() !== PACKAGE, 'the folder picker');
  for (const name of ['Documents', 'apcy-sync']) { await tap(name); await sleep(800); }
  await tap(/^use this folder$/i);
  await tap(/^allow$/i);
  await until(() => phone.front() === PACKAGE, 'the app');
}
/** "I don't know" and on, `count` times, and then an answer that is chosen and not checked. */
async function oldQuestion(count) {
  for (let k = 0; k < count; k += 1) {
    await tap(/^I don.t know$/);
    await find('Explanation');
    await sleep(700);
    await tap(/^Next($|: | up: )|^(Skip|Next question)$/, { kind: 'Button' });
    await sleep(900);
  }
  await find(/^I don.t know$/);
  const floor = (await find('Check')).box[1];
  for (let left = 10; left; left -= 1) {
    // A field that waits below lies under the buttons, or is not in the tree yet.
    const field = (await screen()).find(({ kind, box }) => kind === 'EditText' && box[3] - box[1] > 60 && box[3] < floor);
    if (field) { touch(field); await sleep(800); sh('input text 3'); return { typed: '3' }; }
    const option = (await screen()).find(({ kind, box }) => kind === 'RadioButton' && box[3] - box[1] > 60 && box[3] < floor);
    if (option) { touch(option); return {}; }
    sh('input swipe 540 1500 540 1000 400');
    await sleep(700);
  }
  throw new Error('no answer came into view');
}

/** What a long press on the app's icon offers, by the system's own list. */
const shortcuts = () => {
  const all = sh('dumpsys shortcut').split(/\n(?=\s*Package: )/).find(part => part.trim().startsWith(`Package: ${PACKAGE} `)) ?? '';
  return [...all.matchAll(/ShortcutInfo \{id=([^,]+),[\s\S]*?shortLabel=([^,]*),/g)].map(([, , label]) => label);
};

/** The first start as it was on screen, ten pictures a second, in one picture. */
async function recorded(name, start) {
  const file = '/sdcard/apcy-start.mp4';
  const recording = spawn(process.env.ANDROID_HOME ? `${process.env.ANDROID_HOME}/platform-tools/adb` : `${process.env.HOME}/Android/Sdk/platform-tools/adb`,
    ['-s', process.env.ANDROID_SERIAL, 'shell', `screenrecord --size 432x960 --time-limit 8 ${file}`], { stdio: 'ignore' });
  const ended = new Promise(done => recording.on('exit', done));
  await sleep(1200);
  await start();
  await ended;
  phone.adb(['pull', file, join(out, `${name}.mp4`)]);
  sh(`rm -f ${file}`);
  try {
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', join(out, `${name}.mp4`), '-vf', 'fps=10,mpdecimate,scale=216:-1,tile=8x1', '-frames:v', '1', join(out, `${name}.png`)]);
  } catch (error) { console.log(`  no picture of the start: ${error.message.split('\n')[0]}`); }
}

async function run(name) {
  const nextUp = name === 'next-up', told = report.cases[name] = {}, begin = Date.now();
  const note = (what, value) => { told[what] = value; console.log(`  ${what}: ${typeof value === 'string' ? value : JSON.stringify(value)}`); };
  // The old app with a year in it.
  phone.install(oldApk);
  phone.launch();
  await find(/^Start/, { within: 60_000 });
  phone.stop();
  const year = await yearRecord(bank);
  phone.putRecord(year.files);
  sh(`rm -rf ${FOLDER}; mkdir -p ${FOLDER}`);
  // The laptop's own record lies in the folder already, a file a month, as the laptop writes it.
  const theLaptops = Object.entries(Object.groupBy(year.lines.filter(({ dev }) => dev !== year.dev), ({ t }) => new Date(t).toISOString().slice(0, 7)));
  for (const [month, some] of theLaptops) put(some[0].dev, month, some.map(({ raw }) => raw));
  phone.launch();
  await find('Next up', { within: 60_000 });
  await oldFolder();
  await until(() => inFolder(year.dev).length >= year.lines.filter(({ dev }) => dev === year.dev).length, 'the old app to write its record to the folder', 90_000);
  await shot(`${name}-old-sync`);
  await tap('Start');
  await find('Next up', { kind: 'Switch' });
  await sleep(1500);
  // The tree does not say of this switch whether it is on. With it on there is a question under it.
  const on = (await screen()).some(({ words }) => /^I don.t know$/.test(words));
  if (on !== nextUp) { await tap('Next up', { kind: 'Switch' }); await sleep(1500); }
  if (!nextUp) await tap(/^Start \d+ minutes/);
  await sleep(1500);
  const chosen = await oldQuestion(2);
  await sleep(1500);
  await shot(`${name}-old-question`);
  phone.key('HOME');
  // The last answers go out as the app is hidden.
  await until(() => inFolder(year.dev).length === lines().filter(raw => raw.includes(`"dev":"${year.dev}"`)).length, 'the last answers in the folder', 30_000);
  const before = { files: phone.recordFiles(), lines: lines(), draft: app.draft(), folder: inFolder(year.dev) };
  assert.ok(before.draft?.given, 'the old app keeps the chosen answer');
  note('record before the update', { version: phone.versionOf().code, lines: before.lines.length, answers: parsed(before.lines).filter(({ type }) => type === 'answer').length, files: before.files.size });
  note('open question', { item: before.draft.item, given: before.draft.given, nextUp });

  phone.update(newApk);
  app.forget();
  note('shortcuts before the first start', shortcuts());
  assert.equal(phone.front() === PACKAGE, false, 'the app is not open after the update');
  sh('logcat -c');
  await recorded(`${name}-first-start`, async () => { phone.launch(); });
  note('the first start, fully drawn', /Fully drawn \S+: \+(\S+)/.exec(sh('logcat -d -s ActivityTaskManager'))?.[1] ?? 'not logged');
  const opened = app.place(await app.nodes());
  note('version after the update', phone.versionOf().code);
  note('it opens at', opened);
  note('shortcuts after the first start', shortcuts());
  assert.ok(['Practice', 'question'].includes(opened), `no first run: ${(await app.words()).join(' | ')}`);
  assert.equal(phone.front(), PACKAGE, 'nothing else is asked');
  await shot(`${name}-new-first`);

  // Every line is there, before anything is touched.
  const held = lines(), old = new Set(before.lines), now = new Set(held), fresh = held.filter(raw => !old.has(raw));
  assert.deepEqual(before.lines.filter(raw => !now.has(raw)), [], 'every line of the record is still there, byte for byte');
  assert.equal(new Set(held).size, held.length, 'no line is there twice');
  assert.equal(phone.recordFiles().get('trainer/device.json'), before.files.get('trainer/device.json'), 'it is the same device');
  note('lines that the first start wrote', parsed(fresh).map(({ type }) => type));

  // Next up is as it was, and the question is there again with its answer.
  if (opened === 'question') await app.go('Practice');
  const lengths = (await app.nodes()).filter(({ checked }) => checked), names = (await app.nodes()).filter(({ words }) => like('next_up', 'minutes').test(words));
  const length = names.find(({ box }) => lengths.some(one => one.box[0] < box[0] && one.box[2] > box[2]))?.words;
  note('the length that is chosen', length);
  assert.equal(length === text.next_up, nextUp, 'Next up is as it was');
  await shot(`${name}-new-practice`);
  note('its button says', (await tap(like('start', 'resume'))).words);
  await sleep(1500);
  await until(async () => (await app.look())?.options.length || (await app.look())?.field, 'the question');
  const seen = await app.look();
  await shot(`${name}-new-question`);
  assert.deepEqual([app.draft().item, app.draft().set, app.draft().given], [before.draft.item, before.draft.set, before.draft.given], 'the same question of the same set');
  if (chosen.typed) assert.equal(seen.typed, chosen.typed, 'what was typed is there');
  else assert.equal(seen.options.find(option => option.chosen)?.id, before.draft.given, 'the answer that was chosen is still chosen');
  await app.check();
  await until(() => parsed(lines()).some(line => line.type === 'answer' && line.set === before.draft.set && line.item === before.draft.item), 'the answer to be saved');
  const answer = parsed(lines()).find(line => line.type === 'answer' && line.set === before.draft.set && line.item === before.draft.item);
  assert.equal(answer.given, before.draft.given);
  note('the question was answered with the kept answer', { item: answer.item, given: answer.given, ok: answer.ok, n: answer.n });
  await sleep(800);
  await shot(`${name}-new-verdict`);
  note('shortcuts after the first answer', shortcuts());

  // The folder is still in use: the answer goes out, and what another device brings comes in.
  const theirs = [{ type: 'device', name: 'Another laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, ...parsed(before.lines).filter(({ type }) => type === 'answer').slice(-5)]
    .map((record, k) => JSON.stringify({ ...record, v: 1, id: (0xc300 + k).toString(16).padStart(32, '0'), dev: OTHER, seq: k + 1, t: Date.now() - 600_000 + k }));
  put(OTHER, new Date().toISOString().slice(0, 7), theirs);
  const from = Date.now();
  await until(() => lines().filter(raw => raw.includes(OTHER)).length === theirs.length, 'the lines of another device to come in', 90_000);
  note('seconds until another device was read from the folder', Math.round((Date.now() - from) / 1000));
  await until(() => inFolder(year.dev).some(raw => raw.includes(answer.id)), 'the new answer in the folder', 90_000);
  equal(inFolder(year.dev), lines().filter(raw => raw.includes(`"dev":"${year.dev}"`)));
  await app.go('Sync');
  await sleep(1000);
  const said = await app.words();
  note('Sync says', said.filter(word => word !== text.back && word !== text.sync).slice(0, 12));
  assert.ok(said.includes(text.location) && !said.includes(text.choose_folder), 'the folder is in use');
  await shot(`${name}-new-sync`);
  await app.go('Progress');
  await sleep(1500);
  await shot(`${name}-new-progress`);
  await app.go('Skills');
  await sleep(800);
  await shot(`${name}-new-skills`);
  // The second start opens with nothing new.
  phone.stop();
  app.forget();
  phone.launch();
  await sleep(4000);
  note('the second start opens at', app.place(await app.nodes()));
  await shot(`${name}-new-second-start`);
  const last = new Set(lines());
  assert.deepEqual(before.lines.filter(raw => !last.has(raw)), [], 'every line of the record is there at the end');
  note('seconds', Math.round((Date.now() - begin) / 1000));
}

let failed = 0;
for (const name of only.length ? only : ['next-up', 'set']) {
  console.log(`update: ${name}`);
  try {
    await run(name);
    report.cases[name].result = 'pass';
  } catch (error) {
    failed += 1;
    report.cases[name].result = `fail: ${error.message}`;
    console.log(error.stack);
    await shot(`${name}-failed`).catch(() => {});
  }
  console.log(`${report.cases[name].result === 'pass' ? 'PASS' : 'FAIL'} ${name}`);
}
sh(`rm -rf ${FOLDER}`);
report.load = loadavg().map(value => +value.toFixed(1));
writeFileSync(join(out, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
process.exit(failed ? 1 : 0);
