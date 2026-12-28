import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { answer, asked, at, LOOK, next, own, part, phone, PHONE, restart, send, SETTLED, told, verdict } from './support/trainer-phone.ts';
import type { Signal } from '../src/shell/phone/contract.ts';
import { paperText } from '../src/text/trainer-paper.ts';

/**
 * The scratch paper (#721) and the calculator (#718) on the phone, on the built page over the fakes of the app's native
 * bridge and the fixture bank. The test plays the native side, and its mouse is the finger. Every learner is made up.
 */
test.use(PHONE);
test.beforeEach(restart);

/** Skills of the fixture bank: number answers with a calculator, choices with one, Calculus without one, and no math. */
const NUMBERS = 'sat-m-a-01', CHOICES = 'sat-m-a-02', NO_TOOL = 'bc-u6-ftc-evaluate', TOLERANT = 'bc-u3-implicit', NO_MATH = 'cy-1-1';

/** A question of that skill is on the page. */
async function drill(page: Page, appUrl: string, skill: string) {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, { type: 'drill', skill });
  await send(page, at('question'));
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
}
/** A question of SAT Math in a set that is still open when the app comes back. */
async function inMath(page: Page, appUrl: string) {
  await phone(page, appUrl);
  await part(page, 'practice');
  await send(page, at('question'));
  await send(page, { type: 'start-in', program: 'sat-math' });
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
}
/** What moves has moved: the keys came up, or went. */
const moved = (page: Page) => page.waitForTimeout(320);
const row = (page: Page) => page.locator('.PaperRow__open');
async function openPaper(page: Page) {
  await row(page).click();
  await expect(page.locator('.Paper')).toBeVisible();
  await moved(page);
}

const center = async (page: Page, selector: string) => {
  const box = (await page.locator(selector).first().boundingBox())!;
  return [box.x + box.width / 2, box.y + box.height / 2] as const;
};
/** A finger on a key and off it. `keys` is the paper's, the calculator's or the number's. */
async function tap(page: Page, id: string, keys = '.PaperKeys') {
  await page.mouse.move(...await center(page, `${keys} [data-key="${id}"]`));
  await page.mouse.down();
  await page.mouse.up();
}
const type = async (page: Page, ids: string[], keys = '.PaperKeys') => { for (const id of ids) await tap(page, id, keys); };
/** A finger on a key and away from it, and still down. */
async function flickTo(page: Page, id: string, dx: number, dy: number, keys = '.PaperKeys') {
  const [x, y] = await center(page, `${keys} [data-key="${id}"]`);
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.mouse.move(x + dx, y + dy, { steps: 3 });
}
async function flick(page: Page, id: string, dx: number, dy: number, keys = '.PaperKeys') {
  await flickTo(page, id, dx, dy, keys);
  await page.mouse.up();
}
/** One of two fingers on the paper's keys. */
const finger = (page: Page, pointer: number, kind: 'pointerdown' | 'pointerup', id: string) => page.evaluate(([pointer, kind, id]) => {
  const key = document.querySelector<HTMLElement>(`.PaperKeys [data-key="${id}"]`)!, box = key.getBoundingClientRect();
  key.dispatchEvent(new PointerEvent(kind, { pointerId: pointer, pointerType: 'touch', isPrimary: pointer === 1, clientX: box.left + box.width / 2, clientY: box.top + box.height / 2, bubbles: true, cancelable: true }));
}, [pointer, kind, id] as const);

/** The lines of the paper as they are kept on the device: the keys' signs, and ✎ for what a finger wrote. */
async function kept(page: Page): Promise<string[]> {
  await page.clock.runFor(300);
  return page.evaluate(() => {
    const notes = JSON.parse(localStorage.getItem('apcy:trainer-notes') ?? '[]') as [string, { paper?: (string | object)[][] }][];
    const paper = notes.reverse().find(([, note]) => note.paper)?.[1].paper ?? [];
    return paper.map(line => line.map(token => typeof token === 'string' ? token : '✎').join(' '));
  });
}
/** The strip of letters, or of signs, that a held key puts in the place of the question's line. */
const more = (page: Page) => page.locator('.PaperGiven--more');
const signs = (page: Page) => more(page).locator('.PaperGiven__chip').evaluateAll(chips => chips.map(chip => chip.textContent!.trim()));
/** A finger rests on a key until it shows what it holds, and is lifted where it was. */
async function hold(page: Page, id: string) {
  await flickTo(page, id, 0, 0);
  await page.clock.runFor(500);
  await expect(more(page)).toBeVisible();
  await page.mouse.up();
}
const layers = async (page: Page, count: number) => { await part(page, 'question', question => (question.layers ?? 0) === count); };
const back = (page: Page) => send(page, { type: 'back', move: 'done', by: 1 });
const ticks = async (page: Page) => (await told(page)).signals.filter((signal: Signal) => signal.type === 'haptic' && signal.kind === 'key').length;
/** The calculator's row with the caret: which one, and what is in it. */
const here = (page: Page) => page.locator('.PaperCalc__row').evaluateAll(rows => { const place = rows.findIndex(row => row.classList.contains('PaperCalc__row--here')); return { place, text: rows[place]?.querySelector('.PaperCalc__field')?.textContent?.trim() ?? null }; });
/** What the calculator has worked out has been drawn. */
async function worked(page: Page) {
  await page.clock.runFor(700);
  await page.waitForTimeout(250);
  await page.clock.runFor(700);
}

test('a question that is not math has no paper and no calculator', async ({ page, appUrl }) => {
  await drill(page, appUrl, NO_MATH);
  await page.clock.runFor(3000);
  await expect(page.locator('.PaperRow')).toHaveCount(0);
  await expect(page.locator('.PhonePad, .Paper, .PaperDesk')).toHaveCount(0);
});

test('the paper and the calculator are fetched when a math question is drawn and the page is idle, and are no part of what is loaded at the start', async ({ page, appUrl }) => {
  // What the document held each time a part of them was asked for.
  const rows: number[] = [], fetched: string[] = [];
  await page.route(/\/paper\.(js|css)$/, async route => {
    rows.push(await page.locator('.PaperRow').count());
    fetched.push(route.request().url().split('/').pop()!);
    await route.continue();
  });
  await drill(page, appUrl, CHOICES);
  await expect(row(page)).toHaveText(paperText.paper);
  await expect(page.locator('.PaperRow__tool')).toBeVisible();
  await page.clock.runFor(2000);
  await expect.poll(() => [...fetched].sort()).toEqual(['paper.css', 'paper.js']);
  expect(rows.every(count => count > 0), 'a math question was on the page before they were fetched').toBe(true);
  // It is in the page's flow, after the answers, and not fixed to the screen.
  expect(await page.locator('.PaperRow').evaluate(box => getComputedStyle(box).position)).toBe('static');
  expect(await page.locator('.PaperRow').evaluate(box => !!(box.compareDocumentPosition(document.querySelector('.PhoneChoice:last-of-type')!) & Node.DOCUMENT_POSITION_PRECEDING))).toBe(true);
});

test('Calculus without a calculator has the paper and no calculator', async ({ page, appUrl }) => {
  await drill(page, appUrl, NO_TOOL);
  await expect(row(page)).toBeVisible();
  await expect(page.locator('.PaperRow__tool')).toHaveCount(0);
  await openPaper(page);
  await expect(page.locator('.Paper__tool')).toHaveCount(0);
});

