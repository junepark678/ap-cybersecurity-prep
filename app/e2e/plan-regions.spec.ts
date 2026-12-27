import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures';
import { pressCode } from './harness';
import {
  beginPlan, confirmEnd, endSection, openReview, planEntry, promptPane, routePlans, savedPlans, startSection, type PlanEntry,
} from './support/plan-flow';
import type { PlanSnapshot } from '../src/engine/plan-snapshot';
import { calculatorText as words } from '../src/text/calculator';
import { wt } from '../src/text/calculator-workspace';
import { text } from '../src/text/catalogue';
import { referenceText } from '../src/text/reference';

/**
 * #481 in the browser: F6 and Shift+F6 in a plan sitting, through the shell's one key dispatcher and the frame's region
 * contract (shell/regions.ts), the same as a legacy sitting's (keys.spec.ts). Two synthetic plan fixtures:
 * fx-sat-routing, whose Reading and Writing modules draw each prompt beside its passage with no tool, and whose Math
 * modules allow the reference sheet and a switchable calculator (`onEnter: clear`); and fx-math, whose second section
 * is one typed response. Every test starts from an empty profile and types what it reads back, so each run is the
 * same. The region screenshots (`both-*`, `calculator-only-*`, `reference-only-*`) show the focus ring each region
 * takes on arrival.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1280, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

const ROUTING = 'fx-sat-routing';
const ROUTING_TITLE = 'Synthetic Adaptive Routing';
const MATH = 'fx-math';
const MATH_TITLE = 'Synthetic Math Notation';
const entries = new Map<string, PlanEntry>();
test.beforeAll(async () => {
  for (const form of [ROUTING, MATH]) entries.set(form, await planEntry(form));
});

const button = (scope: Page | Locator, name: string) => scope.getByRole('button', { name, exact: true });
const heading = (page: Page, name: string) => page.getByRole('heading', { name, exact: true });
/**
 * A section's intro heading. The loading page before it is headed with the section's name too, so a wait on the name
 * alone can be met by the page the intro then replaces.
 */
const introHeading = (page: Page, name: string) => page.locator('.SectionIntro__title').filter({ hasText: new RegExp(`^${name}$`) });
const calculatorOf = (page: Page) => page.getByRole('dialog', { name: words.calculator });
const sheetOf = (page: Page) => page.getByRole('dialog', { name: referenceText.title });
const expression = (page: Page, number: number) => calculatorOf(page).getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
/** The number at the end of the calculator's row `number`. */
const value = (page: Page, number: number) => calculatorOf(page).locator('.WkRow').nth(number - 1).locator('.WkResult');
/** The text of the calculator's first row, as the attempt has it saved. */
const firstRow = async (page: Page) => ((await savedPlans(page))[0] as { snapshot: PlanSnapshot }).snapshot.state.tools.calculator?.expressions?.[0]?.text;
const answerBox = (page: Page) => promptPane(page).getByRole('textbox');
const band = (page: Page) => page.locator('.ExamFrame__content');

async function open(page: Page, appUrl: string, form: string) {
  await routePlans(page, [entries.get(form)!]);
  await page.goto(appUrl);
}

/** A timed sitting of fx-sat-routing (standard timing, ending a section early allowed) on the page's installed clock. */
async function beginTimed(page: Page) {
  await page.getByRole('button', { name: `Choose ${ROUTING_TITLE}` }).press('Enter');
  await page.getByRole('radio', { name: 'Standard', exact: true }).check();
  await page.getByRole('switch', { name: 'Allow ending a section early' }).check();
  await button(page, 'Begin').press('Enter');
}

/** From Section 2's start, past the break, into Math module 1's first prompt. */
async function intoMath(page: Page) {
  await expect(introHeading(page, 'Section 2')).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  await endSection(page);
  await expect(heading(page, 'Section 2 is over. Take a short break.')).toBeFocused();
  await button(page, 'Skip Break').press('Enter');
  await expect(introHeading(page, 'Section 3')).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toHaveAccessibleName('Question 1');
}

/** Through both Reading and Writing modules and the break, into Math module 1. */
async function throughToMath(page: Page) {
  await expect(introHeading(page, 'Section 1')).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  await endSection(page);
  await intoMath(page);
}

async function openCalculator(page: Page) {
  await button(page, text.toolCalculator).click();
  await expect(expression(page, 1)).toBeFocused();
}

async function openSheet(page: Page) {
  await button(page, text.toolReference).click();
  await expect(sheetOf(page).getByRole('region', { name: referenceText.contents })).toBeFocused();
}

/** The regions on screen, in document order: the order F6 visits them. */
const regionsShown = (page: Page) => page.locator('[data-region]').evaluateAll(list => list.map(element => element.getAttribute('data-region')));
/** The region focus is in, or null outside every region. */
const regionOf = (page: Page) => page.evaluate(() => document.activeElement?.closest('[data-region]')?.getAttribute('data-region') ?? null);

const f6 = (page: Page, back = false) => pressCode(page, 'F6', back ? ['Shift'] : []);

/** Where arriving in each region puts focus (regions.ts): its first control, or the content band itself (DEC-10). */
const arrival = (page: Page, name: string): Locator => ({
  header: button(page, text.directions),
  content: band(page),
  reference: button(sheetOf(page), referenceText.close),
  calculator: button(calculatorOf(page), words.movePanel),
  // The question pill, or on the review page, which has none, Back.
  footer: page.locator('.ExamFrame__foot button').first(),
} as Record<string, Locator>)[name];

