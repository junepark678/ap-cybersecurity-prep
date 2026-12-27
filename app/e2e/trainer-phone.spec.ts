import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import {
  answer, asked, at, lastSerial, LOOK, next, NOW, on, own, part, phone, PHONE, restart, send, SETTLED, signalled, stem, told, verdict,
} from './support/trainer-phone.ts';
import type { Parts } from '../src/shell/phone/contract.ts';
import { fill } from '../src/text/trainer.ts';
import { setText } from '../src/text/trainer-set.ts';
import { sheetText } from '../src/text/trainer-sheets.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * The engine under the phone's native screens (#706), on the built page over the fakes of the app's native bridge and
 * the fixture bank. `support/trainer-phone.ts` is the phone: the test plays the native side. Every learner is made up.
 */
test.use(PHONE);

/** Opens the question page as the phone does from Practice. */
async function start(page: Page) {
  await send(page, at('question'));
  await send(page, { type: 'start' });
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
}
/**
 * A finger across the document, `by` px to the left in `ms`, and let go there unless it is to `hold`. `letGo` takes a
 * finger that was held off where it is.
 */
const pull = (page: Page, by: number, { ms = 240, hold = false, letGo = false } = {}) => page.evaluate(async how => {
  const fire = (type: string, x: number, y: number) => {
    const event = new Event(type, { bubbles: true }), touch = [{ clientX: x, clientY: y }];
    Object.defineProperties(event, { touches: { value: type === 'touchend' ? [] : touch }, changedTouches: { value: touch } });
    document.body.dispatchEvent(event);
  };
  const steps = Math.max(3, Math.round(how.ms / 16));
  if (!how.letGo) {
    fire('touchstart', 320, 400);
    for (let n = 1; n <= steps; n++) {
      await new Promise(done => setTimeout(done, how.ms / steps));
      fire('touchmove', 320 - how.by * n / steps, 400 + 4 * n / steps);
    }
  }
  if (!how.hold) fire('touchend', 320 - how.by, 404);
}, { by, ms, hold, letGo });
/** A finger across the document, to the left, far enough to go on. */
const swipe = (page: Page) => pull(page, 210);
/** How far the document stands to the side of its place, in px. */
const aside = (page: Page) => page.locator('.PhoneDoc').first().evaluate(doc => new DOMMatrix(getComputedStyle(doc).transform).m41);
/** What a frame shows: how far the picture of the page that leaves stands aside, and the page itself, if it is seen. */
interface Frame { ghost: number | null; doc: number | null }
type Watched = Window & { strip?: Frame[] };
/** Looks at every frame from now on. */
const watch = (page: Page) => page.evaluate(() => {
  const frames: Frame[] = [], seen = window as Watched;
  const aside = (box: Element | null) => box && new DOMMatrix(getComputedStyle(box).transform).m41;
  const look = () => {
    if (seen.strip !== frames) return;
    const doc = document.querySelector('.PhoneDoc:not(.PhoneGhost *)');
    frames.push({ ghost: aside(document.querySelector('.PhoneGhost')), doc: doc && getComputedStyle(doc).visibility === 'visible' ? aside(doc) : null });
    requestAnimationFrame(look);
  };
  seen.strip = frames;
  look();
});
/** The frames since `watch`. */
const watched = (page: Page) => page.evaluate(() => {
  const seen = window as Watched, frames = seen.strip ?? [];
  delete seen.strip;
  return frames;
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

/** Goes on until a question with an answer to type is asked. */
async function untilEntry(page: Page) {
  for (let n = 0; n < 12; n++) {
    await expect(asked(page)).toBeVisible();
    if (await page.locator('.PhoneEntry').count()) return;
    await send(page, { type: 'pass' });
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    await next(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  throw new Error('no question with an answer to type came');
}
/**
 * A finger on the words of the choice at that place, `dx` px across and `dy` px down in `ms`, and let go there unless
 * it is to `hold`. `letGo` takes a finger that was held off where it is.
 */
const drag = (page: Page, choice: number, dx: number, { dy = 0, ms = 240, hold = false, letGo = false } = {}) => page.evaluate(async how => {
  const seen = window as Window & { finger?: { x: number; y: number; on: Element } };
  if (!how.letGo) {
    const row = document.querySelectorAll('.PhoneChoice')[how.choice], box = row.getBoundingClientRect();
    seen.finger = { x: box.left + box.width / 2, y: box.top + box.height / 2, on: row.querySelector('.PhoneChoice__text')! };
  }
  const { x, y, on } = seen.finger!;
  const fire = (type: string, by: number) => {
    const event = new Event(type, { bubbles: true }), touch = [{ clientX: x + how.dx * by, clientY: y + how.dy * by }];
    Object.defineProperties(event, { touches: { value: type === 'touchend' ? [] : touch }, changedTouches: { value: touch } });
    on.dispatchEvent(event);
  };
  const steps = Math.max(3, Math.round(how.ms / 16));
  if (!how.letGo) {
    fire('touchstart', 0);
    for (let n = 1; n <= steps; n++) {
      await new Promise(done => setTimeout(done, how.ms / steps));
      fire('touchmove', n / steps);
    }
  }
  if (!how.hold) fire('touchend', 1);
}, { choice, dx, dy, ms, hold, letGo });
const choice = (page: Page, at: number) => page.locator('.PhoneChoice').nth(at);
/** How far the choice at that place stands to the side of its own, in px. */
const moved = (page: Page, at: number) => choice(page, at).evaluate(row => new DOMMatrix(getComputedStyle(row).transform).m41);
const hapticsOf = async (page: Page) => (await told(page)).signals.filter(signal => signal.type === 'haptic' && signal.kind === 'choose').length;

test.beforeEach(restart);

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
  await part(page, 'document', document => document.serial === lastSerial());
  // The page is never wider than the screen, or a web view lets it be pulled about and leaves it away from its top.
  await page.evaluate(() => {
    const root = document.documentElement, seen = window as unknown as { widest: number };
    seen.widest = 0;
    const look = () => { seen.widest = Math.max(seen.widest, root.scrollWidth - root.clientWidth); requestAnimationFrame(look); };
    look();
  });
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
  expect(await page.evaluate(() => (window as unknown as { widest: number }).widest), 'the next question comes in inside the page').toBe(0);

  await send(page, at('practice'));
  expect((await part(page, 'practice', ({ today }) => today.answers === 3)).week[practice.weekday]).toBe(true);
});

test('an answered question is under the finger: let go early it comes back, pulled far or thrown it brings the next one', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await start(page);
  let words = await stem(page);

  // Before the answer a swipe does nothing.
  await pull(page, 210, { hold: true });
  expect(await aside(page), 'a question that is not answered stays where it is').toBe(0);
  await pull(page, 210, { letGo: true });
  await page.waitForTimeout(SETTLED);
  expect(await stem(page)).toBe(words);
  expect(await own(page, 'answer')).toHaveLength(0);

  // Under a third of the screen, and slowly: the page went with the finger, and comes back.
  await answer(page);
  await pull(page, 110, { ms: 400, hold: true });
  const held = await aside(page);
  expect(held, 'the page follows the finger').toBeLessThan(-70);
  expect(held).toBeGreaterThanOrEqual(-110);
  await pull(page, 110, { letGo: true });
  await expect.poll(() => aside(page), 'let go early, the page comes back').toBe(0);
  await page.waitForTimeout(SETTLED);
  expect(await stem(page)).toBe(words);
  await expect(verdict(page)).toBeVisible();

  // Past a third: the next question comes beside it as one strip, and nothing of the old one stays.
  await pull(page, 210, { ms: 400, hold: true });
  await watch(page);
  await pull(page, 210, { letGo: true });
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(words);
  await expect(page.locator('.PhoneGhost')).toHaveCount(0);
  await expect.poll(() => aside(page)).toBe(0);
  const frames = await watched(page), width = page.viewportSize()!.width;
  expect(frames.filter(({ ghost }) => ghost !== null).length, 'the page that leaves is seen on its way out').toBeGreaterThan(3);
  expect(frames.filter(({ ghost, doc }) => ghost !== null && doc !== null).length, 'and the next one beside it').toBeGreaterThan(3);
  // Without the page that leaves, a page that stands to the right has nothing beside it.
  expect(frames.filter(({ ghost, doc }) => ghost === null && (doc === null || doc > 0)), 'no frame is empty').toEqual([]);
  // WebKit reads each of the two where it is at that instant, and not where the frame shows them: a few px apart.
  expect(frames.filter(({ ghost, doc }) => ghost !== null && doc !== null && Math.abs(doc - ghost - width) > 12), 'the two are one strip').toEqual([]);
  expect(await page.locator('.PhoneDoc--in').count(), 'a question that was pulled in has no other way in').toBe(0);
  expect(await page.evaluate(() => window.scrollY)).toBe(0);

  // A short throw goes on too.
  words = await stem(page);
  await answer(page);
  await pull(page, 70, { ms: 50 });
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(words);
  await expect(page.locator('.PhoneGhost')).toHaveCount(0);

  // Where the phone shows no movement the page does not follow, and a swipe just changes it.
  await page.emulateMedia({ reducedMotion: 'reduce' });
  words = await stem(page);
  await answer(page);
  await pull(page, 210, { hold: true });
  expect(await aside(page), 'no movement is shown').toBe(0);
  await pull(page, 210, { letGo: true });
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(words);
  await expect(page.locator('.PhoneGhost')).toHaveCount(0);
  expect(await own(page, 'answer')).toHaveLength(3);
});

test('a question that is pulled away while storage is slow goes on once, and no tap of the slide answers the one that follows', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await start(page);
  await answer(page);
  const first = await stem(page), spot = (await asked(page).boundingBox())!, button = (await next(page).boundingBox())!;
  // Every write waits from here on, as on storage that is busy.
  await page.evaluate(() => {
    const shell = window as unknown as { __TAURI_INTERNALS__: { invoke(command: string, sent: unknown): Promise<unknown> }; release(): void };
    const internals = shell.__TAURI_INTERNALS__, invoke = internals.invoke.bind(internals);
    const held = new Promise<void>(done => { shell.release = done; });
    internals.invoke = async (command, sent) => {
      if (/_(append|replace)$/.test(command)) await held;
      return invoke(command, sent);
    };
  });
  await swipe(page);
  // While it is on its way: a second swipe, a tap where Next was, and two where an answer was.
  await swipe(page);
  await page.mouse.click(button.x + button.width / 2, button.y + button.height / 2);
  await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
  await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
  await page.evaluate(() => { (window as unknown as { release(): void }).release(); });
  await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
  await page.mouse.click(spot.x + spot.width / 2, spot.y + spot.height / 2);
  // The question that follows is there, once: it has no answer, and the one before has its one.
  await expect(page.locator('.PhoneGhost')).toHaveCount(0);
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(first);
  await expect.poll(() => aside(page)).toBe(0);
  await page.waitForTimeout(SETTLED);
  expect(await own(page, 'answer')).toHaveLength(1);
  const second = await stem(page);
  await expect(page.locator('.PhoneChoice--chosen'), 'nor is one chosen for it').toHaveCount(0);
  await answer(page);
  expect(await stem(page), 'the answer is given to the question that is on the page').toBe(second);
  expect(await own(page, 'answer')).toEqual([expect.objectContaining({ n: 1 }), expect.objectContaining({ n: 2 })]);
  await page.waitForTimeout(SETTLED);
  await swipe(page);
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(second);
  expect(await own(page, 'answer')).toHaveLength(2);
});

test('each choice has its letter in its circle, A to D by its place: said first, filled when chosen, and after the check the tick or the cross stands there', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await start(page);
  await untilChoice(page);
  const radios = page.getByRole('radio'), marks = page.locator('.PhoneChoice__mark');

  // A to D by the place on the screen, in the circle and as the first thing a screen reader says.
  await expect(marks).toHaveText(['A', 'B', 'C', 'D']);
  for (const [at, letter] of ['A', 'B', 'C', 'D'].entries()) await expect(radios.nth(at)).toHaveAccessibleName(new RegExp(`^${letter} \\S`));
  const look = (at: number) => marks.nth(at).evaluate(circle => {
    const box = circle.getBoundingClientRect(), { fontSize, fontWeight, backgroundColor } = getComputedStyle(circle), probe = document.createElement('i');
    probe.style.color = 'var(--md-primary)';
    circle.append(probe);
    const primary = getComputedStyle(probe).color;
    probe.remove();
    return { width: Math.round(box.width), height: Math.round(box.height), fontSize, fontWeight, filled: backgroundColor === primary };
  });
  expect(await look(0)).toEqual({ width: 28, height: 28, fontSize: '14px', fontWeight: '500', filled: false });
  // The letter stands at the middle of its choice, whatever the choice holds: words, a formula or a figure.
  const lines = await page.locator('.PhoneChoice').evaluateAll(all => all.map(choice => {
    const circle = choice.querySelector('.PhoneChoice__mark')!.getBoundingClientRect(), held = choice.querySelector('.PhoneChoice__text')!.getBoundingClientRect();
    return Math.abs(circle.top + circle.height / 2 - (held.top + held.height / 2));
  }));
  for (const off of lines) expect(off).toBeLessThanOrEqual(1);

  // Chosen, the circle is filled with the primary colour and the letter stands in it.
  await choice(page, 1).locator('.PhoneChoice__answer').click();
  await expect(radios.nth(1)).toHaveAttribute('aria-checked', 'true');
  await expect.poll(async () => (await look(1)).filled).toBe(true);
  await expect(marks).toHaveText(['A', 'B', 'C', 'D']);
  await page.waitForTimeout(SETTLED);

  // After the check the tick and the cross take the letter's place; the other choices keep theirs.
  await choice(page, 1).locator('.PhoneChoice__answer').click();
  await expect(verdict(page)).toBeVisible();
  await expect(page.locator('.PhoneChoice--right .PhoneChoice__mark .Icon--check')).toBeVisible();
  await expect(page.locator('.PhoneChoice--right .PhoneChoice__mark')).toHaveText('');
  await expect(page.locator('.PhoneChoice--wrong .PhoneChoice__mark')).toHaveText(Array(await page.locator('.PhoneChoice--wrong').count()).fill(''));
  await expect(page.locator('.PhoneChoice:not(.PhoneChoice--right, .PhoneChoice--wrong) .PhoneChoice__mark').first()).toHaveText(/^[A-D]$/);
});

