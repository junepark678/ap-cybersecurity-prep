import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { expectNoHorizontalOverflow, measure } from './harness.ts';
import { appRoot } from './support/paths.ts';
import './support/trainer-boundary.ts';
import { fill, trainerText } from '../src/text/trainer.ts';
import { reasonText, setText } from '../src/text/trainer-set.ts';
import { skillsText } from '../src/text/trainer-skills.ts';

/**
 * The question screen (#532). The harness runs the real host over the real log, model, set controller and packs in the
 * browser's storage, so a reload is a restart; the test names the questions. One test runs the built page as it is.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const SIZES = [[360, 640], [360, 800], [412, 915], [960, 540], [1440, 900]] as const;
const LONG = 'x-fxset-001', LOG = 'x-fxset-002', FORMULA = 'x-fxset-003';
const CHOICE = 'x-fxtrainer-001', NUMERIC = 'x-fxtrainer-019', SAT = 'x-fxtrainer-046', SHORT = 'x-fxtrainer-007', UNIT = 'x-fxtrainer-008';
const FIGURE = 'x-fxtrainer-014', PLAN_FIGURE = 'x-fxtrainer-032', TABLE = 'x-fxtrainer-052', NETWORK_PATH = 'x-fxtrainer-015';
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-set-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
    plugins: [{ name: 'test-picker', setup: ({ onResolve }) => {
      onResolve({ filter: /^\.\/picker$/ }, ({ importer }) => importer.endsWith('/trainer/set.ts') ? { path: join(appRoot, 'e2e/support/trainer-set-picker.ts') } : null);
    } }],
  });
  harness = script.text;
});

const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const heading = (page: Page, n: number) => page.getByRole('heading', { level: 1, name: fill(setText.question, { n }), exact: true });
const option = (page: Page, id: string) => page.locator(`[data-option="${id}"]`);
const row = (page: Page, id: string) => page.locator(`[data-row="${id}"]`);
const field = (page: Page) => page.getByLabel(setText.answer, { exact: true });
const announcer = (page: Page) => page.locator('.TrainerSet__announcer');
const check = (page: Page) => button(page, setText.check);
const next = (page: Page) => page.locator('.TrainerButton--primary');
const settle = (page: Page) => page.waitForTimeout(SETTLED);

/** The address of the harness with questions that do not load, or not yet, from the start. */
const held = (appUrl: string, set: { packDelay?: number; packFails?: boolean; packLacks?: string }) => `${appUrl}?ask=${CHOICE}&set=${encodeURIComponent(JSON.stringify(set))}`;