test('open key rows tell the native side their current bounds and clear them when closed', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  const bounds = await page.locator('.PaperKeys').evaluate(box => {
    const rows = [...box.querySelectorAll<HTMLElement>('[data-key]')];
    return [rows[0].getBoundingClientRect().top, rows.slice(-1)[0].getBoundingClientRect().bottom];
  });
  await expect.poll(async () => (await told(page)).exclusions.length).toBeGreaterThan(0);
  await expect.poll(async () => (await told(page)).exclusions.slice(-1)[0]).toEqual(bounds);
  await back(page);
  await expect.poll(async () => (await told(page)).cleared).toBeGreaterThan(0);
});

test('keys write at once, a flick takes the sign it shows while the finger is down, a held key shows its signs and any letter, and each key ticks', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await layers(page, 1);
  const before = await ticks(page);
  await type(page, ['2', 'x', 'plus', '3', 'equals', '7']);
  expect(await kept(page)).toEqual(['2 x + 3 = 7']);
  expect(await ticks(page)).toBe(before + 6);
  await expect(page.locator('.PaperLine--live')).toHaveAttribute('role', 'math');

  await tap(page, 'enter');
  // The sign a flick will take stands over the key while the finger is down, and is written when it is let go.
  await flickTo(page, 'x', 0, -30);
  await expect(page.locator('.PaperKeys [data-key="x"] .PhoneKey__pop--taken')).toHaveText('x²');
  expect((await kept(page))[1]).toBe('');
  await page.mouse.up();
  await expect(page.locator('.PhoneKey__pop')).toHaveCount(0);
  await flick(page, 'plus', 0, -30);
  await flick(page, 'x', 30, 0);
  await flick(page, 'over', 0, -30);
  await tap(page, '2');
  expect((await kept(page))[1]).toBe('x ^ 2 › ± | √ 2');

  // Held, a key shows all its signs around it, and `x` the letters in the place of the question's line. Let go where
  // it was, it writes nothing: the letter that is tapped is written, and the question's line is back.
  await page.mouse.move(...await center(page, '.PaperKeys [data-key="x"]'));
  await page.mouse.down();
  await page.clock.runFor(500);
  await expect(page.locator('.PaperKeys [data-key="x"] .PhoneKey__around .PhoneKey__pop')).toHaveText(['x²', '|']);
  await expect(more(page)).toBeVisible();
  await page.mouse.up();
  expect((await kept(page))[1]).toBe('x ^ 2 › ± | √ 2');
  expect((await signs(page)).slice(0, 12)).toEqual(['a', 'b', 'c', 'd', 'h', 'k', 'm', 'n', 'p', 'r', 't', 'θ']);
  expect(await signs(page), 'a letter that has a key is not said twice').not.toContain('x');
  const strip = (await more(page).boundingBox())!, keys = (await page.locator('.PaperKeys').boundingBox())!;
  expect(Math.abs(strip.y + strip.height - keys.y), 'the letters lie on the keys, under the thumb').toBeLessThan(2);
  const ticked = await ticks(page);
  await more(page).locator('.PaperGiven__chip').nth(1).click();
  expect((await kept(page))[1]).toBe('x ^ 2 › ± | √ 2 b');
  expect(await ticks(page)).toBe(ticked + 1);
  await expect(more(page)).toHaveCount(0);
  await expect(page.locator('.PaperGiven__whole')).toBeVisible();

  // Delete takes back the last key, and an empty line gives way to the one above.
  await type(page, Array<string>(8).fill('back'));
  expect(await kept(page)).toEqual(['2 x + 3 = 7', '']);
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['2 x + 3 = 7']);

  // The parenthesis key opens and closes by itself; a flick from it writes the one or the other outright.
  await tap(page, 'enter');
  await flick(page, 'bracket', -30, 0);
  await tap(page, 'x');
  await flick(page, 'bracket', -30, 0);
  await tap(page, '2');
  await flick(page, 'bracket', 30, 0);
  await tap(page, 'bracket');
  expect((await kept(page))[1]).toBe('( x ( 2 ) )');

  // Capitals are one tap more. `=` holds the signs that are no flick away.
  await tap(page, 'enter');
  await hold(page, 'y');
  await more(page).locator('.PaperGiven__case').click();
  await expect(more(page).locator('.PaperGiven__case')).toHaveAttribute('aria-pressed', 'true');
  expect((await signs(page)).slice(0, 4)).toEqual(['A', 'B', 'C', 'D']);
  await more(page).locator('.PaperGiven__chip').first().click();
  await hold(page, 'equals');
  expect(await signs(page)).toEqual(['≤', '≥', '≠', '≈', '<', '>']);
  await expect(more(page).locator('.PaperGiven__case')).toHaveCount(0);
  await more(page).locator('.PaperGiven__chip').nth(2).click();
  // Any key puts the letters away, and a flick from the held key is still a flick.
  await hold(page, 'x');
  await tap(page, '2');
  await expect(more(page)).toHaveCount(0);
  // Held once more, the key puts them away again and nothing is written.
  await hold(page, 'x');
  await flickTo(page, 'x', 0, 0);
  await page.clock.runFor(500);
  await expect(more(page)).toHaveCount(0);
  await page.mouse.up();
  await flickTo(page, 'x', 0, 0);
  await page.clock.runFor(500);
  await expect(more(page)).toBeVisible();
  await page.mouse.move(...(await center(page, '.PaperKeys [data-key="x"]')).map((at, way) => at - 30 * way) as [number, number], { steps: 3 });
  await page.mouse.up();
  await expect(more(page)).toHaveCount(0);
  expect((await kept(page))[2]).toBe('A ≠ 2 x ^ 2 ›');

  // SAT Math: `y` and the inequalities have keys of their own, and no key is for an integral.
  await tap(page, 'enter');
  await tap(page, 'y');
  await flick(page, 'y', 0, -30);
  await flick(page, 'y', 30, 0);
  await tap(page, 'less');
  await flick(page, 'less', 0, -30);
  await flick(page, 'less', 30, 0);
  await flick(page, 'less', 0, 30);
  await flick(page, 'point', 0, -30);
  await flick(page, 'equals', -30, 0);
  await flick(page, 'equals', 30, 0);
  await tap(page, '5');
  await flick(page, 'over', 0, 30);
  expect((await kept(page))[3]).toBe('y y ^ 2 › π < ≤ > ≥ , < > 5 %');
  await expect(page.locator('.PaperKeys [data-key="integral"], .PaperKeys [data-key="e"]')).toHaveCount(0);
});

test('Calculus has its own three keys above the pencil, and every other key where it is in SAT Math', async ({ page, appUrl }) => {
  const places = () => page.locator('.PaperKeys .PhoneKey').evaluateAll(keys => Object.fromEntries(keys.map(key => { const box = key.getBoundingClientRect(); return [(key as HTMLElement).dataset.key!, [Math.round(box.left), Math.round(box.top)]]; })));
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  const sat = await places();
  await back(page);
  await send(page, { type: 'drill', skill: NO_TOOL });
  await expect(asked(page)).toBeVisible();
  await part(page, 'question', question => question.canPass);
  await openPaper(page);
  const bc = await places();
  expect(Object.keys(bc).filter(id => !(id in sat))).toEqual(['e', 'integral']);
  expect(Object.keys(sat).filter(id => !(id in bc))).toEqual(['y', 'less']);
  for (const id of Object.keys(bc).filter(id => id in sat)) expect(bc[id], id).toEqual(sat[id]);
  expect([bc.e, bc.integral]).toEqual([sat.y, sat.less]);

  await flick(page, 'x', 30, 0);
  await flick(page, 'x', -30, 0);
  await flick(page, 'x', 0, 30);
  await flick(page, 'e', 30, 0);
  await flick(page, 'equals', -30, 0);
  await flick(page, 'equals', 30, 0);
  expect(await kept(page)).toEqual(['y u d x π < >']);
  // The constant of an integral, the time and the letter that left its key come first.
  await hold(page, 'x');
  expect((await signs(page)).slice(0, 4)).toEqual(['C', 't', 'v', 'a']);
  expect(await signs(page)).not.toContain('u');
});

