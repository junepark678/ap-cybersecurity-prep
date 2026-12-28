import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { answer, next, part, PHONE, restart, send, told } from './support/trainer-phone.ts';
import { caret, center, chosen, drill, flick, hold, kept, more, openPaper, sign, tap, touch, type } from './support/phone-paper.ts';
import { fill } from '../src/text/trainer.ts';
import { paperText } from '../src/text/trainer-paper.ts';

/**
 * A line of the scratch paper (#721) mended where it stands: the caret by a tap, an older line by a hold, and undo; what
 * held keys hold; and the question over the lines. On the built page, as `trainer-phone-paper.spec.ts` is.
 */
test.use(PHONE);
test.beforeEach(restart);

const SAT = 'sat-m-a-02', BC = 'bc-u6-ftc-evaluate', POINT = 'bc-u3-implicit';
const layers = (page: Page, n: number) => expect.poll(async () => (await told(page)).parts.question?.layers).toBe(n);
const live = '.PaperLine--live', older = '.PaperLine:not(.PaperLine--live)';

test('a tap in the line puts the caret there, a wrong sign is mended, a tap behind the line leads to its end, and Enter begins a new one from anywhere', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await type(page, '2 x plus 5 equals 1 1');
  await touch(page, 0, '+', 'right');
  const plus = await sign(page, 0, '+'), here = await caret(page);
  expect(Math.abs(here.left - plus.right), 'the caret stands behind the sign').toBeLessThan(4);
  await type(page, 'back minus');
  expect(await kept(page)).toEqual(['2 x − 5 = 1 1']);
  // Between two digits of a number.
  await touch(page, 0, '11', 'left');
  await tap(page, '3');
  expect(await kept(page)).toEqual(['2 x − 5 = 3 1 1']);
  const end = (await page.locator(live).boundingBox())!;
  await page.mouse.click(end.x + end.width - 20, end.y + end.height / 2);
  await tap(page, '0');
  expect(await kept(page), 'a tap behind the line led to its end').toEqual(['2 x − 5 = 3 1 1 0']);
  await touch(page, 0, 'x', 'left');
  await tap(page, '4');
  const box = (await page.locator(live).boundingBox())!;
  await page.mouse.click(box.x + box.width - 20, box.y + box.height / 2);
  await type(page, 'plus enter 7');
  expect(await kept(page)).toEqual(['2 4 x − 5 = 3 1 1 0 +', '7']);
  await touch(page, 1, '7', 'left');
  await type(page, 'enter 8');
  expect(await kept(page), 'the next line does not run into this one').toEqual(['2 4 x − 5 = 3 1 1 0 +', '7', '8']);
  await type(page, 'back back');
  // Delete stops at the beginning of a line, and joins no two of them.
  await touch(page, 1, '7', 'left');
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['2 4 x − 5 = 3 1 1 0 +', '7']);
});

test('the caret goes into a fraction, a root, an exponent and a bound, stands there as large as they are, and what is written stays there', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await type(page, 'x over 2 equals');
  await flick(page, 'over', 0, -30);
  await type(page, '3 raise 4 plus');
  await touch(page, 0, 'x', 'right');
  expect((await caret(page)).height, 'in the top of the fraction').toBeLessThan((await sign(page, 0, '=')).size * 1.1);
  await type(page, 'plus 1');
  await touch(page, 0, '2', 'right');
  await type(page, 'minus 7');
  await touch(page, 0, '3', 'right');
  await type(page, 'plus 6');
  await touch(page, 0, '=', 'left');
  await tap(page, '9');
  expect(await kept(page)).toEqual(['[ x + 1 ] / [ 2 − 7 ] 9 = √ [ 3 + 6 ^ 4 ] +']);
  await tap(page, 'enter');
  await type(page, 'integral raise 0 raise 5 raise x');
  await touch(page, 1, '5', 'right');
  await type(page, 'plus 1');
  await touch(page, 1, '0', 'left');
  await tap(page, 'minus');
  expect((await kept(page))[1]).toBe('∫ _ − 0 › ^ 5 + 1 › x');
  // An empty place has the caret in it.
  await tap(page, 'enter');
  await type(page, '1 over');
  const gap = await sign(page, 2, '□'), stands = await caret(page);
  expect(Math.abs(stands.middle - gap.middle)).toBeLessThan(3);
  expect(Math.abs(stands.left - gap.left)).toBeLessThan(4);
});

