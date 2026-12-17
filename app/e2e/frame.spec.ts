import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure, type Box } from './harness.ts';
import { requirementsDir } from './support/paths.ts';
import { readRequirement } from './support/requirements.ts';
import { EPOCH, questionPackage, recordKey, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { LAYOUT_VIEWPORTS, REQUIRED_VIEWPORTS, VIEWPORTS } from './viewports.ts';
import { SEPARATOR } from '../src/styles/tokens.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The exam frame of #76 in the built app, over HTTP in both browsers (ADR 0002 section 7). Every measured or decided
 * value comes from specs/ui through the requirement helpers, so each assertion carries its requirement id. The shell
 * geometry is asserted at the 1909×951 reference viewport and the flow reference 1920×1080, both at device scale 1;
 * the layout checks run at every required and layout viewport.
 */
const SHELL = { width: 1909, height: 951 } as const;
const FLOW = REQUIRED_VIEWPORTS[0];
const TOTAL = questionPackage().section1.questions.length;
/** DEC-01: the page header is 84 px; the capture's 104 px separator coordinate includes about 20 px of host chrome. */
const HOST_CHROME = 20;
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

const frame = (page: Page) => ({
  root: page.locator('.ExamFrame'),
  head: page.locator('.ExamFrame__head'),
  header: page.locator('.ExamFrame__header'),
  headerRule: page.locator('.ExamFrame__header > .Separator'),
  content: page.locator('.ExamFrame__content'),
  footer: page.locator('.ExamFrame__footer'),
  footerRule: page.locator('.ExamFrame__footer > .Separator'),
  title: page.locator('.ExamFrame__title'),
  directions: page.locator('.ExamFrame__head .TextButton'),
  directionsLabel: page.locator('.ExamFrame__head .TextButton__label'),
  timer: page.locator('.Timer__digits'),
  hide: page.locator('.ExamFrame__head .Pill'),
  annotate: page.locator('.ExamFrame__tool--annotate .ToolButton'),
  more: page.locator('.ExamFrame__tool--more .ToolButton'),
  name: page.locator('.ExamFrame__name'),
  position: page.locator('.ExamFrame__foot .Pill--question'),
  back: page.getByRole('button', { name: text.back, exact: true }),
  next: page.getByRole('button', { name: text.next, exact: true }),
});

async function openFrame(page: Page, appUrl: string, viewport: Viewport, sitting: SittingOptions = {}) {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord(sitting));
  await page.goto(appUrl);
  // The window opens on home; the stored sitting reopens only through its Resume control (#90, DEC-29).
  await resumeFromHome(page, sitting.id);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => [window.innerWidth, window.innerHeight, window.devicePixelRatio])).toEqual([viewport.width, viewport.height, 1]);
  return frame(page);
}

test('page hide saves the current clock once and page show reconciles without another write', async ({ page, appUrl }) => {
  const f = await openFrame(page, appUrl, SHELL);
  await page.clock.setFixedTime(EPOCH + 3000);
  const revisions = await page.evaluate(key => {
    const revision = () => JSON.parse(localStorage.getItem(key)!).revision ?? 0;
    const before = revision();
    window.dispatchEvent(new Event('pagehide'));
    return [before, revision()];
  }, recordKey('e2e-frame'));
  expect(revisions[1]).toBe(revisions[0] + 1);
  expect((await storedRecord(page))?.attempt?.lastObservedNow).toBe(EPOCH + 3000);
  await page.clock.setFixedTime(EPOCH + 5000);
  await page.evaluate(() => window.dispatchEvent(new Event('pageshow')));
  await expect(f.timer).toHaveText(`${questionPackage().section1.minutes - 1}:55`);
  expect((await storedRecord(page))?.attempt?.lastObservedNow).toBe(EPOCH + 3000);
});

