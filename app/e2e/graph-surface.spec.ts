import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { outDir } from './support/paths.ts';

/**
 * The graph of the new calculator (#716) on the surface lab (dist/gallery-surface.html, development builds only), over
 * HTTP in both browsers: what a hand does to it (mouse, fingers, wheel, keys, a new size, a typed row) and what is on
 * the picture then. Every test starts from a fresh page, on a box of 720 by 420 pixels unless it says otherwise: 36
 * pixels a unit, x from -10 to 10.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1000, height: 800 }, timezoneId: 'UTC', locale: 'en-US' });

type View = { xMin: number; xMax: number; yMin: number; yMax: number };
type Colour = readonly [number, number, number];

// The colours of the first curves, written out again here so that the pixel checks do not depend on the code.
const LIGHT: readonly Colour[] = [[0, 93, 190], [243, 75, 137], [32, 84, 0]];
const DARK: readonly Colour[] = [[30, 132, 244], [254, 108, 125]];
const WHITE: Colour = [255, 255, 255];

const canvas = (page: Page) => page.locator('canvas.GraphSurface__canvas');
const live = (page: Page) => page.locator('.GraphSurface__live');
const home = (page: Page) => page.locator('.GraphSurface__home');
const state = (page: Page) => page.locator('#lab-state');
/** The graph is at rest and all its rows are sampled for the view it shows. */
const settled = (page: Page, timeout = 15_000) => expect(canvas(page)).toHaveAttribute('data-render', 'done', { timeout });

async function openLab(page: Page, appUrl: string, query = 'preset=start&size=720x420'): Promise<void> {
  const errors: string[] = [];
  page.on('pageerror', error => errors.push(error.message));
  await page.goto(new URL(`gallery-surface.html?${query}`, appUrl).href);
  await settled(page);
  expect(errors).toEqual([]);
}

/** The view at rest. */
const viewOf = async (page: Page): Promise<View> => JSON.parse((await canvas(page).getAttribute('data-view'))!) as View;

/** Where the point (x, y) of the graph is in the canvas, in CSS pixels from its corner, for the view at rest. */
async function spot(page: Page, x: number, y: number): Promise<{ x: number; y: number }> {
  const view = await viewOf(page);
  const box = (await canvas(page).boundingBox())!;
  return { x: (x - view.xMin) / (view.xMax - view.xMin) * box.width, y: (view.yMax - y) / (view.yMax - view.yMin) * box.height };
}
/** The same place in the page, for the mouse: on a whole pixel, as a mouse is. */
async function place(page: Page, x: number, y: number): Promise<{ x: number; y: number }> {
  const at = await spot(page, x, y);
  const box = (await canvas(page).boundingBox())!;
  return { x: Math.round(box.x + at.x), y: Math.round(box.y + at.y) };
}
/** The point of the graph that is at a place of the canvas, for the view at rest. */
async function under(page: Page, at: { x: number; y: number }): Promise<{ x: number; y: number }> {
  const view = await viewOf(page);
  const box = (await canvas(page).boundingBox())!;
  return { x: view.xMin + at.x / box.width * (view.xMax - view.xMin), y: view.yMax - at.y / box.height * (view.yMax - view.yMin) };
}

/** How many pixels within `reach` CSS pixels of the point (x, y) of the graph are within `tolerance` a channel of `colour`. */
async function inked(page: Page, x: number, y: number, colour: Colour, reach = 4, tolerance = 36): Promise<number> {
  const at = await spot(page, x, y);
  return canvas(page).evaluate((element, [centre, wanted, far, within]) => {
    const target = element as HTMLCanvasElement;
    const scale = target.width / target.clientWidth;
    const left = Math.max(0, Math.round((centre.x - far) * scale)), top = Math.max(0, Math.round((centre.y - far) * scale));
    const size = Math.max(1, Math.round(2 * far * scale));
    const data = target.getContext('2d')!.getImageData(left, top, size, size).data;
    let count = 0;
    for (let index = 0; index < data.length; index += 4) {
      if (Math.abs(data[index]! - wanted[0]) <= within && Math.abs(data[index + 1]! - wanted[1]) <= within && Math.abs(data[index + 2]! - wanted[2]) <= within) count += 1;
    }
    return count;
  }, [at, colour, reach, tolerance] as const);
}
/** The colour of the pixel at the point (x, y) of the graph. */
async function pixel(page: Page, x: number, y: number): Promise<Colour> {
  const at = await spot(page, x, y);
  return canvas(page).evaluate((element, centre) => {
    const target = element as HTMLCanvasElement;
    const scale = target.width / target.clientWidth;
    const data = target.getContext('2d')!.getImageData(Math.round(centre.x * scale), Math.round(centre.y * scale), 1, 1).data;
    return [data[0]!, data[1]!, data[2]!] as const;
  }, at);
}
/** The lab with rows of its own, on the box of 720 by 420. */
const rowsOf = (rows: readonly string[], more = ''): string => `rows=${encodeURIComponent(rows.join(';'))}&size=720x420${more}`;
/** The whole picture, to tell whether two states look the same. */
const picture = (page: Page) => canvas(page).evaluate(element => (element as HTMLCanvasElement).toDataURL());

/** One event of a finger at a place of the canvas (CSS pixels from its corner). */
async function finger(page: Page, type: 'pointerdown' | 'pointermove' | 'pointerup' | 'pointercancel', id: number, x: number, y: number): Promise<void> {
  await canvas(page).evaluate((element, [kind, pointer, left, top]) => {
    const box = element.getBoundingClientRect();
    element.dispatchEvent(new PointerEvent(kind, {
      pointerId: pointer, pointerType: 'touch', isPrimary: pointer === 11, clientX: box.left + left, clientY: box.top + top,
      bubbles: true, cancelable: true, button: 0, buttons: kind === 'pointerup' || kind === 'pointercancel' ? 0 : 1
    }));
  }, [type, id, x, y] as const);
}
/** A finger slides from one place to another in `steps` events. */
async function slide(page: Page, id: number, from: { x: number; y: number }, to: { x: number; y: number }, steps = 6, pause = 0): Promise<void> {
  for (let step = 1; step <= steps; step += 1) {
    await finger(page, 'pointermove', id, from.x + (to.x - from.x) * step / steps, from.y + (to.y - from.y) * step / steps);
    if (pause) await page.waitForTimeout(pause);
  }
}

const HOME: View = { xMin: -10, xMax: 10, yMin: -5.83333333333, yMax: 5.83333333333 };
function expectView(view: View, wanted: View, digits = 3): void {
  for (const edge of ['xMin', 'xMax', 'yMin', 'yMax'] as const) expect(view[edge], edge).toBeCloseTo(wanted[edge], digits);
}

test.describe('the picture', () => {
  test('shows the rows on one canvas, with equal scales, and no control', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    expect(await canvas(page).evaluate(element => [(element as HTMLCanvasElement).width, (element as HTMLCanvasElement).height])).toEqual([720, 420]);
    expectView(await viewOf(page), HOME, 9);
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1 row-2');
    // x^2 - 3 goes through (2, 1) and (-1, -2); sin(x) through (pi/2, 1).
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
    expect(await inked(page, -1, -2, LIGHT[0]!)).toBeGreaterThan(4);
    expect(await inked(page, Math.PI / 2, 1, LIGHT[1]!, 7)).toBeGreaterThan(4);
    // Nothing of a curve where none is: between the grid lines the page shows.
    expect(await inked(page, -7.5, 3.5, LIGHT[0]!, 6)).toBe(0);
    expect(await inked(page, -7.5, 3.5, WHITE, 6, 6)).toBeGreaterThan(100);
    await expect(canvas(page)).toHaveAttribute('role', 'img');
    await expect(canvas(page)).toHaveAttribute('aria-label', 'Graph of x^2-3, sin(x). x from −10 to 10, y from −5.83 to 5.83.');
    await expect(page.locator('.GraphSurface button')).toHaveCount(0);
    await expect(live(page)).toHaveText('');
    await shot('start', page.locator('.GraphSurface'));
  });

  test('draws rows as solid lines; a dash is a border that is left out, or a second sign when more contrast is asked for', async ({ page, appUrl, shot }) => {
    /** How many of 60 places along the line have ink of `colour` on them: all of them for a solid line. */
    const along = async (line: (x: number) => number, colour: Colour): Promise<number> => {
      let count = 0;
      for (let step = 0; step < 60; step += 1) {
        const x = 0.4 + step * 0.031;
        if (await inked(page, x, line(x), colour, 1.5, 60) > 0) count += 1;
      }
      return count;
    };
    await openLab(page, appUrl);
    expect(await along(Math.sin, LIGHT[1]!)).toBe(60);
    await page.emulateMedia({ contrast: 'more' });
    // A gap of a dash is five pixels: a few places of the sixty fall into one.
    await expect.poll(() => along(Math.sin, LIGHT[1]!)).toBeLessThan(56);
    expect(await along(Math.sin, LIGHT[1]!)).toBeGreaterThan(20);
    await shot('more-contrast', page.locator('.GraphSurface'));
    await page.emulateMedia({ contrast: 'no-preference' });
    await expect.poll(() => along(Math.sin, LIGHT[1]!)).toBe(60);

    // y < 2x + 1 leaves its border out: dashed. y >= -x - 2 has it: solid.
    await openLab(page, appUrl, 'preset=relations&size=720x420');
    const strict = await along(x => 2 * x + 1, LIGHT[0]!);
    expect(strict).toBeGreaterThan(20);
    expect(strict).toBeLessThan(56);
    expect(await along(x => -x - 2, LIGHT[1]!)).toBe(60);

    // Six rows, six solid lines.
    await openLab(page, appUrl, 'preset=six&size=720x420');
    expect(await along(x => x + 3, LIGHT[1]!)).toBe(60);
    expect(await along(x => x, LIGHT[2]!)).toBe(60);
    await shot('six', page.locator('.GraphSurface'));
    await openLab(page, appUrl, 'preset=six&size=720x420&theme=dark');
    await shot('six-dark', page.locator('.GraphSurface'));
  });

  test('follows a row as it is typed', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    expect(await inked(page, 0, 1, LIGHT[1]!, 7)).toBe(0);
    await page.locator('.SurfaceLab__input').nth(1).fill('cos(x)');
    await settled(page);
    expect(await inked(page, 0, 1, LIGHT[1]!, 7)).toBeGreaterThan(4);
    await expect(canvas(page)).toHaveAttribute('aria-label', /^Graph of x\^2-3, cos\(x\)\./);
    // A row with a mistake leaves the picture; the other stays.
    await page.locator('.SurfaceLab__input').nth(1).fill('cos(x');
    await settled(page);
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1');
    expect(await inked(page, 0, 1, LIGHT[1]!, 7)).toBe(0);
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
  });

  test('is dark on a dark page', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&theme=dark');
    expect(await inked(page, 2, 1, DARK[0]!)).toBeGreaterThan(4);
    expect(await inked(page, Math.PI / 2, 1, DARK[1]!, 7)).toBeGreaterThan(4);
    expect(await inked(page, -7.5, 3.5, [27, 27, 27], 6, 8)).toBeGreaterThan(100);
    await shot('dark', page.locator('.GraphSurface'));
  });

  test('draws filled relations, open and closed ends, paths, sequences, and the points and the fit of a table', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=relations&size=720x420');
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1 row-2 row-3 row-4');
    // (0.5, 0.5) is inside all three regions, (-8.5, 5.5) in none.
    expect(await inked(page, 0.5, 0.5, WHITE, 3, 6)).toBe(0);
    expect(await inked(page, -8.5, 5.5, WHITE, 3, 6)).toBeGreaterThan(20);
    await shot('relations', page.locator('.GraphSurface'));

    await openLab(page, appUrl, 'preset=pieces&size=720x420');
    // {x < 1: x, x >= 1: 3}: the end at (1, 1) is a ring, the one at (1, 3) a dot.
    expect(await inked(page, 1, 1, LIGHT[0]!, 1.5)).toBe(0);
    expect(await inked(page, 1, 1, LIGHT[0]!, 6)).toBeGreaterThan(20);
    expect(await inked(page, 1, 3, LIGHT[0]!, 1.5)).toBeGreaterThan(6);
    await shot('pieces', page.locator('.GraphSurface'));

    await openLab(page, appUrl, 'preset=paths&size=720x420');
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1 row-2 row-3');
    // r = 4 + 3cos(3theta) reaches (7, 0); the ellipse goes through (0, 3).
    expect(await inked(page, 7, 0, LIGHT[0]!, 5)).toBeGreaterThan(4);
    expect(await inked(page, 0, 3, LIGHT[1]!, 8)).toBeGreaterThan(4);
    await shot('paths', page.locator('.GraphSurface'));

    await openLab(page, appUrl, 'preset=sequence&size=720x420');
    // n^2 - 3 at n = 2 and n = -1.
    expect(await inked(page, 2, 1, LIGHT[0]!, 2)).toBeGreaterThan(8);
    expect(await inked(page, -1, -2, LIGHT[0]!, 2)).toBeGreaterThan(8);
    expect(await inked(page, 1.5, 1, LIGHT[0]!, 2)).toBe(0);
    await shot('sequence', page.locator('.GraphSurface'));

    await openLab(page, appUrl, 'preset=table&size=720x420');
    // The points of the table are in the second colour, the fitted line in the third.
    expect(await inked(page, -6, -4.1, LIGHT[1]!, 2)).toBeGreaterThan(8);
    expect(await inked(page, 4, 4.2, LIGHT[1]!, 2)).toBeGreaterThan(8);
    expect(await inked(page, 0, 1.2, LIGHT[2]!, 10)).toBeGreaterThan(4);
    await shot('table', page.locator('.GraphSurface'));
  });
});

