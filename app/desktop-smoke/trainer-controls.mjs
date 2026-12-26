// The controls that the two-device proof presses, by role and accessible name, in one place: a screen that changes is
// taken care of here. The words are the app's own (app/src/text/). Some belong to pages that not every build has, such
// as the Next up switch and the grid of skills; the functions below say what they found.

export const NAMES = {
  openTrainer: /^Open the Trainer$/,
  home: /^Home$/,
  leave: /^Leave$/,
  check: /^Check$/,
  dontKnow: /^I don.t know$/,
  goOn: /^(Next|Finish)$|^Next up: /,
  skip: /^Skip/,
  resume: /^Continue, /,
  startTimed: /^Start \d+ minutes/,
  startNew: /^Start with /,
  startFirst: /^Start($|[:,] )/,
  done: /^Done$/,
  nextUp: /^Next up$/,
  choose: /^What is asked: |^Choose skills$/,
  allSkills: /^All skills$/,
  practiseChosen: /^Practise (all skills|\d+ skills?)$/,
  practiseOne: /^Practise this skill$/,
  activity: /^(Activity|Progress)$/,
  showAll: /^Show all \d+$/,
  exportTitle: /^Your answers as a file$/,
};

/** Runs in the page of either app, before the body that uses it. */
export const PAGE = `
const NAMES = {${Object.entries(NAMES).map(([name, words]) => `${name}: ${words}`).join(', ')}};
const wait = ms => new Promise(done => setTimeout(done, ms));
const label = node => (node.getAttribute('aria-label') || node.labels?.[0]?.textContent || node.textContent).trim();
const shown = node => node.getClientRects().length > 0;
// The exam app's Home stays in the page behind the Trainer, out of sight.
const find = (words, among = 'button') => [...document.querySelectorAll(among)].find(node => shown(node) && words.test(label(node)) && node.getAttribute('aria-disabled') !== 'true' && !node.disabled);
const heading = () => (document.querySelector('.TrainerPage__title') ?? document.querySelector('h1'))?.textContent ?? '';
const explained = () => [...document.querySelectorAll('h2')].some(node => node.textContent === 'Explanation');
/** A question that waits for its answer, whatever its page is headed. */
const asking = () => !explained() && !!document.querySelector('.TrainerEntry__field, [data-option]') && !!find(NAMES.check);
const until = async (test, what, within = 20000) => {
  for (const end = Date.now() + within; ;) {
    const value = test();
    if (value) return value;
    if (Date.now() > end) throw new Error('the page: waiting for ' + what + ' at "' + heading() + '": ' + document.body.innerText.slice(0, 300));
    await wait(25);
  }
};
const press = async (words, among) => (await until(() => find(words, among), String(words))).click();
/** From anywhere to a question that waits for its answer. \`fresh\` begins a new set where one could be continued. */
const atQuestion = async fresh => {
  for (const end = Date.now() + 40000; Date.now() < end; await wait(100)) {
    if (asking()) {
      // The screen takes a tap this soon after a new question for a slip.
      await wait(400);
      return;
    }
    if (explained()) {
      await wait(400);
      find(NAMES.goOn)?.click();
      continue;
    }
    const way = find(NAMES.openTrainer) || find(NAMES.skip) || find(NAMES.done) || (fresh ? null : find(NAMES.resume)) || find(NAMES.startTimed) || find(NAMES.startNew) || find(NAMES.startFirst) || find(NAMES.resume);
    way?.click();
    if (way) await wait(300);
  }
  throw new Error('the page: no question at "' + heading() + '": ' + document.body.innerText.slice(0, 400) + ' | ' + [...document.querySelectorAll('button')].map(label).join(' ; '));
};
const typeIn = (field, text) => {
  Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(field, text);
  field.dispatchEvent(new Event('input', { bubbles: true }));
};
/** Chooses or types an answer and leaves it unchecked. */
const enter = async turn => {
  await atQuestion();
  const options = [...document.querySelectorAll('[data-option]')];
  if (options.length) options[turn % options.length].click();
  else typeIn(document.querySelector('.TrainerEntry__field'), String(turn % 9 + 1));
  await wait(30);
  return options.length ? document.querySelector('.TrainerChoice--selected')?.dataset.option : document.querySelector('.TrainerEntry__field').value;
};
/** The id of the question on screen, from the ids its own controls carry. */
const itemOnScreen = () => {
  const field = document.querySelector('.TrainerEntry__field');
  if (field) return field.id.replace(/-answer$/, '');
  const option = document.querySelector('[data-option]');
  return option.getAttribute('aria-labelledby').split(' ')[0].slice(0, -('-option-' + option.dataset.option + '--letter').length);
};
const registered = async (file, key) => {
  for (let left = 3; left; left -= 1) {
    await new Promise((done, failed) => {
      const script = document.createElement('script');
      script.src = 'trainer/' + file;
      script.onload = () => { script.remove(); done(); };
      script.onerror = () => failed(new Error(file + ' did not load'));
      document.head.append(script);
    });
    // The app's own loader takes what it asked for out of here, and may have just done so with this one.
    const value = globalThis.APCY_DATA[key];
    if (value) return value;
    await wait(200);
  }
  throw new Error(file + ' did not register');
};
/** The right answer of a question of the build. A release's bank is large, so a skill's pack is read when a question of it is first on screen. */
const answerKey = async item => {
  const keys = globalThis.__answerKeys ??= new Map();
  if (!keys.has(item)) {
    const index = globalThis.__bankIndex ??= await registered('index.js', 'trainer/index');
    // An id begins with its skill's, and one skill's id can begin another's.
    const [skill] = index.skills.map(({ id }) => id).filter(id => item.startsWith(id + '-')).sort((a, b) => b.length - a.length);
    const entry = index.packs.find(pack => pack.skills.includes(skill));
    for (const { id, answer } of (await registered(entry.file, 'trainer/pack/' + entry.id)).items) {
      keys.set(id, answer.kind === 'choice' ? { option: answer.options.find(option => option.correct).id } : { kind: answer.kind, text: answer.accept[0] });
    }
  }
  return keys.get(item);
};
/** One answer of the kind wanted: 'right', 'wrong' or 'unknown'. Leaves the verdict on screen. */
const respond = async (kind, fresh) => {
  await atQuestion(fresh);
  if (kind !== 'unknown') {
    const key = await answerKey(itemOnScreen());
    const options = [...document.querySelectorAll('[data-option]')];
    if (options.length) options.find(option => (option.dataset.option === key?.option) === (kind === 'right'))?.click();
    else typeIn(document.querySelector('.TrainerEntry__field'), kind === 'right' && key ? key.text : key?.kind === 'short' ? 'zzz' : '-987');
    await wait(30);
    await press(NAMES.check);
    for (const end = Date.now() + 3000; Date.now() < end && !explained(); await wait(25));
    if (explained()) return;
  }
  // What the app does not take as an answer, and every "unknown".
  await press(NAMES.dontKnow);
  await until(explained, 'the verdict');
};
const nextUpSwitch = () => find(NAMES.nextUp, 'input[role="switch"]');
`;

export const inPage = (body, args) => `(async () => { ${PAGE}\n return await (${body})(...${JSON.stringify(args)}); })()`;
