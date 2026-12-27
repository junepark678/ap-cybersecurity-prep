// What a phone does to the Trainer (#543, #713), on an emulator: the app killed at the moment of an answer, the
// keyboard, Back, the bars and the camera, turning, half a screen, large text, the screen staying on, the folder picker
// with a sync pass, and the order in which a screen reader reads. Being closed by the system is kills.mjs, the time of a
// start is cold-start.mjs. Touches are the system's; the document is only looked at (app.mjs). It drives the app that is
// installed, a release build too, and deletes its progress.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/phone.mjs FOLDER [CHECK...]
import assert from 'node:assert/strict';
import { loadavg } from 'node:os';
import { openApp } from './app.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';
import { filled, KEY_IDEA, text } from './words.mjs';

const [out, ...only] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/phone.mjs FOLDER [CHECK...]');
const phone = openDevice(out), app = openApp(phone);
const { sh, own, find, tap, shot, key } = phone;
const { until, go, press } = app;

const records = () => own('cat trainer/own/*.jsonl 2>/dev/null || true').split('\n').filter(Boolean).map(line => JSON.parse(line));
const answers = () => records().filter(({ type }) => type === 'answer');
const entry = () => { const { item, given } = app.draft() ?? {}; return { item, given: given ?? '' }; };
async function turn(rotation) { phone.turn(rotation); await sleep(1300); app.forget(); }

/** A new learner at the first question of Next up. */
async function fresh(programs = ['Math', 'Reading and Writing']) {
  await turn(0);
  phone.clear();
  phone.launch();
  await app.firstRun({ programs });
}
/** Passes until the question is typed (`field`) or a choice (`options`). */
async function reach(kind, also = () => true) {
  for (let k = 0; k < 30; k += 1) {
    const seen = await app.toQuestion();
    if ((kind === 'field' ? seen.field : seen.options.length) && await also()) return seen;
    await app.answer('unknown');
  }
  throw new Error(`no question with ${kind}`);
}
/** Some answer to the question on screen, not checked. */
async function enter(seen) {
  await app.enter(seen.options[0]?.id ?? '3', seen);
  await until(() => entry().given, 'the entry in the draft');
}
async function closeKeyboard() {
  if (!taken().ime) return;
  key('BACK');
  await until(() => !taken().ime, 'the keyboard to close');
  await sleep(500);
}

/** The frames of the system's bars, camera and keyboard, as the window manager has them. */
const taken = () => Object.fromEntries([...sh('dumpsys window displays').matchAll(/InsetsSource id=\w+ type=(statusBars|navigationBars|displayCutout|ime) frame=\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\] .*?visible=(\w+)/g)]
  .filter(([, , , , , , visible]) => visible === 'true').map(([, type, ...frame]) => [type, frame.slice(0, 4).map(Number)]).filter(([, [l, t, r, b]]) => r > l && b > t));

/**
 * The words on screen that reach under something of the system's. A page scrolls away under its own bar at the top and
 * under the system's at the bottom, so what lies along the top counts at the top of the page, and what lies along the
 * bottom at its `end`.
 */