const css = (locator: Locator, property: string) => locator.evaluate((element, name) => getComputedStyle(element).getPropertyValue(name), property);
const centreX = (box: Box) => box.x + box.width / 2;
const centreY = (box: Box) => box.y + box.height / 2;
const requirement = (id: string) => readRequirement(requirementsDir(), id);
/** One number of a requirement within its tolerance: `pick` chooses a member of a list value. */
function near(id: string, actual: number, what: string, pick?: number, expected?: number) {
  const record = requirement(id);
  const value = expected ?? (pick === undefined ? record.value : (record.value as number[])[pick]) as number;
  expect(Math.abs(actual - value), `${id}: ${what} is ${actual}, expected ${value} ± ${record.tolerance}`).toBeLessThanOrEqual(record.tolerance!);
}
/** The height of `glyph` set in the element's own computed font: ascent plus descent of its ink, as the canvas measures it. */
const glyphHeight = (locator: Locator, glyph: string) => locator.evaluate((element, sample) => {
  const style = getComputedStyle(element);
  const context = document.createElement('canvas').getContext('2d')!;
  context.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
  const metrics = context.measureText(sample);
  return metrics.actualBoundingBoxAscent + metrics.actualBoundingBoxDescent;
}, glyph);
const rgb = (hex: string) => `rgb(${[1, 3, 5].map(index => Number.parseInt(hex.slice(index, index + 2), 16)).join(', ')})`;
const intersects = (a: Box, b: Box) => a.x < b.x + b.width && b.x < a.x + a.width && a.y < b.y + b.height && b.y < a.y + a.height;

/** Every dash of a band rule against the R2 rhythm: whole periods across the window, our colours in our order. */
async function expectBandRule(rule: Locator, width: number) {
  const { whole, dashes } = await rule.evaluate(element => ({
    whole: element.getBoundingClientRect().toJSON() as DOMRect,
    dashes: Array.from(element.querySelectorAll('rect'), rect => ({ box: rect.getBoundingClientRect().toJSON() as DOMRect, fill: getComputedStyle(rect).fill })),
  }));
  expect(whole.x).toBe(0);
  expect(whole.width, 'the rule spans the window').toBe(width);
  const period = SEPARATOR.rhythm.reduce((sum, length) => sum + length, 0);
  const span = period * SEPARATOR.periods.band;
  expect(dashes).toHaveLength(SEPARATOR.periods.band * SEPARATOR.colours.length);
  let offset = 0;
  for (const [index, dash] of dashes.entries()) {
    const step = index % SEPARATOR.colours.length;
    expect(dash.fill, `dash ${index} colour`).toBe(rgb(SEPARATOR.colours[step]));
    expect(Math.abs(dash.box.width - SEPARATOR.rhythm[step * 2] / span * width), `dash ${index} length`).toBeLessThanOrEqual(0.5);
    expect(Math.abs(dash.box.x - offset / span * width), `dash ${index} position`).toBeLessThanOrEqual(0.5);
    offset += SEPARATOR.rhythm[step * 2] + SEPARATOR.rhythm[step * 2 + 1];
  }
}