test('a hold takes an older line up again where the finger is, Enter puts it back, and a tap on a piece of it still writes that piece', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await type(page, '3 x plus 5 enter 7 enter 8 x plus');
  const plus = await sign(page, 0, '+'), ticks = async () => (await told(page)).signals.filter(signal => signal.type === 'haptic').length, before = await ticks();
  await page.mouse.move(plus.right - 1, plus.middle);
  await page.mouse.down();
  await page.clock.runFor(350);
  await expect(page.locator('.PaperLine').nth(0), 'a slow tap takes nothing up').not.toHaveClass(/PaperLine--live/);
  await page.clock.runFor(150);
  await expect(page.locator('.PaperLine').nth(0)).toHaveClass(/PaperLine--live/);
  expect(await ticks()).toBe(before + 1);
  await page.mouse.up();
  await expect(page.locator(live)).toHaveCount(1);
  await type(page, 'back minus');
  expect(await kept(page)).toEqual(['3 x − 5', '7', '8 x +']);
  // A piece of another line is written at the caret.
  const [x, y] = await center(page, `${older} [data-piece]`);
  await page.mouse.click(x, y);
  expect(await kept(page)).toEqual(['3 x − 7   5', '7', '8 x +']);
  await tap(page, 'enter');
  await expect(page.locator('.PaperLine').nth(2)).toHaveClass(/PaperLine--live/);
  await tap(page, '2');
  expect(await kept(page)).toEqual(['3 x − 7   5', '7', '8 x + 2']);
  // Moved away, the finger scrolls and takes nothing up.
  const seven = await sign(page, 1, '7');
  await page.mouse.move(seven.left + 2, seven.middle);
  await page.mouse.down();
  await page.mouse.move(seven.left + 30, seven.middle, { steps: 4 });
  await page.clock.runFor(700);
  await page.mouse.up();
  await expect(page.locator('.PaperLine').nth(2)).toHaveClass(/PaperLine--live/);
  expect((await kept(page))[2]).toBe('8 x + 2');
  // A screen reader has a button for it.
  await page.clock.runFor(1000);
  await page.locator(older).nth(1).locator('.PaperLine__mend').dispatchEvent('click');
  await expect(page.locator('.PaperLine').nth(1)).toHaveClass(/PaperLine--live/);
  // Emptied, the line goes, and writing goes on at the end.
  await type(page, 'back back');
  expect(await kept(page)).toEqual(['3 x − 7   5', '8 x + 2']);
  await expect(page.locator('.PaperLine').nth(1)).toHaveClass(/PaperLine--live/);
});

test('a flick on delete brings back what it took, step by step, and all that a held delete took in one', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  const undo = () => flick(page, 'back', 0, -30);
  await type(page, '2 x plus 5 back back back');
  expect(await kept(page)).toEqual(['2']);
  await undo();
  await undo();
  expect(await kept(page)).toEqual(['2 x +']);
  await undo();
  expect(await kept(page)).toEqual(['2 x + 5']);
  const [x, y] = await center(page, '.PaperKeys [data-key="back"]');
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.clock.runFor(1500);
  await page.mouse.up();
  expect(await kept(page)).toEqual([]);
  await undo();
  expect(await kept(page)).toEqual(['2 x + 5']);
  // A line that went away comes back too, and an older one that was changed.
  await type(page, 'enter 9 back back');
  expect(await kept(page)).toEqual(['2 x + 5']);
  await undo();
  await undo();
  expect(await kept(page)).toEqual(['2 x + 5', '9']);
  // A finger that slips to the side of delete still deletes.
  await flick(page, 'back', -20, 0);
  expect(await kept(page)).toEqual(['2 x + 5', '']);
});