async function under({ end = false } = {}) {
  const frames = Object.entries(taken()), all = (await app.nodes()).filter(({ words, kind, box: [l, t, r, b] }) => words && kind !== 'WebView' && r - l > 1 && b - t > 1);
  assert.ok(all.length, 'there is something to look at');
  return frames.flatMap(([name, [l, t, r, b]]) => r - l > b - t && (t === 0) === end ? []
    : all.filter(({ box }) => Math.min(r, box[2]) - Math.max(l, box[0]) > 1 && Math.min(b, box[3]) - Math.max(t, box[1]) > 1).map(({ words }) => `${words.slice(0, 30)} under ${name}`));
}
/** To the end of the page, or back to its top. */
async function toEnd(from = 0.75, to = 0.3) {
  let before = '';
  for (let left = 12; left; left -= 1) {
    const all = await app.nodes(), now = JSON.stringify(all.map(({ words, box }) => [words, box]));
    if (now === before) return;
    before = now;
    const [, , width, height] = all[0].box;
    const fling = `input swipe ${width >> 1} ${height * from | 0} ${width >> 1} ${height * to | 0} 120`;
    sh(`${fling}; ${fling}; ${fling}`);
    await sleep(1200);
  }
}
/** What reaches out of the document sideways, other than the wide parts of a question, which scroll. */
const cutOff = () => app.evaluate(`[...document.querySelectorAll('.PhoneDoc *')].filter(node => !node.parentElement.closest('.Blocks__scroll, .Math__scroll, .Math__inline[data-wide], .PlanFigure__scroll, .PhoneDoc__announcer, .PhoneDoc__hidden, math, svg'))
  .filter(node => node.getBoundingClientRect().right > innerWidth + 0.5).map(node => node.className || node.tagName)`);
/** How the learner gets about: `gestural` with a handle, or `threebutton` with a bar. */
const navigate = way => sh(`cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.${way}`);
/** Nothing under the bars, the camera, the buttons or the gesture handle, held as `ways` says, at the top of the page and at its end. */
async function clear(what, faults, ways) {
  for (const [rotation, way] of ways) {
    await turn(rotation);
    await shot(`${what}-${way}`);
    assert.ok(taken().navigationBars, `${what}, ${way}: the system has a bar`);
    await toEnd(0.4, 0.8);
    faults.push(...(await under()).map(words => `${what}, ${way}: ${words}`));
    await toEnd();
    faults.push(...(await under({ end: true })).map(words => `${what}, ${way}, at its end: ${words}`));
  }
  await turn(0);
}
const skill = async () => { await go('Skills'); await press(/^Central Ideas and Details/); await find(text.focus); };

