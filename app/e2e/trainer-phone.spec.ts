import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { appRoot } from './support/paths.ts';
import type {} from './support/trainer-native.ts';
import type { Intent, Parts, PhonePage, Signal } from '../src/shell/phone/contract.ts';
import { setText } from '../src/text/trainer-set.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * The engine under the phone's native screens (#706), on the built page over the fakes of the app's native bridge and
 * the fixture bank. The native side is played by the test: it gives the page `window.PhoneShell`, keeps the parts it is
 * told, and sends intents as `Bridge.kt` does. What is on the page is the document alone. Every learner is made up.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US', viewport: { width: 412, height: 915 } });

const NOW = Date.UTC(2027, 0, 15, 9), DAY = 86_400_000;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;
const OTHER = '00000000000000b1';
const SHEETS = ['cy-1-1', 'cy-1-2', 'cy-3-4', 'bc-u3-chain', 'bc-u3-implicit', 'bc-u6-ftc-evaluate', 'sat-rw-i-01', 'sat-rw-c-01', 'sat-rw-c-03', 'sat-m-a-01', 'sat-m-a-02', 'sat-m-am-01'];

interface Told { parts: { [Name in keyof Parts]?: Parts[Name] | null }; signals: Signal[] }
declare global {
  interface Window { told?: Told }
}

let bridge: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-native.ts')], bundle: true, write: false });
  bridge = script.text;
});

/** Lines of another device, three answers each on some skills of every program, four days ago. */
function history(): string {
  const set = 'ab'.repeat(16), skills = ['sat-rw-c-01', 'sat-rw-c-03', 'cy-3-4', 'bc-u3-chain', 'sat-m-a-01'];
  return [{ type: 'device', name: 'Laptop', platform: 'linux', app: '0.1.0', tz: 'UTC' }, { type: 'set_start', set, mode: 'quick', minutes: 5, program: null, skills: [] },
    ...skills.flatMap((skill, s) => [0, 1, 2].map(k => ({ type: 'answer', set, n: s * 3 + k + 1, item: `x-old-${s}${k}1`, rev: 1, skill, d: 'e', kind: 'choice', given: 'a', ok: (s + k) % 2 === 0, ms: 20_000, why: 'new' }))),
    { type: 'set_end', set, reason: 'done', ms: 300_000 },
  ].map((record, k) => `${JSON.stringify({ v: 1, id: OTHER.repeat(2).slice(0, 30) + String(k + 10), dev: OTHER, seq: k + 1, t: NOW - 4 * DAY + k * 1000, ...record })}\n`).join('');
}

const LOOK: Intent = { type: 'look', dark: false, colors: { primary: '#4a5c92', surface: '#faf8ff' }, insets: { top: 0, right: 0, bottom: 24, left: 0 } };
let serial = 0;
const at = (page: PhonePage): Intent => ({ type: 'at', page, skill: null, serial: ++serial });

/**
 * A phone with a history on it, before the app is opened: the page is given the shell, and `first` is what the native
 * side had said before the engine listened. What short reading a miss would bring has been read already.
 */
async function phone(page: Page, appUrl: string, first: Intent[] = [LOOK, at('practice')], files: [string, string][] = [[`trainer/seen/${OTHER}.jsonl`, history()]]) {
  await page.addInitScript(([native, read, first]) => {
    if (!sessionStorage.getItem('e2e:native')) {
      sessionStorage.setItem('e2e:native', native);
      localStorage.setItem('apcy:next-up-read', read);
    }
    const told: Told = { parts: {}, signals: [] };
    const hello = sessionStorage.getItem('e2e:hello') ?? first;
    Object.assign(window, { told, PhoneShell: {
      hello: () => hello,
      snapshot(message: string) { Object.assign(told.parts, (JSON.parse(message) as { parts: Told['parts'] }).parts); },
      signal(message: string) { told.signals.push(JSON.parse(message) as Signal); },
    } });
  }, [JSON.stringify({ files, shared: [], state: 'off' }),
    JSON.stringify({ on: null, had: Object.fromEntries(SHEETS.map(skill => [skill, NOW])) }), JSON.stringify(first.map(intent => JSON.stringify(intent)))] as const);
  await page.addInitScript(bridge);
  await page.clock.install({ time: NOW });
  await page.goto(new URL('gallery-trainer.html?platform=android&next=default', appUrl).href);
}