/** The measured and decided frame geometry at one certified viewport, with question 2 open so Back is drawn. */
async function expectFrameGeometry(page: Page, viewport: Viewport) {
  const f = frame(page);
  const { width, height } = viewport;
  const [head, headerRule, content, footer, footerRule] = await Promise.all([f.head, f.headerRule, f.content, f.footer, f.footerRule].map(measure));
  const above = headerRule.y;
  const below = footerRule.y;

  // UI-FRAME: three bands, white, edge to edge; header 84 px (DEC-01), footer 75 px from its rule, content between.
  await expectStyle(page.locator('body'), 'background-color', 'UI-FRAME-02');
  for (const band of [f.root, f.header, f.footer]) await expectStyle(band, 'background-color', 'UI-FRAME-02');
  await checkRequirement('UI-FRAME-01', () => {
    expect(head.y).toBe(0);
    expect(content.y).toBe(headerRule.y + headerRule.height);
    expect(footer.y).toBe(content.y + content.height);
    expect(footer.y + footer.height).toBe(height);
    for (const band of [head, content, footer]) expect([band.x, band.width], 'edge to edge').toEqual([0, width]);
  });
  await expectBox(f.head, 'UI-FRAME-06');
  await checkRequirement('DEC-01', async () => {
    expect(head.height + headerRule.height, 'the page header then its rule').toBe(86);
    await expect(page.locator('.ExamFrame .Icon--battery'), 'no device readout').toHaveCount(0);
  });
  await checkRequirement('UI-FRAME-04', () => near('UI-FRAME-04', above + HOST_CHROME, 'the header rule, counted with the host chrome of DEC-01'));
  await checkRequirement('UI-FRAME-07', () => expect(page.locator('.ExamFrame').getByText('%')).toHaveCount(0));
  await expectBox(f.footer, 'UI-FRAME-03', { property: 'height' });
  await checkRequirement('UI-FRAME-05', async () => {
    expect(await css(f.content, 'overflow-y')).toBe('auto');
    expect(content.height).toBe(height - above - headerRule.height - (height - below));
    // At the reference size the content band is the capture's 770 px plus the 20 px DEC-01 gives the host chrome.
    if (width === SHELL.width && height === SHELL.height) near('UI-FRAME-05', content.height - HOST_CHROME, 'the content band less the host chrome');
  });

  // UI-SEP-01, UI-SEP-02, R2: our dashed rule directly under the header and directly above the footer.
  for (const rule of [f.headerRule, f.footerRule]) await expectBox(rule, 'UI-SEP-01', { property: 'height' });
  await checkRequirement('UI-SEP-02', async () => { await expectBandRule(f.headerRule, width); await expectBandRule(f.footerRule, width); });
  await checkRequirement('R2', async () => expect(await page.locator('.ExamFrame .Separator').evaluateAll(all => all.every(el => el.getAttribute('aria-hidden') === 'true'))).toBe(true));

  // UI-TYPE: the interface face, near-black, at the measured glyph scale.
  await checkRequirement('UI-TYPE-01', async () => {
    for (const element of [f.title, f.timer, f.name, f.directions, f.position, f.next, f.annotate])
      expect(await css(element, 'font-family')).toMatch(/^"?Roboto"?,/);
    expect(await page.evaluate(() => document.fonts.check('500 18px "Roboto"') && document.fonts.check('400 22px "Roboto"') && document.fonts.check('700 15px "Roboto"'))).toBe(true);
  });
  await checkRequirement('DEC-04', async () => {
    expect(await css(f.title, 'font-weight')).toBe('500');
    expect(await css(f.timer, 'font-weight')).toBe('400');
    expect(await css(f.name, 'font-weight')).toBe('400');
    expect(await css(f.next, 'font-weight')).toBe('700');
  });
  for (const element of [f.title, f.timer, f.name, f.directions]) await expectStyle(element, 'color', 'UI-TYPE-05');
  await checkRequirement('UI-TYPE-06', async () => near('UI-TYPE-06', await glyphHeight(f.title, 'H'), 'the title cap height'));
  await checkRequirement('UI-TYPE-07', async () => near('UI-TYPE-07', await glyphHeight(f.timer, '8'), 'the timer digit height'));
  await checkRequirement('UI-TYPE-08', async () => near('UI-TYPE-08', await glyphHeight(f.directions, 'H'), 'the Directions cap height'));
  await checkRequirement('UI-TYPE-10', async () => near('UI-TYPE-10', await glyphHeight(f.name, 'H'), 'the name cap height'));

  // UI-HEAD: three zones; title and Directions from 32 px; the timer and Hide on the page axis; two tools at the right.
  const [title, directions, directionsLabel, timer, hide, annotate, more] = await Promise.all(
    [f.title, f.directions, f.directionsLabel, f.timer, f.hide, f.annotate, f.more].map(measure));
  await checkRequirement('UI-HEAD-01', () => {
    expect(Math.max(title.x + title.width, directions.x + directions.width), 'left zone ends before the centre').toBeLessThan(Math.min(timer.x, hide.x));
    expect(Math.max(timer.x + timer.width, hide.x + hide.width), 'centre zone ends before the tools').toBeLessThan(annotate.x);
    for (const box of [title, directions, timer, hide, annotate, more]) expect(box.y + box.height).toBeLessThanOrEqual(above);
  });
  await checkRequirement('UI-HEAD-02', () => {
    near('UI-HEAD-02', title.x, 'the title start', 0);
    near('UI-HEAD-02', directionsLabel.x, 'the Directions label start', 0);
    near('UI-HEAD-02', above - centreY(title), 'the title centre line above the rule', 1);
    near('UI-HEAD-02', above - centreY(timer), 'the timer centre line above the rule', 1);
  });
  await expectBox(f.title, 'UI-HEAD-03', { property: 'x' });
  await checkRequirement('UI-HEAD-03', () => expect(f.title).toHaveText('Section I'));
  await checkRequirement('DEC-07', () => expect(f.title).toHaveText(text.sectionI));
  await checkRequirement('UI-HEAD-04', async () => {
    near('UI-HEAD-04', above - centreY(directions), 'the Directions centre line above the rule');
    expect(directions.y, 'directly under the title').toBeGreaterThanOrEqual(title.y + title.height);
    await expect(f.directions).toHaveText(text.directions);
    await expect(f.directions).toHaveAttribute('aria-expanded', 'false');
    await expect(f.directions.locator('.Icon--chevron-down')).toHaveCount(1);
  });
  await checkRequirement('UI-HEAD-05', () => {
    // The capture's x = 948.5 is a capture coordinate; the decisions test the page alignment against its own centre.
    expect(Math.abs(centreX(timer) - width / 2), 'timer on the page axis').toBeLessThanOrEqual(requirement('UI-HEAD-05').tolerance!);
    expect(Math.abs(centreX(hide) - width / 2), 'Hide on the page axis').toBeLessThanOrEqual(requirement('UI-HEAD-05').tolerance!);
  });
  await expectBox(f.hide, 'UI-HEAD-06');
  await checkRequirement('UI-HEAD-06', async () => {
    expect(Math.abs(above - centreY(hide) - 22), 'Hide centre line 22 px above the rule').toBeLessThanOrEqual(requirement('UI-HEAD-06').tolerance!);
    await expect(f.hide).toHaveText(text.hideTimer);
    expect(await css(f.hide, 'border-top-width')).toBe('1px');
    expect(await css(f.hide, 'background-color')).toBe(rgb('#ffffff'));
    expect(Number.parseFloat(await css(f.hide, 'border-top-left-radius'))).toBeGreaterThanOrEqual(hide.height / 2);
  });
  await checkRequirement('UI-HEAD-07', async () => {
    const labels = [await measure(f.annotate.locator('.ToolButton__label')), await measure(f.more.locator('.ToolButton__label'))];
    const icons = [await measure(f.annotate.locator('.Icon')), await measure(f.more.locator('.Icon'))];
    // Reference (181 px) is omitted by DEC-15; Annotate and More keep their measured axes.
    near('UI-HEAD-07', width - centreX(labels[0]), 'the Annotate label centre from the right edge', 1);
    near('UI-HEAD-07', width - centreX(labels[1]), 'the More label centre from the right edge', 2);
    for (const icon of icons) expect(Math.abs(above - icon.y - 49), 'icon top 49 px above the rule').toBeLessThanOrEqual(3);
    for (const label of labels) expect(Math.abs(above - (label.y + label.height) - 20), 'label bottom 20 px above the rule').toBeLessThanOrEqual(3);
  });
  await checkRequirement('DEC-15', async () => {
    for (const absent of ['Reference', 'Calculator']) await expect(page.getByRole('button', { name: absent })).toHaveCount(0);
    await expect(page.locator('.ExamFrame__head .ToolButton')).toHaveCount(2);
  });
  await checkRequirement('DEC-09', () => expect(f.annotate).toHaveText(text.annotate));
  if (width === FLOW.width && height === FLOW.height) await expectBox(f.annotate.locator('.ToolButton__label'), 'UI-HEAD-09');
  await expectBox(f.more, 'UI-HEAD-10');

  // UI-TIMER: the engine's remaining time in DEC-22 digits, near-black.
  await checkRequirement('UI-TIMER-01', () => expect(f.timer).toHaveText(`${questionPackage().section1.minutes}:00`));
  await checkRequirement('DEC-22', async () => expect(await f.timer.innerText()).toMatch(/^[1-9]\d*:[0-5]\d$/));
  await expectStyle(f.timer, 'color', 'UI-TIMER-03');

  // UI-FOOT: name, question pill on the page axis, Back and Next at the right, all centred 38 px below the rule.
  const [name, position, back, next] = await Promise.all([f.name, f.position, f.back, f.next].map(measure));
  await checkRequirement('UI-FOOT-01', () => {
    for (const [label, box] of [['name', name], ['question pill', position], ['Back', back], ['Next', next]] as const)
      near('UI-FOOT-01', centreY(box) - below, `the ${label} centre line below the rule`);
  });
  await expectBox(f.name, 'UI-FOOT-02', { property: 'x' });
  await expectStyle(f.name, 'color', 'UI-TYPE-05');
  await expectBox(f.position, 'UI-FOOT-03');
  await expectStyle(f.position, 'background-color', 'UI-TYPE-05');
  await checkRequirement('UI-FOOT-03', async () => {
    await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
    await expect(f.position.locator('.Icon--chevron-up')).toHaveCount(1);
    expect(await css(f.position, 'border-top-left-radius')).toBe('6px');
    expect(await css(f.position, 'color')).toBe(rgb('#ffffff'));
    expect(await css(f.position, 'font-weight')).toBe('700');
  });
  await checkRequirement('UI-FOOT-07', () => expect(Math.abs(centreX(position) - width / 2)).toBeLessThanOrEqual(requirement('UI-FOOT-07').tolerance!));
  await expectBox(f.next, 'UI-FOOT-04');
  await checkRequirement('UI-FOOT-04', async () => {
    expect(Math.abs(width - (next.x + next.width) - 43), 'right edge 43 px from the window edge').toBeLessThanOrEqual(requirement('UI-FOOT-04').tolerance!);
    expect(Number.parseFloat(await css(f.next, 'border-top-left-radius'))).toBeGreaterThanOrEqual(next.height / 2);
    expect(await css(f.next, 'color')).toBe(rgb('#ffffff'));
  });
  await expectStyle(f.next, 'background-color', 'UI-FOOT-05');
  await expectStyle(f.back, 'background-color', 'UI-FOOT-05');
  await checkRequirement('UI-FOOT-06', () => {
    expect([back.width, back.height], 'Back matches Next').toEqual([next.width, next.height]);
    expect(back.x + back.width, 'left of Next').toBeLessThan(next.x);
  });
  await checkRequirement('DEC-13', () => expect(next.x - (back.x + back.width), 'Back 16 px to the left of Next').toBeCloseTo(16, 0));
}

