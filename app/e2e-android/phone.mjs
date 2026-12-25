// What a phone does to the Trainer (#543), on an emulator with the debug build of `tools/android.sh dev`: the system
// closing it, the keyboard, Back, the bars and the camera, turning, half a screen, large text, the screen staying on,
// the folder picker with a sync pass, and the order in which a screen reader reads. Touches are the system's, as in
// walk.mjs. The page is only looked at, through its debugging port. The app's progress is deleted.
//
// Usage: ANDROID_SERIAL=emulator-5554 node e2e-android/phone.mjs FOLDER [CHECK...]
import assert from 'node:assert/strict';
import { loadavg } from 'node:os';
import { connect } from '../scripts/android/folder-cases.mjs';
import { openDevice, PACKAGE, sleep } from './device.mjs';

const [out, ...only] = process.argv.slice(2);
if (!out) throw new Error('usage: ANDROID_SERIAL=emulator-5554 node e2e-android/phone.mjs FOLDER [CHECK...]');
const phone = openDevice(out);
const { sh, find, tap, touch, shot, key, turn } = phone;
/** As the app itself, which the debug build allows. */
const own = command => sh(`run-as ${PACKAGE} sh -c '${command}'`);
/** Longer than the time in which a tap is taken for a slip. */
const settled = () => sleep(600);

async function until(test, what, within = 10_000) {
  const end = Date.now() + within;
  for (;;) {
    const value = await test();
    if (value) return value;
    if (Date.now() > end) throw new Error(`timed out waiting for ${what}`);
    await sleep(50);
  }
}

/** Runs `look` in the page and gives what it returns. */
async function page(look, ...args) {
  const app = await connect();
  try { return await app.evaluate(`(${look})(...${JSON.stringify(args)})`); } finally { app.close(); }
}

const records = () => own('cat trainer/own/*.jsonl 2>/dev/null || true').split('\n').filter(Boolean).map(line => JSON.parse(line));
const answers = () => records().filter(({ type }) => type === 'answer');
const draft = () => JSON.parse(own('cat trainer/draft.json'));

async function fresh() {
  turn(0);
  phone.clear();
  phone.launch();
  await find(/^Start 5 minutes/);
}
async function newSet(minutes = 5) {
  await fresh();
  await tap(/^Start 5 minutes/);
  if (minutes !== 5) {
    // The first page has no lengths to choose from.
    for (const words of ['Leave', `${minutes} min`, new RegExp(`^Start ${minutes} minutes`)]) await tap(words);
  }
  await find('Question 1');
  await settled();
}
const shown = () => page(() => ({
  title: document.querySelector('h1')?.textContent, stem: document.querySelector('.TrainerQuestion > :is(.Blocks, .PlanBlocks)')?.textContent,
  entry: document.querySelector('.TrainerEntry__field')?.value ?? document.querySelector('.TrainerChoice--selected')?.dataset.option ?? null,
}));
/** Gives some answer to the question on screen, without checking it. */
async function enter() {
  const field = (await phone.screen()).find(({ kind }) => kind === 'EditText');
  if (field) touch(field);
  else await phone.chooseFirst();
  if (field) sh('input text 3');
  await until(async () => (await shown()).entry, 'the entry');
}
/** Goes on until the question is a typed one, or a choice, and `also` holds. */
async function reach(kind, also = () => true) {
  for (let k = 0; k < 12; k += 1) {
    if ((await phone.screen()).some(node => node.kind === kind) && await also()) return;
    await tap('I don’t know');
    await find('Explanation');
    await settled();
    await tap(/^(Next|Finish)$/);
    await find(/^Question \d/);
    await settled();
  }
  throw new Error(`no question with ${kind}`);
}
/** From Settings to the sync page. Its row may lie behind the tabs, where a tap would open one of them. */
async function sync() {
  await page(() => [...document.querySelectorAll('button')].find(({ textContent }) => textContent.startsWith('Sync')).scrollIntoView({ block: 'center' }));
  await settled();
  await tap(/^Sync/);
  await find('Choose folder');
}
/** From a question to the first sheet of a focus session. */
async function session() {
  await tap('Leave');
  for (const words of ['Sheets', 'Focus session', /^Start \d+ minutes/]) await tap(words);
  await find(/^Go on to/);
}
/** Closes the app as the system does when it needs the memory: hidden, and then without a word. */
async function closedBySystem() {
  key('HOME');
  await until(() => phone.front() !== PACKAGE, 'the home screen');
  await sleep(500);
  await until(() => { sh(`am kill ${PACKAGE}`); return !phone.pid(); }, 'the system to close the app');
}