test('a line with a fraction is taller and stands clear of the lines over and under it, and low parentheses stand close', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await type(page, ['1', '2', 'over', '1', '6', 'equals', '3', 'over', '4', 'enter', '1', '6', 'over', 'bracket', '1', 'minus', '3', 'over', '4', 'bracket', 'enter', 'bracket', 'x', 'minus', '2', 'bracket']);
  const drawn = await page.locator('.PaperLine').evaluateAll(lines => lines.map(line => {
    const boxes = [...line.querySelectorAll('math')].map(math => math.getBoundingClientRect());
    return { top: Math.min(...boxes.map(box => box.top)), bottom: Math.max(...boxes.map(box => box.bottom)) };
  }));
  expect(drawn).toHaveLength(3);
  expect(drawn[1].top - drawn[0].bottom).toBeGreaterThanOrEqual(6);
  expect(drawn[2].top - drawn[1].bottom).toBeGreaterThanOrEqual(6);
  // A parenthesis around letters is one letter high: it is not stretched, and so it is not set apart.
  await expect(page.locator('.PaperLine--live mo[stretchy="false"]')).toHaveText(['(', ')']);
});

test('two thumbs typing fast lose nothing: the second finger down completes the first key', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  // x waits for a flick while its finger is down. The next finger takes it as it is.
  await finger(page, 1, 'pointerdown', 'x');
  expect(await kept(page)).toEqual([]);
  await finger(page, 2, 'pointerdown', 'plus');
  expect(await kept(page)).toEqual(['x']);
  await finger(page, 1, 'pointerup', 'x');
  await finger(page, 3, 'pointerdown', '2');
  await finger(page, 2, 'pointerup', 'plus');
  await finger(page, 3, 'pointerup', '2');
  expect(await kept(page)).toEqual(['x + 2']);
  // A key with no flick is written on touch, before the finger leaves.
  await finger(page, 1, 'pointerdown', '7');
  expect(await kept(page)).toEqual(['x + 2 7']);
  await finger(page, 1, 'pointerup', '7');
  expect(await kept(page)).toEqual(['x + 2 7']);
});

test('a piece of an older line is written again by a tap, and same copies the rest of the line above', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await type(page, ['3', 'x', 'minus', '5', 'equals', '1', '6', 'enter']);
  await expect(page.locator('.PaperLine:not(.PaperLine--live) button.PaperPiece').first()).toHaveAccessibleName(/^Write /);
  // The first piece of the line above, then the rest of that line from its equals sign on.
  await page.locator('.PaperLine:not(.PaperLine--live) button.PaperPiece').first().click();
  expect((await kept(page))[1]).toBe('3');
  await tap(page, 'same');
  expect(await kept(page)).toEqual(['3 x − 5 = 1 6', '3 = 1 6']);
  // An empty line takes all of the line above.
  await type(page, ['enter', 'same']);
  expect(await kept(page)).toEqual(['3 x − 5 = 1 6', '3 = 1 6', '3 = 1 6']);
  // Nothing is worked out for the learner: the paper has what was typed and no more.
  await expect(page.locator('.Paper__sheet .PaperLine')).toHaveCount(3);
});

test('chips and old pieces take a short hold on pointer up, while a sideways chip swipe writes nothing', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  const chip = page.locator('.PaperGiven__chip:not(.PaperGiven__chip--shown)').first();
  await flick(page, 'x', 0, -30);
  await page.mouse.move(...await center(page, '.PaperGiven__chip:not(.PaperGiven__chip--shown)'));
  await page.mouse.down();
  await page.clock.runFor(300);
  await page.mouse.up();
  expect((await kept(page))[0].length).toBeGreaterThan(0);
  await expect(page.locator('.Paper')).not.toHaveClass(/Paper--peek/);

  const before = await kept(page);
  const box = (await chip.boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2 + 30, box.y + box.height / 2, { steps: 3 });
  await page.mouse.up();
  expect(await kept(page)).toEqual(before);

  await tap(page, 'enter');
  await type(page, ['4', 'x', 'enter']);
  const old = page.locator('.PaperLine:not(.PaperLine--live) button.PaperPiece').first();
  const oldBox = (await old.boundingBox())!;
  await page.mouse.move(oldBox.x + oldBox.width / 2, oldBox.y + oldBox.height / 2);
  await page.mouse.down();
  await page.clock.runFor(300);
  await page.mouse.up();
  expect((await kept(page)).slice(-1)[0]).not.toBe('');
});

test('a chip touch ignores its late click at 50, 300 and 600 ms', async ({ page, appUrl }) => {
  await drill(page, appUrl, TOLERANT);
  await openPaper(page);
  const chip = page.locator('.PaperGiven__chip').first();
  await expect(chip).toBeVisible();
  for (const delay of [50, 300, 600]) {
    const before = await kept(page);
    await chip.dispatchEvent('pointerdown', { pointerId: 7, pointerType: 'touch', clientX: 10, clientY: 10 });
    await chip.dispatchEvent('pointerup', { pointerId: 7, pointerType: 'touch', clientX: 10, clientY: 10 });
    const written = await kept(page);
    expect(written).not.toEqual(before);
    await page.clock.runFor(delay);
    await chip.dispatchEvent('click', { detail: 1 });
    expect(await kept(page), `late click after ${delay} ms`).toEqual(written);
  }
});

test('held delete stops at its own line, and a new press reaches the line above', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await type(page, ['8', 'x', 'plus', '2', 'enter', '7', 'x', 'plus', '4']);
  await flickTo(page, 'back', 0, 0);
  await page.clock.runFor(1800);
  await page.mouse.up();
  expect(await kept(page)).toEqual(['8 x + 2', '']);
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['8 x + 2']);
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['8 x +']);
});

test('the paper keeps its live line in view when the window is resized at the bottom', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  for (let line = 0; line < 12; line++) await type(page, ['2', 'x', 'enter']);
  const sheet = page.locator('.Paper__sheet');
  await sheet.evaluate(node => { const box = node as HTMLElement; box.scrollTop = box.scrollHeight; });
  await page.setViewportSize({ width: 412, height: 620 });
  await moved(page);
  expect(await sheet.evaluate(node => {
    const box = node as HTMLElement;
    return box.scrollHeight - box.scrollTop - box.clientHeight;
  })).toBeLessThanOrEqual(4);
});

test('checking an answer puts the paper and calculator away and leaves the explanation and Next visible', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await page.locator('.PaperRow__tool').click();
  await expect(page.locator('.PaperDesk')).toBeVisible();
  const choice = page.locator('.PhoneChoice').first();
  await choice.click();
  await page.clock.runFor(SETTLED);
  await choice.locator('.PhoneChoice__check').click();
  await expect(page.locator('.PaperDesk, .Paper')).toHaveCount(0);
  await expect(page.locator('.PhoneDoc__explanation')).toBeVisible();
  await expect(next(page)).toBeVisible();
  await row(page).click();
  await expect(page.locator('.Paper')).toBeVisible();
});