const send = (page: Page, intent: Intent) => page.evaluate(message => window.phoneEngine!.receive(message), JSON.stringify(intent));
const told = (page: Page) => page.evaluate(() => window.told!);
/** A part, once the phone has been told it. */
async function part<Name extends keyof Parts>(page: Page, name: Name, good: (part: Parts[Name]) => boolean = () => true): Promise<Parts[Name]> {
  let found: Parts[Name] | null | undefined;
  await expect.poll(async () => { found = (await told(page)).parts[name]; return !!found && good(found); }, { message: `the part ${name}` }).toBe(true);
  return found!;
}
const signalled = (page: Page, signal: Signal) => expect.poll(async () => (await told(page)).signals, { message: `the signal ${JSON.stringify(signal)}` }).toContainEqual(signal);

type Record = { type: string } & { [field: string]: unknown };
/** The records of that type that this device wrote itself, oldest first. */
const own = (page: Page, type: string): Promise<Record[]> => page.evaluate(() => [...window.native!.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, text]) => text).join(''))
  .then(text => text.trimEnd().split('\n').filter(Boolean).map(line => JSON.parse(line) as Record).filter(record => record.type === type));

const asked = (page: Page) => page.locator('.PhoneChoice, .PhoneEntry').first();
const verdict = (page: Page) => page.locator('.PhoneDoc__explanation');
const next = (page: Page) => page.locator('.PhoneDoc__end .PhoneButton');
const stem = (page: Page) => page.locator('.PhoneDoc__stem').innerText();

