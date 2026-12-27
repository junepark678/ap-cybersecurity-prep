// Walks one made-up learner through the installed Trainer on an emulator and saves a picture of each page: first as a
// new learner, then with the record of a year. It counts the words on each page, and what stays where it is while the
// page scrolls. It works on a release build too. The app's progress on that emulator is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs BANK FOLDER [dark]
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { openApp } from './app.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';
import { openBank, yearRecord } from './year.mjs';

const [bankDir, out, look] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs BANK FOLDER [dark]');
const phone = openDevice(out), bank = openBank(bankDir), app = openApp(phone, { bank });
const { sh, find, tap } = phone;
const { go, press } = app;
const pages = {};

/** A picture, the words of the page as it is, and the buttons that do not move with it. */
async function page(name, { still = false } = {}) {
  await sleep(700);
  await phone.shot(name);
  const everything = await phone.screen(), [, , width, height] = everything[0].box;
  // What of the document is out of sight has no box, or one outside.
  const seen = nodes => nodes.filter(({ words, app: of, kind, box: [l, t, r, b] }) => words && kind !== 'WebView' && of === PACKAGE && r - l > 1 && b - t > 1 && t < height - 60);
  const all = seen(everything);
  const told = pages[name] = { words: all.flatMap(({ words }) => words.split(/\s+/)).filter(Boolean).length };
  if (still) return;
  sh(`input swipe ${width >> 1} ${height * 0.7 | 0} ${width >> 1} ${height * 0.45 | 0} 400`);
  await sleep(900);
  const after = seen(await phone.screen()), same = node => after.some(({ words, box }) => words === node.words && JSON.stringify(box) === JSON.stringify(node.box));
  told.scrolls = !all.every(same);
  if (told.scrolls) {
    told.fixed = all.filter(same).map(({ words }) => words);
    sh(`input swipe ${width >> 1} ${height * 0.45 | 0} ${width >> 1} ${height * 0.8 | 0} 200`);
    await sleep(900);
  }
}
const picture = async name => { await page(name); console.log(`walk: ${name} ${JSON.stringify(pages[name])}`); };
const pictureOnly = async name => { await page(name, { still: true }); console.log(`walk: ${name} ${JSON.stringify(pages[name])}`); };

const night = sh('cmd uimode night').trim().split(' ').at(-1);
try {
  phone.turn(0);
  sh(`cmd uimode night ${look === 'dark' ? 'yes' : 'no'}; logcat -c`);
  phone.clear();
  phone.launch();
  await app.at('first run', 40_000);
  await tap('Math'); await tap('Calculus BC');
  await pictureOnly('01-first-run-what');
  await tap('Next'); await find('When is the exam?');
  await pictureOnly('02-first-run-when');
  await tap('Next'); await find('Where do you begin?');
  await pictureOnly('03-first-run-where');

  phone.stop();
  phone.putRecord((await yearRecord(bank)).files);
  app.forget();
  phone.launch();
  await go('Practice');
  await app.length('Next up');
  await picture('04-practice');
  await app.toQuestion();
  await picture('05-question');
  let seen = await app.toQuestion();
  for (let left = 20; left && !seen.options.length; left -= 1) { await app.answer('unknown'); seen = await app.toQuestion(); }
  await app.enter(seen.options[0].id, seen);
  await pictureOnly('06-answer-chosen');
  await tap('More'); await find('I don’t know');
  await pictureOnly('07-menu');
  phone.key('BACK'); await sleep(600);
  await app.answer('wrong');
  await pictureOnly('08-wrong');
  await app.answer('right');
  await pictureOnly('09-right');

  await go('Skills');
  await picture('10-skills');
  const { box: [l, t, r, b] } = await app.reveal(/^Central Ideas and Details/), [x, y] = [(l + r) >> 1, (t + b) >> 1];
  sh(`input swipe ${x} ${y} ${x} ${y} 900`);
  await find('Clear selection');
  await pictureOnly('11-skills-selecting');
  phone.key('BACK'); await sleep(600);
  await press(/^Central Ideas and Details/); await find('Focus');
  await picture('12-skill');
  await tap('Read'); await find('Key idea');
  await picture('13-sheet');
  phone.key('BACK'); await find('Focus');
  await tap('Focus'); await find('15 min');
  await pictureOnly('14-focus-lengths');
  await tap('15 min'); await find('Key idea');
  await picture('15-focus-session');
  for (const name of ['Progress', 'Settings', 'Sync']) { await go(name); await picture(`${{ Progress: 16, Settings: 17, Sync: 18 }[name]}-${name.toLowerCase()}`); }
  await go('Practice');
  await app.length(5);
  // To the end of a set of five minutes.
  for (let k = 0; k < 40 && app.place(await app.nodes()) !== 'Result'; k += 1) {
    await app.answer(k % 3 ? 'right' : 'wrong');
    await app.goOn(await app.look());
    await sleep(900);
  }
  await app.at('Result');
  await pictureOnly('19-result');
  await app.length('Next up');
  for (const [rotation, name] of [[1, 'landscape']]) {
    phone.turn(rotation); await sleep(1300); app.forget();
    await pictureOnly(`20-practice-${name}`);
    await app.toQuestion();
    await pictureOnly(`21-question-${name}`);
  }

  const crash = sh('logcat -d').split('\n').find(line => /Process: dev\.apcyprep|Fatal signal.*apcyprep|ANR in dev\.apcyprep|RustPanic|panicked at/.test(line));
  assert.equal(crash, undefined, 'the app does not crash');
  writeFileSync(join(out, 'pages.json'), `${JSON.stringify({ version: phone.versionOf(), pages }, null, 2)}\n`);
  console.log(`walk: ok, pictures in ${out}`);
} finally {
  phone.turn(0);
  sh(`cmd uimode night ${/^(yes|no|auto)$/.test(night) ? night : 'no'}`);
  app.close();
}