test('a swipe across a choice strikes it out and brings it back: by the exam’s rule, never while the page scrolls, and never into the record', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await start(page);
  await untilChoice(page);
  const words = await stem(page), radios = page.getByRole('radio'), before = (await own(page, 'answer')).length;

  // Up or down the page scrolls: nothing is struck, and nothing moves aside.
  await drag(page, 1, 30, { dy: 160, hold: true });
  expect(await moved(page, 1)).toBe(0);
  await drag(page, 1, 30, { dy: 160, letGo: true });
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(0);

  // What is wider than the screen in a choice, a formula or a table, moves under the finger there: the choice stays.
  await choice(page, 0).locator('.PhoneChoice__text').evaluate(text => {
    const wide = document.createElement('i');
    wide.style.cssText = 'display: inline-block; width: 1200px';
    (text as HTMLElement).style.cssText = 'overflow-x: auto; white-space: nowrap';
    text.append(wide);
  });
  await drag(page, 0, 170, { dy: 6, hold: true });
  expect(await moved(page, 0)).toBe(0);
  await drag(page, 0, 170, { dy: 6, letGo: true });
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(0);
  await choice(page, 0).locator('.PhoneChoice__text').evaluate(text => {
    text.querySelector(':scope > i:last-child')!.remove();
    (text as HTMLElement).style.cssText = '';
  });

  // Across, the choice is under the finger. Let go past a third it is struck out, with the touch of a choice.
  let touches = await hapticsOf(page);
  await drag(page, 1, 170, { dy: 6, ms: 400, hold: true });
  expect(await moved(page, 1), 'the choice follows the finger').toBeGreaterThan(120);
  expect(await page.evaluate(() => window.scrollY)).toBe(0);
  await drag(page, 1, 170, { dy: 6, letGo: true });
  await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
  await expect(radios.nth(1), 'said after the letter').toHaveAccessibleName(new RegExp(`^B ${setText.struck} \\S`));
  await expect.poll(() => moved(page, 1), 'and comes back to its place').toBe(0);
  expect(await hapticsOf(page)).toBe(touches + 1);

  // Let go early it stays as it is. The same swipe, either way, brings it back. A throw is enough.
  await drag(page, 1, -70, { ms: 400 });
  await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
  await drag(page, 1, -170);
  await expect(choice(page, 1)).not.toHaveClass(/PhoneChoice--struck/);
  await drag(page, 2, -60, { ms: 50 });
  await expect(choice(page, 2)).toHaveClass(/PhoneChoice--struck/);
  await page.waitForTimeout(SETTLED);

  // A tap on a struck choice brings it back and chooses it. Striking the chosen one takes the choice back.
  await choice(page, 2).locator('.PhoneChoice__answer').click();
  await expect(radios.nth(2)).toHaveAttribute('aria-checked', 'true');
  await expect(choice(page, 2)).not.toHaveClass(/PhoneChoice--struck/);
  await expect(page.locator('.PhoneChoice__check:not(.PhoneChoice__check--gone)')).toHaveCount(1);
  await page.waitForTimeout(SETTLED);
  await drag(page, 2, 170);
  await expect(choice(page, 2)).toHaveClass(/PhoneChoice--struck/);
  await expect(radios.nth(2)).toHaveAttribute('aria-checked', 'false');
  await expect(page.locator('.PhoneChoice__check:not(.PhoneChoice__check--gone)')).toHaveCount(0);
  expect(await own(page, 'answer'), 'a strike is no answer').toHaveLength(before);

  // Where the phone shows no movement the choice stays in its place, and is struck all the same.
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await drag(page, 3, 170, { hold: true });
  expect(await moved(page, 3)).toBe(0);
  await drag(page, 3, 170, { letGo: true });
  await expect(choice(page, 3)).toHaveClass(/PhoneChoice--struck/);
  await page.emulateMedia({ reducedMotion: 'no-preference' });
  await drag(page, 1, 170);
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(3);
  await page.waitForTimeout(SETTLED);

  // It stays while the question is open: under another page, and when the page is drawn anew.
  await send(page, at('practice'));
  await send(page, at('question'));
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(3);
  expect(await stem(page)).toBe(words);

  // The check writes the line it always writes. The right answer is then shown in full, struck or not.
  const given = await choice(page, 0).getAttribute('data-option');
  await answer(page);
  const lines = (await own(page, 'answer')).slice(before);
  expect(lines).toEqual([expect.objectContaining({ kind: 'choice', given })]);
  expect(Object.keys(lines[0]).sort()).toEqual(['d', 'dev', 'given', 'id', 'item', 'kind', 'ms', 'n', 'ok', 'rev', 'seq', 'set', 'skill', 't', 'type', 'v', 'why']);
  expect(await page.evaluate(() => [...window.native!.files].map(([, text]) => text).join('')), 'nothing of a strike is written').not.toMatch(/str[iu]ck/i);
  await expect(page.locator('.PhoneChoice--right')).toHaveCount(1);
  await expect(page.locator('.PhoneChoice--right.PhoneChoice--struck')).toHaveCount(0);
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(lines[0].ok ? 3 : 2);
  await expect(page.locator('.PhoneChoice__mark').first()).not.toHaveText('A');

  // After the check a swipe on a choice is the page's: it goes on.
  await page.waitForTimeout(SETTLED);
  await drag(page, 1, -210);
  await expect(verdict(page)).toHaveCount(0);
  await expect.poll(() => stem(page)).not.toBe(words);
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(0);
});