test.describe('a sharp picture at other pixel ratios', () => {
  test.use({ deviceScaleFactor: 2 });
  test('has two pixels for one at a ratio of two', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    expect(await canvas(page).evaluate(element => [(element as HTMLCanvasElement).width, (element as HTMLCanvasElement).height])).toEqual([1440, 840]);
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(16);
  });
});

test.describe('the mouse', () => {
  test('a drag moves the picture with the pointer; Home is there once it moved and goes back', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    await expect(home(page)).toHaveCount(0);
    const from = await place(page, -7, 4);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(from.x + 5, from.y);
    await expect(canvas(page)).toHaveAttribute('data-hand', 'hold');
    await page.mouse.move(from.x + 105, from.y + 40, { steps: 8 });
    await expect(home(page)).toBeVisible();
    await page.waitForTimeout(90);
    await page.mouse.up();
    await settled(page);
    // 100 pixels right and 40 down from where the drag began, at 36 pixels a unit.
    expectView(await viewOf(page), { xMin: -10 - 100 / 36, xMax: 10 - 100 / 36, yMin: HOME.yMin + 40 / 36, yMax: HOME.yMax + 40 / 36 });
    await expect(state(page)).toContainText('"xMin":-12.7777');
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
    await shot('dragged', page.locator('.GraphSurface'));
    await expect(home(page)).toHaveAccessibleName('Home');
    await home(page).click();
    await settled(page);
    expectView(await viewOf(page), HOME, 9);
    await expect(state(page)).toContainText('View: none');
    await expect(home(page)).toHaveCount(0);
  });

  test('a drag that is let go in motion stays where the mouse let go (#720)', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const from = await place(page, -7, 4);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(from.x + 5, from.y);
    for (let step = 1; step <= 8; step += 1) await page.mouse.move(from.x + 5 + step * 20, from.y);
    await page.mouse.up();
    await settled(page);
    const view = await viewOf(page);
    // The pointer went 160 pixels after the drag began, and so did the picture: a throw is for a finger.
    expect((HOME.xMin - view.xMin) * 36).toBeCloseTo(160, 1);
    expect(view.yMin).toBeCloseTo(HOME.yMin, 6);
  });

  test('with less motion asked for, nothing goes on by itself', async ({ page, appUrl }) => {
    await page.emulateMedia({ reducedMotion: 'reduce' });
    await openLab(page, appUrl);
    const from = await place(page, -7, 4);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(from.x + 5, from.y);
    for (let step = 1; step <= 8; step += 1) await page.mouse.move(from.x + 5 + step * 20, from.y);
    await page.mouse.up();
    await settled(page);
    expect((HOME.xMin - (await viewOf(page)).xMin) * 36).toBeCloseTo(160, 1);
  });

  test('the wheel zooms at the pointer, and so does a pinch on a trackpad', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const at = await spot(page, 3, 2);
    const mouse = await place(page, 3, 2);
    await page.mouse.move(mouse.x, mouse.y);
    await page.mouse.wheel(0, -300);
    await expect(home(page)).toBeVisible();
    await settled(page);
    let view = await viewOf(page);
    expect(view.xMax - view.xMin).toBeCloseTo(20 / Math.exp(300 * 0.0016), 2);
    let below = await under(page, at);
    expect(below.x).toBeCloseTo(3, 1);
    expect(below.y).toBeCloseTo(2, 1);
    // Scales stay equal.
    expect((view.xMax - view.xMin) / 720).toBeCloseTo((view.yMax - view.yMin) / 420, 6);
    await page.mouse.wheel(0, 300);
    await settled(page);
    expectView(await viewOf(page), HOME, 2);

    // A pinch on a trackpad is a wheel with Control held, in small steps.
    await canvas(page).evaluate((element, where) => {
      const box = element.getBoundingClientRect();
      for (let step = 0; step < 10; step += 1) element.dispatchEvent(new WheelEvent('wheel', { deltaY: -5, ctrlKey: true, clientX: box.left + where.x, clientY: box.top + where.y, bubbles: true, cancelable: true }));
    }, at);
    await settled(page);
    view = await viewOf(page);
    expect(view.xMax - view.xMin).toBeCloseTo(20 / Math.exp(0.5), 1);
    below = await under(page, at);
    expect(below.x).toBeCloseTo(3, 1);
    expect(below.y).toBeCloseTo(2, 1);
  });

  test('a double click zooms in at the point', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const at = await spot(page, 5, 3);
    const mouse = await place(page, 5, 3);
    await page.mouse.dblclick(mouse.x, mouse.y);
    await settled(page);
    const view = await viewOf(page);
    expect(view.xMax - view.xMin).toBeCloseTo(10, 6);
    const below = await under(page, at);
    expect(below.x).toBeCloseTo(5, 1);
    expect(below.y).toBeCloseTo(3, 1);
  });

  test('a drag with Shift stretches one axis', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const at = await spot(page, 4, -3);
    const mouse = await place(page, 4, -3);
    await page.keyboard.down('Shift');
    await page.mouse.move(mouse.x, mouse.y);
    await page.mouse.down();
    await page.mouse.move(mouse.x + 10, mouse.y + 1);
    await page.mouse.move(mouse.x + 80, mouse.y + 3, { steps: 4 });
    await page.mouse.up();
    await page.keyboard.up('Shift');
    await settled(page);
    const view = await viewOf(page);
    expect(view.xMax - view.xMin).toBeCloseTo(20 / Math.exp(80 / 160), 6);
    expect(view.yMin).toBeCloseTo(HOME.yMin, 9);
    expect(view.yMax).toBeCloseTo(HOME.yMax, 9);
    expect((await under(page, at)).x).toBeCloseTo(4, 1);
  });

  test('a press on a curve chooses it and follows it with a point and its coordinates', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const before = await picture(page);
    const from = await place(page, -2.5, 3.25);
    await page.mouse.move(from.x, from.y);
    await expect(canvas(page)).toHaveAttribute('data-hand', 'point');
    await page.mouse.down();
    await expect(state(page)).toContainText('Chosen: row-1');
    const to = await place(page, -2, 2);
    await page.mouse.move(to.x, to.y, { steps: 5 });
    await expect.poll(() => picture(page)).not.toBe(before);
    await shot('traced', page.locator('.GraphSurface'));
    await page.mouse.up();
    // The point is on the curve above the pointer: x^2 - 3 at -2 is 1. The view did not move.
    await expect(live(page)).toHaveText('x^2-3: (−2, 1)');
    await expect(state(page)).toContainText('View: none');
    await expect(home(page)).toHaveCount(0);
    // A click where nothing is takes the point away; the curve stays chosen, with its dots.
    const empty = await place(page, -7.5, 3.5);
    await page.mouse.click(empty.x, empty.y);
    await expect(state(page)).toContainText('Chosen: row-1');
    expect(await inked(page, Math.sqrt(3), 0, LIGHT[0]!, 3)).toBeGreaterThan(20);
  });

  test('a click on a dot shows its coordinates and a second click hides them', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&chosen=1');
    const before = await picture(page);
    const root = await place(page, Math.sqrt(3), 0);
    await page.mouse.click(root.x, root.y);
    await expect(live(page)).toHaveText('Root of x^2-3: (1.7321, 0)');
    await expect.poll(() => picture(page)).not.toBe(before);
    const shown = await picture(page);
    await shot('label', page.locator('.GraphSurface'));
    // Another dot: both labels are there.
    const low = await place(page, 0, -3);
    await page.mouse.click(low.x, low.y);
    await expect(live(page)).toHaveText('Minimum of x^2-3: (0, −3)');
    await shot('two-labels', page.locator('.GraphSurface'));
    await page.waitForTimeout(400);
    await page.mouse.click(low.x, low.y);
    await page.mouse.move(root.x + 200, root.y - 150);
    await expect.poll(() => picture(page)).toBe(shown);
    await page.waitForTimeout(400);
    await page.mouse.click(root.x, root.y);
    await page.mouse.move(root.x + 200, root.y - 150);
    await expect.poll(() => picture(page)).toBe(before);
    await expect(state(page)).toContainText('View: none');
  });
});

