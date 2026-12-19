import type { Locator, Page } from '@playwright/test';
import { annotationScope, defaultStyle } from '../src/annotations/index.ts';
import { text } from '../src/text/catalogue.ts';
import { questionPackage, resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { expect, test } from './fixtures.ts';
import { checkRequirement, expectStyle } from './harness.ts';

// ADR 0002: model 200% webview zoom in a 1280 × 768 window by halving its effective CSS viewport.
const normal = { width: 1280, height: 768 };
const zoomed = { width: 640, height: 384 };

async function open(page: Page, appUrl: string) {
  await page.setViewportSize(normal);
  await page.goto(new URL('gallery-blocks.html', appUrl).href);
  await expect(page.locator('#stage')).toHaveAttribute('data-ready', 'true');
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}
const scope = (page: Page, id: string) => page.locator('[data-apcy-scope="' + id + '"]');
const switchExam = (page: Page, id: string) => page.locator('#content-toggle [data-value="' + id + '"]').click();
const painted = (root: Locator, order = 1) => root.locator('[data-apcy-mark~="' + order + '"]').evaluateAll(
  marks => marks.map(mark => mark.textContent).join(''),
);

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

async function selectOffsets(page: Page, id: string, start: number, end: number) {
  await page.locator('#select-scope').fill(id);
  await page.locator('#select-start').fill(String(start));
  await page.locator('#select-end').fill(String(end));
  await page.locator('#select-offsets').click();
  await expect(page.locator('#selection-readout')).toHaveAttribute('data-start', String(start));
  await expect(page.locator('#selection-readout')).toHaveAttribute('data-end', String(end));
}

test('mouse selection across log rows survives sideways scrolling and a remount at 200% zoom', {
  tag: ['@DEC-02', '@DEC-41', '@DEC-51', '@UI-SPLIT-09', '@UI-ANN-20', '@UI-ANN-23'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  const id = 'fx-full--q5-stimulus';
  const log = scope(page, id);
  const original = (await log.textContent())!;
  const rows = log.locator('.Log__text');
  const longRow = rows.nth(1);
  const from = original.indexOf('2026-01-01T00:00:00Z') + 11;
  const to = original.indexOf('2026-01-01T00:00:02Z') + 19;
  await drag(page, [id, from], [id, to]);
  const dragged = await settledSelection(page);
  const readout = page.locator('#selection-readout');
  await expect.poll(async () => (await readout.getAttribute('data-text'))?.replace(/\s+/g, '')).toBe(dragged.replace(/\s+/g, ''));
  const start = Number(await readout.getAttribute('data-start'));
  const end = Number(await readout.getAttribute('data-end'));
  expect(Math.abs(start - from)).toBeLessThanOrEqual(1);
  expect(Math.abs(end - to)).toBeLessThanOrEqual(1);
  const expected = original.slice(start, end);
  await checkRequirement('UI-SPLIT-09', async () => {
    expect(expected).toContain((await longRow.textContent())!);
    expect(expected).toContain('event 1');
    expect(end).toBeGreaterThan(original.indexOf((await rows.nth(2).textContent())!));
    await page.locator('#paint-selection').click();
    await expect.poll(() => painted(log)).toBe(expected);
    expect(await page.evaluate(() => document.getSelection()!.isCollapsed)).toBe(true);
  });
  await checkRequirement('DEC-41', async () => {
    await expect(log.locator('.Log__n mark')).toHaveCount(0);
    expect(await rows.locator('mark').count()).toBe(3);
    expect(await log.textContent()).toBe(original);
  });
  await expectStyle(log.locator('mark').first(), 'background-color', 'UI-ANN-23');
  await shot('log-mouse', log);
  const height = (await longRow.boundingBox())!.height;
  await page.locator('#width-toggle [data-value="narrow"]').click();
  await checkRequirement('DEC-51', async () => {
    const box = log.locator('.Log__rows');
    expect(await box.evaluate(node => { node.scrollLeft = node.scrollWidth; return node.scrollLeft; })).toBeGreaterThan(0);
    expect((await longRow.boundingBox())!.height).toBe(height);
    await expect(log.locator('.Log__n mark')).toHaveCount(0);
    expect(await painted(log)).toBe(expected);
  });
  await shot('log-narrow', log);
  await page.setViewportSize(zoomed);
  await page.locator('#width-toggle [data-value="column"]').click();
  await switchExam(page, 'fx-mini');
  await checkRequirement('UI-ANN-20', async () => {
    await expect(log).toHaveCount(0);
    await expect(page.locator('#pane mark')).toHaveCount(0);
  });
  await switchExam(page, 'fx-full');
  await checkRequirement('DEC-02', async () => {
    expect(await page.evaluate(() => [innerWidth, innerHeight])).toEqual([640, 384]);
    await expect.poll(() => painted(log)).toBe(expected);
    expect(await log.locator('mark').first().getAttribute('data-apcy-o')).toBe(String(start));
  });
  await shot('log-restored-200', log);
});

test('the selected repetition and an overlap survive remount at 200% and independent removal', {
  tag: ['@DEC-02', '@DEC-48', '@DEC-49', '@DEC-50', '@DEC-51', '@UI-ANN-14'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await switchExam(page, 'fx-mini');
  const id = 'fx-mini--q1-stem';
  const root = scope(page, id);
  const text = (await root.textContent())!;
  const word = 'placeholder wording';
  const second = text.indexOf(word, text.indexOf(word) + word.length);
  expect(second).toBeGreaterThan(text.indexOf(word));
  await selectOffsets(page, id, second, second + word.length);
  await page.locator('#paint-selection').click();
  await checkRequirement('DEC-51', async () => {
    await expect(root.locator('mark')).toHaveText(word);
    await expect(root.locator('mark')).toHaveAttribute('data-apcy-o', String(second));
  });
  const start = second + 'placeholder '.length;
  const end = start + 'wording that exists'.length;
  await selectOffsets(page, id, start, end);
  await page.locator('#paint-selection').click();
  await page.setViewportSize(zoomed);
  await switchExam(page, 'fx-full');
  await expect(root).toHaveCount(0);
  await switchExam(page, 'fx-mini');
  await checkRequirement('DEC-02', async () => {
    await expect(root.locator('[data-apcy-mark="1 2"]')).toHaveText('wording');
    expect(await painted(root, 1)).toBe(word);
    expect(await painted(root, 2)).toBe(text.slice(start, end));
  });
  await shot('overlap-restored-200', root);
  await selectOffsets(page, id, start, end);
  await page.locator('#remove-highlight').click();
  await checkRequirement('DEC-50', async () => {
    await expect(root.locator('mark')).toHaveCount(1);
    expect(await painted(root, 1)).toBe('');
    expect(await painted(root, 2)).toBe(text.slice(start, end));
  });
  await checkRequirement('DEC-48', () => expect(root.locator('mark')).toHaveCSS('background-color', 'rgb(194, 226, 249)'));
  await checkRequirement('DEC-49', async () => {
    expect(await page.evaluate(() => document.getSelection()!.isCollapsed)).toBe(true);
    const edge = await root.locator('mark').evaluate(element => getComputedStyle(element).boxShadow);
    expect(edge).toContain('inset');
    expect(edge).toContain('-2px');
    expect(edge).toContain('rgb(28, 28, 28)');
  });
  await checkRequirement('UI-ANN-14', async () => expect(await root.textContent()).toBe(text));
  await shot('overlap-removed-200', root);
});

test('only reading scopes accept anchors, including a source table across cells', {
  tag: ['@DEC-47', '@DEC-53', '@UI-FRQ-15'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  await checkRequirement('DEC-47', async () => {
    for (const id of ['fx-full--s1-directions', 'fx-full--s2-directions', 'fx-full--q1-explanation']) {
      await selectOffsets(page, id, 0, 5);
      await page.locator('#paint-selection').click();
      await expect(page.locator('#pane mark')).toHaveCount(0);
    }
  });
  const table = scope(page, 'fx-full--source-S2');
  await table.evaluate(root => {
    const cells = root.querySelectorAll('tbody td [data-apcy-o]');
    document.getSelection()!.setBaseAndExtent(cells[2].firstChild!, 4, cells[0].firstChild!, 1);
  });
  await page.locator('#paint-selection').click();
  await checkRequirement('DEC-53', async () => {
    await expect(table.locator('td mark')).toHaveCount(3);
    expect(await painted(table)).toBe(['1', '10.0.0.1', '10.0'].join(''));
    await expect(table.locator('.Table__n mark')).toHaveCount(0);
  });
  await page.setViewportSize(zoomed);
  await switchExam(page, 'fx-mini');
  await switchExam(page, 'fx-full');
  await checkRequirement('UI-FRQ-15', async () => {
    await expect(table.locator('td mark')).toHaveText(['1', '10.0.0.1', '10.0']);
  });
  await shot('table-restored-200', table);
});

test('triple-click selects the entire stem and dragging through a label into a choice clips to the stem', {
  tag: ['@DEC-47', '@DEC-48'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  const stem = 'fx-full--q1-stem';
  const choice = 'fx-full--q1-option-A';
  const root = scope(page, stem);
  const text = (await root.textContent())!;
  const option = scope(page, choice);
  const paint = page.locator('#paint-selection');
  const point = await charBox(page, stem, 3, true);
  await page.mouse.click(point.x + point.width / 2, point.y + point.height / 2, { clickCount: 3 });
  expect((await settledSelection(page)).trim()).toBe(text);
  await paint.click();
  await checkRequirement('DEC-47', async () => {
    await expect(root.locator('mark')).toHaveText(text);
    await expect(option.locator('mark')).toHaveCount(0);
  });
  await checkRequirement('DEC-48', async () => {
    const edge = await root.locator('mark').evaluate(mark => getComputedStyle(mark).boxShadow);
    expect(edge).toContain('rgb(200, 184, 122)');
    expect(edge).toContain('-1px');
    expect(edge).toContain('inset');
  });
  await shot('triple-click', root);
  const start = text.indexOf('stem');
  // The next heading is outside every scope. A drag ending inside it still selects the stem tail.
  const from = await charBox(page, stem, start, true);
  const label = (await page.locator('[data-scope-id="' + choice + '"] h3').boundingBox())!;
  await page.mouse.move(from.x + from.width / 4, from.y + from.height / 2);
  await page.mouse.down();
  await page.mouse.move(label.x + 20, label.y + label.height / 2, { steps: 12 });
  await page.mouse.up();
  const throughLabel = await settledSelection(page);
  expect(throughLabel.trim().length).toBeGreaterThan(text.slice(start).length);
  await paint.click();
  await expect.poll(() => painted(root, 2)).toBe(text.slice(start));

  await drag(page, [stem, start], [choice, 8]);
  const selected = await settledSelection(page);
  expect(selected).toContain(text.slice(start));
  expect(selected.endsWith((await option.textContent())!.slice(0, 8))).toBe(true);
  await paint.click();
  await checkRequirement('DEC-47', async () => {
    await expect.poll(() => painted(root, 3)).toBe(text.slice(start));
    await expect(option.locator('mark')).toHaveCount(0);
    expect(await painted(root, 1)).toBe(text);
    // Remove just the full-paragraph record to expose the two coincident clipped ranges.
    await selectOffsets(page, stem, 0, start);
    await page.locator('#remove-highlight').click();
    await expect(root.locator('mark')).toHaveAttribute('data-apcy-mark', '2 3');
    await expect(root.locator('mark')).toHaveText(text.slice(start));
    await expect(root.locator('mark')).toHaveAttribute('data-apcy-o', String(start));
    await shot('stem-clipped', root);
  });
  // Drag backwards to the stem’s end. Only the option has text after clipping.
  await page.evaluate(() => {
    const stem = document.querySelector('[data-apcy-scope="fx-full--q1-stem"]')!;
    const choice = document.querySelector('[data-apcy-scope="fx-full--q1-option-A"] [data-apcy-o]')!;
    document.getSelection()!.setBaseAndExtent(choice.firstChild!, 5, stem, stem.childNodes.length);
  });
  await paint.click();
  await expect.poll(() => painted(option, 4)).toBe((await option.textContent())!.slice(0, 5));
  expect(await painted(root, 4)).toBe('');
});

test('a mouse double-click selects only the second occurrence and two overlapping drags can be removed independently', {
  tag: ['@DEC-50', '@DEC-51'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  const id = 'fx-full--source-S1';
  const root = scope(page, id);
  const text = (await root.textContent())!;
  const second = text.indexOf('placeholder entry', text.indexOf('placeholder entry') + 1);
  expect(second).toBeGreaterThan(0);
  const point = await charBox(page, id, second + 3, true);
  await page.mouse.dblclick(point.x + point.width / 2, point.y + point.height / 2);
  expect(await settledSelection(page)).toBe('placeholder');
  await page.locator('#paint-selection').click();
  await checkRequirement('DEC-51', async () => {
    await switchExam(page, 'fx-mini');
    await switchExam(page, 'fx-full');
    await expect(root.locator('mark')).toHaveText('placeholder');
    await expect(root.locator('mark')).toHaveAttribute('data-apcy-o', String(second));
  });

  const row = (n: number) => text.indexOf(`2026-01-01T00:0${n}:00Z`);
  const ranges = [[row(1) + 4, row(2) + 30], [row(2) + 12, row(3) + 20]];
  for (const [from, to] of ranges) {
    await drag(page, [id, from], [id, to]);
    const selected = await settledSelection(page);
    expect(selected.replace(/\s+/g, '')).toBe(text.slice(from, to).replace(/\s+/g, ''));
    await page.locator('#paint-selection').click();
  }
  await checkRequirement('DEC-50', async () => {
    await expect(root.locator('mark mark')).toHaveCount(0);
    await expect(root.locator('[data-apcy-mark="2 3"]')).toHaveText(text.slice(ranges[1][0], ranges[0][1]));
    expect(await painted(root, 2)).toBe(text.slice(...ranges[0]));
    expect(await painted(root, 3)).toBe(text.slice(...ranges[1]));
    await shot('overlap-three', root);
    // The third range also contains the first record. Select a tail beyond that word
    // so the gallery's "remove first" action leaves the earlier duplicate in place.
    for (const [index, [, end]] of ranges.entries()) {
      await selectOffsets(page, id, end - 3, end);
      await page.locator('#remove-highlight').click();
      await expect.poll(() => painted(root, index + 2)).toBe('');
      if (index === 0) expect(await painted(root, 3)).toBe(text.slice(...ranges[1]));
      expect(await painted(root)).toBe('placeholder');
    }
    await expect(root.locator('mark')).toHaveCount(1);
  });
});

test('a response editor, a note field and a stale document selection under field focus cannot create marks', {
  tag: ['@DEC-47', '@DEC-53'],
}, async ({ page, appUrl }) => {
  await open(page, appUrl);
  // Real editing hosts outside the gallery's Preact root, with no test controls in the app.
  await page.evaluate(() => {
    const note = document.createElement('textarea');
    note.id = 'annotation-note';
    note.value = 'Private note';
    const editor = document.createElement('div');
    editor.contentEditable = 'true';
    editor.id = 'response-editor';
    editor.textContent = 'Private response';
    document.body.prepend(note, editor);
  });
  const paint = page.locator('#paint-selection');
  const note = page.locator('#annotation-note');
  const editor = page.locator('#response-editor');
  await checkRequirement('DEC-53', async () => {
    await editor.click();
    await editor.selectText();
    expect(await settledSelection(page)).toBe('Private response');
    await paint.click();
    await expect(page.locator('#pane mark')).toHaveCount(0);
    await note.click();
    await note.selectText();
    expect(await note.evaluate(node => (node as HTMLTextAreaElement).selectionEnd - (node as HTMLTextAreaElement).selectionStart)).toBeGreaterThan(0);
    await paint.click();
    await expect(page.locator('#pane mark')).toHaveCount(0);
  });
  await checkRequirement('DEC-47', async () => {
    await note.evaluate(field => {
      const stem = document.querySelector('[data-apcy-scope="fx-full--q1-stem"] [data-apcy-o]')!.firstChild!;
      document.getSelection()!.setBaseAndExtent(stem, 0, stem, 5);
      (field as HTMLTextAreaElement).focus();
    });
    await expect(note).toBeFocused();
    await paint.click();
    await expect(page.locator('#pane mark')).toHaveCount(0);
  });
});

test('the question screen restores a shared set across navigation and isolates question marks after reload', {
  tag: ['@DEC-51', '@UI-ANN-20'],
}, async ({ page, appUrl, shot }) => {
  const pack = questionPackage();
  const record = sittingRecord({ pack, index: 9 });
  const shared = (pack.section1.questions[9].stimulus as { ref: string }).ref;
  const set = annotationScope.stimulus(shared);
  const stem = annotationScope.stem(10);
  const choice = annotationScope.choice(10, 'A');
  const item = (scope: string, order: number, end = 5, endBlock = '0') => ({
    order, style: defaultStyle, note: 'Check', anchor: { scope, start: 0, end, startBlock: '0', endBlock },
  });
  record.attempt!.annotations = {
    [stem]: { v: 1, items: [item(stem, 1), item(stem, 4, 999)] },
    [choice]: { v: 1, items: [item(choice, 2), item(choice, 5, 8, '1')] },
    [set]: { v: 1, items: [item(set, 3)] },
  };
  await page.setViewportSize(zoomed);
  await seedSitting(page, record);
  await page.goto(appUrl);
  await resumeFromHome(page, record.attempt!.id);
  const stimulus = scope(page, 'stimulus-' + shared);
  const question = scope(page, 'q10-stem');
  const answer = scope(page, 'q10-option-A');
  const allMarks = page.locator('.SplitPanes mark');
  await checkRequirement('DEC-51', async () => {
    await expect(allMarks).toHaveCount(3);
    await expect(question.locator('mark')).toHaveText('Place');
    await expect(answer.locator('mark')).toHaveText((await answer.textContent())!.slice(0, 5));
    await expect(stimulus.locator('mark')).toHaveText('Place');
    await expect(page.locator('.SplitPanes__scroll--left mark')).toHaveText('Place');
    const originalMark = await stimulus.locator('mark').elementHandle();
    // Stale records cannot partially paint the remaining text, even over a valid mark.
    await expect(page.locator('[data-apcy-mark~="4"], [data-apcy-mark~="5"]')).toHaveCount(0);
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await expect(scope(page, 'q11-stem')).toBeAttached();
    await expect(allMarks).toHaveCount(1);
    expect(await originalMark.evaluate(mark => mark.isConnected)).toBe(true);
    expect(await painted(stimulus, 3)).toBe('Place');
  });
  await checkRequirement('UI-ANN-20', async () => {
    await page.getByRole('button', { name: text.back, exact: true }).click();
    await expect(question.locator('mark')).toHaveText('Place');
    await page.reload();
    await resumeFromHome(page, record.attempt!.id);
    await expect(allMarks).toHaveCount(3);
    expect(await painted(stimulus, 3)).toBe('Place');
    expect(await painted(question, 1)).toBe('Place');
    expect(await painted(answer, 2)).toBe((await answer.textContent())!.slice(0, 5));
    await shot('question-reloaded-200', 'viewport');
  });
});
