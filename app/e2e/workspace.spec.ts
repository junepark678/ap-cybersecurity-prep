import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure, type Box } from './harness.ts';
import { repoRoot } from './support/paths.ts';
import { holdShortcut, modifiersOf, pagePlatform, reportPlatform } from './support/keys.ts';
import { EPOCH, questionPackage, resumeFromHome, seedSitting, sittingRecord, storedRecord, type SittingOptions } from './support/sitting.ts';
import { REQUIRED_VIEWPORTS, VIEWPORTS } from './viewports.ts';
import { t, text } from '../src/text/catalogue.ts';
import { createEngine, type Command } from '../src/engine/index.ts';
import { keyAction } from '../src/shell/keys.ts';

/**
 * The Section II working screen (S8) and review page (S9) of #92 in the built app, over HTTP in both browsers (ADR 0002
 * section 7). A Section II sitting written by the real engine is seeded in storage; everything after that is what a
 * student does. The layout is DEC-54 to DEC-61 (no measured record exists for Section II): each point of the ruling has
 * its own assertion tagged with its decision id. Geometry is checked at the flow reference viewport 1920×1080 at
 * device scale 1, and row numbers and page scrolling at every viewport the harness lists.
 */
const REFERENCE = { width: 1920, height: 1080 } as const;
const PACK = questionPackage();
const ID = 'e2e-workspace';
const LETTERS = ['A', 'B', 'C', 'D', 'E'] as const;
const SOURCES = PACK.section2.sources.map((source, index) => ({ id: source.id, name: t('sourceName', { number: index + 1, title: source.title }) }));
const SLACK = 1;
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const name = (viewport: Viewport) => `${viewport.width}x${viewport.height}`;

const view = (page: Page) => ({
  content: page.locator('.ExamFrame__content'),
  frame: page.locator('.ExamFrame'),
  split: page.locator('.SplitPanes'),
  leftPane: page.locator('.SplitPanes__pane--left'),
  rightPane: page.locator('.SplitPanes__pane--right'),
  left: page.locator('.SplitPanes__scroll--left'),
  right: page.locator('.SplitPanes__scroll--right'),
  divider: page.getByRole('separator', { name: text.resizePanes }),
  strip: page.getByRole('tablist', { name: text.sourceTabs }),
  tabs: page.getByRole('tab'),
  tab: (label: string) => page.getByRole('tab', { name: label, exact: true }),
  sources: page.locator('.SourceBlock'),
  sourcesColumn: page.locator('.SourcesColumn'),
  partsColumn: page.locator('.PartsColumn'),
  lead: page.locator('.PartsColumn .DirectionsLead'),
  part: (letter: string) => page.locator(`[data-part-section="${letter}"]`),
  heading: (letter: string) => page.locator(`[data-part-section="${letter}"] .PartSection__heading`),
  box: (letter: string) => page.locator(`#part-${letter}-box`),
  editor: (letter: string) => page.locator(`#part-${letter}`),
  pill: page.locator('.ExamFrame__foot .ExamFrame__zone--centre button'),
  next: page.getByRole('button', { name: text.next, exact: true }),
  back: page.getByRole('button', { name: text.back, exact: true }),
  menu: page.locator('.Navigator'),
  review: page.locator('.ReviewPage'),
  reviewCell: (letter: string) => page.locator(`.ReviewCard .QuestionCell[data-part="${letter}"]`),
});
type View = ReturnType<typeof view>;

async function open(page: Page, appUrl: string, viewport: Viewport = REFERENCE, sitting: SittingOptions = {}, clock: 'fixed' | 'installed' = 'fixed') {
  await page.setViewportSize(viewport);
  await seedSitting(page, sittingRecord({ id: ID, section: 'II', ...sitting }), EPOCH, clock);
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.Workspace, .ReviewPage').first()).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return view(page);
}
const stored = async (page: Page) => (await storedRecord(page, ID))!;
const plain = (doc: { paragraphs: { runs: { text: string }[] }[] }) => doc.paragraphs.map(p => p.runs.map(run => run.text).join('')).join('\n');
/** The stored response of `part`; writes are coalesced over 250 ms (ADR 0001 section 5), so poll. */
const savedText = (page: Page, part: string) => expect.poll(async () => plain((await stored(page)).attempt!.responses[part]), { timeout: 3_000 });
const right = (box: Box) => box.x + box.width;
const bottom = (box: Box) => box.y + box.height;
const close = (actual: number, expected: number, what: string, slack = SLACK) =>
  expect(Math.abs(actual - expected), `${what}: ${actual}, expected ${expected} ± ${slack}`).toBeLessThanOrEqual(slack);
const scrollOf = (locator: Locator) => locator.evaluate(element => ({ top: element.scrollTop, left: element.scrollLeft, height: element.scrollHeight, client: element.clientHeight }));
const setScroll = (locator: Locator, top: number) => locator.evaluate((element, value) => { element.scrollTop = value; element.dispatchEvent(new Event('scroll')); }, top);
/** The scroll offset once a wheel's smooth scroll has stopped: two reads 100 ms apart agree. */
async function settled(locator: Locator) {
  let last = -1;
  await expect.poll(async () => {
    const now = (await scrollOf(locator)).top;
    const same = now === last;
    last = now;
    return same;
  }, { intervals: [100] }).toBe(true);
  return last;
}
/** The content area of a scroll region (its box less the scrollbar gutter). */
const contentArea = (locator: Locator) => locator.evaluate(element => {
  const box = element.getBoundingClientRect();
  return { left: box.left, width: element.clientWidth, centre: box.left + element.clientWidth / 2 };
});
/**
 * Makes every left view taller than its pane, also a view a tab change draws later: a style rule applies the moment
 * the view is in the tree, before the workspace restores its offset. The page's CSP refuses a `<style>` element, so the
 * rule goes through the CSSOM into the app's own sheet, unlayered, which outranks the layered rules.
 */
async function tallSources(page: Page) {
  await page.evaluate(() => {
    const sheet = document.styleSheets[document.styleSheets.length - 1];
    sheet.insertRule('.SourcesColumn { padding-bottom: 2400px; }', sheet.cssRules.length);
  });
}
/** Moves the divider to `percent` by keyboard (DEC-39): Home is 30%, each Right five points. */
async function divideAt(v: View, percent: number) {
  await v.divider.focus();
  await v.divider.press('Home');
  for (let at = 30; at < percent; at += 5) await v.divider.press('ArrowRight');
  await expect(v.divider).toHaveAttribute('aria-valuenow', String(percent));
}