/**
 * What a sighted keyboard user sees of the focused element: whether it draws its ring, whether nothing lies over its
 * centre, and the share of the points just inside its edges (where a scroll region draws its ring, DEC-10) that are
 * not under anything else.
 */
const sight = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement;
  const box = element.getBoundingClientRect();
  const mine = (x: number, y: number) => { const hit = document.elementFromPoint(x, y); return !!hit && element.contains(hit); };
  const points: [number, number][] = [];
  for (let x = box.left + 1.5; x <= box.right - 1.5; x += 4) points.push([x, box.top + 1.5], [x, box.bottom - 1.5]);
  for (let y = box.top + 1.5; y <= box.bottom - 1.5; y += 4) points.push([box.left + 1.5, y], [box.right - 1.5, y]);
  return {
    ring: element.matches(':focus-visible'),
    centre: mine(box.left + box.width / 2, box.top + box.height / 2),
    edges: points.filter(([x, y]) => mine(x, y)).length / points.length,
  };
});

/**
 * The focused element is seen: in the window, ringed and, a control, wholly uncovered at its centre; a scroll region
 * that a floating panel lies partly over (the content band) shows part of its ring.
 */
async function expectSeen(page: Page, region: string) {
  const focused = page.locator(':focus');
  const seen = await sight(page);
  expect(seen.ring, `${region}: the focus ring is drawn`).toBe(true);
  if (region === 'content') {
    await expect(focused).toBeInViewport();
    expect(seen.edges, `${region}: part of the ring is uncovered`).toBeGreaterThan(0.1);
  } else {
    await expect(focused).toBeInViewport({ ratio: 1 });
    expect(seen.centre, `${region}: nothing lies over the control`).toBe(true);
  }
}

/** The content band's right edge, where its ring is drawn (DEC-10), is in the window and under nothing. */
async function expectBandEdgeShows(page: Page) {
  const edge = await band(page).evaluate(element => {
    const rect = element.getBoundingClientRect();
    const hit = document.elementFromPoint(rect.right - 1.5, Math.max(rect.top, 0) + 40);
    return !!hit && element.contains(hit);
  });
  expect(edge, 'the band\'s right edge shows').toBe(true);
}

/** Presses F6 (or Shift+F6) once per region named, checking where each arrives; `name` screenshots each arrival. */
async function walk(page: Page, regions: readonly string[], options: { back?: boolean; shoot?: (region: string) => Promise<unknown> } = {}) {
  for (const region of regions) {
    await f6(page, options.back);
    expect(await regionOf(page), `${options.back ? 'Shift+F6' : 'F6'} → ${region}`).toBe(region);
    await expect(arrival(page, region)).toBeFocused();
    await expectSeen(page, region);
    await options.shoot?.(region);
  }
}

test('F6 and Shift+F6 visit the header, the prompt, each open panel and the footer in order and wrap, and follow panels as they open and close', async ({ page, appUrl, shot }) => {
  test.slow();
  await open(page, appUrl, ROUTING);
  await beginPlan(page, ROUTING_TITLE);
  await expect(introHeading(page, 'Section 1')).toBeFocused();
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  // Reading and Writing: no tool, and the prompt beside its passage, where the band takes no focus of its own (DEC-40):
  // the content region's first control, the passage pane, takes it.
  expect(await regionsShown(page)).toEqual(['header', 'content', 'footer']);
  const passage = page.locator('.SplitPanes__scroll--left');
  await button(page, text.directions).focus();
  await f6(page);
  await expect(passage).toBeFocused();
  expect((await sight(page)).edges).toBe(1);
  await walk(page, ['footer', 'header']);
  await walk(page, ['footer'], { back: true });
  await f6(page, true);
  await expect(passage).toBeFocused();
  await walk(page, ['header'], { back: true });
  // The review page is in the band, which takes focus again.
  await openReview(page);
  await walk(page, ['footer', 'header', 'content']);
  await confirmEnd(page);
  await intoMath(page);
  await page.evaluate(() => { (window as Window & { notReloaded?: boolean }).notReloaded = true; });

  // Math with neither panel open: the three bands.
  expect(await regionsShown(page)).toEqual(['header', 'content', 'footer']);
  await button(page, text.directions).focus();
  await walk(page, ['content', 'footer', 'header']);
  await walk(page, ['footer', 'content', 'header'], { back: true });

  // The calculator alone: a region between the band and the footer, arrived at on the handle that moves it.
  await openCalculator(page);
  expect(await regionsShown(page)).toEqual(['header', 'content', 'calculator', 'footer']);
  await walk(page, ['footer', 'header', 'content', 'calculator'], { shoot: region => shot(`calculator-only-${region}`, 'viewport') });
  await walk(page, ['content', 'header', 'footer', 'calculator'], { back: true });
  await page.keyboard.press('Escape');
  await expect(calculatorOf(page)).toHaveCount(0);
  await expect(button(page, text.toolCalculator)).toBeFocused();

  // The sheet alone: a region after the band, arrived at on its Close.
  await openSheet(page);
  expect(await regionsShown(page)).toEqual(['header', 'content', 'reference', 'footer']);
  await walk(page, ['footer', 'header', 'content', 'reference'], { shoot: region => shot(`reference-only-${region}`, 'viewport') });
  await walk(page, ['content', 'header', 'footer', 'reference'], { back: true });

  // Both: the sheet, then the calculator, as the frame lays them out.
  await openCalculator(page);
  expect(await regionsShown(page)).toEqual(['header', 'content', 'reference', 'calculator', 'footer']);
  await walk(page, ['footer', 'header', 'content', 'reference', 'calculator'], { shoot: region => shot(`both-${region}`, 'viewport') });
  await walk(page, ['reference', 'content', 'header', 'footer', 'calculator'], { back: true });

  // Closing a panel takes it out of the cycle at once, with no reload: Close from the sheet's own arrival.
  await walk(page, ['footer', 'header', 'content', 'reference']);
  await page.keyboard.press('Enter');
  await expect(sheetOf(page)).toHaveCount(0);
  await expect(button(page, text.toolReference)).toBeFocused();
  await walk(page, ['content', 'calculator', 'footer', 'header']);
  await walk(page, ['footer', 'calculator', 'content', 'header'], { back: true });
  await button(calculatorOf(page), words.closeCalculator).click();
  await walk(page, ['content', 'footer', 'header']);
  // And opening one puts it back in.
  await openSheet(page);
  await walk(page, ['footer', 'header', 'content', 'reference']);
  expect(await page.evaluate(() => (window as Window & { notReloaded?: boolean }).notReloaded)).toBe(true);
});