for (const viewport of [SHELL, FLOW]) {
  const kind = viewport === SHELL ? 'shell' : 'flow';
  test(`${kind} geometry at ${viewport.width}×${viewport.height}, device scale 1`, {
    tag: ['@UI-FRAME-01', '@UI-FRAME-02', '@UI-FRAME-03', '@UI-FRAME-04', '@UI-FRAME-05', '@UI-FRAME-06', '@UI-FRAME-07', '@UI-SEP-01', '@UI-SEP-02', '@R2',
      '@UI-TYPE-01', '@UI-TYPE-05', '@UI-TYPE-06', '@UI-TYPE-07', '@UI-TYPE-08', '@UI-TYPE-10', '@UI-HEAD-01', '@UI-HEAD-02', '@UI-HEAD-03', '@UI-HEAD-04',
      '@UI-HEAD-05', '@UI-HEAD-06', '@UI-HEAD-07', '@UI-HEAD-09', '@UI-HEAD-10', '@UI-TIMER-01', '@UI-TIMER-03', '@UI-FOOT-01', '@UI-FOOT-02', '@UI-FOOT-03',
      '@UI-FOOT-04', '@UI-FOOT-05', '@UI-FOOT-06', '@UI-FOOT-07', '@DEC-01', '@DEC-04', '@DEC-07', '@DEC-09', '@DEC-13', '@DEC-15', '@DEC-22'],
  }, async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, viewport, { index: 1 });
    await expectFrameGeometry(page, viewport);
    await shot(`${kind}-geometry-question-2-${name(viewport)}`, 'viewport');
  });
}