test('the question is a line over the keys: its formulas are written by a tap, held it shows the whole question, and a tap beside them opens it to be answered', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  const first = await page.locator('.PhoneChoice').first().innerText();
  await openPaper(page);
  const chip = page.locator('.PaperGiven__chip:not(.PaperGiven__chip--shown)').first();
  await expect(chip).toBeVisible();
  // Its lone letters that have no key come first, then its numbers, then its formulas.
  const kinds = await page.locator('.PaperGiven__chip').evaluateAll(chips => chips.map(chip => { const said = chip.getAttribute('aria-label')!.replace(/^Write /, ''); return /^[a-zA-Z]$/.test(said) ? 0 : /^[\d.]+$/.test(said) ? 1 : 2; }));
  expect(kinds).toEqual([0, 2]);
  await chip.click();
  expect((await kept(page))[0].length).toBeGreaterThan(0);

  // The way to the whole question stays in its place while a line that is longer than the screen is moved under it.
  expect(await page.locator('.PaperGiven').evaluate(line => {
    const box = line as HTMLElement, arrow = box.querySelector('.PaperGiven__whole')!;
    box.style.maxWidth = '120px';
    box.scrollLeft = 80;
    const at = arrow.getBoundingClientRect(), from = box.getBoundingClientRect();
    const top = document.elementFromPoint(at.left + at.width / 2, at.top + at.height / 2);
    box.scrollLeft = 0;
    box.style.maxWidth = '';
    return { left: Math.round(at.left - from.left), onTop: arrow.contains(top) };
  })).toEqual({ left: 4, onTop: true });

  // Held: the paper and the keys are out of the way for as long as the finger rests, and nothing is written.
  const written = await kept(page);
  await page.mouse.move(...await center(page, '.PaperGiven__chip'));
  await page.mouse.down();
  await page.clock.runFor(500);
  await expect(page.locator('.Paper')).toHaveClass(/Paper--peek/);
  await expect(page.locator('.PaperKeys')).toBeHidden();
  await expect(page.locator('.PhoneChoice').first()).toBeVisible();
  await page.mouse.up();
  await expect(page.locator('.Paper')).not.toHaveClass(/Paper--peek/);
  expect(await kept(page)).toEqual(written);

  // The whole question, low on the screen: the same answers, to choose, to check and to go on from.
  await page.locator('.PaperGiven__whole').click();
  await layers(page, 2);
  await expect(page.locator('.Paper')).toHaveCount(0);
  await expect(page.locator('.PhoneDoc')).toHaveClass(/PhoneDoc--low/);
  expect(await page.locator('.PhoneChoice').first().innerText()).toBe(first);
  const last = (await page.locator('.PaperRow').boundingBox())!;
  expect(last.y + last.height, 'the question stands at the bottom of the screen').toBeGreaterThan(PHONE.viewport.height - 80);
  await answer(page);
  expect(await own(page, 'answer')).toHaveLength(1);
  // Check puts the open tools away. The paper itself is still kept and its row opens it again.
  await expect(page.locator('.Paper')).toHaveCount(0);
  await row(page).click();
  await expect(page.locator('.Paper')).toBeVisible();
  // Back closes the reopened paper, and the paper remains on the question's page.
  await back(page);
  await expect(page.locator('.Paper')).toHaveCount(0);
  await layers(page, 0);
  await expect(next(page)).toBeVisible();
});

test('while the paper leaves room the question’s words stand at its top, go in one step when the lines need the room, and come back', async ({ page, appUrl }) => {
  await drill(page, appUrl, TOLERANT);
  const words = await page.locator('.PhoneDoc__stem').innerText();
  await openPaper(page);
  const top = page.locator('.Paper__asked');
  await expect(top).toBeVisible();
  expect(await top.innerText()).toBe(words);
  const given = (await page.locator('.Paper__given').boundingBox())!;

  // A formula in the words is written by a tap, as its chip in the line is.
  await top.locator('.Math').first().click();
  expect((await kept(page))[0].length).toBeGreaterThan(0);

  let lines = 0;
  for (; lines < 30 && await top.isVisible(); lines += 1) await type(page, ['2', 'x', 'enter']);
  expect(lines).toBeGreaterThan(3);
  expect(lines).toBeLessThan(30);
  // No cut piece: they are whole or not there. The line over the keys has not moved.
  await expect(top).toBeHidden();
  expect(await page.locator('.Paper__given').boundingBox()).toEqual(given);
  await type(page, Array<string>(9).fill('back'));
  await expect(top).toBeVisible();
  const sheet = (await page.locator('.Paper__sheet .PaperLine').first().boundingBox())!, box = (await top.boundingBox())!;
  expect(sheet.y, 'the words stand clear of the first line').toBeGreaterThanOrEqual(box.y + box.height);
});

test('a finger writes large over the paper and the ink shrinks onto the line a moment after its last stroke', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await type(page, ['2', 'ink']);
  const area = page.locator('.PaperInkArea');
  await expect(area).toBeVisible();
  // The keys make room: a few stay, for the end of the writing, a slip and a new line.
  await expect(page.locator('.PaperKeys [data-key="x"]')).toHaveCount(0);
  await expect(page.locator('.PaperKeys [data-key="back"]')).toBeVisible();
  const ink = page.locator('.PaperLine--live .PaperInk');
  const stroke = async (points: [number, number][]) => {
    await page.mouse.move(...points[0]);
    await page.mouse.down();
    for (const point of points.slice(1)) await page.mouse.move(...point, { steps: 4 });
    await page.mouse.up();
  };

  // A stroke that begins at the side of the screen is the system's Back.
  await stroke([[8, 300], [120, 310]]);
  await expect(area.locator('polyline')).toHaveCount(0);

  await stroke([[150, 300], [190, 350], [210, 290]]);
  await page.clock.runFor(2050);
  await expect(ink).toHaveCount(0);
  await page.clock.runFor(80);
  await page.clock.runFor(200);
  await expect(ink).toHaveCount(1);
  expect(await kept(page)).toEqual(['2 ✎']);
  await expect(page.locator('.PaperLine--live')).toHaveAccessibleName(new RegExp(paperText.ink));

  await stroke([[40, 320], [200, 300], [380, 330]]);
  await page.clock.runFor(2130);
  await page.clock.runFor(200);
  await expect(ink).toHaveCount(2);

  // Delete takes back the last thing written, ink or key: first a stroke that still stands large, then what is on the line.
  await tap(page, 'back');
  await expect(ink).toHaveCount(1);
  await stroke([[150, 300], [190, 350]]);
  await stroke([[230, 300], [260, 350]]);
  await expect(area.locator('polyline')).toHaveCount(2);
  await tap(page, 'back');
  await expect(area.locator('polyline')).toHaveCount(1);
  await tap(page, 'back');
  await expect(area.locator('polyline')).toHaveCount(0);
  await page.clock.runFor(3000);
  await expect(ink).toHaveCount(1);
  // A new line takes what the finger wrote first: it belongs to the line that ends.
  await stroke([[150, 300], [190, 350]]);
  await tap(page, 'enter');
  expect(await kept(page)).toEqual(['2 ✎ ✎', '']);
  await tap(page, 'back');
  await tap(page, 'back');
  await expect(ink).toHaveCount(1);
  await tap(page, 'ink');
  await expect(area).toHaveCount(0);
  await type(page, ['plus', '1']);
  expect(await kept(page)).toEqual(['2 ✎ + 1']);
});

