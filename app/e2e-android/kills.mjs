// The phone app closed at each kind of page, and opened again. First as the system does when it needs the memory: out
// of sight and without a word, and the app comes back at the same page with the same words. Then all at once while the
// page is in front, as a crash or a dead battery would: the app opens as at any start, and no line of the record is
// lost. It works on a release build. The app's progress on the emulator is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/kills.mjs APP.apk BANK OUT [PAGE...]
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { loadavg } from 'node:os';
import { join } from 'node:path';

import { openApp } from './app.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';
import { filled, KEY_IDEA, like, text } from './words.mjs';
import { openBank, yearRecord } from './year.mjs';

const [apk, bankDir, out, ...only] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/kills.mjs APP.apk BANK OUT [PAGE...]');
const phone = openDevice(out), bank = openBank(bankDir), app = openApp(phone, { bank });
const { sh, own, tap, find, shot, key } = phone;
const { go, press, until } = app;
/** Of this app alone: the tool that reads the screen can break off too. */
const CRASH = /Process: dev\.apcyprep|Fatal signal.*apcyprep|ANR in dev\.apcyprep|RustPanic|panicked at/;

/** What is said of a struck choice. It is not kept over a kill (#714). */
const STRUCK = /\bStruck out[, ]*/g;
/** The words on screen, without what a clock moves. */
const signature = async () => (await app.words()).map(words => words.replace(/\d+:\d\d( [AP]M)?/g, '0:00').replace(STRUCK, '')).filter(Boolean);
const lines = () => [...phone.recordFiles()].filter(([path]) => /\/(own|seen)\//.test(path)).flatMap(([, text]) => text.split('\n').filter(Boolean));

/** The open question and its entry. The draft also counts the time, which goes on. */
const entry = () => { const { set, item, given } = JSON.parse(own('cat trainer/draft.json 2>/dev/null || true') || '{}'); return { set, item, given }; };

/** How many choices are struck out. */
const struck = async () => (await app.look())?.options.filter(option => option.struck).length ?? 0;

async function closedBySystem() {
  key('HOME');
  await until(() => phone.front() !== PACKAGE, 'the home screen');
  await sleep(800);
  await until(() => { sh(`am kill ${PACKAGE}`); return !phone.pid(); }, 'the system to close the app');
}
async function closedAtOnce() {
  const pid = phone.pid();
  own(`kill -9 ${pid}`);
  await until(() => phone.pid() !== pid, 'the app to be gone');
}
async function opened() {
  app.forget();
  phone.launch();
  await until(async () => {
    // Opened while the system still cleared up after the kill, the app may have gone down with it.
    if (phone.front() !== PACKAGE) phone.launch();
    const here = app.place(await app.nodes());
    return here !== 'nothing yet' && here !== 'elsewhere';
  }, 'the app to open', 40_000);
  await sleep(2000);
}

// ---- The pages, each with the way to it from Practice ----------------------------------------------------------------------

async function newLearner() { app.forget(); phone.clear(); phone.launch(); await app.at('first run', 40_000); }
/** A skill's page with a sheet and questions. */
const skill = async () => { await go('Skills'); await press(/^Central Ideas and Details/); await find(text.focus); };
const settings = row => async () => { await go('Settings'); await press(row); await sleep(600); };
const question = async (length = 'Next up') => { await go('Practice'); await app.length(length); await tap(like('start', 'resume')); await sleep(1200); return app.toQuestion(); };
/** An answer entered and not checked. */
async function entered() {
  const seen = await question();
  await app.enter(seen.options[0]?.id ?? '3', seen);
  await until(() => app.draft()?.given, 'the draft');
}
const NEW = {
  'first run, step 1': async () => { await newLearner(); await tap('Math'); await tap('Cybersecurity'); },
  'first run, step 2': async () => { await tap(text.run_next); await find(text.run_when); },
  'first run, step 3': async () => { await sleep(500); await tap(text.run_next); await find(text.run_where); },
  'finding the level': async () => { await sleep(500); await tap(text.run_level); await sleep(2500); await app.toQuestion(); },
  'the level': async () => { 
    // Twelve questions. After the last verdict the way on leads to what was found.
    for (let k = 0; k < 12; k += 1) await app.answer('unknown');
    await sleep(500);
    await app.goOn(await app.look());
    await app.at('Your level');
  },
};
const YEAR = {
  Practice: () => go('Practice'),
  Skills: () => go('Skills'),
  'Skills, selecting': async () => { await go('Skills'); const { box: [l, t, r, b] } = await app.reveal(/^Central Ideas and Details/); sh(`input swipe ${(l + r) >> 1} ${(t + b) >> 1} ${(l + r) >> 1} ${(t + b) >> 1} 900`); await find(text.clear_selection); },
  'a skill': skill,
  'a sheet': async () => { await skill(); await tap(text.read); await find(KEY_IDEA); },
  Progress: () => go('Progress'),
  Settings: () => go('Settings'),
  Sync: () => go('Sync'),
  'how to set up sync': async () => { await go('Sync'); await press(text.how_to_set_up); await sleep(800); },
  'starred skills': settings(text.starred_skills),
  'flagged questions': settings(text.flagged_questions),
  'reset progress': settings(text.reset_progress),
  licenses: settings(text.licences),
  'a question': () => question(),
  'a question of a set': () => question(10),
  'a question, an answer chosen': entered,
  'a question, one choice struck and one chosen': async () => {
    let seen = await question();
    for (let left = 20; left && seen.options.length < 3; left -= 1) { await app.answer('unknown'); seen = await app.toQuestion(); }
    await app.strike(seen.options[1].id);
    await app.enter(seen.options[0].id);
    await until(() => app.draft()?.given, 'the draft');
  },
  'a verdict': async () => { await question(); await app.answer('wrong'); await sleep(800); },
  // With Next up as the length, whose own question waits meanwhile.
  'a focus session': async () => { await app.length('Next up'); await skill(); await tap(text.focus); await tap(new RegExp(`^(${filled('minutes', 15)}|${text.resume})$`)); await find(KEY_IDEA); },
};

const report = {};
let failed = 0;
async function check(name, arrive) {
  const told = report[name] = {}, begin = Date.now();
  try {
    await arrive();
    await sleep(500);
    sh('logcat -c');
    const before = await signature(), held = lines(), draft = entry();
    const strikes = await struck();
    const picture = name.replaceAll(/[^A-Za-z0-9]+/g, '-').toLowerCase();
    await shot(`${picture}-before`);
    await closedBySystem();
    await opened();
    const after = await signature();
    await shot(`${picture}-after`);
    told.struck = [strikes, await struck()];
    told.system = JSON.stringify(after) === JSON.stringify(before) ? 'the same page' : { missing: before.filter(words => !after.includes(words)).slice(0, 8), more: after.filter(words => !before.includes(words)).slice(0, 8) };
    const then = new Set(lines());
    assert.deepEqual(held.filter(raw => !then.has(raw)), [], 'no line is lost');
    assert.deepEqual(entry(), draft, 'the question and what was entered are the same');

    await closedAtOnce();
    await opened();
    told.atOnce = app.place(await app.nodes());
    const now = new Set(lines());
    assert.deepEqual(held.filter(raw => !now.has(raw)), [], 'no line is lost');
    const crash = sh('logcat -d').split('\n').find(line => CRASH.test(line));
    assert.equal(crash, undefined, 'the app does not crash');
    assert.equal(told.system, 'the same page', `it comes back at the same page: ${JSON.stringify(told.system)}`);
    told.result = 'pass';
  } catch (error) {
    failed += 1;
    told.result = `fail: ${error.message}`;
    await shot(`failed-${name.replaceAll(/[^A-Za-z0-9]+/g, '-')}`).catch(() => {});
  }
  console.log(`${told.result === 'pass' ? 'PASS' : 'FAIL'} ${name}: ${JSON.stringify(told)} (${Math.round((Date.now() - begin) / 1000)} s)`);
}

const wanted = name => !only.length || only.includes(name);
phone.install(apk);
// Each step of the first run comes after the one before it, also where that was not asked for.
const last = Object.keys(NEW).findLastIndex(wanted);
for (const [k, [name, arrive]] of Object.entries(NEW).entries()) if (k <= last) { if (wanted(name)) await check(name, arrive); else await arrive(); }
if (Object.keys(YEAR).some(wanted)) {
  app.forget();
  phone.clear();
  phone.launch();
  await app.at('first run', 40_000);
  phone.stop();
  phone.putRecord((await yearRecord(bank)).files);
  await opened();
  for (const [name, arrive] of Object.entries(YEAR)) if (wanted(name)) await check(name, arrive);
}
writeFileSync(join(out, 'report.json'), `${JSON.stringify({ version: phone.versionOf(), load: loadavg().map(value => +value.toFixed(1)), pages: report }, null, 2)}\n`);
app.close();
process.exit(failed ? 1 : 0);