test('a second swipe that follows the one that goes on strikes no choice of the question that comes', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  // Two skills whose questions all have choices: the one that comes has one under the thumb.
  await send(page, { type: 'practise', program: null, skills: ['cy-1-1', 'sat-m-a-02'], now: true });
  await send(page, at('question'));
  await part(page, 'question', question => question.canPass);
  await expect(page.locator('.PhoneChoice')).toHaveCount(4);
  await choice(page, 1).locator('.PhoneChoice__answer').click();
  await page.waitForTimeout(SETTLED);
  await choice(page, 1).locator('.PhoneChoice__answer').click();
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);

  // One swipe across the page goes on. The next lands, as soon as the new question is there, on one of its choices.
  const waited = await page.evaluate(async () => {
    const fire = (on: Element, type: string, x: number, y: number) => {
      const event = new Event(type, { bubbles: true }), touch = [{ clientX: x, clientY: y }];
      Object.defineProperties(event, { touches: { value: type === 'touchend' ? [] : touch }, changedTouches: { value: touch } });
      on.dispatchEvent(event);
    };
    const across = async (on: Element, x: number, y: number, by: number, ms: number) => {
      fire(on, 'touchstart', x, y);
      for (let n = 1; n <= 6; n++) { await new Promise(done => setTimeout(done, ms / 6)); fire(on, 'touchmove', x - by * n / 6, y + n / 2); }
      fire(on, 'touchend', x - by, y + 3);
    };
    await across(document.body, 320, 400, 210, 120);
    const from = performance.now();
    // The thumb stays where it was, on the right: what it touches is what has come under it.
    const under = () => document.elementFromPoint(300, 400)?.closest('.PhoneChoices:not([aria-readonly]) .PhoneChoice')?.querySelector('.PhoneChoice__text');
    while (!under() && performance.now() - from < 3000) await new Promise(done => requestAnimationFrame(done));
    const there = performance.now() - from;
    await across(under()!, 300, 400, 170, 90);
    return there;
  });
  expect(waited, 'the question came').toBeLessThan(3000);
  await expect(verdict(page)).toHaveCount(0);
  await expect(page.locator('.PhoneChoice')).toHaveCount(4);
  await page.waitForTimeout(SETTLED);
  await expect(page.locator('.PhoneChoice--struck'), 'that swipe was meant for the question before').toHaveCount(0);

  // A moment later a swipe across a choice is for that choice.
  await drag(page, 1, -170, { dy: 4 });
  await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
});

