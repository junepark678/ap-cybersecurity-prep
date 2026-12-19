import type { Locator } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { measure } from './harness.ts';
import { resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { VIEWPORTS } from './viewports.ts';
import { text } from '../src/text/catalogue.ts';

// A locator click or hover can scroll the missing footer into view. Inspect the pane's client box and
// hit-test the labels before moving the pointer or pressing a key.
async function expectPicker(picker: Locator, name: string, code: string) {
  await expect(picker.locator('.SymbolPicker__name')).toHaveText(name);
  await expect(picker.locator('.SymbolPicker__code')).toHaveText(code);
  const problems = await picker.evaluate(dialog => {
    const pane = dialog.closest<HTMLElement>('.SplitPanes__scroll')!;
    const grid = dialog.querySelector<HTMLElement>('.SymbolPicker__grid')!;
    const failures = [];
    for (const node of [pane, grid, dialog]) {
      if (node.scrollWidth > node.clientWidth || node.scrollLeft) failures.push(`${node.className} overflows horizontally`);
    }
    const check = (node: Element, container: HTMLElement) => {
      const r = node.getBoundingClientRect(), view = container.getBoundingClientRect();
      const left = view.left + container.clientLeft, top = view.top + container.clientTop;
      if (r.left < Math.max(0, left) - 0.5 || r.right > Math.min(innerWidth, left + container.clientWidth) + 0.5 ||
          r.top < Math.max(0, top) - 0.5 || r.bottom > Math.min(innerHeight, top + container.clientHeight) + 0.5)
        failures.push(`${node.className} clipped by ${container.className}`);
      if (!node.contains(document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2)))
        failures.push(`${node.className} covered`);
    };
    check(dialog, pane);
    for (const node of dialog.querySelectorAll('select, [role="status"], .SymbolPicker__name, .SymbolPicker__code')) check(node, pane);
    check(grid.querySelector('.is-pointed')!, grid);
    return failures;
  });
  expect(problems).toEqual([]);
}

for (const viewport of VIEWPORTS) {
  for (const share of viewport.width === 960 ? [30, 50, 70] : [50]) {
    const size = `${viewport.width}x${viewport.height}-split${share}`;
    test(`picker fits on opening in parts A–E at ${size}`, { tag: ['@UI-FRQ-08', '@DEC-62'] }, async ({ page, appUrl, shot }) => {
      await page.setViewportSize(viewport);
      const id = 'picker-placement';
      await seedSitting(page, sittingRecord({ id, section: 'II' }));
      await page.goto(appUrl);
      await resumeFromHome(page, id);
      await page.evaluate(() => document.fonts.ready);
      if (share !== 50) await page.getByRole('separator', { name: text.resizePanes }).press(share === 70 ? 'End' : 'Home');

      for (const part of 'ABCDE') {
        if (part !== 'A') await page.getByRole('button', { name: text.next, exact: true }).click();
        const editor = page.locator(`#part-${part}`);
        const box = editor.getByRole('textbox');
        const picker = editor.getByRole('dialog', { name: text.symbolsTitle });
        const cells = picker.getByRole('button');
        await box.focus();
        await page.keyboard.type('axb');
        await page.keyboard.press('ArrowLeft');
        await page.keyboard.press('Shift+ArrowLeft');
        await editor.getByRole('button', { name: text.toolSymbols }).click();
        await expect(cells.first()).toBeFocused();
        await expectPicker(picker, 'Copyright sign', 'U+00A9');
        const second = await measure(cells.nth(1));
        await page.mouse.move(second.x + second.width / 2, second.y + second.height / 2);
        await expectPicker(picker, 'Registered sign', 'U+00AE');
        if (part === 'A' || part === 'E') await shot(`${size}-${part}-pointer`, 'viewport');
        await page.keyboard.press('Escape');
        await expect(box).toBeFocused();
        expect(await page.evaluate(() => getSelection()?.toString())).toBe('x');

        await page.keyboard.press('Control+Shift+Slash');
        await expect(cells.first()).toBeFocused();
        await expectPicker(picker, 'Copyright sign', 'U+00A9');
        await page.keyboard.press('End');
        const columns = await cells.evaluateAll(nodes => nodes.filter(node => node.getBoundingClientRect().top === nodes[0].getBoundingClientRect().top).length);
        await expect(cells.nth(columns - 1)).toBeFocused();
        await page.keyboard.press('ArrowDown');
        await expect(cells.nth(2 * columns - 1)).toBeFocused();
        await page.keyboard.press('Control+End');
        await expect(cells.last()).toBeFocused();
        // Leave the mouse where it was before Escape, including while the grid scrolls under it.
        await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
        await expectPicker(picker, 'Interrobang', 'U+203D');
        if (part === 'E') await shot(`${size}-${part}-keyboard`, 'viewport');
        await page.keyboard.press('Enter');
        await expect(box).toBeFocused();
        await expect(box).toHaveText('a‽b');
        await page.keyboard.type('!');
        await expect(box).toHaveText('a‽!b');
        await editor.getByRole('button', { name: text.toolSymbols }).click();
        await cells.nth(1).click();
        await expect(box).toBeFocused();
        await expect(box).toHaveText('a‽!®b');
      }
    });
  }
}

test('a resized picker keeps the focused glyph visible and Escape reveals a deep selection', { tag: ['@UI-FRQ-08', '@DEC-62'] }, async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await seedSitting(page, sittingRecord({ section: 'II' }));
  await page.goto(appUrl);
  await resumeFromHome(page);
  await page.getByRole('separator', { name: text.resizePanes }).press('End');
  const box = page.locator('#part-E-box');
  await box.focus();
  await page.keyboard.insertText('word '.repeat(500) + 'x');
  await page.keyboard.press('Shift+ArrowLeft');
  await page.keyboard.press('Control+Shift+Slash');
  const picker = page.getByRole('dialog', { name: text.symbolsTitle });
  await expect(picker.getByRole('button').first()).toBeFocused();
  await page.keyboard.press('Control+End');
  await expectPicker(picker, 'Interrobang', 'U+203D');
  for (const viewport of [{ width: 960, height: 540 }, { width: 640, height: 384 }, { width: 480, height: 270 }]) {
    await page.setViewportSize(viewport);
    await expect(picker).toBeInViewport({ ratio: 1 });
    await expectPicker(picker, 'Interrobang', 'U+203D');
  }
  await page.keyboard.press('Shift+Tab');
  const category = picker.getByRole('combobox');
  await expect(category).toBeFocused();
  await category.selectOption('text');
  await page.keyboard.press('Tab');
  await expect(picker.getByRole('button').first()).toBeFocused();
  await page.keyboard.press('Home');
  for (let i = 0; i < 5; i++) await page.keyboard.press('ArrowRight');
  await expectPicker(picker, 'Single right-pointing angle quotation mark', 'U+203A');
  await shot('narrow-long-name', 'viewport');
  await page.keyboard.press('Escape');
  await expect(box).toBeFocused();
  expect(await page.evaluate(() => getSelection()?.toString())).toBe('x');
  expect(await box.evaluate(node => {
    const range = getSelection()!.getRangeAt(0).getBoundingClientRect();
    const pane = node.closest('.SplitPanes__scroll')!.getBoundingClientRect();
    return range.top >= Math.max(0, pane.top) && range.bottom <= Math.min(innerHeight, pane.bottom) &&
      range.left >= 0 && range.right <= innerWidth;
  })).toBe(true);
});