test('header and footer stay fixed while a tall content area scrolls', { tag: ['@UI-FRAME-01', '@UI-FRAME-05'] }, async ({ page, appUrl, shot }) => {
  const f = await openFrame(page, appUrl, SHELL);
  // A tall content area: what the question column (B1.3) will draw, stood in for by a 3000 px block.
  await f.content.evaluate(element => {
    const tall = document.createElement('div');
    tall.className = 'e2e-tall';
    tall.style.height = '3000px';
    tall.style.background = 'linear-gradient(#ffffff, #eeeeee)';
    element.append(tall);
  });
  const fixed = [f.head, f.headerRule, f.footer, f.timer, f.title, f.position, f.next, f.name];
  const before = await Promise.all(fixed.map(measure));
  const content = await measure(f.content);
  await page.mouse.move(content.x + content.width / 2, content.y + content.height / 2);
  await page.mouse.wheel(0, 1200);
  await expect.poll(() => f.content.evaluate(element => element.scrollTop)).toBeGreaterThan(0);
  await f.content.evaluate(element => { element.scrollTop = element.scrollHeight; });
  await checkRequirement('UI-FRAME-05', async () => {
    const scrolled = await f.content.evaluate(element => ({ top: element.scrollTop, max: element.scrollHeight - element.clientHeight }));
    expect(scrolled.top).toBeGreaterThan(2000);
    expect(scrolled.top).toBe(scrolled.max);
    expect(await Promise.all(fixed.map(measure)), 'nothing in the bands moved').toEqual(before);
    expect(await page.evaluate(() => [document.scrollingElement!.scrollTop, document.querySelector('.ExamFrame')!.scrollTop]), 'only the content band scrolled').toEqual([0, 0]);
    // The tall block passes under the bands, never over them: the header and footer stay on top.
    for (const band of [f.header, f.footer]) {
      const box = await measure(band);
      const top = await page.evaluate(([x, y]) => document.elementFromPoint(x, y)?.closest('.ExamFrame__header, .ExamFrame__footer')?.className ?? null, [box.x + 5, box.y + box.height / 2]);
      expect(top).toContain(await band.evaluate(element => element.className));
    }
  });
  await shot('scrolled-tall-content', 'viewport');
});