test('with animations removed the ink is on the line with no flight, and the keys do not slide', async ({ page, appUrl }) => {
  await page.emulateMedia({ reducedMotion: 'reduce' });
  await drill(page, appUrl, CHOICES);
  await row(page).click();
  expect(await page.locator('.PaperKeys').evaluate(keys => getComputedStyle(keys).animationName)).toBe('none');
  expect(await page.locator('.Paper__sheet').evaluate(sheet => getComputedStyle(sheet).animationName)).toBe('none');
  await type(page, ['ink']);
  await page.mouse.move(150, 300);
  await page.mouse.down();
  await page.mouse.move(200, 340, { steps: 4 });
  await page.mouse.up();
  await page.clock.runFor(2130);
  await expect(page.locator('.PaperLine--live .PaperInk')).toHaveCount(1);
  expect(await kept(page)).toEqual(['✎']);
});

test('the calculator lies over the question and over the paper, keeps what was typed, and gives the paper nothing by itself', async ({ page, appUrl }) => {
  await inMath(page, appUrl);
  // Over the question, without the paper.
  await page.locator('.PaperRow__tool').click();
  await expect(page.locator('.PaperDesk')).toBeVisible();
  await moved(page);
  await layers(page, 1);
  await type(page, ['3', '7', 'minus', '2', 'enter'], '.CalcKeys');
  await type(page, ['ans', 'over', '5', 'enter'], '.CalcKeys');
  await worked(page);
  await expect(page.locator('.PaperCalc__row').nth(0).locator('.PaperCalc__end')).toHaveText('=35');
  await expect(page.locator('.PaperCalc__row').nth(1).locator('.PaperCalc__end')).toHaveText('=7');
  // The graph is there while the caret is in a row that draws. Three rows that hold something are kept, over an empty one.
  await flick(page, 'x', 0, -30, '.CalcKeys');
  await type(page, ['minus', '3'], '.CalcKeys');
  await worked(page);
  await expect(page.locator('.PaperGraph')).toBeVisible();
  await tap(page, 'enter', '.CalcKeys');
  await worked(page);
  await expect(page.locator('.PaperGraph')).toHaveCount(0);
  await expect(page.locator('.PaperCalc__row')).toHaveCount(4);
  // The row that is written in is whole and in sight under two rows with a fraction.
  expect(await page.locator('.PaperCalc__rows').evaluate(rows => { const here = rows.querySelector('.PaperCalc__row--here')!.getBoundingClientRect(), box = rows.getBoundingClientRect(); return here.top >= box.top - 1 && here.bottom <= box.bottom + 1; })).toBe(true);
  await expect(page.locator('.PaperCalc__end').filter({ hasText: /^=35$/ })).toHaveCount(1);
  await back(page);
  await expect(page.locator('.PaperDesk')).toHaveCount(0);
  await layers(page, 0);

  // Over the paper: its rows are there again, and the paper's lines are what the learner typed.
  await openPaper(page);
  await type(page, ['5', 'x', 'equals']);
  await page.locator('.Paper__tool').click();
  await expect(page.locator('.PaperCalc')).toBeVisible();
  await moved(page);
  await layers(page, 2);
  await worked(page);
  await expect(page.locator('.PaperCalc__end').filter({ hasText: /^=7$/ })).toHaveCount(1);
  // The graph that was kept does not cover the paper: the caret is in an empty row, and the lines are in sight.
  await expect(page.locator('.PaperGraph')).toHaveCount(0);
  await expect(page.locator('.PaperLine--live')).toBeVisible();
  expect(await here(page)).toEqual({ place: 3, text: '' });
  // In the row that draws, the graph is there again.
  await page.locator('.PaperCalc__row').nth(2).locator('.PaperCalc__field').click();
  await worked(page);
  await expect(page.locator('.PaperGraph')).toBeVisible();
  await page.locator('.PaperCalc__row').nth(3).locator('.PaperCalc__field').click();
  await expect(page.locator('.PaperGraph')).toHaveCount(0);
  expect(await kept(page)).toEqual(['5 x =']);
  expect(await page.evaluate(() => localStorage.getItem('apcy:calculator:sat-math'))).toContain('35/5');
  // Back: the calculator, then the paper.
  await back(page);
  await expect(page.locator('.PaperCalc')).toHaveCount(0);
  await expect(page.locator('.PaperKeys')).toBeVisible();
  await layers(page, 1);
  await back(page);
  await layers(page, 0);

  // What was typed in it is there for the next question, and after the app was closed.
  await page.evaluate(first => sessionStorage.setItem('e2e:hello', first), JSON.stringify([LOOK, at('question')].map(intent => JSON.stringify(intent))));
  await page.reload();
  await expect(asked(page)).toBeVisible();
  await page.locator('.PaperRow__tool').click();
  await worked(page);
  await expect(page.locator('.PaperCalc__end').filter({ hasText: /^=7$/ })).toHaveCount(1);
  // Opened again after something was left in the last row, it has a new empty row to work in.
  await type(page, ['2', '0'], '.CalcKeys');
  await flick(page, 'over', 0, 30, '.CalcKeys');
  await flick(page, 'minus', 0, -30, '.CalcKeys');
  await type(page, ['8', '0'], '.CalcKeys');
  await worked(page);
  await back(page);
  await expect(page.locator('.PaperDesk')).toHaveCount(0);
  await page.locator('.PaperRow__tool').click();
  await worked(page);
  await expect(page.locator('.PaperCalc__row')).toHaveCount(5);
  expect(await here(page)).toEqual({ place: 4, text: '' });
  await expect(page.locator('.PaperCalc__end').filter({ hasText: /^=16$/ })).toHaveCount(1);
  await expect(page.locator('.PaperGraph')).toHaveCount(0);
});

// The web view enlarges text alone, including the letter by which the phone measures its text size.
async function enlarge(page: Page, zoom: number) {
  await page.locator('body > span[aria-hidden="true"]').evaluateAll((probes, by) => {
    for (const probe of probes) if (probe instanceof HTMLElement && probe.style.width === '1em') {
      probe.style.width = '20px';
      probe.style.fontSize = `${20 * by}px`;
      probe.style.height = `${22 * by}px`;
    }
  }, zoom);
  await expect(page.locator('.PaperCalc')).toHaveCSS('--phone-zoom', String(zoom));
}

async function calculatorText(page: Page, zoom: number) {
  await page.locator('.PaperCalc').evaluate((panel, by) => {
    const parts = [...panel.querySelectorAll<HTMLElement>('.PaperCalc__field, .WkResult, .PaperCalc__angle')];
    for (const part of parts) part.style.removeProperty('font-size');
    const sizes = parts.map(part => Math.max(8, parseFloat(getComputedStyle(part).fontSize)) * by);
    parts.forEach((part, i) => { part.style.fontSize = `${sizes[i]}px`; });
  }, zoom);
}