test('a struck choice stays readable: its words struck line by line, a formula left whole with the circle of its letter crossed, with the buttons and without', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  const look = (at: number) => choice(page, at).evaluate(row => {
    const answer = row.querySelector('.PhoneChoice__answer')!, after = (node: Element) => getComputedStyle(node, '::after').content !== 'none';
    return {
      words: getComputedStyle(row.querySelector('.PhoneChoice__text')!).textDecorationLine,
      across: after(answer), circle: after(row.querySelector('.PhoneChoice__mark')!), faint: Number(getComputedStyle(answer).opacity) < 1,
    };
  });
  for (const [skill, formula] of [['cy-1-1', false], ['bc-u3-chain', true]] as const) {
    await send(page, { type: 'practise', program: null, skills: [skill], now: true });
    await send(page, at('question'));
    await part(page, 'question', question => question.skill.id === skill);
    await untilChoice(page);
    expect(await page.locator('.PhoneChoice__text .Math').count() > 0, skill).toBe(formula);
    expect(await look(1), 'as it stands').toEqual({ words: 'none', across: false, circle: false, faint: false });

    await send(page, { type: 'strikeout', on: true });
    await page.locator('.PhoneChoice__strike').nth(1).click();
    await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
    // No line across the whole choice: on a formula it lay on the minus signs, and on three lines of words on the middle one.
    const struck = formula ? { words: 'none', across: false, circle: true, faint: true } : { words: 'line-through', across: false, circle: false, faint: true };
    expect(await look(1), 'with the buttons').toEqual(struck);
    await send(page, { type: 'strikeout', on: false });
    await expect(page.locator('.PhoneChoice__strike')).toHaveCount(0);
    expect(await look(1), 'and without').toEqual(struck);
    expect(await look(0), 'the others are as they were').toEqual({ words: 'none', across: false, circle: false, faint: false });
  }
});