test('Back is absent on question 1; Next and Back call the engine and the position updates', { tag: ['@UI-FOOT-03', '@UI-FOOT-04', '@UI-FOOT-06', '@UI-FOOT-08', '@DEC-13', '@DEC-46'] }, async ({ page, appUrl, shot }) => {
  const f = await openFrame(page, appUrl, SHELL);
  await checkRequirement('UI-FOOT-06', async () => {
    await expect(f.position).toHaveText(`Question 1 of ${TOTAL}`);
    await expect(f.back).toHaveCount(0);
    await expect(f.next).toHaveCount(1);
  });
  await checkRequirement('UI-FOOT-04', async () => {
    await f.next.click();
    await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
    await expect(f.back).toHaveCount(1);
    expect((await storedRecord(page))?.phase, 'the engine moved and saved the position').toEqual({ kind: 'question', section: 'I', index: 1 });
  });
  await checkRequirement('UI-FOOT-08', async () => {
    await f.next.click();
    await expect(f.position).toHaveText(`Question 3 of ${TOTAL}`);
    await f.back.click();
    await f.back.click();
    await expect(f.position).toHaveText(`Question 1 of ${TOTAL}`);
    await expect(f.back).toHaveCount(0);
    expect((await storedRecord(page))?.phase).toEqual({ kind: 'question', section: 'I', index: 0 });
  });
  // The position survives a reload: home lists the sitting and Resume reopens it where it was.
  await f.next.click();
  await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
  await page.reload();
  await expect(f.root).toHaveCount(0);
  await resumeFromHome(page);
  await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
  await expect(f.back).toHaveCount(1);
  await shot('navigated-question-2', 'viewport');
});

test('Next works as soon as the first question is mounted', async ({ page, appUrl }) => {
  await page.addInitScript(() => {
    const observer = new MutationObserver(() => {
      const next = document.querySelector<HTMLButtonElement>('.ExamFrame__foot .Pill--nav');
      if (!next) return;
      observer.disconnect();
      next.click();
    });
    observer.observe(document, { childList: true, subtree: true });
  });
  const f = await openFrame(page, appUrl, SHELL);
  await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
  expect((await storedRecord(page))?.phase).toEqual({ kind: 'question', section: 'I', index: 1 });
});

test('Next on the last question opens the review page and Back returns', { tag: ['@UI-FOOT-03', '@UI-FOOT-04', '@UI-FOOT-06', '@DEC-46'] }, async ({ page, appUrl, shot }) => {
  const f = await openFrame(page, appUrl, SHELL, { index: TOTAL - 1 });
  await expect(f.position).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
  await expectBox(f.position, 'UI-FOOT-03');
  await checkRequirement('UI-FOOT-04', async () => {
    await f.next.click();
    await expect(f.position).toHaveCount(0);
    expect((await storedRecord(page))?.phase).toEqual({ kind: 'review', section: 'I' });
  });
  await checkRequirement('DEC-46', async () => {
    await expect(f.name).toHaveText('Robin');
    await expect(f.back).toHaveCount(1);
    await expect(f.title).toHaveText(text.sectionI);
  });
  await shot('review-frame', 'viewport');
  await f.back.click();
  await expect(f.position).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
});