test('delete right after a flick takes away what the flick wrote, in one touch', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await tap(page, '3');
  await flick(page, 'x', 0, -30);
  expect(await kept(page)).toEqual(['3 x ^ 2 ›']);
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['3']);
  await flick(page, 'x', 0, 30);
  await flick(page, '2', 0, -30);
  expect(await kept(page)).toEqual(['3 d x ^ 2 ›']);
  await tap(page, 'back');
  await tap(page, 'back');
  expect(await kept(page), 'the first flick is one key after another by then').toEqual(['3 d']);
  await flick(page, 'x', 0, -30);
  await tap(page, '4');
  await type(page, 'back back');
  expect(await kept(page)).toEqual(['3 d x ^']);
});

test('squared and cubed are dim where nothing can be raised, and are the exponent that e waits for', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  const squared = page.locator('.PaperKeys [data-key="2"] .PhoneKey__sign--up');
  await expect(squared).toHaveClass(/PhoneKey__sign--idle/);
  await flick(page, '2', 0, -30);
  expect(await kept(page)).toEqual([]);
  await tap(page, 'e');
  await expect(squared).not.toHaveClass(/PhoneKey__sign--idle/);
  await flick(page, '2', 0, -30);
  expect(await kept(page)).toEqual(['e ^ 2']);
  await type(page, 'plus');
  await expect(squared).toHaveClass(/PhoneKey__sign--idle/);
});

test('the functions are behind the parentheses, and Calculus has a limit, a bar and an index; a slow tap opens nothing', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  const [x, y] = await center(page, '.PaperKeys [data-key="bracket"]');
  await page.mouse.move(x, y);
  await page.mouse.down();
  await page.clock.runFor(400);
  await page.mouse.up();
  await expect(more(page)).toHaveCount(0);
  expect(await kept(page)).toEqual(['(']);
  await tap(page, 'back');

  await hold(page, 'bracket');
  await chosen(page, 'Write Limit');
  await tap(page, 'x');
  await flick(page, 'equals', 0, -30);
  await type(page, '0 raise');
  await hold(page, 'bracket');
  await chosen(page, 'Write sin');
  await type(page, 'x over x enter');
  await tap(page, 'x');
  await hold(page, 'equals');
  await chosen(page, `Write ${paperText.index}`);
  await type(page, '1 raise');
  await hold(page, 'equals');
  await chosen(page, `Write ${paperText.bar}`);
  expect(await kept(page)).toEqual(['lim _ x → 0 › sin x / x', 'x _ 1 › |']);
  // The arrow stands under the limit.
  const lim = await sign(page, 0, 'lim'), arrow = await sign(page, 0, '→');
  expect(arrow.middle).toBeGreaterThan(lim.middle + 5);
});

test('SAT Math has the three functions, and no limit', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await hold(page, 'bracket');
  expect(await more(page).getByRole('button').evaluateAll(all => all.map(one => one.getAttribute('aria-label')))).toEqual(['Write sin', 'Write cos', 'Write tan']);
  await chosen(page, 'Write cos');
  await type(page, 'bracket 6 0');
  expect(await kept(page)).toEqual(['cos ( 6 0']);
});