/** Opens the question page as the phone does from Practice. */
async function start(page: Page) {
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
}
/** Answers by one tap on an answer and one more on it, or by typing a 1. */
async function answer(page: Page) {
  await expect(asked(page)).toBeVisible();
  const choice = page.locator('.PhoneChoice').first();
  if (await choice.count()) {
    await choice.click();
    await expect(choice.locator('.PhoneChoice__check')).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await choice.locator('.PhoneChoice__answer').click();
  } else {
    await page.locator('.PhoneEntry__field').fill('1');
    await page.locator('.PhoneEntry .PhoneButton').click();
  }
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
}
/** A finger across the document, to the left. */
const swipe = (page: Page) => page.evaluate(() => {
  for (const [type, x, y] of [['touchstart', 300, 400], ['touchend', 90, 412]] as const) {
    const event = new Event(type, { bubbles: true }), touch = [{ clientX: x, clientY: y }];
    Object.defineProperties(event, { touches: { value: type === 'touchend' ? [] : touch }, changedTouches: { value: touch } });
    document.body.dispatchEvent(event);
  }
});
/** Goes on until a question with answers to choose from is asked. */
async function untilChoice(page: Page) {
  for (let n = 0; n < 12; n++) {
    await expect(asked(page)).toBeVisible();
    if (await page.locator('.PhoneChoice').count()) return;
    await send(page, { type: 'pass' });
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await next(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  throw new Error('no question with choices came');
}

test.beforeEach(() => { serial = 0; });

test('Practice is told, Start opens a question, and three answers follow by tap, tap and on', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  const practice = await part(page, 'practice');
  expect(practice.length, 'Next up is the length of a phone').toBe(0);
  expect(practice.next?.title).toBeTruthy();
  expect(practice.today).toEqual({ answers: 0, right: 0 });
  expect((await told(page)).parts.onboarding ?? null, 'a learner with a history has begun').toBeNull();
  await signalled(page, { type: 'drawn' });

  await start(page);
  expect((await part(page, 'question')).skill.title).toBe(practice.next!.title);
  await part(page, 'document', document => document.serial === serial);
  for (let n = 1; n <= 3; n++) {
    const words = await stem(page);
    await answer(page);
    expect(await own(page, 'answer')).toHaveLength(n);
    expect((await told(page)).signals.filter(({ type }) => type === 'haptic').length, 'a touch to feel for the verdict').toBeGreaterThanOrEqual(n);
    if (n === 3) break;
    if (n === 1) await next(page).click();
    else await swipe(page);
    await expect(verdict(page)).toHaveCount(0);
    await expect.poll(() => stem(page)).not.toBe(words);
  }

  await send(page, at('practice'));
  expect((await part(page, 'practice', ({ today }) => today.answers === 3)).week[practice.weekday]).toBe(true);
});

test('on a new phone the first run leads to a question of what was chosen, and no answer is written before one is given', async ({ page, appUrl }) => {
  await phone(page, appUrl, [LOOK, at('onboarding')], []);
  await part(page, 'onboarding', ({ programs, join }) => programs.length === 4 && join?.state === 'off');
  expect(await own(page, 'set_start')).toHaveLength(0);
  await send(page, { type: 'begin', programs: ['bc'], exams: [{ program: 'bc', date: '2027-05-10' }], placement: false });
  await signalled(page, { type: 'begun' });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect((await told(page)).parts.onboarding).toBeNull();
  expect(await own(page, 'prefs')).toEqual([expect.objectContaining({ programs: expect.objectContaining({ bc: { on: true, exam: '2027-05-10' }, cy: { on: false, exam: null } }) as unknown })]);
  expect(await own(page, 'set_start')).toHaveLength(0);
  const { skill } = await part(page, 'question', question => question.canPass);
  await answer(page);
  expect(await own(page, 'answer')).toEqual([expect.objectContaining({ skill: skill.id })]);
});

test('finding the level says how far it is and ends with what it found', async ({ page, appUrl }) => {
  await phone(page, appUrl, [LOOK, at('onboarding')], []);
  await part(page, 'onboarding');
  await send(page, { type: 'begin', programs: ['bc', 'sat-math'], exams: [], placement: true });
  await signalled(page, { type: 'begun' });
  await send(page, at('question'));
  const { of } = (await part(page, 'question', ({ count }) => count?.n === 1)).count!;
  for (let n = 1; n <= of; n++) {
    await part(page, 'question', ({ count, canPass }) => count?.n === n && canPass);
    await send(page, { type: 'pass' });
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await next(page).click();
  }
  await signalled(page, { type: 'placed' });
  await send(page, at('level'));
  const { programs } = await part(page, 'level');
  expect(programs.map(({ id }) => id)).toEqual(['sat-math', 'bc']);
  expect(programs.flatMap(({ units }) => units.flatMap(({ answers }) => answers))).toEqual(Array.from({ length: of }, () => false));
  // The way on is Next up, over the same programs.
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await part(page, 'question', ({ count, canPass }) => count === null && canPass);
});

test('a second tap that follows the first at once does not check, and Check inside the answer does', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await start(page);
  await untilChoice(page);
  const before = (await own(page, 'answer')).length;
  const choice = page.locator('.PhoneChoice').nth(1);
  await choice.locator('.PhoneChoice__answer').dblclick();
  await expect(choice).toHaveClass(/PhoneChoice--chosen/);
  await signalled(page, { type: 'haptic', kind: 'choose' });
  await page.waitForTimeout(SETTLED);
  await expect(verdict(page)).toHaveCount(0);
  expect(await own(page, 'answer')).toHaveLength(before);
  // Another answer takes the button with it.
  await page.locator('.PhoneChoice').first().click();
  await expect(page.locator('.PhoneChoice__check')).toHaveCount(1);
  await page.locator('.PhoneChoice').first().locator('.PhoneChoice__check').click();
  await expect(verdict(page)).toBeVisible();
  await expect(page.locator('.PhoneChoice__check')).toHaveCount(0);
  await expect(page.locator('.PhoneChoice--right')).toHaveCount(1);
  expect(await own(page, 'answer')).toHaveLength(before + 1);
  // What is checked stays as it is.
  await page.waitForTimeout(SETTLED);
  await page.locator('.PhoneChoice').nth(2).click();
  expect(await own(page, 'answer')).toHaveLength(before + 1);
});

