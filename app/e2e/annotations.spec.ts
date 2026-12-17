import type { Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, test } from './fixtures.ts';
import { checkRequirement } from './harness.ts';
import { repoRoot } from './support/paths.ts';
import { examScopes } from '../src/gallery/block-scopes.ts';
import { planBlocks, planText } from '../src/render/plan.ts';
import { blockGalleryText } from '../src/text/block-gallery.ts';

/**
 * Annotation anchoring (#84) on the content-block gallery (dist/gallery-blocks.html), in Chromium and WebKit over
 * HTTP. Text is selected with the mouse, anchored by the annotations module and painted back by the renderer as an
 * input of the render. The painted text is read from the DOM and compared with the selection and with the fixture
 * text the planner gives for the anchor's offsets, after the content is drawn again: re-wrapped at another pane width,
 * after switching content away and back (navigation), and at 200% zoom (ADR 0002 section 13: a 1280×768 window at
 * 200% is a 640×384 CSS viewport).
 */
type Viewport = { width: number; height: number };
type Width = 'column' | 'half' | 'narrow';
type Content = 'fx-full' | 'fx-mini';
type Item = { order: number; scope: string; start: number; end: number; text: string };
const LAPTOP: Viewport = { width: 1280, height: 800 };
const ZOOM_200: Viewport = { width: 640, height: 384 };

const { answers, ...questions } = JSON.parse(readFileSync(join(repoRoot, 'exams', 'fixtures', 'fx-full', 'package.json'), 'utf8'));
const TEXTS = new Map(examScopes('fx-full', questions, answers).map(scope => [scope.id, planText(planBlocks(scope.blocks))]));
const textOf = (scope: string) => { const text = TEXTS.get(scope); if (text === undefined) throw new Error(`No scope ${scope}`); return text; };

async function open(page: Page, appUrl: string, viewport: Viewport = LAPTOP) {
  await page.setViewportSize(viewport);
  await page.goto(new URL('gallery-blocks.html', appUrl).href);
  await expect(page.getByRole('heading', { level: 1, name: blockGalleryText.title })).toBeVisible();
  await showContent(page, 'fx-full');
  await page.evaluate(() => document.fonts.ready);
}
async function showContent(page: Page, content: Content) {
  await page.locator(`#content-toggle [data-value="${content}"]`).click();
  await expect(page.locator('#stage')).toHaveAttribute('data-content', content);
  await expect(page.locator('#stage')).toHaveAttribute('data-ready', 'true');
}
async function setWidth(page: Page, width: Width) {
  await page.locator(`#width-toggle [data-value="${width}"]`).click();
  await expect(page.locator('#stage')).toHaveAttribute('data-width', width);
}

/** The box of character `offset` of a scope in viewport coordinates, found through the DOM contract; scrolls it to the middle first if asked. */
const charBox = (page: Page, scope: string, offset: number, scroll = false) => page.evaluate(([id, at, centre]) => {
  const root = Array.from(document.querySelectorAll('[data-apcy-scope]')).find(element => element.getAttribute('data-apcy-scope') === id);
  if (!root) throw new Error(`No scope ${id}`);
  for (const run of Array.from(root.querySelectorAll('[data-apcy-o]'))) {
    const start = Number(run.getAttribute('data-apcy-o'));
    const text = run.firstChild as Text;
    if (at < start || at >= start + text.data.length) continue;
    if (centre) run.scrollIntoView({ block: 'center', inline: 'nearest' });
    const range = document.createRange();
    range.setStart(text, at - start);
    range.setEnd(text, at - start + 1);
    const box = range.getClientRects()[0] ?? range.getBoundingClientRect();
    return { x: box.left, y: box.top, width: box.width, height: box.height };
  }
  throw new Error(`No character ${at} in ${id}`);
}, [scope, offset, scroll] as const);

/**
 * Drags the mouse from the left half of character `from` of one scope to the right half of character `to - 1` of
 * another (`to` is exclusive, like an anchor's end). The start is scrolled to the middle once; both ends are then
 * measured where they stand, so they must both be on screen.
 */