test('behind a modal dialog F6, Shift+F6 and their fallback do nothing: the dialog keeps focus and its Tab trap, also as time runs out', async ({ page, appUrl }) => {
  test.slow();
  await page.clock.install();
  await open(page, appUrl, ROUTING);
  await beginTimed(page);
  await throughToMath(page);
  await openSheet(page);
  await openCalculator(page);

  /** The region keys and the Tab trap with `dialog` open over the frame and both panels. */
  async function inert(dialog: Locator) {
    await expect(dialog).toBeVisible();
    await expect(page.locator('.ExamFrame__toolLayer')).toHaveAttribute('aria-hidden', 'true');
    const control = dialog.getByRole('checkbox');
    await control.focus();
    for (const back of [false, true, false, true]) {
      await f6(page, back);
      await expect(control).toBeFocused();
    }
    await pressCode(page, 'Comma', ['Control']);
    await pressCode(page, 'BracketRight');
    await pressCode(page, 'Comma', ['Control']);
    await pressCode(page, 'BracketLeft');
    await expect(control).toBeFocused();
    await expect(control).not.toBeChecked();
    for (const key of ['Tab', 'Tab', 'Tab', 'Tab', 'Shift+Tab', 'Shift+Tab', 'Shift+Tab']) {
      await page.keyboard.press(key);
      await expect(dialog.locator(':focus'), `${key} stays in the dialog`).toHaveCount(1);
      await f6(page);
      await expect(dialog.locator(':focus'), `F6 after ${key} stays in the dialog`).toHaveCount(1);
    }
    await expect(dialog).toBeVisible();
  }

  // The unscheduled break's confirmation.
  await button(page, text.more).click();
  await page.getByRole('menuitem', { name: text.moreUnscheduledBreak }).click();
  const pause = page.getByRole('dialog', { name: text.ubkTitle });
  await inert(pause);
  await button(pause, text.cancel).click();
  await expect(pause).toHaveCount(0);
  await expect(button(page, text.more)).toBeFocused();
  // Closed, the keys act again, from where focus went back to.
  await walk(page, ['content', 'reference']);

  // Leaving's confirmation.
  await button(page, text.more).click();
  await page.getByRole('menuitem', { name: text.planMoreLeave }).click();
  const leave = page.getByRole('dialog', { name: text.exitTitle });
  await inert(leave);
  await page.keyboard.press('Escape');
  await expect(leave).toHaveCount(0);

  // The confirmation that finishes the section early, from the review page.
  await openReview(page);
  await button(page, text.next).press('Enter');
  const finish = page.getByRole('dialog').filter({ has: page.getByRole('button', { name: text.endSection }) });
  await inert(finish);
  // Time runs out with it still open: the section ends, and the next section's intro has no region and takes no key.
  await page.clock.fastForward(36 * 60_000);
  await expect(introHeading(page, 'Section 4')).toBeFocused();
  await expect(page.locator('[data-region]')).toHaveCount(0);
  for (const back of [false, true]) {
    await f6(page, back);
    await expect(introHeading(page, 'Section 4')).toBeFocused();
  }
});

/**
 * Records on `field` itself, in the capture phase at the target, each key that reaches it: its `code`, marked `!` if a
 * listener before it took its default. A key the dispatcher consumed on the window never reaches it.
 */
async function listen(field: Locator) {
  await field.evaluate(element => {
    const heard: string[] = [];
    Object.assign(element, { apcyHeard: heard });
    element.addEventListener('keydown', event => {
      const { code, defaultPrevented } = event as KeyboardEvent;
      if (!/^(?:Shift|Control|Alt|Meta)(?:Left|Right)$/.test(code)) heard.push(`${code}${defaultPrevented ? '!' : ''}`);
    }, true);
  });
}
const heard = (field: Locator) => field.evaluate(element => (element as HTMLElement & { apcyHeard: string[] }).apcyHeard.splice(0));

/** Keys a typing field takes for itself: characters (the fallback keys among them), editing, caret and selection keys. */
const FIELD_KEYS = [
  'KeyA', 'Digit1', 'BracketRight', 'BracketLeft', 'Comma', 'Slash', 'Space', 'Backspace', 'Delete',
  'ArrowLeft', 'ArrowRight', 'Home', 'End', 'Shift+ArrowLeft', 'Shift+Home', 'Control+KeyA', 'Control+KeyZ', 'Control+Shift+KeyZ',
] as const;