test('Strikeout in the menu gives each choice its button, stays on over a restart, and is offered only where there are choices to strike', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await start(page);
  await untilChoice(page);
  expect((await part(page, 'question')).strikeout, 'offered, and off').toBe(false);
  await expect(page.locator('.PhoneChoice__strike')).toHaveCount(0);
  const breaks = () => page.locator('.PhoneChoice__text').evaluateAll(texts => texts.map(text => text.getBoundingClientRect().height));

  await send(page, { type: 'strikeout', on: true });
  await part(page, 'question', question => question.strikeout === true);
  const buttons = page.locator('.PhoneChoice__strike'), radios = page.getByRole('radio');
  await expect(buttons).toHaveCount(4);
  await expect(buttons.nth(1)).toHaveAccessibleName(fill(setText.strikeOut, { letter: 'B' }));
  for (const box of await buttons.evaluateAll(all => all.map(button => button.getBoundingClientRect()))) {
    expect(box.width, 'wide enough for a finger').toBeGreaterThanOrEqual(40);
    expect(box.height).toBeGreaterThanOrEqual(40);
  }

  // The button strikes its choice and does not choose it. On a struck one it is Undo.
  const lines = await breaks();
  await buttons.nth(1).click();
  await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
  await expect(radios.nth(1)).toHaveAttribute('aria-checked', 'false');
  await expect(buttons.nth(1)).toHaveText(setText.strikeUndo);
  await expect(buttons.nth(1)).toHaveAccessibleName(fill(setText.bringBack, { letter: 'B' }));
  await buttons.nth(1).click();
  await expect(page.locator('.PhoneChoice--struck')).toHaveCount(0);
  // The button of the chosen one takes the choice back. The words break the same with Check as without.
  await choice(page, 0).locator('.PhoneChoice__answer').click();
  await expect(page.locator('.PhoneChoice__check:not(.PhoneChoice__check--gone)')).toHaveCount(1);
  expect(await breaks()).toEqual(lines);
  await page.waitForTimeout(SETTLED);
  await buttons.nth(0).click();
  await expect(radios.nth(0)).toHaveAttribute('aria-checked', 'false');
  await expect(choice(page, 0)).toHaveClass(/PhoneChoice--struck/);
  expect(await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)).toBe(0);

  // The system closed the app: it is still on, on this phone alone.
  await page.evaluate(first => sessionStorage.setItem('e2e:hello', first), JSON.stringify([LOOK, at('question')].map(intent => JSON.stringify(intent))));
  await page.reload();
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.strikeout === true);
  await expect(page.locator('.PhoneChoice__strike')).toHaveCount(4);
  expect(await page.evaluate(() => [...window.native!.files].map(([, text]) => text).join('')), 'it is in no file that is shared').not.toMatch(/strikeout/i);

  // An answered question has nothing to strike, and neither has one whose answer is typed.
  await answer(page);
  await part(page, 'question', question => question.strikeout === null);
  await expect(page.locator('.PhoneChoice__strike')).toHaveCount(0);
  await next(page).click();
  await expect(verdict(page)).toHaveCount(0);
  await untilEntry(page);
  await part(page, 'question', question => question.canPass && question.strikeout === null);

  // Off again, the buttons are gone, and a swipe still strikes.
  await send(page, { type: 'pass' });
  await expect(verdict(page)).toBeVisible();
  await page.waitForTimeout(SETTLED);
  await next(page).click();
  await expect(verdict(page)).toHaveCount(0);
  await untilChoice(page);
  await part(page, 'question', question => question.strikeout === true);
  await send(page, { type: 'strikeout', on: false });
  await part(page, 'question', question => question.strikeout === false);
  await expect(page.locator('.PhoneChoice__strike')).toHaveCount(0);
  // The question has only just come: a swipe that came with it would be one for the question before.
  await page.waitForTimeout(SETTLED);
  await drag(page, 1, 170);
  await expect(choice(page, 1)).toHaveClass(/PhoneChoice--struck/);
});