async function drag(page: Page, from: [string, number], to: [string, number]) {
  await charBox(page, from[0], from[1], true);
  const start = await charBox(page, ...from);
  const end = await charBox(page, to[0], to[1] - 1);
  const viewport = page.viewportSize()!;
  for (const box of [start, end]) expect(box.y >= 0 && box.y + box.height <= viewport.height, 'both ends of the drag are on screen').toBe(true);
  await page.mouse.move(start.x + start.width * 0.25, start.y + start.height / 2);
  await page.mouse.down();
  await page.mouse.move(end.x + end.width * 0.75, end.y + end.height / 2, { steps: 12 });
  await page.mouse.up();
}

/** The browser's selection, once it has settled after a pointer action. */
async function settledSelection(page: Page): Promise<string> {
  let previous = '';
  await expect.poll(async () => {
    const now = await page.evaluate(() => document.getSelection()?.toString() ?? '');
    const same = now !== '' && now === previous;
    previous = now;
    return same;
  }).toBe(true);
  return previous;
}

const items = (page: Page) => page.locator('#annotation-list > li').evaluateAll(list => list.map(element => ({
  order: Number(element.getAttribute('data-order')), scope: element.getAttribute('data-scope')!,
  start: Number(element.getAttribute('data-start')), end: Number(element.getAttribute('data-end')), text: element.getAttribute('data-text')!,
})));

/** Picks the colour of the next highlight; done before selecting, so the press cannot disturb the selection. */
const pickColour = (page: Page, colour: 'yellow' | 'blue' | 'pink') => page.locator(`#colour-toggle [data-value="${colour}"]`).click();

/** Presses "Highlight selection" and returns the record it made, or null when it made none. */
async function annotate(page: Page): Promise<Item | null> {
  const before = (await items(page)).length;
  const status = page.locator('#annotation-status');
  const attempts = Number(await status.getAttribute('data-attempts'));
  await page.locator('#annotate-selection').click();
  await expect(status).toHaveAttribute('data-attempts', String(attempts + 1));
  if (await status.getAttribute('data-status') === 'none') { expect((await items(page)).length).toBe(before); return null; }
  const list = await items(page);
  expect(list).toHaveLength(before + 1);
  return list[list.length - 1];
}

/**
 * What the page paints for one record: the text of its <mark> pieces in document order, the offsets those pieces
 * carry, and how many line boxes they cover.
 */
const painted = (page: Page, scope: string, order: number) => page.evaluate(([id, mark]) => {
  const root = Array.from(document.querySelectorAll('[data-apcy-scope]')).find(element => element.getAttribute('data-apcy-scope') === id);
  if (!root) return null;
  const marks = Array.from(root.querySelectorAll('[data-apcy-mark]')).filter(element => element.getAttribute('data-apcy-mark') === String(mark));
  const pieces = marks.map(element => element.querySelector('[data-apcy-o]')!);
  const tops = new Set<number>();
  for (const element of marks) for (const rect of Array.from(element.getClientRects())) if (rect.width > 0) tops.add(Math.round(rect.top));
  return {
    text: marks.map(element => element.textContent ?? '').join(''),
    start: pieces.length ? Number(pieces[0].getAttribute('data-apcy-o')) : null,
    end: pieces.length ? Number(pieces[pieces.length - 1].getAttribute('data-apcy-o')) + (pieces[pieces.length - 1].textContent ?? '').length : null,
    lines: tops.size,
  };
}, [scope, order] as const);

/** The record is painted over exactly its characters. */
async function expectPainted(page: Page, item: Item) {
  const seen = await painted(page, item.scope, item.order);
  expect(seen, `${item.scope} #${item.order} is drawn`).not.toBeNull();
  expect(seen!.text).toBe(item.text);
  expect([seen!.start, seen!.end]).toEqual([item.start, item.end]);
  return seen!;
}