/** Presses every key of `FIELD_KEYS` in `field`: each reaches it untouched, and F6 does not. */
async function expectFieldKeepsKeys(page: Page, field: Locator) {
  await field.focus();
  await heard(field);
  for (const key of FIELD_KEYS) await page.keyboard.press(key);
  expect(await heard(field)).toEqual(FIELD_KEYS.map(key => key.split('+').pop()));
  await expect(field).toBeFocused();
}

test('from the answer box and the calculator\'s expression F6 moves on without typing or losing anything, and no other key is taken', async ({ page, appUrl }) => {
  test.slow();
  await open(page, appUrl, ROUTING);
  await beginPlan(page, ROUTING_TITLE);
  await throughToMath(page);
  const answer = answerBox(page);
  await listen(answer);

  // The answer box: typed as the student types it, F6 leaves it as it was, and nothing reaches it but the keys typed.
  await answer.focus();
  await page.keyboard.type('12/5');
  await expect(answer).toHaveValue('12/5');
  expect(await heard(answer)).toEqual(['Digit1', 'Digit2', 'Slash', 'Digit5']);
  await walk(page, ['footer']);
  await expect(answer).toHaveValue('12/5');
  await walk(page, ['content'], { back: true });
  expect(await heard(answer), 'F6 never reached the box').toEqual([]);
  await expect(answer).toHaveValue('12/5');
  await expectFieldKeepsKeys(page, answer);
  // Native editing went on as usual: whatever the keys did, the box shows what the student typed last, and it is saved.
  await answer.fill('');
  await page.keyboard.type('7/2');
  await page.keyboard.press('Home');
  await page.keyboard.press('BracketLeft');
  await page.keyboard.press('End');
  await page.keyboard.press('BracketRight');
  await expect(answer).toHaveValue('[7/2]');
  await page.keyboard.press('Backspace');
  await page.keyboard.press('Home');
  await page.keyboard.press('Delete');
  await expect(answer).toHaveValue('7/2');
  // The fallback, Control + comma then ] or [, moves on as F6 does, and types neither key.
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, 'BracketRight');
  expect(await regionOf(page)).toBe('footer');
  await answer.focus();
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, 'BracketLeft');
  expect(await regionOf(page)).toBe('header');
  await expect(answer).toHaveValue('7/2');
  const item = 'fx-sat-routing-m1-q01';
  await expect.poll(async () => ((await savedPlans(page))[0] as { snapshot: PlanSnapshot }).snapshot.state.items[item]?.response).toBe('7/2');

  // The calculator's row: half typed, left by F6 and come back to, it is as it was.
  await openCalculator(page);
  const field = expression(page, 1);
  await listen(field);
  await page.keyboard.type('2+3*');
  await walk(page, ['footer', 'header', 'content']);
  await expect.poll(() => firstRow(page)).toBe('2+3*');
  await walk(page, ['calculator']);
  expect(await firstRow(page)).toBe('2+3*');
  await walk(page, ['content'], { back: true });
  expect(await heard(field)).toEqual(['Digit2', 'Equal', 'Digit3', 'Digit8']);
  await expectFieldKeepsKeys(page, field);
  await page.keyboard.press('Control+KeyA');
  await page.keyboard.type('2+3*4');
  await expect(value(page, 1)).toHaveAttribute('data-value', '14');
  await f6(page);
  expect(await regionOf(page)).toBe('footer');
  await expect.poll(() => firstRow(page)).toBe('2+3*4');
  await expect(value(page, 1)).toHaveAttribute('data-value', '14');
  // Escape in the row is still the calculator's own: it closes the panel.
  await field.focus();
  await page.keyboard.press('Escape');
  await expect(calculatorOf(page)).toHaveCount(0);
  await expect(button(page, text.toolCalculator)).toBeFocused();
});

test('from a typed response F6 moves on without typing or losing a line, and Enter, Tab and every other key stay the field\'s', async ({ page, appUrl }) => {
  await open(page, appUrl, MATH);
  await beginPlan(page, MATH_TITLE);
  await startSection(page);
  await endSection(page);
  await button(page, 'Skip Break').press('Enter');
  await startSection(page);
  const response = answerBox(page);
  await expect(response).toBeVisible();
  await listen(response);
  await response.focus();
  await page.keyboard.type('First line [a]');
  await page.keyboard.press('Enter');
  await page.keyboard.type('second, {b}');
  await expect(response).toHaveValue('First line [a]\nsecond, {b}');
  await heard(response);
  await walk(page, ['footer', 'header']);
  await walk(page, ['footer', 'content'], { back: true });
  expect(await heard(response)).toEqual([]);
  await expect(response).toHaveValue('First line [a]\nsecond, {b}');
  await expectFieldKeepsKeys(page, response);
  await response.fill('First line [a]\nsecond, {b}');
  // Tab is the browser's: it moves to the next control, and is not taken for a region.
  await response.focus();
  await page.keyboard.press('Tab');
  await expect(response).not.toBeFocused();
  await expect(response).toHaveValue('First line [a]\nsecond, {b}');
  // The fallback from the field types neither key.
  await response.focus();
  await pressCode(page, 'Comma', ['Control']);
  await pressCode(page, 'BracketRight');
  expect(await regionOf(page)).toBe('footer');
  await expect(response).toHaveValue('First line [a]\nsecond, {b}');
  await expect.poll(async () => {
    const { snapshot } = (await savedPlans(page))[0] as { snapshot: PlanSnapshot };
    const value = snapshot.state.items['fx-math-m2-q01']?.response as { paragraphs: { runs: { text: string }[] }[] } | undefined;
    return value?.paragraphs.map(paragraph => paragraph.runs.map(run => run.text).join(''));
  }).toEqual(['First line [a]', 'second, {b}']);
});