async function open(page: Page, appUrl: string, ask: string[], why = 'weak') {
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?ask=${ask}&why=${why}`);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(heading(page, 1)).toBeFocused();
  await expect(page.locator('.TrainerQuestion .Blocks').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await settle(page);
}
const resume = (page: Page) => page.getByRole('button', { name: /^Continue/ }).click();
const records = (page: Page, type: string) => page.evaluate(wanted => Object.entries(localStorage)
  .filter(([key]) => key.includes('trainer/own/')).flatMap(([, value]) => value.slice(value.indexOf(':') + 1).trimEnd().split('\n'))
  .map(line => JSON.parse(line)).filter(record => record.type === wanted), type);
const breakStore = (page: Page, failure: 'no-space' | null) => page.evaluate(code => { window.trainerSet!.failure = code; }, failure);

/** Nothing runs out of the window sideways, and every control is big enough for a thumb. */
async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  const problems = await page.evaluate(() => {
    const inScroller = (element: Element) => !!element.parentElement?.closest('.Blocks__scroll, .Math__scroll, .Math__inline[data-wide], .PlanFigure__scroll, .TrainerSet__announcer');
    const wide = [...document.querySelectorAll('.Trainer *')].filter(element => {
      const box = element.getBoundingClientRect();
      return box.width > 0 && !inScroller(element) && (box.left < -0.5 || box.right > innerWidth + 0.5);
    });
    const small = [...document.querySelectorAll('.Trainer button, .Trainer [role="radio"], .Trainer input')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 40 || box.height < 40);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  });
  expect(problems).toEqual({ wide: [], small: [] });
  expect(await page.locator('.Trainer').evaluate(frame => [frame.scrollTop, frame.scrollHeight - frame.clientHeight]), 'only the page scrolls, not its frame').toEqual([0, 0]);
}

/** How much of the element shows in the page, from 0 to 1. */
const shows = (page: Page, selector: string) => page.locator(selector).first().evaluate(element => {
  const box = element.getBoundingClientRect();
  const main = document.querySelector('.TrainerPage')!.getBoundingClientRect();
  return Math.max(0, Math.min(box.bottom, main.bottom) - Math.max(box.top, main.top)) / box.height;
});

for (const [width, height] of SIZES) {
  test(`every state fits ${width}x${height}`, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    await page.setViewportSize({ width, height });
    const at = `${width}x${height}`;
    const still = () => page.locator('.TrainerPage').evaluate(element => new Promise<void>(done => {
      let top = -1;
      const look = () => { if (element.scrollTop === top) done(); else { top = element.scrollTop; setTimeout(look, 80); } };
      look();
    }));
    const picture = async (name: string) => { await still(); await expectFits(page); await shot(`${name}-${at}`, 'viewport'); };

    await open(page, appUrl, [LONG, CHOICE]);
    await picture('01-passage');
    await option(page, 'b').click();
    await expect(option(page, 'b')).toHaveAttribute('aria-checked', 'true');
    await picture('02-passage-chosen');
    await check(page).click();
    await expect(row(page, 'b')).toContainText(setText.wrong);
    await still();
    expect(await shows(page, '.TrainerVerdict__word'), 'the verdict shows without scrolling').toBe(1);
    expect(await shows(page, '.TrainerVerdict .Blocks__paragraph'), 'and so does the start of the feedback').toBeGreaterThan(0.4);
    await picture('03-passage-wrong');
    await page.locator('.TrainerExplanation').evaluate(element => element.scrollIntoView({ block: 'start', behavior: 'instant' }));
    await picture('04-passage-explanation');
    await button(page, setText.flag).click();
    await picture('05-flag');
    await button(page, setText.flagReasons.unclear).click();
    await expect(page.getByText(setText.flagged)).toBeVisible();
    await picture('06-flagged');
    await next(page).click();
    await expect(heading(page, 2)).toBeFocused();
    await settle(page);
    await picture('07-choice');
    // Striking out (#714): the exam’s switch at the end of the row of buttons and its control beside each choice, with one choice struck.
    await button(page, setText.strikeout).click();
    await page.locator('[data-control="c"]').click();
    await expect(row(page, 'c')).toHaveClass(/ChoiceRow--eliminated/);
    await picture('07a-choice-struck');
    await button(page, setText.strikeout).click();
    await picture('07b-choice-struck-plain');
    await option(page, 'a').click();
    await check(page).click();
    await expect(row(page, 'a')).toContainText(setText.right);
    await picture('08-choice-right');

    await open(page, appUrl, [CHOICE], 'retry');
    await button(page, setText.dontKnow).click();
    await expect(page.locator('.TrainerVerdict')).toContainText(setText.notKnown);
    await picture('09-not-known');
    await open(page, appUrl, [CHOICE]);
    await check(page).click();
    await expect(page.getByText(setText.chooseFirst)).toBeVisible();
    await picture('10-nothing-chosen');
    await button(page, setText.dontKnow).click();
    await expect(page.locator('.TrainerVerdict')).toContainText(setText.notKnown);
    await expect(page.getByText(setText.chooseFirst)).toHaveCount(0);
    await picture('10-then-not-known');
    await open(page, appUrl, [CHOICE]);
    await option(page, 'c').click();
    await breakStore(page, 'no-space');
    await check(page).click();
    await expect(page.getByText(setText.unsaved)).toBeVisible();
    await picture('11-not-saved');
    await button(page, setText.leave).click();
    await expect(page.getByRole('dialog')).toBeVisible();
    await picture('12-leave-unsaved');

    for (const [item, name] of [[LOG, '13-log-and-table'], [FORMULA, '14-wide-formula'], [FIGURE, '15-figure'], [PLAN_FIGURE, '16-figure-number'], [TABLE, '17-table'], [UNIT, '18-number-with-unit']] as const) {
      await open(page, appUrl, [item]);
      await page.waitForFunction(() => [...document.images].every(image => image.complete && image.naturalWidth > 0));
      await picture(name);
    }
    await open(page, appUrl, [NUMERIC, SHORT]);
    await field(page).fill('1 1/2');
    await check(page).click();
    await expect(page.getByText(setText.notANumber)).toBeVisible();
    await picture('19-not-a-number');
    await field(page).fill('1/4');
    await check(page).click();
    await expect(page.locator('.TrainerVerdict')).toContainText('The factor from the inside derivative is off.');
    await picture('20-near-value');
    await settle(page);
    await next(page).click();
    await expect(heading(page, 2)).toBeFocused();
    await picture('21-short');
    await settle(page);
    await field(page).fill('Password spraying');
    await check(page).click();
    await expect(page.locator('.TrainerVerdict')).toContainText(setText.right);
    await picture('22-short-right');
    await settle(page);
    await expect(next(page), 'the button says that this was the last one').toHaveText(setText.finish);
    await next(page).click();
    await expect(page.getByRole('heading', { name: fill(skillsText.result, { right: 1, count: 2 }) })).toBeFocused();
    await picture('23-finished');

    await page.goto(held(appUrl, { packDelay: 60_000 }));
    await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
    await expect(page.locator('.TrainerQuestion > p[aria-hidden]')).toHaveText(setText.loading);
    await picture('24-loading');
    await page.goto(held(appUrl, { packFails: true }));
    await resume(page);
    await expect(page.getByText(setText.loadFailed)).toBeVisible();
    await picture('25-not-loaded');
  });
}

/** An on-screen keyboard of that height: `over` the page it only shrinks what is seen of the window, beside it the window itself. */
async function openKeyboard(page: Page, height: number, over: boolean) {
  await field(page).click();
  const { width, height: whole } = page.viewportSize()!;
  if (!over) return page.setViewportSize({ width, height: whole - height });
  return page.evaluate(covered => {
    const seen = window.visualViewport!;
    Object.defineProperty(seen, 'height', { configurable: true, get: () => innerHeight - covered });
    seen.dispatchEvent(new Event('resize'));
  }, height);
}

test('every kind of question can be read and answered at 360x640 with the keyboard open, laid over the page or not', async ({ page, appUrl, shot }) => {
  test.setTimeout(90_000);
  const KEYBOARD = 290;
  for (const over of [true, false]) {
    for (const [item, answer] of [[NUMERIC, '3/2'], [SAT, '5'], [SHORT, 'password spraying'], [NETWORK_PATH, 'x'], [PLAN_FIGURE, '2'], [UNIT, '4']] as const) {
      await page.setViewportSize({ width: 360, height: 640 });
      await open(page, appUrl, [item]);
      await openKeyboard(page, KEYBOARD, over);
      const free = 640 - KEYBOARD;
      // The page takes a moment to follow the keyboard: under load, longer than one look.
      for (const control of [field(page), check(page)]) await expect(async () => {
        const box = await measure(control);
        expect(box.y, `${item} over=${over}`).toBeGreaterThanOrEqual(0);
        expect(box.y + box.height, `${item} over=${over}`).toBeLessThanOrEqual(free);
      }).toPass({ timeout: 5_000 });
      // The whole question can be scrolled through above the keyboard.
      const page_ = page.locator('.TrainerPage');
      await page_.evaluate(element => element.scrollTo({ top: 0, behavior: 'instant' }));
      expect((await measure(page.locator('.TrainerQuestion .Blocks').first())).y).toBeLessThan(free - 90);
      await expectFits(page);
      if (item === UNIT || item === NUMERIC) await shot(`keyboard-${over ? 'over' : 'beside'}-${item}-360x640`, 'viewport');
      await field(page).pressSequentially(answer);
      await field(page).press('Enter');
      await expect(page.locator('.TrainerVerdict')).toBeVisible();
      await expect(field(page), 'the keyboard closes').not.toBeFocused();
      expect((await records(page, 'answer')).pop()).toMatchObject({ item, given: answer });
    }
  }
});

for (const [width, height, keyboard] of [[360, 640, 290], [412, 915, 300]] as const)
  test(`the keyboard hides neither what can be typed nor the correction at ${width}x${height}`, async ({ page, appUrl, shot }) => {
    for (const over of [true, false]) for (const item of [NUMERIC, UNIT, PLAN_FIGURE]) {
      const at = `${item} ${over ? 'over' : 'beside'}`;
      await page.setViewportSize({ width, height });
      await open(page, appUrl, [item]);
      await openKeyboard(page, keyboard, over);
      const inView = async (selector: string) => {
        await expect.poll(() => shows(page, selector), `${selector} ${at}`).toBe(1);
        expect(await shows(page, '.TrainerEntry__field'), `the field ${at}`).toBe(1);
        await expect.poll(async () => { const { y, height: tall } = await measure(check(page)); return y + tall; }, `the button ${at}`).toBeLessThanOrEqual(height - keyboard);
      };
      await inView('.TrainerEntry__help');
      await field(page).pressSequentially('1 1/2');
      await check(page).click();
      await expect(page.locator('.TrainerEntry .TrainerSet__problem')).toHaveText(setText.notANumber);
      await inView('.TrainerEntry .TrainerSet__problem');
      await shot(`correction-${over ? 'over' : 'beside'}-${item}-${width}x${height}`, 'viewport');
      // Scrolled away, it comes back with the next Check.
      await page.locator('.TrainerPage').evaluate(element => element.scrollTo({ top: 0, behavior: 'instant' }));
      await check(page).click();
      await inView('.TrainerEntry .TrainerSet__problem');
    }
  });

test('the wide parts of a question scroll inside their own boxes, and formulas and figures are drawn', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await open(page, appUrl, [LOG]);
  for (const name of ['auth.log', 'Table']) {
    const box = page.locator('.TrainerQuestion').getByRole(name === 'Table' ? 'region' : 'list', { name });
    expect(await box.evaluate(element => element.scrollWidth > element.clientWidth), name).toBe(true);
    await box.focus();
    await page.keyboard.press('ArrowRight');
    await expect.poll(() => box.evaluate(element => element.scrollLeft)).toBeGreaterThan(0);
  }
  await open(page, appUrl, [FORMULA]);
  expect(await page.locator('.Math__scroll').first().evaluate(element => element.scrollWidth > element.clientWidth)).toBe(true);
  await expect(page.locator('.TrainerQuestion math').first()).toBeVisible();
  for (const item of [FIGURE, PLAN_FIGURE]) {
    await open(page, appUrl, [item]);
    await expect.poll(() => page.locator('.TrainerQuestion img').evaluate(image => (image as HTMLImageElement).naturalWidth)).toBeGreaterThan(0);
  }
});

test('the verdict is a word and an icon, is announced once, and then the answer cannot change', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, SHORT]);
  await page.evaluate(() => {
    const said: string[] = (window as unknown as { said: string[] }).said = [];
    const node = document.querySelector('.TrainerSet__announcer')!;
    new MutationObserver(() => { if (node.textContent) said.push(node.textContent); }).observe(node, { childList: true, characterData: true, subtree: true });
  });
  await expect(announcer(page)).toHaveAttribute('role', 'status');
  await option(page, 'b').click();
  await check(page).click();
  await expect(announcer(page)).toHaveText(setText.wrong);
  expect(await page.evaluate(() => (window as unknown as { said: string[] }).said)).toEqual([setText.wrong]);
  await expect(row(page, 'b').locator('.TrainerVerdict__word')).toHaveText(setText.wrong);
  await expect(row(page, 'b').locator('.TrainerChoice__badge .Icon--close')).toBeVisible();
  await expect(row(page, 'a').locator('.TrainerChoice__badge .Icon--check')).toBeVisible();
  await expect(row(page, 'a')).toContainText(setText.rightChoice);
  await expect(option(page, 'b')).toHaveAccessibleDescription(new RegExp(`^${setText.wrong}`));
  await expect(option(page, 'a')).toHaveAccessibleDescription(setText.rightChoice);

  await option(page, 'a').click();
  await page.keyboard.press('1');
  await expect(option(page, 'b')).toHaveAttribute('aria-checked', 'true');
  await expect(page.getByRole('radiogroup', { name: setText.choices })).toHaveAttribute('aria-readonly', 'true');
  expect(await records(page, 'answer')).toHaveLength(1);

  await settle(page);
  await next(page).click();
  await settle(page);
  await field(page).fill('brute force');
  await check(page).click();
  await expect(field(page)).toHaveJSProperty('readOnly', true);
  await expect(page.locator('.TrainerVerdict')).toContainText('Brute force tries many passwords');
  await expect(page.locator('.TrainerVerdict')).toContainText('password spraying');
});

test('a wrong choice shows its own feedback first, in its place, and then the explanation', async ({ page, appUrl }) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await open(page, appUrl, [LONG]);
  await option(page, 'c').click();
  const order = () => page.locator('.TrainerChoiceRow').evaluateAll(rows => rows.map(element => (element as HTMLElement).dataset.row));
  const before = await order();
  const above = await page.locator('.TrainerChoiceRow').first().evaluate((first, chosen) => document.querySelector(`[data-row="${chosen}"]`)!.getBoundingClientRect().top - first.getBoundingClientRect().top, 'c');
  await check(page).click();
  await expect(row(page, 'c')).toContainText('Fifty years is how long the ledgers lay in a cupboard.');
  expect(await order()).toEqual(before);
  expect(await page.locator('.TrainerChoiceRow').first().evaluate((first, chosen) => document.querySelector(`[data-row="${chosen}"]`)!.getBoundingClientRect().top - first.getBoundingClientRect().top, 'c'),
    'marking the right row moves none above the chosen one').toBe(above);
  expect(await page.evaluate(() => {
    const words = document.querySelector('.TrainerQuestion')!.textContent!;
    return words.indexOf('Fifty years is how long') < words.indexOf('The passage moves from');
  })).toBe(true);
  await expect(page.getByText('The first paragraph gives the record'), 'the feedback of options not chosen stays out').toHaveCount(0);
});

test('Next is the button that was Check, and stands where the reading ends', async ({ page, appUrl }) => {
  for (const [width, height] of [[360, 640], [412, 915], [1440, 900]] as const) {
    await page.setViewportSize({ width, height });
    await open(page, appUrl, [LONG, CHOICE]);
    await option(page, 'd').click();
    const before = await measure(check(page));
    await check(page).click();
    await expect(next(page)).toHaveText(setText.next);
    await expect(next(page), 'so Enter goes on').toBeFocused();
    await expect(page.locator('.TrainerVerdict')).toBeVisible();
    const after = await measure(next(page));
    expect([after.x, after.height]).toEqual([before.x, before.height]);
    const explanation = await measure(page.locator('.TrainerExplanation'));
    expect(after.y).toBeGreaterThanOrEqual(explanation.y + explanation.height);
  }
});

test('text that is no number asks for a correction and is not a miss', async ({ page, appUrl }) => {
  await open(page, appUrl, [NUMERIC, SAT]);
  for (const text of ['', 'abc', '1 1/2', '3/']) {
    await field(page).fill(text);
    await check(page).click();
    await expect(page.locator('.TrainerEntry [role="status"]')).toHaveText(text ? setText.notANumber : setText.typeFirst);
    await expect(field(page)).toHaveAttribute('aria-invalid', 'true');
    await expect(field(page)).toBeEditable();
  }
  await expect(field(page)).toBeFocused();
  await field(page).fill('1.5000000000000000');
  await check(page).click();
  await expect(page.locator('.TrainerEntry [role="status"]')).toHaveText(fill(setText.tooLong, { limit: 16 }));
  expect(await records(page, 'answer')).toEqual([]);
  await field(page).fill(' 6/4 ');
  await expect(field(page)).not.toHaveAttribute('aria-invalid', 'true');
  await check(page).click();
  await expect(announcer(page)).toHaveText(setText.right);
  expect(await records(page, 'answer')).toEqual([expect.objectContaining({ kind: 'numeric', given: '6/4', ok: true })]);
});

test('options keep their order and the entry comes back after a reload, and the log stores the option id', async ({ page, appUrl }) => {
  await open(page, appUrl, [LONG, SHORT]);
  const order = () => page.locator('[data-option]').evaluateAll(options => options.map(element => (element as HTMLElement).dataset.option));
  const first = await order();
  await option(page, 'c').click();
  await expect(option(page, 'c')).toHaveAttribute('aria-checked', 'true');
  await expect.poll(() => page.evaluate(() => localStorage.getItem('apcy:trainer:trainer/draft.json'))).toContain('"given":"c"');
  await page.reload();
  await resume(page);
  await expect(option(page, 'c')).toHaveAttribute('aria-checked', 'true');
  expect(await order()).toEqual(first);
  await settle(page);
  await check(page).click();
  await expect(announcer(page)).toHaveText(setText.wrong);

  // After Check the answer is in the log, and the set goes on with the next question.
  await page.reload();
  await expect(page.getByRole('button', { name: 'Continue, 1 done' })).toBeVisible();
  await resume(page);
  await expect(heading(page, 2)).toBeFocused();
  expect(await records(page, 'answer')).toEqual([expect.objectContaining({ item: LONG, given: 'c', ok: false, n: 1, why: 'weak' })]);
  await field(page).fill('password spr');
  await expect.poll(() => page.evaluate(() => localStorage.getItem('apcy:trainer:trainer/draft.json'))).toContain('password spr');
  await page.reload();
  await resume(page);
  await expect(field(page)).toHaveValue('password spr');
});

test('a set with a recent draft can be continued, however old its last answer is', async ({ page, appUrl }) => {
  await page.clock.install();
  await open(page, appUrl, [CHOICE, SHORT]);
  await option(page, 'a').click();
  await check(page).click();
  await expect(announcer(page)).toHaveText(setText.right);
  await page.reload();
  await page.clock.fastForward('11:30:00');
  await resume(page);
  await expect(heading(page, 2)).toBeFocused();
  await field(page).fill('password spr');
  await expect.poll(() => page.evaluate(() => localStorage.getItem('apcy:trainer:trainer/draft.json'))).toContain('password spr');
  await page.reload();
  await page.clock.fastForward('01:00:00');
  await expect(page.getByRole('button', { name: 'Continue, 1 done' })).toBeVisible();
  await resume(page);
  await expect(field(page)).toHaveValue('password spr');

  // Left alone for longer than the 12 hours, it is closed and no longer offered, also on a Start that stays open.
  await button(page, setText.leave).click();
  await expect(page.getByRole('button', { name: 'Continue, 1 done' })).toBeVisible();
  await page.reload();
  await expect(page.getByRole('button', { name: 'Continue, 1 done' })).toBeVisible();
  await page.clock.fastForward('12:01:00');
  await expect(page.getByRole('button', { name: /^Continue/ })).toHaveCount(0);
  await expect(page.getByRole('button', { name: /^Start 5 minutes/ })).toBeVisible();
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'left' })]);
});

test('an app that was out of sight overnight shows the new day’s Start as it comes back', async ({ page, appUrl }) => {
  await page.clock.install();
  await open(page, appUrl, [CHOICE, SHORT]);
  await option(page, 'a').click();
  await check(page).click();
  await button(page, setText.leave).click();
  await expect(page.getByRole('button', { name: 'Continue, 1 done' })).toBeVisible();
  await expect(page.getByRole('button', { name: /^Start 5 minutes.* due/ })).toHaveCount(0);
  // The phone lets nothing of a hidden app run, so no timer has gone off when it comes back.
  await page.clock.setSystemTime(await page.evaluate(() => Date.now()) + 36 * 3_600_000);
  await page.evaluate(() => document.dispatchEvent(new Event('visibilitychange')));
  await expect(page.getByRole('button', { name: /^Start 5 minutes.* due/ })).toBeVisible();
  await expect(page.getByRole('button', { name: /^Continue/ })).toHaveCount(0);
});

test('focus goes on to the next button when "I don’t know" has been used', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, SHORT]);
  await button(page, setText.dontKnow).click();
  await expect(announcer(page)).toHaveText(setText.notKnown);
  await expect(next(page)).toBeFocused();
  await settle(page);
  await page.keyboard.press('Enter');
  await expect(heading(page, 2)).toBeFocused();
});

test('a slow save of the end of the set is named', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE]);
  await option(page, 'b').click();
  await check(page).click();
  await expect(next(page)).toHaveText(setText.finish);
  await settle(page);
  await page.evaluate(() => { window.trainerSet!.delay = 2500; });
  await next(page).click();
  await expect(next(page)).toHaveText(setText.saving);
  await expect(next(page)).toHaveAttribute('aria-disabled', 'true');
  await expect.poll(async () => (await records(page, 'set_end')).length).toBe(1);
  await expect(page.getByText(setText.saving, { exact: true })).toHaveCount(0);
});

test('the answer is stored before the verdict, and a double tap or a held Enter records one answer', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, LONG, SHORT, FORMULA]);
  await page.evaluate(() => { window.trainerSet!.delay = 2500; });
  await option(page, 'b').click();
  await check(page).dblclick();
  await expect(next(page), 'a slow save is named').toHaveText(setText.saving);
  await expect(button(page, setText.dontKnow)).toHaveAttribute('aria-disabled', 'true');
  await expect(page.locator('.TrainerVerdict')).toHaveCount(0);
  expect(await records(page, 'answer')).toEqual([]);
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  expect(await records(page, 'answer')).toHaveLength(1);

  await page.evaluate(() => { window.trainerSet!.delay = 0; });
  await settle(page);
  await next(page).click();
  await expect(heading(page, 2)).toBeFocused();
  await settle(page);
  // A double tap on Check neither answers twice nor skips the feedback.
  await option(page, 'b').click();
  await check(page).dblclick();
  await expect(announcer(page)).toHaveText(setText.wrong);
  await expect(heading(page, 2)).toBeVisible();
  expect(await records(page, 'answer')).toHaveLength(2);

  await settle(page);
  await next(page).dblclick();
  await expect(heading(page, 3)).toBeVisible();
  await settle(page);
  expect(await records(page, 'answer'), 'a double tap on Next does not answer the next question').toHaveLength(2);

  await field(page).fill('brute force');
  await field(page).focus();
  await page.keyboard.down('Enter');
  for (let k = 0; k < 12; k += 1) { await page.keyboard.down('Enter'); await page.waitForTimeout(60); }
  await page.keyboard.up('Enter');
  await expect(heading(page, 3)).toBeVisible();
  expect(await records(page, 'answer')).toHaveLength(3);
});

test('an answer that is not saved says so until a retry succeeds; Next waits and leaving asks once', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, SHORT]);
  await breakStore(page, 'no-space');
  await option(page, 'b').click();
  await check(page).click();
  const notice = page.getByRole('alert');
  await expect(notice).toContainText(setText.unsaved);
  await expect(row(page, 'b')).toContainText(setText.wrong);
  await expect(page.locator('.TrainerExplanation')).toBeAttached();
  await settle(page);
  await expect(next(page)).toHaveAttribute('aria-disabled', 'true');
  await next(page).click({ force: true });
  await page.keyboard.press('Enter');
  await expect(heading(page, 1)).toBeVisible();
  await button(page, trainerText.tryAgain).click();
  await expect(notice).toContainText(setText.unsaved);
  expect(await records(page, 'answer')).toEqual([]);

  // Every way out asks, and each question can be answered with Stay.
  const dialog = page.getByRole('dialog', { name: setText.leaveUnsaved });
  for (const way of [() => button(page, setText.leave).click(), () => page.keyboard.press('Escape'), () => page.goBack()]) {
    await way();
    await expect(dialog).toContainText(setText.leaveUnsavedWhy);
    await dialog.getByRole('button', { name: setText.stay }).last().click();
    await expect(dialog).toHaveCount(0);
    await expect(heading(page, 1)).toBeVisible();
  }
  await page.keyboard.press('Escape');
  await dialog.getByRole('button', { name: setText.leave }).click();
  await expect(page.getByRole('heading', { name: trainerText.area })).toBeFocused();
  await expect(page.getByRole('button', { name: /^Continue/ })).toHaveAccessibleName('Continue, none done yet');

  // A new set does not start over it, and Continue finds the answer still there to be saved.
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(page.getByRole('status')).toContainText('The set did not start');
  await resume(page);
  await expect(notice).toContainText(setText.unsaved);
  await breakStore(page, null);
  await button(page, trainerText.tryAgain).click();
  await expect(notice).toBeEmpty();
  await expect(next(page), 'focus does not go with the notice').toBeFocused();
  expect(await records(page, 'answer')).toHaveLength(1);
  await settle(page);
  await next(page).click();
  await expect(heading(page, 2)).toBeFocused();
  await button(page, setText.leave).click();
  await expect(page.getByRole('button', { name: 'Continue, 1 done' }), 'with all saved nothing is asked').toBeVisible();
});

test('the whole set works by keyboard, and the keys do nothing while typing', async ({ page, appUrl }) => {
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?ask=${[LONG, CHOICE, SHORT, NUMERIC]}`);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).focus();
  await page.keyboard.press('Enter');
  await expect(heading(page, 1)).toBeFocused();
  await settle(page);
  const third = await page.locator('[data-option]').nth(2).getAttribute('data-option');
  await page.keyboard.press('3');
  await expect(page.locator('[data-option]').nth(2)).toBeFocused();
  await expect(page.locator('[data-option]').nth(2)).toHaveAttribute('aria-checked', 'true');
  await page.keyboard.press('ArrowDown');
  await expect(page.locator('[data-option]').nth(3)).toBeFocused();
  await expect(page.locator('[data-option]').nth(2), 'the arrows only look').toHaveAttribute('aria-checked', 'true');
  await page.keyboard.press('3');
  await page.keyboard.press('Enter');
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  expect(await records(page, 'answer')).toEqual([expect.objectContaining({ given: third })]);
  await settle(page);
  await page.keyboard.press('Enter');
  await expect(heading(page, 2)).toBeFocused();
  await settle(page);
  await page.keyboard.press('n');
  await expect(announcer(page)).toHaveText(setText.notKnown);
  expect((await records(page, 'answer'))[1]).toMatchObject({ given: null, ok: false, kind: 'choice' });

  await page.keyboard.press('f');
  await expect(button(page, setText.flagReasons.wrong)).toBeFocused();
  await page.keyboard.press('Escape');
  await expect(button(page, setText.flag)).toBeFocused();
  await page.keyboard.press('f');
  await page.keyboard.press('Enter');
  await expect(page.getByText(setText.flagged)).toBeFocused();
  expect(await records(page, 'flag')).toEqual([expect.objectContaining({ item: CHOICE, reason: 'wrong', on: true })]);
  await page.keyboard.press('Tab');
  await page.keyboard.press('Enter');
  await expect(button(page, setText.flag)).toBeFocused();
  expect((await records(page, 'flag'))[1]).toMatchObject({ item: CHOICE, on: false });

  await settle(page);
  await heading(page, 2).focus();
  await page.keyboard.press('Enter');
  await expect(heading(page, 3)).toBeFocused();
  await settle(page);
  await field(page).focus();
  await page.keyboard.type('1d2f');
  await expect(field(page)).toHaveValue('1d2f');
  await expect(button(page, setText.dontKnow)).toBeVisible();
  await expect(button(page, setText.flag)).toHaveAttribute('aria-expanded', 'false');
  await page.keyboard.press('Enter');
  await expect(announcer(page)).toHaveText(setText.wrong);
  await settle(page);
  await page.keyboard.press('Enter');
  await expect(heading(page, 4)).toBeFocused();
  // Escape leaves, and Continue is the first button of Start.
  await page.keyboard.press('Escape');
  await expect(page.getByRole('button', { name: 'Continue, 3 done' })).toBeVisible();
});