test.describe('annotation anchors', () => {
  test('a mouse selection is anchored, painted, and restored after re-wrap, navigation and 200% zoom', { tag: ['@DEC-51', '@UI-ANN-20', '@UI-SPLIT-09', '@DEC-41'] }, async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    const scope = 'fx-full--q5-stimulus';
    const text = textOf(scope);
    // From inside row 1, across the 200-character row 2 and both row numbers, to inside row 3.
    const from = text.indexOf('2026-01-01T00:00:00Z') + 11;
    const to = text.indexOf('2026-01-01T00:00:02Z') + 19;
    await drag(page, [scope, from], [scope, to]);
    const selected = await settledSelection(page);
    const item = (await annotate(page))!;
    expect(item).not.toBeNull();
    await checkRequirement('DEC-41', () => {
      expect(item.scope).toBe(scope);
      expect(item.text).toBe(text.slice(item.start, item.end));
      // The anchor is the selection: the same characters, row numbers left out, give or take a caret position at each end.
      expect(Math.abs(item.start - from)).toBeLessThanOrEqual(1);
      expect(Math.abs(item.end - to)).toBeLessThanOrEqual(1);
      expect(item.text.replace(/\s+/g, '')).toBe(selected.replace(/\s+/g, ''));
    });
    const lines = new Map<string, number>();
    lines.set('column', (await expectPainted(page, item)).lines);
    await shot('painted-log-column', page.locator(`[data-scope-id="${scope}"]`));

    await checkRequirement('UI-SPLIT-09', async () => {
      for (const width of ['half', 'narrow', 'column'] as const) {
        await setWidth(page, width);
        lines.set(width, (await expectPainted(page, item)).lines);
      }
      // The pane widths re-wrap the painted rows, and the same characters stay painted.
      expect(lines.get('narrow')!, JSON.stringify(Object.fromEntries(lines))).toBeGreaterThan(lines.get('column')!);
    });
    await setWidth(page, 'narrow');
    await shot('painted-log-narrow', page.locator(`[data-scope-id="${scope}"]`));
    await setWidth(page, 'column');

    await checkRequirement('UI-ANN-20', async () => {
      // Navigation: the scope is unmounted, then drawn afresh from the content and the stored anchor.
      await showContent(page, 'fx-mini');
      expect(await painted(page, scope, item.order)).toBeNull();
      await expect(page.locator('[data-apcy-mark]')).toHaveCount(0);
      await showContent(page, 'fx-full');
      await expectPainted(page, item);
    });

    await checkRequirement('DEC-51', async () => {
      // 200% zoom: the same window at twice the zoom is half the CSS viewport; lines wrap again, the text holds.
      await page.setViewportSize(ZOOM_200);
      await expect.poll(() => page.evaluate(() => document.documentElement.clientWidth)).toBeLessThanOrEqual(ZOOM_200.width);
      const zoomed = await expectPainted(page, item);
      expect(zoomed.lines).toBeGreaterThanOrEqual(lines.get('column')!);
      for (const width of ['half', 'narrow'] as const) { await setWidth(page, width); await expectPainted(page, item); }
      await setWidth(page, 'column');
      await page.locator(`[data-scope-id="${scope}"]`).evaluate(element => element.scrollIntoView({ block: 'start' }));
      await shot('painted-log-zoom-200', 'viewport');
    });
  });

  test('identical strings, overlapping highlights and removal', { tag: ['@DEC-50', '@DEC-51'] }, async ({ page, appUrl, shot }) => {
    await open(page, appUrl);
    const scope = 'fx-full--source-S1';
    const text = textOf(scope);
    const word = 'placeholder entry';
    const second = text.indexOf(word, text.indexOf(word) + 1);
    expect(second).toBeGreaterThan(text.indexOf(word));

    // Double-click the second of several identical words.
    await pickColour(page, 'pink');
    await charBox(page, scope, second + 3, true);
    const box = await charBox(page, scope, second + 3);
    await page.mouse.dblclick(box.x + box.width / 2, box.y + box.height / 2);
    await settledSelection(page);
    const twin = (await annotate(page))!;
    await checkRequirement('DEC-51', async () => {
      expect([twin.start, twin.text]).toEqual([second, 'placeholder']);
      await showContent(page, 'fx-mini');
      await showContent(page, 'fx-full');
      await expectPainted(page, twin);
      // Only that occurrence is painted: no other "placeholder" of the log carries a mark.
      const markedStarts = await page.locator(`[data-apcy-scope="${scope}"] [data-apcy-mark] [data-apcy-o]`).evaluateAll(list => list.map(element => Number(element.getAttribute('data-apcy-o'))));
      expect(markedStarts).toEqual([second]);
    });

    // Two overlapping highlights made with the mouse: rows 1 to 2, then rows 2 to 3.
    const row = (n: number) => text.indexOf(`2026-01-01T00:0${n}:00Z`);
    await pickColour(page, 'yellow');
    await drag(page, [scope, row(1) + 4], [scope, row(2) + 30]);
    await settledSelection(page);
    const first = (await annotate(page))!;
    await pickColour(page, 'blue');
    await drag(page, [scope, row(2) + 12], [scope, row(3) + 20]);
    await settledSelection(page);
    const later = (await annotate(page))!;
    await checkRequirement('DEC-50', async () => {
      expect(first.start).toBeLessThan(later.start);
      expect(later.start).toBeLessThan(first.end);
      for (const item of [twin, first, later]) await expectPainted(page, item);
      await shot('overlap-three', page.locator(`[data-scope-id="${scope}"]`));
      // Removing the first leaves the later one, and the twin, exactly as they were; and the reverse.
      await page.locator(`#annotation-list [data-remove="${first.order}"]`).click();
      expect(await painted(page, scope, first.order)).toEqual({ text: '', start: null, end: null, lines: 0 });
      await expectPainted(page, later);
      await expectPainted(page, twin);
      await shot('overlap-after-removal', page.locator(`[data-scope-id="${scope}"]`));
      await page.locator(`#annotation-list [data-remove="${later.order}"]`).click();
      await expectPainted(page, twin);
      expect((await items(page)).map(item => item.order)).toEqual([twin.order]);
    });
  });

  test('a selection from the stem into an option is clipped, and fields and editors create no anchor', { tag: ['@DEC-47'] }, async ({ page, appUrl }) => {
    await open(page, appUrl);
    const stem = 'fx-full--q1-stem';
    const option = 'fx-full--q1-option-A';
    const stemText = textOf(stem);
    await checkRequirement('DEC-47', async () => {
      // Clipped to the scope that holds the start: the stem keeps its part, the option text is dropped.
      await drag(page, [stem, stemText.indexOf('stem')], [option, 8]);
      const selection = await settledSelection(page);
      // The browser's selection runs on through the card label into the option.
      expect(selection.replace(/\s+/g, ' ')).toContain(`${stemText.slice(stemText.indexOf('stem'))}`);
      expect(selection.endsWith(textOf(option).slice(0, 8))).toBe(true);
      const clipped = (await annotate(page))!;
      expect(clipped).toEqual({ order: clipped.order, scope: stem, start: stemText.indexOf('stem'), end: stemText.length, text: stemText.slice(stemText.indexOf('stem')) });
      await expectPainted(page, clipped);
      await expect(page.locator(`[data-apcy-scope="${option}"] [data-apcy-mark]`)).toHaveCount(0);

      // Text selected in the note field.
      const count = (await items(page)).length;
      const note = page.locator('#annotation-note');
      await note.click();
      await note.selectText();
      expect(await note.evaluate(element => (element as HTMLTextAreaElement).selectionEnd - (element as HTMLTextAreaElement).selectionStart)).toBeGreaterThan(0);
      expect(await annotate(page)).toBeNull();
      await expect(page.locator('#annotation-status')).toHaveText(blockGalleryText.annotationNone);

      // Text selected in the response editor stand-in, an editing host.
      const editor = page.locator('#response-editor');
      await editor.click();
      await editor.selectText();
      expect(await settledSelection(page)).toBe(blockGalleryText.editorSample);
      expect(await annotate(page)).toBeNull();
      expect(await items(page)).toHaveLength(count);
      await expect(page.locator('[data-apcy-mark]')).toHaveCount(1);
    });
  });
});