for (const viewport of [SHELL, ...VIEWPORTS]) {
  test(`no zone overlaps another and nothing is clipped at ${viewport.width}×${viewport.height}`, { tag: ['@UI-FRAME-01', '@UI-HEAD-01', '@UI-FOOT-01', '@DEC-02'] }, async ({ page, appUrl, shot }) => {
    const f = await openFrame(page, appUrl, viewport, { index: 1 });
    await expectNoHorizontalOverflow(page);
    const parts: [string, Locator, Locator][] = [
      ['title', f.title, f.head], ['Directions', f.directions, f.head], ['timer', f.timer, f.head], ['Hide', f.hide, f.head],
      ['Annotate', f.annotate, f.head], ['More', f.more, f.head],
      ['name', f.name, f.footer], ['question pill', f.position, f.footer], ['Back', f.back, f.footer], ['Next', f.next, f.footer],
    ];
    const boxes = await Promise.all(parts.map(([, element]) => measure(element)));
    await checkRequirement('UI-FRAME-01', async () => {
      for (const [index, [label, element, band]] of parts.entries()) {
        const [box, zone] = [boxes[index], await measure(band)];
        expect(box.x, `${label} starts inside the window`).toBeGreaterThanOrEqual(0);
        expect(box.x + box.width, `${label} ends inside the window`).toBeLessThanOrEqual(viewport.width);
        expect(box.y >= zone.y && box.y + box.height <= zone.y + zone.height, `${label} lies inside its band`).toBe(true);
        expect(await element.evaluate(el => el.scrollWidth <= el.clientWidth && el.scrollHeight <= el.clientHeight), `${label} is not clipped`).toBe(true);
        for (let other = index + 1; other < parts.length; other += 1)
          expect(intersects(box, boxes[other]), `${label} overlaps ${parts[other][0]}`).toBe(false);
      }
    });
    await shot(`layout-${name(viewport)}`, 'viewport');
  });
}

test('below the 960×540 floor the frame keeps its size and the page scrolls', { tag: ['@DEC-02'] }, async ({ page, appUrl }) => {
  const f = await openFrame(page, appUrl, { width: 900, height: 500 });
  const notice = page.getByText(text.smallWindow);
  await expect(notice).toBeVisible();
  await page.setViewportSize({ width: 960, height: 540 });
  await expect(notice).toBeHidden();
  await page.setViewportSize({ width: 900, height: 500 });
  await page.getByRole('button', { name: text.close, exact: true }).click();
  await expect(notice).toHaveCount(0);
  await checkRequirement('DEC-02', async () => {
    expect(await page.locator('.ExamFrame__body').evaluate(element => [element.clientWidth, element.clientHeight])).toEqual([960, 540]);
    expect(await f.root.evaluate(element => element.scrollWidth > element.clientWidth && element.scrollHeight > element.clientHeight)).toBe(true);
    await f.root.evaluate(element => { element.scrollLeft = element.scrollWidth; element.scrollTop = element.scrollHeight; });
    await expect(f.next).toBeInViewport();
  });
});

test('every control is reachable by Tab in visual order and shows the focus ring', { tag: ['@UI-FOCUS-01', '@DEC-10'] }, async ({ page, appUrl, shot }) => {
  const f = await openFrame(page, appUrl, SHELL, { index: 1 });
  // The question view (#78) puts Mark for Review, the eliminator toggle and the one stop of the choice group in the band.
  const expected = [f.directions, f.hide, f.annotate, f.more, f.content, page.locator('.QuestionBar__mark .TextButton'),
    page.locator('.QuestionBar__eliminator .IconButton'), page.getByRole('radio').first(), f.position, f.back, f.next];
  const visited: Box[] = [];
  await page.locator('body').focus();
  for (const [step, control] of expected.entries()) {
    await page.keyboard.press('Tab');
    await expect(control, `Tab stop ${step + 1}`).toBeFocused();
    await checkRequirement('DEC-10', async () => {
      expect(await control.evaluate(element => element.matches(':focus-visible')), `stop ${step + 1} shows the keyboard ring`).toBe(true);
      expect(await css(control, 'outline-style')).toBe('solid');
      expect(await css(control, 'outline-width')).toBe('3px');
    });
    await expectStyle(control, 'outline-color', 'UI-FOCUS-01');
    visited.push(await measure(control));
    if ([0, 3, 8].includes(step)) await shot(`focus-ring-stop-${step + 1}`, 'viewport');
  }
  await checkRequirement('DEC-10', () => {
    const band = (box: Box) => (box.y + box.height <= 86 ? 0 : box.y >= SHELL.height - 75 ? 2 : 1);
    for (let index = 1; index < visited.length; index += 1) {
      const [a, b] = [visited[index - 1], visited[index]];
      // Within a band a later stop is to the right, or (the choices under the question bar) on a lower line.
      expect(band(b) > band(a) || (band(b) === band(a) && (b.x > a.x || b.y >= a.y + a.height)), `stop ${index + 1} follows stop ${index} in visual order`).toBe(true);
    }
  });
  // Shift+Tab walks back the same way.
  for (const control of [...expected].reverse().slice(1)) {
    await page.keyboard.press('Shift+Tab');
    await expect(control).toBeFocused();
  }
  // A pointer press leaves no ring (DEC-10).
  await f.next.click();
  await expect(f.next).toBeFocused();
  expect(await f.next.evaluate(element => element.matches(':focus-visible'))).toBe(false);
});