test.describe('dots and their labels (#720)', () => {
  /** A click on the point (x, y) of the graph. */
  const click = async (page: Page, x: number, y: number): Promise<void> => {
    const at = await place(page, x, y);
    await page.mouse.click(at.x, at.y);
  };

  test('two relations have a dot where they meet, with its numbers', async ({ page, appUrl, shot }) => {
    // 3x + 2y = 16 and 4x - 7y = 3 meet at (118/29, 55/29).
    await openLab(page, appUrl, rowsOf(['3x+2y=16', '4x-7y=3'], '&chosen=1'));
    expect(await inked(page, 118 / 29, 55 / 29, LIGHT[0]!, 3)).toBeGreaterThan(20);
    await click(page, 118 / 29, 55 / 29);
    await expect(live(page)).toHaveText('Intersection of 3x+2y=16 and 4x-7y=3: (4.0690, 1.8966)');
    await shot('meet-lines', page.locator('.GraphSurface'));

    // A circle and a line that is not solved for y: (-3, 4) and (4.68, -1.76).
    await openLab(page, appUrl, rowsOf(['x^2+y^2=25', '3x+4y=7'], '&chosen=1'));
    await click(page, -3, 4);
    await expect(live(page)).toHaveText('Intersection of x^2+y^2=25 and 3x+4y=7: (−3, 4)');
    await click(page, 4.68, -1.76);
    await expect(live(page)).toHaveText('Intersection of x^2+y^2=25 and 3x+4y=7: (4.68, −1.76)');
    await shot('meet-circle-line', page.locator('.GraphSurface'));

    // Two circles: (3, 4) and (3, -4).
    await openLab(page, appUrl, rowsOf(['x^2+y^2=25', '(x-6)^2+y^2=25'], '&chosen=2'));
    await click(page, 3, 4);
    await expect(live(page)).toHaveText('Intersection of x^2+y^2=25 and (x-6)^2+y^2=25: (3, 4)');
    await click(page, 3, -4);
    await expect(live(page)).toHaveText('Intersection of x^2+y^2=25 and (x-6)^2+y^2=25: (3, −4)');
    await shot('meet-circles', page.locator('.GraphSurface'));
  });

  test('the tenth and the twelfth row have their dots', async ({ page, appUrl, shot }) => {
    const rows = ['x^2-3', 'sin(x)', '2x+1', 'sqrt(x+8)', '1/x', 'abs(x)-5', 'cos(2x)+4', 'x/3', '-x', 'e^x', '5-x', 'x-2'];
    // Twelve rows stand above the graph: a window that shows all of it.
    await page.setViewportSize({ width: 1000, height: 1100 });
    await openLab(page, appUrl, rowsOf(rows, '&chosen=12'));
    // x - 2 meets 5 - x at (3.5, 1.5) and -x at (1, -1).
    await click(page, 3.5, 1.5);
    await expect(live(page)).toHaveText('Intersection of 5-x and x-2: (3.5, 1.5)');
    await click(page, 1, -1);
    await expect(live(page)).toHaveText('Intersection of -x and x-2: (1, −1)');
    await shot('twelve', page.locator('.GraphSurface'));
    await openLab(page, appUrl, rowsOf(rows, '&chosen=10'));
    // e^x meets 5 - x where x + e^x = 5.
    await click(page, 1.30656, 3.69344);
    await expect(live(page)).toHaveText('Intersection of e^x and 5-x: (1.3066, 3.6934)');
  });

  test('a hole is an open ring that says so', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['(x^2-4)/(x-2)'], '&chosen=1'));
    expect(await inked(page, 2, 4, LIGHT[0]!, 1.5)).toBe(0);
    expect(await inked(page, 2, 4, LIGHT[0]!, 6)).toBeGreaterThan(20);
    await click(page, 2, 4);
    await expect(live(page)).toHaveText('(x^2-4)/(x-2): (2, undefined)');
    await shot('hole', page.locator('.GraphSurface'));
    // A point that follows the curve stops on the ring and says the same.
    const from = await place(page, 0, 2), to = await place(page, 2, 4);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(to.x, to.y, { steps: 6 });
    await page.mouse.up();
    await expect(live(page)).toHaveText('(x^2-4)/(x-2): (2, undefined)');

    await openLab(page, appUrl, rowsOf(['sin(x)/x'], '&chosen=1'));
    expect(await inked(page, 0, 1, LIGHT[0]!, 1.5)).toBe(0);
    await click(page, 0, 1);
    await expect(live(page)).toHaveText('sin(x)/x: (0, undefined)');

    // The ends of pieces: the open one is undefined there, the solid one has its value.
    await openLab(page, appUrl, 'rows=' + encodeURIComponent('{x < 1: x}') + '&size=720x420&chosen=1');
    await click(page, 1, 1);
    await expect(live(page)).toHaveText('{x < 1: x}: (1, undefined)');
    await openLab(page, appUrl, 'preset=pieces&size=720x420&chosen=1');
    await click(page, 1, 3);
    await expect(live(page)).toHaveText(/\(1, 3\)$/);
    await shot('ends', page.locator('.GraphSurface'));
  });

  test('a curve has a dot where it crosses the y axis, and a closed curve at its four sides', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['2x+1'], '&chosen=1'));
    expect(await inked(page, 0, 1, LIGHT[0]!, 3)).toBeGreaterThan(20);
    await click(page, 0, 1);
    await expect(live(page)).toHaveText('Y-intercept of 2x+1: (0, 1)');
    await click(page, -0.5, 0);
    await expect(live(page)).toHaveText('Root of 2x+1: (−0.5, 0)');
    await shot('intercept', page.locator('.GraphSurface'));

    await openLab(page, appUrl, rowsOf(['(x-1)^2+(y-2)^2=9'], '&chosen=1'));
    for (const [x, y, said] of [[1, 5, 'Maximum: (1, 5)'], [1, -1, 'Minimum: (1, −1)'], [-2, 2, 'Leftmost point: (−2, 2)'], [4, 2, 'Rightmost point: (4, 2)']] as const) {
      await click(page, x, y);
      await expect(live(page)).toHaveText(said.replace(':', ' of (x-1)^2+(y-2)^2=9:'));
    }
    await shot('sides', page.locator('.GraphSurface'));
  });

  test('a coordinate has five significant digits and at least three decimals', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['1200*1.05^x', '3000'], '&chosen=1&view=-5,40,-500,5000'));
    // 1200 * 1.05^x = 3000 at x = ln(2.5) / ln(1.05).
    await click(page, Math.log(2.5) / Math.log(1.05), 3000);
    await expect(live(page)).toHaveText('Intersection of 1200*1.05^x and 3000: (18.780, 3000)');
    await click(page, 0, 1200);
    await expect(live(page)).toHaveText('Y-intercept of 1200*1.05^x: (0, 1200)');
    await shot('digits', page.locator('.GraphSurface'));
  });

  test('a polar curve says its angle, and two of them have dots where they cross', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['r=2+2cos(theta)', 'r=3sin(theta)'], '&chosen=1&view=-3,5,-2.5,3.2'));
    // They cross at the angle 2 atan(2/3), at (180/169, 432/169).
    await click(page, 180 / 169, 432 / 169);
    await expect(live(page)).toHaveText(/^Intersection of r=2\+2cos\(theta\) and r=3sin\(theta\): θ = 1\.1760\s+\(1\.0651, 2\.5562\)$/);
    await shot('polar-cross', page.locator('.GraphSurface'));
    // A point that follows the first curve says the angle it is at, and is the curve's point at that angle.
    const curve = (angle: number): readonly [number, number] => [(2 + 2 * Math.cos(angle)) * Math.cos(angle), (2 + 2 * Math.cos(angle)) * Math.sin(angle)];
    const from = await place(page, ...curve(0.3)), to = await place(page, ...curve(0.6));
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    await page.mouse.move(to.x, to.y, { steps: 5 });
    await page.mouse.up();
    await expect(live(page)).toHaveText(/^r=2\+2cos\(theta\): θ = 0\.\d+\s+\(\d\.\d+, \d\.\d+\)$/);
    const [angle, x, y] = (await live(page).textContent())!.match(/\d\.\d+/g)!.map(Number) as [number, number, number];
    expect(Math.abs(angle - 0.6)).toBeLessThan(0.03);
    expect(x).toBeCloseTo(curve(angle)[0], 3);
    expect(y).toBeCloseTo(curve(angle)[1], 3);
    await shot('polar-trace', page.locator('.GraphSurface'));

    await openLab(page, appUrl, rowsOf(['(t^2-2, t)', '(t, t^2-2)'], '&chosen=1'));
    await click(page, 2, 2);
    await expect(live(page)).toHaveText(/t = 2\s+\(2, 2\)$/);
  });

  test('an accumulation function and a derivative have their dots, with the function\'s own numbers', async ({ page, appUrl, shot }) => {
    // The integral of sin from 0 is 1 - cos(x): highest at (pi, 2), and 1 at pi/2.
    await openLab(page, appUrl, rowsOf(['integral(sin(t), 0, x)', '1'], '&chosen=1'));
    await click(page, Math.PI, 2);
    await expect(live(page)).toHaveText('Maximum of integral(sin(t), 0, x): (3.1416, 2)');
    await click(page, Math.PI / 2, 1);
    await expect(live(page)).toHaveText('Intersection of integral(sin(t), 0, x) and 1: (1.5708, 1)');
    await shot('long-integral', page.locator('.GraphSurface'));

    await openLab(page, appUrl, rowsOf(['f(x) = x^3 - 3x', "f'(x)"], '&chosen=2'));
    await click(page, 1, 0);
    await expect(live(page)).toHaveText("Root of f'(x): (1, 0)");
    await click(page, 0, -3);
    await expect(live(page)).toHaveText("Minimum of f'(x): (0, −3)");
    await shot('long-derivative', page.locator('.GraphSurface'));
  });
});