test.describe('the Section II workspace (#92, S8)', () => {
  test('the layout matches each point of the Section II ruling at 1920×1080', {
    tag: ['@DEC-54', '@DEC-55', '@DEC-56', '@DEC-57', '@DEC-58', '@DEC-59', '@DEC-61', '@DEC-38', '@DEC-20', '@UI-FRQ-12', '@UI-FRQ-13', '@UI-FRQ-14', '@UI-FRQ-16', '@UI-SPLIT-04', '@UI-FOOT-03'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await checkRequirement('DEC-54', async () => {
      // All Sources selected on entry, sources left, prompts and responses right, 50/50, panes scrolling on their own.
      await expect(v.tab(text.allSources)).toHaveAttribute('aria-selected', 'true');
      await expect(v.left.locator('.SourcesColumn')).toHaveCount(1);
      await expect(v.right.locator('.PartsColumn')).toHaveCount(1);
      await expect(v.divider).toHaveAttribute('aria-valuenow', '50');
      const [l, r] = [await measure(v.leftPane), await measure(v.rightPane)];
      close(l.width, r.width, 'left and right pane widths');
      expect(right(l)).toBeLessThanOrEqual((await measure(v.divider)).x + SLACK);
      for (const pane of [v.left, v.right]) expect(await pane.evaluate(element => getComputedStyle(element).overflowY)).toBe('auto');
      expect(await v.content.evaluate(element => getComputedStyle(element).overflow)).toBe('hidden');
    });
    await checkRequirement('UI-FRQ-12', async () => expect(right(await measure(v.leftPane))).toBeLessThan((await measure(v.rightPane)).x));
    await checkRequirement('UI-FRQ-16', async () => {
      await expect(v.divider).toHaveAttribute('aria-valuemin', '30');
      await expect(v.divider).toHaveAttribute('aria-valuemax', '70');
    });
    await expectBox(v.divider, 'UI-SPLIT-04');
    await checkRequirement('DEC-55', async () => {
      // A fixed strip above the left scroll region, outside it: All Sources, then one tab per source by number and title.
      await expect(v.tabs).toHaveText([text.allSources, ...SOURCES.map(source => source.name)]);
      expect(await v.strip.evaluate(strip => !!strip.closest('.SplitPanes__scroll'))).toBe(false);
      const [strip, scroller] = [await measure(v.strip), await measure(v.left)];
      expect(bottom(strip)).toBeLessThanOrEqual(scroller.y + SLACK);
      close(strip.x, (await measure(v.leftPane)).x, 'tab strip left edge');
      // All Sources stacks every source in package order.
      await expect(v.sources.locator('.SourceBlock__title')).toHaveText(SOURCES.map(source => source.name));
      await expect(page.locator('[role="tab"][aria-selected="true"]')).toHaveCount(1);
    });
    await checkRequirement('UI-FRQ-13', async () => expect(await v.tabs.count()).toBe(SOURCES.length + 1));
    await checkRequirement('DEC-20', async () => {
      // The brief directions lead sits above part A.
      expect(bottom(await measure(v.lead))).toBeLessThanOrEqual((await measure(v.heading('A'))).y);
    });
    await checkRequirement('DEC-56', async () => {
      // Each lettered prompt is followed by its own box: five in all, labelled, with a caption, a toolbar and 132 px.
      await expect(page.locator('.PartSection__heading')).toHaveText(LETTERS.map(part => t('partHeading', { part })));
      await expect(page.locator('.ResponseEditor')).toHaveCount(5);
      for (const [i, letter] of LETTERS.entries()) {
        await expect(v.editor(letter).locator('.ResponseEditor__label')).toHaveText(t('partResponse', { part: letter }));
        await expect(v.box(letter)).toHaveAttribute('aria-labelledby', `part-${letter}-label`);
        const [prompt, box] = [await measure(v.part(letter).locator('.PartSection__blocks').last()), await measure(v.box(letter))];
        expect(prompt.y + prompt.height, `part ${letter} prompt above its box`).toBeLessThanOrEqual(box.y);
        expect(box.height, `part ${letter} writing height`).toBeGreaterThanOrEqual(132);
        if (i) expect(box.y).toBeGreaterThan((await measure(v.box(LETTERS[i - 1]))).y);
      }
    });
    await checkRequirement('UI-FRQ-14', async () => expect(await page.locator('[contenteditable="true"]').count()).toBe(5));
    await checkRequirement('DEC-57', async () => {
      for (const letter of LETTERS) {
        const box = v.box(letter);
        await expect(box).toHaveAttribute('spellcheck', 'false');
        await expect(box).toHaveAttribute('autocorrect', 'off');
        await expect(box).toHaveAttribute('autocapitalize', 'off');
        await expect(v.editor(letter).getByRole('toolbar').getByRole('button')).toHaveCount(12);
        expect(await box.evaluate(element => getComputedStyle(element).whiteSpace)).toMatch(/^pre-wrap$|^break-spaces$/);
      }
      await expect(page.getByText(/\b(words?|characters?) (typed|used|left)\b/i)).toHaveCount(0);
    });
    await checkRequirement('DEC-58', async () => {
      for (const letter of LETTERS) {
        const caption = v.editor(letter).locator('.ResponseEditor__caption');
        await expect(caption).toHaveText(text.saveCaption);
        expect(bottom(await measure(caption))).toBeLessThanOrEqual((await measure(v.editor(letter).getByRole('toolbar'))).y + SLACK);
      }
    });
    await checkRequirement('DEC-59', async () => {
      await expect(v.pill).toHaveText('Part A of E');
      await expect(v.back).toHaveCount(0);
      await expect(v.next).toBeVisible();
      // No early end in S8.
      await expect(page.getByRole('button', { name: text.endSection })).toHaveCount(0);
    });
    await expectBox(v.pill, 'UI-FOOT-03');
    await checkRequirement('DEC-61', async () => {
      await expect(page.getByRole('button', { name: text.markForReview })).toHaveCount(0);
      await expect(page.locator('.QuestionBar')).toHaveCount(0);
    });
    await checkRequirement('DEC-38', async () => {
      for (const [column, pane] of [[v.sourcesColumn, v.left], [v.partsColumn, v.right]] as const) {
        const [box, area] = [await measure(column), await contentArea(pane)];
        close(box.width, Math.min(664, area.width - 64), 'column width');
        close(box.x + box.width / 2, area.centre, 'column centre');
      }
    });
    await shot('s8-all-sources-1920x1080', 'viewport');
  });

  test('each of six source tabs shows its source alone and keeps its own scroll position', {
    tag: ['@DEC-55', '@DEC-54', '@UI-FRQ-13'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await tallSources(page);
    await checkRequirement('DEC-55', async () => {
      await setScroll(v.left, 600);
      await v.tab(SOURCES[1].name).click();
      await expect(v.sources).toHaveCount(1);
      await expect(v.sources.locator('.SourceBlock__title')).toHaveText(SOURCES[1].name);
      const panel = page.getByRole('tabpanel', { name: SOURCES[1].name });
      await expect(panel).toHaveAttribute('id', 'workspace-split-panel');
      await expect(v.tab(SOURCES[1].name)).toHaveAttribute('aria-controls', 'workspace-split-panel');
      expect((await scrollOf(v.left)).top, 'a tab opened for the first time starts at the top').toBe(0);
      await setScroll(v.left, 300);
      await v.tab(SOURCES[4].name).click();
      await setScroll(v.left, 150);
      await v.tab(text.allSources).click();
      expect((await scrollOf(v.left)).top).toBe(600);
      await v.tab(SOURCES[1].name).click();
      expect((await scrollOf(v.left)).top).toBe(300);
      await v.tab(SOURCES[4].name).click();
      expect((await scrollOf(v.left)).top).toBe(150);
    });
    await checkRequirement('DEC-54', async () => {
      // The right pane keeps its place while the tabs change.
      await setScroll(v.right, 500);
      const before = (await scrollOf(v.right)).top;
      for (const source of SOURCES) await v.tab(source.name).click();
      expect((await scrollOf(v.right)).top).toBe(before);
    });
    for (const source of SOURCES) {
      await v.tab(source.name).click();
      await expect(v.sources).toHaveCount(1);
      await expect(page.locator(`.SourceBlock[data-source="${source.id}"]`)).toBeVisible();
    }
    await v.tab(SOURCES[0].name).click();
    await setScroll(v.left, 0);
    await setScroll(v.right, 0);
    await shot('s8-first-source-with-part-A-1920x1080', 'viewport');
  });

  test('table offsets and a mid-response caret survive source and part changes', { tag: ['@DEC-55'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, { width: 1280, height: 800 });
    await divideAt(v, 30);
    await checkRequirement('DEC-55', async () => {
      await v.next.click();
      await page.keyboard.type('abcdef');
      for (let i = 0; i < 3; i++) await page.keyboard.press('ArrowLeft');
      await v.tab(SOURCES[1].name).click();
      const table = v.left.locator('.Table__scroll').first();
      await table.evaluate(el => { el.scrollLeft = 120; });
      await expect.poll(async () => (await scrollOf(table)).left).toBe(120);
      await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => resolve())));
      await v.tab(text.allSources).click();
      expect((await scrollOf(table)).left).toBe(0);
      await v.tab(SOURCES[1].name).click();
      expect((await scrollOf(table)).left).toBe(120);
      await v.pill.click();
      await v.menu.locator('.QuestionCell[data-part="B"]').click();
      await page.keyboard.type('!');
      await expect(v.box('B')).toHaveText('abc!def');
    });
  });

  test('a scrolled log shares highlights but keeps separate offsets across tabs and review', {
    tag: ['@DEC-41', '@UI-FRQ-17', '@DEC-51', '@DEC-53', '@DEC-55'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl, { width: 1280, height: 800 }, {
      commands: [{ type: 'setPref', key: 'lineReader', value: true }],
    });
    await divideAt(v, 30);
    await v.next.click();
    await page.keyboard.type('ac');
    await page.keyboard.press('ArrowLeft');
    await v.tab(SOURCES[0].name).click();
    const log = v.left.locator('.Log__rows');
    const rows = log.locator('.Log__text');
    const [first, second] = await rows.allTextContents();
    const number = log.locator('.Log__n').first();
    await v.left.press('Tab');
    await expect(log).toBeFocused();
    const before = await measure(number);
    const initial = await measure(rows.first());
    const x = await log.evaluate(node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft; });
    await checkRequirement('UI-FRQ-17', async () => {
      expect(x).toBeGreaterThan(0);
      close(initial.x - (await measure(rows.first())).x, x, 'first row moves with the log');
      expect(await measure(number)).toEqual(before);
      await expect(number).toBeInViewport({ ratio: 1 });
      expect(await v.left.evaluate(node => node.scrollWidth <= node.clientWidth)).toBe(true);
      await expectNoHorizontalOverflow(page);
    });

    // Drag across rows from a word that was offscreen. The browser's own copy goes into the note.
    const word = 'placeholder';
    const point = (row: Locator, end: boolean) => row.evaluate((el, { word, end }) => {
      const node = el.firstChild as Text;
      const at = node.data.indexOf(word);
      const range = document.createRange();
      range.setStart(node, at);
      range.setEnd(node, at + word.length);
      const rect = range.getBoundingClientRect();
      return { x: end ? rect.right - 2 : rect.left + 2, y: rect.top + rect.height / 2 };
    }, { word, end });
    const start = await point(rows.first(), false), end = await point(rows.nth(1), true);
    const pieces = [first.slice(first.indexOf(word)), second.slice(0, second.indexOf(word) + word.length)];
    const note = page.getByRole('textbox', { name: text.note });
    await checkRequirement('DEC-53', async () => {
      await page.mouse.move(start.x, start.y);
      const band = v.leftPane.locator('.LineReader__band');
      await expect.poll(async () => Math.abs((await measure(band)).y + 33 - start.y)).toBeLessThanOrEqual(1);
      expect((await measure(band)).y).toBeLessThanOrEqual(before.y);
      expect(bottom(await measure(band))).toBeGreaterThanOrEqual(bottom(before));
    });
    await checkRequirement('DEC-41', async () => {
      await page.mouse.down();
      await page.mouse.move(end.x, end.y, { steps: 8 });
      await page.mouse.up();
      await expect.poll(() => page.evaluate(() => getSelection()!.toString().trim().split(/\n+/))).toEqual(pieces);
      await page.keyboard.press('Control+c');
      await page.locator('.ExamFrame__tool--annotate button').click();
      await expect(note).toBeFocused();
      await page.keyboard.press('Control+v');
      expect((await note.inputValue()).trim().split(/\n+/)).toEqual(pieces);
      await page.getByRole('button', { name: text.save, exact: true }).click();
      await expect(log.locator('.Log__n mark')).toHaveCount(0);
      await expect(rows.locator('mark')).toHaveText(pieces);
      expect((await scrollOf(log)).left).toBe(x);
    });
    await shot('s8-log-highlight-scrolled', 'viewport');
    await v.tab(SOURCES[1].name).click();
    await v.tab(text.allSources).click();
    await checkRequirement('DEC-51', async () => {
      await expect(rows.locator('mark')).toHaveText(pieces);
      expect((await scrollOf(log)).left).toBe(0);
    });
    await checkRequirement('DEC-55', async () => {
      await log.evaluate(node => { node.scrollLeft = 80; });
      await setScroll(v.left, 40);
      await v.tab(SOURCES[0].name).click();
      expect((await scrollOf(log)).left).toBe(x);
      await v.pill.click();
      await v.menu.getByRole('button', { name: text.goToReview }).click();
      await v.reviewCell('B').click();
      await expect(v.box('B')).toBeFocused();
      await page.keyboard.type('b');
      await expect(v.box('B')).toHaveText('abc');
      await expect(v.tab(SOURCES[0].name)).toHaveAttribute('aria-selected', 'true');
      expect((await scrollOf(log)).left).toBe(x);
      await expect(rows.locator('mark')).toHaveText(pieces);
      await v.tab(text.allSources).click();
      expect((await scrollOf(v.left)).top).toBe(40);
      expect((await scrollOf(log)).left).toBe(80);
    });
  });

  test('source and prompt highlights persist separately across tabs and Resume', {
    tag: ['@DEC-51', '@UI-FRQ-15'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    const source = v.left.locator('.SourceBlock__blocks').first();
    const prompt = v.part('A').locator('.PartSection__blocks').first();
    const note = page.getByRole('textbox', { name: text.note });
    await checkRequirement('UI-FRQ-15', async () => {
      for (const [block, label] of [[source, 'Source note'], [prompt, 'Prompt note']] as const) {
        await block.locator('[data-apcy-o]').first().evaluate(el => {
          const node = el.firstChild as Text;
          document.getSelection()!.setBaseAndExtent(node, 0, node, Math.min(5, node.length));
        });
        await page.locator('.ExamFrame__tool--annotate button').click();
        await note.fill(label);
        await expect(block.locator('[data-apcy-mark]').first()).toBeVisible();
        await page.getByRole('button', { name: text.save, exact: true }).click();
      }
    });
    await checkRequirement('DEC-51', async () => {
      await v.tab(SOURCES[0].name).click();
      await expect(source.locator('[data-apcy-mark]').first()).toBeVisible();
      await page.reload();
      await resumeFromHome(page, ID);
      for (const [block, label] of [[source, 'Source note'], [prompt, 'Prompt note']] as const) {
        await block.locator('[data-apcy-mark]').first().click();
        await expect(note).toHaveValue(label);
        await page.keyboard.press('Escape');
      }
      await shot('s8-saved-source-and-prompt', 'viewport');
    });
  });

  test('the tab strip is one Tab stop and Left, Right, Home and End select tabs', { tag: ['@DEC-55', '@DEC-10'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl);
    await checkRequirement('DEC-55', async () => {
      await v.tab(text.allSources).focus();
      await page.keyboard.press('ArrowRight');
      await expect(v.tab(SOURCES[0].name)).toBeFocused();
      await expect(v.tab(SOURCES[0].name)).toHaveAttribute('aria-selected', 'true');
      await page.keyboard.press('End');
      await expect(v.tab(SOURCES[5].name)).toHaveAttribute('aria-selected', 'true');
      await page.keyboard.press('ArrowRight');
      await expect(v.tab(text.allSources)).toHaveAttribute('aria-selected', 'true');
      await page.keyboard.press('ArrowLeft');
      await expect(v.tab(SOURCES[5].name)).toBeFocused();
      await page.keyboard.press('Home');
      await expect(v.tab(text.allSources)).toBeFocused();
      await expect(page.locator('[role="tab"][tabindex="0"]')).toHaveCount(1);
    });
    await checkRequirement('DEC-10', async () => {
      // Keyboard focus on a tab draws the ring.
      await expect(v.tab(text.allSources)).toHaveCSS('outline-style', 'solid');
    });
  });

  test('row numbers stay visible at every divider position and viewport', { tag: ['@DEC-41', '@UI-FRQ-17', '@UI-SPLIT-08', '@DEC-39'] }, async ({ page, appUrl, shot }) => {
    test.setTimeout(120_000);
    const v = await open(page, appUrl);
    // The log (S1) and the nine-column table (S2), each in its own tab and under All Sources.
    const cases = [[SOURCES[0].name, '.Log__rows', '.Log__n'], [SOURCES[1].name, '.Table__scroll', '.Table__n[data-n]'],
      [text.allSources, '.Table__scroll', '.Table__n[data-n]']] as const;
    for (const viewport of VIEWPORTS) {
      await page.setViewportSize(viewport);
      for (let percent = 30; percent <= 70; percent += 5) {
        await divideAt(v, percent);
        for (const [tab, wrapper, numbers] of cases) {
          await v.tab(tab).click();
          // Scroll each block to its far right: the numbers stay pinned at its left edge (DEC-41). The number cells
          // must lie inside both the pane and their own box, and read 1, 2, 3 ... in order.
          const found = await v.left.evaluate((pane, [wrap, cell]) => {
            const holder = pane.querySelector<HTMLElement>(wrap)!;
            holder.scrollLeft = 0;
            const start = holder.querySelector(cell)!.getBoundingClientRect().left;
            holder.scrollLeft = holder.scrollWidth;
            holder.scrollIntoView({ block: 'nearest' });
            const [area, box] = [pane.getBoundingClientRect(), holder.getBoundingClientRect()];
            const inner = { left: Math.max(area.left, box.left), right: Math.min(area.left + pane.clientWidth, box.right) };
            const cells = [...holder.querySelectorAll<HTMLElement>(cell)].map(element => {
              const own = element.getBoundingClientRect();
              return { left: own.left, right: own.right, width: own.width, inner, digits: getComputedStyle(element, '::before').content };
            });
            return { cells, start, travel: holder.scrollLeft, overflow: holder.scrollWidth - holder.clientWidth };
          }, [wrapper, numbers] as const);
          await checkRequirement('DEC-41', async () => {
            expect(found.cells.length, `${tab} row numbers`).toBeGreaterThan(0);
            if (percent === 30) expect(found.travel, `${tab} at ${name(viewport)}`).toBeGreaterThan(0);
            close(found.travel, found.overflow, 'full horizontal travel');
            found.cells.forEach((cell, i) => {
              const where = `${tab} row ${i + 1} at ${percent}% in ${name(viewport)}`;
              expect(cell.width, where).toBeGreaterThan(0);
              close(cell.left, found.start, where);
              expect(cell.left, where).toBeGreaterThanOrEqual(cell.inner.left - SLACK);
              expect(cell.right, where).toBeLessThanOrEqual(cell.inner.right + SLACK);
              expect(cell.digits, where).toBe(`"${i + 1}"`);
            });
          });
        }
      }
    }
    await page.setViewportSize(REFERENCE);
    await divideAt(v, 30);
    await shot('s8-row-numbers-narrow-pane', 'viewport');
  });

  test('both panes scroll on their own and the page never scrolls, at every viewport', { tag: ['@DEC-54', '@DEC-40', '@UI-SPLIT-05', '@UI-FRAME-05'] }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await tallSources(page);
    for (const viewport of VIEWPORTS) {
      await page.setViewportSize(viewport);
      await checkRequirement('UI-FRAME-05', async () => {
        const page_ = await page.evaluate(() => ({ height: document.documentElement.scrollHeight, client: document.documentElement.clientHeight }));
        expect(page_.height, `document height at ${name(viewport)}`).toBeLessThanOrEqual(page_.client);
        await expectNoHorizontalOverflow(page);
        const frame = await scrollOf(v.frame);
        expect(frame.height, `frame scroll height at ${name(viewport)}`).toBeLessThanOrEqual(frame.client);
        const content = await scrollOf(v.content);
        expect(content.height, `content band at ${name(viewport)}`).toBeLessThanOrEqual(content.client);
      });
      await checkRequirement('DEC-54', async () => {
        await setScroll(v.left, 0);
        await setScroll(v.right, 0);
        await v.left.hover();
        await page.mouse.wheel(0, 400);
        await expect.poll(async () => (await scrollOf(v.left)).top).toBeGreaterThan(0);
        // WebKit's smooth scroll can pause mid-way, so wait for the full 400 px (or the end of the pane) first.
        await expect.poll(async () => {
          const left = await scrollOf(v.left);
          return left.top - Math.min(400, left.height - left.client);
        }).toBe(0);
        const leftAt = await settled(v.left);
        expect((await scrollOf(v.right)).top, `right pane after scrolling the left at ${name(viewport)}`).toBe(0);
        await v.right.hover();
        await page.mouse.wheel(0, 300);
        await expect.poll(async () => (await scrollOf(v.right)).top).toBeGreaterThan(0);
        expect((await scrollOf(v.left)).top, `left pane after scrolling the right at ${name(viewport)}`).toBe(leftAt);
      });
    }
    for (const viewport of REQUIRED_VIEWPORTS) {
      await page.setViewportSize(viewport);
      await setScroll(v.left, 0);
      await setScroll(v.right, 0);
      await shot(`s8-viewport-${name(viewport)}`, 'viewport');
    }
  });

  test('typing in part C, moving away and reloading restores the text, and the navigator marks only content', {
    tag: ['@DEC-58', '@DEC-60', '@DEC-59', '@DEC-61', '@UI-FRQ-19', '@UI-NAV-09'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await v.box('C').click();
    await expect(v.pill).toHaveText('Part C of E');
    await page.keyboard.type('Rule 4 allows ');
    await page.keyboard.press('Control+b');
    await page.keyboard.type('telnet');
    await page.keyboard.press('Control+b');
    await page.keyboard.type('.');
    await checkRequirement('DEC-58', async () => savedText(page, 'C').toBe('Rule 4 allows telnet.'));
    // Whitespace alone is not an answer (DEC-60).
    await v.box('D').click();
    await page.keyboard.type('   ');
    await page.keyboard.press('Enter');
    await savedText(page, 'D').toBe('   \n');
    await v.pill.click();
    await checkRequirement('DEC-60', async () => {
      await expect(v.menu.locator('.Navigator__title')).toHaveText('Section II Parts');
      const cells = v.menu.locator('.QuestionCell');
      await expect(cells).toHaveText([...LETTERS]);
      for (const letter of LETTERS)
        await expect(v.menu.locator(`.QuestionCell[data-part="${letter}"]`)).toHaveClass(letter === 'C' ? /QuestionCell--answered/ : /QuestionCell--blank/);
    });
    await expectStyle(v.menu.locator('.QuestionCell[data-part="C"]'), 'background-color', 'UI-NAV-09');
    await checkRequirement('DEC-61', async () => {
      await expect(v.menu.locator('.Legend__caption')).toHaveText([text.legendCurrent, text.legendUnanswered]);
      await expect(v.menu.locator('.QuestionCell[data-part="D"]')).toHaveAttribute('aria-current', 'location');
      await expect(v.menu.locator('.QuestionCell__mark')).toHaveCount(0);
    });
    await shot('s8-parts-menu', v.menu);
    // Navigate away to the review page and reload there.
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await expect(v.review).toBeVisible();
    await expect.poll(async () => (await stored(page)).phase).toEqual({ kind: 'review', section: 'II' });
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(v.review).toBeVisible();
    await checkRequirement('DEC-58', async () => {
      await v.reviewCell('C').click();
      await expect(v.box('C')).toHaveText('Rule 4 allows telnet.');
      await expect(v.box('C').locator('strong')).toHaveText('telnet');
      await expect(v.pill).toHaveText('Part C of E');
      await expect(v.box('C')).toBeFocused();
    });
    await checkRequirement('UI-FRQ-19', async () => {
      // A reload straight from S8 keeps the text too.
      await page.keyboard.press('End');
      await page.keyboard.type(' It must be denied.');
      await page.reload();
      await resumeFromHome(page, ID);
      await expect(v.box('C')).toHaveText('Rule 4 allows telnet. It must be denied.');
      expect(plain((await stored(page)).attempt!.responses.C)).toBe('Rule 4 allows telnet. It must be denied.');
    });
  });

  test('Back and Next focus the adjacent editors, the menu jumps, and the right pane\'s scroll sets the current part', {
    tag: ['@DEC-59', '@DEC-13'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl);
    // A jump brings the heading to the pane's top, or as near as the scroll range allows (a late part may sit below the
    // top with the pane scrolled to its end).
    const headingAtTop = async (letter: string) => {
      const [heading, pane, own] = [await measure(v.heading(letter)), await measure(v.right), await scrollOf(v.right)];
      if (own.top + own.client >= own.height - 1) expect(heading.y, `part ${letter} below the top at the end`).toBeGreaterThanOrEqual(pane.y - 2);
      else close(heading.y, pane.y, `part ${letter} at the pane top`, 2);
    };
    await checkRequirement('DEC-59', async () => {
      await v.next.click();
      await expect(v.pill).toHaveText('Part B of E');
      await expect(v.box('B')).toBeFocused();
      await headingAtTop('B');
      const before = (await scrollOf(v.right)).top;
      await v.right.hover();
      await page.mouse.wheel(0, 1);
      await expect.poll(async () => (await scrollOf(v.right)).top).toBeGreaterThan(before);
      await expect(v.pill).toHaveText('Part B of E');
      await page.keyboard.type('b');
      await savedText(page, 'B').toBe('b');
      await v.next.click();
      await expect(v.box('C')).toBeFocused();
      await expect(v.pill).toHaveText('Part C of E');
      await v.back.click();
      await expect(v.box('B')).toBeFocused();
      await expect(v.pill).toHaveText('Part B of E');
    });
    await checkRequirement('DEC-59', async () => {
      // The menu jumps to a letter: its heading comes to the top and its editor takes focus, and the part stays current.
      await v.pill.click();
      await v.menu.locator('.QuestionCell[data-part="D"]').click();
      await expect(v.box('D')).toBeFocused();
      await expect(v.pill).toHaveText('Part D of E');
      await headingAtTop('D');
      await expect(v.pill).toHaveText('Part D of E');
    });
    await checkRequirement('DEC-59', async () => {
      // Scrolling the right pane: the last heading at or above its top; A at the top; E at the end of the range.
      await v.right.hover();
      await page.mouse.wheel(0, -100_000);
      await expect(v.pill).toHaveText('Part A of E');
      const pane = await measure(v.right);
      const target = (await measure(v.heading('C'))).y - pane.y + (await scrollOf(v.right)).top + 4;
      await page.mouse.wheel(0, target);
      await expect.poll(async () => (await scrollOf(v.right)).top).toBeGreaterThan(target - 8);
      await expect(v.pill).toHaveText(/Part [BC] of E/);
      const tops = await page.locator('.PartSection__heading').evaluateAll(headings => headings.map(heading => heading.getBoundingClientRect().top));
      const expected = 'ABCDE'[tops.reduce((index, top, i) => (top <= pane.y + 1 ? i : index), 0)];
      await expect(v.pill).toHaveText(`Part ${expected} of E`);
      await page.mouse.wheel(0, 100_000);
      await expect(v.pill).toHaveText('Part E of E');
    });
    await checkRequirement('DEC-59', async () => {
      // Next on E opens S9; Back from S9 returns to part E's editor (DEC-46).
      await v.next.click();
      await expect(v.review).toBeVisible();
      await v.back.click();
      await expect(v.box('E')).toBeFocused();
      await expect(v.pill).toHaveText('Part E of E');
    });
  });

  test('a long response grows its box and the pane scrolls to it', { tag: ['@DEC-56', '@DEC-57'] }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    const before = (await measure(v.box('A'))).height;
    await v.box('A').click();
    for (let line = 1; line <= 24; line++) {
      await page.keyboard.insertText(`${line}. Rule ${line} permits tcp/${1000 + line} from 10.0.${line}.0/24    to any; log it.`);
      if (line < 24) await page.keyboard.press('Enter');
    }
    await checkRequirement('DEC-56', async () => {
      const after = (await measure(v.box('A'))).height;
      expect(after).toBeGreaterThan(before + 300);
      // The box grows: it never scrolls inside itself.
      const own = await scrollOf(v.box('A'));
      expect(own.height).toBeLessThanOrEqual(own.client + SLACK);
    });
    await checkRequirement('DEC-57', async () => {
      // Whitespace kept as typed, in the reading face.
      await savedText(page, 'A').toContain('/24    to any');
      await expect(v.box('A')).toHaveCSS('font-family', /Noto Serif/);
    });
    await shot('s8-long-response', 'viewport');
  });

  test('each response box is its own: select-all, delete and undo touch one part only', { tag: ['@DEC-56', '@DEC-63', '@UI-KEY-16'] }, async ({ page, appUrl }) => {
    // A running page clock: undo groups edits by their time, which a fixed clock would merge into one step.
    const v = await open(page, appUrl, REFERENCE, {}, 'installed');
    await v.box('B').click();
    await page.keyboard.type('part b text');
    await v.box('C').click();
    await page.keyboard.type('part c text');
    // Edits less than 500 ms apart at one place are one undo step (ProseMirror history); keep the clear its own.
    await page.clock.runFor(1000);
    await checkRequirement('DEC-56', async () => {
      await page.keyboard.press('ControlOrMeta+a');
      await page.keyboard.press('Delete');
      await savedText(page, 'C').toBe('');
      expect(plain((await stored(page)).attempt!.responses.B)).toBe('part b text');
      await expect(v.box('B')).toHaveText('part b text');
    });
    await checkRequirement('UI-KEY-16', async () => {
      await page.keyboard.press('ControlOrMeta+z');
      await savedText(page, 'C').toBe('part c text');
      await v.box('B').click();
      await page.keyboard.press('End');
      await page.keyboard.press('ControlOrMeta+z');
      await savedText(page, 'B').toBe('');
      expect(plain((await stored(page)).attempt!.responses.C)).toBe('part c text');
    });
    await checkRequirement('DEC-56', async () => {
      // Tab leaves a box for its next stop instead of typing a tab character.
      await v.box('B').click();
      await page.keyboard.press('Tab');
      await expect(v.box('B')).not.toBeFocused();
      expect(plain((await stored(page)).attempt!.responses.B)).not.toContain('\t');
    });
  });

  test('editors keep native editing keys and the context menu; app shortcuts still reach the frame', {
    tag: ['@DEC-64', '@DEC-24', '@UI-KEY-05', '@DEC-63'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl);
    await v.box('B').click();
    await page.keyboard.type('alpha beta');
    await checkRequirement('DEC-64', async () => {
      // Arrow, Home and End keys edit in the box: no tab, divider or part changes.
      await page.keyboard.press('Home');
      await page.keyboard.press('ArrowRight');
      await page.keyboard.type('|');
      await page.keyboard.press('End');
      await savedText(page, 'B').toBe('a|lpha beta');
      await expect(v.tab(text.allSources)).toHaveAttribute('aria-selected', 'true');
      await expect(v.divider).toHaveAttribute('aria-valuenow', '50');
      await expect(v.pill).toHaveText('Part B of E');
    });
    await checkRequirement('DEC-63', async () => {
      const prevented = (selector: string) => page.locator(selector).first().evaluate(element => {
        const event = new MouseEvent('contextmenu', { bubbles: true, cancelable: true });
        element.dispatchEvent(event);
        return event.defaultPrevented;
      });
      expect(await prevented('#part-B-box')).toBe(false);
      expect(await prevented('#part-B-box p')).toBe(false);
      expect(await prevented('.SourceBlock')).toBe(true);
      expect(await prevented('.PartSection__heading')).toBe(true);
    });
    await checkRequirement('UI-KEY-05', async () => {
      // The timer shortcut works from inside a box and types nothing (DEC-24: focus stays in the response).
      const isMac = await page.evaluate(() => /Mac/.test(navigator.platform));
      await page.keyboard.press(isMac ? 'Meta+Alt+KeyT' : 'Control+Alt+KeyT');
      await expect(page.getByRole('button', { name: text.showTimer })).toBeVisible();
      await expect(v.box('B')).toBeFocused();
      await savedText(page, 'B').toBe('a|lpha beta');
    });
  });

  test('one Section II question accepts and saves a separate typed response for every part', {
    tag: ['@UI-FRQ-01'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl);
    await checkRequirement('UI-FRQ-01', async () => {
      await expect(page.locator('.Workspace')).toHaveCount(1);
      await expect(v.partsColumn).toHaveCount(1);
      await expect(v.partsColumn.locator('.PartSection__heading')).toHaveText(LETTERS.map(part => t('partHeading', { part })));
      await expect(v.partsColumn.getByRole('textbox')).toHaveCount(LETTERS.length);
      for (const letter of LETTERS) {
        const box = v.part(letter).getByRole('textbox', { name: t('partResponse', { part: letter }) });
        await expect(box).toBeEditable();
        await box.click();
        await page.keyboard.type(`response ${letter}`);
        await expect(box).toHaveText(`response ${letter}`);
      }
      await expect.poll(async () => {
        const { responses } = (await stored(page)).attempt!;
        return LETTERS.map(letter => plain(responses[letter]));
      }).toEqual(LETTERS.map(letter => `response ${letter}`));
    });
  });

  test('the next response does not cover the Part B picker labels', { tag: ['@UI-FRQ-08'] }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl, { width: 1366, height: 768 });
    await v.next.click();
    await v.editor('B').getByRole('button', { name: text.toolSymbols }).click();
    const picker = v.editor('B').getByRole('dialog', { name: text.symbolsTitle });
    await picker.getByRole('button', { name: 'Rightwards arrow', exact: true }).hover();
    await checkRequirement('UI-FRQ-08', async () => {
      for (const label of ['Rightwards arrow', 'U+2192']) {
        const span = picker.getByRole('status').getByText(label, { exact: true });
        await expect(span).toBeInViewport({ ratio: 1 });
        expect(await span.evaluate(node => {
          const rect = node.getBoundingClientRect();
          return node.contains(document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2));
        })).toBe(true);
      }
    });
    await shot('s8-part-b-picker', 'viewport');
  });

  test('tabbing back to a saved mark clears the sticky log gutter', {
    tag: ['@UI-FOCUS-01', '@DEC-10'],
  }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, { width: 960, height: 540 });
    await divideAt(v, 30);
    await v.tab(SOURCES[0].name).click();
    const log = v.left.locator('.Log__rows');
    const range = await log.locator('.Log__text').first().evaluate(row => {
      const selection = document.createRange();
      selection.setStart(row.firstChild!, 1);
      selection.setEnd(row.firstChild!, 6);
      const rect = selection.getBoundingClientRect();
      return { left: rect.left + 1, right: rect.right - 1, y: rect.y + rect.height / 2, words: selection.toString() };
    });
    await page.mouse.move(range.left, range.y);
    await page.mouse.down();
    await page.mouse.move(range.right, range.y, { steps: 8 });
    await page.mouse.up();
    await page.keyboard.press('Control+h');
    await page.getByRole('button', { name: text.save, exact: true }).click();
    const mark = log.locator('mark').first();
    await expect(mark).toHaveText(range.words);
    await log.focus();
    await log.evaluate(node => { node.scrollLeft = node.scrollWidth; });
    await expect(mark).not.toBeInViewport();
    await page.keyboard.press('Tab');
    await checkRequirement('UI-FOCUS-01', async () => {
      await expect(mark).toBeFocused();
      const gutter = await measure(log.locator('.Log__n').first());
      await expect.poll(async () => (await measure(mark)).x - gutter.x - gutter.width).toBeGreaterThanOrEqual(3);
      // WebKitGTK can leave the ring flush with the scrollport, underneath the sticky number.
      // Recreate that position without relying on the engine's own focus scrolling.
      await log.focus();
      await mark.evaluate(node => {
        const scroller = node.closest<HTMLElement>('.Log__rows')!;
        scroller.scrollLeft += node.getBoundingClientRect().left - scroller.getBoundingClientRect().left - scroller.clientLeft - 3;
      });
      expect((await measure(mark)).x).toBeLessThan(gutter.x + gutter.width);
      await mark.evaluate(node => node.focus({ preventScroll: true }));
      await expect(mark).toBeFocused();
      await expect.poll(async () => (await measure(mark)).x - gutter.x - gutter.width).toBeGreaterThanOrEqual(3);
    });
  });

  test('the special-character picker inserts into part A in the Section II workspace', {
    tag: ['@UI-FRQ-08'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await checkRequirement('UI-FRQ-08', async () => {
      await v.box('A').click();
      await page.keyboard.type('AB');
      await page.keyboard.press('ArrowLeft');
      await v.editor('A').getByRole('button', { name: text.toolSymbols }).click();
      const picker = v.editor('A').getByRole('dialog', { name: text.symbolsTitle });
      const category = picker.getByRole('combobox');
      const arrow = picker.getByRole('button', { name: 'Rightwards arrow', exact: true });
      for (const group of ['all', 'arrows']) {
        if (group === 'arrows') await category.selectOption(group);
        await expect(category).toHaveValue(group);
        await arrow.hover();
        await expect(picker.getByRole('status')).toContainText('Rightwards arrow');
        await expect(picker.getByRole('status')).toContainText('U+2192');
        await expect(picker).toBeInViewport({ ratio: 1 });
        await shot(`s8-special-characters-${group}`, 'viewport');
      }
      await arrow.click();
      await expect(picker).toHaveCount(0);
      await expect(v.box('A')).toBeFocused();
      await savedText(page, 'A').toBe('A→B');
    });
  });

  test('nothing from the answers data is loaded or drawn during Section II', { tag: ['@UI-FRQ-01', '@DEC-54'] }, async ({ page, appUrl }) => {
    const requested: string[] = [];
    page.on('request', request => requested.push(request.url()));
    const v = await open(page, appUrl);
    const answers = JSON.parse(readFileSync(join(repoRoot, 'exams/fixtures/fx-full/package.json'), 'utf8')).answers;
    const strings = new Set<string>();
    const collect = (value: unknown) => {
      if (typeof value === 'string') { if (value.length > 12) strings.add(value); }
      else if (Array.isArray(value)) value.forEach(collect);
      else if (value && typeof value === 'object') Object.values(value).forEach(collect);
    };
    collect(answers.scoring);
    collect(answers.explanations);
    expect(strings.size).toBeGreaterThan(20);
    const check = async () => {
      expect(requested.filter(url => /answers/.test(url)), 'answer files requested').toEqual([]);
      const keys = await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA: Record<string, unknown> }).APCY_DATA));
      expect(keys.filter(key => key.endsWith('/answers'))).toEqual([]);
      const html = await page.evaluate(() => document.documentElement.outerHTML);
      for (const value of strings) expect(html.includes(value), `answer text in the DOM: ${value}`).toBe(false);
    };
    // Keep this negative check in the UI-FRQ-01 selection. Only the typing test records that requirement.
    await check();
    await v.pill.click();
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await expect(v.review).toBeVisible();
    await check();
  });

  test('response input is committed before the clock ends Section II', { tag: ['@DEC-58', '@UI-TIMER-20', '@UI-FRQ-19'] }, async ({ page, appUrl }) => {
    await page.setViewportSize(REFERENCE);
    await seedSitting(page, sittingRecord({ id: ID, section: 'II' }), EPOCH, 'installed');
    await page.goto(appUrl);
    await resumeFromHome(page, ID);
    const v = view(page);
    await expect(page.locator('.Workspace')).toBeVisible();
    const deadline = (await stored(page)).attempt!.sections.II.timer as { deadline: number };
    await v.box('A').click();
    await page.keyboard.type('before ');
    await page.clock.pauseAt(deadline.deadline - 1000);
    await page.clock.runFor(250);
    await page.keyboard.type('the deadline');
    await checkRequirement('UI-FRQ-19', async () => {
      await page.clock.runFor(1250);
      await expect.poll(async () => (await stored(page)).phase.kind).toBe('finished');
      const record = await stored(page);
      expect(plain(record.attempt!.responses.A)).toBe('before the deadline');
      expect(record.attempt!.sections.II).toMatchObject({ status: 'ended', endedBy: 'timeUp' });
    });
  });
});