test('a line that runs on past the screen fades there, is read from its beginning, and is drawn sideways', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await type(page, Array<string>(9).fill('1 2 3 plus').join(' '));
  await expect(page.locator(live)).toHaveAttribute('data-overflow', 'start');
  await tap(page, 'enter');
  const row = page.locator('.PaperLine').first();
  await expect(row).toHaveAttribute('data-overflow', 'end');
  expect(await row.evaluate(box => { const { maskImage, webkitMaskImage, touchAction } = getComputedStyle(box); return [(maskImage || webkitMaskImage).includes('gradient'), touchAction]; })).toEqual([true, 'pan-x pan-y']);
  await row.evaluate(box => { box.scrollLeft = 60; });
  await expect(row).toHaveAttribute('data-overflow', 'start end');
  await type(page, '4 5');
  expect(await row.evaluate(box => box.scrollLeft), 'it stays where the finger put it').toBe(60);
  await expect(page.locator(live)).not.toHaveAttribute('data-overflow', /./);
});

test('the paper sets a formula as the page does, in the words, on the chips and in a line', async ({ page, appUrl }) => {
  await drill(page, appUrl, POINT);
  await openPaper(page);
  const chip = page.locator('.PaperGiven__chip').filter({ has: page.locator('mo') }).first();
  await chip.click();
  // The sign is as wide as it is written, and what it holds stands close to it: on the page, in the words over the paper, on a chip.
  const wide = await page.evaluate(() => ['.PhoneDoc', '.Paper__asked', '.PaperGiven__chip', '.PaperLine'].map(from => {
    const open = [...document.querySelectorAll(`${from} mo`)].find(sign => sign.textContent === '(')!, close = [...document.querySelectorAll(`${from} mo`)].find(sign => sign.textContent === ')')!;
    return (close.getBoundingClientRect().right - open.getBoundingClientRect().left) / parseFloat(getComputedStyle(open).fontSize);
  }));
  for (const width of wide) expect(Math.abs(width - wide[0])).toBeLessThan(0.2);
});

test('the drawing of a question stays over the lines, small, when its words have gone, for as long as there is room', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  for (let k = 0; k < 8 && !await page.locator('.PlanFigure, .Figure').count(); k += 1) { await answer(page); await next(page).click(); await part(page, 'question', question => question.canPass); }
  await openPaper(page);
  const words = page.locator('.Paper__asked'), drawing = words.locator('img');
  await expect(words.locator('p').first()).toBeVisible();
  const large = (await drawing.boundingBox())!.height;
  // The drawing gets smaller first, and the words stay beside it for as long as both have room.
  let shrank = false;
  for (let k = 0; k < 20 && await words.locator('p').first().isVisible(); k += 1) {
    const high = (await drawing.boundingBox())!.height;
    if (high < large - 1) shrank = true;
    const top = await page.locator('.PaperLine').first().evaluate(row => row.getBoundingClientRect().top), box = (await words.boundingBox())!;
    expect(box.y + box.height, 'the words and the lines do not touch').toBeLessThanOrEqual(top + 1);
    await type(page, 'x enter');
  }
  expect(shrank).toBe(true);
  await expect(words.locator('p').first()).toBeHidden();
  const small = (await drawing.boundingBox())!;
  expect(small.height).toBeLessThan(large);
  expect(small.height).toBeGreaterThanOrEqual(88);
  for (let k = 0; k < 14; k += 1) {
    await type(page, 'x enter');
    if (!await drawing.isVisible()) break;
    const top = await page.locator('.PaperLine').first().evaluate(row => row.getBoundingClientRect().top);
    const low = (await drawing.boundingBox())!;
    expect(low.y + low.height, 'the drawing and the lines do not touch').toBeLessThanOrEqual(top);
  }
  await expect(drawing).toBeHidden();
  await send(page, { type: 'back', move: 'done', by: 1 });
  await expect(page.locator('.PhoneDoc img').first()).toBeVisible();
});