test.describe('the last small round (#720)', () => {
  const lab = (rows: readonly string[], more: string): string => `rows=${encodeURIComponent(rows.join(';'))}${more}`;
  /** A box of the page a little larger: what must not hold a dot's middle, or touch a number. */
  type Rect = { x: number; y: number; width: number; height: number };
  /** Whether the point (x, y) of the graph is under the Home button, or within `room` pixels of it. */
  async function underHome(page: Page, x: number, y: number, room = 6): Promise<boolean> {
    const at = await place(page, x, y);
    const box = (await home(page).boundingBox()) as Rect;
    return at.x > box.x - room && at.x < box.x + box.width + room && at.y > box.y - room && at.y < box.y + box.height + room;
  }
  /** A drag of the mouse from the middle of the graph. */
  async function drag(page: Page, dx: number, dy: number): Promise<void> {
    const box = (await canvas(page).boundingBox())!;
    const x = Math.round(box.x + box.width / 2), y = Math.round(box.y + box.height / 2);
    await page.mouse.move(x, y);
    await page.mouse.down();
    await page.mouse.move(x + dx / 2, y + dy / 2, { steps: 4 });
    await page.mouse.move(x + dx, y + dy, { steps: 4 });
    await page.waitForTimeout(150);
    await page.mouse.up();
    await settled(page);
  }

  for (const size of ['400x157', '720x420']) {
    test(`a curve with many turns has its dots on both halves, at ${size}; where they are too many, the picture says so`, async ({ page, appUrl, shot }) => {
      // The integral of cos(t^2) turns where t^2 is an odd multiple of pi/2: 32 times on each side of zero before 10.
      await openLab(page, appUrl, lab(['integral(cos(t^2),0,x)'], `&chosen=1&size=${size}`));
      await expect(canvas(page)).toHaveAttribute('data-notes', '');
      for (const [x, y, said] of [
        [1.2533, 0.97745, 'Maximum of integral(cos(t^2),0,x): (1.2533, 0.97745)'], [9.7887, 0.67773, 'Maximum of integral(cos(t^2),0,x): (9.7887, 0.67773)'],
        [-9.7887, -0.67773, 'Minimum of integral(cos(t^2),0,x): (−9.7887, −0.67773)']
      ] as const) {
        const at = await place(page, x, y);
        await page.mouse.click(at.x, at.y);
        await expect(live(page)).toHaveText(said);
      }
      await shot(`many-turns-${size}`, page.locator('.GraphSurface'));
      // Twice as wide a view has four times the turns: the dots stand around the middle, and the rest is said.
      await canvas(page).focus();
      await page.keyboard.press('-');
      await page.keyboard.press('-');
      await settled(page);
      await expect(canvas(page)).toHaveAttribute('data-notes', 'Not every point was found');
      const near = await place(page, -1.2533, -0.97745);
      await page.mouse.click(near.x, near.y);
      await expect(live(page)).toHaveText('Minimum of integral(cos(t^2),0,x): (−1.2533, −0.97745)');
      await shot(`many-turns-out-${size}`, page.locator('.GraphSurface'));
    });
  }

  for (const [name, more] of [['the low picture of the exam', '&chosen=1&size=400x157'], ['a tall narrow picture', '&chosen=1&size=343x350']] as const) {
    test(`the fit shows the ring of a hole, and no point of it is under Home: ${name}`, async ({ page, appUrl, shot }) => {
      // (x^2 - 4)/(x - 2) is x + 2 with a hole at (2, 4); its root is (-2, 0) and it crosses the y axis at (0, 2).
      await openLab(page, appUrl, lab(['(x^2-4)/(x-2)'], more));
      await page.locator('#lab-fit').click();
      await settled(page);
      await expect(home(page)).toBeVisible();
      const view = await viewOf(page);
      for (const [x, y] of [[2, 4], [-2, 0], [0, 2]] as const) {
        expect(x > view.xMin && x < view.xMax && y > view.yMin && y < view.yMax, `(${x}, ${y}) in view`).toBe(true);
        expect(await underHome(page, x, y), `(${x}, ${y}) under Home`).toBe(false);
      }
      // The ring is there: the page's colour inside it, the curve's around it.
      expect(await pixel(page, 2, 4)).toEqual(WHITE);
      expect(await inked(page, 2, 4, LIGHT[0]!, 6)).toBeGreaterThan(20);
      await shot(`fit-ring-${more.split('=').pop()}`, page.locator('.GraphSurface'));
    });
  }

  test('the fit of a circle is a circle: equal scales in a low picture and a tall one', async ({ page, appUrl, shot }) => {
    for (const size of ['400x157', '343x350']) {
      await openLab(page, appUrl, lab(['x^2+y^2=25', 'x+1'], `&chosen=2&size=${size}`));
      await page.locator('#lab-fit').click();
      await settled(page);
      const view = await viewOf(page);
      const box = (await canvas(page).boundingBox())!;
      expect((view.xMax - view.xMin) / box.width).toBeCloseTo((view.yMax - view.yMin) / box.height, 6);
      // The whole circle, and where the line meets it.
      for (const [x, y] of [[5, 0], [-5, 0], [0, 5], [0, -5], [3, 4], [-4, -3]] as const) {
        expect(x > view.xMin && x < view.xMax && y > view.yMin && y < view.yMax, `(${x}, ${y})`).toBe(true);
        expect(await underHome(page, x, y), `(${x}, ${y}) under Home`).toBe(false);
      }
      await shot(`fit-circle-${size}`, page.locator('.GraphSurface'));
    }
  });

  test('Home goes to the corner that is free of dots and of numbers, and comes back', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['x^2-3'], '&chosen=1&size=400x157'));
    // The y axis near the right edge: its numbers and a root are at the top right.
    await drag(page, 170, -40);
    await expect(home(page)).toHaveAttribute('data-corner', 'top-left');
    for (const [x, y] of [[Math.sqrt(3), 0], [-Math.sqrt(3), 0], [0, -3]] as const) expect(await underHome(page, x, y)).toBe(false);
    await shot('home-top-left', page.locator('.GraphSurface'));
    // The x axis near the top as well: its numbers run along the top, and the button is below.
    await drag(page, -20, -25);
    await expect(home(page)).toHaveAttribute('data-corner', 'bottom-right');
    for (const [x, y] of [[Math.sqrt(3), 0], [-Math.sqrt(3), 0], [0, -3]] as const) expect(await underHome(page, x, y)).toBe(false);
    await shot('home-bottom-right', page.locator('.GraphSurface'));
    // Away from all of it: the top right again. The button still goes home.
    await drag(page, -150, 60);
    await expect(home(page)).toHaveAttribute('data-corner', 'top-right');
    await home(page).click();
    await settled(page);
    await expect(home(page)).toHaveCount(0);
  });

  test.describe('on a phone', () => {
    test.use({ viewport: { width: 412, height: 700 }, deviceScaleFactor: 2.625 });

    test('Home is over no dot and no number, and the fit leaves it its corner', async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, lab(['(x^2-4)/(x-2)'], '&look=phone&chosen=1'));
      await page.locator('#lab-fit').click();
      await settled(page);
      await expect(home(page)).toHaveAttribute('data-corner', 'top-right');
      for (const [x, y] of [[2, 4], [-2, 0], [0, 2]] as const) expect(await underHome(page, x, y), `(${x}, ${y})`).toBe(false);
      await shot('phone-fit-ring', page.locator('.GraphSurface'));
      // One finger brings the ring under the corner: the button leaves it.
      const ring = await spot(page, 2, 4);
      const box = (await canvas(page).boundingBox())!;
      // From a place well off the curve, by as much as the ring is from the corner.
      const from = { x: 100, y: box.height - 90 }, to = { x: from.x + box.width - 26 - ring.x, y: from.y + 26 - ring.y };
      await finger(page, 'pointerdown', 11, from.x, from.y);
      await slide(page, 11, from, to, 8, 20);
      await page.waitForTimeout(150);
      await finger(page, 'pointerup', 11, to.x, to.y);
      await settled(page);
      await expect(home(page)).not.toHaveAttribute('data-corner', 'top-right');
      for (const [x, y] of [[2, 4], [-2, 0], [0, 2]] as const) expect(await underHome(page, x, y), `(${x}, ${y}) after`).toBe(false);
      await shot('phone-home-moved', page.locator('.GraphSurface'));
    });
  });

  test('a pan inside what was sampled around the view keeps its curve, and the rest of it is drawn at rest', async ({ page, appUrl }) => {
    await openLab(page, appUrl, lab(['x^2-3', 'sin(x)'], '&chosen=1&size=720x420'));
    const from = await place(page, -7, 4);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    // The drag begins where the mouse has moved a little; from there, small steps to and fro with the hand still down.
    await page.mouse.move(from.x + 5, from.y);
    for (const [dx, dy] of [[30, 10], [60, 20], [90, 10], [60, -10], [20, -20], [-40, 0], [-90, 20]] as const) {
      await page.mouse.move(from.x + 5 + dx, from.y + dy, { steps: 3 });
      await page.waitForTimeout(60);
      const moved = await canvas(page).evaluate((element, [x, y]) => {
        const target = element as HTMLCanvasElement;
        const data = target.getContext('2d')!.getImageData(Math.round(x) - 4, Math.round(y) - 4, 9, 9).data;
        let count = 0;
        for (let index = 0; index < data.length; index += 4) if (Math.abs(data[index]! - 0) <= 40 && Math.abs(data[index + 1]! - 93) <= 40 && Math.abs(data[index + 2]! - 190) <= 40) count += 1;
        return count;
      }, [360 + dx + 36 * Math.sqrt(3), 210 + dy] as const);
      expect(moved, `the root at ${dx}, ${dy}`).toBeGreaterThan(4);
    }
    await page.mouse.up();
    await settled(page);
    expectView(await viewOf(page), { xMin: -10 + 90 / 36, xMax: 10 + 90 / 36, yMin: HOME.yMin + 20 / 36, yMax: HOME.yMax + 20 / 36 });
    // The edge that came into view is drawn: x^2 - 3 at x = 12.2 is far above, sin(x) is there.
    expect(await inked(page, 12.3, Math.sin(12.3), LIGHT[1]!)).toBeGreaterThan(4);
  });
});

