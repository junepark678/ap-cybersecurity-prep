import type { Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';

/**
 * Accumulation functions and derivatives on the calculator's graph (M3 and M8 of #720), on the surface lab
 * (dist/gallery-surface.html, development builds): drawn whole, from side to side, and through their zeros.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1000, height: 800 } });

const canvas = (page: Page) => page.locator('canvas.GraphSurface__canvas');

/** Opens the lab with these rows, the last one drawn alone in the colour of its place, and waits for the finished picture. */
async function open(page: Page, appUrl: string, rows: readonly string[]) {
  await page.goto(new URL(`gallery-surface.html?size=720x420&rows=${rows.map(encodeURIComponent).join(';')}`, appUrl).href);
  await expect(canvas(page)).toHaveAttribute('data-render', 'done', { timeout: 30_000 });
}

/** The columns of the canvas, by x of the graph, where the curve `f` is inside the view and nothing of `colour` is near it. */
async function bare(page: Page, f: (x: number) => number, colour: readonly [number, number, number], from = -9.9): Promise<number[]> {
  const view = JSON.parse((await canvas(page).getAttribute('data-view'))!) as { xMin: number; xMax: number; yMin: number; yMax: number };
  const { width, height, data } = await canvas(page).evaluate(element => {
    const target = element as HTMLCanvasElement;
    const image = target.getContext('2d')!.getImageData(0, 0, target.width, target.height);
    return { width: image.width, height: image.height, data: [...image.data] };
  });
  const missing: number[] = [];
  for (let column = 2; column < width - 2; column += 1) {
    const x = view.xMin + (column + 0.5) / width * (view.xMax - view.xMin);
    const row = (view.yMax - f(x)) / (view.yMax - view.yMin) * height;
    // Where the curve is steep a column is not enough to look for it.
    const steep = Math.abs(f(x + 0.05) - f(x - 0.05)) > 0.6;
    if (x < from || steep || !(row > 8 && row < height - 8)) continue;
    let found = false;
    for (let y = Math.round(row) - 4; y <= Math.round(row) + 4 && !found; y += 1) {
      for (let across = column - 1; across <= column + 1 && !found; across += 1) {
        const at = 4 * (y * width + across);
        found = [0, 1, 2].every(channel => Math.abs(data[at + channel]! - colour[channel]!) < 90);
      }
    }
    if (!found) missing.push(+x.toFixed(2));
  }
  return missing;
}

const FIRST = [0, 93, 190] as const, SECOND = [243, 75, 137] as const;

test('draws accumulation functions from side to side', async ({ page, appUrl }) => {
  await open(page, appUrl, ['integral(t^2 - 3t, 0, x)']);
  expect(await bare(page, x => x ** 3 / 3 - 1.5 * x ** 2, FIRST)).toEqual([]);
  await open(page, appUrl, ['integral(sin(t), 0, x)']);
  expect(await bare(page, x => 1 - Math.cos(x), FIRST)).toEqual([]);
});

test('draws derivatives through their zeros', async ({ page, appUrl }) => {
  await open(page, appUrl, ['derivative(x^3 - 3x, x)']);
  expect(await bare(page, x => 3 * x ** 2 - 3, FIRST)).toEqual([]);
  await open(page, appUrl, ['f(x) = sin(x)', "f'(x)"]);
  expect(await bare(page, Math.cos, SECOND)).toEqual([]);
});

test('ends an integral where it is undefined', async ({ page, appUrl }) => {
  await open(page, appUrl, ['g(x) = integral(sqrt(1 + t^3), 0, x)', "g'(x)"]);
  expect(await bare(page, x => Math.sqrt(1 + x ** 3), SECOND, -0.9)).toEqual([]);
});
