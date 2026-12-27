// The phone app as a learner has it. Its pages are native and are found by their words in the system's accessibility
// tree. The question is a web page and is looked at through the web view's debugging port, which an emulator of the kind
// userdebug opens for every app, a release build too. Every touch and every key is the system's.
import { connect } from '../scripts/android/folder-cases.mjs';
import { PACKAGE, sleep } from './device.mjs';
import { filled, like, text } from './words.mjs';
import { entryFor } from './year.mjs';

/** The names that the drivers have for the tabs and the pages of Settings, and their words. */
const TAB = { Practice: text.practice, Skills: text.skills, Progress: text.progress }, SETTINGS = text.settings, SYNC = text.sync;
export const TABS = Object.keys(TAB);
/** Longer than the time in which a tap is taken for a slip. */
const SETTLED = 450;
const middle = ([left, top, right, bottom]) => [(left + right) >> 1, (top + bottom) >> 1];

/** What the document says of itself, in CSS pixels. Runs in the page. */
const LOOK = `(() => {
  const box = node => { const { left, top, right, bottom } = node.getBoundingClientRect(); return [left, top, right, bottom]; };
  // The page that a swipe has sent away stays for a moment as a picture of itself.
  const page = [...document.querySelectorAll('.PhoneDoc')].find(node => !node.closest('.PhoneGhost')) ?? document.createElement('div');
  const button = where => { const found = page.querySelector(where); return found ? box(found) : null; };
  const field = page.querySelector('.PhoneEntry__field');
  const options = [...page.querySelectorAll('.PhoneChoice')].map(node => ({ id: node.dataset.option, box: box(node.querySelector('.PhoneChoice__text')), chosen: node.classList.contains('PhoneChoice--chosen'), struck: node.classList.contains('PhoneChoice--struck') }));
  const first = page.querySelector('.PhoneChoice__text');
  return { item: field ? field.id.replace(/-answer$/, '') : first ? first.id.replace(/-option-[^-]+--text$/, '') : null, options, field: field ? box(field) : null,
    typed: field ? field.value : null, told: !!page.querySelector('section.PhoneDoc__explanation'), reading: !!page.querySelector('.PhoneDoc__kicker'),
    check: button('.PhoneChoice__check:not(.PhoneChoice__check--gone), .PhoneEntry [type=submit]'), next: button('.PhoneDoc__end .PhoneButton:last-child:not([aria-disabled=true])') };
})()`;