test('the letters work with a Korean keyboard layout on', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE]);
  const press = (key: string, code: string) => page.evaluate(([key, code]) => { document.body.dispatchEvent(new KeyboardEvent('keydown', { key, code, bubbles: true, cancelable: true })); }, [key, code]);
  await press('ㄴ', 'KeyS');
  await expect(page.locator('[data-option][aria-checked="true"]'), 'a letter that names no choice chooses none').toHaveCount(0);
  await press('ㅊ', 'KeyC');
  await expect(page.locator('[data-option]').nth(2)).toHaveAttribute('aria-checked', 'true');
  await press('ㅜ', 'KeyN');
  await expect(announcer(page)).toHaveText(setText.notKnown);
});

test('each choice has its letter, by its place on the screen, and the letter or the digit chooses it', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, NUMERIC, CHOICE]);
  const options = page.locator('[data-option]');
  await expect(page.locator('.TrainerChoice__badge')).toHaveText(['A', 'B', 'C', 'D']);
  await expect(options.nth(2)).toHaveAccessibleName(/^C /);
  for (const [key, place] of [['b', 1], ['D', 3], ['1', 0], ['c', 2], ['4', 3], ['a', 0]] as const) {
    await page.keyboard.press(key);
    await expect(options.nth(place), key).toHaveAttribute('aria-checked', 'true');
    await expect(options.nth(place), key).toBeFocused();
  }
  // No letter past the last choice does anything, and a letter with Ctrl is the browser's.
  await page.keyboard.press('e');
  await page.keyboard.press('Control+b');
  await expect(options.first()).toHaveAttribute('aria-checked', 'true');
  expect(await records(page, 'answer')).toEqual([]);
  await expect(button(page, setText.dontKnow)).toHaveAttribute('aria-keyshortcuts', 'N');
  const first = await options.first().getAttribute('data-option');
  await page.keyboard.press('Enter');
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  expect(await records(page, 'answer')).toEqual([expect.objectContaining({ given: first })]);
  // After the check the mark takes the letter's place in the row that was chosen and in the right one.
  await expect(page.locator('.TrainerChoiceRow--other .TrainerChoice__badge').first()).toHaveText(/^[A-D]$/);
  await expect(page.locator('.TrainerChoiceRow--right .TrainerChoice__badge .Icon--check')).toBeVisible();
  await settle(page);
  await page.keyboard.press('Enter');
  await expect(heading(page, 2)).toBeFocused();
  await settle(page);
  // A question with a field has no choices to name: D is no longer "I don't know", N is.
  await page.keyboard.press('d');
  await page.keyboard.press('a');
  await expect(announcer(page)).toHaveText('');
  await page.keyboard.press('n');
  await expect(announcer(page)).toHaveText(setText.notKnown);
});

