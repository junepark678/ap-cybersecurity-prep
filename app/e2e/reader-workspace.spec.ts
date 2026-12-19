import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectBox, measure, pressCode } from './harness.ts';
import { decodePng } from './support/png.ts';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { text } from '../src/text/catalogue.ts';

// DEC-53, UI-FRQ-15 on the actual S8 screen. Seed the switch in Section I, then reach Section II through
// the engine's review, early end and skip break. All controls, selections and editors are the app's own.
const ID = 'e2e-reader-workspace';
test.use({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });

async function open(page: Page, appUrl: string, on = true) {
  await seedSitting(page, sittingRecord({ id: ID, section: 'II', commands: on ? [{ type: 'setPref', key: 'lineReader', value: true }] : [] }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.Workspace')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  await page.mouse.move(5, 5);
  return {
    left: page.getByRole('tabpanel'),
    right: page.getByRole('region', { name: text.partsArea }),
    tab: (id: string) => page.locator(`[data-tab="${id}"]`),
    band: page.locator('.LineReader__band'),
    masks: page.locator('.LineReader'),
    box: (part: string) => page.locator(`#part-${part}-box`),
    tool: (part: string, name: string) => page.locator(`#part-${part} [data-function="${name}"]`),
    prompt: (part: string) => page.locator(`[data-part-section="${part}"] .PartSection__blocks`).first(),
    pill: page.locator('.ExamFrame__foot .Pill--question'),
    annotate: page.getByRole('button', { name: text.annotate, exact: true }),
  };
}
type View = Awaited<ReturnType<typeof open>>;

async function maskOn(v: View, pane: Locator) {
  await expect(v.masks).toHaveCount(1);
  await expect(v.masks).toHaveCSS('pointer-events', 'none');
  await expect(v.masks).toHaveAttribute('aria-hidden', 'true');
  await expectBox(v.band, 'UI-LNR-03');
  const [mask, scroll] = await Promise.all([measure(v.masks), measure(pane)]);
  for (const key of ['x', 'y', 'width', 'height'] as const) expect(mask[key], key).toBeCloseTo(scroll[key], 0);
}

// Sample white padding away from glyphs and borders so the checks do not depend on font rasterization.
async function sample(page: Page) {
  const image = decodePng(await page.screenshot({ scale: 'css', animations: 'disabled', caret: 'hide' }));
  return async (item: Locator, dimmed: boolean, point: 'padding' | 'middle' = 'padding') => {
    const box = await measure(item);
    const x = box.x + (point === 'middle' ? box.width / 2 : box.width - 5);
    const pixel = image.pixel(Math.round(x), Math.round(box.y + 4));
    for (const channel of pixel.slice(0, 3))
      expect(Math.abs(channel - 255 * (dimmed ? 0.7 : 1)), `${item}: ${pixel}`).toBeLessThanOrEqual(2);
  };
}

async function switchReader(page: Page, on: boolean) {
  const more = page.locator('.ExamFrame__tool--more button');
  await more.click();
  await page.getByRole('menuitem', { name: text.moreAssistive, exact: true }).click();
  const control = page.getByRole('checkbox', { name: text.assistiveLineReader });
  await expect(control).toBeChecked({ checked: !on });
  await control.setChecked(on);
  await expect(page.locator('.LineReader')).toHaveCount(on ? 1 : 0);
  await page.keyboard.press('Escape');
  await expect(more).toBeFocused();
  await expect.poll(async () => (await storedRecord(page, ID))?.attempt?.prefs.lineReader).toBe(on);
}

test('Assistive Technology switches the reader on and off across source tabs and a scrolled sticky gutter', {
  tag: ['@DEC-16', '@DEC-41', '@DEC-53', '@DEC-55', '@UI-LNR-01', '@UI-LNR-03', '@UI-FRQ-15'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl, false);
  await expect(v.masks).toHaveCount(0);
  await checkRequirement('DEC-16', () => switchReader(page, true));
  await maskOn(v, v.left);
  const pane = await measure(v.left);
  const top = (await measure(v.band)).y;
  expect(top + 33).toBeCloseTo(pane.y + pane.height / 2, 0);
  await checkRequirement('DEC-55', async () => {
    await page.getByRole('separator', { name: text.resizePanes }).press('Home');
    await v.tab('all').press('ArrowRight');
    await v.tab('S1').press('ArrowRight');
    await expect(v.tab('S2')).toBeFocused();
    await expect(v.left).toHaveAttribute('aria-labelledby', 'source-tab-S2');
    await page.keyboard.press('ArrowDown');
    expect((await measure(v.band)).y, 'the tab keeps its arrow keys').toBeCloseTo(top, 0);
    await page.keyboard.press('Tab');
    await expect(v.left).toBeFocused();
    await page.keyboard.press('ArrowDown');
    expect((await measure(v.band)).y, 'the replacement pane owns the reader').toBeCloseTo(top + 22, 0);
    await maskOn(v, v.left);
  });
  const table = v.left.locator('.Table__scroll');
  const gutter = table.locator('tbody .Table__n').first();
  const cell = table.locator('tbody td:last-child').first();
  await checkRequirement('DEC-41', async () => {
    expect(await table.evaluate(node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft; })).toBeGreaterThan(0);
    await expect(gutter).toHaveCSS('position', 'sticky');
    await expect(gutter).toBeInViewport({ ratio: 1 });
  });
  await checkRequirement('DEC-53', async () => {
    const strip = await measure(page.getByRole('tablist'));
    expect(strip.y + strip.height).toBeLessThanOrEqual((await measure(v.masks)).y + 0.5);
    const dim = await sample(page);
    await dim(gutter, true);
    await dim(cell, true);
    await dim(v.prompt('A'), false);
    await gutter.hover();
    const row = await measure(gutter);
    await expect.poll(async () => Math.abs((await measure(v.band)).y + 33 - (row.y + row.height / 2))).toBeLessThanOrEqual(1);
    const clear = await sample(page);
    await clear(gutter, false);
    await clear(cell, false);
  });
  await shot('s8-reader-source', 'viewport');
  await v.prompt('A').hover();
  await maskOn(v, v.right);
  await checkRequirement('UI-LNR-01', () => switchReader(page, false));
  await page.reload();
  await resumeFromHome(page, ID);
  await expect(v.left).toBeVisible();
  await expect(v.masks).toHaveCount(0);
});

test('the prompt mask leaves every response clear as boxes grow and scroll underneath it', {
  tag: ['@UI-FRQ-15', '@DEC-53', '@UI-LNR-04', '@DEC-56'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl);
  await maskOn(v, v.left);
  await v.box('A').click();
  await page.keyboard.insertText('A growing answer. '.repeat(80));
  await maskOn(v, v.left);
  await v.right.focus();
  await v.right.evaluate(node => { node.scrollTop = 0; });
  const pane = await measure(v.right);
  await page.mouse.move(pane.x + 15, pane.y + 35);
  await maskOn(v, v.right);
  const top = (await measure(v.band)).y;
  await checkRequirement('UI-FRQ-15', async () => {
    for (const part of ['A', 'B', 'E']) {
      await v.prompt(part).evaluate(node => node.scrollIntoView({ block: 'center' }));
      const prompt = await measure(v.prompt(part));
      expect(prompt.y).toBeGreaterThan(top + 66);
      const check = await sample(page);
      await check(v.prompt(part), true);
      await check(page.locator(`#part-${part} .ResponseEditor__head`), false, 'middle');
      await check(v.tool(part, 'bold'), false);
      await check(v.box(part), false);
      expect((await measure(v.band)).y).toBe(top);
    }
  });
  await shot('s8-reader-prompts', 'viewport');
  await checkRequirement('UI-LNR-04', async () => {
    await v.right.evaluate(node => { node.scrollTop = 0; });
    await v.left.hover();
    await maskOn(v, v.left);
    await expect(v.right).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await maskOn(v, v.right);
    expect((await measure(v.band)).y + 33).toBeCloseTo(pane.y + pane.height / 2 + 22, 0);
    await page.mouse.move(pane.x + 12, pane.y + pane.height - 4);
    await page.keyboard.press('ArrowDown');
    expect(await v.right.evaluate(node => node.scrollTop)).toBe(22);
    expect(await v.left.evaluate(node => node.scrollTop)).toBe(0);
  });
});

test('a part jump focuses the editor after the menu closes, leaving the reading keys with the correct pane', {
  tag: ['@DEC-53', '@DEC-59', '@DEC-60', '@DEC-64', '@UI-FRQ-15', '@UI-KEY-18'],
}, async ({ page, appUrl }) => {
  const v = await open(page, appUrl);
  await v.tab('S1').click();
  await v.pill.click();
  const content = page.locator('.ExamFrame__content');
  await checkRequirement('DEC-59', async () => {
    await expect(content).toHaveAttribute('inert', '');
    await page.locator('.Navigator [data-part="C"]').click();
    await expect(content).not.toHaveAttribute('inert');
    await expect(v.box('C')).toBeFocused();
    await expect(v.pill).toHaveText('Part C of E');
  });
  await maskOn(v, v.left);
  await v.prompt('C').hover();
  await maskOn(v, v.right);
  const at = (await measure(v.band)).y;
  await checkRequirement('DEC-53', async () => {
    await v.box('C').hover();
    await page.keyboard.type('first');
    await page.keyboard.press('Enter');
    await page.keyboard.type('second');
    const caretLine = () => page.evaluate(() => document.getSelection()?.focusNode?.textContent);
    await page.keyboard.press('ArrowUp');
    await expect.poll(caretLine).toBe('first');
    await page.keyboard.press('ArrowDown');
    await expect.poll(caretLine).toBe('second');
    await page.keyboard.press('End');
    await page.keyboard.press('Shift+ArrowLeft');
    await expect.poll(() => page.evaluate(() => window.getSelection()?.toString())).toBe('d');
    expect((await measure(v.band)).y).toBe(at);
  });
  await checkRequirement('UI-KEY-18', async () => {
    await pressCode(page, 'Comma', ['Control']);
    await pressCode(page, 'KeyK');
    await expect(v.tool('C', 'bold')).toBeFocused();
    await page.keyboard.press('ArrowRight');
    await expect(v.tool('C', 'italic')).toBeFocused();
    for (const key of ['ArrowUp', 'ArrowDown']) {
      await page.keyboard.press(key);
      await expect(v.tool('C', 'italic')).toBeFocused();
    }
    expect((await measure(v.band)).y).toBe(at);
    await page.keyboard.press('Enter');
    await expect(v.box('C').locator('em')).toHaveText('d');
    await page.keyboard.press('Escape');
    await expect(v.box('C')).toBeFocused();
  });
  await v.left.hover();
  await page.keyboard.press('ArrowDown');
  await maskOn(v, v.left);
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await expect(v.box('D')).toBeFocused();
  await maskOn(v, v.left);
  await checkRequirement('DEC-60', async () => {
    await v.pill.click();
    await page.getByRole('button', { name: text.goToReview }).click();
    await expect(v.masks).toHaveCount(0);
    await page.locator('.ReviewCard [data-part="C"]').click();
    await expect(v.box('C')).toBeFocused();
    await expect(v.tab('S1')).toHaveAttribute('aria-selected', 'true');
    await expect(v.box('C').locator('em')).toHaveText('d');
    await maskOn(v, v.left);
  });
});

// A drag from just inside the first glyph to just inside the fifth. The endpoints are read from the actual
// run to allow for the different browser fonts. Selecting through the mask must also work after typing.
async function selectFive(page: Page, block: Locator) {
  const run = block.locator('[data-apcy-o]').first();
  const rect = await run.evaluate(element => {
    const range = document.createRange();
    range.setStart(element.firstChild!, 0);
    range.setEnd(element.firstChild!, 5);
    const { left, right, top, height } = range.getBoundingClientRect();
    return { left, right, y: top + height / 2 };
  });
  await page.mouse.move(rect.left + 1, rect.y);
  await page.mouse.down();
  await page.mouse.move(rect.right - 1, rect.y, { steps: 6 });
  await page.mouse.up();
  await expect.poll(() => page.evaluate(() => document.getSelection()?.toString())).toBe((await run.textContent())!.slice(0, 5));
}

test('selecting a source or prompt through the mask saves distinct notes, selecting a response cannot', {
  tag: ['@UI-FRQ-15', '@DEC-47', '@DEC-51', '@DEC-53', '@UI-ANN-17'],
}, async ({ page, appUrl, shot }) => {
  const v = await open(page, appUrl);
  await v.box('A').click();
  await page.keyboard.type('my response');
  await page.keyboard.press('Control+a');
  await v.annotate.click();
  await expect(page.locator('.AnnotateHint')).toHaveText(text.annotateNeedsSelection);
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  const source = page.locator('[data-source="S1"] .SourceBlock__blocks');
  const note = page.getByRole('textbox', { name: text.note });
  const targets = [[source, v.left, 'source note'], [v.prompt('A'), v.right, 'prompt note']] as const;
  await checkRequirement('UI-FRQ-15', async () => {
    for (const [block, pane, value] of targets) {
      await selectFive(page, block);
      await maskOn(v, pane);
      await v.annotate.click();
      await note.fill(value);
      await maskOn(v, pane);
      const mask = await measure(v.masks);
      expect(mask.y + mask.height).toBeLessThanOrEqual((await measure(page.locator('.AnnotationSheet'))).y + 0.5);
      const band = await measure(v.band);
      await note.press('ArrowUp');
      expect((await measure(v.band)).y).toBe(band.y);
      if (pane === v.right) await shot('s8-reader-note', 'viewport');
      await page.getByRole('button', { name: text.save, exact: true }).click();
      await expect(block.locator('mark').first()).toBeVisible();
    }
  });
  await checkRequirement('DEC-51', async () => {
    await v.tab('S1').click();
    for (const [block, pane, value] of targets) {
      await block.locator('mark').first().click();
      await expect(note).toHaveValue(value);
      await maskOn(v, pane);
      await page.keyboard.press('Escape');
    }
    await expect(v.box('A')).toHaveText('my response');
  });
});

// ADR 0001 §13: the effective viewport of the default desktop window at the host's page zoom.
for (const zoom of [0.8, 1.25, 1.5, 2]) {
  const viewport = { width: Math.round(1280 / zoom), height: Math.round(768 / zoom) };
  test.describe(`Section II at ${zoom * 100}% (${viewport.width}×${viewport.height})`, () => {
    test.use({ viewport, deviceScaleFactor: zoom });
    test('the reader stays in the active pane and the focused editor and toolbar are reachable', {
      tag: ['@DEC-02', '@DEC-10', '@DEC-53', '@UI-LNR-03', '@UI-ZM-02', '@UI-FRQ-15'],
    }, async ({ page, appUrl, shot }) => {
      const v = await open(page, appUrl);
      await checkRequirement('DEC-02', async () => {
        expect(await page.evaluate(() => window.devicePixelRatio)).toBeCloseTo(zoom);
        await v.tab('all').press('End');
        await expect(v.tab('S6')).toBeInViewport({ ratio: 0.99 });
        await page.keyboard.press('Tab');
        await expect(v.left).toBeFocused();
        await maskOn(v, v.left);
        const tabs = await measure(page.getByRole('tablist'));
        expect((await measure(v.masks)).y).toBeCloseTo(tabs.y + tabs.height, 0);
        await v.right.focus();
        await maskOn(v, v.right);
        const pane = await measure(v.right);
        for (let i = 0; i < Math.ceil(pane.height / 44); i++) await page.keyboard.press('ArrowDown');
        await expect(v.band).toBeInViewport({ ratio: 0.99 });
        await maskOn(v, v.right);
      });
      await checkRequirement('DEC-10', async () => {
        await page.getByRole('button', { name: text.next, exact: true }).press('Enter');
        await expect(v.box('B')).toBeFocused();
        await expect(v.box('B')).toBeInViewport({ ratio: 0.99 });
        await page.keyboard.type('text');
        await page.keyboard.press('Alt+F10');
        await page.keyboard.press('End');
        const last = v.tool('B', 'indent');
        await expect(last).toBeFocused();
        await expect(last).toBeInViewport({ ratio: 0.99 });
        await maskOn(v, v.right);
        if (zoom === 2) await shot('s8-reader-zoom-200', 'viewport');
      });
    });
  });
}