/** `bank`: the compiled bank of the build, from `openBank`, for answers that are to be right or wrong. */
export function openApp(phone, { bank = null, serial = process.env.ANDROID_SERIAL } = {}) {
  const { sh } = phone;
  let page = null, origin = null;
  const drop = () => { page?.close(); page = null; origin = null; };

  async function evaluate(expression) {
    for (let left = 3; ; left -= 1) {
      try { page ??= await connect(serial); return await page.evaluate(expression); } catch (error) {
        try { drop(); } catch { page = null; }
        if (!left) throw error;
        await sleep(400);
      }
    }
  }

  /** What is on screen of the app, in reading order. */
  const nodes = async () => (await phone.screen()).filter(({ app }) => app === PACKAGE);
  const words = async () => (await nodes()).map(node => node.words).filter(Boolean);
  const has = (all, wanted, kind) => all.find(node => (typeof wanted === 'string' ? node.words === wanted : wanted.test(node.words)) && (!kind || node.kind === kind));

  /** A tab, and not a button of the page with the same word: the lowest of them. */
  const tab = (all, name) => all.filter(({ words }) => words === TAB[name]).sort((a, b) => b.box[1] - a.box[1])[0];

  /** Which page it is, by what only that page has. */
  function place(all) {
    if (!all.length) return 'elsewhere';
    if (has(all, text.leave_unsaved)) return 'unsaved';
    if (has(all, like('run_step'))) return 'first run';
    if (all.some(({ kind }) => kind === 'WebView')) return 'question';
    if (has(all, text.dont_know) && has(all, like('flag', 'unflag'))) return 'menu';
    if (TABS.every(name => has(all, TAB[name]))) return has(all, SETTINGS) ? 'Practice' : has(all, text.search) || has(all, text.clear_selection) ? 'Skills' : 'Progress';
    for (const [title, name] of [[SETTINGS, 'Settings'], [SYNC, 'Sync'], [text.run_folder, 'Sync'], [text.summary, 'Result'], [text.level, 'Your level']]) if (has(all, title)) return name;
    if (has(all, /^Question \d+ of \d+$/)) return 'question';
    return has(all, text.back) ? 'another page' : 'nothing yet';
  }
  async function until(test, what, within = 20_000) {
    for (const end = Date.now() + within; ;) {
      const value = await test();
      if (value) return value;
      if (Date.now() > end) throw new Error(`waiting for ${what}, there is: ${(await words()).join(' | ')}`);
      await sleep(100);
    }
  }
  const at = async (name, within) => until(async () => { const all = await nodes(); return place(all) === name && all; }, `the page ${name}`, within);

  /** Scrolls the page until a node with those words is clear of the bars, and gives it. */
  async function reveal(wanted, { kind, turns = 12 } = {}) {
    origin = null;
    let before = '';
    for (let left = turns, way = 1; left; left -= 1) {
      const all = await nodes(), [, , width, height] = all[0].box;
      const found = all.find(node => (typeof wanted === 'string' ? node.words === wanted : wanted.test(node.words)) && (!kind || node.kind === kind) && node.box[1] > 270 && node.box[3] < height - 110);
      if (found) return found;
      // At one end of the page the other way is tried.
      const now = JSON.stringify(all.map(node => [node.words, node.box]));
      if (now === before) way = -way;
      before = now;
      const [low, high] = [Math.round(height * 0.75), Math.round(height * 0.35)];
      sh(`input swipe ${width >> 1} ${way > 0 ? low : high} ${width >> 1} ${way > 0 ? high : low} 400`);
      await sleep(700);
    }
    throw new Error(`not on this page: ${wanted}`);
  }
  const press = async (wanted, options) => { const node = await reveal(wanted, options); phone.touch(node); await sleep(600); return node; };

  /** To a tab, to Settings or to Sync, from anywhere but the first run. */
  async function go(name) {
    // The document may still hold a question under a native page.
    origin = null;
    for (let left = 12; left; left -= 1) {
      const all = await nodes(), here = place(all);
      if (here === name) return all;
      if (here === 'first run') throw new Error('the first run is not over');
      if (here === 'unsaved') throw new Error('an answer is not saved');
      if (here === 'nothing yet' || here === 'elsewhere') { if (here === 'elsewhere' && phone.front() !== PACKAGE) phone.launch(); await sleep(500); continue; }
      if (here === 'Settings' && name === 'Sync') { await press(SYNC); continue; }
      const want = name === 'Sync' || name === 'Settings' ? 'Settings' : name;
      if (TABS.includes(here)) phone.touch(want === 'Settings' && here === 'Practice' ? has(all, SETTINGS) : tab(all, want === 'Settings' ? 'Practice' : want));
      else phone.key('BACK');
      await sleep(700);
    }
    throw new Error(`no way to ${name}, there is: ${(await words()).join(' | ')}`);
  }

  // ---- The question ------------------------------------------------------------------------------------------------------

  /** The open question as the app keeps it: its set, its item and what is entered. Null without one. */
  const draft = () => JSON.parse(phone.own('cat trainer/draft.json 2>/dev/null || true') || 'null');
  /** The document as it is now, with boxes in pixels of the screen, or null away from it. Only the tree knows whether it is in front. */
  async function look() {
    if (!origin) {
      const web = (await nodes()).find(({ kind }) => kind === 'WebView');
      if (!web) return null;
      origin = { box: web.box, scale: await evaluate('devicePixelRatio') };
    }
    const { box: [left, top], scale } = origin, seen = await evaluate(LOOK);
    const placed = box => box && [left + box[0] * scale, top + box[1] * scale, left + box[2] * scale, top + box[3] * scale].map(Math.round);
    return { ...seen, field: placed(seen.field), check: placed(seen.check), next: placed(seen.next), options: seen.options.map(option => ({ ...option, box: placed(option.box) })) };
  }
  const size = () => { const [, width, height] = /(\d+)x(\d+)/.exec(sh('wm size').split('\n').filter(Boolean).at(-1)).map(Number); return { width, height }; };
  let screen = null;
  /** The part of the screen where a finger reaches the document. */
  const view = () => { screen ??= size(); return { top: 330, bottom: screen.height - 90, ...screen }; };

  /** Touches the part of the document that `of` finds in what `look` gives, after scrolling to it. `then`: a command for the moment the finger is up. */
  async function touch(of, then = '') {
    for (let left = 14; left; left -= 1) {
      const seen = await look(), box = seen && of(seen);
      if (!box) return false;
      const { top, bottom, height } = view(), [x, y] = middle(box);
      if (y > top && y < bottom) { sh(`input tap ${x} ${y}${then && `; ${then}`}`); return true; }
      await scroll(Math.max(-0.45, Math.min(0.45, y / height - 0.5)));
    }
    throw new Error('a part of the question did not come into view');
  }
  const onScreen = box => { const { top, bottom } = view(), [, y] = middle(box); return y > top && y < bottom; };

  /** Up or down the document by a part of the screen, slowly at its end, so that it does not fly on. */
  async function scroll(part) {
    const { width, height } = view(), from = Math.round(height * (0.5 + part / 2));
    sh(`input swipe ${width >> 1} ${from} ${width >> 1} ${Math.round(from - part * height)} 500`);
    await sleep(400);
  }
  /** On from a verdict or a piece to read: its button, or the swipe to the left where that is not in view. */
  async function goOn(seen) {
    await sleep(SETTLED);
    if (seen.next && onScreen(seen.next)) { const [x, y] = middle(seen.next); sh(`input tap ${x} ${y}`); } else {
      const { width, height } = view();
      sh(`input swipe ${Math.round(width * 0.85)} ${height >> 1} ${Math.round(width * 0.2)} ${height >> 1} 120`);
      await sleep(300);
      const after = await look();
      if (after?.item === seen.item && after?.told) await touch(({ next }) => next);
    }
    await sleep(250);
  }
  /** From anywhere to a question that waits for its answer. A set that has ended gives way to the next. */
  async function toQuestion() {
    let told = null;
    for (const end = Date.now() + 60_000; Date.now() < end;) {
      const seen = await look();
      if (seen && !seen.told && (seen.options.length || seen.field && seen.check)) { await sleep(SETTLED); return seen; }
      if (seen?.told || seen?.reading) {
        const page = `${seen.item} ${seen.reading}`;
        if (told !== page) { told = page; await goOn(seen); continue; }
      }
      told = null;
      const all = await nodes(), here = place(all);
      if (here === 'question' || here === 'nothing yet') { origin = null; await sleep(400); continue; }
      origin = null;
      if (here === 'Practice') phone.touch(await reveal(like('start', 'resume')));
      else if (here === 'Result' || here === 'Your level') phone.touch(await reveal(like('done', 'start')));
      else if (here === 'menu') phone.key('BACK');
      else await go('Practice');
      await sleep(900);
    }
    throw new Error(`no question, there is: ${(await words()).join(' | ')}`);
  }
  const verdict = async within => until(async () => { const seen = await look(); return seen?.told && seen; }, 'the verdict', within);

  /** Chooses or types `entry` at the question on screen, which was just `seen`, and leaves it unchecked. */
  async function enter(entry, seen) {
    seen ??= await look();
    const { options, item, field, typed } = seen;
    if (options.length) {
      if (options.find(({ id }) => id === entry)?.chosen) return entry;
      await touch(seen => seen.options.find(({ id }) => id === entry).box);
      await until(async () => (await look()).options.find(({ id }) => id === entry)?.chosen, `the answer ${entry} of ${item} to be chosen`);
      return entry;
    }
    if (onScreen(field)) sh(`input tap ${middle(field).join(' ')}`); else await touch(now => now.field);
    await sleep(350);
    // The empty field is read by its placeholder.
    if (typed && typed !== 'Your answer') sh(`input keyevent KEYCODE_MOVE_END ${'KEYCODE_DEL '.repeat(typed.length)}`);
    sh(`input text '${entry.replaceAll("'", "'\\''").replaceAll(' ', '%s')}'`);
    return entry;
  }
  /** Strikes a choice of the question on screen out, or brings it back, by a swipe across it. */
  async function strike(entry) {
    const of = seen => seen.options.find(({ id }) => id === entry), was = of(await look()).struck;
    await until(async () => {
      const { box } = of(await look()), { width } = view(), [, y] = middle(box);
      if (!onScreen(box)) { await scroll(0.25); return false; }
      sh(`input swipe ${width * 0.3 | 0} ${y} ${width * 0.75 | 0} ${y} 200`);
      await sleep(500);
      return of(await look()).struck !== was;
    }, `the choice ${entry} to be struck`);
  }
  /** Checks what is entered: a second tap on the chosen answer, or the button beside the field. */
  async function check(then) {
    const seen = await look();
    if (seen.options.length) { await sleep(SETTLED); await touch(({ options }) => options.find(({ chosen }) => chosen)?.box, then); } else await touch(now => now.check, then);
  }
  let menu = null;
  /** "I don't know", in the menu of the question's page. */
  async function pass() {
    if (!menu) {
      const more = await phone.tap(text.more);
      await sleep(500);
      const entry = await phone.find(text.dont_know);
      menu = [middle(more.box), middle(entry.box)];
      phone.touch(entry);
      return;
    }
    // Both stand where they stood the last time.
    const [[x, y], [across, down]] = menu;
    sh(`input tap ${x} ${y}; sleep 0.45; input tap ${across} ${down}`);
  }
  /** One answer of the kind wanted, `right`, `wrong` or `unknown`. Leaves the verdict on screen and gives the question's id. */
  async function answer(kind) {
    const seen = await toQuestion(), { item } = seen;
    for (let left = 3; ; left -= 1) {
      if (kind === 'unknown') await pass();
      else {
        const question = bank?.item(item);
        if (!question) throw new Error(`the bank has no question ${item}`);
        await enter(entryFor(question, kind === 'right'), left === 3 ? seen : undefined);
        if (seen.field) phone.key('ENTER'); else await check();
      }
      try {
        await verdict(left ? 6000 : 15_000);
        return item;
      } catch (error) {
        // A touch that came while something moved. The menu may still be open.
        if (!left) throw error;
        menu = null;
        if (place(await nodes()) === 'menu') phone.key('BACK');
        await sleep(500);
      }
    }
  }

  // ---- Pages by name -----------------------------------------------------------------------------------------------------

  /** What a new learner is asked, answered in the shortest way. Ends at the first question, or at Sync with `folder`. */
  async function firstRun({ programs = ['Math', 'Calculus BC'], folder = false } = {}) {
    await at('first run', 60_000);
    if (folder) { await press(text.run_computer); return; }
    for (const name of programs) await phone.tap(name);
    await phone.tap(text.run_next);
    await phone.find(text.run_when);
    await sleep(400);
    await phone.tap(text.run_next);
    await phone.find(text.run_where);
    await sleep(400);
    await phone.tap(text.run_start);
    await until(look, 'the first question');
  }
  /** 'Next up', or a number of minutes. */
  async function length(name) {
    await go('Practice');
    await phone.tap(typeof name === 'number' ? filled('minutes', name) : text.next_up);
    await sleep(700);
  }
  /** Through the folders of the system's picker, which opens at `button`, and yes to its question. */
  async function chooseFolder(folders, button = text.choose_folder) {
    // It opens where it was left, unless it is new.
    sh('pm clear com.android.documentsui');
    await press(button);
    await until(() => phone.front() !== PACKAGE, 'the folder picker');
    for (const name of folders) { await phone.tap(name); await sleep(800); }
    await phone.tap(/^use this folder$/i);
    await phone.tap(/^allow$/i);
    await until(() => phone.front() === PACKAGE, 'the app');
  }
  /** Every tile of the grid of skills: its title, and what is said of it. */
  async function skills() {
    await go('Skills');
    const found = new Map(), { width, height } = view();
    sh(`input swipe ${width >> 1} ${height * 0.4 | 0} ${width >> 1} ${height * 0.8 | 0} 80; input swipe ${width >> 1} ${height * 0.4 | 0} ${width >> 1} ${height * 0.8 | 0} 80`);
    await sleep(1500);
    for (let same = 0; same < 2;) {
      const before = found.size;
      for (const { words: title, said } of await nodes()) if (said.startsWith(`${title}, `)) found.set(title, said.slice(title.length + 2));
      same = found.size === before ? same + 1 : 0;
      sh(`input swipe ${width >> 1} ${height * 0.78 | 0} ${width >> 1} ${height * 0.3 | 0} 500`);
      await sleep(700);
    }
    return Object.fromEntries([...found].sort());
  }

  return {
    evaluate, nodes, words, draft, place, at, until, reveal, press, go, look, touch, toQuestion, goOn, enter, strike, check, pass, verdict, answer, firstRun, length, chooseFolder, skills, close: drop,
    /** After the app was closed or the screen turned: nothing that was measured holds. */
    forget() { drop(); screen = null; menu = null; },
  };
}