test('striking out is the exam’s: its button, its row buttons, its keys and its look, by the exam’s rule, and never in the record', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, NUMERIC]);
  const mode = button(page, setText.strikeout);
  const places = await page.locator('[data-option]').evaluateAll(all => all.map(node => (node as HTMLElement).dataset.option!));
  const letter = (id: string) => 'ABCD'[places.indexOf(id)];
  const strikeOf = (id: string) => button(page, fill(setText.strikeOut, { letter: letter(id) }));
  const undoOf = (id: string) => button(page, fill(setText.bringBack, { letter: letter(id) }));
  const struck = () => page.locator('.ChoiceRow--eliminated').evaluateAll(all => all.map(node => (node as HTMLElement).dataset.row!).sort());
  const chosen = () => page.locator('[data-option][aria-checked="true"]').evaluateAll(all => all.map(node => (node as HTMLElement).dataset.option!));
  const lines = () => page.evaluate(() => Object.entries(localStorage).filter(([key]) => key.includes('trainer/own/')).map(([, value]) => value).join('\n'));
  const before = await lines();

  // Off at first: no control, and the rows as they were.
  await expect(mode).toHaveAttribute('aria-pressed', 'false');
  await expect(page.locator('.ChoiceControl')).toHaveCount(0);
  const rowsBefore = await page.locator('.TrainerChoiceRow').evaluateAll(all => all.map(node => Math.round(node.getBoundingClientRect().height)));
  // The switch has the corners of the buttons it stands beside, and switched on their blue.
  const drawn = (selector: string) => page.locator(selector).first().evaluate(node => { const { borderTopLeftRadius: corner, backgroundColor: fill } = getComputedStyle(node); return { corner, fill }; });
  const beside = await drawn('.TrainerSet__buttons .TrainerButton--quiet');
  expect((await drawn('.IconButton--eliminator')).corner).toBe(beside.corner);
  await mode.click();
  await expect(mode).toHaveAttribute('aria-pressed', 'true');
  await page.mouse.move(0, 0);
  await expect.poll(async () => (await drawn('.IconButton--eliminator')).fill).toBe(await page.evaluate(() => {
    const probe = document.createElement('i');
    probe.style.backgroundColor = 'var(--colour-accent)';
    document.querySelector('.TrainerSet')!.append(probe);
    const colour = getComputedStyle(probe).backgroundColor;
    probe.remove();
    return colour;
  }));
  expect((await drawn('.IconButton--eliminator')).corner).toBe(beside.corner);
  await expect(page.locator('.ChoiceControl')).toHaveCount(4);
  await expect(page.getByRole('radiogroup', { name: setText.choices }).locator('[role="radio"]'), 'the group still holds the four').toHaveCount(4);
  // Each control stands beside its row, at its middle, and the page gets no wider.
  for (const id of places) {
    const [box, control] = await Promise.all([row(page, id).boundingBox(), page.locator(`[data-control="${id}"]`).boundingBox()]);
    expect(Math.abs(box!.y + box!.height / 2 - (control!.y + control!.height / 2)), id).toBeLessThanOrEqual(1);
    expect(control!.x, id).toBeGreaterThanOrEqual(box!.x + box!.width);
  }
  await expectNoHorizontalOverflow(page);

  // A press strikes the row: the exam's line and its grey, said as the exam says it, with Undo in the same place.
  await strikeOf('b').click();
  expect(await struck()).toEqual(['b']);
  await expect(undoOf('b')).toBeFocused();
  await expect(undoOf('b')).toHaveText(setText.strikeUndo);
  await expect(option(page, 'b'), 'said after the letter, in the name').toHaveAccessibleName(new RegExp(`^${letter('b')} ${setText.struck} \\S`));
  const look = await row(page, 'b').evaluate(node => {
    const line = getComputedStyle(node.querySelector('.ChoiceRow__strike')!), probe = document.createElement('i');
    probe.style.color = 'var(--colour-eliminated)';
    node.append(probe);
    const grey = getComputedStyle(probe).color;
    probe.remove();
    return { line: parseFloat(line.height), position: line.position, grey, badge: getComputedStyle(node.querySelector('.TrainerChoice__badge')!).color,
      words: getComputedStyle(node.querySelector('.TrainerChoice__text .Blocks')!).color };
  });
  expect(look.position).toBe('absolute');
  expect(look.line).toBeGreaterThan(0);
  expect([look.badge, look.words]).toEqual([look.grey, look.grey]);
  expect(await page.locator('.TrainerChoiceRow').evaluateAll(all => all.map(node => Math.round(node.getBoundingClientRect().height))), 'nothing moves').toEqual(rowsBefore);
  await expectNoHorizontalOverflow(page);

  // The exam's rule: choosing a struck choice brings it back, and striking the chosen one takes the choice back.
  await option(page, 'b').click();
  expect([await struck(), await chosen()]).toEqual([[], ['b']]);
  await strikeOf('b').click();
  expect([await struck(), await chosen()]).toEqual([['b'], []]);
  await page.keyboard.press(letter('b').toLowerCase());
  expect([await struck(), await chosen()]).toEqual([[], ['b']]);

  // The exam's keys. Ctrl+Alt+O is the mode; what is struck stays struck without the buttons.
  await strikeOf('c').click();
  await page.keyboard.press('Control+Alt+o');
  await expect(mode).toHaveAttribute('aria-pressed', 'false');
  await expect(page.locator('.ChoiceControl')).toHaveCount(0);
  expect(await struck()).toEqual(['c']);
  // Ctrl+Alt+1 to 4 strike by the place, and turn the mode on first; again, they bring the choice back.
  await page.keyboard.press(`Control+Alt+Digit${places.indexOf('a') + 1}`);
  await expect(mode).toHaveAttribute('aria-pressed', 'true');
  expect(await struck()).toEqual(['a', 'c']);
  await page.keyboard.press(`Control+Alt+Digit${places.indexOf('c') + 1}`);
  expect(await struck()).toEqual(['a']);
  // The fallback of every shortcut: Control + comma, then the key.
  await page.keyboard.press('Control+Comma');
  await page.keyboard.press(`Digit${places.indexOf('d') + 6}`);
  expect([await struck(), await chosen()]).toEqual([['a', 'd'], ['b']]);
  expect(await page.evaluate(() => localStorage.getItem('apcy:trainer-strikeout'))).toBe('on');

  // It is the learner's own note: nothing of it is in the record, and it is there again after Leave and Continue.
  expect(await lines()).toBe(before);
  await button(page, setText.leave).click();
  await resume(page);
  await expect(heading(page, 1)).toBeFocused();
  expect([await struck(), await chosen()]).toEqual([['a', 'd'], ['b']]);
  await expect(page.locator('.ChoiceControl'), 'and so is the mode').toHaveCount(4);

  // The check writes the line it always wrote. Then the right answer is shown in full, though it was struck; a wrong
  // one stays struck; and nothing more can be struck.
  await settle(page);
  await check(page).click();
  await expect(page.locator('.TrainerVerdict')).toBeVisible();
  const answers = await records(page, 'answer');
  expect(answers).toEqual([expect.objectContaining({ given: 'b', ok: false, kind: 'choice' })]);
  expect(Object.keys(answers[0] as object).sort()).toEqual(['d', 'dev', 'given', 'id', 'item', 'kind', 'ms', 'n', 'ok', 'rev', 'seq', 'set', 'skill', 't', 'type', 'v', 'why']);
  expect(await struck()).toEqual(['d']);
  await expect(row(page, 'a').locator('.TrainerChoice__badge .Icon--check')).toBeVisible();
  await expect(option(page, 'a')).toHaveAccessibleDescription(setText.rightChoice);
  await expect(page.locator('.ChoiceControl')).toHaveCount(0);
  await expect(mode).toHaveCount(0);
  await page.keyboard.press(`Control+Alt+Digit${places.indexOf('c') + 1}`);
  expect(await struck()).toEqual(['d']);

  // A question with a field has nothing to strike, and no button for it.
  await settle(page);
  await next(page).click();
  await expect(heading(page, 2)).toBeFocused();
  await expect(mode).toHaveCount(0);
  await page.keyboard.press('Control+Alt+o');
  expect(await page.evaluate(() => localStorage.getItem('apcy:trainer-strikeout')), 'the key does nothing there').toBe('on');
});