const checks = {
  /** Three steps to the first question, once: not after a choice on Practice, not at the next start. */
  async 'first-run'() {
    await fresh();
    await shot('first-run-question');
    for (const name of [5, 'Next up', 10]) {
      await app.length(name);
      await sleep(1500);
      assert.equal(app.place(await app.nodes()), 'Practice', `after the length ${name}`);
    }
    phone.stop();
    app.forget();
    phone.launch();
    await app.at('Practice', 40_000);
  },

  /** An answer whose verdict was on screen is on the disk. One given a moment earlier is there, or its entry is. */
  async 'kill-after-check'() {
    await fresh();
    let count = answers().length;
    const seen = { verdict: 0, saved: 0, entry: 0 };
    for (let k = 0; k < 40; k += 1) {
      const question = await app.toQuestion();
      if (!entry().given) await enter(question);
      const { item, given } = entry(), pid = phone.pid();
      if (k < 20) {
        // As soon as the page says right or wrong.
        const told = app.evaluate(`new Promise(done => { new MutationObserver((_, all) => { if (document.querySelector('section.PhoneDoc__explanation:not(.PhoneGhost *)')) { all.disconnect(); done(true); } }).observe(document.body, { childList: true, subtree: true }); })`);
        await app.check();
        await told;
        own(`kill -9 ${pid}`);
        seen.verdict += 1;
      } else {
        // As soon as the finger is up, and up to 95 ms later.
        await app.check(`sleep ${((k - 20) * 0.005).toFixed(3)}; su 0 kill -9 ${pid}`);
      }
      await until(() => phone.pid() !== pid, 'the app to be gone');
      const now = answers(), last = now.at(-1);
      if (now.length === count + 1) {
        assert.deepEqual([last.item, last.given], [item, given]);
        count += 1;
        if (k >= 20) seen.saved += 1;
      } else {
        assert.ok(k >= 20 && now.length === count, `an answer that was shown as checked is gone: ${item}`);
        assert.deepEqual(entry(), { item, given }, 'the entry is kept where the answer is not');
        seen.entry += 1;
      }
      const saved = now.length && last.item === item && last.given === given;
      app.forget();
      // Opened while the system still cleared up after the kill, the app may have gone down with it.
      await until(async () => { if (phone.front() !== PACKAGE) phone.launch(); return !['elsewhere', 'nothing yet'].includes(app.place(await app.nodes())); }, 'the app to open', 40_000);
      const back = await app.toQuestion();
      if (saved) assert.notEqual(back.item, item, 'the next question');
      else assert.deepEqual([back.item, entry().given], [item, given], 'the same question with its entry');
    }
    console.log(`  ${JSON.stringify(seen)}`);
  },

  /** With the system's keyboard open, the field, the correction and Check are all above it. */
  async keyboard() {
    await fresh(['Math']);
    await reach('field');
    // Whether these parts are above the keyboard, and below the bar of the page.
    const inView = async () => {
      const seen = await app.look(), top = taken().ime[1];
      const help = await app.evaluate(`(() => { const node = document.querySelector('.PhoneEntry__help'); if (!node?.textContent.trim()) return null; const { top, bottom } = node.getBoundingClientRect(); return [0, top, 0, bottom]; })()`);
      const web = (await app.nodes()).find(({ kind }) => kind === 'WebView'), scale = await app.evaluate('devicePixelRatio');
      const correction = help && [0, web.box[1] + help[1] * scale, 0, web.box[1] + help[3] * scale];
      return Object.entries({ field: seen.field, check: seen.check, correction }).filter(([, box]) => box && box[1] >= web.box[1] - 1 && box[3] <= top + 1).map(([name]) => name);
    };
    for (const [rotation, way] of [[0, 'portrait'], [1, 'landscape']]) {
      await turn(rotation);
      await app.touch(({ field }) => field);
      await until(() => taken().ime, 'the keyboard');
      await sleep(800);
      await shot(`keyboard-${way}-open`);
      assert.ok((await inView()).includes('field'), `${way}, open`);
      sh('input text ab');
      await until(() => entry().given === 'ab', 'the typed text');
      assert.deepEqual(await inView(), ['field', 'check'], `${way}, typing`);
      // The key of the keyboard itself. A tap on Check takes the focus out of the field, and the keyboard goes with it.
      key('ENTER');
      await sleep(900);
      await shot(`keyboard-${way}-correction`);
      assert.ok(taken().ime, 'the keyboard is still open');
      assert.deepEqual(await inView(), rotation ? ['field', 'check'] : ['field', 'check', 'correction'], `${way}, corrected`);
      key('DEL'); key('DEL');
      await closeKeyboard();
      assert.equal((await app.look()).told, false, 'Back closed the keyboard alone');
    }
    await turn(0);
    await app.touch(({ field }) => field);
    await until(() => taken().ime, 'the keyboard');
    sh('input text 3');
    key('ENTER');
    await app.verdict();
    await until(() => !taken().ime, 'the keyboard to make room for the verdict');
    await sleep(600);
    await shot('keyboard-verdict');
  },

  /** Back by the gesture: a dialog, a page, the question, Practice and out, each one step. The app stays alive. */
  async back() {
    await fresh();
    const swipe = async () => { sh('input swipe 2 1300 700 1300 120'); await sleep(900); };
    /** The gesture held halfway, and let go at the edge: the page before shows behind, and nothing is left. */
    const peek = async name => {
      sh('input motionevent DOWN 2 1300; input motionevent MOVE 120 1300; input motionevent MOVE 400 1300; input motionevent MOVE 600 1300');
      await shot(`back-${name}`);
      sh('input motionevent MOVE 300 1300; input motionevent MOVE 5 1300; input motionevent UP 5 1300');
      await sleep(900);
    };
    await skill();
    await tap(text.read);
    await find(KEY_IDEA);
    await swipe();
    await find(text.focus);
    await swipe();
    await app.at('Skills');
    await swipe();
    await app.at('Practice');

    const seen = await app.toQuestion(), before = answers().length;
    await enter(seen);
    await closeKeyboard();
    const held = entry();
    await peek('at-question');
    await app.at('question');
    assert.deepEqual(entry(), held);
    // Where the log cannot be written, leaving asks first.
    own('chmod 500 trainer/own; chmod 400 trainer/own/*');
    try {
      await app.check();
      await until(async () => (await app.words()).includes(text.try_again), 'the word that it is not saved');
      await swipe();
      await find(text.leave_unsaved);
      await shot('back-dialog');
      await swipe();
      await until(async () => app.place(await app.nodes()) === 'question', 'the dialog to close');
    } finally { own('chmod 700 trainer/own; chmod 600 trainer/own/*'); }
    if ((await app.words()).includes(text.try_again)) await tap(text.try_again);
    await until(() => answers().length === before + 1, 'the answer to be saved');
    await sleep(500);
    await swipe();
    await app.at('Practice');

    await go('Sync');
    await swipe();
    await app.at('Settings');
    await swipe();
    await app.at('Practice');
    const pid = phone.pid();
    await peek('at-practice');
    assert.equal(phone.front(), PACKAGE);
    await swipe();
    await until(() => phone.front() !== PACKAGE, 'the home screen');
    await sleep(500);
    assert.equal(phone.pid(), pid);
    phone.launch();
    await app.at('Practice');
    assert.equal(phone.pid(), pid);
  },

  /** No words under the bars, the camera, the gesture handle or the three buttons. */
  async insets() {
    // All of them are looked at, and what was found is said at the end.
    const faults = [];
    const held = [[0, 'portrait'], [1, 'landscape'], [3, 'landscape-turned']];
    // With three buttons the bar stands beside a page on its side, on the same side as the camera or on the other one.
    for (const [mode, bar, ways] of [['2', 'gestural', held.slice(0, 2)], ['0', 'threebutton', held.slice(1)]]) {
      navigate(bar);
      await until(() => sh('settings get secure navigation_mode').trim() === mode, bar);
      await sleep(1500);
      await fresh();
      const seen = await reach('options');
      await clear(`question-${bar}`, faults, ways);
      await app.toQuestion();
      await enter(seen);
      await app.check();
      await app.verdict();
      await clear(`verdict-${bar}`, faults, ways);
      for (const name of ['Practice', 'Skills', 'Progress', 'Settings', 'Sync']) { await go(name); await clear(`${name.toLowerCase()}-${bar}`, faults, ways); }
      await skill();
      await clear(`skill-${bar}`, faults, ways);
      await tap(text.read);
      await find(KEY_IDEA);
      await clear(`sheet-${bar}`, faults, ways);
    }
    assert.deepEqual([...new Set(faults)], []);
  },

  /** Turning, half of the screen and text at 200% keep the question and the entry. */
  async shapes() {
    await fresh();
    for (const kind of ['field', 'options']) {
      await enter(await reach(kind));
      await closeKeyboard();
      const before = entry(), pid = phone.pid();
      const same = async (what, picture) => {
        await sleep(1500);
        app.forget();
        await shot(`${picture}-${kind}`);
        const seen = await app.look();
        assert.deepEqual([seen.item, kind === 'field' ? seen.typed : seen.options.find(({ chosen }) => chosen)?.id], [before.item, before.given], what);
        assert.deepEqual(entry(), before, what);
        assert.equal(phone.pid(), pid, what);
        assert.deepEqual(await under(), [], what);
        assert.deepEqual(await cutOff(), [], what);
      };
      for (const rotation of [1, 3, 0]) { phone.turn(rotation); await same(`turned ${rotation}`, `turned-${rotation}`); }

      const task = /mTaskId=(\d+)/.exec(sh(`dumpsys activity ${PACKAGE}`))?.[1] ?? /Task\{\w+ #(\d+) [^}]*practice/.exec(sh('dumpsys activity activities'))[1];
      sh('am start -a android.settings.SETTINGS');
      await sleep(1000);
      sh(`dumpsys activity service SystemUIService WMShell splitscreen moveToSideStage ${task} 1`);
      await sleep(1500);
      const height = await app.evaluate('innerHeight * devicePixelRatio');
      assert.ok(height < 1500, `half of the screen, ${height}`);
      await same('half of the screen', 'split');
      sh(`dumpsys activity service SystemUIService WMShell splitscreen exitSplitScreen ${task}`);
      await sleep(1000);
      phone.launch();

      sh('settings put system font_scale 2.0');
      await same('text at 200%', 'large');
      phone.turn(1);
      await same('text at 200%, turned', 'large-turned');
      phone.turn(0);
      sh('settings put system font_scale 1.0');
      await same('text at 100% again', 'plain');
      await app.check();
      await app.verdict();
    }
  },

  /** The screen is kept on at a question, a sheet and a session, and nowhere else. */
  async awake() {
    // The web view keeps the screen on by itself while its debugging port is in use.
    const on = async () => { app.close(); await sleep(1000); return /practice[^\n]*MainActivity[\s\S]*?fl=([^\n]*)/.exec(sh('dumpsys window windows'))[1].includes('KEEP_SCREEN_ON'); };
    await fresh();
    await until(on, 'the screen to be kept on at a question');
    key('HOME');
    await sleep(800);
    phone.launch();
    await until(on, 'the screen to be kept on after coming back');
    for (const name of ['Practice', 'Skills', 'Progress', 'Settings']) {
      await go(name);
      await until(async () => !await on(), `the screen to be let go at ${name}`);
    }
    await skill();
    assert.equal(await on(), false, 'at a skill');
    await tap(text.read);
    await find(KEY_IDEA);
    await until(on, 'the screen to be kept on at a sheet');
    key('BACK');
    await find(text.focus);
    await until(async () => !await on(), 'the screen to be let go');
    await tap(text.focus);
    await tap(filled('minutes', 15));
    await find(KEY_IDEA);
    await until(on, 'the screen to be kept on in a session');
  },

  /** What a screen reader reads at a question, in its order: the system's tree, which TalkBack goes through. */
  async order() {
    await fresh(['Reading and Writing']);
    // Formulas are read in words, which are not those on screen.
    const seen = await reach('options', () => app.evaluate(`!document.querySelector('.PhoneDoc math')`));
    const read = async () => (await app.nodes()).filter(({ words }) => words).map(({ kind, checked, words }) => `${kind}${checked ? ' (chosen)' : ''}: ${words}`);
    const inOrder = (all, wanted) => { let at = -1; for (const words of wanted) { at = all.findIndex((line, k) => k > at && line.includes(words)); assert.ok(at >= 0, `${words} in its place in\n${all.join('\n')}`); } };
    const { stem, options } = await app.evaluate(`({ stem: document.querySelector('.PhoneDoc__stem:not(.PhoneGhost *)').innerText.trim().slice(0, 25), options: [...document.querySelectorAll('.PhoneChoice__text:not(.PhoneGhost *)')].map(node => node.innerText.trim().slice(0, 25)) })`);
    const asked = await read();
    inOrder(asked, [text.back, text.more, stem, ...options]);
    await enter(seen);
    await app.check();
    await app.verdict();
    // Scrolled so that the verdict is in view. What is above the screen is not in the tree.
    await sleep(800);
    const told = await read();
    inOrder(told, [text.back, text.more, 'Next']);
    assert.ok(told.some(line => /: (Right|Wrong)$/.test(line)), 'the verdict in words');
    console.log([...asked, '---', ...told].map(line => `    ${line}`).join('\n'));
  },

  /** The system's picker from the Sync page, then the engine's own passes over the folder, with another device in it. */
  async sync() {
    const folder = '/sdcard/Documents/apcy-sync', OTHER = 'b2b2b2b2b2b2b2b2';
    sh(`rm -rf ${folder}; mkdir -p ${folder}`);
    await fresh();
    await enter(await reach('options'));
    await app.check();
    await app.verdict();
    const mine = records(), { dev } = mine[0];
    await go('Sync');
    await app.chooseFolder(['Documents', 'apcy-sync']);
    await find(text.last_check);
    const inFolder = () => sh(`cat ${folder}/v1/${dev}/*.jsonl 2>/dev/null || true`).split('\n').filter(Boolean).map(line => JSON.parse(line));
    await until(() => inFolder().length === mine.length, 'every record in the folder');
    assert.deepEqual(inFolder(), records());
    await shot('sync-ready');

    // What Syncthing would bring from a laptop: the same questions, answered there.
    const theirs = [{ type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, ...mine.filter(({ type }) => type !== 'device')]
      .map((record, k) => ({ ...record, v: 1, id: (0xb200 + k).toString(16).padStart(32, '0'), dev: OTHER, seq: k + 1, t: mine[0].t - 60_000 + k, ...record.set && { set: record.set.replace(/^.{8}/, 'b2b2b2b2') } }));
    phone.putFile(`${folder}/v1/${OTHER}/${new Date(theirs[0].t).toISOString().slice(0, 7)}.jsonl`, theirs.map(record => `${JSON.stringify(record)}\n`).join(''));
    // The next pass is within a minute, while the page is open.
    await find('Laptop', { within: 90_000 });
    await shot('sync-other-device');
    assert.equal(own(`cat trainer/seen/${OTHER}.jsonl`).split('\n').filter(Boolean).length, theirs.length);

    // An answer given now goes out as the app is hidden, without waiting for the next pass.
    await app.answer('unknown');
    key('HOME');
    await until(() => inFolder().filter(({ type }) => type === 'answer').length === answers().length, 'the last answer in the folder', 4000);

    // The grant and the folder are still there after the system has closed the app.
    await until(() => { sh(`am kill ${PACKAGE}`); return !phone.pid(); }, 'the system to close the app');
    app.forget();
    phone.launch();
    await go('Sync');
    await find(text.sync_ready);
    await find('Laptop');
    await shot('sync-after-restart');
    sh(`rm -rf ${folder}`);
  },
};

const wanted = only.length ? only : Object.keys(checks);
for (const name of wanted) if (!checks[name]) throw new Error(`no check ${name}: ${Object.keys(checks).join(' ')}`);
const bars = sh('settings get secure navigation_mode').trim();
const keep = ['secure show_ime_with_hard_keyboard', 'system font_scale', 'system accelerometer_rotation', 'system user_rotation'].map(name => [name, sh(`settings get ${name}`).trim()]);
/** Of this app alone: the tool that reads the screen can break off too. */
const CRASH = /Process: dev\.apcyprep|Fatal signal.*apcyprep|ANR in dev\.apcyprep|RustPanic|panicked at/;
let failed = 0;
try {
  sh('settings put secure show_ime_with_hard_keyboard 1');
  for (const name of wanted) {
    const begin = Date.now(), took = () => `${Math.round((Date.now() - begin) / 1000)} s, load ${loadavg()[0].toFixed(0)}`;
    try {
      navigate('gestural');
      sh('logcat -c');
      await checks[name]();
      const crash = sh('logcat -d').split('\n').find(line => CRASH.test(line));
      assert.equal(crash, undefined, 'the app does not crash');
      console.log(`PASS ${name} (${took()})`);
    } catch (error) {
      failed += 1;
      console.log(`FAIL ${name} (${took()}): ${error.stack}`);
      await shot(`failed-${name}`).catch(() => {});
    }
  }
} finally {
  for (const [name, value] of keep) sh(value === 'null' ? `settings delete ${name}` : `settings put ${name} ${value}`);
  navigate(['threebutton', 'twobutton', 'gestural'][bars]);
  app.close();
}
process.exit(failed ? 1 : 0);
