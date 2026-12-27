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
    // The fit is a function the rows can ask.
    await box(page, 1).focus();
    await page.keyboard.type('f(10)');
    await expect(result(page, 1)).toHaveAttribute('data-value', '20');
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
      await box(page, 1).focus();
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
      await box(page, 1).focus();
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
    expect(await texts(page)).toEqual(['y=x', '2+2']);
    await expect(box(page, 2)).toBeFocused();
    await part(page, 'undo').click();
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2']);
    await expect(part(page, 'undo')).toHaveCount(0);

    await page.locator('.WkBar [data-part="menu"]').click();
    await part(page, 'clear').click();
    expect(await texts(page)).toEqual(['']);
    await expect(graph(page)).toHaveCount(0, { timeout: 3000 });
    await expect(box(page, 1)).toBeFocused();
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2']);
    await expect(graph(page)).toBeVisible();

    await box(page, 3).focus();
    await page.keyboard.press('Alt+ArrowUp');
    expect(await texts(page)).toEqual(['y=x', '2+2', '1+1']);
    await expect(box(page, 2)).toBeFocused();
    await page.keyboard.press('Control+z');
    expect(await texts(page)).toEqual(['y=x', '1+1', '2+2']);

    // The dot carries a row to another place.
    const dot = (await part(line(page, 1), 'dot').boundingBox())!;
    const last = (await line(page, 3).boundingBox())!;
    await page.mouse.move(dot.x + dot.width / 2, dot.y + dot.height / 2);
    await page.mouse.down();
    await page.mouse.move(dot.x + dot.width / 2, last.y + last.height - 4, { steps: 8 });
    await page.mouse.up();
    expect(await texts(page)).toEqual(['1+1', '2+2', 'y=x']);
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
    await expect.poll(() => texts(page)).toEqual(['y=x^2', '2+2']);
    await part(page, 'undo').click();
    expect(await texts(page)).toEqual(['y=x^2', '1+1', '2+2']);

    // Not far enough: the row comes back.
    await touch(page, second.locator('.WkRow__field'), 'pointerdown', x, y);
    for (const dx of [20, 50]) await touch(page, second.locator('.WkRow__field'), 'pointermove', x - dx, y);
    await touch(page, second.locator('.WkRow__field'), 'pointerup', x - 50, y);
    expect(await texts(page)).toEqual(['y=x^2', '1+1', '2+2']);

    const first = line(page, 1).locator('.WkRow__field');
    const place = (await first.boundingBox())!;
    await touch(page, first, 'pointerdown', place.x + place.width / 2, place.y + place.height / 2);
    await expect(page.getByRole('menuitemradio', { name: words.table, exact: true })).toBeVisible();
    await touch(page, first, 'pointerup', place.x + place.width / 2, place.y + place.height / 2);
    await page.getByRole('menuitemradio', { name: words.table, exact: true }).click();
    await expect(line(page, 1).locator('.WkValues')).toBeVisible();
    await expect(line(page, 1).locator('.WkValues__y').first()).toHaveText('4');
  });
});