/** The focused element keeps focus through F6 and Shift+F6, and neither F6 nor Control + comma is taken by anything. */
async function expectNoRegionKeys(page: Page) {
  const before = await page.evaluate(() => { const element = document.activeElement; return element && element !== document.body ? element.outerHTML.slice(0, 120) : null; });
  expect(before, 'something has focus').not.toBeNull();
  for (const back of [false, true, false]) await f6(page, back);
  expect(await page.evaluate(() => document.activeElement?.outerHTML.slice(0, 120) ?? null)).toBe(before);
  expect(await page.evaluate(() => ['F6', 'Comma'].map(code => {
    const init = { code, key: code === 'Comma' ? ',' : code, ctrlKey: code === 'Comma', bubbles: true, cancelable: true };
    const passed = document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', init));
    document.activeElement!.dispatchEvent(new KeyboardEvent('keyup', init));
    return passed;
  })), 'no dispatcher took F6 or the prefix').toEqual([true, true]);
}

test('the keys act only while a section runs in the frame: not on an intro, a break, the unscheduled break, the results or the plan lab', async ({ page, appUrl }) => {
  test.slow();
  await open(page, appUrl, MATH);
  await beginPlan(page, MATH_TITLE);
  await expect(introHeading(page, 'Section 1')).toBeFocused();
  await expectNoRegionKeys(page);
  await startSection(page);
  await expect(promptPane(page)).toBeVisible();
  // In the frame they act, and the dispatcher takes F6.
  await button(page, text.directions).focus();
  await walk(page, ['content', 'footer']);
  expect(await page.evaluate(() => document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', { code: 'F6', key: 'F6', bubbles: true, cancelable: true })))).toBe(false);
  await endSection(page);
  // The scheduled break.
  await expect(button(page, 'Skip Break')).toBeVisible();
  await button(page, 'Skip Break').focus();
  await expectNoRegionKeys(page);
  await button(page, 'Skip Break').press('Enter');
  await startSection(page);
  // The unscheduled break.
  await button(page, text.more).click();
  await page.getByRole('menuitem', { name: text.moreUnscheduledBreak }).click();
  const pause = page.getByRole('dialog', { name: text.ubkTitleUntimed });
  await pause.getByRole('checkbox').check();
  await button(pause, text.ubkConfirm).click();
  await expect(heading(page, text.breakHeading)).toBeVisible();
  await button(page, text.breakResume).focus();
  await expect(page.locator('[data-region]')).toHaveCount(0);
  await expectNoRegionKeys(page);
  await button(page, text.breakResume).press('Enter');
  await expect(promptPane(page)).toBeVisible();
  await button(page, text.directions).focus();
  await walk(page, ['content']);
  // The results.
  await endSection(page);
  await expect(heading(page, text.planFinished)).toBeFocused();
  await expectNoRegionKeys(page);

  // The plan lab draws the same frame with no binding: F6 leaves focus where it is.
  await page.goto(new URL('gallery-plan.html?form=fx-paper4', appUrl).href);
  await button(page, text.directions).focus();
  await expect(page.locator('[data-region]')).not.toHaveCount(0);
  await expectNoRegionKeys(page);
  await expect(button(page, text.directions)).toBeFocused();
});

/** Storage refuses the attempt's record (quota full), as plan-transitions.spec.ts and reference-sheet.spec.ts simulate it. */
async function fillQuota(page: Page, full: boolean) {
  await page.evaluate(on => {
    const quota = window as Window & { quotaFull?: boolean; quotaHooked?: boolean };
    quota.quotaFull = on;
    if (quota.quotaHooked) return;
    quota.quotaHooked = true;
    const setItem = Storage.prototype.setItem;
    Storage.prototype.setItem = function (key, value) {
      if (quota.quotaFull && key.startsWith('apcy:v2:attempt:')) throw new DOMException('full', 'QuotaExceededError');
      setItem.call(this, key, value);
    };
  }, full);
}

test('once time is up while a failed save waits for Retry, F6, Shift+F6 and their fallback do nothing', async ({ page, appUrl }) => {
  test.slow();
  await page.clock.install();
  await open(page, appUrl, ROUTING);
  await beginTimed(page);
  await throughToMath(page);
  await openSheet(page);
  await openCalculator(page);
  // While the part runs, the keys act.
  await button(page, text.directions).focus();
  await walk(page, ['content', 'reference']);
  await fillQuota(page, true);
  await page.clock.fastForward(35 * 60_000);
  await expect(page.getByRole('alert')).toContainText('Could not save this attempt');
  const retry = button(page, 'Retry');
  await expect(retry).toBeVisible();
  // Five seconds after 0:00, the frame still drawn behind the alert: the region keys are gone with the part.
  await page.clock.fastForward(5_000);
  await expect(page.locator('[data-region]')).not.toHaveCount(0);
  await retry.focus();
  await expectNoRegionKeys(page);
  for (const key of ['BracketRight', 'BracketLeft']) {
    await pressCode(page, 'Comma', ['Control']);
    await pressCode(page, key);
    await expect(retry, `Control + comma, then ${key}`).toBeFocused();
  }
  await f6(page, true);
  await expect(retry).toBeFocused();
  // Retry moves on, to an intro that takes no region key either.
  await fillQuota(page, false);
  await retry.press('Enter');
  await expect(introHeading(page, 'Section 4')).toBeFocused();
  await expectNoRegionKeys(page);
});

/** Moves the calculator panel by its handle, or resizes it by its grip, with Shift and an arrow `times` over. */
async function nudge(page: Page, handle: 'move' | 'resize', arrow: 'ArrowLeft' | 'ArrowRight' | 'ArrowUp' | 'ArrowDown', times: number) {
  await button(calculatorOf(page), handle === 'move' ? words.movePanel : words.resizePanel).focus();
  for (let step = 0; step < times; step += 1) await page.keyboard.press(`Shift+${arrow}`);
}

type Box = { x: number; y: number; width: number; height: number };
const box = async (locator: Locator): Promise<Box> => (await locator.boundingBox())!;

test('a floating calculator never hides the control F6 lands on: the band shows part of its ring, a buried control is passed over, and the annotation sheet never covers the panel', async ({ page, appUrl, shot }) => {
  test.slow();
  await open(page, appUrl, ROUTING);
  await beginPlan(page, ROUTING_TITLE);
  await throughToMath(page);

  // Floated over the middle of the question: the band is the content region's arrival, part of its ring in view.
  await openCalculator(page);
  await nudge(page, 'move', 'ArrowLeft', 6);
  await expect(calculatorOf(page)).toHaveAttribute('data-placement', 'floating');
  const [floating, content] = [await box(calculatorOf(page)), await box(band(page))];
  expect(floating.x).toBeGreaterThan(content.x + 100);
  expect(floating.x + floating.width).toBeLessThan(content.x + content.width - 100);
  await button(page, text.directions).focus();
  await walk(page, ['content', 'calculator', 'footer', 'header']);
  await walk(page, ['footer', 'calculator', 'content'], { back: true });
  await shot('floating-over-content', 'viewport');

  // Made as large as the band, it buries the band whole: F6 passes over it, both ways, as over a covered region.
  await nudge(page, 'move', 'ArrowLeft', 16);
  await nudge(page, 'resize', 'ArrowRight', 16);
  const [buried, under] = [await box(calculatorOf(page)), await box(band(page))];
  expect(buried.x).toBeLessThanOrEqual(under.x + 0.5);
  expect(buried.width).toBeGreaterThanOrEqual(under.width - 0.5);
  expect(await regionsShown(page)).toEqual(['header', 'content', 'calculator', 'footer']);
  await walk(page, ['footer', 'header', 'calculator', 'footer']);
  await walk(page, ['calculator', 'header', 'footer'], { back: true });
  // From inside the buried band, reached by Tab or a click, the keys go on to the regions either side of it.
  await answerBox(page).focus();
  await walk(page, ['calculator']);
  await answerBox(page).focus();
  await walk(page, ['header'], { back: true });
  // One step smaller, a strip of the band shows again, and the band is back in the cycle.
  await nudge(page, 'resize', 'ArrowLeft', 1);
  await button(page, text.directions).focus();
  await walk(page, ['content', 'calculator']);

  // Floated low and short, then Annotate: the panel ends at the top of the annotation sheet, wholly above it.
  await button(calculatorOf(page), words.dockPanel).click();
  await nudge(page, 'move', 'ArrowLeft', 4);
  await nudge(page, 'resize', 'ArrowUp', 8);
  await nudge(page, 'move', 'ArrowDown', 12);
  await promptPane(page).locator('.QuestionPane__stem').evaluate(stem => {
    const walker = document.createTreeWalker(stem, NodeFilter.SHOW_TEXT, { acceptNode: node => (node.textContent!.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP) });
    const node = walker.nextNode() as Text;
    document.getSelection()!.setBaseAndExtent(node, 0, node, Math.min(8, node.data.length));
  });
  await button(page, text.annotate).click();
  const annotation = page.locator('[data-region="sheet"]');
  await expect(annotation).toBeVisible();
  const [low, cover] = [await box(calculatorOf(page)), await box(annotation)];
  expect(low.y + low.height).toBeLessThanOrEqual(cover.y + 0.5);
  expect(await regionsShown(page)).toEqual(['header', 'content', 'calculator', 'footer', 'sheet']);
  await button(page, text.directions).focus();
  await walk(page, ['content', 'calculator']);
  await f6(page);
  expect(await regionOf(page)).toBe('sheet');
  await shot('floating-above-annotation-sheet', 'viewport');
  await walk(page, ['calculator', 'content', 'header'], { back: true });
});

for (const [name, viewport, scale] of [
  ['960', { width: 960, height: 540 }, 1],
  ['1024', { width: 1024, height: 640 }, 1],
  ['narrow-320', { width: 320, height: 420 }, 1],
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport.
  ['zoom-200', { width: 640, height: 384 }, 2],
] as const) {
  test.describe(`a ${name} window`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('with both panels open, where the calculator floats over the band, every F6 and Shift+F6 arrival is in the window and seen', async ({ page, appUrl, shot }) => {
      test.slow();
      await open(page, appUrl, ROUTING);
      await beginPlan(page, ROUTING_TITLE);
      await throughToMath(page);
      await openSheet(page);
      await openCalculator(page);
      await expect(calculatorOf(page)).toHaveAttribute('data-placement', 'floating');
      await button(page, text.directions).focus();
      await walk(page, ['content'], { shoot: () => shot(`crowded-${name}-content`, 'viewport') });
      await walk(page, ['reference', 'calculator', 'footer', 'header']);
      await walk(page, ['footer', 'calculator', 'reference', 'content', 'header'], { back: true });
    });
  });
}

for (const [name, viewport, scale, width] of [
  // ADR 0002: 200% webview zoom in a 1280 × 768 window, modelled by halving its CSS viewport; the panel made 656 px wide.
  ['zoom-200', { width: 640, height: 384 }, 2, 656],
  // The default 400 px panel in a 320 px window.
  ['narrow-320', { width: 320, height: 420 }, 1, 400],
] as const) {
  test.describe(`a ${name} window with the calculator moved to the band's left`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('F6 and Shift+F6 land on the band where the window shows only the part under the panel, and bring in the part it leaves, ring and all', async ({ page, appUrl, shot }) => {
      test.slow();
      await open(page, appUrl, ROUTING);
      await beginPlan(page, ROUTING_TITLE);
      await throughToMath(page);
      await openCalculator(page);
      await nudge(page, 'move', 'ArrowLeft', 16);
      if (width > 400) await nudge(page, 'resize', 'ArrowRight', (width - 400) / 64);
      const [panel, under] = [await box(calculatorOf(page)), await box(band(page))];
      expect(Math.round(panel.width)).toBe(width);
      expect(panel.x).toBeLessThanOrEqual(under.x + 0.5);
      expect(panel.x + panel.width).toBeLessThan(under.x + under.width - 100);
      expect(await regionsShown(page)).toEqual(['header', 'content', 'calculator', 'footer']);
      for (const back of [false, true]) {
        // From the regions either side of the band, Directions and Move calculator, both at the frame's left: all the
        // window shows of the band lies under the panel.
        await (back ? button(calculatorOf(page), words.movePanel) : button(page, text.directions)).focus();
        const frame = page.locator('.ExamFrame');
        const shown = await frame.evaluate(element => element.clientWidth);
        const [over, beneath] = [await box(calculatorOf(page)), await box(band(page))];
        expect(Math.max(over.x, beneath.x), 'the panel starts where the band does').toBeLessThanOrEqual(Math.max(0, beneath.x) + 0.5);
        expect(over.x + over.width, 'the window shows only the band under the panel').toBeGreaterThanOrEqual(shown);
        await walk(page, ['content'], { back, shoot: () => shot(`left-${name}-content${back ? '-back' : ''}`, 'viewport') });
        // The band's own right edge is in the window, its ring drawn along it.
        await expectBandEdgeShows(page);
        // The window made taller and back, the width kept: the frame brings focus into view again as it changes size,
        // and still shows the part of the band the panel leaves, not the band's start under the panel.
        for (const height of [viewport.height + 36, viewport.height]) {
          await page.setViewportSize({ width: viewport.width, height });
          await expect.poll(async () => (await sight(page)).edges, `at ${viewport.width} × ${height}, part of the ring is uncovered`).toBeGreaterThan(0.1);
          await expect(band(page)).toBeFocused();
          await expectSeen(page, 'content');
          await expectBandEdgeShows(page);
        }
        await walk(page, back ? ['header', 'footer', 'calculator'] : ['calculator', 'footer', 'header'], { back });
        await frame.evaluate(element => { element.scrollLeft = 0; });
      }

      // Scrolling the workspace past its end stops in the panel: the frame behind it, which scrolls below the floor,
      // stays where it was.
      const workspace = calculatorOf(page).locator('.CalcPanel__body');
      await workspace.evaluate(element => { element.scrollTop = 0; });
      const point = await workspace.evaluate(element => {
        const rect = element.getBoundingClientRect();
        return { x: rect.left + rect.width / 2, y: Math.min(rect.top + rect.height / 2, innerHeight - 24) };
      });
      expect(await page.evaluate(({ x, y }) => !!document.elementFromPoint(x, y)?.closest('.CalcPanel__body'), point)).toBe(true);
      const behind = await page.locator('.ExamFrame').evaluate(element => [element.scrollLeft, element.scrollTop]);
      await page.mouse.move(point.x, point.y);
      await expect.poll(async () => {
        await page.mouse.wheel(0, 240);
        return workspace.evaluate(element => element.scrollHeight - element.clientHeight - element.scrollTop);
      }, { intervals: [100], timeout: 10_000 }).toBeLessThan(1);
      for (let turn = 0; turn < 6; turn += 1) await page.mouse.wheel(0, 240);
      await expect.poll(() => page.locator('.ExamFrame').evaluate(element => [element.scrollLeft, element.scrollTop])).toEqual(behind);
      expect(await band(page).evaluate(element => element.scrollTop)).toBe(0);
    });
  });
}