test.describe('how regions look (#720)', () => {
  const sum = (colour: Colour): number => colour[0] + colour[1] + colour[2];

  test('one region is a clean tint; hatching comes with more contrast', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['x^2+y^2<=25']));
    // 15 parts of the first colour on a white page, at every pixel between the lines of the grid.
    const tint: Colour = [217, 231, 245];
    for (const [x, y] of [[1.5, 1.5], [-2.5, 2.7], [0.5, -3.5]] as const) expect(await inked(page, x, y, tint, 2.5, 5)).toBe(25);
    expect(await inked(page, 7.5, 3.5, WHITE, 2.5, 5)).toBe(25);
    await shot('region', page.locator('.GraphSurface'));
    await page.emulateMedia({ contrast: 'more' });
    await expect.poll(() => inked(page, 1.5, 1.5, tint, 2.5, 5)).toBeLessThan(8);
    // Lines of the hatching are 12 pixels apart.
    expect(await inked(page, 1.5, 1.5, LIGHT[0]!, 9, 60)).toBeGreaterThan(4);
    await shot('region-more-contrast', page.locator('.GraphSurface'));
  });

  test('with more regions, the place where all hold is the strong one', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=relations&size=720x420');
    // (0.5, 0.5) is in all three; (-3.5, 0.5) only in the disc, (7.5, 0.5) only under the lines; (-8.5, 5.5) in none.
    const all = sum(await pixel(page, 0.5, 0.5)), disc = sum(await pixel(page, -3.5, 0.5)), under = sum(await pixel(page, 7.5, 0.5));
    expect(sum(await pixel(page, -8.5, 5.5))).toBe(765);
    for (const one of [disc, under]) {
      expect(one).toBeLessThan(765);
      expect(one).toBeGreaterThan(765 - 75);
      expect(all).toBeLessThan(one - 90);
    }
    // No hatching: the pixels around a place are all the same.
    const [r, g, b] = await pixel(page, 0.5, 0.5);
    expect(await inked(page, 0.5, 0.5, [r, g, b], 2.5, 2)).toBe(25);
    await shot('regions', page.locator('.GraphSurface'));
  });
});

test.describe('fingers', () => {
  test('two fingers pinch about the point between them; one lifts and lands again without a jump', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await finger(page, 'pointerdown', 11, 300, 210);
    await finger(page, 'pointerdown', 12, 420, 210);
    await slide(page, 11, { x: 300, y: 210 }, { x: 240, y: 210 });
    await slide(page, 12, { x: 420, y: 210 }, { x: 480, y: 210 });
    // Twice as far apart, about the middle of the picture: twice as large.
    await finger(page, 'pointerup', 12, 480, 210);
    await slide(page, 11, { x: 240, y: 210 }, { x: 270, y: 230 });
    // The finger that stayed drags on from where the picture was: 30 right and 20 down at 72 pixels a unit.
    await finger(page, 'pointerdown', 12, 500, 100);
    await page.waitForTimeout(80);
    await finger(page, 'pointerup', 12, 500, 100);
    await page.waitForTimeout(80);
    await finger(page, 'pointerup', 11, 270, 230);
    await settled(page);
    expectView(await viewOf(page), { xMin: -5 - 30 / 72, xMax: 5 - 30 / 72, yMin: -HOME.yMax / 2 + 20 / 72, yMax: HOME.yMax / 2 + 20 / 72 }, 6);
  });

  test('a pinch moves and scales with the fingers', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    // The fingers are on (-2, 1) and (2, 1) and go to where (-4, 3) and (4, 3) were: half the size, about the point between them, moved up.
    const a = await spot(page, -2, 1), b = await spot(page, 2, 1);
    const c = await spot(page, -1, 2), d = await spot(page, 3, 2);
    await finger(page, 'pointerdown', 11, a.x, a.y);
    await finger(page, 'pointerdown', 12, b.x, b.y);
    for (let step = 1; step <= 6; step += 1) {
      await finger(page, 'pointermove', 11, a.x + (c.x - a.x) * step / 6, a.y + (c.y - a.y) * step / 6);
      await finger(page, 'pointermove', 12, b.x + (d.x - b.x) * step / 6, b.y + (d.y - b.y) * step / 6);
    }
    await shot('pinched', page.locator('.GraphSurface'));
    await page.waitForTimeout(80);
    await finger(page, 'pointerup', 12, d.x, d.y);
    await finger(page, 'pointerup', 11, c.x, c.y);
    await settled(page);
    // Each finger still has its point under it.
    const first = await under(page, c), second = await under(page, d);
    expect(first.x).toBeCloseTo(-2, 6);
    expect(first.y).toBeCloseTo(1, 6);
    expect(second.x).toBeCloseTo(2, 6);
    expect(second.y).toBeCloseTo(1, 6);
  });

  test('a finger on a curve follows it; elsewhere it moves the picture, and a swipe throws it', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    const from = await spot(page, -2.5, 3.25), to = await spot(page, -2, 2);
    await finger(page, 'pointerdown', 11, from.x + 9, from.y);
    await expect(state(page)).toContainText('Chosen: row-1');
    await slide(page, 11, from, to);
    await shot('finger-trace', page.locator('.GraphSurface'));
    await finger(page, 'pointerup', 11, to.x, to.y);
    await expect(live(page)).toHaveText('x^2-3: (−2, 1)');
    await expect(state(page)).toContainText('View: none');

    // Elsewhere: the picture goes with the finger, by what it moved after it began to move.
    await finger(page, 'pointerdown', 11, 100, 60);
    await finger(page, 'pointermove', 11, 110, 60);
    await slide(page, 11, { x: 110, y: 60 }, { x: 190, y: 100 });
    await page.waitForTimeout(80);
    await finger(page, 'pointerup', 11, 190, 100);
    await settled(page);
    expectView(await viewOf(page), { xMin: -10 - 80 / 36, xMax: 10 - 80 / 36, yMin: HOME.yMin + 40 / 36, yMax: HOME.yMax + 40 / 36 }, 6);

    // Measure an 8 ms sample interval in the page, independent of the time each
    // Playwright round trip takes. A 40 ms pause before lifting cancels a throw.
    await page.clock.install();
    await page.clock.pauseAt(await page.evaluate(() => Date.now() + 1000));
    await finger(page, 'pointerdown', 11, 600, 60);
    for (let x = 580; x >= 440; x -= 20) {
      await page.clock.runFor(8);
      await finger(page, 'pointermove', 11, x, 60);
    }
    await page.clock.runFor(8);
    await finger(page, 'pointerup', 11, 440, 60);
    await page.clock.resume();
    await settled(page);
    // 160 pixels with the finger, less the few before it counted as a move; then on by itself.
    expect((( await viewOf(page)).xMin + 10 + 80 / 36) * 36).toBeGreaterThan(175);
  });

  test('a finger that begins on a dot and moves follows the curve; a tap on the dot shows its coordinates', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&chosen=1');
    const root = await spot(page, Math.sqrt(3), 0), to = await spot(page, 2.5, 0);
    await finger(page, 'pointerdown', 11, root.x + 5, root.y + 8);
    await slide(page, 11, { x: root.x + 5, y: root.y + 8 }, to);
    await finger(page, 'pointerup', 11, to.x, to.y);
    await expect(live(page)).toHaveText('x^2-3: (2.5, 3.25)');
    await expect(state(page)).toContainText('View: none');
    await page.waitForTimeout(400);
    await finger(page, 'pointerdown', 11, root.x + 5, root.y + 8);
    await finger(page, 'pointerup', 11, root.x + 5, root.y + 8);
    await expect(live(page)).toHaveText('Root of x^2-3: (1.7321, 0)');
  });

  test('a double tap zooms in at the finger', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const at = await spot(page, 5, 3);
    for (let tap = 0; tap < 2; tap += 1) {
      await finger(page, 'pointerdown', 11, at.x, at.y);
      await finger(page, 'pointerup', 11, at.x, at.y);
      await page.waitForTimeout(60);
    }
    await settled(page);
    const view = await viewOf(page);
    expect(view.xMax - view.xMin).toBeCloseTo(10, 6);
    expect((await under(page, at)).x).toBeCloseTo(5, 6);
  });

  test('a touch that is taken away by the system leaves the picture where it is', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await finger(page, 'pointerdown', 11, 100, 60);
    await slide(page, 11, { x: 100, y: 60 }, { x: 180, y: 60 }, 8, 8);
    await finger(page, 'pointercancel', 11, 180, 60);
    await settled(page);
    // Moved as far as the finger went, and not thrown on.
    expect(((await viewOf(page)).xMin + 10) * -36).toBeLessThanOrEqual(80);
  });
});