for (const zoom of [1, 1.3, 2]) for (const paper of [false, true]) {
  test(`the whole calculator result over the ${paper ? 'paper' : 'question'} at ${zoom * 100}% text`, async ({ page, appUrl }) => {
    await drill(page, appUrl, NUMBERS);
    if (paper) await openPaper(page);
    await page.locator(paper ? '.Paper__tool' : '.PaperRow__tool').click();
    await moved(page);
    await enlarge(page, zoom);
    const live = page.locator('.PaperCalc__row--here'), result = live.locator('.WkResult');
    for (const [expression, power] of [['1/3^15', '−8'], ['-1/3^15', '−8'], ['10^20', '19'], ['123456789*987654321', '17'], ['1/3', '']]) {
      await page.keyboard.type(expression);
      if (expression === '10^20') {
        await page.keyboard.press('ArrowRight');
        await page.keyboard.type('/7');
      }
      await worked(page);
      if (expression === '1/3') {
        await result.click();
        await expect(result.locator('.WkFraction')).toBeVisible();
      } else await expect(result.locator('.WkNumber__power')).toHaveText(power);
      for (const [width, height] of [[360, 720], [411, 803], [919, 319], [640, 320]]) {
        await page.setViewportSize({ width, height });
        await expect(page.locator('html')).toHaveCSS('--phone-height', `${height}px`);
        await calculatorText(page, zoom);
        await page.waitForTimeout(100);
        const problems = await live.evaluate(row => {
          const box = row.getBoundingClientRect(), list = row.parentElement!.getBoundingClientRect();
          const field = row.querySelector('.PaperCalc__field')!.getBoundingClientRect();
          const unit = row.querySelector('.PaperCalc__angle')!.getBoundingClientRect();
          const number = row.querySelector<HTMLElement>('.WkResult')!, value = number.getBoundingClientRect();
          const keys = document.querySelector('.CalcKeys')!.getBoundingClientRect();
          const errors: string[] = [];
          if (keys.bottom > innerHeight + 1 || box.bottom > keys.top + 1) errors.push(`keys cut by ${keys.bottom - innerHeight}`);
          const textSize = parseFloat(getComputedStyle(number).fontSize);
          if (textSize > 23.5 || textSize * value.width / number.offsetWidth < 11.9) errors.push(`size ${textSize}`);
          if (box.top < Math.max(0, list.top) - 1 || box.bottom > Math.min(innerHeight, list.bottom) + 1) errors.push('row clipped');
          if (value.top < field.bottom - 1 && value.left < field.right - 1) errors.push('expression covered');
          if (value.right > unit.left + 1) errors.push('unit covered');
          for (const part of row.querySelectorAll('.WkResult, .WkNumber, .WkNumber__power, .WkFraction, .PaperCalc__angle')) {
            const rect = part.getBoundingClientRect();
            if (rect.left < Math.max(0, box.left) - 1 || rect.right > Math.min(innerWidth, box.right) + 1 ||
                rect.top < box.top - 1 || rect.bottom > box.bottom + 1) errors.push(`${part.className} outside row`);
          }
          return errors;
        });
        expect.soft(problems, `${expression} at ${width}×${height}`).toEqual([]);
      }
      await page.keyboard.press('Enter');
    }
  });
}

test('a wrapped result stays below as the expression grows and stands above the number keys', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await drill(page, appUrl, NUMBERS);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await enlarge(page, 2);
  await page.keyboard.type('-1/3^15');
  await worked(page);
  await calculatorText(page, 2);
  const live = page.locator('.PaperCalc__row--here');
  const below = () => live.evaluate(row => row.querySelector('.PaperCalc__angle')!.getBoundingClientRect().top >= row.querySelector('.PaperCalc__field')!.getBoundingClientRect().bottom - 1);
  await expect.poll(below).toBe(true);
  await page.locator('.PhoneEntry__field').click();
  await moved(page);
  const pad = (await page.locator('.PhonePad').boundingBox())!, box = (await live.boundingBox())!;
  expect(box.y + box.height).toBeLessThanOrEqual(pad.y);
  await expect(live.locator('.WkNumber__power')).toHaveText('−8');
  await back(page);
  await moved(page);
  await flick(page, 'raise', 30, 0, '.CalcKeys');
  await flick(page, 'raise', 30, 0, '.CalcKeys');
  await page.keyboard.type('*0');
  await worked(page);
  await expect(live.locator('.WkNumber')).toHaveText('0');
  expect(await below()).toBe(true);
});

test('a stored letter with a fraction fits its strip at large text, even on the side', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await drill(page, appUrl, NUMBERS);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await enlarge(page, 2);
  for (const expr of ['a=1/3^15', '2', '3', '4']) {
    await page.keyboard.type(expr);
    await page.keyboard.press('Enter');
  }
  await page.locator('.PaperLetters__chip').evaluate(chip => { chip.style.fontSize = `${parseFloat(getComputedStyle(chip).fontSize) * 2}px`; });
  await page.keyboard.type('5');
  await worked(page);
  await calculatorText(page, 2);
  for (const [width, height] of [[360, 800], [640, 320]]) {
    await page.setViewportSize({ width, height });
    await moved(page);
    expect.soft(await page.locator('.PaperLetters__chip math').evaluate(math => {
      const strip = math.closest('.PaperGiven')!.getBoundingClientRect(), value = math.getBoundingClientRect();
      return value.top >= Math.max(0, strip.top) && value.bottom <= strip.bottom;
    })).toBe(true);
  }
});

test('opening the calculator with all its rows full keeps every row, and what is typed then joins none of them', async ({ page, appUrl }) => {
  await inMath(page, appUrl);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await type(page, ['1', 'enter', '2', 'enter', '3', 'enter', '4'], '.CalcKeys');
  await expect(page.locator('.PaperCalc__row')).toHaveCount(4);
  const rows = await page.locator('.PaperCalc__field').allTextContents();
  await back(page);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await expect(page.locator('.PaperCalc__row')).toHaveCount(5);
  expect((await page.locator('.PaperCalc__field').allTextContents()).slice(0, 4)).toEqual(rows);
  expect(await here(page)).toEqual({ place: 4, text: '' });
  // Only a new row that is finished lets the oldest go.
  await type(page, ['5', 'enter'], '.CalcKeys');
  await expect(page.locator('.PaperCalc__row')).toHaveCount(4);
  expect(await here(page)).toEqual({ place: 3, text: '' });
});

test('a graph view stays within one question and returns home for the next', async ({ page, appUrl }) => {
  // Start in a different skill so the next drill cannot pick the very same question.
  await drill(page, appUrl, NUMBERS);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await flick(page, 'x', 0, -30, '.CalcKeys');
  await type(page, ['minus', '3'], '.CalcKeys');
  await worked(page);
  const graph = page.locator('.PaperGraph');
  await expect(graph).toBeVisible();
  const box = (await graph.boundingBox())!;
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2 + 45, box.y + box.height / 2 + 24, { steps: 4 });
  await page.mouse.up();
  await expect.poll(() => page.evaluate(() => JSON.parse(localStorage.getItem('apcy:calculator:sat-math') ?? 'null')?.viewport)).not.toBeNull();
  const view = await page.evaluate(() => JSON.parse(localStorage.getItem('apcy:calculator:sat-math') ?? 'null')?.viewport);
  await back(page);
  await page.locator('.PaperRow__tool').click();
  await expect.poll(() => page.evaluate(() => JSON.parse(localStorage.getItem('apcy:calculator:sat-math') ?? 'null')?.viewport)).toEqual(view);
  await back(page);
  const before = await page.locator('.PhoneDoc__stem').innerText();
  await send(page, { type: 'drill', skill: CHOICES });
  await expect.poll(() => page.locator('.PhoneDoc__stem').innerText()).not.toEqual(before);
  await expect(row(page)).toBeVisible();
  await page.locator('.PaperRow__tool').click();
  await expect.poll(() => page.evaluate(() => JSON.parse(localStorage.getItem('apcy:calculator:sat-math') ?? 'null')?.viewport)).toBeNull();
});

