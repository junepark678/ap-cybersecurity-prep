// The phone app as a learner has it. Its pages are native and are found by their words in the system's accessibility
// tree. The question is a web page: a build that can be debugged is asked for it through its debugging port, which takes
// a moment; a release build is read from the same tree, which takes two seconds. Every touch and every key is the
// system's on both.
import { connect } from '../scripts/android/folder-cases.mjs';
import { PACKAGE, sleep } from './device.mjs';
import { entryFor, optionOrder } from './year.mjs';

export const TABS = ['Practice', 'Skills', 'Progress'];
/** Longer than the time in which a tap is taken for a slip. */
const SETTLED = 450;
const middle = ([left, top, right, bottom]) => [(left + right) >> 1, (top + bottom) >> 1];
const inside = (box, { box: [left, top, right, bottom] }) => { const [x, y] = middle(box); return x > left && x < right && y > top && y < bottom; };

/** What the document says of itself, in CSS pixels. Runs in the page. */
const LOOK = `(() => {
  const box = node => { const { left, top, right, bottom } = node.getBoundingClientRect(); return [left, top, right, bottom]; };
  const button = words => { const found = [...document.querySelectorAll('.PhoneButton')].find(node => words.test(node.textContent.trim()) && !node.closest('[aria-hidden=true]')); return found ? box(found) : null; };
  const field = document.querySelector('.PhoneEntry__field');
  const options = [...document.querySelectorAll('.PhoneChoice')].map(node => ({ id: node.dataset.option, box: box(node.querySelector('.PhoneChoice__text')), chosen: node.classList.contains('PhoneChoice--chosen') }));
  const [first] = document.querySelectorAll('.PhoneChoice__text');
  return { item: field ? field.id.replace(/-answer$/, '') : first ? first.id.replace(/-option-[^-]+--text$/, '') : null, options, field: field ? box(field) : null,
    typed: field ? field.value : null, told: !!document.querySelector('section.PhoneDoc__explanation'), reading: !!document.querySelector('.PhoneDoc__kicker'),
    check: button(/^Check$/), next: button(/^(Next|Done|Next question)$/), again: button(/^Try again$/) };
})()`;

/**
 * `inspect`: the build can be debugged. `bank`: the compiled bank of the build, from `openBank`, for answers that are
 * to be right or wrong.
 */