test.describe('on a phone', () => {
  test.use({ viewport: { width: 412, height: 700 }, deviceScaleFactor: 2.625 });

  test('is sharp at the ratio of a phone, and a touch that begins at the edge of the screen is the system\'s', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=start&look=phone&chosen=1');
    const box = (await canvas(page).boundingBox())!;
    const pixels = await canvas(page).evaluate(element => [(element as HTMLCanvasElement).width, (element as HTMLCanvasElement).height]);
    expect(Math.abs(pixels[0]! - box.width * 2.625)).toBeLessThanOrEqual(1);
    expect(Math.abs(pixels[1]! - box.height * 2.625)).toBeLessThanOrEqual(1);
    await shot('phone', page.locator('.GraphSurface'));
    const before = await viewOf(page);
    // 16 pixels from the left edge of the window: inside the graph, and left alone.
    await finger(page, 'pointerdown', 11, 16 - box.x, 200);
    await slide(page, 11, { x: 16 - box.x, y: 200 }, { x: 140, y: 200 });
    await finger(page, 'pointerup', 11, 140, 200);
    await settled(page);
    expect(await viewOf(page)).toEqual(before);
    await expect(home(page)).toHaveCount(0);
    // The same swipe from a little further in moves it.
    await finger(page, 'pointerdown', 11, 40, 200);
    await slide(page, 11, { x: 40, y: 200 }, { x: 140, y: 200 });
    await page.waitForTimeout(80);
    await finger(page, 'pointerup', 11, 140, 200);
    await settled(page);
    expect((await viewOf(page)).xMin).toBeLessThan(before.xMin - 3);
    await expect(home(page)).toBeVisible();
    // Home is large enough for a finger.
    const target = (await home(page).boundingBox())!;
    expect(Math.min(target.width, target.height)).toBeGreaterThan(35.5);
    await shot('phone-moved', page.locator('.GraphSurface'));
  });
});

test.describe('the keyboard and a screen reader', () => {
  test('arrows move, + and - zoom, 0 goes home, and the view is said', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await canvas(page).focus();
    await page.keyboard.press('ArrowRight');
    await settled(page);
    expectView(await viewOf(page), { ...HOME, xMin: -8, xMax: 12 }, 6);
    await expect(canvas(page)).toHaveAttribute('aria-label', 'Graph of x^2-3, sin(x). x from −8 to 12, y from −5.83 to 5.83.');
    await expect(live(page)).toHaveText('x from −8 to 12, y from −5.83 to 5.83.');
    await page.keyboard.press('ArrowUp');
    await settled(page);
    expect((await viewOf(page)).yMax).toBeCloseTo(HOME.yMax * 1.2, 6);
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowDown');
    await settled(page);
    expectView(await viewOf(page), HOME, 6);
    await expect(home(page)).toHaveCount(0);
    await page.keyboard.press('+');
    await settled(page);
    expectView(await viewOf(page), { xMin: -10 / 1.5, xMax: 10 / 1.5, yMin: HOME.yMin / 1.5, yMax: HOME.yMax / 1.5 }, 6);
    await expect(home(page)).toBeVisible();
    await page.keyboard.press('-');
    await page.keyboard.press('-');
    await settled(page);
    expectView(await viewOf(page), { xMin: -15, xMax: 15, yMin: HOME.yMin * 1.5, yMax: HOME.yMax * 1.5 }, 6);
    await page.keyboard.press('0');
    await settled(page);
    expectView(await viewOf(page), HOME, 9);
    await expect(state(page)).toContainText('View: none');
    // The keys still go to the graph after Home was pressed with the pointer.
    await page.keyboard.press('ArrowRight');
    await settled(page);
    await home(page).click();
    await settled(page);
    await page.keyboard.press('ArrowLeft');
    await settled(page);
    expectView(await viewOf(page), { ...HOME, xMin: -12, xMax: 8 }, 6);
  });

  test('n and Tab go through the points of the chosen curve, and Tab goes on after the last', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&chosen=1');
    const before = await picture(page);
    await canvas(page).focus();
    await page.keyboard.press('n');
    await expect(live(page)).toHaveText('Root of x^2-3: (−1.7321, 0)');
    await page.keyboard.press('n');
    await expect(live(page)).toHaveText(/^Intersection of x\^2-3 and sin\(x\): \(−1\.4\d+, −0\.9\d+\)$/);
    await page.keyboard.press('n');
    await expect(live(page)).toHaveText('Minimum of x^2-3: (0, −3)');
    await shot('keyed-point', page.locator('.GraphSurface'));
    await page.keyboard.press('p');
    await expect(live(page)).toHaveText(/^Intersection/);
    await page.keyboard.press('Escape');
    await expect.poll(() => picture(page)).toBe(before);
    for (const wanted of [/^Root of x\^2-3: \(−1\.73/, /^Intersection/, /^Minimum/, /^Root of x\^2-3: \(1\.73/, /^Intersection of x\^2-3 and sin\(x\): \(1\.9/]) {
      await page.keyboard.press('Tab');
      await expect(live(page)).toHaveText(wanted);
      await expect(canvas(page)).toBeFocused();
    }
    await page.keyboard.press('Tab');
    await expect(canvas(page)).not.toBeFocused();
    await expect.poll(() => picture(page)).toBe(before);
  });

  test('Tab goes through points above and below the view too, each once, and then on', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&chosen=1');
    await page.locator('.SurfaceLab__input').nth(0).fill('10*sin(x)');
    await page.locator('.SurfaceLab__input').nth(1).fill('');
    await settled(page);
    const { xMin, xMax } = await viewOf(page);
    await canvas(page).focus();
    const said: string[] = [];
    for (let count = 0; count < 30; count += 1) {
      await page.keyboard.press('Tab');
      if (!await canvas(page).evaluate(element => element === document.activeElement)) break;
      // The words wait until the view rests.
      await settled(page);
      said.push((await live(page).textContent())!);
    }
    await expect(canvas(page)).not.toBeFocused();
    // Seven roots and the six tops and bottoms between them, from left to right; the view moved up and down only.
    expect(said.map(text => /^\w+/.exec(text)![0])).toEqual(Array.from({ length: 13 }, (_, at) => (at % 2 === 0 ? 'Root' : at % 4 === 1 ? 'Minimum' : 'Maximum')));
    await settled(page);
    expect(await viewOf(page)).toMatchObject({ xMin, xMax });
  });
});

test.describe('a new size', () => {
  test('keeps the middle and the scales, and the picture stays sharp', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    await canvas(page).focus();
    await page.keyboard.press('ArrowRight');
    await settled(page);
    await page.locator('#lab-size').selectOption('412x300');
    await expect.poll(() => canvas(page).evaluate(element => (element as HTMLCanvasElement).width)).toBe(412);
    await settled(page);
    expect(await canvas(page).evaluate(element => (element as HTMLCanvasElement).height)).toBe(300);
    // The middle (2, 0) and 36 pixels a unit stay.
    const half = 412 / 36 / 2, tall = 300 / 36 / 2;
    expectView(await viewOf(page), { xMin: 2 - half, xMax: 2 + half, yMin: -tall, yMax: tall }, 6);
    await expect(state(page)).toContainText('"xMin":-3.7222');
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
    await shot('smaller', page.locator('.GraphSurface'));
    // At home it stays at home: x from -10 to 10 at any size.
    await page.keyboard.press('0');
    await settled(page);
    await page.locator('#lab-size').selectOption('300x520');
    await expect.poll(() => canvas(page).evaluate(element => (element as HTMLCanvasElement).width)).toBe(300);
    await settled(page);
    expectView(await viewOf(page), { xMin: -10, xMax: 10, yMin: -10 * 520 / 300, yMax: 10 * 520 / 300 }, 6);
    await expect(state(page)).toContainText('View: none');
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
  });

  test('follows the window when its box does', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=start');
    const before = (await canvas(page).boundingBox())!;
    await page.setViewportSize({ width: 700, height: 600 });
    await expect.poll(async () => (await canvas(page).boundingBox())!.width).toBeLessThan(before.width);
    const box = (await canvas(page).boundingBox())!;
    await expect.poll(() => canvas(page).evaluate(element => (element as HTMLCanvasElement).width)).toBe(Math.round(box.width));
    await settled(page);
    const view = await viewOf(page);
    expect(view.xMin).toBe(-10);
    expect((view.xMax - view.xMin) / box.width).toBeCloseTo((view.yMax - view.yMin) / box.height, 6);
    expect(await inked(page, 2, 1, LIGHT[0]!)).toBeGreaterThan(4);
  });
});