test('a number answer is typed on the app’s own keys, with a keyboard that is plugged in as before, and the system’s keyboard stays away', async ({ page, appUrl }) => {
  await drill(page, appUrl, NUMBERS);
  const field = page.locator('.PhoneEntry__field'), pad = page.locator('.PhonePad');
  await expect(pad).toHaveCount(0);
  await expect(field).toHaveAttribute('inputmode', 'none');
  const said = page.locator('.PhoneEntry .PhoneButton');
  await expect(said).toHaveCount(1);
  await field.click();
  await expect(pad).toBeVisible();
  await moved(page);
  await layers(page, 1);
  // Check is said once: while the keys are open it is on them, and the field has none.
  await expect(said).toHaveCount(0);
  await expect(pad.locator('[data-key="check"]')).toBeVisible();
  await type(page, ['minus', '3', 'over', '4', 'back', '2'], '.PhonePad');
  await expect(field).toHaveValue('-3/2');
  await expect(field).toBeFocused();
  // The field is a real one: a keyboard and a paste write into it.
  await page.keyboard.type('5');
  await page.keyboard.insertText('.5');
  await expect(field).toHaveValue('-3/25.5');
  // The keys stand under the field, which stays in sight, above the system's bar.
  const keys = (await pad.boundingBox())!, line = (await field.boundingBox())!;
  expect(line.y + line.height).toBeLessThanOrEqual(keys.y);
  expect(keys.y + keys.height).toBeLessThanOrEqual(PHONE.viewport.height);

  // Back puts the keys away, as it does a keyboard.
  await back(page);
  await expect(pad).toHaveCount(0);
  await layers(page, 0);
  await expect(field).toHaveValue('-3/25.5');
  await expect(said).toHaveCount(1);
  await field.click();
  await moved(page);
  await field.fill('');
  await type(page, ['1', 'check'], '.PhonePad');
  await expect(verdict(page)).toBeVisible();
  await expect(pad).toHaveCount(0);
  expect(await own(page, 'answer')).toHaveLength(1);
});

test('the number answer stays above its keys after their entrance animation', async ({ page, appUrl }) => {
  await drill(page, appUrl, NUMBERS);
  const entry = page.locator('.PhoneEntry');
  await entry.locator('input').click();
  await expect(page.locator('.PhonePad')).toBeVisible();
  await page.clock.runFor(250);
  const field = (await entry.boundingBox())!;
  const keys = (await page.locator('.PhonePad').boundingBox())!;
  expect(field.y + field.height + 12, 'the answer field is clear of the number keys').toBeLessThanOrEqual(keys.y + 1);
});

test('turning while typing keeps the number in sight, also with the calculator beside it', async ({ page, appUrl }) => {
  await drill(page, appUrl, NUMBERS);
  // The height of a six-line question on the phone.
  await page.locator('.PhoneDoc__stem').evaluate(stem => { stem.style.minHeight = '164px'; });
  const field = page.locator('.PhoneEntry__field'), pad = page.locator('.PhonePad');
  await field.click();
  await moved(page);
  await page.setViewportSize({ width: 919, height: 319 });
  await moved(page);
  const top = (await pad.boundingBox())!.y;
  const line = (await field.boundingBox())!;
  expect.soft(line.y + line.height).toBeLessThanOrEqual(top);
  await back(page);
  await page.locator('.PaperRow__tool').click();
  await moved(page);
  await type(page, ['1', 'enter', '2', 'enter', '3'], '.CalcKeys');
  await field.click();
  await moved(page);
  const beside = (await field.boundingBox())!, rows = (await page.locator('.PaperCalc__rows').boundingBox())!;
  expect.soft(beside.y).toBeGreaterThanOrEqual(0);
  expect.soft(beside.y + beside.height).toBeLessThanOrEqual(top);
  expect(rows.y).toBeGreaterThanOrEqual(0);
  // A long table question at larger text: the calculator goes under the field and back beside it.
  await page.setViewportSize({ width: 411, height: 790 });
  await page.locator('.PhoneDoc__stem').evaluate(stem => { stem.style.minHeight = '422px'; });
  await moved(page);
  const upright = (await field.boundingBox())!;
  expect(upright.y).toBeGreaterThanOrEqual(0);
  expect(upright.y + upright.height).toBeLessThanOrEqual((await page.locator('.PaperCalc__rows').boundingBox())!.y);
  await page.setViewportSize({ width: 919, height: 319 });
  await moved(page);
  const turned = (await field.boundingBox())!;
  expect(turned.y).toBeGreaterThanOrEqual(0);
  expect(turned.y + turned.height).toBeLessThanOrEqual(top);
});

test('the paper is there after the check, after Back and after the app was closed, and nothing of it is in the record', async ({ page, appUrl }) => {
  await inMath(page, appUrl);
  const files = () => page.evaluate(() => [...window.native!.files].map(([path, text]) => [path, text] as const));
  await openPaper(page);
  await type(page, ['4', 'x', 'equals', '2', '0', 'enter', 'x', 'equals', '5']);
  await back(page);
  await expect(page.locator('.Paper')).toHaveCount(0);
  // The row shows the last line in place of its words.
  await expect(row(page)).not.toHaveText(paperText.paper);
  await expect(row(page).locator('.PaperRow__line')).toBeVisible();
  await expect(row(page)).toHaveAccessibleName(/^Scratch paper: /);

  // The system closed the app: the paper is with its question when it is opened again.
  await page.clock.runFor(300);
  await page.evaluate(first => sessionStorage.setItem('e2e:hello', first), JSON.stringify([LOOK, at('question')].map(intent => JSON.stringify(intent))));
  await page.reload();
  await expect(asked(page)).toBeVisible();
  await expect(row(page).locator('.PaperRow__line')).toBeVisible();

  await answer(page);
  // After the check it opens again, to hold the work against the explanation, and can be written on.
  await openPaper(page);
  await expect(page.locator('.Paper__sheet .PaperLine')).toHaveCount(2);
  await type(page, ['enter', '7']);
  expect(await kept(page)).toEqual(['4 x = 2 0', 'x = 5', '7']);
  await back(page);
  await expect(row(page).locator('.PaperRow__line')).toBeVisible();

  // The record has the answer and no word of the paper, and no file of the phone or of the shared folder is the paper's.
  for (const [path, text] of await files()) expect(`${path}\n${text}`).not.toMatch(/paper|scratch|"ink"|struck|notes/i);
  const [record] = await own(page, 'answer');
  expect(Object.keys(record).sort()).toEqual(['d', 'dev', 'given', 'id', 'item', 'kind', 'ms', 'n', 'ok', 'rev', 'seq', 'set', 'skill', 't', 'type', 'v', 'why'].sort());
});

test('every key has a name, the signs of a flick are keys of their own for a screen reader, and the line is read as math', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  const names = await page.locator('.PaperKeys .PhoneKey__face').evaluateAll(faces => faces.map(face => face.getAttribute('aria-label')));
  expect(names).toHaveLength(24);
  expect(names.every(name => !!name)).toBe(true);
  expect(await page.locator('.PaperKeys .PhoneKey__more').evaluateAll(more => more.every(sign => !!sign.getAttribute('aria-label')))).toBe(true);
  // A screen reader presses with a click, which no finger made.
  await page.clock.runFor(1000);
  await page.locator('.PaperKeys [data-key="2"] .PhoneKey__face').evaluate(face => (face as HTMLElement).click());
  await page.locator('.PaperKeys [data-key="x"] .PhoneKey__more[data-way="up"]').evaluate(sign => (sign as HTMLElement).click());
  expect(await kept(page)).toEqual(['2 x ^ 2 ›']);
  await expect(page.locator('.PaperLine--live')).toHaveAccessibleName(/^Writing: 2 x squared/);
  // What a held key opens is a key of its own for a screen reader too, and the letters are buttons with their names.
  expect(await page.locator('.PaperKeys .PhoneKey__more[data-hold]').evaluateAll(more => more.map(key => key.getAttribute('aria-label')))).toEqual([paperText.letters, paperText.functions, paperText.letters, paperText.signs]);
  await page.locator('.PaperKeys [data-key="y"] .PhoneKey__more[data-hold]').evaluate(key => (key as HTMLElement).click());
  await expect(page.locator('.PaperGiven--more')).toHaveAccessibleName(paperText.letters);
  await expect(page.locator('.PaperGiven--more').getByRole('button', { name: paperText.capitals })).toHaveAttribute('aria-pressed', 'false');
  await page.locator('.PaperGiven--more').getByRole('button', { name: 'Write k', exact: true }).evaluate(key => (key as HTMLElement).click());
  expect(await kept(page)).toEqual(['2 x ^ 2 › k']);
  await expect(page.locator('.PaperGiven')).toHaveAccessibleName(paperText.given);
  // The question under the paper is not reached while the paper lies over it.
  expect(await page.locator('.PhoneDoc').evaluate(doc => (doc as HTMLElement).inert)).toBe(true);
});

