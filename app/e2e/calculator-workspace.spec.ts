import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { workspaceText as words, wt } from '../src/text/calculator-workspace.ts';

/**
 * The calculator (#717) on its bench, dist/gallery-calculator.html (development builds): the workspace
 * with the field (#715) and the graph (#716) in it, in a box of a given size, in the exam's look and the phone's. What
 * is typed is kept in local storage under one key, standing in for the attempt's `tools.calculator`.
 */
test.use({ deviceScaleFactor: 1 });

const KEY = 'apcy-calculator-bench';
const STATE_KEYS = ['angle', 'expressions', 'mode', 'tables', 'v', 'viewport'];
type Stored = { v: number; angle: string; mode: string; viewport: unknown; expressions: { id: string; text: string; visible: boolean }[]; tables: unknown[] };

const row = (text: string, id: number) => ({ id: `e${id}`, text, visible: true });
const seedOf = (texts: readonly string[], tables: unknown[] = [], angle = 'radians'): Stored =>
  ({ v: 1, angle, mode: 'graphing', viewport: null, tables, expressions: texts.map((text, index) => row(text, index + 1)) });

async function open(page: Page, appUrl: string, { query = '', width = 960, height = 540, seed }: { query?: string; width?: number; height?: number; seed?: Stored } = {}) {
  await page.setViewportSize({ width, height });
  if (seed) {
    await page.addInitScript(([key, value]) => {
      if (sessionStorage.getItem('seeded')) return;
      sessionStorage.setItem('seeded', '1');
      localStorage.setItem(key!, value!);
    }, [KEY, JSON.stringify(seed)]);
  }
  await page.goto(new URL(`gallery-calculator.html?bare${seed ? '' : '&fresh'}${query}`, appUrl).href);
  await expect(page.locator('.Wk')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

const stored = (page: Page) => page.evaluate(key => JSON.parse(localStorage.getItem(key) ?? 'null') as Stored | null, KEY);
const texts = async (page: Page) => (await stored(page))?.expressions.map(item => item.text);
const line = (page: Page, number: number) => page.locator('.WkRow').nth(number - 1);
const box = (page: Page, number: number) => page.getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
const result = (page: Page, number: number) => line(page, number).locator('.WkResult');
const part = (scope: Page | Locator, name: string) => scope.locator(`[data-part="${name}"]`);
const key = (page: Page, name: string) => page.locator(`.WkKey[data-key="${name}"]`);
const graph = (page: Page) => page.locator('.Wk__graph');

/** A new row at the end, with the caret in it. */
async function addRow(page: Page) {
  await part(page, 'add').click();
  await page.getByRole('menuitem', { name: words.expression, exact: true }).click();
}

async function typeRows(page: Page, rows: readonly string[]) {
  await box(page, 1).focus();
  for (const [index, text] of rows.entries()) {
    if (index) await page.keyboard.press('Enter');
    await page.keyboard.type(text);
  }
}

/** A finger on the page, as the pointer events a touch screen gives. */
async function touch(page: Page, target: Locator, type: 'pointerdown' | 'pointermove' | 'pointerup', x: number, y: number) {
  await target.evaluate((element, [name, clientX, clientY]) => {
    element.dispatchEvent(new PointerEvent(name as string, {
      pointerId: 7, pointerType: 'touch', isPrimary: true, button: 0, buttons: name === 'pointerup' ? 0 : 1, clientX: clientX as number, clientY: clientY as number,
      bubbles: true, cancelable: true, composed: true
    }));
  }, [type, x, y] as const);
}

test.describe('calculator workspace', () => {
  test('opens with one row, the caret in it, and nothing else but the bar', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await expect(page.locator('.WkRow')).toHaveCount(1);
    await expect(box(page, 1)).toBeFocused();
    await expect(graph(page)).toHaveCount(0);
    await expect(page.locator('.WkPad')).toHaveCount(0);
    await expect(part(page, 'delete')).toHaveCount(0);
    await expect(part(page, 'undo')).toHaveCount(0);
    await expect(page.locator('.Wk')).toHaveAttribute('data-arrange', 'rows');
    // Nothing is said on the page but the names of its parts.
    expect((await page.locator('.Wk').innerText()).trim()).toBe('');

    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870 });
    await expect(page.locator('.WkRow')).toHaveCount(1);
    await expect(box(page, 1)).toBeFocused();
    await expect(box(page, 1)).toHaveAttribute('inputmode', 'none');
    await expect(page.locator('.WkPad')).toBeVisible();
    await expect(graph(page)).toHaveCount(0);
  });

  test('shows a number at the end of its row and draws a row in x, with no modes', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    // A fraction is left with the arrow, as on paper.
    await typeRows(page, ['2/3']);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('+1/6');
    await expect(result(page, 1)).toHaveAttribute('data-value', '0.8333333333');
    await expect(graph(page)).toHaveCount(0);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await page.keyboard.type('y=x^2');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('-4x+1');
    await expect(graph(page)).toBeVisible();
    await expect(page.locator('.Wk')).toHaveAttribute('data-arrange', 'side');
    await expect(line(page, 2)).toHaveAttribute('data-curve', '');
    await expect(result(page, 2)).toHaveCount(0);
    // A tap on the number changes between the decimal and the fraction.
    await result(page, 1).click();
    await expect(result(page, 1).locator('.WkFraction__top')).toHaveText('5');
    await expect(result(page, 1).locator('.WkFraction__bottom')).toHaveText('6');
    await expect(box(page, 2)).toBeFocused();
    await result(page, 1).click();
    await expect(result(page, 1).locator('.WkNumber')).toHaveText('0.8333333333');
    // A power of ten where plain digits would be too many.
    await page.keyboard.press('Enter');
    await page.keyboard.type('6.02*10^23');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('*4');
    await expect(result(page, 3)).toHaveAttribute('data-value', '2.408×10^24');
    await expect(result(page, 3).locator('.WkNumber__power')).toHaveText('24');
    // The dot hides the curve, and the graph goes when nothing is left to draw.
    await part(line(page, 2), 'dot').click();
    await expect(line(page, 2)).toHaveAttribute('data-hidden', '');
    await expect(graph(page)).toHaveCount(0);
    await part(line(page, 2), 'dot').click();
    await expect(graph(page)).toBeVisible();

    const state = (await stored(page))!;
    expect(Object.keys(state).sort()).toEqual(STATE_KEYS);
    expect(state.v).toBe(1);
    expect(state.expressions.map(item => item.text)).toEqual(['2/3+1/6', 'y=x^2-4x+1', '6.02*10^23*4']);
  });

  test('makes a slider of a letter and moves the curve with it', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['y=ax+b']);
    await expect(line(page, 1).locator('[data-offer]')).toHaveText(['a', 'b']);
    await expect(part(line(page, 1), 'mark')).toHaveCount(0);
    await line(page, 1).locator('[data-offer="a"]').click();
    await line(page, 1).locator('[data-offer="b"]').click();
    expect(await texts(page)).toEqual(['y=ax+b', 'a = 1', 'b = 1']);
    await expect(line(page, 1)).toHaveAttribute('data-curve', '');
    await expect(graph(page)).toBeVisible();
    const slider = line(page, 2).getByRole('slider');
    await expect(slider).toHaveAttribute('aria-valuenow', '1');
    await slider.focus();
    await page.keyboard.press('ArrowRight');
    expect(await texts(page)).toEqual(['y=ax+b', 'a = 1.1', 'b = 1']);
    const track = (await slider.boundingBox())!;
    await page.mouse.move(track.x + track.width / 2, track.y + track.height / 2);
    await page.mouse.down();
    await page.waitForTimeout(1700);
    await page.mouse.move(track.x + track.width * 0.75, track.y + track.height / 2, { steps: 6 });
    await page.mouse.up();
    expect(await texts(page)).toEqual(['y=ax+b', 'a = 5', 'b = 1']);
    // One step back is the whole drag.
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=ax+b', 'a = 1.1', 'b = 1']);
  });

  test('types a table like a sheet, draws its points and fits them', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    await expect(page.locator('.WkRow--table')).toHaveCount(1);
    for (const cell of ['1', '2', '2', '4', '3', '6']) {
      await page.keyboard.type(cell);
      await page.keyboard.press('Enter');
    }
    await expect(graph(page)).toBeVisible();
    await part(page, 'fit').click();
    await page.getByRole('menuitemradio', { name: words.linear, exact: true }).click();
    await expect(part(page, 'equation')).toContainText('f(x) = 2x');
    await expect(part(page, 'r2')).toContainText('1');
    // The fit is a function the rows can ask. The table stands where the empty row stood, so the row is a new one.
    await addRow(page);
    await expect(box(page, 2)).toBeFocused();
    await page.keyboard.type('f(10)');
    await expect(result(page, 2)).toHaveAttribute('data-value', '20');
    const state = (await stored(page))!;
    expect(Object.keys(state).sort()).toEqual(STATE_KEYS);
    expect(state.tables[1]).toMatchObject({ kind: 'paired-data', id: 't1', rows: [['1', '2'], ['2', '4'], ['3', '6']], model: 'linear', fit: true });
  });

  for (const motion of ['no-preference', 'reduce'] as const) {
    test(`brings the points of a new table into the view as the caret leaves it, until the view is moved by hand (motion: ${motion})`, async ({ page, appUrl, shot }) => {
      await page.emulateMedia({ reducedMotion: motion });
      await open(page, appUrl, { query: '&look=exam' });
      const canvas = graph(page).locator('canvas');
      const view = async () => JSON.parse((await canvas.getAttribute('data-view'))!) as { xMin: number; xMax: number; yMin: number; yMax: number };
      const settled = () => expect(canvas).toHaveAttribute('data-render', 'done', { timeout: 15_000 });
      const table = async (cells: readonly string[]) => {
        await part(page, 'add').click();
        await page.getByRole('menuitem', { name: words.table, exact: true }).click();
        for (const cell of cells) {
          await page.keyboard.type(cell);
          await page.keyboard.press('Enter');
        }
      };
      const holds = (now: { xMin: number; xMax: number; yMin: number; yMax: number }, points: readonly (readonly [number, number])[]) =>
        points.every(([x, y]) => x > now.xMin && x < now.xMax && y > now.yMin && y < now.yMax);
      const points = [[1, 52], [3, 61], [5, 70]] as const;

      await table(points.flat().map(String));
      await settled();
      // While the caret is in the table nothing moves under the hand that types.
      const home = await view();
      expect(home.yMax).toBeLessThan(52);
      if (motion === 'no-preference') await shot('table-out-of-view', page.locator('.Wk'));
      await addRow(page);
      await expect.poll(async () => holds(await view(), points)).toBe(true);
      await settled();
      // With room around them, x and y each by itself: the scales are not the same any more.
      const around = await view();
      expect(around.xMin).toBeGreaterThan(0);
      expect(around.xMax).toBeLessThan(6);
      expect(around.yMin).toBeGreaterThan(45);
      expect(around.yMax).toBeLessThan(75);
      await expect.poll(async () => (await stored(page))?.viewport).toEqual(around);
      if (motion === 'no-preference') await shot('table-in-view', page.locator('.Wk'));

      // A fit chosen while the points are seen moves nothing.
      await part(page, 'fit').click();
      await page.getByRole('menuitemradio', { name: words.linear, exact: true }).click();
      await expect(part(page, 'equation')).toContainText('f(x) = 4.5x + 47.5');
      await settled();
      expect(await view()).toEqual(around);

      // The way back to the usual view stays, and after it the view is the learner's: the table moves it no more.
      await canvas.focus();
      await page.keyboard.press('0');
      await expect.poll(async () => (await view()).yMax).toBeLessThan(52);
      await settled();
      const cell = page.locator('.WkTable__cell').first();
      await cell.focus();
      await box(page, 2).focus();
      await part(page, 'fit').click();
      await page.getByRole('menuitemradio', { name: words.quadratic, exact: true }).click();
      await settled();
      expect((await view()).yMax).toBeLessThan(52);

      // A table begun after that is new again, and a fit chosen from its cell brings it into the view as leaving does.
      await table(['200', '300']);
      await part(page.locator('.WkRow--table').nth(1), 'fit').click();
      await page.getByRole('menuitemradio', { name: words.linear, exact: true }).click();
      await expect.poll(async () => holds(await view(), [[200, 300]])).toBe(true);
    });
  }

  test('shows the minus of a row in a cell and keeps the one of the keyboard', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['f(x)=x^2-3']) });
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    const cells = page.locator('.WkTable__cell');
    for (const cell of ['-2', '-3.5']) {
      await page.keyboard.type(cell);
      await page.keyboard.press('Enter');
    }
    await expect(cells.nth(0)).toHaveValue('−2');
    await expect(cells.nth(1)).toHaveValue('−3.5');
    expect((await stored(page))!.tables[1]).toMatchObject({ rows: [['-2', '-3.5']] });
    // The caret stays where it is as the sign is changed under it.
    await cells.nth(0).focus();
    await page.keyboard.press('Home');
    await page.keyboard.press('Delete');
    await page.keyboard.type('-1');
    await page.keyboard.type('4');
    await expect(cells.nth(0)).toHaveValue('−142');
    // Either minus put in from elsewhere is kept as the one of the keyboard.
    await cells.nth(1).fill('−7e-3');
    await expect(cells.nth(1)).toHaveValue('−7e−3');
    expect((await stored(page))!.tables[1]).toMatchObject({ rows: [['-142', '-7e-3']] });
    // The edges of the view are cells too.
    await part(page, 'menu').click();
    const from = page.getByRole('textbox', { name: words.xFrom, exact: true });
    await expect(from).toHaveValue('−10');
    await from.fill('-4');
    await expect(from).toHaveValue('−4');
    await expect.poll(async () => ((await stored(page))?.viewport as { xMin: number } | null)?.xMin).toBe(-4);
    // Escape in one of them puts the menu away.
    await page.keyboard.press('Escape');
    await expect(page.getByRole('dialog', { name: words.menu, exact: true })).toHaveCount(0);
  });

  test('gives the caret back to its row when a menu is put away, and to the button only when a key opened the menu from there', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['1+2']);
    const menu = page.getByRole('dialog', { name: words.menu, exact: true });
    // By the pointer: the caret never left the row, and Escape gives it the keys again.
    await part(page, 'menu').click();
    await expect(menu).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(menu).toHaveCount(0);
    await expect(box(page, 1)).toBeFocused();
    await page.keyboard.type('+3');
    await expect(result(page, 1)).toHaveAttribute('data-value', '6');
    // After something in the menu was used, too.
    await part(page, 'menu').click();
    await page.getByRole('radio', { name: words.degrees, exact: true }).click();
    await page.keyboard.press('Escape');
    await expect(box(page, 1)).toBeFocused();
    await part(page, 'add').click();
    await expect(page.getByRole('menuitem', { name: words.expression, exact: true })).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(box(page, 1)).toBeFocused();
    // By a key on the button: back to the button.
    await part(page, 'menu').focus();
    await page.keyboard.press('Enter');
    await expect(menu).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(menu).toHaveCount(0);
    await expect(part(page, 'menu')).toBeFocused();
    // From a cell of a table, the fit's menu gives the caret back to that cell.
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    await page.keyboard.type('5');
    const cell = page.locator('.WkTable__cell').first();
    await part(page, 'fit').click();
    await expect(page.getByRole('menuitemradio', { name: words.linear, exact: true })).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(cell).toBeFocused();
  });

  test('undoes deleting, clearing and moving, by the offer and by the keys', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y=x', '1+1', '2+2']) });
    await box(page, 2).focus();
    await part(line(page, 2), 'delete').click();
    expect(await texts(page)).toEqual(['y=x', '2+2', '']);
    await expect(box(page, 2)).toBeFocused();
    await part(page, 'undo').click();
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2', '']);
    await expect(part(page, 'undo')).toHaveCount(0);

    await page.locator('.WkBar [data-part="menu"]').click();
    await part(page, 'clear').click();
    expect(await texts(page)).toEqual(['']);
    await expect(graph(page)).toHaveCount(0, { timeout: 3000 });
    await expect(box(page, 1)).toBeFocused();
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2', '']);
    await expect(graph(page)).toBeVisible();

    await box(page, 3).focus();
    await page.keyboard.press('Alt+ArrowUp');
    expect(await texts(page)).toEqual(['y=x', '2+2', '1+1', '']);
    await expect(box(page, 2)).toBeFocused();
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2', '']);

    // The dot carries a row to another place.
    const dot = (await part(line(page, 1), 'dot').boundingBox())!;
    const last = (await line(page, 3).boundingBox())!;
    await page.mouse.move(dot.x + dot.width / 2, dot.y + dot.height / 2);
    await page.mouse.down();
    await page.mouse.move(dot.x + dot.width / 2, last.y + last.height - 4, { steps: 8 });
    await page.mouse.up();
    expect(await texts(page)).toEqual(['1+1', '2+2', 'y=x', '']);
    // And a press on it without a drag hides the curve.
    await expect(line(page, 3)).not.toHaveAttribute('data-hidden', '');

    // Enter makes the next row; Backspace in an empty row takes it away.
    await box(page, 3).focus();
    await page.keyboard.press('Enter');
    await expect(page.locator('.WkRow')).toHaveCount(4);
    await expect(box(page, 4)).toBeFocused();
    await page.keyboard.press('Backspace');
    await expect(page.locator('.WkRow')).toHaveCount(3);
    await expect(box(page, 3)).toBeFocused();
    await page.keyboard.press('ArrowUp');
    await expect(box(page, 2)).toBeFocused();

    // A click under the rows goes on writing in a new row, and in that row again while it is empty.
    const under = (await page.locator('.Wk__list').boundingBox())!;
    await page.mouse.click(under.x + under.width / 2, under.y + under.height - 30);
    await expect(page.locator('.WkRow')).toHaveCount(4);
    await expect(box(page, 4)).toBeFocused();
    await graph(page).click({ position: { x: 20, y: 20 } });
    await expect(box(page, 4)).not.toBeFocused();
    await page.mouse.click(under.x + under.width / 2, under.y + under.height - 30);
    await expect(page.locator('.WkRow')).toHaveCount(4);
    await expect(box(page, 4)).toBeFocused();
  });

  test('marks an unfinished row quietly, and says a few words once it is left', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['2+']);
    await expect(part(line(page, 1), 'mark')).toBeVisible();
    await expect(part(line(page, 1), 'words')).toHaveCount(0);
    await page.keyboard.press('Enter');
    await expect(part(line(page, 1), 'words')).toHaveText(words.unfinished);
    await page.keyboard.type('1/0');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await expect(part(line(page, 2), 'words')).toHaveText(words.divisionByZero);
    // Nothing is red.
    const ink = await part(line(page, 2), 'mark').evaluate(mark => [getComputedStyle(mark).color, getComputedStyle(mark.closest('.Wk')!).getPropertyValue('--wk-quiet')]);
    expect(ink[0]).not.toBe('');
    await expect(page.locator('.Wk [aria-invalid="true"]')).toHaveCount(2);
  });

  test('has no graph under a rule without one', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam&rule=scientific', seed: seedOf(['sin(30)', 'y=x^2'], [], 'degrees') });
    await expect(result(page, 1)).toHaveAttribute('data-value', '0.5');
    await expect(part(page, 'deg')).toHaveText(words.deg);
    await expect(graph(page)).toHaveCount(0);
    await expect(line(page, 2)).not.toHaveAttribute('data-curve', '');
    await page.locator('.WkBar [data-part="menu"]').click();
    await expect(page.getByRole('group', { name: words.viewEdges })).toHaveCount(0);
    await page.getByRole('radio', { name: words.radians, exact: true }).click();
    await expect(part(page, 'deg')).toHaveCount(0);
    await expect(result(page, 1)).toHaveAttribute('data-value', '−0.9880316241');
  });

  test('keeps a row and the curve in sight together at every size from 360 by 320', async ({ page, appUrl }) => {
    const seed = seedOf(['y=x^2-4x+1', 'y=2x', '1/3', '2^10', 'sqrt(2)', '7', '8', '9']);
    for (const look of ['exam', 'phone']) {
      for (const [width, height] of [[360, 320], [320, 480], [360, 640], [412, 915], [640, 480], [960, 540], [1440, 900]] as const) {
        await open(page, appUrl, { query: `&look=${look}`, width, height, seed });
        await box(page, 8).focus();
        await expect(line(page, 8)).toHaveAttribute('data-caret', '');
        const sizes = await page.evaluate(() => {
          const boxOf = (selector: string) => document.querySelector(selector)!.getBoundingClientRect();
          const [graphBox, list, caret] = [boxOf('.Wk__graph'), boxOf('.Wk__list'), boxOf('.WkRow[data-caret]')];
          return {
            graph: [graphBox.width, graphBox.height], inside: graphBox.right <= innerWidth + 1 && graphBox.bottom <= innerHeight + 1,
            caret: caret.top >= list.top - 1 && caret.bottom <= list.bottom + 1 && caret.bottom <= innerHeight,
            sideways: document.documentElement.scrollWidth > innerWidth || document.querySelector('.Wk__list')!.scrollWidth > document.querySelector('.Wk__list')!.clientWidth
          };
        });
        const at = `${look} ${width}x${height}`;
        expect(Math.min(...sizes.graph), at).toBeGreaterThanOrEqual(96);
        expect(sizes.inside, at).toBe(true);
        expect(sizes.caret, at).toBe(true);
        expect(sizes.sideways, at).toBe(false);
        await expect(box(page, 8), at).toBeFocused();
      }
    }
  });

  test('types with its own keys on the phone, and never takes the caret away', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870 });
    for (const name of ['y', 'equals', 'x', 'square', 'minus', 'digit-4', 'x', 'plus', 'digit-1']) await key(page, name).click();
    expect(await texts(page)).toEqual(['y=x^2-4x+1']);
    await expect(box(page, 1)).toBeFocused();
    await expect(graph(page)).toBeVisible();
    await key(page, 'enter').click();
    await expect(box(page, 2)).toBeFocused();
    // A long press gives the near relative.
    await key(page, 'page-functions').click();
    const sin = (await key(page, 'sin').boundingBox())!;
    await page.mouse.move(sin.x + sin.width / 2, sin.y + sin.height / 2);
    await page.mouse.down();
    await expect(key(page, 'sin').locator('.WkKey__held')).toBeVisible();
    await page.mouse.up();
    await key(page, 'page-numbers').click();
    for (const name of ['digit-0', 'point', 'digit-5']) await key(page, name).click();
    expect(await texts(page)).toEqual(['y=x^2-4x+1', 'asin(0.5)']);
    await expect(result(page, 2)).toHaveAttribute('data-value', '0.5235987756');
    // Backspace goes on while it is held.
    const back = (await key(page, 'backspace').boundingBox())!;
    await page.mouse.move(back.x + back.width / 2, back.y + back.height / 2);
    await page.mouse.down();
    await expect.poll(() => texts(page)).toEqual(['y=x^2-4x+1', '']);
    // Held on, it stops at the empty row; pressed again, it takes the row away, and held on, nothing of the row above.
    await page.waitForTimeout(400);
    expect(await texts(page)).toEqual(['y=x^2-4x+1', '']);
    await page.mouse.up();
    await expect(box(page, 2)).toBeFocused();
    await page.mouse.down();
    await page.waitForTimeout(700);
    await page.mouse.up();
    expect(await texts(page)).toEqual(['y=x^2-4x+1']);
    await expect(box(page, 1)).toBeFocused();
    await key(page, 'enter').click();
    await expect(box(page, 2)).toBeFocused();
    // Letters.
    await key(page, 'page-letters').click();
    for (const name of ['letter-k', 'equals']) await key(page, name).click();
    await key(page, 'page-numbers').click();
    await key(page, 'digit-3').click();
    expect(await texts(page)).toEqual(['y=x^2-4x+1', 'k=3']);
    // Every key is as tall as Material's, and none is wider than the box.
    const keys = await page.locator('.WkKey').evaluateAll(all => all.map(one => one.getBoundingClientRect().height));
    expect(new Set(keys)).toEqual(new Set([48]));
  });

  test('takes a row away under a finger carried to the left, and opens its menu under one that rests', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870, seed: seedOf(['y=x^2', '1+1', '2+2']) });
    const second = line(page, 2);
    const area = (await second.locator('.WkRow__field').boundingBox())!;
    const [x, y] = [area.x + area.width * 0.8, area.y + area.height / 2];
    await touch(page, second.locator('.WkRow__field'), 'pointerdown', x, y);
    for (const dx of [20, 60, 100, 140]) await touch(page, second.locator('.WkRow__field'), 'pointermove', x - dx, y);
    await expect(second).toHaveAttribute('data-away', '');
    await touch(page, second.locator('.WkRow__field'), 'pointerup', x - 140, y);
    await expect.poll(() => texts(page)).toEqual(['y=x^2', '2+2', '']);
    await part(page, 'undo').click();
    expect(await texts(page)).toEqual(['y=x^2', '1+1', '2+2', '']);

    // Not far enough: the row comes back.
    await touch(page, second.locator('.WkRow__field'), 'pointerdown', x, y);
    for (const dx of [20, 50]) await touch(page, second.locator('.WkRow__field'), 'pointermove', x - dx, y);
    await touch(page, second.locator('.WkRow__field'), 'pointerup', x - 50, y);
    expect(await texts(page)).toEqual(['y=x^2', '1+1', '2+2', '']);

    const first = line(page, 1).locator('.WkRow__field');
    const place = (await first.boundingBox())!;
    await touch(page, first, 'pointerdown', place.x + place.width / 2, place.y + place.height / 2);
    await expect(page.getByRole('menuitemradio', { name: words.table, exact: true })).toBeVisible();
    await touch(page, first, 'pointerup', place.x + place.width / 2, place.y + place.height / 2);
    await page.getByRole('menuitemradio', { name: words.table, exact: true }).click();
    await expect(line(page, 1).locator('.WkValues')).toBeVisible();
    await expect(line(page, 1).locator('.WkValues__y').first()).toHaveText('4');
  });

  // The fix round of #719, by the numbers of the review.

  test('has a key in the bar for its own keys, and the derivative and the integral on the page that opens (M9)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam' });
    const toggle = part(page.locator('.WkBar'), 'keypad');
    await expect(toggle).toHaveAccessibleName(words.keypad);
    await expect(toggle).toHaveAttribute('aria-pressed', 'false');
    await shot('m9-keypad-closed', 'viewport');
    await toggle.click();
    await expect(toggle).toHaveAttribute('aria-pressed', 'true');
    await expect(page.locator('.WkPad')).toHaveAttribute('data-page', 'numbers');
    // The caret stays in the row, and the keys stay there after a restart.
    await expect(box(page, 1)).toBeFocused();
    await expect(key(page, 'derivative')).toBeVisible();
    await expect(key(page, 'integral')).toBeVisible();
    await shot('m9-keypad-first-page', 'viewport');
    await key(page, 'derivative').click();
    await expect(line(page, 1).locator('[data-atom^="derivative"], .MathField mfrac').first()).toBeVisible();
    expect((await texts(page))![0]).toContain('derivative');
    await page.keyboard.press('Control+a');
    await page.keyboard.press('Backspace');
    await key(page, 'integral').click();
    expect((await texts(page))![0]).toContain('integral');
    // Every row of the page has the same number of keys, and none is cut off.
    const sizes = await page.locator('.WkPad__row').evaluateAll(rows => rows.map(row => [row.children.length, row.scrollWidth <= row.clientWidth]));
    expect(sizes).toEqual([[9, true], [9, true], [9, true], [9, true]]);
    // They are on the page of the functions as before, and the menu has no switch for the keys any more.
    await key(page, 'page-functions').click();
    await expect(key(page, 'derivative')).toBeVisible();
    await part(page.locator('.WkBar'), 'menu').click();
    await expect(page.getByRole('switch')).toHaveCount(0);
    await page.keyboard.press('Escape');
    await page.reload();
    await expect(page.locator('.WkPad')).toBeVisible();
    await toggle.click();
    await expect(page.locator('.WkPad')).toHaveCount(0);
    // A phone has its keys all the time, and eight to a row.
    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870 });
    await expect(part(page, 'keypad')).toHaveCount(0);
    await expect(page.locator('.WkPad__row').first().locator('.WkKey')).toHaveCount(8);
  });

  test('draws the relative of a key beside the key\'s own sign, never across it (S1)', async ({ page, appUrl, shot }) => {
    for (const [look, width, height, wideFont] of [['exam', 960, 540], ['exam', 400, 540], ['phone', 412, 870], ['phone', 360, 640], ['phone', 360, 640, true]] as const) {
      await open(page, appUrl, { query: `&look=${look}`, width, height });
      // A wider system face can change the width of cos and tan. Use a bundled font for a repeatable case.
      if (wideFont) await page.evaluate(() => document.documentElement.style.setProperty('--font-ui', 'var(--font-code)'));
      if (look === 'exam') await part(page.locator('.WkBar'), 'keypad').click();
      for (const name of ['numbers', 'functions'] as const) {
        if (name === 'functions') await key(page, 'page-functions').click();
        // Opening a keypad page can load additional font subsets after the workspace is ready.
        await page.evaluate(() => document.fonts.ready);
        const at = `${look} ${width} ${name}${wideFont ? ' wide font' : ''}`;
        const faults = await page.locator('.WkKey').evaluateAll(keys => keys.flatMap(one => {
          const [own, more, face] = [one.querySelector('.WkKey__face > .WkKey__text'), one.querySelector('.WkKey__more'), one.querySelector('.WkKey__face')!.getBoundingClientRect()];
          if (!own || !more) return [];
          const [a, b] = [own.getBoundingClientRect(), more.getBoundingClientRect()];
          const across = a.left < b.right && b.left < a.right && a.top < b.bottom && b.top < a.bottom;
          const inside = a.left >= face.left && b.right <= face.right && b.top >= face.top && b.bottom <= face.bottom;
          return across || !inside ? [(one as HTMLElement).dataset.key] : [];
        }));
        expect(faults, at).toEqual([]);
        expect(await page.locator('.WkKey__more').count(), at).toBeGreaterThan(2);
        // And no sign is wider than its key.
        const wide = await page.locator('.WkKey').evaluateAll(keys => keys.flatMap(one => {
          const face = one.querySelector('.WkKey__face')!.getBoundingClientRect();
          return [...one.querySelectorAll('.WkKey__face > *')].some(sign => {
            const box = sign.getBoundingClientRect();
            return box.left < face.left + 1 || box.right > face.right - 1;
          }) ? [(one as HTMLElement).dataset.key] : [];
        }));
        expect(wide, at).toEqual([]);
        if (width !== 360) await shot(`s1-${look}-${width}-${name}`, page.locator('.WkPad'));
      }
    }
  });

  test('brings a deleted row back with the first Ctrl+Z, whatever was typed before (S7)', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['y=2x+1', 'y=x^2', '7*8']);
    await box(page, 2).focus();
    await part(line(page, 2), 'delete').click();
    expect(await texts(page)).toEqual(['y=2x+1', '7*8']);
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=2x+1', 'y=x^2', '7*8']);
    await expect(box(page, 2)).toBeFocused();
    // Once it is back, undo is the field's own again: it takes what was typed last in this row.
    await page.keyboard.press('End');
    await page.keyboard.type('+1');
    expect(await texts(page)).toEqual(['y=2x+1', 'y=x^2+1', '7*8']);
    await page.keyboard.press('Control+z');
    expect((await texts(page))![1]).not.toBe('y=x^2+1');
    expect(await texts(page)).toHaveLength(3);
    // A table that went comes back the same way, from a cell of another.
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y=x']) });
    for (const value of ['1', '2']) {
      await part(page, 'add').click();
      await page.getByRole('menuitem', { name: words.table, exact: true }).click();
      await page.keyboard.type(value);
    }
    await expect(page.locator('.WkRow--table')).toHaveCount(2);
    await part(page.locator('.WkRow--table').nth(1), 'delete').click();
    await expect(page.locator('.WkRow--table')).toHaveCount(1);
    await page.keyboard.press('Control+z');
    await expect(page.locator('.WkRow--table')).toHaveCount(2);
  });

  test('keeps the row that grows under the caret in sight (S8)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', width: 400, height: 300 });
    await typeRows(page, ['y=x^2-4x+1', 'y=x-3', '2/3']);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('+1/6');
    const inSight = () => page.evaluate(() => {
      const [list, caret] = [document.querySelector('.Wk__list')!.getBoundingClientRect(), document.querySelector('.WkRow[data-caret]')!.getBoundingClientRect()];
      return caret.bottom <= list.bottom + 0.5 && (caret.top >= list.top - 0.5 || caret.height > list.height);
    });
    await expect.poll(inSight).toBe(true);
    await shot('s8-growing-row', 'viewport');
    // And a row that grows by a second line of fractions.
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('+(1/2)/(3/4)');
    await expect.poll(inSight).toBe(true);
  });

  test('tells rows past the sixth by their dashes, on the dot as on the graph (S11)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, Array.from({ length: 10 }, (_, index) => `y=x+${index}`));
    await expect(page.locator('.WkRow[data-curve]')).toHaveCount(10);
    const dashes = await page.locator('.WkRow').evaluateAll(rows => rows.map(row => row.querySelector('.WkRow__dash path')?.getAttribute('stroke-dasharray') ?? null));
    expect(dashes.slice(0, 6)).toEqual([null, null, null, null, null, null]);
    expect(new Set(dashes.slice(6)).size).toBe(4);
    expect(dashes.slice(6).every(dash => dash !== null && dash !== '')).toBe(true);
    // The colours come again in their order.
    const colours = await page.locator('.WkRow__dot').evaluateAll(dots => dots.map(dot => (dot as HTMLElement).style.getPropertyValue('--wk-curve')));
    expect(colours.slice(6)).toEqual(colours.slice(0, 4));
    expect(new Set(colours.slice(0, 6)).size).toBe(6);
    await expect(part(line(page, 7), 'dot').locator('.WkRow__dash')).toBeVisible();
    await shot('s11-ten-rows', 'viewport');
    // A hidden curve keeps its piece of line, thin.
    await part(line(page, 7), 'dot').click();
    await expect(line(page, 7)).toHaveAttribute('data-hidden', '');
    expect(await part(line(page, 7), 'dot').locator('.WkRow__dash').evaluate(mark => getComputedStyle(mark).strokeWidth)).toBe('1px');
  });

  test('shows every row\'s dot in forced colors, a curve\'s as a piece of its line (S15)', async ({ page, appUrl, shot, browserName }) => {
    test.skip(browserName !== 'chromium', 'only Chromium can be told to force colors');
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y=x', 'y=x+1', '7*8']) });
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    await page.emulateMedia({ forcedColors: 'active' });
    await expect(page.locator('.WkRow__dash')).toHaveCount(2);
    const seen = await page.evaluate(() => {
      const probe = document.body.appendChild(document.createElement('span'));
      probe.style.color = 'CanvasText';
      const ink = getComputedStyle(probe).color;
      probe.remove();
      const dashes = [...document.querySelectorAll('.WkRow__dash')].map(mark => [getComputedStyle(mark).stroke === ink, mark.querySelector('path')!.getAttribute('stroke-dasharray')]);
      const marks = [...document.querySelectorAll('.WkRow__dotMark')].map(mark => getComputedStyle(mark).backgroundColor === ink && mark.getBoundingClientRect().width >= 6);
      return { dashes, marks };
    });
    // The first curve is a plain line, the second is dashed; the number's dot and the table's are in ink.
    expect(seen.dashes[0]).toEqual([true, null]);
    expect(seen.dashes[1]![0]).toBe(true);
    expect(seen.dashes[1]![1]).toBeTruthy();
    expect(seen.marks).toEqual([true, true, true]);
    await shot('s15-forced-colors', 'viewport');
    await page.emulateMedia({ forcedColors: 'none' });
    await expect(page.locator('.WkRow__dash')).toHaveCount(0);
  });

  test('gives every letter its slider with one chip, and the slider that is dragged takes the arrows (C7)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', width: 460, height: 600 });
    await typeRows(page, ['y=ax^2+bx+c']);
    await expect(line(page, 1).locator('[data-offer]')).toHaveText(['a', 'b', 'c']);
    const all = part(line(page, 1), 'all');
    await expect(all).toHaveText(words.all);
    await expect(all).toHaveAccessibleName(words.offerAll);
    await shot('c7-chips', 'viewport');
    await all.click();
    expect(await texts(page)).toEqual(['y=ax^2+bx+c', 'a = 1', 'b = 1', 'c = 1']);
    await expect(line(page, 1)).toHaveAttribute('data-curve', '');
    await expect(box(page, 1)).toBeFocused();
    await shot('c7-all', 'viewport');
    const slider = line(page, 3).getByRole('slider');
    const track = (await slider.boundingBox())!;
    await page.mouse.move(track.x + track.width / 2, track.y + track.height / 2);
    await page.mouse.down();
    await page.mouse.move(track.x + track.width * 0.75, track.y + track.height / 2, { steps: 4 });
    await page.mouse.up();
    await expect(slider).toBeFocused();
    expect(await texts(page)).toEqual(['y=ax^2+bx+c', 'a = 1', 'b = 5', 'c = 1']);
    await page.keyboard.press('ArrowRight');
    expect(await texts(page)).toEqual(['y=ax^2+bx+c', 'a = 1', 'b = 5.1', 'c = 1']);
    // One letter has no need of the chip.
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['y=kx']);
    await expect(line(page, 1).locator('[data-offer]')).toHaveText(['k']);
    await expect(part(page, 'all')).toHaveCount(0);
  });

  test('puts the first table where the empty row was (C9)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam' });
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    await expect(page.locator('.WkRow')).toHaveCount(1);
    await expect(page.locator('.WkRow--table')).toHaveCount(1);
    await expect(page.locator('.WkTable__cell').first()).toBeFocused();
    expect(await texts(page)).toEqual([]);
    await shot('c9-first-table', 'viewport');
    // A click under it writes on in a new row.
    await page.locator('.Wk__list').click({ position: { x: 120, y: 300 } });
    await expect(box(page, 2)).toBeFocused();
    await page.keyboard.type('2+3');
    expect(await texts(page)).toEqual(['2+3']);
    // A row with something in it stays above the table.
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['7*8']);
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    await expect(page.locator('.WkRow')).toHaveCount(2);
    expect(await texts(page)).toEqual(['7*8']);
  });

  test('shows the edges of the view with the true minus and four digits, and a typed edge as it was typed (C10)', async ({ page, appUrl, shot }) => {
    const seed = { ...seedOf(['y=x']), viewport: { xMin: -9.924812030075188, xMax: 10.075187969924812, yMin: -1234.5678, yMax: 0.000123456789 } };
    await open(page, appUrl, { query: '&look=exam', seed });
    await part(page.locator('.WkBar'), 'menu').click();
    const edge = (name: string) => page.getByRole('textbox', { name, exact: true });
    await expect(edge(words.xFrom)).toHaveValue('−9.925');
    await expect(edge(words.xTo)).toHaveValue('10.08');
    await expect(edge(words.yFrom)).toHaveValue('−1235');
    await expect(edge(words.yTo)).toHaveValue('0.0001235');
    await shot('c10-edges', 'viewport');
    await edge(words.xFrom).fill('-12.345');
    await page.keyboard.press('Escape');
    await part(page.locator('.WkBar'), 'menu').click();
    await expect(edge(words.xFrom)).toHaveValue('−12.345');
  });

  test('writes the result in the digits of the formula, and every fraction bar one pixel high (Look 3, 4)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', width: 460, height: 700 });
    // Two digits above and below every bar, so that no stroke of a digit is as wide as its fraction.
    await typeRows(page, ['12/35']);
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await page.keyboard.type('21/47');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.type('+13/64');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await page.keyboard.type('22/71');
    await page.keyboard.press('ArrowRight');
    await page.keyboard.press('Enter');
    await page.keyboard.type('11/(20+13/41)');
    await page.keyboard.press('Enter');
    await expect(result(page, 1)).toBeVisible();
    const faces = await page.evaluate(() => {
      const look = (selector: string) => { const style = getComputedStyle(document.querySelector(selector)!); return [style.fontFamily, style.fontSize]; };
      return [look('.MathField math'), look('.WkResult .WkNumber')];
    });
    expect(faces[1]).toEqual(faces[0]);
    await shot('look-digits-and-bars', 'viewport');
    // Each bar: the rows of the picture of its fraction that are ink from side to side, which no digit is.
    const fractions = page.locator('.MathField mfrac');
    await expect(fractions).toHaveCount(6);
    const { decodePng } = await import('./support/png.ts');
    for (let index = 0; index < 6; index += 1) {
      const area = (await fractions.nth(index).boundingBox())!;
      const clip = { x: Math.floor(area.x) + 2, y: Math.floor(area.y), width: Math.max(2, Math.floor(area.width) - 4), height: Math.ceil(area.height) };
      const picture = decodePng(await page.screenshot({ clip }));
      const dark = (x: number, y: number) => { const [r, g, b] = picture.pixel(x, y); return (r + g + b) / 3 < 140; };
      const bars: number[] = [];
      for (let y = 0; y < picture.height; y += 1) {
        let count = 0;
        for (let x = 0; x < picture.width; x += 1) if (dark(x, y)) count += 1;
        if (count === picture.width) bars.push(y);
      }
      expect(bars, `fraction ${index + 1}`).toHaveLength(1);
    }
  });

  test('begins what stands under a formula where the formula begins (Look 5)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', width: 460, height: 700 });
    await typeRows(page, ['a=2', 'y=ax+b', '5+*', 'k']);
    await expect(part(line(page, 3), 'words')).toBeVisible();
    const lefts = await page.evaluate(() => {
      const inkLeft = (node: Element) => { const range = document.createRange(); range.selectNodeContents(node); return range.getBoundingClientRect().left; };
      const rows = [...document.querySelectorAll('.WkRow')];
      const formula = rows.map(row => row.querySelector('.MathField math')!.getBoundingClientRect().left);
      return {
        formula,
        slider: inkLeft(rows[0]!.querySelector('.WkSlider__end')!),
        chip: rows[1]!.querySelector('.WkChip')!.getBoundingClientRect().left,
        words: inkLeft(rows[2]!.querySelector('[data-part="words"]')!)
      };
    });
    expect(new Set(lefts.formula.map(left => Math.round(left))).size).toBe(1);
    for (const name of ['slider', 'chip', 'words'] as const) expect(Math.abs(lefts[name] - lefts.formula[0]!), name).toBeLessThanOrEqual(1);
    await shot('look-one-left-edge', 'viewport');
    // A table and what stands under it begin there too.
    await part(page, 'add').click();
    await page.getByRole('menuitem', { name: words.table, exact: true }).click();
    const table = await page.evaluate(() => [document.querySelector('.WkTable')!.getBoundingClientRect().left, document.querySelector('.WkTable__fit .WkChip')!.getBoundingClientRect().left]);
    for (const left of table) expect(Math.abs(left - lefts.formula[0]!)).toBeLessThanOrEqual(1);
  });

  test('keeps a letter that no other row uses on one line, and shows its slider once a row uses it (Look 8)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', width: 460, height: 600 });
    await typeRows(page, ['P=1200', 'a=5', '7*8']);
    await expect(page.getByRole('slider')).toHaveCount(0);
    const heights = () => page.locator('.WkRow').evaluateAll(rows => rows.map(row => Math.round(row.getBoundingClientRect().height)));
    expect(new Set(await heights()).size).toBe(1);
    // Nor does the row grow while the caret is in it: a slider there would move nothing.
    await box(page, 2).focus();
    await expect(page.getByRole('slider')).toHaveCount(0);
    expect(new Set(await heights()).size).toBe(1);
    await shot('look8-constants-one-line', 'viewport');
    await box(page, 3).focus();
    await page.keyboard.press('Control+a');
    await page.keyboard.type('y=ax');
    await expect(line(page, 2).getByRole('slider')).toBeVisible();
    await expect(line(page, 1).getByRole('slider')).toHaveCount(0);
    await shot('look8-used-letter', 'viewport');
  });

  test('has "Zoom to fit" in the menu, which brings the curves and where they cross into view (S6)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y=1200*1.05^x', 'y=3000']) });
    await box(page, 1).focus();
    const canvas = graph(page).locator('canvas');
    const view = async () => JSON.parse((await canvas.getAttribute('data-view'))!) as { xMin: number; xMax: number; yMin: number; yMax: number };
    // The two cross where 1.05^x is 2.5, far outside the view the graph opens with.
    const crossing = Math.log(2.5) / Math.log(1.05);
    const holds = (now: Awaited<ReturnType<typeof view>>, x: number, y: number) => now.xMin < x && x < now.xMax && now.yMin < y && y < now.yMax;
    expect(holds(await view(), crossing, 3000)).toBe(false);
    await part(page.locator('.WkBar'), 'menu').click();
    const zoom = part(page, 'zoom');
    await expect(zoom).toHaveText(words.zoomFit);
    await zoom.click();
    // The menu is put away and the caret is in its row again.
    await expect(zoom).toHaveCount(0);
    await expect(box(page, 1)).toBeFocused();
    await expect.poll(async () => holds(await view(), crossing, 3000)).toBe(true);
    // Both curves are seen on each side of the crossing, and it is not at the picture's edge.
    const now = await view();
    for (const x of [crossing - (crossing - now.xMin) / 4, crossing + (now.xMax - crossing) / 4]) expect(holds(now, x, 1200 * 1.05 ** x), String(x)).toBe(true);
    for (const share of [(crossing - now.xMin) / (now.xMax - now.xMin), (3000 - now.yMin) / (now.yMax - now.yMin)]) {
      expect(share).toBeGreaterThan(0.05);
      expect(share).toBeLessThan(0.95);
    }
    await shot('s6-zoom-to-fit', 'viewport');
    // Without a graph there is nothing to fit.
    await open(page, appUrl, { query: '&look=exam&rule=scientific', seed: seedOf(['1+1']) });
    await part(page.locator('.WkBar'), 'menu').click();
    await expect(part(page, 'zoom')).toHaveCount(0);
  });

  // What the engine and the field of #720 brought.

  test('makes a row of each line that is pasted, with the caret in the last (#720)', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['', '7*8']) });
    await box(page, 1).focus();
    await box(page, 1).evaluate(element => {
      const data = new DataTransfer();
      data.setData('text/plain', 'y = x²\n\na = 3\n2 × a');
      element.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
    });
    await expect.poll(() => texts(page)).toEqual(['y=x^2', 'a=3', '2*a', '7*8', '']);
    await expect(box(page, 3)).toBeFocused();
    await expect(result(page, 3)).toHaveAttribute('data-value', '6');
    await expect(line(page, 1)).toHaveAttribute('data-curve', '');
    // One Ctrl+Z takes the whole page back, and the next brings it again.
    await page.keyboard.press('Control+z');
    await expect.poll(() => texts(page)).toEqual(['', '7*8', '']);
    await page.keyboard.press('Control+Shift+z');
    await expect.poll(() => texts(page)).toEqual(['y=x^2', 'a=3', '2*a', '7*8', '']);
    // One line is typed into the row as it was before.
    await box(page, 4).focus();
    await page.keyboard.press('End');
    await box(page, 4).evaluate(element => {
      const data = new DataTransfer();
      data.setData('text/plain', '+1');
      element.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
    });
    await expect.poll(() => texts(page)).toEqual(['y=x^2', 'a=3', '2*a', '7*8+1', '']);
  });

  test('shows a long value in the table of a function whole, beside its x', async ({ page, appUrl, shot }) => {
    for (const [look, width] of [['exam', 1440], ['exam', 960], ['phone', 360]] as const) {
      await open(page, appUrl, { query: `&look=${look}`, width, height: 640, seed: seedOf(['y=-e^(-10x^2)']) });
      await box(page, 1).focus();
      // The table that was opened at the first size is still there at the next.
      if (width === 1440) {
        await part(line(page, 1), 'menu').click();
        await page.getByRole('menuitemradio', { name: words.table, exact: true }).click();
      }
      const last = line(page, 1).locator('.WkValues__y').nth(4);
      await expect(last).toContainText('−4.248354255×10');
      const over = await line(page, 1).locator('.WkValues').evaluate(table => [...table.querySelectorAll<HTMLElement>('.WkValues__y')]
        .filter(cell => cell.firstElementChild && cell.firstElementChild.getBoundingClientRect().left < cell.getBoundingClientRect().left).length);
      expect(over, `${look} ${width}`).toBe(0);
      const cells = await line(page, 1).locator('.WkValues__x').evaluateAll(list => list.map(cell => cell.getBoundingClientRect().width));
      expect(Math.min(...cells), `${look} ${width}`).toBeGreaterThan(40);
      await shot(`values-${look}-${width}`, 'viewport');
    }
  });

  test('has keys for the mean, the median, the deviations, percent and the prime (#720)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['f(x)=x^3', '']) });
    await part(page.locator('.WkBar'), 'keypad').click();
    await key(page, 'page-functions').click();
    await box(page, 2).focus();
    for (const [name, spoken] of [['mean', words.keyMean], ['median', words.keyMedian], ['stdev', words.keyStdev], ['percent', words.keyPercent], ['prime', words.keyPrime]] as const) {
      await expect(key(page, name)).toHaveAccessibleName(spoken);
    }
    const hold = async (name: string) => {
      const at = (await key(page, name).boundingBox())!;
      await page.mouse.move(at.x + at.width / 2, at.y + at.height / 2);
      await page.mouse.down();
      await expect(key(page, name).locator('.WkKey__held')).toBeVisible();
      await page.mouse.up();
    };
    const rows: readonly (readonly [() => Promise<void>, string, string])[] = [
      [async () => { await key(page, 'mean').click(); await page.keyboard.type('1,2,6'); }, 'mean(1,2,6)', '3'],
      [async () => { await key(page, 'median').click(); await page.keyboard.type('1,2,6'); }, 'median(1,2,6)', '2'],
      [async () => { await key(page, 'stdev').click(); await page.keyboard.type('2,4'); }, 'stdev(2,4)', '1.414213562'],
      [async () => { await hold('stdev'); await page.keyboard.type('2,4'); }, 'stdevp(2,4)', '1'],
      [async () => { await page.keyboard.type('200*15'); await key(page, 'percent').click(); }, '200*15%', '30'],
      [async () => { await page.keyboard.type('f'); await key(page, 'prime').click(); await page.keyboard.type('(2)'); }, 'f\'(2)', '12']
    ];
    for (const [index, [type, text, value]] of rows.entries()) {
      await type();
      await expect.poll(async () => (await texts(page))![index + 1], text).toBe(text);
      await expect(result(page, index + 2), text).toHaveAttribute('data-value', value);
      await page.keyboard.press('End');
      await page.keyboard.press('Enter');
    }
    await shot('keys-of-a-list', 'viewport');
    // The comparisons that are also so are a long press away.
    await hold('less');
    await expect.poll(async () => (await texts(page))![7]).toBe('<=');
    // Nine keys to a row here, with the brackets and the comma of a list; a phone has eight, and those among its numbers.
    const sizes = () => page.locator('.WkPad__row').evaluateAll(all => all.map(one => [one.children.length, one.scrollWidth <= one.clientWidth]));
    expect(await sizes()).toEqual([[9, true], [9, true], [9, true], [9, true]]);
    await expect(key(page, 'comma')).toBeVisible();
    await open(page, appUrl, { query: '&look=phone', width: 360, height: 640 });
    await key(page, 'page-functions').click();
    expect(await sizes()).toEqual([[8, true], [8, true], [8, true], [8, true]]);
    for (const name of ['mean', 'median', 'stdev', 'percent', 'prime']) await expect(key(page, name)).toBeVisible();
    await key(page, 'mean').click();
    await key(page, 'page-numbers').click();
    for (const name of ['digit-1', 'comma', 'digit-2', 'comma', 'digit-6']) await key(page, name).click();
    await expect.poll(async () => (await texts(page))![0]).toBe('mean(1,2,6)');
    await expect(result(page, 1)).toHaveAttribute('data-value', '3');
    await shot('keys-of-a-list-phone', 'viewport');
  });

  test('says of a row that only a graph shows that it needs one, and calls it no fault (#720)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam&rule=scientific', seed: seedOf(['y = 2x+1', 'x^2+y^2=4', '2+', '7*8']) });
    await box(page, 4).focus();
    for (const number of [1, 2]) {
      await expect(part(line(page, number), 'words')).toHaveText(words.noGraph);
      await expect(part(line(page, number), 'mark')).toHaveCount(0);
      await expect(line(page, number)).not.toHaveAttribute('data-problem');
      await expect(line(page, number).locator('[aria-invalid="true"]')).toHaveCount(0);
    }
    // A row that cannot be read is a fault as before.
    await expect(part(line(page, 3), 'mark')).toBeVisible();
    await expect(result(page, 4)).toHaveAttribute('data-value', '56');
    await shot('needs-a-graph', 'viewport');
    // With a graph the same rows are drawn, and nothing is said.
    await open(page, appUrl, { query: '&look=exam' });
    await typeRows(page, ['x=3', 'x^2+y^2=4', '']);
    await expect(graph(page)).toBeVisible();
    await expect(line(page, 1)).toHaveAttribute('data-curve', '');
    await expect(part(page, 'words')).toHaveCount(0);
  });

  /** A text pasted where the caret is. */
  const paste = (page: Page, text: string) => page.locator(':focus').evaluate((element, pasted) => {
    const data = new DataTransfer();
    data.setData('text/plain', pasted);
    element.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
  }, text);
  const numbers = (count: number) => Array.from({ length: count }, (_, index) => String(index + 1));
  /** Whether `inner` lies inside `outer`, to the pixel. */
  const within = async (inner: Locator, outer: Locator) => {
    const [a, b] = [(await inner.boundingBox())!, (await outer.boundingBox())!];
    return a.x >= b.x - 0.5 && a.y >= b.y - 0.5 && a.x + a.width <= b.x + b.width + 0.5 && a.y + a.height <= b.y + b.height + 0.5;
  };

  test('puts the caret back into its row when what had the focus goes (#720 N1)', async ({ page, appUrl }) => {
    for (const look of ['exam', 'phone'] as const) {
      await open(page, appUrl, look === 'exam' ? { query: '&look=exam' } : { query: '&look=phone', width: 412, height: 870 });
      await box(page, 1).focus();
      await page.keyboard.type('x^2');
      await part(line(page, 1), 'menu').click();
      await page.getByRole('menuitemradio', { name: words.table, exact: true }).click();
      await expect(box(page, 1), look).toBeFocused();
      await part(line(page, 1), 'menu').focus();
      await page.keyboard.press('Enter');
      await page.keyboard.press('Enter');
      await expect(box(page, 1), look).toBeFocused();
      await page.keyboard.press('End');
      await page.keyboard.press('Enter');
      await page.keyboard.type('2a+1');
      await line(page, 2).locator('.WkChip').focus();
      await page.keyboard.press('Enter');
      await expect(box(page, 2), look).toBeFocused();
      expect(await texts(page), look).toEqual(['x^2', '2a+1', 'a = 1']);
      // A slider's end that was typed: the cell goes, and the caret is in a row again.
      await page.getByRole('button', { name: wt('sliderTo', { name: 'a' }), exact: true }).click();
      await page.keyboard.press('Enter');
      await expect.poll(() => page.evaluate(() => !!document.activeElement?.closest('.MathField')), { message: look }).toBe(true);
      // A press on the page beside the calculator has the focus, and keeps it.
      await page.evaluate(() => {
        const beside = document.createElement('button');
        beside.id = 'beside';
        beside.style.cssText = 'position:fixed;right:0;bottom:0;width:4px;height:4px;z-index:99';
        document.body.append(beside);
      });
      await page.locator('#beside').click();
      await page.locator('#beside').evaluate(element => element.remove());
      await page.waitForTimeout(100);
      expect(await page.evaluate(() => !!document.activeElement?.closest('.Wk')), look).toBe(false);
    }
  });

  test('gives a popup the keys where motion is reduced: the arrows and Escape (#720 T1)', async ({ page, appUrl }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    const table = { kind: 'paired-data', id: 't1', rows: [['1', '2'], ['2', '4'], ['3', '7']], model: 'linear', prediction: '', fit: false, visible: true };
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y=x^2'], [null, table]) });
    await box(page, 1).focus();
    const item = (name: string) => page.locator('.WkPopup').getByText(name, { exact: true }).locator('xpath=ancestor-or-self::button');
    const menus: [string, Locator, string, string][] = [
      ['add', part(page.locator('.WkBar'), 'add'), words.expression, words.table],
      ['row', part(line(page, 1), 'menu'), words.table, words.remove],
      ['fit', part(page, 'fit'), words.linear, words.quadratic]
    ];
    for (const [name, button, first, second] of menus) {
      for (const way of ['pointer', 'key'] as const) {
        await box(page, 1).focus();
        if (way === 'pointer') await button.click();
        else { await button.focus(); await page.keyboard.press('Enter'); }
        await expect(item(first), `${name} ${way}`).toBeFocused();
        await page.keyboard.press('ArrowDown');
        await expect(item(second), `${name} ${way}`).toBeFocused();
        await page.keyboard.press('ArrowUp');
        await expect(item(first), `${name} ${way}`).toBeFocused();
        expect(await page.locator('.WkPopup').evaluate(element => { const style = getComputedStyle(element); return [style.animationName, style.transitionDuration, style.visibility]; })).toEqual(['none', '0s', 'visible']);
        await page.keyboard.press('Escape');
        await expect(page.locator('.WkPopup'), `${name} ${way}`).toHaveCount(0);
        await expect(page.locator('.Wk')).toBeVisible();
        expect(await page.evaluate(() => !!document.activeElement?.closest('.Wk')), `${name} ${way}`).toBe(true);
      }
    }
    // The menu has no list: the box itself has the keys, and Escape puts it away.
    await part(page.locator('.WkBar'), 'menu').click();
    await expect(page.locator('.WkPopup')).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(page.locator('.WkPopup')).toHaveCount(0);
    await part(page.locator('.WkBar'), 'menu').focus();
    await page.keyboard.press('Enter');
    await expect(page.locator('.WkPopup')).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(page.locator('.WkPopup')).toHaveCount(0);
    await expect(part(page.locator('.WkBar'), 'menu')).toBeFocused();
  });

  test('says the range a path is drawn over, and writes it into the row at a press (#720 T3)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['(t^2, t^3-t)', 'r = 1+cos(theta)', 'y = x', '(cos(t), sin(t)): -2<=t<=2']) });
    await box(page, 3).focus();
    await expect(graph(page)).toBeVisible();
    await expect(part(line(page, 1), 'range')).toHaveText(/^0\s*≤\s*t\s*≤\s*2π$/);
    await expect(part(line(page, 2), 'range')).toHaveText(/^0\s*≤\s*θ\s*≤\s*2π$/);
    await expect(part(page, 'range')).toHaveCount(2);
    await expect(part(line(page, 1), 'range')).toHaveAccessibleName(wt('pathRange', { name: 't', to: words.wholeTurn }));
    await shot('t3-range', 'viewport');
    // A press writes it as the row reads it, and the caret stands in its first end.
    await part(line(page, 1), 'range').click();
    await expect.poll(async () => (await texts(page))![0]).toBe('(t^2, t^3-t):0<=t<=2pi');
    await expect(box(page, 1)).toBeFocused();
    await expect(part(line(page, 1), 'range')).toHaveCount(0);
    await expect(line(page, 1)).toHaveAttribute('data-curve', '');
    await page.keyboard.press('Backspace');
    await page.keyboard.type('-2');
    // The field writes the row as it reads it.
    await expect.poll(async () => (await texts(page))![0]).toBe('(t^2,t^3-t):-2<=t<=2pi');
    await shot('t3-written', 'viewport');
    // With the keys, and for a polar curve.
    await part(line(page, 2), 'range').focus();
    await page.keyboard.press('Enter');
    await expect.poll(async () => (await texts(page))![1]).toBe('r = 1+cos(theta):0<=theta<=2pi');
    await expect(box(page, 2)).toBeFocused();
    await expect(part(page, 'range')).toHaveCount(0);
    // One step back takes it out again.
    await page.keyboard.press('Control+z');
    await expect.poll(async () => (await texts(page))![1]).toBe('r = 1+cos(theta)');
    await expect(part(line(page, 2), 'range')).toBeVisible();
  });

  test('says a path\'s range in degrees as 0 to 360, as quietly as the ends of a slider, and a finger has it (#720 T3)', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870, seed: seedOf(['(cos(a*t), sin(t))', 'a = 2'], [], 'degrees') });
    await expect(part(line(page, 1), 'range')).toHaveText(/^0\s*≤\s*t\s*≤\s*360$/);
    const look = (element: Element) => [getComputedStyle(element).color, getComputedStyle(element).fontSize];
    const end = page.getByRole('button', { name: wt('sliderFrom', { name: 'a' }), exact: true });
    expect(await part(line(page, 1), 'range').evaluate(look)).toEqual(await end.evaluate(look));
    expect((await part(line(page, 1), 'range').boundingBox())!.height).toBeGreaterThanOrEqual(32);
    await part(line(page, 1), 'range').click();
    await expect.poll(async () => (await texts(page))![0]).toBe('(cos(a*t), sin(t)):0<=t<=360');
  });

  test('takes x = 3 as a value where there is no graph (#720 T5)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam&rule=scientific', seed: seedOf(['x = 3', '2x+1', 'y = 2', 'x^2+y', 'y = 2x+1', '']) });
    await box(page, 6).focus();
    await expect(result(page, 2)).toHaveAttribute('data-value', '7');
    await expect(result(page, 4)).toHaveAttribute('data-value', '11');
    await expect(part(line(page, 1), 'words')).toHaveCount(0);
    await expect(part(line(page, 5), 'words')).toHaveText(words.noGraph);
    await expect(part(page, 'mark')).toHaveCount(0);
    // The rows are stored as they are written.
    expect(await texts(page)).toEqual(['x = 3', '2x+1', 'y = 2', 'x^2+y', 'y = 2x+1', '']);
    await shot('t5-values', 'viewport');
    // Without its row x has no value, as before.
    await box(page, 1).focus();
    await page.keyboard.press('Control+a');
    await page.keyboard.press('Backspace');
    await box(page, 6).focus();
    await expect(part(line(page, 2), 'words')).toHaveText(wt('unknownName', { name: 'x' }));
  });

  test('brings the fit of a table into view when it is chosen (#720 T6)', async ({ page, appUrl, shot }) => {
    const table = { kind: 'paired-data', id: 't1', rows: [['0', '1'], ['1', '3'], ['2', '5'], ['3', '7.5'], ['', '']], model: 'linear', prediction: '', fit: false, visible: true };
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['y = x', 'y = 2x', '1+2', '3*4', '5-1', '6/3', '2^5'], [null, table]) });
    const list = page.locator('.Wk__list');
    await page.locator('.WkTable__cell').first().focus();
    await part(page, 'fit').click();
    await page.getByRole('menuitemradio', { name: words.linear, exact: true }).click();
    await expect(part(page, 'equation')).toBeVisible();
    expect(await within(part(page, 'equation'), list)).toBe(true);
    expect(await within(part(page, 'r2'), list)).toBe(true);
    await shot('t6-fit', 'viewport');
    // Another kind of curve has a longer foot: it is in view as well.
    await list.evaluate(element => { element.scrollTop = 0; });
    await part(page, 'fit').click();
    await page.getByRole('menuitemradio', { name: words.quadratic, exact: true }).click();
    await expect(part(page, 'r2')).toBeVisible();
    expect(await within(part(page, 'r2'), list)).toBe(true);
  });

  test('says "full" where one more row does not fit, and takes nothing of a page that does not fit whole (#720 T7)', async ({ page, appUrl, shot }) => {
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(numbers(32)) });
    const list = page.locator('.Wk__list');
    await box(page, 32).focus();
    await page.keyboard.press('End');
    await page.keyboard.press('Enter');
    await expect(part(page, 'full')).toHaveText(words.rowLimit);
    expect(await within(part(page, 'full'), list)).toBe(true);
    await expect(page.locator('.WkRow')).toHaveCount(32);
    await expect(box(page, 32)).toBeFocused();
    await shot('t7-full', 'viewport');
    // It goes as soon as something is typed, and stands under the row that asked.
    await page.keyboard.type('1');
    await expect(part(page, 'full')).toHaveCount(0);
    await box(page, 3).focus();
    await page.keyboard.press('End');
    await page.keyboard.press('Enter');
    await expect(line(page, 3).locator('xpath=following-sibling::*[1]')).toHaveAttribute('data-part', 'full');
  });

  test('takes nothing of a pasted page that does not fit whole (#720 T7)', async ({ page, appUrl }) => {
    // Five lines where three rows are left.
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(numbers(29)) });
    await box(page, 29).focus();
    await page.keyboard.press('End');
    await paste(page, '+1\n40\n41\n42\n43');
    await expect(part(page, 'full')).toHaveText(words.rowLimit);
    expect(await texts(page)).toEqual([...numbers(29), '']);
    await expect(box(page, 29)).toBeFocused();
    await expect(result(page, 29)).toHaveAttribute('data-value', '29');
    // Four lines fit.
    await paste(page, '+1\n40\n41\n42');
    await expect.poll(() => texts(page)).toEqual([...numbers(28), '29+1', '40', '41', '42']);
    await expect(part(page, 'full')).toHaveCount(0);
  });

  test('draws the slider in the system\'s colours where they are forced (#720 T8)', async ({ page, appUrl, shot, browserName }) => {
    test.skip(browserName !== 'chromium', 'forced colours are emulated in Chromium only');
    await page.emulateMedia({ forcedColors: 'active' });
    await open(page, appUrl, { query: '&look=exam', seed: seedOf(['a = 2', 'y = a*x', '']) });
    await box(page, 3).focus();
    const paint = (name: string) => page.locator(`.WkSlider__${name}`).evaluate(element => {
      const style = getComputedStyle(element);
      return { colour: style.backgroundColor, opacity: style.opacity, height: element.getBoundingClientRect().height };
    });
    const page_ = await page.locator('.Wk').evaluate(element => getComputedStyle(element).backgroundColor);
    for (const name of ['rail', 'fill', 'thumb']) {
      const { colour, opacity, height } = await paint(name);
      expect(colour, name).not.toBe('rgba(0, 0, 0, 0)');
      expect(colour, name).not.toBe(page_);
      expect(opacity, name).toBe('1');
      expect(height, name).toBeGreaterThanOrEqual(2);
    }
    expect((await paint('thumb')).colour).not.toBe((await paint('rail')).colour);
    await shot('t8-forced-colours', 'viewport');
  });

  for (const look of ['exam', 'phone'] as const) {
    test(`keeps Undo off the row that is written in, in the look of the ${look} (#720 K5)`, async ({ page, appUrl, shot }) => {
      const apart = async () => {
        const [pill, row] = [(await part(page, 'undo').boundingBox())!, (await page.locator('.WkRow[data-caret]').boundingBox())!];
        return row.y + row.height <= pill.y + 0.5 || row.y >= pill.y + pill.height - 0.5;
      };
      await open(page, appUrl, look === 'exam' ? { query: '&look=exam', seed: seedOf(numbers(16)) } : { query: '&look=phone', width: 412, height: 870, seed: seedOf(numbers(16)) });
      await box(page, 16).focus();
      await part(line(page, 16), 'delete').click();
      await expect(part(page, 'undo')).toBeVisible();
      await expect(box(page, 16)).toBeFocused();
      expect(await apart(), look).toBe(true);
      await shot(`k5-undo-${look}`, 'viewport');
      // Once something is typed, Undo would take that back and not the row: it is put away.
      if (look === 'exam') await page.keyboard.type('16+1'); else for (const name of ['digit-1', 'digit-6', 'plus', 'digit-1']) await key(page, name).click();
      await expect(result(page, 16)).toHaveAttribute('data-value', '17');
      await expect(part(page, 'undo')).toHaveCount(0);
      await expect(page.locator('.WkRow')).toHaveCount(16);
    });
  }

  test('shows the bubble of a held key whole (#720 K6)', async ({ page, appUrl, shot }) => {
    for (const look of ['phone', 'exam'] as const) {
      await open(page, appUrl, look === 'phone' ? { query: '&look=phone', width: 412, height: 870 } : { query: '&look=exam' });
      if (look === 'exam') await part(page.locator('.WkBar'), 'keypad').click();
      await key(page, 'page-functions').click();
      // The first row of keys: the bubble stands over the keypad's upper edge.
      const sin = (await key(page, 'sin').boundingBox())!;
      await page.mouse.move(sin.x + sin.width / 2, sin.y + sin.height / 2);
      await page.mouse.down();
      const bubble = key(page, 'sin').locator('.WkKey__held');
      await expect(bubble).toBeVisible();
      expect(await within(bubble, page.locator('.Wk')), look).toBe(true);
      // Nothing lies on it and nothing cuts it: the middle of each of its edges is its own.
      const own = await bubble.evaluate(element => {
        (element as HTMLElement).style.pointerEvents = 'auto';
        const box = element.getBoundingClientRect();
        const [x, y] = [(box.left + box.right) / 2, (box.top + box.bottom) / 2];
        return [[box.left + 2, y], [box.right - 2, y], [x, box.top + 2], [x, box.bottom - 2], [x, y]]
          .map(([px, py]) => element.contains(document.elementFromPoint(px!, py!)));
      });
      expect(own, look).toEqual([true, true, true, true, true]);
      await shot(`k6-held-${look}`, 'viewport');
      await page.mouse.up();
    }
  });

  test('gives ∞ on a long press of the integral, and the integral on a short one (#720)', async ({ page, appUrl }) => {
    await open(page, appUrl, { query: '&look=phone', width: 412, height: 870 });
    await key(page, 'page-functions').click();
    await expect(key(page, 'integral').locator('.WkKey__more')).toHaveText('∞');
    const place = (await key(page, 'integral').boundingBox())!;
    await page.mouse.move(place.x + place.width / 2, place.y + place.height / 2);
    await page.mouse.down();
    await expect(key(page, 'integral').locator('.WkKey__held')).toHaveText('∞');
    await page.mouse.up();
    expect(await texts(page)).toEqual(['infinity']);
    await expect(line(page, 1).locator('.MathField__sheet')).toContainText('∞');
    await key(page, 'enter').click();
    await key(page, 'integral').click();
    await expect.poll(async () => (await texts(page))![1]).toMatch(/^integral\(/);
  });

  test('gives the rows of an old sheet that have one colour their dashes (#720 K7)', async ({ page, appUrl, shot }) => {
    const old = seedOf([], [null, { kind: 'paired-data', rows: [['1', '2'], ['2', '4'], ['3', '7']], model: 'linear', prediction: '' }]);
    old.expressions = [{ id: 'e1', text: 'y = x', visible: true }, { id: 'e7', text: 'y = 2x', visible: true }, { id: 'e2', text: 'y = 3x', visible: true }];
    await open(page, appUrl, { query: '&look=exam', seed: old });
    await expect(graph(page)).toBeVisible();
    await expect(line(page, 1).locator('.WkRow__dash')).toHaveCount(0);
    await expect(line(page, 2).locator('.WkRow__dash')).toHaveCount(1);
    await expect(line(page, 3).locator('.WkRow__dash')).toHaveCount(0);
    const colour = (number: number) => part(line(page, number), 'dot').evaluate(element => getComputedStyle(element).getPropertyValue('--wk-curve'));
    expect(await colour(2)).toBe(await colour(1));
    expect(await colour(3)).not.toBe(await colour(1));
    await shot('k7-old-sheet', 'viewport');
  });
});