test.describe('ten rows, three of them heavy', () => {
  test('are all drawn, and the picture keeps up with a drag', async ({ page, appUrl, shot }, testInfo) => {
    test.slow();
    await openLab(page, appUrl, 'preset=ten&size=720x420');
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1 row-2 row-3 row-4 row-5 row-6 row-7 row-8 row-9 row-10');
    await shot('ten', page.locator('.GraphSurface'));
    await page.evaluate(() => {
      const frames: number[] = [];
      (window as unknown as { frames: number[] }).frames = frames;
      let last = 0;
      const tick = (time: number): void => { if (last) frames.push(time - last); last = time; requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
    });
    // (-9.5, -5.5) is on none of the ten.
    const from = await place(page, -9.5, -5.5);
    await page.mouse.move(from.x, from.y);
    await page.mouse.down();
    for (let step = 1; step <= 60; step += 1) {
      await page.mouse.move(from.x + step * 4, from.y - Math.abs(Math.sin(step / 6)) * 30);
      await page.waitForTimeout(12);
    }
    await page.waitForTimeout(80);
    await page.mouse.up();
    const frames = (await page.evaluate(() => (window as unknown as { frames: number[] }).frames)).sort((a, b) => a - b);
    const middle = frames[Math.floor(frames.length / 2)]!, most = frames[Math.floor(frames.length * 0.95)]!;
    const numbers = `${frames.length} frames, median ${middle.toFixed(1)} ms, 95% under ${most.toFixed(1)} ms, longest ${frames[frames.length - 1]!.toFixed(1)} ms, ${frames.filter(frame => frame > 20).length} over 20 ms`;
    testInfo.annotations.push({ type: 'frames', description: numbers });
    // Kept beside the pictures of the run: `<out>/frames/<project>.txt`.
    mkdirSync(join(outDir(), 'frames'), { recursive: true });
    writeFileSync(join(outDir(), 'frames', `${testInfo.project.name}.txt`), `${numbers}\n`);
    // The machine that runs the tests is shared and slow; a frame every other tick of the screen is the least it must keep.
    expect(middle).toBeLessThan(34);
    await settled(page);
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1 row-2 row-3 row-4 row-5 row-6 row-7 row-8 row-9 row-10');
    expect((HOME.xMin - (await viewOf(page)).xMin) * 36).toBeCloseTo(240 - 4, 0);
  });
});

test.describe('what the caller asks', () => {
  test('Home goes to the view that was given', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=start&size=720x420&home=-4,4,-2,3');
    const given: View = { xMin: -4, xMax: 4, yMin: -2, yMax: 3 };
    expect(await viewOf(page)).toEqual(given);
    await expect(home(page)).toHaveCount(0);
    await canvas(page).focus();
    await page.keyboard.press('-');
    await settled(page);
    await expect(home(page)).toBeVisible();
    await home(page).click();
    await settled(page);
    expectView(await viewOf(page), given, 9);
    await expect(home(page)).toHaveCount(0);
    await page.keyboard.press('ArrowUp');
    await settled(page);
    await page.locator('#lab-home').click();
    await settled(page);
    expectView(await viewOf(page), given, 9);
  });

  test('the view is fitted to the points of a table', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=table&size=720x420');
    await page.locator('#lab-fit').click();
    await settled(page);
    const view = await viewOf(page);
    expect(view.xMin).toBeLessThan(-6);
    expect(view.xMin).toBeGreaterThan(-9);
    expect(view.xMax).toBeGreaterThan(7);
    expect(view.xMax).toBeLessThan(10);
    expect(view.yMin).toBeLessThan(-4.1);
    expect(view.yMax).toBeGreaterThan(7.6);
    await expect(home(page)).toBeVisible();
    expect(await inked(page, 7, 7.6, LIGHT[1]!, 2)).toBeGreaterThan(8);
    await shot('fitted', page.locator('.GraphSurface'));
  });

  test('with nothing of the rows in the home view, Home is there and goes to them; fit shows the curves\' points (#720)', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, rowsOf(['1200*1.05^x', '3000'], '&chosen=1'));
    expectView(await viewOf(page), HOME, 9);
    await expect(home(page)).toBeVisible();
    await shot('out-of-sight', page.locator('.GraphSurface'));
    await home(page).click();
    await settled(page);
    const holds = (view: View, x: number, y: number): boolean => x > view.xMin && x < view.xMax && y > view.yMin && y < view.yMax;
    const view = await viewOf(page);
    expect(holds(view, 18.78, 3000)).toBe(true);
    expect(holds(view, 0, 1200)).toBe(true);
    await expect(home(page)).toHaveCount(0);
    expect(await inked(page, 18.7802, 3000, LIGHT[0]!, 3)).toBeGreaterThan(20);
    await shot('home-to-curves', page.locator('.GraphSurface'));

    // Fit, from a view that has the curve and none of its points.
    await openLab(page, appUrl, rowsOf(['x^2-40'], '&chosen=1'));
    await page.locator('#lab-fit').click();
    await settled(page);
    const fitted = await viewOf(page);
    for (const [x, y] of [[Math.sqrt(40), 0], [-Math.sqrt(40), 0], [0, -40]] as const) expect(holds(fitted, x, y)).toBe(true);
    await shot('fitted-curve', page.locator('.GraphSurface'));
  });

  test('a row that is hidden leaves the picture and what is said of it', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await page.getByRole('button', { name: 'Show row 2' }).click();
    await settled(page);
    await expect(canvas(page)).toHaveAttribute('data-drawn', 'row-1');
    expect(await inked(page, Math.PI / 2, 1, LIGHT[1]!, 7)).toBe(0);
    await expect(canvas(page)).toHaveAttribute('aria-label', 'Graph of x^2-3. x from −10 to 10, y from −5.83 to 5.83.');
    await page.getByRole('button', { name: 'Show row 2' }).click();
    await settled(page);
    expect(await inked(page, Math.PI / 2, 1, LIGHT[1]!, 7)).toBeGreaterThan(4);
  });

  test('a curve follows the number it is made of', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=slider&size=720x420');
    // a x + b with a = 1 and b = -2 goes through (2, 0); with a = 2, through (2, 2).
    expect(await inked(page, 2, 0, LIGHT[2]!, 7)).toBeGreaterThan(2);
    await page.getByLabel('a', { exact: true }).fill('2');
    await settled(page);
    expect(await inked(page, 2, 2, LIGHT[2]!, 7)).toBeGreaterThan(2);
    expect(await inked(page, 2.6, 0.6, LIGHT[2]!, 5)).toBe(0);
  });

  test('nothing to draw: an empty graph with its grid, which still moves', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, 'preset=empty&size=720x420&always');
    await expect(canvas(page)).toHaveAttribute('aria-label', 'Empty graph. x from −10 to 10, y from −5.83 to 5.83.');
    await canvas(page).focus();
    await page.keyboard.press('n');
    await expect(live(page)).toHaveText('No points here.');
    await page.keyboard.press('ArrowLeft');
    await settled(page);
    expectView(await viewOf(page), { ...HOME, xMin: -12, xMax: 8 }, 6);
    await shot('empty', page.locator('.GraphSurface'));
  });
});