test('on a new phone the first run leads to a question of what was chosen, and no answer is written before one is given', async ({ page, appUrl }) => {
  await phone(page, appUrl, { first: [LOOK, at('onboarding')], files: [] });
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
  await phone(page, appUrl, { first: [LOOK, at('onboarding')], files: [] });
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

test('a length in minutes begins a set of its own over what Next up asked, with the question that Practice names', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  // An answer under Next up, then a length in minutes: with nothing entered, what Next up asked is over.
  await start(page);
  await answer(page);
  await send(page, at('practice'));
  await send(page, { type: 'length', length: 5 });
  const practice = await part(page, 'practice', practice => practice.length === 5 && !practice.open && !!practice.next);
  expect(await own(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'left' })]);
  await start(page);
  const question = await part(page, 'question', question => question.canPass);
  expect(question.skill.id, 'the card named what Start opens').toBe(practice.next!.id);
  // The set of minutes is a new one, and shows how much of them is left.
  expect(question).toMatchObject({ own: true, clock: { runs: true, shown: true } });
  expect((await own(page, 'set_start')).map(({ minutes }) => minutes)).toHaveLength(2);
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

  // Practise beside Weakest begins at once, as the grid's does.
  await send(page, { type: 'practise', program: null, skills: ['bc-u3-chain'], now: true });
  await send(page, at('question'));
  expect((await part(page, 'question', question => question.skill.id === 'bc-u3-chain')).skill.id).toBe('bc-u3-chain');
  expect(await own(page, 'set_start')).toHaveLength(2);

  // What the grid chooses without Practise waits for Start, which begins with it and not with the set left open.
  await send(page, at('practice'));
  await send(page, { type: 'practise', program: null, skills: ['bc-u3-implicit'] });
  await part(page, 'practice', practice => !practice.open);
  await start(page);
  expect((await part(page, 'question', question => question.skill.id === 'bc-u3-implicit')).skill.id).toBe('bc-u3-implicit');
  expect(await own(page, 'set_start')).toHaveLength(3);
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
  await part(page, 'document', document => document.serial === lastSerial());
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

// ---- Skills, a skill, its sheet and the focus session (#708) -----------------------------------------------------------

const CHAIN = 'bc-u3-chain', MINUTE = 60_000;
const tile = (skills: Parts['skills'], id: string) => skills.units.flatMap(unit => unit.skills).find(skill => skill.id === id)!;
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
/** Time goes by on the page, in steps that the clock of a set takes. */
async function pass(page: Page, minutes: number) {
  for (let left = minutes; left > 0; left -= 4) { await page.clock.fastForward(Math.min(4, left) * MINUTE); await page.clock.runFor(1100); }
}
/** Answers, and goes on to what follows. */
async function answerOn(page: Page) {
  await answer(page);
  await next(page).click();
  await expect(verdict(page)).toHaveCount(0);
}

test('the grid is told what is starred and what can be asked, a star is written, and what is selected is what Practise asks', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, at('skills'));
  const skills = await part(page, 'skills');
  expect(tile(skills, CHAIN)).toMatchObject({ askable: true, star: false, band: expect.not.stringMatching(/^new$/) });
  expect(tile(skills, 'cy-1-3'), 'a skill without a question').toMatchObject({ askable: false, band: 'new', due: false });
  expect(skills.units.find(unit => unit.id === 'bc-u6')?.title, 'a unit that has only a number is named').toMatch(/^Unit 6: \S/);
  expect(skills.chosen).toEqual([]);

  await send(page, { type: 'star', skill: CHAIN, on: true });
  await part(page, 'skills', now => tile(now, CHAIN).star);
  expect(await own(page, 'prefs')).toEqual([expect.objectContaining({ stars: { [CHAIN]: true } })]);

  // A long press and a tap: the selection is the choice at once, and stays when the page is left.
  await send(page, { type: 'practise', program: null, skills: [CHAIN, 'bc-u3-implicit'] });
  expect((await part(page, 'skills', now => now.chosen.length > 0)).chosen).toEqual([CHAIN, 'bc-u3-implicit']);
  // Practise in the bar begins with it.
  await send(page, { type: 'practise', program: null, skills: [CHAIN], now: true });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect((await part(page, 'question', question => question.canPass)).skill.id).toBe(CHAIN);
  await answerOn(page);
  expect((await part(page, 'question', question => question.canPass)).skill.id, 'nothing else is asked').toBe(CHAIN);
  expect(await own(page, 'answer')).toEqual([expect.objectContaining({ skill: CHAIN })]);

  // The cross in the bar: everything again.
  await send(page, at('skills'));
  await send(page, { type: 'practise', program: null, skills: [] });
  await part(page, 'skills', now => now.chosen.length === 0);
});

test('a skill’s page is told its record, and Practise there asks that skill alone without changing the choice', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, on('skill', CHAIN));
  const skill = await part(page, 'skill', now => now.id === CHAIN);
  expect(skill).toMatchObject({ title: 'Chain rule', star: false, sheet: true, focus: [15, 25, 45] });
  expect(skill.unit).toMatch(/^Unit 3: \S/);
  expect(skill.last).toHaveLength(3);

  await send(page, { type: 'drill', skill: CHAIN });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect((await part(page, 'question', question => question.canPass))).toMatchObject({ skill: { id: CHAIN }, clock: null });
  expect(await own(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'skill', skills: [CHAIN] })]);
  await answerOn(page);
  expect((await part(page, 'question', question => question.canPass)).skill.id).toBe(CHAIN);

  // Left open, it waits: the page of the skill shows the answer, and the grid has no choice.
  await send(page, on('skill', CHAIN));
  expect((await part(page, 'skill', now => now.last.length === 4)).id).toBe(CHAIN);
  await send(page, at('skills'));
  expect((await part(page, 'skills')).chosen).toEqual([]);
  // Start on Practice is Next up again, whose first answer ends the set of the skill.
  await send(page, at('practice'));
  await part(page, 'practice');
  await start(page);
  await answer(page);
  await expect.poll(() => own(page, 'set_end')).toEqual([expect.objectContaining({ set: (await own(page, 'set_start'))[0].set })]);
  expect((await told(page)).signals).not.toContainEqual({ type: 'leave' });
});