test('delete takes back the stroke of a finger that is not on the line yet, and undo brings it back', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await tap(page, 'x');
  await tap(page, 'ink');
  const sheet = (await page.locator('.Paper__sheet').boundingBox())!;
  const stroke = async (x: number) => { await page.mouse.move(sheet.x + x, sheet.y + 80); await page.mouse.down(); await page.mouse.move(sheet.x + x + 30, sheet.y + 140, { steps: 5 }); await page.mouse.up(); };
  await stroke(100);
  await stroke(150);
  await tap(page, 'back');
  await expect(page.locator('.PaperInkArea polyline')).toHaveCount(1);
  await flick(page, 'back', 0, -30);
  await expect(page.locator('.PaperInkArea polyline')).toHaveCount(2);
  await page.clock.runFor(2400);
  await page.waitForTimeout(250);
  expect(await kept(page)).toEqual(['x ✎']);
  // A touch on a sign of the line puts the caret there while a finger writes, too.
  await touch(page, 0, 'x', 'left');
  await stroke(100);
  await page.clock.runFor(2400);
  await page.waitForTimeout(250);
  expect(await kept(page)).toEqual(['✎ x ✎']);
});

test('an integral comes with its bounds by a flick, and Enter leads from the lower one to the upper one and on', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await flick(page, 'integral', 0, -30);
  // Both places are there to see and to tap, and the caret is in the lower one.
  const low = await sign(page, 0, '□', 0), high = await sign(page, 0, '□', 1), stands = await caret(page);
  expect(low.middle).toBeGreaterThan(high.middle);
  expect(Math.abs(stands.middle - low.middle)).toBeLessThan(4);
  await type(page, '0 enter 4 enter x');
  await flick(page, 'x', 0, 30);
  expect(await kept(page)).toEqual(['∫ _ 0 › ^ 4 › x d x']);
  await type(page, 'enter');
  // One delete takes back what one flick wrote; a tap leads to the upper bound as well.
  await flick(page, 'integral', 0, -30);
  await tap(page, 'back');
  expect(await kept(page)).toEqual(['∫ _ 0 › ^ 4 › x d x', '']);
  await flick(page, 'integral', 0, -30);
  await tap(page, '1');
  await touch(page, 1, '□', 'left');
  await tap(page, '2');
  expect((await kept(page))[1]).toBe('∫ _ 1 › ^ 2 ›');
  // The key for raising still gives a plain integral its bounds, and the bar has its flick to the left.
  await type(page, 'enter integral raise 3 raise 5 raise');
  await flick(page, 'integral', -30, 0);
  await type(page, '1 raise 2 enter');
  expect((await kept(page))[1]).toMatch(/^∫ _ 1 › \^ 2 › ∫ _ 3 › \^ 5 › \| _ 1 › \^ 2/);
});

test('Calculus has the prime one flick from the point', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await tap(page, 'e');
  await flick(page, 'x', 30, 0);
  await flick(page, 'point', 30, 0);
  await tap(page, 'enter');
  await hold(page, 'x');
  await chosen(page, fill(paperText.repeat, { piece: 'g' }));
  await flick(page, 'point', 30, 0);
  await type(page, 'bracket 4 bracket');
  expect(await kept(page)).toEqual(['e ^ y ′', 'g ′ ( 4 )']);
});

test('a flick squares what stands in an exponent, and a sign after the slash goes under the line', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await type(page, 'e x');
  const two = page.locator('.PaperKeys [data-key="2"] .PhoneKey__sign--up');
  await expect(two).not.toHaveClass(/idle/);
  await flick(page, '2', 0, -30);
  const x = await sign(page, 0, 'x'), raised = await sign(page, 0, '2');
  expect(raised.middle).toBeLessThan(x.middle);
  await type(page, 'enter 6 over minus');
  await expect(two).toHaveClass(/idle/);
  await tap(page, '2');
  expect(await kept(page)).toEqual(['e ^ x ^ 2 ›', '6 / − 2']);
  expect(await page.locator(live).locator('mfrac').evaluate(all => [...all.children].map(part => part.textContent))).toEqual(['6', '−2']);
});

