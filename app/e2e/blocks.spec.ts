import type { Locator, Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { checkRequirement, expectBox, expectNoHorizontalOverflow, expectStyle, measure } from './harness.ts';
import { decodePng } from './support/png.ts';
import { repoRoot } from './support/paths.ts';
import { REQUIRED_VIEWPORTS, VIEWPORTS } from './viewports.ts';
import { examScopes, hostileScopes } from '../src/gallery/block-scopes.ts';
import { planBlocks, planText } from '../src/render/plan.ts';
import { blockGalleryText } from '../src/text/block-gallery.ts';

/**
 * The content renderer of #77 on its development page (dist/gallery-blocks.html), over HTTP in Chromium and WebKit.
 * Expected text and offsets come from the fixture packages through the same planner the app uses, so the browsers
 * are checked against the content, not against themselves. Measured and decided values come from specs/ui through the
 * requirement helpers; every such assertion carries its id, and the ids are the tests' tags.
 */
type Viewport = { width: number; height: number };
type Width = 'column' | 'half' | 'narrow';
type Content = 'fx-full' | 'fx-mini' | 'hostile';
const FULL: Viewport = { width: 1920, height: 1080 };
const LAPTOP: Viewport = { width: 1280, height: 800 };
const SHELL: Viewport = { width: 1909, height: 951 };
test.use({ deviceScaleFactor: 1 });

const packageOf = (id: string) => JSON.parse(readFileSync(join(repoRoot, 'exams', 'fixtures', id, 'package.json'), 'utf8'));
function expectedScopes(content: Content) {
  if (content === 'hostile') return hostileScopes();
  const { answers, ...questions } = packageOf(content);
  return examScopes(content, questions, answers);
}
const expectedText = (content: Content) => new Map(expectedScopes(content).map(scope => [scope.id, planText(planBlocks(scope.blocks))]));
/** Every block the page draws for a fixture, message and excerpt bodies included. */
const blockTotal = (content: Content) => expectedScopes(content).reduce((sum, item) =>
  sum + item.blocks.reduce((count, block) => count + 1 + (block.type === 'message' || block.type === 'excerpt' ? block.body.length : 0), 0), 0);
/** The layout width of the page: the viewport less any classic scrollbar the engine draws. */
const clientWidth = (page: Page) => page.evaluate(() => document.documentElement.clientWidth);

async function openBlocks(page: Page, appUrl: string, { viewport = FULL, content = 'fx-full', width = 'column' }: { viewport?: Viewport; content?: Content; width?: Width } = {}) {
  await page.setViewportSize(viewport);
  expect(await page.evaluate(() => window.devicePixelRatio)).toBe(1);
  await page.goto(new URL('gallery-blocks.html', appUrl).href);
  await expect(page.getByRole('heading', { level: 1, name: blockGalleryText.title })).toBeVisible();
  await page.locator(`#content-toggle [data-value="${content}"]`).click();
  await page.locator(`#width-toggle [data-value="${width}"]`).click();
  const stage = page.locator('#stage');
  await expect(stage).toHaveAttribute('data-ready', 'true');
  await expect(stage).toHaveAttribute('data-content', content);
  await expect(stage).toHaveAttribute('data-width', width);
  await page.evaluate(async () => {
    await document.fonts.ready;
    await Promise.all(Array.from(document.images, image => image.complete ? null : new Promise(resolve => { image.addEventListener('load', resolve); image.addEventListener('error', resolve); })));
  });
}
const scope = (page: Page, id: string) => page.locator(`[data-apcy-scope="${id}"]`);
const card = (page: Page, id: string) => page.locator(`[data-scope-id="${id}"]`);
const css = (locator: Locator, property: string, pseudo?: string) =>
  locator.evaluate((element, [name, after]) => getComputedStyle(element, after || null).getPropertyValue(name), [property, pseudo ?? ''] as const);

/** Console errors and uncaught page errors from the first script onward. */
function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('pageerror', error => errors.push(error.message));
  return errors;
}

/**
 * Forgets what a screenshot just logged. Playwright hides the caret by injecting a style sheet, which WebKit refuses
 * under the page's policy and reports as a console error; that comes from the test tool, not the page. Call it right
 * after `shot`, having checked the errors before it.
 */