test('Check comes beside the words or under them: the words break as before, and the answer under the finger stays there', async ({ page, appUrl }) => {
  // Narrow, so that some answers take more than one line.
  await page.setViewportSize({ width: 320, height: 800 });
  await phone(page, appUrl);
  await part(page, 'practice');
  await start(page);
  await untilChoice(page);
  const rows = page.locator('.PhoneChoice');
  const box = (n: number) => rows.nth(n).evaluate(row => {
    const { top, bottom } = row.getBoundingClientRect(), check = row.querySelector('.PhoneChoice__check:not(.PhoneChoice__check--gone)')?.getBoundingClientRect();
    return { top, bottom, words: row.querySelector('.PhoneChoice__text')!.getBoundingClientRect().height, check: check ? { top: check.top, bottom: check.bottom, right: check.right } : null };
  });
  for (let n = await rows.count() - 1; n >= 0; n--) {
    const before = await box(n);
    await rows.nth(n).locator('.PhoneChoice__text').click();
    // At once, as a second tap would find it.
    const after = await box(n);
    expect(after.top, `answer ${n} stays under the finger`).toBe(before.top);
    expect(after.words, `the words of answer ${n} break as they did`).toBe(before.words);
    expect(after.check, `answer ${n} holds Check`).not.toBeNull();
    expect(after.check!.top).toBeGreaterThanOrEqual(after.top);
    expect(after.check!.bottom).toBeLessThanOrEqual(after.bottom);
    await page.waitForTimeout(SETTLED);
    await expect(page.locator('.PhoneChoice__check')).toHaveCount(1);
  }
  // The second tap counts anywhere on the row, also on the button.
  const { top, bottom, check } = await box(0);
  await page.mouse.click(check!.right - 4, (top + bottom) / 2);
  await expect(verdict(page)).toBeVisible();
});

test('a set that is gone on with begins with the question that Practice names', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  // An answer under Next up, then a length in minutes: its set is the open one.
  await start(page);
  await answer(page);
  await send(page, at('practice'));
  await send(page, { type: 'length', length: 5 });
  const practice = await part(page, 'practice', practice => practice.length === 5 && practice.open);
  await start(page);
  const question = await part(page, 'question', question => question.canPass);
  expect(question.skill.id, 'the card named what Start opens').toBe(practice.next!.id);
  await expect(verdict(page)).toHaveCount(0);

  // An answered question of a set in minutes is done with, too.
  await answer(page);
  await send(page, at('practice'));
  const then = await part(page, 'practice', practice => practice.open && practice.today.answers === 2);
  await start(page);
  expect((await part(page, 'question', question => question.canPass)).skill.id).toBe(then.next!.id);
  await expect(verdict(page)).toHaveCount(0);
});

test('I don’t know and Flag are done for the menu of the page', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await start(page);
  await send(page, { type: 'pass' });
  await expect(verdict(page)).toBeVisible();
  await expect(page.locator('.PhoneDoc__announcer')).toHaveText(setText.notKnown);
  expect(await own(page, 'answer')).toEqual([expect.objectContaining({ given: null, ok: false })]);
  await part(page, 'question', question => !question.canPass && question.canFlag && !question.flagged);
  await send(page, { type: 'flag', reason: 'unclear', on: true });
  await part(page, 'question', question => question.flagged);
  expect(await own(page, 'flag')).toEqual([expect.objectContaining({ reason: 'unclear', on: true })]);
  await send(page, { type: 'flag', reason: 'unclear', on: false });
  await part(page, 'question', question => !question.flagged);
});