test('a sheet is a page of its own: steps one by one, further examples, its reading written once, and quick checks that open the question page', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, on('sheet', CHAIN));
  expect(await part(page, 'document', document => document.serial === lastSerial())).toMatchObject({ skill: CHAIN, title: 'Chain rule' });
  await expect(page.locator('.Sheet__idea')).toBeVisible();
  await expect(page.locator('.SheetExample__try, .Sheet__more > p'), 'no sentence explains the page').toBeHidden();

  // It is read once its steps are shown and its end was on screen.
  await pass(page, 1);
  await button(page, sheetText.firstStep).click();
  await expect(page.locator('.SheetSteps li')).toHaveCount(1);
  await page.waitForTimeout(SETTLED);
  expect(await own(page, 'sheet'), 'a step is not shown yet').toEqual([]);
  await page.locator('.SheetExample__buttons .TrainerButton').first().click();
  await expect(page.locator('.SheetSteps li')).toHaveCount(2);
  await expect(page.locator('.SheetExample__answer')).toBeVisible();
  await button(page, fill(sheetText.answerChecks, { count: 2 })).scrollIntoViewIfNeeded();
  await expect.poll(() => own(page, 'sheet')).toEqual([expect.objectContaining({ skill: CHAIN, rev: 1 })]);
  expect((await own(page, 'sheet'))[0].ms).toBeGreaterThanOrEqual(MINUTE);

  await button(page, sheetText.moreExamples).click();
  await page.locator('.SheetMore__open').nth(1).click();
  await expect(page.locator('.SheetMore .SheetExample__prompt')).toBeVisible();
  await expect(page.locator('.SheetMore .SheetExample__prompt'), 'what a tap opened is brought into view').toBeInViewport();

  await button(page, fill(sheetText.answerChecks, { count: 2 })).click();
  await signalled(page, { type: 'open', page: 'question' });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect((await part(page, 'question', question => question.canPass)).skill.id).toBe(CHAIN);
  expect(await own(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'skill', skills: [CHAIN] })]);
  // Both are answered: the set is over, also where Next up is on, and its page says what it came to. Back from that is
  // the sheet, which offers them no more.
  await answerOn(page);
  await answer(page);
  await next(page).click();
  await signalled(page, { type: 'ended' });
  expect(await part(page, 'summary')).toMatchObject({ answers: 2, skills: [expect.objectContaining({ id: CHAIN })] });
  await send(page, at('summary'));
  await send(page, on('sheet', CHAIN));
  await expect(page.locator('.Sheet__idea')).toBeVisible();
  await expect(button(page, fill(sheetText.answerChecks, { count: 2 }))).toHaveCount(0);
  await expect(page.locator('.SheetSteps li'), 'the sheet is as it was left').toHaveCount(2);
  expect(await own(page, 'sheet')).toHaveLength(1);
});

test('Check on what is no number says so and leaves the field as it is, to be typed in again', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'drill', skill: CHAIN });
  await send(page, at('question'));
  // On to the first question that asks for a number.
  const field = page.locator('.PhoneEntry__field');
  for (let n = 0; n < 12; n++) {
    await expect(asked(page)).toBeVisible();
    await part(page, 'question', question => question.canPass);
    if (await field.count()) break;
    await answer(page);
    await next(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  const before = (await own(page, 'answer')).length;
  await field.click();
  await field.pressSequentially('ab');
  await page.locator('.PhoneEntry .PhoneButton').click();
  await expect(page.locator('.PhoneEntry__help')).toContainText(/number/i);
  // The keyboard of a phone stays with the field that has the focus.
  await expect(field).toBeFocused();
  await expect(field).toHaveValue('ab');
  await expect(verdict(page)).toHaveCount(0);
  expect(await own(page, 'answer')).toHaveLength(before);
  await field.fill('0');
  await page.locator('.PhoneEntry .PhoneButton').click();
  await expect(verdict(page)).toBeVisible();
  await expect(field, 'the answer is taken, and the keyboard would cover what is said of it').not.toBeFocused();
  expect(await own(page, 'answer')).toHaveLength(before + 1);
});

test('Read about it opens the sheet over the question at the trap the answer ran into, and the question stands where it was', async ({ page, appUrl }) => {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'drill', skill: CHAIN });
  await send(page, at('question'));
  // Wrong answers, until one runs into a trap that the sheet names. A typed answer names none, and there may be several in a row.
  let trap: string | null = null;
  for (let n = 0; n < 12; n++) {
    await expect(asked(page)).toBeVisible();
    await part(page, 'question', question => question.canPass);
    const choice = page.locator('.PhoneChoice').last();
    if (await choice.count()) {
      await choice.click();
      await page.waitForTimeout(SETTLED);
      await choice.locator('.PhoneChoice__answer').click();
    } else {
      await page.locator('.PhoneEntry__field').fill('0');
      await page.locator('.PhoneEntry .PhoneButton').click();
    }
    await expect(verdict(page)).toBeVisible();
    await page.waitForTimeout(SETTLED);
    trap = (await part(page, 'question', question => !question.canPass)).trap ?? null;
    if (trap !== null) break;
    await next(page).click();
    await expect(verdict(page)).toHaveCount(0);
  }
  expect(trap, 'a wrong answer of the bank names a trap').not.toBeNull();
  const words = await stem(page), answers = (await own(page, 'answer')).length;
  await page.evaluate(() => window.scrollTo(0, 120));
  const top = await page.evaluate(() => window.scrollY);

  await send(page, on('sheet', CHAIN, trap));
  await part(page, 'document', document => document.serial === lastSerial() && document.skill === CHAIN);
  await expect(page.locator('.Sheet__traps')).toBeVisible();
  await expect(page.locator(`.SheetTrap--yours[data-trap="${trap}"]`)).toBeInViewport();
  await expect(page.locator('.PhoneDoc__end'), 'nothing is begun over a question').toHaveCount(0);
  await pass(page, 1);
  await page.evaluate(() => window.scrollTo(0, document.documentElement.scrollHeight));
  await page.waitForTimeout(SETTLED);
  expect(await own(page, 'sheet'), 'what is read over a question is part of its set').toEqual([]);

  await send(page, at('question'));
  await expect(verdict(page)).toBeVisible();
  expect(await stem(page)).toBe(words);
  await expect.poll(() => page.evaluate(() => window.scrollY)).toBe(top);
  expect(await own(page, 'answer')).toHaveLength(answers);
  expect(await own(page, 'set_start')).toHaveLength(1);
});

