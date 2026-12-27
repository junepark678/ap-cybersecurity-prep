// How long the phone app takes from nothing to its page, the old one against the new one in turns, on an emulator. Each
// turn installs one of them afresh, with a year of a made-up learner in it, throws two starts away and measures the
// next ones, with the app stopped before each. Android logs both times: "Displayed" is the first frame, "Fully drawn"
// is what the app reports when its page is there. The app's progress on the emulator is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/cold-start.mjs OLD.apk NEW.apk BANK OUT [ROUNDS [STARTS]]
// 4 rounds of 4 starts: 16 of each.
import { createHash } from 'node:crypto';
import { readFileSync, statSync, writeFileSync } from 'node:fs';
import { loadavg } from 'node:os';
import { join } from 'node:path';

import { openDevice, PACKAGE, sleep } from './device.mjs';
import { openBank, yearRecord } from './year.mjs';

const [oldApk, newApk, bankDir, out, rounds = '4', starts = '4'] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/cold-start.mjs OLD.apk NEW.apk BANK OUT [ROUNDS [STARTS]]');
const phone = openDevice(out), { sh } = phone;
const year = await yearRecord(openBank(bankDir));
const ms = text => { const [, seconds = 0, rest] = /^\+(?:(\d+)s)?(\d+)ms$/.exec(text); return Number(seconds) * 1000 + Number(rest); };

/** One start from nothing: the first frame and the page, in milliseconds. */
async function start() {
  phone.stop();
  await sleep(2000);
  sh('logcat -c');
  phone.launch();
  for (const end = Date.now() + 40_000; Date.now() < end; await sleep(300)) {
    const log = sh('logcat -d -s ActivityTaskManager'), of = words => new RegExp(`${words} ${PACKAGE.replaceAll('.', '\\.')}/\\.MainActivity[^:]*: (\\+\\S+)`).exec(log)?.[1];
    const drawn = of('Fully drawn'), shown = of('Displayed');
    if (drawn && shown) return { shown: ms(shown), drawn: ms(drawn) };
  }
  throw new Error('Android did not log the start');
}

const builds = [oldApk, newApk].map((apk, k) => ({ name: k ? 'new' : 'old', apk, sha256: createHash('sha256').update(readFileSync(apk)).digest('hex'), bytes: statSync(apk).size, starts: [] }));
for (let round = 0; round < Number(rounds); round += 1) {
  for (const build of builds) {
    phone.install(build.apk);
    // The first start makes the private folder, the next one reads the record for the first time.
    await start();
    phone.stop();
    phone.putRecord(year.files);
    await start();
    await sleep(4000);
    build.version = phone.versionOf().code;
    const some = [];
    for (let k = 0; k < Number(starts); k += 1) some.push(await start());
    await sleep(1500);
    if (!round) await phone.shot(`start-${build.name}`);
    build.starts.push(...some);
    console.log(`round ${round + 1}, ${build.name}: ${some.map(({ shown, drawn }) => `${shown}/${drawn}`).join(' ')} ms (load ${loadavg()[0].toFixed(1)})`);
  }
}
const middle = list => { const sorted = [...list].sort((a, b) => a - b), k = sorted.length >> 1; return sorted.length % 2 ? sorted[k] : (sorted[k - 1] + sorted[k]) / 2; };
const told = list => `${middle(list)} ms (${Math.min(...list)} to ${Math.max(...list)})`;
for (const build of builds) {
  build.shown = told(build.starts.map(({ shown }) => shown));
  build.drawn = told(build.starts.map(({ drawn }) => drawn));
  console.log(`${build.name}, ${build.version}, ${build.bytes} bytes, ${build.starts.length} starts: first frame ${build.shown}, page ${build.drawn}`);
}
writeFileSync(join(out, 'report.json'), `${JSON.stringify({ builds, lines: year.lines.length, load: loadavg().map(value => +value.toFixed(1)) }, null, 2)}\n`);