test('a length in minutes starts a set that waits under Practice, and its end says what it came to', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'length', length: 5 });
  await part(page, 'practice', practice => practice.length === 5 && !practice.open);
  await start(page);
  expect(await own(page, 'set_start')).toEqual([expect.objectContaining({ minutes: 5 })]);
  const words = await stem(page);

  // Back on Practice the set is open, and Start goes on with its question.
  await send(page, at('practice'));
  await part(page, 'practice', practice => practice.open);
  await start(page);
  expect(await stem(page)).toBe(words);
  expect(await own(page, 'set_start')).toHaveLength(1);

  // The time is judged at an answer: the one that is given after it ran out is the last, and Next ends the set.
  await answer(page);
  await expect(next(page)).toHaveText(setText.next);
  await next(page).click();
  await expect(verdict(page)).toHaveCount(0);
  await page.clock.fastForward('06:00');
  await answer(page);
  expect((await told(page)).signals).not.toContainEqual({ type: 'ended' });
  expect((await told(page)).parts.summary ?? null).toBeNull();
  await expect(next(page)).toHaveText(skillsText.done);
  await next(page).click();
  await signalled(page, { type: 'ended' });
  expect((await told(page)).signals).not.toContainEqual({ type: 'leave' });
  await expect.poll(() => own(page, 'set_end')).toHaveLength(1);
  const answers = await own(page, 'answer'), summary = await part(page, 'summary');
  expect(summary).toMatchObject({ answers: 2, right: answers.filter(({ ok }) => ok).length });
  expect(summary.skills.map(({ id }) => id)).toEqual([...new Set(answers.map(({ skill }) => skill))]);
  for (const skill of summary.skills) expect(skill.title).toBeTruthy();
  // The page of the summary takes the question's place. It stays what it is while Practice is looked at.
  await send(page, at('summary'));
  await send(page, at('practice'));
  await part(page, 'practice', practice => !practice.open && practice.today.answers === 2);
  expect((await told(page)).parts.summary).toEqual(summary);

  // Again: another set of the same kind, and the summary is over.
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  await expect.poll(() => own(page, 'set_start')).toHaveLength(2);
  await expect.poll(async () => (await told(page)).parts.summary ?? null).toBeNull();
});

test('a program’s row practises that program, Practice says so, and the cross goes back to everything', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  const practice = await part(page, 'practice');
  expect(practice.choice).toBeNull();
  expect(practice.programs.map(({ id }) => id), 'the order of the phone').toEqual(['sat-rw', 'sat-math', 'bc', 'cy'].filter(id => practice.programs.some(program => program.id === id)));
  const program = practice.programs.find(({ id }) => id !== practice.next!.program.id)!;
  await send(page, at('question'));
  await send(page, { type: 'start-in', program: program.id });
  await expect(asked(page)).toBeVisible();
  const { skill } = await part(page, 'question', question => question.canPass);
  await send(page, at('practice'));
  const chosen = await part(page, 'practice', ({ choice }) => choice !== null);
  expect(chosen.choice).toEqual({ program: { id: program.id, title: program.title }, skills: 0 });
  expect(chosen.next).toMatchObject({ id: skill.id, program: { id: program.id } });
  expect(await own(page, 'answer')).toHaveLength(0);

  // The cross of the chip.
  await send(page, { type: 'practise', program: null, skills: [] });
  await part(page, 'practice', ({ choice }) => choice === null);
  // Skills from the grid.
  await send(page, { type: 'practise', program: null, skills: ['sat-rw-c-01', 'sat-rw-c-03', 'sat-m-a-01'] });
  expect((await part(page, 'practice', ({ choice }) => choice !== null)).choice).toEqual({ program: null, skills: 3 });
});

test('Progress is told its numbers, and what it gives to practise begins a new set over the one left open', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'length', length: 10 });
  await start(page);
  expect(await own(page, 'set_start')).toHaveLength(1);

  await send(page, at('progress'));
  // Fifteen answers four days ago, which was the Monday of this week; three on each of five skills.
  const { views, days } = await part(page, 'progress', ({ views }) => views[0]!.mistakes !== null);
  expect(views[0]).toMatchObject({ program: null, change: null, incomplete: false });
  expect(views[0]!.weeks.slice(-1)).toEqual([{ from: '2027-01-11', right: 8, answers: 15, percent: 53 }]);
  expect(days.slice(-5).map(({ day, questions }) => [day, questions])).toEqual([['2027-01-11', 15], ['2027-01-12', 0], ['2027-01-13', 0], ['2027-01-14', 0], ['2027-01-15', 0]]);

  await send(page, { type: 'practise', program: null, skills: ['bc-u3-chain'] });
  await part(page, 'practice', practice => !practice.open);
  await start(page);
  expect((await part(page, 'question', question => question.skill.id === 'bc-u3-chain')).skill.id).toBe('bc-u3-chain');
  expect(await own(page, 'set_start')).toHaveLength(2);
});