test.describe('part identity across editing, reading and review (#92)', () => {
  const laptop = { width: 1366, height: 768 };
  const menuCell = (v: View, part: string) => v.menu.locator(`.QuestionCell[data-part="${part}"]`);
  const tool = (v: View, part: string, fn: string) => v.editor(part).locator(`[data-function="${fn}"]`);
  async function readPart(page: Page, v: View, delta: number, part: string) {
    await v.right.hover();
    await page.mouse.wheel(0, delta);
    await expect(v.pill).toHaveText(`Part ${part} of E`);
    await settled(v.right);
  }

  const answer = 'Keep this answer.';
  async function selectAnswer(page: Page, appUrl: string, clock: 'fixed' | 'installed' = 'fixed') {
    const v = await open(page, appUrl, laptop, {}, clock);
    await v.next.click();
    await expect(v.box('B')).toBeFocused();
    await page.keyboard.insertText(answer);
    await page.keyboard.press(await pagePlatform(page) === 'mac' ? 'Meta+a' : 'Control+a');
    expect(await page.evaluate(() => String(getSelection()).trimEnd())).toBe(answer);
    return v;
  }

  async function checkReload(page: Page, v: View, expected = answer) {
    await expect(v.box('B')).toHaveText(expected);
    await savedText(page, 'B').toBe(expected);
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(v.pill).toHaveText('Part B of E');
    await expect(v.box('B')).toHaveText(expected);
  }

  for (const source of ['Bold', 'part menu', 'More']) {
    test(`Shortcuts returns to ${source} without moving focus to the selected answer`, { tag: ['@DEC-17', '@DEC-58'] }, async ({ page, appUrl }) => {
      const v = await selectAnswer(page, appUrl);
      const bold = tool(v, 'B', 'bold');
      const more = page.locator('.ExamFrame__tool--more .ToolButton');
      const target = source === 'Bold' ? bold : source === 'More' ? more : v.pill;
      if (source === 'More') {
        await more.press('Enter');
        await expect(page.getByRole('menu')).toBeVisible();
      } else {
        await page.keyboard.press('Control+Comma');
        await page.keyboard.press(source === 'Bold' ? 'KeyK' : 'KeyG');
        await expect(source === 'Bold' ? bold : menuCell(v, 'B')).toBeFocused();
      }
      await checkRequirement('DEC-17', async () => {
        await page.keyboard.press('F1');
        const dialog = page.getByRole('dialog', { name: text.shortcutsTitle });
        await expect(dialog).toBeVisible();
        // A reading selection in Shortcuts must not replace the editor's stored selection.
        if (source === 'Bold') await dialog.locator('.Dialog__body').evaluate(body => getSelection()!.selectAllChildren(body));
        await page.keyboard.press('Escape');
        await expect(dialog).toHaveCount(0);
        await expect(target).toBeFocused();
        await page.keyboard.press('Space');
        if (source === 'Bold') {
          await expect(v.box('B').locator('strong')).toHaveText(answer);
          await page.keyboard.press('Escape');
          await expect(v.box('B')).toBeFocused();
          expect(await page.evaluate(() => String(getSelection()).trimEnd())).toBe(answer);
        } else {
          await expect(source === 'More' ? page.getByRole('menu') : v.menu).toBeVisible();
        }
      });
      await checkRequirement('DEC-58', () => checkReload(page, v));
      if (source === 'Bold') await expect(v.box('B').locator('strong')).toHaveText(answer);
    });
  }

  for (const route of ['Back', 'review']) {
    test(`a fresh prefix immediately after ${route} reaches the destination editor`, { tag: ['@DEC-64', '@DEC-58'] }, async ({ page, appUrl }) => {
      const v = await selectAnswer(page, appUrl, 'installed');
      await v.next.click();
      await expect(v.box('C')).toBeFocused();
      if (route === 'Back') await v.back.focus();
      else {
        await v.pill.click();
        await v.menu.getByRole('button', { name: text.goToReview }).click();
        await v.reviewCell('B').focus();
      }
      // Let the navigation focus B, but hold the next animation frame until the prefix has arrived.
      await page.clock.pauseAt(EPOCH + 60_000);
      await checkRequirement('DEC-64', async () => {
        await page.keyboard.press('Enter');
        await expect(v.box('B')).toBeFocused();
        await page.keyboard.press('Control+Comma');
        // Back used to cancel the prefix after paint. A remounted editor must also be ready before paint.
        if (route === 'Back') await page.clock.runFor(150);
        await page.keyboard.press('KeyK');
        await expect(tool(v, 'B', 'bold')).toBeFocused();
      });
      await page.clock.resume();
      await checkRequirement('DEC-58', () => checkReload(page, v));
    });
  }

  test('a part change without a focus change cancels the previous prefix', { tag: ['@DEC-64'] }, async ({ page, appUrl }) => {
    const v = await selectAnswer(page, appUrl);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Control+Comma');
    await readPart(page, v, -100, 'A');
    await checkRequirement('DEC-64', async () => {
      await expect(v.box('B')).toBeFocused();
      await page.keyboard.press('KeyK');
      await checkReload(page, v, answer + 'k');
    });
  });

  for (const platform of ['standard', 'mac'] as const) {
    test(`${platform} held editor shortcuts format once and never become typing on modifier release`, {
      tag: ['@UI-KEY-14', '@UI-KEY-15', '@UI-KEY-16', '@DEC-58'],
    }, async ({ page, appUrl }) => {
      await reportPlatform(page, platform === 'mac' ? 'MacIntel' : 'Win32');
      const v = await selectAnswer(page, appUrl);
      for (const fn of ['bold', 'italic', 'underline', 'superscript', 'subscript', 'undo', 'redo'] as const) {
        const action = keyAction(fn);
        const chord = action[platform][0];
        await checkRequirement(action.requirement, async () => {
          await holdShortcut(page, chord.code, modifiersOf(chord));
          const active = fn === 'undo' ? 'superscript' : fn === 'redo' ? 'subscript' : fn;
          await expect(tool(v, 'B', active)).toHaveAttribute('aria-pressed', 'true');
          await expect(v.box('B')).toHaveText(answer);
        });
      }
      await expect.poll(async () => (await stored(page)).attempt!.responses.B.paragraphs[0].runs)
        .toEqual([{ text: answer, marks: ['bold', 'italic', 'underline', 'subscript'] }]);
      await checkRequirement('DEC-58', () => checkReload(page, v));
      await expect(v.box('B').locator('sub')).toHaveText(answer);
    });
  }

  test('held keys survive window blur and a fresh press recovers from a lost keyup', { tag: ['@DEC-64', '@UI-KEY-14'] }, async ({ page, appUrl }) => {
    await page.addInitScript(() => {
      window.addEventListener('keyup', event => {
        if (event.code === 'KeyB') event.stopImmediatePropagation();
      }, true);
    });
    const v = await selectAnswer(page, appUrl);
    await page.keyboard.down('Control');
    await page.keyboard.down('KeyB');
    await page.keyboard.up('Control');
    await page.keyboard.press('Control+Comma');
    await page.keyboard.down('KeyQ');
    await page.evaluate(() => {
      window.dispatchEvent(new FocusEvent('blur'));
      window.dispatchEvent(new FocusEvent('focus'));
    });
    await checkRequirement('DEC-64', async () => {
      await page.keyboard.down('KeyQ');
      await page.keyboard.up('KeyQ');
      await page.keyboard.down('KeyB');
      await page.keyboard.up('KeyB');
      await expect(v.box('B')).toHaveText(answer);
    });
    await checkRequirement('UI-KEY-14', async () => {
      await page.keyboard.press('ArrowRight');
      await page.keyboard.down('KeyB');
      await page.keyboard.down('KeyB');
      await page.keyboard.up('KeyB');
      await checkReload(page, v, answer + 'bb');
    });
  });

  test('held fallback keys preserve the answer and the toolbar can toggle the reader', { tag: ['@DEC-64', '@UI-KEY-11'] }, async ({ page, appUrl }) => {
    const v = await selectAnswer(page, appUrl);
    await checkRequirement('DEC-64', async () => {
      for (const code of ['KeyR', 'KeyQ']) {
        await page.keyboard.press('Control+Comma');
        await page.keyboard.down(code);
        await page.keyboard.down(code);
        await page.keyboard.up(code);
        await expect(v.box('B')).toHaveText(answer);
      }
      await expect(tool(v, 'B', 'bold')).toHaveAttribute('aria-pressed', 'true');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyK');
      await expect(tool(v, 'B', 'bold')).toBeFocused();
    });
    await checkRequirement('UI-KEY-11', async () => {
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyL');
      await expect(page.locator('.LineReader')).toHaveCount(1);
      await page.keyboard.press('ControlOrMeta+l');
      await expect(page.locator('.LineReader')).toHaveCount(0);
    });
    await savedText(page, 'B').toBe(answer);
  });

  test('a jump from C reveals the selected end of a long response in B', { tag: ['@DEC-55', '@DEC-60'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.next.click();
    const prefix = 'Example sentence with some words. '.repeat(110);
    await page.keyboard.insertText(prefix + 'final');
    for (let i = 0; i < 5; i++) await page.keyboard.press('Shift+ArrowLeft');
    for (const route of ['back', 'review']) {
      await v.next.click();
      if (route === 'back') await v.back.click();
      else {
        await v.pill.click();
        await v.menu.getByRole('button', { name: text.goToReview }).click();
        await v.reviewCell('B').click();
      }
      await expect(v.box('B')).toBeFocused();
      await settled(v.right);
      await checkRequirement('DEC-55', async () => {
        const selected = await v.right.evaluate(pane => {
          const range = window.getSelection()!.getRangeAt(0);
          const bounds = pane.getBoundingClientRect();
          const rect = range.getBoundingClientRect();
          return { text: range.toString(), visible: rect.top >= bounds.top && rect.bottom <= bounds.bottom };
        });
        expect(selected).toEqual({ text: 'final', visible: true });
      });
    }
    await checkRequirement('DEC-60', async () => {
      await page.keyboard.type('X');
      await savedText(page, 'B').toBe(prefix + 'X');
    });
  });

  test('navigation shortcuts commit input and focus the requested part', { tag: ['@UI-KEY-01', '@UI-KEY-03'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.box('A').click();
    await page.keyboard.type('first');
    await checkRequirement('UI-KEY-01', async () => {
      await page.keyboard.press('Control+Alt+x');
      await expect(v.box('B')).toBeFocused();
      await page.keyboard.type('second');
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyB');
      await expect(v.box('A')).toBeFocused();
      await savedText(page, 'A').toBe('first');
      await savedText(page, 'B').toBe('second');
    });
    await checkRequirement('UI-KEY-03', async () => {
      await page.keyboard.press('Control+Comma');
      await page.keyboard.press('KeyG');
      await expect(menuCell(v, 'A')).toBeFocused();
      await page.keyboard.press('ArrowRight');
      await page.keyboard.press('Enter');
      await expect(v.box('B')).toBeFocused();
    });
  });

  test('clicking B’s toolbar directs formatting and typing to B while A had focus', { tag: ['@DEC-56', '@DEC-59'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.box('A').click();
    await page.keyboard.type('first');
    await readPart(page, v, 570, 'B');
    await expect(v.box('A')).toBeFocused();
    await tool(v, 'B', 'bold').click();
    await expect(v.box('B')).toBeFocused();
    await page.keyboard.type('second');
    await savedText(page, 'B').toBe('second');
    const { responses } = (await stored(page)).attempt!;
    expect(responses.A.paragraphs[0].runs).toEqual([{ text: 'first', marks: [] }]);
    expect(responses.B.paragraphs[0].runs).toEqual([{ text: 'second', marks: ['bold'] }]);
  });

  test('clicking or typing in a still-focused box reclaims the current part after reading', { tag: ['@DEC-59'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.next.click();
    await page.keyboard.type('my B');
    await readPart(page, v, -100, 'A');
    await expect(v.box('B')).toBeFocused();
    await v.box('B').click();
    await expect(v.pill).toHaveText('Part B of E');
    await page.keyboard.press('End');
    await readPart(page, v, -100, 'A');
    await page.keyboard.type('++');
    await savedText(page, 'B').toBe('my B++');
    const record = await stored(page);
    expect(record.phase).toMatchObject({ index: 1 });
    expect(record.attempt!.sections.II.index).toBe(1);
    await v.next.click();
    await expect(v.box('C')).toBeFocused();
  });

  test('paste permission arriving after Next changes neither the previous response nor focus', { tag: ['@DEC-63', '@DEC-59'] }, async ({ page, appUrl }) => {
    await page.addInitScript(() => {
      Object.defineProperty(navigator, 'clipboard', { value: {
        readText: () => new Promise<string>(resolve => {
          window.addEventListener('allow-paste', () => resolve('late'), { once: true });
          document.body.dataset.pastePending = 'true';
        }),
      } });
    });
    const v = await open(page, appUrl, laptop);
    await v.box('A').click();
    await page.keyboard.type('old');
    await tool(v, 'A', 'paste').click();
    await expect(page.locator('body')).toHaveAttribute('data-paste-pending', 'true');
    await v.next.click();
    await page.keyboard.type('new');
    await page.evaluate(() => window.dispatchEvent(new Event('allow-paste')));
    await page.keyboard.type('!');
    await expect(v.box('B')).toBeFocused();
    await savedText(page, 'B').toBe('new!');
    expect(plain((await stored(page)).attempt!.responses.A)).toBe('old');
    await expect(v.box('A')).toHaveText('old');
  });

  test('the parts menu keeps Tab clear of the editor it covers and Escape returns to the pill', { tag: ['@DEC-43', '@DEC-59'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, { width: 960, height: 540 });
    await v.pill.press('Enter');
    await page.keyboard.press('End');
    await page.keyboard.press('Enter');
    await page.keyboard.type('five');
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    await expect(menuCell(v, 'E')).toBeFocused();
    await expect(v.content).toHaveAttribute('inert', '');
    for (const key of ['Shift+Tab', 'Tab']) {
      for (let i = 0; i < 3; i++) {
        await page.keyboard.press(key);
        await expect(v.menu.locator(':focus')).toHaveCount(1);
      }
      await expect(menuCell(v, 'E')).toBeFocused();
    }
    await page.keyboard.type('x');
    await expect(v.box('E')).toHaveText('five');
    await page.keyboard.press('Escape');
    await expect(v.menu).toHaveCount(0);
    await expect(v.pill).toBeFocused();
  });

  test('a review letter restores the caret and pane position inside a long response', { tag: ['@DEC-55', '@DEC-60'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.pill.click();
    await menuCell(v, 'D').click();
    const prefix = 'First line. '.repeat(250);
    await page.keyboard.insertText(prefix);
    await page.keyboard.press('Enter');
    await page.keyboard.type('alpha beta');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    const before = await settled(v.right);
    expect((await measure(v.box('D'))).y).toBeLessThan((await measure(v.right)).y);
    await v.pill.click();
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await v.reviewCell('D').press('Enter');
    await expect(v.box('D')).toBeFocused();
    close(await settled(v.right), before, 'right pane after review');
    await page.keyboard.type('|');
    await savedText(page, 'D').toBe(prefix + '\nalpha be|ta');
  });

  test('a reload reveals the saved part and its answer', { tag: ['@DEC-58', '@DEC-59'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl, laptop);
    await v.pill.click();
    await menuCell(v, 'D').click();
    await page.keyboard.type('saved');
    await page.reload();
    await resumeFromHome(page, ID);
    await expect(v.pill).toHaveText('Part D of E');
    await expect(v.box('D')).toHaveText('saved');
    await page.evaluate(() => document.fonts.ready);
    await expect(v.box('D')).toBeInViewport();
    await expect(v.heading('D')).toBeInViewport();
  });

  test('narrowing the split keeps the selected source tab in view', { tag: ['@DEC-55'] }, async ({ page, appUrl }) => {
    const v = await open(page, appUrl);
    await v.tabs.first().press('End');
    const last = v.tabs.last();
    await expect(last).toHaveAttribute('aria-selected', 'true');
    await divideAt(v, 30);
    await checkRequirement('DEC-55', async () => {
      await expect(last).toBeInViewport({ ratio: 0.99 });
    });
    await expect(v.divider).toBeFocused();
  });

  test('restored response key order cannot reorder parts, answers or jump destinations', { tag: ['@DEC-59', '@DEC-60'] }, async ({ page, appUrl }) => {
    const record = sittingRecord({ id: ID, section: 'II' });
    record.attempt!.responses = Object.fromEntries(Object.entries(record.attempt!.responses).reverse());
    await seedSitting(page, record);
    await page.goto(appUrl);
    await resumeFromHome(page, ID);
    const v = view(page);
    await expect(v.pill).toHaveText('Part A of E');
    await v.next.click();
    await expect(v.box('B')).toBeFocused();
    await page.keyboard.type('for B');
    await savedText(page, 'B').toBe('for B');
    await v.pill.click();
    await expect(v.menu.locator('.QuestionCell')).toHaveText([...LETTERS]);
    await expect(menuCell(v, 'B')).toHaveAttribute('aria-current', 'location');
    await menuCell(v, 'D').click();
    await expect(v.box('D')).toBeFocused();
    await expect(v.pill).toHaveText('Part D of E');
    await v.pill.click();
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await expect(v.review.locator('.QuestionCell')).toHaveText([...LETTERS]);
    await expect(v.reviewCell('B')).toHaveClass(/QuestionCell--answered/);
    await expect(v.reviewCell('D')).toHaveClass(/QuestionCell--blank/);
    await v.reviewCell('B').click();
    await expect(v.box('B')).toBeFocused();
    await expect(v.pill).toHaveText('Part B of E');
    await v.back.click();
    await expect(v.box('A')).toBeFocused();
  });
});

test.describe('the Section II review page (#92, S9)', () => {
  test('S9 lists the five letters, flags only empty parts and returns to a part\'s editor', {
    tag: ['@DEC-60', '@DEC-61', '@DEC-44', '@DEC-46', '@UI-REVIEW-02', '@DEC-54', '@DEC-55'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    for (const letter of ['A', 'B', 'D', 'E']) {
      await v.box(letter).click();
      await page.keyboard.type(`answer ${letter}`);
    }
    // DEC-54, DEC-55: the tab and its position survive the review page.
    await tallSources(page);
    await v.tab(SOURCES[2].name).click();
    await setScroll(v.left, 420);
    await v.pill.click();
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await expect(v.review).toBeVisible();
    await checkRequirement('DEC-60', async () => {
      await expect(v.review.locator('.ReviewCard__title')).toHaveText('Section II Parts');
      await expect(v.review.locator('.QuestionCell')).toHaveText([...LETTERS]);
      for (const letter of LETTERS)
        await expect(v.reviewCell(letter)).toHaveClass(letter === 'C' ? /QuestionCell--blank/ : /QuestionCell--answered/);
      expect((await stored(page)).attempt!.sections.II.status).toBe('running');
    });
    await checkRequirement('DEC-44', async () => {
      await expect(v.review.locator('.ReviewPage__title')).toHaveText(text.reviewTitle);
      await expect(v.review.locator('.ReviewPage__guidance')).toHaveText('Check for any parts you left blank. Choose a letter to return to that part.');
    });
    await expectStyle(v.review.locator('.ReviewPage__title'), 'font-size', 'UI-REVIEW-02');
    await checkRequirement('DEC-61', async () => {
      await expect(v.review.locator('.Legend__caption')).toHaveText([text.legendUnanswered]);
    });
    await checkRequirement('DEC-46', async () => {
      await expect(v.pill).toHaveCount(0);
      await expect(v.back).toBeVisible();
      await expect(v.next).toBeVisible();
    });
    await shot('s9-review', 'viewport');
    await checkRequirement('DEC-60', async () => {
      await v.reviewCell('C').click();
      await expect(v.box('C')).toBeFocused();
      await expect(v.pill).toHaveText('Part C of E');
    });
    await checkRequirement('DEC-55', async () => {
      await expect(v.tab(SOURCES[2].name)).toHaveAttribute('aria-selected', 'true');
      expect((await scrollOf(v.left)).top).toBe(420);
    });
  });

  test('S9 Next opens the early-end confirmation; End Section after the acknowledgment ends the exam', {
    tag: ['@DEC-25', '@DEC-60', '@UI-DLG-09', '@UI-DEV-02', '@R10'],
  }, async ({ page, appUrl, shot }) => {
    const v = await open(page, appUrl);
    await v.box('A').click();
    await page.keyboard.type('kept at the end');
    await v.pill.click();
    await v.menu.getByRole('button', { name: text.goToReview }).click();
    await v.next.click();
    const dialog = page.getByRole('dialog');
    const end = dialog.getByRole('button', { name: text.endSection });
    await checkRequirement('DEC-25', async () => {
      await expect(dialog).toContainText(t('earlyEndTitle', { section: text.sectionII }));
      await expect(dialog).toContainText(t('earlyEndBodyTimedII', { section: text.sectionII }));
      await expect(dialog).toContainText(text.earlyEndLockII);
      await expect(end).toHaveAttribute('aria-disabled', 'true');
      await page.keyboard.press('Escape');
      await expect(dialog).toHaveCount(0);
      await expect(v.next).toBeFocused();
      expect((await stored(page)).phase).toEqual({ kind: 'review', section: 'II' });
    });
    await checkRequirement('UI-DEV-02', async () => {
      expect((await stored(page)).attempt!.options.allowEarlyEnd).toBe(true);
      await expect(v.review).toBeVisible();
      await v.next.click();
      await checkRequirement('R10', async () => {
        await expect(dialog).toContainText(t('earlyEndTitle', { section: text.sectionII }));
        await expect(dialog.getByRole('checkbox')).not.toBeChecked();
        await expect(end).toBeDisabled();
        await shot('s9-early-end', 'viewport');
        await dialog.getByRole('checkbox').check();
        await expect(end).toBeEnabled();
        expect((await stored(page)).phase).toEqual({ kind: 'review', section: 'II' });
      });
      await checkRequirement('UI-DLG-09', async () => {
        await end.click();
        await expect.poll(async () => (await stored(page)).phase.kind).toBe('finished');
        const record = await stored(page);
        expect(record.attempt!.sections.II).toMatchObject({ status: 'ended', endedBy: 'student' });
        expect(plain(record.attempt!.responses.A)).toBe('kept at the end');
        await expect(page.locator('.Completion__heading')).toBeFocused();
        await expect(page.locator('#completion-status')).toHaveText(text.completionSaved);
      });
    });
    await shot('completion-early-end', 'viewport');
  });

  test('strict timing has no S9 Next', { tag: ['@DEC-25'] }, async ({ page, appUrl }) => {
    // Practice mode off: Section I runs to its deadline, then Skip Break opens Section II (R17).
    let now = EPOCH;
    const engine = createEngine({ clock: { now: () => now }, newId: () => ID, getQuestions: exam => (exam === PACK.exam ? PACK : undefined) });
    const send = (command: Command) => { const result = engine.dispatch(command); if (!result.ok) throw new Error(`${command.type}: ${result.reason}`); };
    send({ type: 'openSetup', examId: PACK.exam });
    send({ type: 'startAttempt', studentName: 'Robin', options: { timing: 'standard', allowEarlyEnd: false, breakMinutes: 10, clockOnExit: 'runs' } });
    send({ type: 'beginSection' });
    now += PACK.section1.minutes * 60_000;
    send({ type: 'tick' });
    send({ type: 'skipBreak' });
    send({ type: 'openReview' });
    await page.setViewportSize(REFERENCE);
    await seedSitting(page, engine.snapshot(), now);
    await page.goto(appUrl);
    await resumeFromHome(page, ID);
    const v = view(page);
    await checkRequirement('DEC-25', async () => {
      await expect(v.review).toBeVisible();
      await expect(v.next).toHaveCount(0);
      await expect(v.back).toBeVisible();
    });
  });
});