export function openApp(phone, { inspect = false, bank = null, serial = process.env.ANDROID_SERIAL } = {}) {
  const { sh } = phone;
  let page = null, origin = null;
  /** A verdict is on screen, as far as is known without looking. */
  let over = false;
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

  /** Which page it is, by what only that page has. */
  function place(all) {
    if (!all.length) return 'elsewhere';
    if (has(all, 'Leave without saving?')) return 'unsaved';
    if (has(all, /^Step \d of \d$/)) return 'first run';
    if (all.some(({ kind }) => kind === 'WebView')) return 'question';
    if (has(all, 'I don’t know') && has(all, /^(Flag|Remove flag)$/)) return 'menu';
    if (TABS.every(name => has(all, name))) return has(all, 'Settings') ? 'Practice' : has(all, 'Search') || has(all, 'Clear selection') ? 'Skills' : 'Progress';
    for (const [title, name] of [['Settings', 'Settings'], ['Sync', 'Sync'], ['Use this folder?', 'Sync'], ['Result', 'Result'], ['Your level', 'Your level']]) if (has(all, title)) return name;
    if (has(all, /^Question \d+ of \d+$/)) return 'question';
    return has(all, 'Back') ? 'another page' : 'nothing yet';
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
    over = false;
    for (let left = 12; left; left -= 1) {
      const all = await nodes(), here = place(all);
      if (here === name) return all;
      if (here === 'first run') throw new Error('the first run is not over');
      if (here === 'unsaved') throw new Error('an answer is not saved');
      if (here === 'nothing yet' || here === 'elsewhere') { if (here === 'elsewhere' && phone.front() !== PACKAGE) phone.launch(); await sleep(500); continue; }
      if (here === 'Settings' && name === 'Sync') { await press('Sync'); continue; }
      const want = name === 'Sync' || name === 'Settings' ? 'Settings' : name;
      if (TABS.includes(here)) phone.touch(has(all, want === 'Settings' && here !== 'Practice' ? 'Practice' : want));
      else phone.key('BACK');
      await sleep(700);
    }
    throw new Error(`no way to ${name}, there is: ${(await words()).join(' | ')}`);
  }

  // ---- The question ------------------------------------------------------------------------------------------------------

  const draft = () => JSON.parse(phone.own('cat trainer/draft.json') || 'null');
  /** How many answers the phone's own log holds: a verdict is shown once its answer is there. */
  const saved = () => Number(phone.own('cat trainer/own/*.jsonl 2>/dev/null | grep -c \'"type":"answer"\' || true'));
  /** The same as LOOK, out of the accessibility tree and in pixels of the screen. */
  function read(all) {
    const web = all.find(({ kind }) => kind === 'WebView');
    if (!web) return null;
    const within = all.filter(node => node !== web && inside(node.box, web));
    const button = pattern => within.find(({ kind, words }) => kind === 'Button' && pattern.test(words))?.box ?? null;
    // Of an answer to choose the tree has the words alone, and not whose they are. `chooseUnseen` finds that out.
    const field = within.find(({ id }) => /-answer$/.test(id)), radios = within.filter(({ kind }) => kind === 'RadioButton');
    const next = button(/^(Next|Done|Next question)$/), check = button(/^Check$/);
    // Nor does it say which one is chosen, but that one has the button in it.
    const chosen = check ? radios.findLastIndex(({ box }) => box[1] < check[3]) : -1;
    return {
      item: field ? field.id.replace(/-answer$/, '') : null, options: radios.map(({ box, words }, k) => ({ id: null, box, chosen: k === chosen, words })),
      field: field?.box ?? null, typed: field?.words ?? null, reading: !!has(within, 'Read first'), check, next, again: button(/^Try again$/),
      told: !check && !has(within, 'Read first') && (!!next || within.some(({ id }) => /-option-[^-]+--said$/.test(id))),
    };
  }
  /** The document as it is now, with boxes in pixels of the screen, or null away from it. Only the tree knows whether it is in front. */
  async function look() {
    if (!inspect) return read(await nodes());
    if (!origin) {
      const web = (await nodes()).find(({ kind }) => kind === 'WebView');
      if (!web) return null;
      origin = { box: web.box, scale: await evaluate('devicePixelRatio') };
    }
    const { box: [left, top], scale } = origin, seen = await evaluate(LOOK);
    const placed = box => box && [left + box[0] * scale, top + box[1] * scale, left + box[2] * scale, top + box[3] * scale].map(Math.round);
    return { ...seen, field: placed(seen.field), check: placed(seen.check), next: placed(seen.next), again: placed(seen.again), options: seen.options.map(option => ({ ...option, box: placed(option.box) })) };
  }
  const size = () => { const [, width, height] = /(\d+)x(\d+)/.exec(sh('wm size').split('\n').filter(Boolean).at(-1)).map(Number); return { width, height }; };
  let screen = null;
  /** The part of the screen where a finger reaches the document. */
  const view = () => { screen ??= size(); return { top: 330, bottom: screen.height - 90, ...screen }; };

  /** Touches the part of the document that `of` finds in what `look` gives, after scrolling to it. */
  async function touch(of) {
    for (let left = 14; left; left -= 1) {
      const seen = await look(), box = seen && of(seen);
      if (!box) return false;
      const { top, bottom, height } = view(), [x, y] = middle(box);
      if (y > top && y < bottom) { sh(`input tap ${x} ${y}`); return true; }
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
  const swipeOn = () => { const { width, height } = view(); sh(`input swipe ${Math.round(width * 0.85)} ${height >> 1} ${Math.round(width * 0.2)} ${height >> 1} 120`); };
  /** On from a verdict or a piece to read: its button, or the swipe to the left where that is not in view. */
  async function goOn(seen) {
    await sleep(SETTLED);
    if (seen.next && onScreen(seen.next)) { const [x, y] = middle(seen.next); sh(`input tap ${x} ${y}`); } else {
      swipeOn();
      await sleep(300);
      const after = await look();
      if (after?.item === seen.item && after?.told) await touch(({ next }) => next);
    }
    await sleep(250);
  }
  /** From anywhere to a question that waits for its answer. A set that has ended gives way to the next. */
  async function toQuestion() {
    let told = null, down = 0;
    if (over) { over = false; await sleep(SETTLED); swipeOn(); await sleep(600); }
    for (const end = Date.now() + 60_000; Date.now() < end;) {
      const seen = await look();
      if (seen && !seen.told && (seen.options.length || seen.field && seen.check)) { await sleep(inspect ? SETTLED : 0); return seen; }
      if (seen?.told || seen?.reading) {
        const page = JSON.stringify([seen.item, seen.reading, seen.options.length]);
        if (told !== page) { told = page; await goOn(seen); continue; }
      }
      told = null;
      // The tree has only what is on screen, and a long text stands before its answers.
      if (seen && !inspect && down < 8) { down += 1; await scroll(0.5); continue; }
      const all = await nodes(), here = place(all);
      if (here === 'question' || here === 'nothing yet') { origin = null; await sleep(400); continue; }
      origin = null;
      if (here === 'Practice') phone.touch(await reveal(/^(Start|Continue)$/));
      else if (here === 'Result' || here === 'Your level') phone.touch(has(all, 'Done') ?? await reveal('Done'));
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
  /** Checks what is entered: a second tap on the chosen answer, or the button beside the field. */
  async function check() {
    const seen = await look();
    if (seen.options.length) { await sleep(SETTLED); await touch(({ options }) => options.find(({ chosen }) => chosen)?.box); } else await touch(now => now.check);
  }
  /**
   * The same on a build that only the tree tells of. An answer is chosen first, the last, so that the others stay where
   * they are. The app keeps the question and the choice in its draft, and in which order the answers stand follows from
   * those two. Gives the question's id.
   */
  async function chooseUnseen(seen, right) {
    const { height } = view();
    for (let left = 10; left && seen.options.at(-1).box[3] > height - 200; left -= 1) {
      const before = seen.options.at(-1);
      await scroll(0.4);
      seen = await look();
      if (seen.options.at(-1)?.words === before.words && seen.options.at(-1).box[3] === before.box[3]) break;
    }
    const chosen = seen.options.some(option => option.chosen), last = middle(seen.options.at(-1).box);
    if (!chosen) sh(`input tap ${last.join(' ')}`);
    const kept = await until(() => { const now = draft(); return now?.given && now; }, 'the choice to be kept', 5000);
    const ids = optionOrder(kept.set, bank.item(kept.item)).map(({ id }) => id), wanted = entryFor(bank.item(kept.item), right);
    if (!chosen && kept.given !== ids.at(-1)) throw new Error(`the last answer of ${kept.item} was touched and ${kept.given} was chosen`);
    let from = ids.length - seen.options.length;
    for (let left = 10; left && ids.indexOf(wanted) < from; left -= 1) {
      const words = seen.options.map(option => option.words);
      await scroll(-0.35);
      seen = await look();
      // What was seen before says which of the answers these are.
      const same = seen.options.findIndex(option => words.includes(option.words));
      from += words.indexOf(seen.options[same].words) - same;
    }
    const [x, y] = middle(seen.options[ids.indexOf(wanted) - from].box);
    if (kept.given === wanted) sh(`sleep ${SETTLED / 1000}; input tap ${x} ${y}`);
    else sh(`input tap ${x} ${y}; sleep ${SETTLED / 1000}; input tap ${x} ${y}`);
    return kept.item;
  }
  let menu = null;
  /** "I don't know", in the menu of the question's page. */
  async function pass() {
    if (!menu) {
      const more = await phone.tap('More');
      await sleep(500);
      const entry = await phone.find('I don’t know');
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
    const seen = await toQuestion(), before = inspect ? 0 : saved();
    let { item } = seen;
    for (let left = 3; ; left -= 1) {
      if (kind === 'unknown') await pass();
      else if (!item) item = await chooseUnseen(left === 3 ? seen : await look(), kind === 'right');
      else {
        const question = bank?.item(item);
        if (!question) throw new Error(`the bank has no question ${item}`);
        await enter(entryFor(question, kind === 'right'), left === 3 ? seen : undefined);
        if (seen.field) phone.key('ENTER'); else await check();
      }
      try {
        const within = left ? 6000 : 15_000;
        if (inspect) await verdict(within); else await until(() => saved() > before, 'the answer to be saved', within);
        over = true;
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
    if (folder) { await press('I use it on my computer'); return; }
    for (const name of programs) await phone.tap(name);
    await phone.tap('Next');
    await phone.find('When is the exam?');
    await sleep(400);
    await phone.tap('Next');
    await phone.find('Where do you begin?');
    await sleep(400);
    await phone.tap('From the start');
    await until(look, 'the first question');
  }
  /** Next up, or a number of minutes. */
  async function length(name) {
    await go('Practice');
    await phone.tap(typeof name === 'number' ? `${name} min` : name);
    await sleep(700);
  }
  /** Through the folders of the system's picker, which opens at `button`, and yes to its question. */
  async function chooseFolder(folders, button = 'Choose folder') {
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
    evaluate, nodes, words, draft, saved, scroll, place, at, until, reveal, press, go, look, toQuestion, goOn, enter, check, pass, verdict, answer, firstRun, length, chooseFolder, skills, close: drop,
    /** After the app was closed or the screen turned: nothing that was measured holds. */
    forget() { drop(); screen = null; menu = null; over = false; },
  };
}