test('the next question is there within 100 ms when its pack is loaded, and says that it loads otherwise', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE, 'x-fxtrainer-002', LONG]);
  await option(page, 'a').click();
  await check(page).click();
  await settle(page);
  const took = await page.evaluate(() => new Promise<number>(done => {
    const started = performance.now();
    new MutationObserver((_, watch) => {
      if (document.querySelector('h1')?.textContent !== 'Question 2' || !document.querySelector('[data-option]')) return;
      watch.disconnect();
      requestAnimationFrame(() => done(performance.now() - started));
    }).observe(document.body, { childList: true, subtree: true, characterData: true });
    document.querySelector<HTMLElement>('.TrainerButton--primary')!.click();
  }));
  test.info().annotations.push({ type: 'next question', description: `${took.toFixed(1)} ms` });
  expect(took).toBeLessThan(100);

  // Its pack is asked for with the verdict, and is not there yet when Next is pressed.
  await settle(page);
  await page.evaluate(() => { window.trainerSet!.packDelay = 2500; });
  await option(page, 'a').click();
  await check(page).click();
  await settle(page);
  await next(page).click();
  await expect(heading(page, 3)).toBeFocused();
  await expect(announcer(page)).toHaveText(setText.loading);
  await expect(page.locator('[data-option]').first()).toBeVisible();
});