test('a focus session: the sheet, the quick checks, questions under a clock, and at its time five more minutes or the end', async ({ page, appUrl }) => {
  test.setTimeout(60_000);
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'focus', skill: CHAIN, minutes: 15 });
  await send(page, at('question'));
  await expect(page.locator('.Sheet__idea')).toBeVisible();
  expect(await part(page, 'question', question => !!question.clock)).toMatchObject({ skill: { id: CHAIN }, canPass: false, sheet: false, clock: { runs: true, shown: true } });
  expect(await own(page, 'set_start')).toEqual([expect.objectContaining({ mode: 'focus', minutes: 15, skills: [CHAIN] })]);
  await part(page, 'document', document => document.serial === lastSerial());

  await pass(page, 1);
  await button(page, sheetText.allSteps).click();
  await button(page, fill(sheetText.goToChecks, { count: 2 })).scrollIntoViewIfNeeded();
  await expect.poll(() => own(page, 'sheet'), 'the sheet of a session is read as any other').toEqual([expect.objectContaining({ skill: CHAIN })]);
  await page.waitForTimeout(SETTLED);
  await button(page, fill(sheetText.goToChecks, { count: 2 })).click();
  await expect(asked(page)).toBeVisible();
  const clock = (await part(page, 'question', question => question.canPass)).clock!;
  expect(clock.left).toBeLessThanOrEqual(14 * MINUTE);
  expect(clock.left).toBeGreaterThan(13 * MINUTE);

  // The clock is put away, and that is kept.
  await send(page, { type: 'clock', shown: false });
  await part(page, 'question', question => question.clock?.shown === false);
  await answerOn(page);
  await answerOn(page);

  // Back goes to the page of the skill, where the time stands still. The session is open there and is gone on with.
  const words = await stem(page);
  await send(page, on('skill', CHAIN));
  expect((await part(page, 'question', question => question.clock?.runs === false)).clock!.shown).toBe(false);
  const before = (await part(page, 'question')).clock!.left;
  expect((await part(page, 'skill', skill => skill.id === CHAIN && skill.open)).open).toBe(true);
  await pass(page, 3);
  await send(page, { type: 'focus', skill: CHAIN, minutes: null });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  expect(await stem(page)).toBe(words);
  const after = (await part(page, 'question', question => question.clock?.runs === true)).clock!.left;
  expect(before - after).toBeLessThan(MINUTE);
  expect(await own(page, 'set_start')).toHaveLength(1);

  // The app is opened again at the question, as it is where Next up is on: that is Next up's question, as after Start.
  // The session waits on the page of its skill, and goes on from there as it was.
  await page.evaluate(first => sessionStorage.setItem('e2e:hello', first), JSON.stringify([LOOK, at('question')].map(intent => JSON.stringify(intent))));
  await page.reload();
  await expect(asked(page)).toBeVisible();
  expect((await part(page, 'question', question => question.canPass)).clock ?? null).toBeNull();
  await send(page, on('skill', CHAIN));
  expect((await part(page, 'skill', skill => skill.id === CHAIN && skill.open)).open).toBe(true);
  await send(page, { type: 'focus', skill: CHAIN, minutes: null });
  await send(page, at('question'));
  await part(page, 'question', question => question.clock?.runs === true);
  await expect(asked(page)).toBeVisible();
  expect(await stem(page)).toBe(words);
  expect((await part(page, 'question', question => question.canPass)).clock).toMatchObject({ runs: true, shown: false });
  expect(await own(page, 'set_start')).toHaveLength(1);

  // The question that is open when the time runs out can be finished. Then the choice.
  await pass(page, 16);
  await answer(page);
  await next(page).click();
  await expect(page.getByRole('heading', { name: sheetText.timeUp })).toBeVisible();
  expect(await part(page, 'question', question => question.clock?.left === 0)).toMatchObject({ canPass: false, clock: { runs: false } });
  await page.waitForTimeout(SETTLED);
  await button(page, fill(sheetText.addMinutes, { minutes: 5 })).click();
  await expect(asked(page)).toBeVisible();
  expect((await part(page, 'question', question => question.canPass)).clock!.left).toBeGreaterThan(4 * MINUTE);
  await pass(page, 6);
  await answer(page);
  await next(page).click();
  await expect(page.getByRole('heading', { name: sheetText.timeUp })).toBeVisible();
  await page.waitForTimeout(SETTLED);
  await button(page, sheetText.stop).click();
  await signalled(page, { type: 'ended' });
  await expect.poll(() => own(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'time' })]);
  expect(await part(page, 'summary')).toMatchObject({ answers: 4, skills: [expect.objectContaining({ id: CHAIN })] });
  await send(page, at('practice'));
  expect((await part(page, 'practice', practice => practice.today.answers === 4)).next).toBeTruthy();

  // Again on the page of what it came to: a session as long as that one, not what Start begins otherwise.
  await send(page, at('summary'));
  await send(page, { type: 'start' });
  await send(page, at('question'));
  await expect(page.locator('.Sheet__idea')).toBeVisible();
  await expect.poll(() => own(page, 'set_start')).toEqual([1, 2].map(() => expect.objectContaining({ mode: 'focus', minutes: 15, skills: [CHAIN] })));
  await expect.poll(async () => (await told(page)).parts.summary ?? null).toBeNull();
});
