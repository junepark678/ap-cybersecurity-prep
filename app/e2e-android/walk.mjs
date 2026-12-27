// Walks one made-up learner through the installed Trainer on an emulator and saves two pictures of each page, light and
// dark: first as a new learner, then with the record of a year. It counts the words to be seen on each page, and what
// stays where it is while the page scrolls. It works on a release build too. The app's progress on that emulator is
// deleted. About a quarter of an hour, five minutes of which are those of a real set.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs BANK FOLDER [light|dark]
import assert from 'node:assert/strict';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { openApp } from './app.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';
import { filled, KEY_IDEA, text } from './words.mjs';
import { openBank, yearRecord } from './year.mjs';

const [bankDir, out, look = 'both'] = process.argv.slice(2);
if (!out || !['both', 'light', 'dark'].includes(look)) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/walk.mjs BANK FOLDER [light|dark]');
const phone = openDevice(out), bank = openBank(bankDir), app = openApp(phone, { bank });
const { sh, find, tap } = phone;
const { go, press } = app;
const pages = {}, FOLDER = '/sdcard/Documents/apcy-sync';

/** A picture, the words of the page as it is, and the buttons that do not move with it. */
async function page(name, { still = false } = {}) {
  await sleep(700);
  await phone.shot(name);
  if (look === 'both') {
    sh('cmd uimode night yes');
    await sleep(1200);
    await phone.shot(`${name}-dark`);
    sh('cmd uimode night no');
    await sleep(900);
  }
  const everything = await phone.screen(), [, , width, height] = everything[0].box;
  // What of the document is out of sight has no box, or one outside.
  const seen = nodes => nodes.filter(({ words, app: of, kind, box: [l, t, r, b] }) => words && kind !== 'WebView' && of === PACKAGE && r - l > 1 && b - t > 1 && t < height - 60);
  const all = seen(everything);
  const told = pages[name] = { words: 0 };
  // Words to be seen: not what is only said aloud, and once where the page and its control both have them.
  told.words = all.filter(({ words, said }, k) => words !== said && words !== all[k - 1]?.words).flatMap(({ words }) => words.split(/\s+/)).filter(Boolean).length;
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
  await tap(text.run_next); await find(text.run_when);
  await pictureOnly('02-first-run-when');
  await tap(text.run_next); await find(text.run_where);
  await pictureOnly('03-first-run-where');
  await tap(text.run_level);
  await app.toQuestion();
  await pictureOnly('22-finding-the-level');
  for (let k = 0; k < 12; k += 1) await app.answer(k % 3 ? 'right' : 'unknown');
  await app.goOn(await app.look());
  await app.at('Your level');
  await pictureOnly('23-the-level');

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
  await app.strike(seen.options[1].id);
  await app.enter(seen.options[0].id);
  await pictureOnly('06-answer-chosen');
  await tap(text.more); await find(text.dont_know);
  await pictureOnly('07-menu');
  await tap(text.strikeout); await sleep(900);
  if (app.place(await app.nodes()) === 'menu') { phone.key('BACK'); await sleep(600); }
  await pictureOnly('32-strikeout-on');
  await tap(text.more); await tap(text.strikeout); await sleep(600);
  if (app.place(await app.nodes()) === 'menu') { phone.key('BACK'); await sleep(600); }
  await app.answer('wrong');
  await pictureOnly('08-wrong');
  await app.answer('right');
  await pictureOnly('09-right');
  seen = await app.toQuestion();
  for (let left = 40; left && !seen.field; left -= 1) { await app.answer('unknown'); seen = await app.toQuestion(); }
  await app.enter('7', seen);
  await sleep(600);
  await pictureOnly('24-typed');
  phone.key('ENTER');
  await app.verdict();
  await pictureOnly('25-typed-verdict');

  await go('Practice');
  await app.length(5);
  // To the end of a set of five minutes, which are real ones.
  for (let k = 0, end = Date.now() + 480_000; Date.now() < end && app.place(await app.nodes()) !== 'Result'; k += 1) {
    await app.answer(k % 3 ? 'right' : 'wrong');
    // A tap on a page that still glides only stops it, so it is asked again.
    let asked = 0;
    await app.until(async () => {
      if (app.place(await app.nodes()) === 'Result') return true;
      const seen = await app.look();
      if (seen?.told && Date.now() - asked > 3000) { await app.goOn(seen); asked = Date.now(); }
      return seen?.told === false;
    }, 'the next question or the result', 30_000);
  }
  await app.at('Result');
  await pictureOnly('10-result');

  await go('Skills');
  await picture('11-skills');
  const { box: [l, t, r, b] } = await app.reveal(/^Central Ideas and Details/), [x, y] = [(l + r) >> 1, (t + b) >> 1];
  sh(`input swipe ${x} ${y} ${x} ${y} 900`);
  await find(text.clear_selection);
  await pictureOnly('12-skills-selecting');
  // Back would keep the choice, and Practice would then ask this skill alone.
  await tap(text.clear_selection); await sleep(600);
  await press(/^Central Ideas and Details/); await find(text.focus);
  await picture('13-skill');
  await tap(text.read); await find(KEY_IDEA);
  await picture('14-sheet');
  phone.key('BACK'); await find(text.focus);
  await tap(text.focus); await find(filled('minutes', 15));
  await pictureOnly('15-focus-lengths');
  await tap(filled('minutes', 15)); await find(KEY_IDEA);
  await picture('16-focus-session');
  for (const name of ['Progress', 'Settings', 'Sync']) { await go(name); await picture(`${{ Progress: 17, Settings: 18, Sync: 19 }[name]}-${name.toLowerCase()}`); }
  await go('Sync'); await press(text.how_to_set_up);
  await picture('26-sync-how');
  phone.key('BACK'); await sleep(600);
  sh(`rm -rf ${FOLDER}; mkdir -p ${FOLDER}`);
  await go('Sync');
  await app.chooseFolder(['Documents', 'apcy-sync']);
  await find(text.last_check);
  await picture('27-sync-in-use');
  for (const [name, row] of Object.entries({ '28-starred': text.starred_skills, '29-flagged': text.flagged_questions, '30-reset': text.reset_progress, '31-licenses': text.licences })) {
    await go('Settings'); await press(row); await picture(name); phone.key('BACK'); await sleep(600);
  }
  await app.length('Next up');
  phone.turn(1); await sleep(1300); app.forget();
  await picture('20-practice-landscape');
  await app.toQuestion();
  await pictureOnly('21-question-landscape');

  const crash = sh('logcat -d').split('\n').find(line => /Process: dev\.apcyprep|Fatal signal.*apcyprep|ANR in dev\.apcyprep|RustPanic|panicked at/.test(line));
  assert.equal(crash, undefined, 'the app does not crash');
  writeFileSync(join(out, 'pages.json'), `${JSON.stringify({ version: phone.versionOf(), pages }, null, 2)}\n`);
  console.log(`walk: ok, pictures in ${out}`);
} finally {
  phone.turn(0);
  sh(`rm -rf ${FOLDER}`);
  sh(`cmd uimode night ${/^(yes|no|auto)$/.test(night) ? night : 'no'}`);
  app.close();
}