function settleScreenshot(errors: string[]): void {
  const foreign = errors.filter(message => !/^Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline'/.test(message));
  errors.splice(0, errors.length, ...foreign);
}

/** Each scope's runs as the DOM holds them: their joined text, whether offsets are contiguous, and stray text nodes. */
const readScopes = (page: Page) => page.evaluate(() => Array.from(document.querySelectorAll('[data-apcy-scope]'), root => {
  const runs = Array.from(root.querySelectorAll('[data-apcy-o]')).filter(element => element.closest('[data-apcy-scope]') === root);
  let at = 0, contiguous = true, single = true, text = '';
  for (const run of runs) {
    if (Number(run.getAttribute('data-apcy-o')) !== at) contiguous = false;
    if (run.childNodes.length !== 1 || run.firstChild?.nodeType !== Node.TEXT_NODE) single = false;
    text += run.textContent ?? '';
    at += (run.textContent ?? '').length;
  }
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let stray = 0;
  while (walker.nextNode()) if (!walker.currentNode.parentElement?.hasAttribute('data-apcy-o')) stray += 1;
  return { id: root.getAttribute('data-apcy-scope')!, text, contiguous, single, stray };
}));

/**
 * The overflow check on every block: each block lies inside its scope, each scope inside its column, nothing inside a
 * block reaches past the block's edges except within the scrollable area of a wide block (DEC-41).
 * Returns the number of blocks checked and every problem found.
 */
const overflowReport = (page: Page) => page.locator('#pane').evaluate(pane => {
  const problems: string[] = [];
  const wide = '.Table__scroll, .Log__rows, pre.Code';
  let blocks = 0, elements = 0;
  const describe = (element: Element) => `${element.closest('[data-apcy-scope]')?.getAttribute('data-apcy-scope')} block ${element.closest('[data-apcy-block]')?.getAttribute('data-apcy-block')} <${element.tagName.toLowerCase()} class="${element.getAttribute('class') ?? ''}">`;
  for (const block of Array.from(pane.querySelectorAll('[data-apcy-block]'))) {
    blocks += 1;
    const box = block.getBoundingClientRect();
    const root = block.closest('[data-apcy-scope]')!;
    const column = root.parentElement!.getBoundingClientRect();
    const scopeBox = root.getBoundingClientRect();
    if (scopeBox.left < column.left - 0.5 || scopeBox.right > column.right + 0.5) problems.push(`${describe(block)}: scope ${scopeBox.left}–${scopeBox.right} outside column ${column.left}–${column.right}`);
    if (box.left < scopeBox.left - 0.5 || box.right > scopeBox.right + 0.5) problems.push(`${describe(block)}: ${box.left}–${box.right} outside scope ${scopeBox.left}–${scopeBox.right}`);
    for (const inner of [block, ...block.querySelectorAll('*')]) {
      elements += 1;
      if ((inner === block || inner.matches(wide)) && inner.scrollWidth > inner.clientWidth + 1 &&
          !(inner.matches(wide) && getComputedStyle(inner).overflowX === 'auto'))
        problems.push(`${describe(inner)}: scrollWidth ${inner.scrollWidth} > clientWidth ${inner.clientWidth}`);
      const scroller = inner.parentElement?.closest(wide);
      const left = scroller ? scroller.getBoundingClientRect().left + scroller.clientLeft - scroller.scrollLeft : box.left;
      const right = scroller ? left + scroller.scrollWidth : box.right;
      const rect = inner.getBoundingClientRect();
      if (rect.width && (rect.left < left - 0.5 || rect.right > right + 0.5)) problems.push(`${describe(inner)}: ${rect.left}–${rect.right} outside block ${left}–${right}`);
    }
  }
  return { blocks, elements, problems };
});

test.describe('content blocks', () => {
  test('every block kind of blocks.schema.json renders from the fixtures', { tag: ['@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
    const kinds = JSON.parse(readFileSync(join(repoRoot, 'schemas', 'blocks.schema.json'), 'utf8')).$defs.block.properties.type.enum as string[];
    const selectors: Record<string, string> = {
      paragraph: 'p.Blocks__paragraph', list: '.Blocks__list', code: 'pre.Code', log: 'figure.Log', table: 'figure.Table',
      figure: 'figure.Figure', message: 'article.Message', excerpt: 'section.Excerpt',
    };
    expect(Object.keys(selectors).sort(), 'a selector for every schema kind').toEqual([...kinds].sort());
    for (const content of ['fx-mini', 'fx-full'] as const) {
      await openBlocks(page, appUrl, { content });
      const expected = expectedScopes(content);
      await expect(page.locator('#block-count')).toHaveAttribute('data-scopes', String(expected.length));
      await expect(page.locator('#block-count')).toHaveAttribute('data-blocks', String(expected.reduce((sum, item) => sum + item.blocks.length, 0)));
      for (const kind of kinds) expect(await page.locator(`#pane ${selectors[kind]}[data-apcy-block]`).count(), `${content} draws ${kind} blocks`).toBeGreaterThan(0);
      // Both variants of code, and both inline runs (fx-full's block lists hold no inline code; fx-mini's do).
      await checkRequirement('DEC-41', async () => {
        await expect(page.locator('#pane .Code--terminal').first()).toBeVisible();
        await expect(page.locator('#pane .Code--code').first()).toBeVisible();
        await expect(page.locator('#pane .Blocks__em').first()).toBeVisible();
        if (content === 'fx-mini') await expect(page.locator('#pane .Blocks__chip').first()).toBeVisible();
      });
      if (content === 'fx-mini') await shot('kind-fx-mini--q1-stem', card(page, 'fx-mini--q1-stem'));
    }
    for (const id of ['fx-full--q50-stimulus', 'fx-full--q55-stimulus', 'fx-full--source-S3', 'fx-full--source-S4', 'fx-full--source-S6', 'fx-full--q40-stem', 'fx-full--stimulus-fx-full-s03'])
      await shot(`kind-${id}`, card(page, id));
  });

  test('every scope draws exactly its planned text, with contiguous offsets and no stray text', { tag: ['@DEC-41', '@DEC-51', '@UI-SPLIT-09'] }, async ({ page, appUrl }) => {
    for (const content of ['fx-mini', 'fx-full', 'hostile'] as const) {
      await openBlocks(page, appUrl, { content });
      const expected = expectedText(content);
      const drawn = await readScopes(page);
      expect(drawn.map(item => item.id)).toEqual([...expected.keys()]);
      // Annotations are scoped to their content (DEC-51): every scope on a page has its own id.
      await checkRequirement('DEC-51', () => expect(new Set(drawn.map(item => item.id)).size).toBe(drawn.length));
      await checkRequirement('DEC-41', () => {
        for (const item of drawn) {
          expect(item.text, item.id).toBe(expected.get(item.id));
          expect(item.contiguous, `${item.id} offsets`).toBe(true);
          expect(item.single, `${item.id} one text node per run`).toBe(true);
          // Row numbers and header colons are CSS: the only text nodes in a scope are its runs (the refused-figure
          // fallback of the hostile samples is the one deliberate exception).
          expect(item.stray, `${item.id} text outside runs`).toBe(item.id === 'hostile--4' ? 1 : 0);
        }
      });
    }
  });

  for (const viewport of VIEWPORTS) for (const width of ['column', 'half'] as const) {
    test(`fx-full renders with no console error and no overflow, ${width} at ${viewport.width}×${viewport.height}`, { tag: ['@UI-QCOL-01', '@DEC-32', '@DEC-38', '@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
      const errors = collectErrors(page);
      const violations = await recordCspViolations(page);
      await openBlocks(page, appUrl, { viewport, width });
      const column = page.locator('#pane > .BlockGallery__scope').first();
      if (width === 'column') {
        await expectBox(column, 'UI-QCOL-01');
        await checkRequirement('DEC-32', async () => expect((await measure(column)).width).toBeCloseTo(Math.min(664, await clientWidth(page) - 64), 0));
      } else {
        await checkRequirement('DEC-38', async () => expect((await measure(column)).width).toBeCloseTo(Math.min(664, (await clientWidth(page) - 16) / 2 - 64), 0));
      }
      const report = await overflowReport(page);
      test.info().annotations.push({ type: 'overflow-check', description: `${report.blocks} blocks, ${report.elements} elements` });
      expect(report.blocks).toBe(blockTotal('fx-full'));
      await checkRequirement('UI-SPLIT-08', async () => {
        expect(report.problems).toEqual([]);
        await expectNoHorizontalOverflow(page);
      });
      expect(errors).toEqual([]);
      expect(await violations()).toEqual([]);
      await shot(`fx-full-${width}-${viewport.width}x${viewport.height}`, 'viewport');
    });
  }

  test('the narrow frame contains every block, and fx-mini renders cleanly at every width', { tag: ['@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
    const errors = collectErrors(page);
    for (const [content, width] of [['fx-full', 'narrow'], ['fx-mini', 'column'], ['fx-mini', 'half'], ['fx-mini', 'narrow']] as const) {
      await openBlocks(page, appUrl, { viewport: LAPTOP, content, width });
      const report = await overflowReport(page);
      await checkRequirement('UI-SPLIT-08', async () => {
        expect(report.problems, `${content} ${width}`).toEqual([]);
        await expectNoHorizontalOverflow(page);
      });
      expect(errors, `${content} ${width}`).toEqual([]);
      await shot(`${content}-${width}-1280x800`, 'viewport');
      settleScreenshot(errors);
    }
  });

  for (const width of ['column', 'half'] as const) for (const viewport of [FULL, LAPTOP]) {
    test(`a 200-character log line scrolls with all row numbers pinned, ${width} at ${viewport.width}×${viewport.height}`, { tag: ['@DEC-41', '@UI-SPLIT-08', '@UI-FRQ-17', '@UI-QCOL-01', '@DEC-38'] }, async ({ page, appUrl, shot }) => {
      await openBlocks(page, appUrl, { viewport, width });
      const log = scope(page, 'fx-full--q5-stimulus');
      const row = log.locator('.Log__row').filter({ has: page.locator('.Log__n[data-n="2"]') });
      await expect(row).toHaveCount(1);
      expect(await row.locator('.Log__text').textContent()).toHaveLength(200);
      if (width === 'column') await expectBox(card(page, 'fx-full--q5-stimulus'), 'UI-QCOL-01');
      else await checkRequirement('DEC-38', async () => expect((await measure(card(page, 'fx-full--q5-stimulus'))).width).toBeLessThan(664 + 0.5));
      const box = log.locator('.Log__rows');
      const readRows = () => box.locator('.Log__row').evaluateAll(all => all.map(element => {
        const number = element.querySelector('.Log__n')!, text = element.querySelector('.Log__text')!;
        const style = (node: Element) => getComputedStyle(node);
        const contentTop = (node: Element) => node.getBoundingClientRect().top + parseFloat(style(node).paddingTop);
        const contentHeight = (node: Element) => node.getBoundingClientRect().height - parseFloat(style(node).paddingTop) - parseFloat(style(node).paddingBottom);
        const glyph = document.createRange();
        const data = text.firstChild as Text;
        glyph.setStart(data, 0); glyph.setEnd(data, 1);
        const first = glyph.getClientRects()[0];
        glyph.setStart(data, data.length - 1); glyph.setEnd(data, data.length);
        const last = glyph.getClientRects()[0];
        return {
          n: number.getAttribute('data-n'), numberTop: contentTop(number), textTop: contentTop(text), numberPad: parseFloat(style(number).paddingTop),
          numberLine: parseFloat(style(number).lineHeight), textLine: parseFloat(style(text).lineHeight),
          lines: Math.round(contentHeight(text) / parseFloat(style(text).lineHeight)),
          numberX: number.getBoundingClientRect().x, firstX: first.x, lastRight: last.right,
          firstTop: first.top, lastTop: last.top, numberFamily: style(number).fontFamily, select: style(number).userSelect || style(number).webkitUserSelect,
        };
      }));
      const before = await readRows();
      const travel = await box.evaluate(element => { element.scrollLeft = element.scrollWidth; return element.scrollLeft; });
      const rows = await readRows();
      const long = rows.find(measured => measured.n === '2')!;
      await checkRequirement('UI-SPLIT-08', async () => {
        expect(travel).toBeGreaterThan(0);
        const bounds = await measure(box);
        expect(long.lastRight).toBeLessThanOrEqual(bounds.x + bounds.width);
        expect(long.lastRight).toBeGreaterThan(bounds.x + bounds.width / 2);
        for (const [i, measured] of rows.entries()) {
          expect(measured.numberX).toBeCloseTo(before[i].numberX, 0);
          expect(before[i].firstX - measured.firstX).toBeCloseTo(travel, 0);
          expect(measured.firstTop).toBeCloseTo(before[i].firstTop, 0);
        }
      });
      await checkRequirement('DEC-41', async () => {
        for (const measured of rows) {
          expect(measured.lines).toBe(1);
          expect(measured.lastTop).toBeCloseTo(measured.firstTop, 0);
          expect(Math.abs(measured.numberTop - measured.textTop), `row ${measured.n} number and text share a first line`).toBeLessThanOrEqual(0.5);
          expect(measured.numberLine).toBe(measured.textLine);
          expect(measured.firstTop - measured.textTop, `row ${measured.n} first glyph on the first line`).toBeLessThan(measured.textLine);
          expect(measured.numberFamily).toMatch(/^"?Roboto Mono"?,/);
          expect(measured.select).toBe('none');
        }
        // Pixels: the gutter still paints row 2's number above the scrolled text.
        const gutter = row.locator('.Log__n');
        const image = decodePng(readFileSync(await shot(`log-200-gutter-row2-${width}-${viewport.width}x${viewport.height}`, gutter)));
        // Derive the scale from the captured gutter and its layout height.
        const scale = image.height / (await measure(gutter)).height;
        const top = Math.round(long.numberPad * scale); // the first line starts below the gutter's own top padding
        const line = Math.round(long.textLine * scale);
        const ink = (from: number, to: number) => { let count = 0; for (let y = from; y < to; y += 1) for (let x = 0; x < image.width; x += 1) { const [r, g, b] = image.pixel(x, y); if (r + g + b < 450) count += 1; } return count; };
        expect(ink(top, top + line), 'number ink on the first line').toBeGreaterThan(5);
        expect(ink(top + line, image.height), 'no number ink below the first line').toBe(0);
      });
      await checkRequirement('UI-FRQ-17', async () => expect(await log.locator('.Log__n').count()).toBe(packageOf('fx-full').section1.questions[4].stimulus.blocks[0].rows.length));
      await expectNoHorizontalOverflow(page);
      await shot(`log-200-scrolled-${width}-${viewport.width}x${viewport.height}`, card(page, 'fx-full--q5-stimulus'));
    });
  }

  for (const viewport of VIEWPORTS) {
    test(`a 9-column table scrolls inside its own box and never the page at ${viewport.width}×${viewport.height}`, { tag: ['@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
      let scrolled = 0;
      for (const width of ['column', 'half', 'narrow'] as const) {
        await openBlocks(page, appUrl, { viewport, width });
        for (const id of ['fx-full--q15-stimulus', 'fx-full--source-S2']) {
          const box = scope(page, id).locator('.Table__scroll');
          await expect(box.locator('thead th')).toHaveCount(10); // 9 columns and the row-number column
          const sizes = await box.evaluate(element => ({ scrollWidth: element.scrollWidth, clientWidth: element.clientWidth, overflowX: getComputedStyle(element).overflowX, tab: (element as HTMLElement).tabIndex }));
          await checkRequirement('DEC-41', async () => {
            expect(sizes.overflowX).toBe('auto');
            expect(sizes.tab, 'the scroll box takes keyboard focus').toBe(0);
            const [outer, inner] = [await measure(card(page, id)), await measure(box)];
            expect(inner.x).toBeGreaterThanOrEqual(outer.x - 0.5);
            expect(inner.x + inner.width).toBeLessThanOrEqual(outer.x + outer.width + 0.5);
            if (sizes.scrollWidth > sizes.clientWidth) {
              scrolled += 1;
              const firstNumber = box.locator('tbody .Table__n').first();
              const before = await measure(firstNumber);
              await box.evaluate(element => { element.scrollLeft = element.scrollWidth; });
              expect(await box.evaluate(element => element.scrollLeft)).toBeGreaterThan(0);
              const after = await measure(firstNumber);
              expect(Math.abs(after.x - before.x), 'row numbers stay pinned on the left').toBeLessThanOrEqual(0.5);
              const lastCell = await measure(box.locator('tbody tr').first().locator('td').last());
              expect(lastCell.x + lastCell.width, 'the last column comes into view').toBeLessThanOrEqual(inner.x + inner.width + 0.5);
              if (id === 'fx-full--q15-stimulus') await shot(`table-9col-${width}-${viewport.width}x${viewport.height}-scrolled`, card(page, id));
            }
          });
          await expectNoHorizontalOverflow(page);
        }
      }
      expect(scrolled, 'at least the narrow frame makes both tables scroll').toBeGreaterThanOrEqual(2);
    });
  }

  test('wide code scrolls by keyboard inside a narrow pane', { tag: ['@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl }) => {
    await openBlocks(page, appUrl, { viewport: LAPTOP, width: 'narrow' });
    const block = scope(page, 'fx-full--q45-stem').locator('pre.Code');
    await checkRequirement('DEC-41', async () => {
      await expect(block).toHaveAttribute('tabindex', '0');
      const code = block.locator('code');
      const before = await measure(code);
      await block.press('ArrowRight');
      await expect.poll(() => block.evaluate(element => element.scrollLeft)).toBeGreaterThan(0);
      expect((await measure(code)).x).toBeLessThan(before.x);
    });
    await checkRequirement('UI-SPLIT-08', () => expectNoHorizontalOverflow(page));
  });

  test('inline code with spaces wraps inside an unpadded pane', async ({ page, appUrl }) => {
    await openBlocks(page, appUrl, { content: 'fx-mini' });
    const chip = scope(page, 'fx-mini--q1-stem').locator('.Blocks__chip').first();
    const overflow = await chip.evaluate(element => {
      const pane = element.parentElement!;
      pane.replaceChildren(element);
      element.textContent = 'first field second field third field fourth field '.repeat(3);
      const widths = [];
      for (let width = 150; width <= 700; width += 5) {
        pane.style.width = width + 'px';
        if (pane.scrollWidth > pane.clientWidth) widths.push(width);
      }
      return widths;
    });
    expect(overflow).toEqual([]);
  });

  test('message names wrap without squeezing out their values', async ({ page, appUrl }) => {
    await openBlocks(page, appUrl, { content: 'hostile', width: 'narrow', viewport: { width: 960, height: 540 } });
    const headers = scope(page, 'hostile--5').locator('.Message__headers');
    for (const longName of [false, true]) {
      if (longName) await headers.locator('dt').evaluate(node => { node.textContent = 'X'.repeat(150); });
      expect(await headers.evaluate(node => node.scrollWidth <= node.clientWidth)).toBe(true);
      expect(await headers.locator('dd').evaluate(node => node.clientWidth > 0 && node.scrollWidth <= node.clientWidth)).toBe(true);
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(960);
    }
  });

  for (const viewport of [SHELL, ...REQUIRED_VIEWPORTS]) {
    test(`type roles and sizes match the specs at ${viewport.width}×${viewport.height}`, { tag: ['@UI-TYPE-02', '@UI-TYPE-03', '@UI-TYPE-04', '@UI-TYPE-05', '@UI-TYPE-09', '@UI-QCOL-05', '@UI-DIR-03', '@DEC-05', '@DEC-06', '@DEC-41', '@UI-FRAME-02'] }, async ({ page, appUrl, shot }) => {
      await openBlocks(page, appUrl, { viewport });
      const stem = scope(page, 'fx-full--q35-stem').locator('p.Blocks__paragraph').first();
      await expectStyle(stem, 'line-height', 'UI-TYPE-09');
      await expectStyle(stem, 'line-height', 'UI-QCOL-05');
      await expectStyle(stem, 'color', 'UI-TYPE-05');
      await expectStyle(page.locator('body'), 'background-color', 'UI-FRAME-02');
      for (const id of ['UI-TYPE-02', 'DEC-05'])
        await checkRequirement(id, async () => {
          for (const locator of [stem, scope(page, 'fx-full--q35-option-A').locator('p').first(), scope(page, 'fx-full--s1-directions').locator('li').first(), scope(page, 'fx-full--source-S4').locator('.Excerpt__title')]) {
            expect(await css(locator, 'font-family')).toMatch(/^"?Noto Serif"?,/);
            expect(await css(locator, 'font-size')).toBe('16px');
          }
          expect(await page.evaluate(() => document.fonts.check('16px "Noto Serif"'))).toBe(true);
          expect(await css(scope(page, 'fx-full--source-S4').locator('.Blocks__em'), 'font-style')).toBe('italic');
        });
      for (const id of ['UI-TYPE-03', 'DEC-06'])
        await checkRequirement(id, async () => {
          for (const locator of [page.locator('#pane pre.Code').first(), page.locator('#pane .Code--terminal').first(), page.locator('#pane .Log__text').first()])
            expect(await css(locator, 'font-family')).toMatch(/^"?Roboto Mono"?,/);
          expect(await page.evaluate(() => document.fonts.check('14px "Roboto Mono"'))).toBe(true);
        });
      await expectStyle(scope(page, 'fx-full--s1-directions').locator('p').first(), 'line-height', 'UI-DIR-03');
      await checkRequirement('DEC-41', async () => {
        const table = scope(page, 'fx-full--q15-stimulus');
        for (const cell of [table.locator('th.Table__head').first(), table.locator('td').first(), page.locator('#pane .Message__name').first()])
          expect(await css(cell, 'font-family')).toMatch(/^"?Roboto"?,/);
        expect(await css(table.locator('th.Table__head').first(), 'font-weight')).toBe('700');
        expect(await css(table.locator('th.Table__head').first(), 'background-color')).toBe('rgb(238, 238, 238)');
        expect(await css(table.locator('td').first(), 'border-right-width')).toBe('1px');
        expect(await css(table.locator('tbody .Table__n').first(), 'position')).toBe('sticky');
        expect(await css(page.locator('#pane pre.Code').first(), 'white-space')).toBe('pre');
        expect(await css(page.locator('#pane .Log__text').first(), 'white-space')).toBe('pre');
      });
      await shot(`type-roles-${viewport.width}x${viewport.height}`, card(page, 'fx-full--q35-stem'));
      // Inline code chips: fx-mini's first stem holds one inside reading text.
      await openBlocks(page, appUrl, { viewport, content: 'fx-mini' });
      const chip = scope(page, 'fx-mini--q1-stem').locator('.Blocks__chip').first();
      await expectStyle(chip, 'background-color', 'UI-TYPE-04');
      for (const id of ['UI-TYPE-03', 'DEC-06'])
        await checkRequirement(id, async () => {
          expect(await css(chip, 'font-family')).toMatch(/^"?Roboto Mono"?,/);
          expect(await css(chip, 'border-top-width'), 'the chip has no border').toBe('0px');
        });
      await expectStyle(chip.locator('xpath=..'), 'line-height', 'UI-TYPE-09');
      await shot(`inline-chip-${viewport.width}x${viewport.height}`, card(page, 'fx-mini--q1-stem'));
    });
  }

  test('figures have alternative text, load as images and scale to the pane', { tag: ['@DEC-41', '@UI-SPLIT-08'] }, async ({ page, appUrl, shot }) => {
    const errors = collectErrors(page);
    for (const content of ['fx-full', 'fx-mini'] as const) {
      const figures = expectedScopes(content).flatMap(item => item.blocks.flatMap(block => block.type === 'figure' ? [{ scope: item.id, block }] : []));
      expect(figures.length).toBeGreaterThan(0);
      for (const width of ['column', 'half', 'narrow'] as const) {
        await openBlocks(page, appUrl, { viewport: LAPTOP, content, width });
        for (const { scope: id, block } of figures) {
          const image = scope(page, id).locator('img.Figure__image');
          await expect(image).toHaveCount(1);
          await expect(image).toHaveAttribute('alt', block.alt);
          await expect(image).toHaveAttribute('src', `exams/${content}/${block.src}`);
          const drawn = await image.evaluate(element => {
            const img = element as HTMLImageElement;
            return { complete: img.complete, natural: [img.naturalWidth, img.naturalHeight], box: [img.getBoundingClientRect().width, img.getBoundingClientRect().height], pane: img.closest('[data-apcy-scope]')!.getBoundingClientRect().width };
          });
          await checkRequirement('UI-SPLIT-08', () => {
            expect(drawn.complete && drawn.natural[0] > 0, `${id} loaded under the shipped policy`).toBe(true);
            expect(drawn.box[0]).toBeCloseTo(Math.min(drawn.natural[0], drawn.pane), 0);
            expect(drawn.box[1] / drawn.box[0], 'aspect kept').toBeCloseTo(drawn.natural[1] / drawn.natural[0], 2);
            if (width === 'narrow') expect(drawn.box[0], 'scaled down to the 200 px pane').toBeLessThan(drawn.natural[0]);
          });
          expect(errors).toEqual([]);
          if (content === 'fx-full' && id.endsWith('source-S5')) { await shot(`figure-${width}`, card(page, id)); settleScreenshot(errors); }
        }
        // Our SVGs are drawn as images only: no inline SVG, object, embed or frame inside any scope.
        expect(await page.locator('[data-apcy-scope] :is(svg, object, embed, iframe)').count()).toBe(0);
      }
    }
    expect(errors).toEqual([]);
  });

  test('markup in a fixture block is shown as literal text and nothing in it runs', async ({ page, appUrl, shot }) => {
    const violations = await recordCspViolations(page);
    const dialogs: string[] = [];
    page.on('dialog', dialog => { dialogs.push(dialog.message()); void dialog.dismiss(); });
    await page.addInitScript(() => { (window as unknown as { alert: (message?: unknown) => void }).alert = () => { (window as unknown as Record<string, unknown>).__apcySentinel = 'alert'; }; });
    await openBlocks(page, appUrl);
    const source = packageOf('fx-full').section1.questions[44].stem[1].text as string;
    expect(source).toContain('<script>alert("fixture")</script>');
    const block = scope(page, 'fx-full--q45-stem').locator('pre.Code');
    expect(await block.locator('code').textContent()).toBe(source);
    expect(await block.evaluate(element => element.querySelectorAll('*').length), 'the block holds its one code element and nothing parsed from the text').toBe(1);
    expect(await page.locator('[data-apcy-scope] :is(script, b, a, style, iframe)').count()).toBe(0);
    expect(await page.evaluate(() => (window as unknown as Record<string, unknown>).__apcySentinel)).toBeUndefined();
    expect(dialogs).toEqual([]);
    expect(await violations()).toEqual([]);
    await shot('fixture-markup-literal', card(page, 'fx-full--q45-stem'));
  });

  test('hostile samples are literal text: no element, handler, style or URL from them takes effect', async ({ page, appUrl, shot }) => {
    const violations = await recordCspViolations(page);
    const dialogs: string[] = [];
    page.on('dialog', dialog => { dialogs.push(dialog.message()); void dialog.dismiss(); });
    await openBlocks(page, appUrl, { content: 'hostile' });
    await page.waitForTimeout(250); // give any handler that had been created time to fire
    expect(await page.evaluate(() => (window as unknown as Record<string, unknown>).__apcySentinel)).toBeUndefined();
    expect(await page.locator('[data-apcy-scope] :is(script, iframe, svg, a, b, style, object, embed)').count()).toBe(0);
    expect(await page.locator('[data-apcy-scope] img').count(), 'only the one real figure is an image').toBe(1);
    expect(await page.locator('[data-apcy-scope] img').getAttribute('src')).toBe('exams/fx-full/figures/fx-flow.svg');
    expect(await page.locator('[data-apcy-scope] [onerror], [data-apcy-scope] [onload], [data-apcy-scope] [href]').count()).toBe(0);
    expect(await css(page.locator('body'), 'display')).toBe('block');
    const expected = expectedText('hostile');
    for (const item of await readScopes(page)) expect(item.text).toBe(expected.get(item.id));
    expect(await scope(page, 'hostile--4').locator('img').getAttribute('alt')).toBe('<img src="x" onerror="window.__apcySentinel = \'img\'">');
    await expect(scope(page, 'hostile--4').locator('.Figure__missing')).toHaveAttribute('role', 'img');
    expect(dialogs).toEqual([]);
    expect(await violations()).toEqual([]);
    await shot('hostile-samples', page.locator('#pane'));
  });

  test('selections map to stable text offsets and back, in either direction, at every width', { tag: ['@DEC-41', '@DEC-51', '@UI-SPLIT-09'] }, async ({ page, appUrl, shot }) => {
    const texts = expectedText('fx-full');
    const readout = page.locator('#selection-readout');
    const read = () => readout.evaluate(element => ({
      scope: element.getAttribute('data-scope'), start: Number(element.getAttribute('data-start')),
      end: Number(element.getAttribute('data-end')), text: element.getAttribute('data-text')
    }));
    // selectionchange is queued after pointer actions. Wait for the gallery to
    // reflect the browser's final selection before checking the exact offsets.
    const pointerSelection = async () => {
      const text = await page.evaluate(() => document.getSelection()!.toString().replace(/\s+/g, ''));
      expect(text).not.toBe('');
      await expect.poll(async () => (await read()).text?.replace(/\s+/g, '')).toBe(text);
      return read();
    };
    const selectOffsets = async (id: string, start: number, end: number) => {
      await page.locator('#select-scope').fill(id);
      await page.locator('#select-start').fill(String(start));
      await page.locator('#select-end').fill(String(end));
      await page.locator('#select-offsets').click();
    };
    const seen: Record<string, string> = {};
    for (const width of ['column', 'half', 'narrow'] as const) {
      await openBlocks(page, appUrl, { viewport: LAPTOP, width });
      // Offsets to DOM and back: inside one run, across runs with emphasis, and across log rows past their numbers.
      const excerpt = texts.get('fx-full--source-S4')!;
      const cases: [string, number, number][] = [
        ['fx-full--source-S4', excerpt.indexOf('policy'), excerpt.indexOf('policy') + 'policy'.length],
        ['fx-full--source-S4', excerpt.indexOf('Placeholder', 5), excerpt.length],
        ['fx-full--q5-stimulus', texts.get('fx-full--q5-stimulus')!.indexOf('event 1'), texts.get('fx-full--q5-stimulus')!.indexOf('event 3') + 7],
        ['fx-full--source-S2', 0, texts.get('fx-full--source-S2')!.length],
      ];
      for (const [id, start, end] of cases) {
        await selectOffsets(id, start, end);
        await checkRequirement('UI-SPLIT-09', async () => {
          await expect.poll(read).toEqual({ scope: id, start, end, text: texts.get(id)!.slice(start, end) });
          // What the browser selected is that text; row numbers, header colons and other CSS never enter it.
          const selected = await page.evaluate(() => document.getSelection()!.toString());
          expect(selected.replace(/\s+/g, '')).toBe(texts.get(id)!.slice(start, end).replace(/\s+/g, ''));
        });
      }
      // A pointer selection: double-click a word inside a log row, drag across two rows and their gutters.
      const logText = texts.get('fx-full--q5-stimulus')!;
      const word = scope(page, 'fx-full--q5-stimulus').locator('.Log__text').nth(3);
      await word.dblclick({ position: { x: 16, y: 8 } });
      const clicked = await pointerSelection();
      expect(clicked.scope).toBe('fx-full--q5-stimulus');
      expect(clicked.text).toBe(logText.slice(clicked.start, clicked.end));
      expect(clicked.start, 'the word lies in row 4').toBeGreaterThanOrEqual(logText.indexOf('2026-01-01T00:00:03Z'));
      seen[`dblclick-${width}`] = `${clicked.start}-${clicked.end}`;

      const rowsLocator = scope(page, 'fx-full--q5-stimulus').locator('.Log__text');
      await card(page, 'fx-full--q5-stimulus').evaluate(element => element.scrollIntoView({ block: 'center' }));
      const [from, to] = [await measure(rowsLocator.nth(0)), await measure(rowsLocator.nth(2))];
      await page.mouse.move(from.x + 13, from.y + 12);
      await page.mouse.down();
      await page.mouse.move(to.x + 60, to.y + 10, { steps: 8 });
      await page.mouse.up();
      const dragged = await pointerSelection();
      expect(dragged.scope).toBe('fx-full--q5-stimulus');
      // Row 1 starts after the caption "Placeholder log."; the drag begins on its first character and ends in row 3.
      const rowOne = logText.indexOf('2026-01-01T00:00:00Z');
      expect(rowOne).toBeGreaterThan(0);
      expect(dragged.start - rowOne, 'the drag starts at the first character of row 1').toBeGreaterThanOrEqual(0);
      expect(dragged.start - rowOne).toBeLessThanOrEqual(1);
      expect(dragged.text).toBe(logText.slice(dragged.start, dragged.end));
      const selected = await page.evaluate(() => document.getSelection()!.toString());
      await checkRequirement('DEC-41', () => {
        expect(selected.replace(/\s+/g, ''), 'the selection holds row text only, no row numbers').toBe(dragged.text!.replace(/\s+/g, ''));
        expect(dragged.end, 'the drag reaches row 3').toBeGreaterThan(logText.indexOf('2026-01-01T00:00:02Z'));
        expect(dragged.text, 'it covers the whole 200-character row 2').toContain(logText.slice(logText.indexOf('2026', rowOne + 1), logText.indexOf('2026-01-01T00:00:02Z')));
      });
      if (width === 'half') await shot('selection-drag-log-half', card(page, 'fx-full--q5-stimulus'));
    }
    // The same word is at the same offsets at every width: offsets follow the content, not the layout.
    await checkRequirement('DEC-51', () => {
      expect(new Set(Object.values(seen)).size, JSON.stringify(seen)).toBe(1);
    });
  });
});