const LONG_NAMES = ['Maximiliana Wolfgang Wetherby-Montgomery', 'W'.repeat(40)];
for (const viewport of [SHELL, ...VIEWPORTS]) {
  test(`a 40-character name is cut with an ellipsis and clears the centre pill at ${viewport.width}×${viewport.height}`, { tag: ['@UI-FOOT-02', '@UI-FOOT-03'] }, async ({ browser, appUrl, shot }) => {
    for (const [index, studentName] of LONG_NAMES.entries()) {
      expect(studentName).toHaveLength(40);
      // A fresh context per name, so each opens with its own stored sitting.
      const context = await browser.newContext({ viewport, deviceScaleFactor: 1 });
      const page = await context.newPage();
      try {
        const f = await openFrame(page, appUrl, viewport, { name: studentName });
        await expect(f.name).toHaveText(studentName);
        await checkRequirement('UI-FOOT-02', async () => {
          expect(await css(f.name, 'text-overflow')).toBe('ellipsis');
          expect(await css(f.name, 'white-space')).toBe('nowrap');
          expect(await css(f.name, 'overflow-x')).toBe('hidden');
          const [name, pill] = [await measure(f.name), await measure(f.position)];
          expect(name.x + name.width, 'the name ends before the centre pill').toBeLessThanOrEqual(pill.x - 16 + 0.5);
          expect(intersects(name, pill)).toBe(false);
          const { full, shown } = await f.name.evaluate(element => ({ full: element.scrollWidth, shown: element.clientWidth }));
          const room = (viewport.width - pill.width) / 2 - 33 - 16;
          // Truncated exactly when the whole name needs more room than the left zone has.
          expect(full > shown, `${studentName} is truncated (${full} px in ${shown} px)`).toBe(full > room + 1);
          if (viewport.width <= 1366 && index === 1) expect(full > shown, 'the widest name is cut on the narrower windows').toBe(true);
          if (viewport.width === 960) expect(full > shown, 'every 40-character name is cut at the floor').toBe(true);
        });
        await shot(`long-name-${index + 1}-${name(viewport)}`, f.root);
      } finally {
        await context.close();
      }
    }
  });
}

for (const viewport of REQUIRED_VIEWPORTS) {
  test(`screenshots of question 1, question 2 and the last question at ${viewport.width}×${viewport.height}`, async ({ page, appUrl, shot, browser }) => {
    const f = await openFrame(page, appUrl, viewport);
    await expect(f.position).toHaveText(`Question 1 of ${TOTAL}`);
    await shot(`question-1-${name(viewport)}`, 'viewport');
    await f.next.click();
    await expect(f.position).toHaveText(`Question 2 of ${TOTAL}`);
    await page.mouse.move(0, viewport.height / 2);
    await shot(`question-2-${name(viewport)}`, 'viewport');
    const context = await browser.newContext({ viewport, deviceScaleFactor: 1 });
    try {
      const last = await openFrame(await context.newPage(), appUrl, viewport, { index: TOTAL - 1 });
      await expect(last.position).toHaveText(`Question ${TOTAL} of ${TOTAL}`);
      await expect(last.back).toHaveCount(1);
      await shot(`question-${TOTAL}-${name(viewport)}`, last.root);
    } finally {
      await context.close();
    }
  });
}

test.describe('layout viewports', () => {
  for (const viewport of LAYOUT_VIEWPORTS) {
    test(`the frame fits ${viewport.width}×${viewport.height}`, async ({ page, appUrl, shot }) => {
      const f = await openFrame(page, appUrl, viewport, { index: 1 });
      await expect(f.next).toBeInViewport();
      await expect(f.more).toBeInViewport();
      await shot(`question-2-${name(viewport)}`, 'viewport');
    });
  }
});
