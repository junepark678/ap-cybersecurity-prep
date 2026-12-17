import type { Locator, Page } from '@playwright/test';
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

async function selectOffsets(page: Page, id: string, start: number, end: number) {
  await page.locator('#select-scope').fill(id);
  await page.locator('#select-start').fill(String(start));
  await page.locator('#select-end').fill(String(end));
  await page.locator('#select-offsets').click();
  await expect(page.locator('#selection-readout')).toHaveAttribute('data-start', String(start));
  await expect(page.locator('#selection-readout')).toHaveAttribute('data-end', String(end));
}

test('mouse selection across log rows survives rewrap and a remount at 200% zoom', {
  tag: ['@DEC-02', '@DEC-41', '@DEC-51', '@UI-SPLIT-09', '@UI-ANN-20', '@UI-ANN-23'],
}, async ({ page, appUrl, shot }) => {
  await open(page, appUrl);
  const id = 'fx-full--q5-stimulus';
  const log = scope(page, id);
  const original = (await log.textContent())!;
  const rows = log.locator('.Log__text');
  const longRow = rows.nth(1);
  await longRow.evaluate(row => row.scrollIntoView({ block: 'center' }));
  const from = (await rows.first().boundingBox())!;
  const to = (await rows.nth(2).boundingBox())!;
  await page.mouse.move(from.x + 18, from.y + 13);
  await page.mouse.down();
  await page.mouse.move(to.x + 86, to.y + 11, { steps: 10 });
  await page.mouse.up();
  const dragged = await page.evaluate(() => document.getSelection()!.toString());
  const readout = page.locator('#selection-readout');
  await expect.poll(async () => (await readout.getAttribute('data-text'))?.replace(/\s+/g, '')).toBe(dragged.replace(/\s+/g, ''));
  const start = Number(await readout.getAttribute('data-start'));
  const end = Number(await readout.getAttribute('data-end'));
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
    expect((await longRow.boundingBox())!.height).toBeGreaterThan(height);
    expect(await painted(log)).toBe(expected);
  });
  await shot('log-narrow', longRow);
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
    await page.evaluate(() => {
      const stem = document.querySelector('[data-apcy-scope="fx-full--q1-stem"] [data-apcy-o]')!;
      const choice = document.querySelector('[data-apcy-scope="fx-full--q1-option-A"] [data-apcy-o]')!;
      document.getSelection()!.setBaseAndExtent(stem.firstChild!, 1, choice.firstChild!, 1);
    });
    await expect(page.locator('#selection-readout')).toHaveAttribute('data-scope', 'fx-full--q1-stem');
    await page.locator('#paint-selection').click();
    await expect(page.locator('#pane mark')).toHaveCount(0);
    await selectOffsets(page, 'fx-full--s1-directions', 0, 5);
    await page.locator('#paint-selection').click();
    await expect(page.locator('#pane mark')).toHaveCount(0);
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