test('a question left open is there when the app is opened again at it', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await start(page);
  const words = await stem(page), skill = (await part(page, 'question')).skill.id;

  // The system closed the app. The phone opens it where it was, and says so before the engine listens.
  await page.evaluate(first => sessionStorage.setItem('e2e:hello', first), JSON.stringify([LOOK, at('question')].map(intent => JSON.stringify(intent))));
  await page.reload();
  await expect(asked(page)).toBeVisible();
  expect(await stem(page)).toBe(words);
  expect((await part(page, 'question', question => question.canPass)).skill.id).toBe(skill);
  await part(page, 'document', document => document.serial === serial);
  await signalled(page, { type: 'drawn' });
  await answer(page);
  expect(await own(page, 'answer')).toHaveLength(1);
});

test('the colours and the edges of the phone reach the document, and change while it is open', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  const look = () => page.evaluate(() => {
    const root = document.documentElement, style = getComputedStyle(root);
    return { dark: root.classList.contains('Phone--dark'), page: style.backgroundColor, primary: style.getPropertyValue('--md-primary'), under: style.getPropertyValue('--phone-inset-bottom'), scheme: style.colorScheme };
  });
  expect(await look()).toEqual({ dark: false, page: 'rgb(250, 248, 255)', primary: '#4a5c92', under: '24px', scheme: 'light' });
  await send(page, { type: 'look', dark: true, colors: { primary: '#b4c5ff', surface: '#121318' }, insets: { top: 0, right: 0, bottom: 0, left: 0 } });
  expect(await look()).toEqual({ dark: true, page: 'rgb(18, 19, 24)', primary: '#b4c5ff', under: '0px', scheme: 'dark' });
});

test('the text of a question keeps the gaps between its paragraphs, and the page’s own lines have none', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  const tops = await page.evaluate(() => {
    const doc = document.createElement('div');
    doc.className = 'PhoneDoc';
    doc.innerHTML = '<div class="Blocks"><p>one</p><p>two</p></div><p>a line of the page</p>';
    document.body.append(doc);
    const tops = [...doc.querySelectorAll('p')].map(line => parseFloat(getComputedStyle(line).marginTop));
    doc.remove();
    return tops;
  });
  expect(tops[0]).toBe(0);
  expect(tops[1]).toBeGreaterThan(0);
  expect(tops[2]).toBe(0);
});

test('what is not an intent is turned away', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  for (const message of ['', '{', '{"type":"start","extra":{}}x', JSON.stringify({ type: 'length', length: 7 }), JSON.stringify({ type: 'open' })]) await page.evaluate(text => window.phoneEngine!.receive(text), message);
  await page.waitForTimeout(SETTLED);
  expect(await own(page, 'set_start')).toHaveLength(0);
  expect(await own(page, 'prefs')).toHaveLength(0);
  expect((await told(page)).signals.filter(({ type }) => type === 'fault')).toEqual([]);
});

test('a shortcut starts in its program, and Start goes on after an answered question', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  const practice = await part(page, 'practice');
  expect(practice.dates.filter(date => date <= NOW), 'what is due already').toHaveLength(practice.programs.reduce((sum, { due }) => sum + due, 0));
  const other = practice.programs.find(({ id }) => id !== practice.next!.program.id)!;

  // Outside the window: the shortcut opens the question page, whatever was on screen.
  await send(page, at('question'));
  await send(page, { type: 'start-in', program: other.id });
  // A skill's id begins with its program's, but for Math, whose skills are "sat-m-…".
  await part(page, 'question', ({ canPass, skill }) => canPass && skill.id.startsWith(other.id.replace('math', 'm-')));
  await untilChoice(page);
  await answer(page);
  const words = await stem(page), given = (await own(page, 'answer')).length;

  // The widget's Start, with the explanation still on screen.
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(verdict(page)).toHaveCount(0);
  await expect(asked(page)).toBeVisible();
  expect(await stem(page)).not.toBe(words);
  expect(await own(page, 'answer')).toHaveLength(given);
});