test.describe('a 960 × 540 window, with the annotation sheet and the five-minute notice open', () => {
  test.use({ viewport: { width: 960, height: 540 } });

  test('a calculator moved while they shorten the band keeps the dock\'s height for when they close, and stays in reach while short', async ({ page, appUrl, shot }) => {
    test.slow();
    await page.clock.install();
    await open(page, appUrl, ROUTING);
    await beginTimed(page);
    await throughToMath(page);
    const whole = (await box(band(page))).height;
    await openCalculator(page);
    await expect(calculatorOf(page)).toHaveAttribute('data-placement', 'docked');
    await button(calculatorOf(page), words.movePanel).focus();
    await promptPane(page).locator('.QuestionPane__stem').evaluate(stem => {
      const walker = document.createTreeWalker(stem, NodeFilter.SHOW_TEXT, { acceptNode: node => (node.textContent!.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP) });
      const node = walker.nextNode() as Text;
      document.getSelection()!.setBaseAndExtent(node, 0, node, Math.min(8, node.data.length));
    });
    await button(page, text.annotate).click();
    await expect(page.locator('[data-region="sheet"]')).toBeVisible();
    await page.clock.fastForward(30 * 60_000);
    const notice = page.locator('.Timer__notice');
    await expect(notice).toBeVisible();
    const short = await box(calculatorOf(page));
    expect(short.height).toBeLessThan(120);

    // One step from the keyboard floats it, drawn as short as the band lets it be.
    await button(calculatorOf(page), words.movePanel).focus();
    await page.keyboard.press('ArrowLeft');
    await expect(calculatorOf(page)).toHaveAttribute('data-placement', 'floating');
    const moved = await box(calculatorOf(page));
    expect(Math.abs(moved.height - short.height)).toBeLessThan(1);
    // Too short for all of it, the panel scrolls: the bar, the workspace's expression and the grip each come into view,
    // inside the panel and over nothing.
    const scroll = calculatorOf(page).locator('.CalcPanel__scroll');
    expect(await scroll.evaluate(element => element.scrollHeight > element.clientHeight)).toBe(true);
    /** Whether `control` lies inside the panel and nothing is over its centre. */
    const inReach = async (control: Locator) => {
      const [where, frame] = [await box(control), await box(calculatorOf(page))];
      return where.y >= frame.y - 0.5 && where.y + where.height <= frame.y + frame.height + 0.5 && await control.evaluate(element => {
        const rect = element.getBoundingClientRect();
        const hit = document.elementFromPoint(rect.left + rect.width / 2, rect.top + rect.height / 2);
        return !!hit && element.contains(hit);
      });
    };
    const [move, resize] = [button(calculatorOf(page), words.movePanel), button(calculatorOf(page), words.resizePanel)];
    // A row's box is what a screen reader has; what is seen and clicked is the field around it.
    const written = calculatorOf(page).locator('.WkRow__field').first();
    for (const [control, seen] of [[move, move], [expression(page, 1), written], [resize, resize]] as const) {
      await control.focus();
      expect(await inReach(seen)).toBe(true);
    }
    await expression(page, 1).focus();
    await page.keyboard.type('6*7');
    await expect(value(page, 1)).toHaveAttribute('data-value', '42');
    await shot('short-calculator-scrolls', 'viewport');

    // By wheel as well as by keyboard: with the column scrolled 80 px down, the workspace fills the panel. Scrolling up
    // past the workspace's top goes on in the column, back to the bar; down past its end, on to the grip. Nothing
    // behind the panel scrolls.
    const workspace = calculatorOf(page).locator('.CalcPanel__body');
    await scroll.evaluate(element => { element.scrollTop = 80; });
    await workspace.evaluate(element => { element.scrollTop = 0; });
    const filled = await box(calculatorOf(page));
    const [inside, workArea] = [filled, await box(workspace)];
    expect(workArea.y).toBeLessThanOrEqual(inside.y + 1);
    expect(workArea.y + workArea.height).toBeGreaterThanOrEqual(inside.y + inside.height - 1);
    expect(await inReach(move)).toBe(false);
    expect(await inReach(resize)).toBe(false);
    const behind = () => page.evaluate(() => ['.ExamFrame', '.ExamFrame__content'].map(selector => document.querySelector(selector)!.scrollTop));
    const before = await behind();
    await page.mouse.move(filled.x + filled.width / 2, filled.y + filled.height / 2);
    await expect.poll(async () => {
      await page.mouse.wheel(0, -60);
      return scroll.evaluate(element => element.scrollTop);
    }, { message: 'wheel up reaches the column\'s top', intervals: [100], timeout: 10_000 }).toBe(0);
    expect(await inReach(move)).toBe(true);
    await expect.poll(async () => {
      await page.mouse.wheel(0, 240);
      return scroll.evaluate(element => element.scrollHeight - element.clientHeight - element.scrollTop);
    }, { message: 'wheel down reaches the column\'s foot', intervals: [100], timeout: 15_000 }).toBeLessThan(1);
    expect(await inReach(resize)).toBe(true);
    expect(await behind()).toEqual(before);
    await shot('short-calculator-wheeled-to-grip', 'viewport');

    // The notice and the sheet closed, and the window made larger: the panel is drawn at the dock's height again, the
    // band's whole height at 960 × 540, its workspace with room to use.
    await notice.getByRole('button', { name: text.close }).click();
    await page.locator('.AnnotationSheet__close').click();
    await expect(page.locator('[data-region="sheet"]')).toHaveCount(0);
    await expect(notice).toHaveCount(0);
    await expect.poll(async () => Math.round((await box(calculatorOf(page))).height)).toBe(Math.round(whole));
    await page.setViewportSize({ width: 1280, height: 800 });
    await expect.poll(async () => Math.round((await box(calculatorOf(page))).height)).toBe(Math.round(whole));
    const body = await box(calculatorOf(page).locator('.CalcPanel__body'));
    expect(body.height).toBeGreaterThan(218);
    expect(await scroll.evaluate(element => element.scrollHeight <= element.clientHeight)).toBe(true);
    await expect(expression(page, 1)).toBeInViewport({ ratio: 1 });
    await expect(value(page, 1)).toHaveAttribute('data-value', '42');
    await shot('restored-calculator-height', 'viewport');
  });
});