test.describe('the second look (#720)', () => {
  const lab = (rows: readonly string[], more: string): string => `rows=${encodeURIComponent(rows.join(';'))}${more}`;
  /** A click on the point (x, y) of the graph, and what is then said. */
  async function says(page: Page, x: number, y: number, text: string): Promise<void> {
    const at = await place(page, x, y);
    await page.mouse.click(at.x, at.y);
    await expect(live(page)).toHaveText(text);
  }
  /** The numbers an axis got, as the canvas says them. */
  async function numbersOf(page: Page, axis: 'x' | 'y'): Promise<string[]> {
    const said = (await canvas(page).getAttribute('data-numbers')) ?? '';
    return (said.split(' | ').find(part => part.startsWith(`${axis}: `)) ?? '').slice(3).split(' ').filter(Boolean);
  }

  test('N3: a second derivative has its zeros, alone and with the first derivative beside it', async ({ page, appUrl, shot }) => {
    // f = x^4 - 4x^2 + x: f'' = 12x^2 - 8 is zero at plus and minus 0.81650; f' = 4x^3 - 8x + 1 at -1.4730, 0.12600 and 1.3470.
    await openLab(page, appUrl, lab(['f(x)=x^4-4x^2+x', "y=f''(x)"], '&chosen=2&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 0.8165, 0, "Root of y=f''(x): (0.81650, 0)");
    await says(page, -0.8165, 0, "Root of y=f''(x): (−0.81650, 0)");
    await shot('n3-second-alone', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['f(x)=x^4-4x^2+x', "y=f''(x)", "y=f'(x)"], '&chosen=3&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 1.347, 0, "Root of y=f'(x): (1.3470, 0)");
    await says(page, -1.473, 0, "Root of y=f'(x): (−1.4730, 0)");
    await says(page, 0.126, 0, "Root of y=f'(x): (0.12600, 0)");
    await shot('n3-second-and-first', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['f(x)=x^4-4x^2+x', "y=f''(x)", "y=f'(x)"], '&chosen=2&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 0.8165, 0, "Root of y=f''(x): (0.81650, 0)");
  });

  test('N3: f, d/dx f, f\' and f\'\' of x^3 - 3x together: the critical points and the inflection point', async ({ page, appUrl, shot }) => {
    const rows = ['f(x)=x^3-3x', 'derivative(f(x), x)', "y=f'(x)", "y=f''(x)"];
    await openLab(page, appUrl, lab(rows, '&chosen=4&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 0, 0, "Intersection of f(x) and y=f''(x): (0, 0)");
    await shot('n3-cubic-second', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(rows, '&chosen=3&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 1, 0, "Root of y=f'(x): (1, 0)");
    await says(page, -1, 0, "Root of y=f'(x): (−1, 0)");
    await says(page, 0, -3, "Minimum of y=f'(x): (0, −3)");
    await shot('n3-cubic-first', page.locator('.GraphSurface'));
  });

  for (const [name, rows, view, checks] of [
    ['x e^(-x)', ['f(x)=x e^(-x)', "y=f'(x)", "y=f''(x)"], '-2,8,-1.5,1.5', [[2, 1, 0, "Root of y=f'(x): (1, 0)"], [3, 2, 0, "Root of y=f''(x): (2, 0)"]]],
    ['sin(x)/x', ['f(x)=sin(x)/x', "y=f'(x)", "y=f''(x)"], '-10,10,-1.2,1.2', [[2, 4.4934, 0, "Root of y=f'(x): (4.4934, 0)"], [3, 2.0816, 0, "Root of y=f''(x): (2.0816, 0)"], [3, -5.9404, 0, "Root of y=f''(x): (−5.9404, 0)"]]],
    ['ln(x^2+1)', ['f(x)=ln(x^2+1)', "y=f'(x)", "y=f''(x)"], '-5,5,-2.9,2.9', [[2, 0, 0, "Root of y=f'(x): (0, 0)"], [3, 1, 0, "Root of y=f''(x): (1, 0)"], [3, -1, 0, "Root of y=f''(x): (−1, 0)"]]]
  ] as const) {
    test(`N3: f, f' and f'' of ${name} on one sheet`, async ({ page, appUrl, shot }) => {
      for (const [chosen, x, y, said] of checks) {
        await openLab(page, appUrl, lab(rows, `&chosen=${chosen}&size=720x420&view=${view}`));
        await expect(canvas(page)).toHaveAttribute('data-notes', '');
        await says(page, x, y, said);
      }
      await shot(`n3-three-${name.replace(/[^a-z0-9]+/g, '-')}`, page.locator('.GraphSurface'));
    });
  }

  for (const size of ['200x182', '200x180', '343x350', '412x300']) {
    test(`T2: a graph of ${size} has two numbers or more on each axis`, async ({ page, appUrl, shot }) => {
      await openLab(page, appUrl, lab(['x^2-3', '2x+5'], `&chosen=2&size=${size}${size.startsWith('3') ? '&look=phone' : ''}`));
      expect((await numbersOf(page, 'x')).length, (await canvas(page).getAttribute('data-numbers'))!).toBeGreaterThanOrEqual(2);
      expect((await numbersOf(page, 'y')).length, (await canvas(page).getAttribute('data-numbers'))!).toBeGreaterThanOrEqual(2);
      if (size === '200x182') {
        expect(await numbersOf(page, 'x')).toEqual(['−5', '5']);
        expect(await numbersOf(page, 'y')).toEqual(['−5', '5']);
      }
      await shot(`t2-numbers-${size}`, page.locator('.GraphSurface'));
      // After the fit too, with a steep curve through most of them.
      await openLab(page, appUrl, lab(['x^2-5x-14', '-2x+4'], `&chosen=2&size=${size}`));
      await page.locator('#lab-fit').click();
      await settled(page);
      expect((await numbersOf(page, 'x')).length, (await canvas(page).getAttribute('data-numbers'))!).toBeGreaterThanOrEqual(2);
      expect((await numbersOf(page, 'y')).length, (await canvas(page).getAttribute('data-numbers'))!).toBeGreaterThanOrEqual(2);
      await shot(`t2-numbers-fit-${size}`, page.locator('.GraphSurface'));
    });
  }

  test('T2: numbers that a curve runs along stand on the other side of their axis', async ({ page, appUrl, shot }) => {
    // The second derivative of ln(x^2 + 1) runs along the underside of the x axis from 2 on, and its upper side before -2.
    await openLab(page, appUrl, lab(['f(x)=ln(x^2+1)', "y=f'(x)", "y=f''(x)"], '&chosen=3&size=720x420&view=-5,5,-2.9,2.9'));
    expect(await numbersOf(page, 'x')).toEqual(['−4', '−2', '2', '4']);
    expect(await numbersOf(page, 'y')).toEqual(['−2', '2']);
    await shot('t2-other-side', page.locator('.GraphSurface'));
  });

  test('T4: the pole reads (0, 0), and a long label stays inside a small graph', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['r=3sin(theta)'], '&chosen=1&size=720x420'));
    await says(page, 0.02, 0, 'Pole of r=3sin(theta): θ = 0, 3.1416 (0, 0)');
    await shot('t4-pole', page.locator('.GraphSurface'));
    // A path far from the origin, in a graph 200 pixels wide: its label is wider than the graph on one line.
    await openLab(page, appUrl, lab(['(-1234567.891-t, -2345678.912-t)'], '&chosen=1&size=200x180&view=-1234575,-1234565,-2345686,-2345677'));
    const at = await place(page, -1234570.391, -2345681.412);
    await page.mouse.click(at.x, at.y);
    await expect(live(page)).toContainText('t = ');
    const text = (await live(page).textContent())!;
    // Three decimals and no more on a number of seven digits.
    expect(text).toMatch(/\(−12345\d\d\.\d{3}, −23456\d\d\.\d{3}\)$/);
    // The label is on the picture a frame after it is said.
    await expect(canvas(page)).toHaveAttribute('data-labels', /\d/);
    const [left, top, width, height] = (await canvas(page).getAttribute('data-labels'))!.split(' ').map(Number);
    expect(left).toBeGreaterThanOrEqual(0);
    expect(top).toBeGreaterThanOrEqual(0);
    expect(left! + width!).toBeLessThanOrEqual(200);
    expect(top! + height!).toBeLessThanOrEqual(180);
    // On two lines.
    expect(height).toBeGreaterThanOrEqual(40);
    await shot('t4-label-lines', page.locator('.GraphSurface'));
  });

  test('T4: the end of an accumulation curve is a dot with the value the function has there', async ({ page, appUrl, shot }) => {
    // The integrand sqrt(1 + t^3) ends at -1, and h(-1) = -0.84131.
    await openLab(page, appUrl, lab(['h(x)=integral(sqrt(1+t^3),0,x)', "y=h'(x)"], '&chosen=1&size=343x350'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, -1, -0.8413, 'Endpoint of h(x): (−1, −0.84131)');
    // A dot, not a ring: the curve's colour in its middle.
    expect(await inked(page, -1, -0.8413, LIGHT[0]!, 2)).toBeGreaterThan(8);
    await shot('t4-end', page.locator('.GraphSurface'));
  });

  test('K10 and K12: the same path twice has one dot where it crosses itself; a circle has x-intercepts', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['(t^2, t^3-t)', '(t^2, t^3-t) : -2<=t<=2'], '&chosen=2&size=343x350&view=-3,3,-3,3'));
    await expect(canvas(page)).toHaveAttribute('data-dots', '1');
    await shot('k10-same-path', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['x^2+y^2=25'], '&chosen=1&size=720x420'));
    await says(page, 5, 0, 'X-intercept of x^2+y^2=25: (5, 0)');
    await says(page, 0, 5, 'Y-intercept of x^2+y^2=25: (0, 5)');
  });
});

test.describe('the third look (#720)', () => {
  const lab = (rows: readonly string[], more: string): string => `rows=${encodeURIComponent(rows.join(';'))}${more}`;
  /** A click on the point (x, y) of the graph, and what is then said. */
  async function says(page: Page, x: number, y: number, text: string | RegExp): Promise<void> {
    const at = await place(page, x, y);
    await page.mouse.click(at.x, at.y);
    await expect(live(page)).toHaveText(text);
  }

  for (const size of ['343x350', '720x420', '935x610']) {
    test(`A: x^3 - 3x + 1 has its three zeros, at ${size}`, async ({ page, appUrl, shot }) => {
      for (const [x, said] of [[-1.8794, '(−1.8794, 0)'], [0.3473, '(0.34730, 0)'], [1.5321, '(1.5321, 0)']] as const) {
        // Anew for each: a label may lie over the next dot.
        await openLab(page, appUrl, lab(['f(x)=x^3-3x+1'], `&chosen=1&size=${size}`));
        await expect(canvas(page)).toHaveAttribute('data-notes', '');
        // Three zeros, a maximum, a minimum and the crossing of the y axis.
        await expect(canvas(page)).toHaveAttribute('data-dots', '6');
        await says(page, x, 0, `Root of f(x): ${said}`);
      }
      await shot(`a-cubic-${size}`, page.locator('.GraphSurface'));
    });
  }

  test('B: the derivative of tan(x) is 1 at 0, and derivatives beside a pole have their zeros', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['f(x)=tan(x)', "y=f'(x)"], '&chosen=2&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 0, 1, "Minimum of y=f'(x): (0, 1)");
    await says(page, Math.PI, 1, "Minimum of y=f'(x): (3.1416, 1)");
    await shot('b-tan', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['f(x)=(x^2+1)/(x-2)', "y=f'(x)"], '&chosen=2&size=720x420'));
    await expect(canvas(page)).toHaveAttribute('data-notes', '');
    await says(page, 2 - Math.sqrt(5), 0, "Root of y=f'(x): (−0.23607, 0)");
    await says(page, 2 + Math.sqrt(5), 0, "Root of y=f'(x): (4.2361, 0)");
    await shot('b-rational', page.locator('.GraphSurface'));
  });

  test('F: a derivative and an integral across a circle, both numbers with four places', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['f(x)=x^3-3x', "y=f'(x)", 'x^2+y^2=4'], '&chosen=2&size=720x420'));
    await says(page, 1.2347, 1.5734, "Intersection of y=f'(x) and x^2+y^2=4: (1.2347, 1.5734)");
    await says(page, -0.6037, -1.9067, "Intersection of y=f'(x) and x^2+y^2=4: (−0.60368, −1.9067)");
    await shot('f-derivative-circle', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['y=integral(cos(t),0,x)', 'x^2+y^2=4'], '&chosen=1&size=720x420'));
    // sin(x) on the circle: x^2 + sin(x)^2 = 4.
    await says(page, 1.7414, 0.9855, /: \(1\.7\d{3}, 0\.98\d{3}\)$/);
  });

  test('G: r = 2 is a circle beside a polar row, and crosses it', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['r=2', 'r=3+2cos(theta)'], '&chosen=1&size=720x420'));
    expect(await inked(page, 2, 0, LIGHT[0]!)).toBeGreaterThan(4);
    expect(await inked(page, 0, -2, LIGHT[0]!)).toBeGreaterThan(4);
    await says(page, -1, Math.sqrt(3), 'Intersection of r=2 and r=3+2cos(theta): θ = 2.0944 (−1, 1.7321)');
    await says(page, -1, -Math.sqrt(3), 'Intersection of r=2 and r=3+2cos(theta): θ = 4.1888 (−1, −1.7321)');
    await shot('g-circle', page.locator('.GraphSurface'));
    // The other rows read it as the number it is, and with nothing polar it is not drawn.
    await openLab(page, appUrl, lab(['r=2', 'y=r x'], '&chosen=2&size=720x420'));
    expect(await inked(page, 2, 0, LIGHT[0]!)).toBe(0);
    expect(await inked(page, 1, 2, LIGHT[1]!)).toBeGreaterThan(4);
  });

  test('H: a tap on the pole lands on it and says its angle, in degrees too', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl, lab(['r=2+2cos(theta)'], '&chosen=1&size=720x420'));
    await says(page, 0, 0, 'Pole of r=2+2cos(theta): θ = 3.1416 (0, 0)');
    await shot('h-cardioid', page.locator('.GraphSurface'));
    await openLab(page, appUrl, lab(['r=1+2cos(theta)'], '&chosen=1&size=720x420&angle=degrees'));
    await says(page, 0, 0, 'Pole of r=1+2cos(theta): θ = 120°, 240° (0, 0)');
    await shot('h-limacon-degrees', page.locator('.GraphSurface'));
  });

  test('a curve that is still made says so at once, and the keyboard does not say that it has no points', async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    await page.goto(new URL(`gallery-surface.html?${lab(['g(x)=integral(cos(t^2),0,x)', "y=g'(x)"], '&chosen=2&size=720x420')}`, appUrl).href);
    await expect(canvas(page)).toHaveAttribute('data-notes', 'Finding points…');
    await canvas(page).focus();
    await page.keyboard.press('n');
    await expect(live(page)).not.toHaveText('No points here.');
    await shot('finding-points', page.locator('.GraphSurface'));
    await settled(page, 60_000);
    await expect(canvas(page)).not.toHaveAttribute('data-notes', /Finding/);
  });

  test('what was drawn of a curve that takes too long stays', async ({ page, appUrl, shot }) => {
    test.setTimeout(90_000);
    const rows = ['x^2', 'sum(sum(sin(n k x), n, 1, 400), k, 1, 400)'];
    await page.goto(new URL(`gallery-surface.html?${lab(rows, '&chosen=1&size=343x350')}`, appUrl).href);
    await expect(canvas(page)).toHaveAttribute('data-notes', /Too long to draw/, { timeout: 60_000 });
    await shot('cut', page.locator('.GraphSurface'));
  });
});