test('at twice the text size the signs still fit above and below a key', async ({ page, appUrl }) => {
  await drill(page, appUrl, TOLERANT);
  await openPaper(page);
  for (const id of ['x', 'sin']) {
    if (id === 'sin') await page.locator('.Paper__tool').click();
    const key = page.locator(`.PhoneKeys [data-key="${id}"]`);
    // Android's web view floors a font at 8px before doubling it, even the little signs.
    const space = await key.evaluate(place => {
      place.parentElement!.style.setProperty('--phone-zoom', '2');
      for (const text of place.querySelectorAll<HTMLElement>('.PhoneKey__face, .PhoneKey__sign')) {
        text.style.fontSize = `${Math.max(8, parseFloat(getComputedStyle(text).fontSize)) * 2}px`;
      }
      const upper = place.querySelector('.PhoneKey__sign--up')!.getBoundingClientRect();
      const lower = place.querySelector('.PhoneKey__sign--down')!.getBoundingClientRect();
      return lower.top - upper.bottom;
    });
    expect.soft(space, id).toBeGreaterThanOrEqual(17);
  }
});

test('button labels are not selectable, while the question stays selectable', async ({ page, appUrl }) => {
  await drill(page, appUrl, CHOICES);
  expect(await page.locator('.PhoneChoice__mark').first().evaluate(node => getComputedStyle(node).userSelect)).toBe('none');
  await openPaper(page);
  expect(await page.locator('.PaperRow__open').evaluate(node => getComputedStyle(node).userSelect)).toBe('none');
  expect(await page.locator('.PaperRow__tool').evaluate(node => getComputedStyle(node).userSelect)).toBe('none');
  expect(await row(page).evaluate(node => getComputedStyle(node).userSelect)).toBe('none');
  expect(await page.locator('.PhoneDoc__stem').evaluate(node => getComputedStyle(node).userSelect)).not.toBe('none');
});

test('on its side the phone has the question at the left and the paper at the right, and on half a screen the paper keeps a line', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 915, height: 412 });
  await drill(page, appUrl, CHOICES);
  await openPaper(page);
  await expect(page.locator('html')).toHaveClass(/Phone--beside/);
  const paper = (await page.locator('.Paper').boundingBox())!, doc = (await page.locator('.PhoneDoc').boundingBox())!;
  expect(paper.x).toBeGreaterThanOrEqual(doc.x + doc.width - 1);
  expect(await page.locator('.PhoneDoc').evaluate(doc => (doc as HTMLElement).inert)).toBe(false);
  await expect(page.locator('.Paper__asked')).toBeHidden();
  expect(await page.locator('.PaperGiven').evaluate(line => {
    const arrow = line.querySelector('.PaperGiven__whole')!.getBoundingClientRect();
    const chip = line.querySelector('.PaperGiven__chip')!.getBoundingClientRect();
    return { inset: getComputedStyle(line).paddingLeft, arrow: Math.round(arrow.left - line.getBoundingClientRect().left), chip: chip.left >= arrow.right - 1 };
  })).toEqual({ inset: '4px', arrow: 4, chip: true });
  await type(page, ['2', 'x']);
  const line = async () => (await page.locator('.PaperLine--live').boundingBox())!, sheet = async () => (await page.locator('.Paper__sheet').boundingBox())!;
  expect((await sheet()).height).toBeGreaterThanOrEqual((await line()).height);
  const keys = (await page.locator('.PaperKeys').boundingBox())!;
  expect(keys.y + keys.height).toBeLessThanOrEqual(412);

  // A lower screen, with the calculator on the paper: its rows give way, its keys are whole, and the row written in is in sight.
  await page.setViewportSize({ width: 919, height: 319 });
  await moved(page);
  await page.locator('.Paper__tool').click();
  await moved(page);
  await type(page, ['3', 'enter', '4', 'enter', '5'], '.CalcKeys');
  const calc = (await page.locator('.CalcKeys').boundingBox())!, rows = (await page.locator('.PaperCalc__rows').boundingBox())!, here = (await page.locator('.PaperCalc__row--here').boundingBox())!;
  expect(calc.y + calc.height).toBeLessThanOrEqual(319);
  expect(here.y).toBeGreaterThanOrEqual(rows.y - 1);
  expect(here.y + here.height).toBeLessThanOrEqual(rows.y + rows.height + 1);
  expect((await sheet()).height).toBeGreaterThanOrEqual(40);
  await page.locator('.Paper__tool').click();
  await expect(page.locator('.PaperCalc')).toHaveCount(0);

  // Half a screen, upright.
  await page.setViewportSize({ width: 412, height: 430 });
  await expect(page.locator('html')).toHaveClass(/Phone--short/);
  await expect(page.locator('html')).not.toHaveClass(/Phone--beside/);
  // The keys stand where the new room puts them before a finger looks for one.
  await moved(page);
  expect((await sheet()).height).toBeGreaterThanOrEqual((await line()).height);
  expect((await line()).y).toBeGreaterThanOrEqual(0);
  await type(page, ['plus', '1']);
  expect(await kept(page)).toEqual(['2 x + 1']);
});

test.describe('with a finger', () => {
  test.use({ hasTouch: true });

  test('a finger on Check of the number keys checks the answer, and its touch does not fall on what comes to stand there', async ({ page, appUrl }) => {
    await drill(page, appUrl, NUMBERS);
    await openPaper(page);
    await type(page, ['x', 'equals', '7']);
    await page.locator('.PaperGiven__whole').click();
    await moved(page);
    await page.locator('.PhoneEntry__field').click();
    await expect(page.locator('.PhonePad')).toBeVisible();
    await moved(page);
    // The keys go as Check is touched, and the page comes to stand where they were: the finger's click is not the page's.
    await page.evaluate(() => {
      const heard: string[] = [];
      (window as unknown as { heard: string[] }).heard = heard;
      document.addEventListener('click', event => { if (!(event.target as Element).closest('.PhoneKeys')) heard.push((event.target as Element).className); });
    });
    for (const id of ['7', 'check']) await page.touchscreen.tap(...await center(page, `.PhonePad [data-key="${id}"]`));
    await expect(verdict(page)).toBeVisible();
    await expect(page.locator('.PhonePad')).toHaveCount(0);
    await moved(page);
    expect(await page.evaluate(() => (window as unknown as { heard: string[] }).heard)).toEqual([]);
    await expect(page.locator('.Paper')).toHaveCount(0);
    // A finger still presses what it touches.
    await page.touchscreen.tap(...await center(page, '.PaperRow__open'));
    await expect(page.locator('.Paper')).toBeVisible();
    expect(await page.evaluate(() => (window as unknown as { heard: string[] }).heard)).toHaveLength(1);
  });
});