test('lines with fractions stand clear of each other', async ({ page, appUrl }) => {
  await drill(page, appUrl, BC);
  await openPaper(page);
  await type(page, 'x over 2 enter x over 3 enter 7 enter 8 enter');
  const [upper, lower, seven, eight] = [await sign(page, 0, '2'), await sign(page, 1, 'x'), await sign(page, 2, '7'), await sign(page, 3, '8')];
  const within = (lower.middle - upper.middle), over = await sign(page, 0, 'x');
  expect(within, 'farther from the next line than the two halves are from each other').toBeGreaterThan((upper.middle - over.middle) * 1.35);
  expect(eight.middle - seven.middle, 'plain lines stay close').toBeLessThan(40);
});

test('a slow second stroke belongs to the sign it is written over, one farther away begins the next', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await tap(page, 'ink');
  const sheet = (await page.locator('.Paper__sheet').boundingBox())!;
  const stroke = async (from: [number, number], to: [number, number]) => { await page.mouse.move(sheet.x + from[0], sheet.y + from[1]); await page.mouse.down(); await page.mouse.move(sheet.x + to[0], sheet.y + to[1], { steps: 5 }); await page.mouse.up(); };
  // "=", then "+", each with a second and a half between its strokes.
  await stroke([60, 100], [130, 100]);
  await page.clock.runFor(1500);
  await stroke([60, 130], [130, 130]);
  await page.clock.runFor(1500);
  await stroke([260, 110], [330, 110]);
  await page.clock.runFor(1500);
  await stroke([295, 70], [295, 150]);
  await page.clock.runFor(2400);
  await page.waitForTimeout(250);
  expect(await kept(page)).toEqual(['✎ ✎']);
  expect(await page.locator('.PaperLine--live .PaperInk').evaluateAll(all => all.map(one => one.childElementCount))).toEqual([2, 2]);
  // Written on without a pause it is one drawing, however far the finger goes.
  await stroke([60, 100], [130, 100]);
  await page.clock.runFor(300);
  await stroke([300, 100], [330, 130]);
  await page.clock.runFor(2400);
  await page.waitForTimeout(250);
  expect(await kept(page)).toEqual(['✎ ✎ ✎']);
  // A large division sign begun with its upper dot. The bar starts half its width to the left.
  await stroke([160, 70], [160, 70]);
  await page.clock.runFor(1500);
  await stroke([100, 114], [220, 114]);
  await page.clock.runFor(1500);
  await stroke([160, 158], [160, 158]);
  await page.clock.runFor(2400);
  await page.waitForTimeout(250);
  expect(await page.locator('.PaperLine--live .PaperInk').evaluateAll(all => all.map(one => one.childElementCount))).toEqual([2, 2, 2, 3]);
});

test('Back ends the writing with a finger first, and then the paper', async ({ page, appUrl }) => {
  await drill(page, appUrl, SAT);
  await openPaper(page);
  await layers(page, 1);
  await tap(page, 'ink');
  await layers(page, 2);
  const sheet = (await page.locator('.Paper__sheet').boundingBox())!;
  await page.mouse.move(sheet.x + 100, sheet.y + 80);
  await page.mouse.down();
  await page.mouse.move(sheet.x + 150, sheet.y + 120, { steps: 5 });
  await page.mouse.up();
  await send(page, { type: 'back', move: 'pull', by: 1 });
  expect(await page.locator('.Paper').evaluate(paper => new DOMMatrix(getComputedStyle(paper).transform).f)).toBe(0);
  await send(page, { type: 'back', move: 'done', by: 1 });
  await layers(page, 1);
  await expect(page.locator('.PaperKeys [data-key="x"]')).toBeVisible();
  expect(await kept(page), 'what was written is on the line').toEqual(['✎']);
  await send(page, { type: 'back', move: 'done', by: 1 });
  await layers(page, 0);
  await expect(page.locator('.Paper')).toHaveCount(0);
});