/** The frames of the system's bars, camera and keyboard, as the window manager has them. */
const taken = () => Object.fromEntries([...sh('dumpsys window displays').matchAll(/InsetsSource id=\w+ type=(statusBars|navigationBars|displayCutout|ime) frame=\[(-?\d+),(-?\d+)\]\[(-?\d+),(-?\d+)\] .*?visible=(\w+)/g)]
  .filter(([, , , , , , visible]) => visible === 'true').map(([, type, ...frame]) => [type, frame.slice(0, 4).map(Number)]).filter(([, [l, t, r, b]]) => r > l && b > t));

/** The words and controls in view that reach under something of the system's. */
async function under() {
  // In half of the screen the app's window does not begin at the corner.
  const [, x, y] = /practice\/\S*MainActivity\}:[\s\S]*? frame=\[(-?\d+),(-?\d+)\]/.exec(sh('dumpsys window windows')).map(Number);
  const frames = Object.entries(taken()).map(([name, [l, t, r, b]]) => [name, [l - x, t - y, r - x, b - y]]);
  const { looked, found } = await page(systems => {
    const found = [];
    let looked = 0;
    for (const element of document.querySelectorAll('.Trainer *')) {
      const words = [...element.childNodes].some(({ nodeType, data }) => nodeType === 3 && data.trim());
      if (!words && !element.matches('button, input, [role=radio]')) continue;
      looked += 1;
      const box = element.getBoundingClientRect();
      for (const [name, frame] of systems) {
        const [l, t, r, b] = frame.map(value => value / devicePixelRatio);
        const left = Math.max(l, box.left), top = Math.max(t, box.top), right = Math.min(r, box.right), bottom = Math.min(b, box.bottom);
        if (right - left < 1 || bottom - top < 1) continue;
        // What has scrolled out of the page's view, or lies behind its buttons, is not seen there.
        const seen = document.elementFromPoint((left + right) / 2, (top + bottom) / 2);
        if (seen && (element.contains(seen) || seen.contains(element) && getComputedStyle(seen).overflow === 'visible')) found.push(`${element.textContent.trim().slice(0, 30) || element.getAttribute('aria-label')} under ${name}`);
      }
    }
    return { looked, found };
  }, frames);
  assert.ok(looked, 'there is something to look at');
  return found;
}
/** What reaches out of the page sideways, other than the wide parts of a question, which scroll. */
const cutOff = () => page(() => [...document.querySelectorAll('.TrainerPage *')].filter(element => !element.parentElement.closest('.Blocks__scroll, .Math__scroll, .Math__inline[data-wide], .PlanFigure__scroll, .TrainerSet__announcer'))
  .filter(element => element.getBoundingClientRect().right > innerWidth + 0.5).map(element => element.className || element.tagName));
/** How the learner gets about: `gestural` with a handle, or `threebutton` with a bar. */
const navigate = way => sh(`cmd overlay enable-exclusive --category com.android.internal.systemui.navbar.${way}`);
/** Nothing under the bars, the camera, the buttons or the gesture handle, held three ways. */
async function clear(what) {
  for (const [rotation, way] of [[0, 'portrait'], [1, 'landscape'], [3, 'landscape-turned']]) {
    turn(rotation);
    await sleep(1200);
    await shot(`${what}-${way}`);
    assert.ok(taken().navigationBars, `${what}, ${way}: the system has a bar`);
    assert.deepEqual(await under(), [], `${what}, ${way}`);
  }
  turn(0);
  await sleep(1200);
}