test('the first question is loaded on Start, and the next one with its drawing while the feedback is read', async ({ page, appUrl }) => {
  const drawings: string[] = [];
  page.on('request', request => { if (request.url().endsWith('.svg')) drawings.push(request.url()); });
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?ask=${FIGURE},${PLAN_FIGURE}`);
  await expect(page.getByRole('button', { name: /^Start 5 minutes/ })).toBeVisible();
  await expect.poll(() => new Set(drawings).size).toBe(1);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(page.locator('[data-option]').first()).toBeVisible();
  await settle(page);
  expect(new Set(drawings).size, 'nothing of the next one before the answer').toBe(1);
  await button(page, setText.dontKnow).click();
  await expect.poll(() => new Set(drawings).size).toBe(2);
  await settle(page);
  // From here nothing more can be loaded.
  await page.evaluate(() => { window.trainerSet!.packFails = true; });
  await next(page).click();
  await expect(heading(page, 2)).toBeFocused();
  await expect(field(page)).toBeVisible();
});

test('the last question stays until the end of the set is written, so that the page of the end is worked out once', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE]);
  await option(page, 'a').click();
  await check(page).click();
  await expect(next(page)).toHaveText(setText.finish);
  await settle(page);
  await page.evaluate(() => { window.trainerSet!.delay = 1000; });
  await next(page).click();
  await settle(page);
  await expect(heading(page, 1)).toBeVisible();
  await expect(page.getByRole('heading', { name: fill(skillsText.result, { right: 1, count: 1 }) })).toBeFocused();
  expect(await records(page, 'set_end')).toHaveLength(1);
});

test('a pack that does not load is explained and can be tried again', async ({ page, appUrl }) => {
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(held(appUrl, { packFails: true }));
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(page.getByText(setText.loadFailed)).toBeVisible();
  await page.evaluate(() => { window.trainerSet!.packFails = false; });
  await settle(page);
  await button(page, trainerText.tryAgain).click();
  await expect(option(page, 'a')).toBeVisible();
});

test('a question that its pack does not hold is named as missing, and the way out is there', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 360, height: 640 });
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(held(appUrl, { packLacks: CHOICE }));
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(page.getByText(setText.missing)).toBeVisible();
  await expect(button(page, trainerText.tryAgain)).toHaveCount(0);
  await expectFits(page);
  await shot('missing-360x640', 'viewport');
  await settle(page);
  await next(page).click();
  await expect(page.getByRole('button', { name: /^Start 5 minutes/ })).toBeVisible();
});

test('a passage stands beside its question on a wide window and scrolls by itself when it is long', async ({ page, appUrl }) => {
  for (const [width, height] of [[960, 540], [1440, 900], [915, 412]] as const) {
    await page.setViewportSize({ width, height });
    await open(page, appUrl, [LONG]);
    const passage = page.getByRole('region', { name: setText.passage });
    const [left, right] = [await measure(passage), await measure(page.locator('.TrainerQuestion'))];
    expect(left.x + left.width).toBeLessThanOrEqual(right.x);
    expect(Math.abs(left.y - right.y)).toBeLessThan(2);
    expect(Math.abs(left.x + right.x + right.width - width), 'the two stand in the middle').toBeLessThan(16);
    const [first, second] = [await measure(passage.locator('p').first()), await measure(passage.locator('p').nth(1))];
    expect(second.y - first.y - first.height, 'paragraphs stand apart').toBeGreaterThan(8);
    expect(await passage.evaluate(element => getComputedStyle(element.querySelector('.Blocks')!).fontFamily)).toContain('Noto Serif');
    if (height < 600) {
      await expect(passage).toHaveAttribute('tabindex', '0');
      await passage.focus();
      await page.keyboard.press('End');
      const last = passage.locator('p').last();
      await expect.poll(async () => { const box = await measure(last); return box.y + box.height; }).toBeLessThanOrEqual(height);
      await option(page, 'c').click();
      await check(page).click();
      await expect(page.locator('.TrainerVerdict')).toBeVisible();
      await expect.poll(() => shows(page, '.TrainerVerdict__word')).toBe(1);
      expect((await measure(passage)).y, 'the passage stays in view').toBeGreaterThanOrEqual(-1);
    }
  }
});

test('the button says Finish once the time is up, and the set ends there', async ({ page, appUrl }) => {
  await page.clock.install();
  await open(page, appUrl, [CHOICE, SHORT, NUMERIC, LONG]);
  for (const n of [1, 2, 3]) {
    await expect(heading(page, n)).toBeVisible();
    await page.clock.fastForward(110_000);
    await button(page, setText.dontKnow).click();
    await expect(page.locator('.TrainerVerdict')).toBeVisible();
    await expect(next(page)).toHaveText(n < 3 ? setText.next : setText.finish);
    await settle(page);
    await next(page).click();
    await settle(page);
  }
  await expect(page.getByRole('heading', { name: fill(skillsText.result, { right: 0, count: 3 }) })).toBeFocused();
  // Back does not lead into the set that is over.
  await page.goBack();
  await expect(page.getByRole('button', { name: /^Start 5 minutes/ })).toBeVisible();
  await expect(page.getByRole('button', { name: /^Continue/ })).toHaveCount(0);
});

test('a set whose end is not saved says so on its last page until a retry succeeds', async ({ page, appUrl }) => {
  await open(page, appUrl, [CHOICE]);
  await option(page, 'a').click();
  await check(page).click();
  await expect(next(page)).toHaveText(setText.finish);
  await settle(page);
  await breakStore(page, 'no-space');
  await next(page).click();
  await expect(page.getByRole('heading', { name: fill(skillsText.result, { right: 1, count: 1 }) })).toBeFocused();
  const notice = page.locator('.TrainerPage__notice');
  await expect(notice).toContainText(setText.unsavedEnd);
  await breakStore(page, null);
  await button(page, trainerText.tryAgain).click();
  await expect(notice).toBeEmpty();
  expect(await records(page, 'set_end')).toEqual([expect.objectContaining({ reason: 'done' })]);
});

test('the reason for a question is one short label beside its number', async ({ page, appUrl, shot }) => {
  test.setTimeout(60_000);
  for (const width of [320, 360, 412]) for (const why of Object.keys(reasonText) as (keyof typeof reasonText)[]) {
    await page.setViewportSize({ width, height: width === 412 ? 915 : 640 });
    await open(page, appUrl, [CHOICE], why);
    // The longest heading a set of 20 minutes comes to.
    await heading(page, 1).evaluate(title => { title.firstChild!.textContent = 'Question 20'; });
    await expect(page.locator('.TrainerPage__trailing')).toContainText(reasonText[why]);
    expect((await measure(page.locator('.TrainerPage__header'))).height, `${why} at ${width}`).toBeLessThan(70);
    if (width !== 320 && why === 'retry') await shot(`reason-${width}`, 'viewport');
    await expectFits(page);
  }
});

test('works at 200% zoom, with forced colours and without motion', async ({ page, appUrl, shot }) => {
  await page.emulateMedia({ forcedColors: 'active', reducedMotion: 'reduce' });
  for (const [width, height] of [[360, 800], [1440, 900]] as const) {
    await page.setViewportSize({ width, height });
    await open(page, appUrl, [LONG]);
    await option(page, 'b').click();
    await check(page).click();
    await expect(page.locator('.TrainerVerdict')).toBeVisible();
    expect(await shows(page, '.TrainerVerdict__word'), 'it jumps').toBe(1);
    await expectFits(page);
    await shot(`forced-colours-${width}x${height}`, 'viewport');
  }
  await page.emulateMedia({ forcedColors: 'none', reducedMotion: 'reduce' });
  for (const [width, height] of [[480, 270], [720, 450], [320, 458]] as const) {
    await page.setViewportSize({ width, height });
    await open(page, appUrl, [LONG]);
    await option(page, 'b').click();
    await check(page).click();
    await expect(page.locator('.TrainerVerdict')).toBeVisible();
    await next(page).scrollIntoViewIfNeeded();
    await expect(next(page)).toBeInViewport({ ratio: 1 });
    await expectFits(page);
    await shot(`zoom-200-${width}x${height}`, 'viewport');
  }
});

test('text at twice its size, as a phone’s settings can make it, fits both ways', async ({ page, appUrl, shot }) => {
  for (const [width, height] of [[412, 915], [915, 412]] as const) {
    await page.setViewportSize({ width, height });
    await open(page, appUrl, [SHORT, LONG]);
    await page.evaluate(() => { document.documentElement.style.fontSize = '200%'; });
    await expectFits(page);
    await shot(`text-200-typed-${width}x${height}`, 'viewport');
    await field(page).fill('password spraying');
    await check(page).click();
    await settle(page);
    await next(page).click();
    await expect(heading(page, 2)).toBeFocused();
    await expectFits(page);
    // Neither button reaches past the text above it.
    const ends = await page.evaluate(() => ['.TrainerSet__buttons .TrainerButton--primary', '.TrainerPage__header'].map(at => document.querySelector(at)!.getBoundingClientRect().right));
    expect(ends[0]).toBeLessThanOrEqual(ends[1] + 0.5);
    await shot(`text-200-choice-${width}x${height}`, 'viewport');
  }
});

test('the number box says what to give for a decimal that does not end, as its key takes it', async ({ page, appUrl, shot }) => {
  for (const [name, item, words] of [['plain', NUMERIC, setText.formatPlain], ['places', 'x-fxtrainer-021', setText.formatPlaces], ['sat', SAT, setText.formatSat]] as const) {
    await page.setViewportSize({ width: 412, height: 915 });
    await open(page, appUrl, [item]);
    await expect(field(page)).toHaveAccessibleDescription(words);
    for (const [width, height, large] of [[360, 800, false], [360, 800, true], [412, 915, false], [412, 915, true], [1440, 900, false]] as const) {
      await page.setViewportSize({ width, height });
      await page.evaluate(on => { document.documentElement.style.fontSize = on ? '200%' : ''; }, large);
      await page.getByText(words).evaluate(element => element.scrollIntoView({ block: 'center' }));
      await expectFits(page);
      await shot(`number-${name}-${width}x${height}${large ? '-large' : ''}`, 'viewport');
    }
  }
});

test('the built page asks a question, keeps the answer over a reload and stays within the policy', async ({ page, appUrl }) => {
  const violations = await recordCspViolations(page);
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await page.getByRole('button', { name: /^Start 5 minutes/ }).click();
  await expect(heading(page, 1)).toBeFocused();
  await expect(button(page, setText.dontKnow)).toBeEnabled();
  await expect(page.locator('.TrainerQuestion .Blocks').first()).toBeVisible();
  await settle(page);
  await button(page, setText.dontKnow).click();
  await expect(announcer(page)).toHaveText(setText.notKnown);
  await page.reload();
  await page.getByRole('button', { name: 'Continue, 1 done' }).click();
  await expect(heading(page, 2)).toBeFocused();
  expect(await records(page, 'answer')).toHaveLength(1);
  expect(await violations()).toEqual([]);
});