test('a finger beside a key is on it: in the gaps around it and in the margins, on all three boards', async ({ page, appUrl }) => {
  /** A finger down and up at a place, or flicked from it, or rested there. */
  const touchAt = async (x: number, y: number, [dx, dy]: readonly [number, number] = [0, 0], rests = 0) => {
    await page.mouse.move(x, y);
    await page.mouse.down();
    if (rests) await page.clock.runFor(rests);
    if (dx || dy) await page.mouse.move(x + dx, y + dy, { steps: 3 });
    await page.mouse.up();
  };
  const place = async (board: string, id: string) => (await page.locator(`${board} [data-key="${id}"]`).boundingBox())!;
  const around = async (board: string, id: string) => {
    const { x, y, width, height } = await place(board, id);
    for (const [px, py] of [[x + width / 2, y - 2], [x + width / 2, y + height + 2], [x - 2, y + height / 2], [x + width + 2, y + height / 2]]) await touchAt(px, py);
  };
  const wide = page.viewportSize()!.width;
  const middle = async (board: string, id: string) => { const { y, height } = await place(board, id); return y + height / 2; };

  await drill(page, appUrl, SAT);
  await openPaper(page);
  const paper = '.PaperKeys';
  await around(paper, '5');
  await touchAt(1, await middle(paper, 'x'));
  await touchAt(1, await middle(paper, 'x'), [4, -30]);
  await touchAt(wide - 1, await middle(paper, 'back'));
  await touchAt(wide - 1, await middle(paper, 'enter'));
  // What a key holds shows for a finger beside it as well.
  await touchAt(1, await middle(paper, 'x'), [0, 0], 500);
  await expect(more(page)).toBeVisible();
  await touchAt(1, await middle(paper, 'x'), [0, 0], 500);
  await expect(more(page)).toHaveCount(0);
  expect(await kept(page)).toEqual(['5 5 5 5 x', '']);
  // Delete held from the margin takes one after the other.
  await type(page, '1 2 3');
  await touchAt(wide - 1, await middle(paper, 'back'), [0, 0], 1200);
  expect((await kept(page))[1] ?? '').toBe('');
  // The strip of the system under the board is the system's: a swipe home writes nothing.
  const zero = await place(paper, '0');
  await touchAt(zero.x + zero.width / 2, zero.y + zero.height + 10);
  expect((await kept(page))[1] ?? '').toBe('');

  // While a finger writes there are places without a key: nothing is taken there, and beside a key it is.
  await tap(page, '7');
  await tap(page, 'ink');
  const back = await place(paper, 'back');
  await touchAt(back.x - 60, back.y + back.height / 2);
  expect((await kept(page))[1]).toBe('7');
  await touchAt(back.x - 1, back.y + back.height / 2);
  expect((await kept(page))[1] ?? '').toBe('');
  await tap(page, 'ink');

  await page.locator('.Paper__tool').click();
  await expect(page.locator('.PaperCalc')).toBeVisible();
  await page.waitForTimeout(320);
  const calculator = '.CalcKeys', written = page.locator('.PaperCalc__row--here .PaperCalc__field');
  await around(calculator, '5');
  await expect(written).toContainText('5555');
  await touchAt(1, await middle(calculator, 'x'), [4, -30]);
  await expect(written).toContainText(/5555.*2/);
  await touchAt(wide - 1, await middle(calculator, 'enter'));
  await expect(page.locator('.PaperCalc__row')).toHaveCount(2);

  await drill(page, appUrl, 'sat-m-a-01');
  const answer = page.locator('.PhoneEntry__field');
  await answer.click();
  await expect(page.locator('.PhonePad')).toBeVisible();
  await page.waitForTimeout(320);
  await around('.PhonePad', '5');
  await touchAt(1, await middle('.PhonePad', '4'));
  await touchAt(wide - 1, await middle('.PhonePad', 'minus'));
  await expect(answer).toHaveValue('55554-');
});