const checks = {
  /** An answer whose verdict was on screen is on the disk. One given a moment earlier is there, or its entry is. */
  async 'kill-after-check'() {
    // Long enough for 40 questions.
    await newSet(20);
    let count = 0;
    const seen = { verdict: 0, saved: 0, entry: 0 };
    for (let k = 0; k < 40; k += 1) {
      const { title } = await shown();
      if (!(await shown()).entry) await enter();
      const { entry, stem } = await shown();
      const { box: [l, t, r, b] } = await find('Check');
      const pid = phone.pid();
      if (k < 20) {
        // As soon as the page says right or wrong.
        const app = await connect();
        const told = app.evaluate(`new Promise(done => { new MutationObserver((_, all) => { if (document.querySelector('.TrainerVerdict')) { all.disconnect(); done(true); } }).observe(document.body, { childList: true, subtree: true }); })`);
        sh(`input tap ${(l + r) >> 1} ${(t + b) >> 1}`);
        await told;
        own(`kill -9 ${pid}`);
        app.close();
        seen.verdict += 1;
      } else {
        // As soon as the finger is up, and up to 95 ms later.
        sh(`input tap ${(l + r) >> 1} ${(t + b) >> 1}; sleep ${((k - 20) * 0.005).toFixed(3)}; run-as ${PACKAGE} kill -9 ${pid}`);
      }
      await until(() => phone.pid() !== pid, 'the app to be gone');
      const now = answers();
      const last = now[now.length - 1];
      if (now.length === count + 1) {
        assert.equal(last.given, entry);
        count += 1;
        if (k >= 20) seen.saved += 1;
      } else {
        assert.ok(k >= 20 && now.length === count, `an answer that was shown as checked is gone: ${title}`);
        assert.equal(draft().given, entry, 'the entry is kept where the answer is not');
        seen.entry += 1;
      }
      phone.launch();
      await until(async () => {
        // Opened while the system was still clearing up after the kill, the app may have gone down with it.
        if (phone.front() !== PACKAGE) phone.launch();
        const nodes = await phone.screen(), go = nodes.find(({ words }) => /^Continue/.test(words));
        if (go) touch(go);
        return go || nodes.some(({ words }) => /^Question/.test(words));
      }, 'the set', 40_000);
      await find(/^Question \d/);
      await settled();
      const back = await shown();
      if (now.length === count && seen.entry && back.title === title) assert.deepEqual([back.stem, back.entry], [stem, entry]);
      assert.equal(back.title, `Question ${count + 1}`);
    }
    console.log(`  ${JSON.stringify(seen)}`);
  },

  /** The system closed the app in the background. Coming back shows the same question with the entry, and Back does not leave the app. */
  async return() {
    await newSet();
    for (const kind of ['EditText', 'RadioButton']) {
      await reach(kind);
      await enter();
      const before = await shown();
      await closedBySystem();
      phone.launch();
      await find(before.title);
      await settled();
      assert.deepEqual(await shown(), before);
      await shot(`return-${kind}`);
      key('BACK');
      await find(/^Continue/);
      assert.equal(phone.front(), PACKAGE);
      await tap(/^Continue/);
      await find(before.title);
      assert.deepEqual(await shown(), before);
      await settled();
    }
    // A focus session comes back at its sheet.
    await session();
    const { title } = await shown();
    await closedBySystem();
    phone.launch();
    await find(/^Go on to/);
    assert.equal((await shown()).title, title);
    await shot('return-session');
  },

  /** With the system's keyboard open, the field, the correction and Check are all above it. */
  async keyboard() {
    await newSet();
    await reach('EditText');
    for (const [rotation, way] of [[0, 'portrait'], [1, 'landscape']]) {
      turn(rotation);
      await sleep(1200);
      touch((await phone.screen()).find(({ kind }) => kind === 'EditText'));
      await until(() => taken().ime, 'the keyboard');
      await sleep(600);
      await shot(`keyboard-${way}-open`);
      assert.deepEqual(await under(), [], `${way}, open`);
      sh('input text ab');
      await until(async () => (await shown()).entry === 'ab', 'the typed text');
      const low = rotation !== 0;
      assert.deepEqual(await inView(), low ? ['field'] : ['field', 'check'], `${way}, typing`);
      if (low) {
        // Beside the keyboard of a phone on its side there is room for the field alone. Check is a short way down the page.
        for (let k = 0; k < 2; k += 1) sh('input swipe 1800 340 1800 150 300');
        await sleep(700);
        assert.ok(taken().ime, 'scrolling leaves the keyboard open');
        await shot(`keyboard-${way}-check`);
      }
      assert.ok((await inView()).includes('check'), `${way}, Check`);
      await tap('Check');
      await until(async () => (await inView('.TrainerSet__problem')).includes('.TrainerSet__problem'), 'the correction');
      await sleep(600);
      await shot(`keyboard-${way}-correction`);
      assert.ok(taken().ime, 'the keyboard is still open');
      if (!low) assert.deepEqual(await inView(), ['field', 'check'], `${way}, corrected`);
      assert.deepEqual(await under(), [], `${way}, corrected`);
      key('DEL'); key('DEL');
      key('BACK');
      await until(() => !taken().ime, 'Back to close the keyboard alone');
      assert.match((await shown()).title, /^Question/);
    }
    turn(0);
    await sleep(1200);
    touch((await phone.screen()).find(({ kind }) => kind === 'EditText'));
    await until(() => taken().ime, 'the keyboard');
    sh('input text 3');
    key('ENTER');
    await find('Explanation');
    await until(() => !taken().ime, 'the keyboard to make room for the verdict');
    await sleep(600);
    await shot('keyboard-verdict');
  },

  /** Back by the gesture: a dialog, a page, a set, Start and out, each one step. The app stays alive. */
  async back() {
    await fresh();
    const swipe = () => sh('input swipe 2 1300 700 1300 120');
    /** The gesture held halfway: what the system would do shows behind the app. */
    const peek = async name => {
      sh('input motionevent DOWN 2 1300; input motionevent MOVE 120 1300; input motionevent MOVE 400 1300; input motionevent MOVE 600 1300');
      await shot(`back-${name}`);
      sh('input motionevent MOVE 300 1300; input motionevent MOVE 5 1300; input motionevent UP 5 1300');
      await sleep(800);
    };
    await tap('Skills');
    await tap(/^Understanding Social Engineering/);
    await find('Practise this skill');
    swipe();
    await find('Activity');
    swipe();
    await find(/^Start 5 minutes/);
    await tap('Sheets');
    await tap(/\d min$/);
    await find('Key idea');
    swipe();
    await find('Focus session');
    swipe();
    await find(/^Start 5 minutes/);

    await tap(/^Start 5 minutes/);
    await find('Question 1');
    await settled();
    await enter();
    if (taken().ime) { key('BACK'); await until(() => !taken().ime, 'the keyboard to close'); }
    await peek('in-set');
    assert.equal((await shown()).title, 'Question 1');
    // Where the log cannot be written, leaving asks first.
    own('chmod 500 trainer/own; chmod 400 trainer/own/*');
    await tap('Check');
    await find(/^This answer is not saved yet/);
    swipe();
    await find('Leave without saving?');
    await shot('back-dialog');
    swipe();
    await until(async () => !(await phone.screen()).some(({ words }) => words === 'Leave without saving?'), 'the dialog to close');
    assert.equal((await shown()).title, 'Question 1');
    own('chmod 700 trainer/own; chmod 600 trainer/own/*');
    await tap('Try again');
    await until(() => answers().length === 1, 'the answer to be saved');
    await sleep(300);
    swipe();
    await find(/^Continue, 1 done/);

    await tap('Settings');
    await sync();
    swipe();
    await find('Programs');
    swipe();
    await find(/^Continue, 1 done/);
    const pid = phone.pid();
    await peek('at-start');
    assert.equal(phone.front(), PACKAGE);
    swipe();
    await until(() => phone.front() !== PACKAGE, 'the home screen');
    await sleep(500);
    assert.equal(phone.pid(), pid);
    phone.launch();
    await find(/^Continue, 1 done/);
    assert.equal(phone.pid(), pid);
  },

  /** No words and no control under the bars, the camera, the gesture handle or the three buttons. */
  async insets() {
    for (const [mode, bar] of [['2', 'gestural'], ['0', 'threebutton']]) {
      navigate(bar);
      await until(() => sh('settings get secure navigation_mode').trim() === mode, bar);
      await sleep(1500);
      await fresh();
      await clear(`start-${bar}`);
      await tap(/^Start 5 minutes/);
      await find('Question 1');
      await settled();
      await reach('RadioButton');
      await clear(`question-${bar}`);
      await enter();
      await tap('Check');
      await find('Explanation');
      await clear(`verdict-${bar}`);
      await tap('Leave');
      for (const name of ['Skills', 'Settings']) { await tap(name); await clear(`${name.toLowerCase()}-${bar}`); }
      await sync();
      await clear(`sync-${bar}`);
      await tap('Sheets');
      await clear(`sheets-${bar}`);
      await tap(/\d min$/);
      await find('Key idea');
      await clear(`sheet-${bar}`);
      await tap('Back');
      await tap('Focus session');
      await clear(`session-setup-${bar}`);
      await tap(/^Start \d+ minutes/);
      await find(/^Go on to/);
      await clear(`session-${bar}`);
    }
  },

  /** Turning, half of the screen and text at 200% keep the question and the entry. */
  async shapes() {
    await newSet();
    for (const kind of ['EditText', 'RadioButton']) {
      await reach(kind);
      await enter();
      if (taken().ime) { key('BACK'); await until(() => !taken().ime, 'the keyboard to close'); }
      const before = await shown(), pid = phone.pid();
      const same = async (what, picture) => {
        await sleep(1500);
        await shot(`${picture}-${kind}`);
        assert.deepEqual(await shown(), before, what);
        assert.equal(phone.pid(), pid, what);
        assert.deepEqual(await under(), [], what);
        assert.deepEqual(await cutOff(), [], what);
      };
      for (const rotation of [1, 3, 0]) { turn(rotation); await same(`turned ${rotation}`, `turned-${rotation}`); }

      const task = /mTaskId=(\d+)/.exec(sh(`dumpsys activity ${PACKAGE}`))?.[1] ?? /Task\{\w+ #(\d+) [^}]*practice/.exec(sh('dumpsys activity activities'))[1];
      sh('am start -a android.settings.SETTINGS');
      await sleep(1000);
      sh(`dumpsys activity service SystemUIService WMShell splitscreen moveToSideStage ${task} 1`);
      await sleep(1500);
      const height = await page(() => innerHeight * devicePixelRatio);
      assert.ok(height < 1500, `half of the screen, ${height}`);
      await same('half of the screen', 'split');
      sh(`dumpsys activity service SystemUIService WMShell splitscreen exitSplitScreen ${task}`);
      await sleep(1000);
      phone.launch();

      sh('settings put system font_scale 2.0');
      await same('text at 200%', 'large');
      for (const [button] of [['Check'], ['Leave'], ['I don’t know']]) await find(button);
      turn(1);
      await same('text at 200%, turned', 'large-turned');
      turn(0);
      sh('settings put system font_scale 1.0');
      await same('text at 100% again', 'plain');
      await tap('Check');
      await find('Explanation');
      await settled();
      await tap(/^(Next|Finish)$/);
      await find(/^Question/);
      await settled();
    }
  },

  /** The screen is kept on at a question, a sheet and a session, and nowhere else. */
  async awake() {
    const on = () => /practice[^\n]*MainActivity[\s\S]*?fl=([^\n]*)/.exec(sh('dumpsys window windows'))[1].includes('KEEP_SCREEN_ON');
    await fresh();
    assert.equal(on(), false, 'at Start');
    await tap(/^Start 5 minutes/);
    await find('Question 1');
    await until(on, 'the screen to be kept on');
    key('HOME');
    await sleep(800);
    phone.launch();
    await until(on, 'the screen to be kept on after coming back');
    await tap('Leave');
    await find(/^Continue/);
    await until(() => !on(), 'the screen to be let go');
    await tap('Skills');
    await find('Activity');
    assert.equal(on(), false, 'at Skills');
    await tap('Sheets');
    await find('Focus session');
    assert.equal(on(), false, 'at the list of sheets');
    await tap(/\d min$/);
    await find('Key idea');
    await until(on, 'the screen to be kept on at a sheet');
    await tap('Back');
    await find('Focus session');
    await until(() => !on(), 'the screen to be let go');
    await tap('Focus session');
    await tap(/^Start \d+ minutes/);
    await find(/^Go on to/);
    await until(on, 'the screen to be kept on in a session');
  },

  /** What a screen reader reads at a question, in its order: the system's tree, which TalkBack goes through. */
  async order() {
    await newSet();
    // Formulas are read in words, which are not those on screen. Not every question has its stem in that place.
    await reach('RadioButton', () => page(() => !!document.querySelector('.TrainerQuestion > :is(.Blocks, .PlanBlocks)') && !document.querySelector('.TrainerQuestion math')));
    const read = async () => (await phone.screen()).filter(node => node.app === PACKAGE && node.words).map(node => `${node.kind}${node.checked ? ' (chosen)' : ''}: ${node.words}`);
    const inOrder = (all, wanted) => { let at = -1; for (const words of wanted) { at = all.findIndex((line, k) => k > at && line.includes(words)); assert.ok(at >= 0, `${words} in its place in\n${all.join('\n')}`); } };
    const { stem, options } = await page(() => ({ stem: document.querySelector('.TrainerQuestion > :is(.Blocks, .PlanBlocks)').textContent.trim().slice(0, 40), options: [...document.querySelectorAll('.TrainerChoice__text')].map(element => element.textContent.trim().slice(0, 40)) }));
    const asked = await read();
    inOrder(asked, ['Question', stem, ...options, 'I don’t know', 'Check']);
    // The first option that is wrong, so that its feedback is there to be read.
    await enter();
    await tap('Check');
    await find('Explanation');
    const told = await read();
    const word = told.some(line => line.endsWith(': Wrong')) ? 'Wrong' : 'Right';
    inOrder(told, [stem, options[0], word, 'Explanation', 'Skill:', 'Next']);
    console.log([...asked, '---', ...told].map(line => `    ${line}`).join('\n'));
  },

  /** From the icon to a Start that can be used, as Android logs it for the call `ready`, with nothing of the app in memory. */
  async start() {
    await fresh();
    const times = [];
    for (let k = 0; k < 7; k += 1) {
      phone.stop();
      sh('logcat -c');
      await sleep(1500);
      phone.launch();
      const line = await until(() => /Fully drawn dev\.apcyprep\.practice\/\.MainActivity: \+(?:(\d+)s)?(\d+)ms/.exec(sh('logcat -d -s ActivityTaskManager')), 'the time in the log', 30_000);
      times.push(Number(line[1] ?? 0) * 1000 + Number(line[2]));
      await find(/^Start 5 minutes/);
    }
    times.sort((a, b) => a - b);
    console.log(`  cold start: median ${times[3]} ms, all ${times.join(' ')}, load ${loadavg().map(load => load.toFixed(1)).join(' ')}`);
    assert.ok(times[3] < 3000);
  },

  /** The system's picker from the Sync page, then the engine's own passes over the folder, with another device in it. */
  async sync() {
    const folder = '/sdcard/Documents/apcy-sync', OTHER = 'b2b2b2b2b2b2b2b2';
    sh(`rm -rf ${folder}; mkdir -p ${folder}`);
    await newSet();
    await reach('RadioButton');
    await enter();
    await tap('Check');
    await find('Explanation');
    const mine = records(), { dev } = mine[0];
    await tap('Leave');
    await tap('Settings');
    await tap(/^Sync/);
    await tap('Choose folder');
    await until(() => phone.front() !== PACKAGE, 'the picker');
    await shot('sync-picker');
    await choose(['Documents', 'apcy-sync']);
    await find(/^Last check of the folder/);
    await until(() => sh(`cat ${folder}/v1/${dev}/*.jsonl 2>/dev/null || true`).split('\n').filter(Boolean).length === mine.length, 'every record in the folder');
    assert.deepEqual(sh(`cat ${folder}/v1/${dev}/*.jsonl`).split('\n').filter(Boolean).map(line => JSON.parse(line)), records());
    await shot('sync-ready');

    // What Syncthing would bring from a laptop: the same questions, answered there.
    const theirs = [{ type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, ...mine.filter(({ type }) => type !== 'device')]
      .map((record, k) => ({ ...record, v: 1, id: (0xb200 + k).toString(16).padStart(32, '0'), dev: OTHER, seq: k + 1, t: mine[0].t - 60_000 + k, ...record.set && { set: record.set.replace(/^.{8}/, 'b2b2b2b2') } }));
    const month = new Date(theirs[0].t).toISOString().slice(0, 7);
    const app = await connect();
    app.sh(`mkdir -p ${folder}/v1/${OTHER}`);
    app.sh(`cat > ${folder}/v1/${OTHER}/${month}.jsonl`, theirs.map(record => `${JSON.stringify(record)}\n`).join(''));
    app.close();
    // The next pass is within a minute, while the page is open.
    await find(/^Laptop/, { within: 90_000 });
    await shot('sync-other-device');
    assert.equal(own(`cat trainer/seen/${OTHER}.jsonl`).split('\n').filter(Boolean).length, theirs.length);

    // An answer given now goes out as the app is hidden, without waiting for the next pass.
    await tap('Start');
    await tap(/^Continue/);
    await find(/^Question/);
    await settled();
    // Leave was tapped with the verdict on screen, and that is where the set goes on.
    await tap('Next');
    await settled();
    await tap('I don’t know');
    await find('Explanation');
    key('HOME');
    await until(() => sh(`cat ${folder}/v1/${dev}/*.jsonl`).split('\n').filter(line => line.includes('"answer"')).length === answers().length, 'the last answer in the folder', 4000);

    // The grant and the folder are still there after the system has closed the app.
    await until(() => { sh(`am kill ${PACKAGE}`); return !phone.pid(); }, 'the system to close the app');
    phone.launch();
    await find(/^Question/);
    await tap('Leave');
    await tap('Settings');
    await find(/^Sync.*(Up to date|Writing)|^Sync$/);
    await shot('sync-after-restart');
    sh(`rm -rf ${folder}`);
  },
};

/** The field, Check and other parts that are wholly above the keyboard and in the page's view. */
const inView = (...more) => page((...others) => {
  const view = document.querySelector('.TrainerPage').getBoundingClientRect();
  return [['field', '.TrainerEntry__field'], ['check', '.TrainerButton--primary'], ...others.map(at => [at, at])].filter(([, at]) => {
    const box = document.querySelector(at)?.getBoundingClientRect();
    return box && box.height > 0 && box.top >= view.top - 1 && box.bottom <= Math.min(view.bottom, innerHeight) + 1;
  }).map(([name]) => name);
}, ...more);

/** Through the folders of the system's picker, and yes to its question. */
async function choose(folders) {
  let nodes = await phone.screen();
  if (!nodes.some(({ words }) => words === folders[0])) { console.log(nodes.map(({ words, kind }) => `${kind}:${words}`).filter(line => !line.endsWith(':')).join(' | ')); }
  for (const name of folders) { await tap(name); await sleep(800); }
  await tap(/^use this folder$/i);
  await tap(/^allow$/i);
  await until(() => phone.front() === PACKAGE, 'the app');
}

const wanted = only.length ? only : Object.keys(checks);
const bars = sh('settings get secure navigation_mode').trim();
const keep = ['secure show_ime_with_hard_keyboard', 'system font_scale', 'system accelerometer_rotation', 'system user_rotation'].map(name => [name, sh(`settings get ${name}`).trim()]);
let failed = 0;
try {
  sh('settings put secure show_ime_with_hard_keyboard 1');
  for (const name of wanted) {
    if (!checks[name]) throw new Error(`no check ${name}: ${Object.keys(checks).join(' ')}`);
    try {
      navigate('gestural');
      await checks[name]();
      console.log(`PASS ${name} (load ${loadavg()[0].toFixed(0)})`);
    } catch (error) {
      failed += 1;
      console.log(`FAIL ${name}: ${error.stack}`);
      await shot(`failed-${name}`).catch(() => {});
    }
  }
} finally {
  for (const [name, value] of keep) sh(value === 'null' ? `settings delete ${name}` : `settings put ${name} ${value}`);
  navigate(['threebutton', 'twobutton', 'gestural'][bars]);
}
process.exit(failed ? 1 : 0);
