import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';

/**
 * The calculator's graph panel (#348) on the graph lab (dist/gallery-graph.html, development builds only), over HTTP in
 * both browsers. Every test starts from a fresh browser context, so the lab always opens on the same rows and the
 * default viewport: the data is repeatable. Set `APCY_GRAPH_SHOTS` to a directory to also keep a screenshot of each state.
 */
test.use({ deviceScaleFactor: 1, viewport: { width: 1000, height: 900 }, timezoneId: 'UTC', locale: 'en-US' });

const SHOTS = process.env.APCY_GRAPH_SHOTS;
async function snap(page: Page, name: string): Promise<void> {
  if (!SHOTS) return;
  mkdirSync(SHOTS, { recursive: true });
  await page.locator('.Graph').screenshot({ path: join(SHOTS, `${test.info().project.name}-${name}.png`), animations: 'disabled' });
}

async function openLab(page: Page, appUrl: string, query = 'preset=mixed'): Promise<void> {
  await page.goto(new URL(`gallery-graph.html?${query}`, appUrl).href);
  await settled(page);
}
/** The graph has finished drawing: no sampling job is pending. */
const settled = (page: Page) => expect(canvas(page)).toHaveAttribute('data-render', 'done');
/** The table has its rows for the current start and step (aria-busy is false once they have arrived). */
const tableSettled = (page: Page) => expect(page.locator('.Graph__table')).toHaveAttribute('aria-busy', 'false');
const canvas = (page: Page) => page.locator('canvas.Graph__canvas');
const legend = (page: Page) => page.getByRole('list', { name: 'Functions' }).getByRole('listitem');
const summary = (page: Page) => page.locator('.Graph__view');
const readout = (page: Page) => page.locator('.Graph__readout');
const stored = async (page: Page) => JSON.parse(await page.locator('#graph-lab-stored').innerText());
const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
const field = (page: Page, name: string) => page.getByLabel(name, { exact: true });

// The layout the graph draws with (draw.ts MARGINS): written out again here so the pixel checks are independent of the code.
const MARGIN = { left: 60, right: 18, top: 14, bottom: 34 };
type Colour = readonly [number, number, number];
const BLUE: Colour = [0, 86, 158];

/** Where the math point (x, y) lies in canvas CSS pixels, for a view of x from -10 to 10 and y from -10 to 10. */
async function pointOf(page: Page, x: number, y: number): Promise<{ x: number; y: number }> {
  const { width, height } = await canvas(page).evaluate(element => ({ width: element.clientWidth, height: element.clientHeight }));
  return { x: MARGIN.left + (x + 10) / 20 * (width - MARGIN.left - MARGIN.right), y: MARGIN.top + (10 - y) / 20 * (height - MARGIN.top - MARGIN.bottom) };
}

/** How many pixels in the box (canvas CSS pixels) are within `tolerance` per channel of `colour`. */
async function countColour(page: Page, box: { x0: number; y0: number; x1: number; y1: number }, colour: Colour, tolerance = 40): Promise<number> {
  return canvas(page).evaluate((element, [region, wanted, within]) => {
    const target = element as HTMLCanvasElement;
    const scale = target.width / target.clientWidth;
    const context = target.getContext('2d')!;
    const x0 = Math.max(0, Math.floor(region.x0 * scale)), y0 = Math.max(0, Math.floor(region.y0 * scale));
    const width = Math.max(1, Math.ceil((region.x1 - region.x0) * scale)), height = Math.max(1, Math.ceil((region.y1 - region.y0) * scale));
    const { data } = context.getImageData(x0, y0, width, height);
    let count = 0;
    for (let at = 0; at < data.length; at += 4) {
      if (Math.abs(data[at]! - wanted[0]) <= within && Math.abs(data[at + 1]! - wanted[1]) <= within && Math.abs(data[at + 2]! - wanted[2]) <= within) count += 1;
    }
    return count;
  }, [box, colour, tolerance] as const);
}

async function expectInView(locator: Locator, page: Page): Promise<void> {
  await locator.scrollIntoViewIfNeeded();
  const box = (await locator.boundingBox())!;
  const width = await page.evaluate(() => document.documentElement.clientWidth);
  expect(box.x, 'left edge').toBeGreaterThanOrEqual(-0.5);
  expect(box.x + box.width, 'right edge').toBeLessThanOrEqual(width + 0.5);
}

const PRESETS = {
  lines: {
    expressions: ['f(x)=2x+1', 'g(x)=-0.5x+3', 'h(x)=4'],
    facts: [/Drawn as one piece\. Roots at x = -0\.5\./, /Drawn as one piece\. Roots at x = 6\./, /Drawn as one piece\. No roots in view\./]
  },
  quadratics: {
    expressions: ['f(x)=x^2-3', 'g(x)=-(x-2)^2+4', 'h(x)=0.5x^2+x-4'],
    facts: [/Roots at x = -1\.73205, 1\.73205\./, /Roots at x = 0, 4\./, /Roots at x = -4, 2\./]
  },
  curvature: {
    expressions: ['f(x)=sin(40x)', 'g(x)=x^3-6x', 'h(x)=1/(1+25x^2)'],
    facts: [/Drawn as one piece\. Roots at x = .*and more that are not listed\./, /Roots at x = -2\.44949, 0, 2\.44949\./, /Drawn as one piece\. No roots in view\./]
  },
  roots: {
    expressions: ['f(x)=x^3-4x', 'g(x)=sin(x)', 'h(x)=x^2-2'],
    facts: [/Roots at x = -2, 0, 2\./, /Roots at x = -9\.42478, -6\.28319, -3\.14159, 0, 3\.14159, 6\.28319, 9\.42478\./, /Roots at x = -1\.41421, 1\.41421\./]
  },
  domain: {
    expressions: ['f(x)=sqrt(x)', 'g(x)=ln(x)', 'h(x)=sqrt(9-x^2)'],
    facts: [/Drawn as one piece\. The curve breaks near x = 0\./, /Drawn as one piece\. The curve breaks near x = 0\..*Roots at x = 1\./, /Drawn as one piece\. The curve breaks near x = -3, 3\./]
  },
  asymptotes: {
    expressions: ['f(x)=1/x', 'g(x)=tan(x)', 'h(x)=1/(x-2)^2'],
    facts: [
      /Drawn in 2 separate pieces\. The curve breaks near x = 0\. .*No roots in view\./,
      /Drawn in 7 separate pieces\. The curve breaks near x = -7\.854, -4\.712, -1\.571, 1\.571, 4\.712, 7\.854\..*Roots at x = -9\.42478, -6\.28319, -3\.14159, 0, 3\.14159, 6\.28319, 9\.42478\./,
      /Drawn in 2 separate pieces\. The curve breaks near x = 2\./
    ]
  },
  jumps: {
    expressions: ['f(x)=floor(x)', 'g(x)=abs(x)/x', 'h(x)=x-floor(x)'],
    facts: [/Drawn in 20 separate pieces\. The curve breaks near x = -9, -8, -7, -6, -5, -4, -3, -2, \.\.\./, /Drawn in 2 separate pieces\. The curve breaks near x = 0\./, /Drawn in 20 separate pieces\./]
  }
} as const;

test.describe('graph panel: curves', () => {
  for (const [name, preset] of Object.entries(PRESETS)) {
    test(`draws the ${name} rows with their roots and breaks as text`, async ({ page, appUrl }) => {
      await openLab(page, appUrl, `preset=${name}`);
      await expect(legend(page)).toHaveCount(3);
      for (const [index, expression] of preset.expressions.entries()) {
        await expect(legend(page).nth(index).locator('.Graph__expression')).toHaveText(expression);
        await expect(legend(page).nth(index).locator('.Graph__facts')).toHaveText(preset.facts[index]!);
      }
      await expect(canvas(page)).toHaveAccessibleName(/^Graph of .*\. x from -10 to 10, y from -10 to 10\.$/);
      // The picture is not blank: the first function's own colour is on the canvas.
      expect(await countColour(page, { x0: 0, y0: 0, x1: 2000, y1: 2000 }, [0, 86, 158], 30)).toBeGreaterThan(40);
      await snap(page, name);
    });
  }

  test('gives the same result every time for the same rows (sampling is deterministic)', async ({ page, appUrl }) => {
    const reads: string[] = [];
    for (let attempt = 0; attempt < 3; attempt += 1) {
      await openLab(page, appUrl, 'preset=asymptotes');
      reads.push((await legend(page).allInnerTexts()).join('|'));
    }
    expect(new Set(reads).size).toBe(1);
  });

  test('draws no line across a jump: floor(x) jumps from -3 to -2 at x = -2 and nothing joins the two steps', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=jumps');
    await canvas(page).scrollIntoViewIfNeeded();
    const at = await pointOf(page, -2, -2.5);
    // A bridge would be blue in the column of x = -2, half-way up the step from -3 to -2.
    expect(await countColour(page, { x0: at.x - 4, y0: at.y - 3, x1: at.x + 4, y1: at.y + 3 }, BLUE)).toBe(0);
    // The flat steps themselves are there: y = -3 on -3 <= x < -2 and y = -2 on -2 <= x < -1.
    const low = await pointOf(page, -2.5, -3), high = await pointOf(page, -1.5, -2);
    expect(await countColour(page, { x0: low.x - 3, y0: low.y - 3, x1: low.x + 3, y1: low.y + 3 }, BLUE)).toBeGreaterThan(0);
    expect(await countColour(page, { x0: high.x - 3, y0: high.y - 3, x1: high.x + 3, y1: high.y + 3 }, BLUE)).toBeGreaterThan(0);
  });

  test('keeps a bare expression as y1 beside named functions', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await expect(legend(page).nth(0).locator('.Graph__name')).toHaveText('y1');
    await expect(legend(page).nth(1).locator('.Graph__name')).toHaveText('f(x)');
    await expect(legend(page).nth(2).locator('.Graph__name')).toHaveText('g(x)');
  });

  test('says why a row is not drawn, and redraws as soon as it is corrected', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await page.getByLabel('Row 3', { exact: true }).fill('g(x)=sin(x');
    await expect(legend(page).nth(2).locator('.Graph__facts')).toContainText('Expected');
    await page.getByLabel('Row 3', { exact: true }).fill('g(x)=cos(x)');
    await expect(legend(page).nth(2).locator('.Graph__facts')).toContainText('Roots at x = -7.85398');
    await page.getByLabel('Row 3', { exact: true }).fill('k=2');
    await expect(legend(page).nth(2).locator('.Graph__facts')).toHaveText('k is a value, not a function of x, so it is not graphed.');
  });
});

test.describe('graph panel: view', () => {
  test('pans, zooms and resets from the buttons, with the view stated as text', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await expect(summary(page)).toContainText('Showing x from -10 to 10 and y from -10 to 10.');
    await button(page, 'Pan right').click();
    await expect(summary(page)).toContainText('Showing x from -8 to 12 and y from -10 to 10.');
    await button(page, 'Pan up').click();
    await expect(summary(page)).toContainText('Showing x from -8 to 12 and y from -8 to 12.');
    await button(page, 'Zoom in').click();
    // About the centre (2, 2), spans 20 / 1.5.
    await expect(summary(page)).toContainText('Showing x from -4.66667 to 8.66667 and y from -4.66667 to 8.66667.');
    await button(page, 'Zoom out').click();
    await expect(summary(page)).toContainText('Showing x from -8 to 12 and y from -8 to 12.');
    await button(page, 'Reset view').click();
    await expect(summary(page)).toContainText('Showing x from -10 to 10 and y from -10 to 10.');
    await settled(page);
    await expect(canvas(page)).toHaveAccessibleName(/x from -10 to 10, y from -10 to 10/);
  });

  test('is operated from the keyboard on the focused graph: arrows pan, + and - zoom, 0 resets, Ctrl+plus is left to the browser', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await canvas(page).focus();
    await page.keyboard.press('ArrowLeft');
    await expect(summary(page)).toContainText('x from -12 to 8');
    await page.keyboard.press('Shift+ArrowRight');
    await expect(summary(page)).toContainText('x from -2 to 18');
    await page.keyboard.press('ArrowDown');
    await expect(summary(page)).toContainText('y from -12 to 8');
    await page.keyboard.press('+');
    await expect(summary(page)).toContainText('x from 1.33333 to 14.6667');
    await page.keyboard.press('-');
    await expect(summary(page)).toContainText('x from -2 to 18');
    await page.keyboard.press('Control+=');
    await expect(summary(page)).toContainText('x from -2 to 18');
    await page.keyboard.press('0');
    await expect(summary(page)).toContainText('x from -10 to 10 and y from -10 to 10');
  });

  test('pans by dragging the graph, and a drag is not a click (it does not pick a trace point)', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await canvas(page).scrollIntoViewIfNeeded();
    const box = (await canvas(page).boundingBox())!;
    const plotWidth = box.width - MARGIN.left - MARGIN.right;
    const start = { x: box.x + MARGIN.left + plotWidth / 2, y: box.y + 200 };
    await page.mouse.move(start.x, start.y);
    await page.mouse.down();
    await page.mouse.move(start.x + plotWidth / 4, start.y, { steps: 6 });
    await page.mouse.up();
    // Dragging a quarter of the width to the right shows 5 more units on the left.
    await settled(page);
    const { viewport } = await stored(page);
    expect(viewport.xMin).toBeCloseTo(-15, 1);
    expect(viewport.xMax).toBeCloseTo(5, 1);
    expect(viewport.xMax - viewport.xMin).toBeCloseTo(20, 9);
    expect(viewport.yMin).toBe(-10);
    // Until a point is picked the trace sits at the centre of the view, which is now x = -5; a drag did not pick one.
    await expect(readout(page)).toHaveText('y1: x = -5, y = 22. The point is above the view.');
  });

  test('traces where the graph is clicked, without changing the view', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await canvas(page).scrollIntoViewIfNeeded();
    const at = await pointOf(page, 2, 0);
    const box = (await canvas(page).boundingBox())!;
    await page.mouse.click(box.x + at.x, box.y + at.y);
    await expect(readout(page)).toHaveText('y1: x = 2, y = 1.');
    await expect(summary(page)).toContainText('x from -10 to 10');
  });

  test('stops zooming at the limit and says so', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    for (let step = 0; step < 60; step += 1) await button(page, 'Zoom in').click();
    await expect(page.locator('.Graph__notice')).toHaveText('The view cannot be zoomed further.');
    const { xMin, xMax } = (await stored(page)).viewport;
    expect(xMax - xMin).toBeGreaterThan(0);
  });

  test('cancels stale renders: after a burst of bound changes the picture and the text are those of the last one', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=roots');
    for (let step = 0; step < 12; step += 1) await button(page, step % 2 ? 'Pan left' : 'Zoom in').click({ delay: 0 });
    await button(page, 'Reset view').click();
    await settled(page);
    await expect(summary(page)).toContainText('Showing x from -10 to 10 and y from -10 to 10.');
    await expect(legend(page).nth(0).locator('.Graph__facts')).toHaveText(PRESETS.roots.facts[0]);
    await expect(legend(page).nth(1).locator('.Graph__facts')).toHaveText(PRESETS.roots.facts[1]);
  });
});

test.describe('graph panel: manual bounds', () => {
  test('applies bounds typed as numbers or expressions, and keeps untouched fields exact', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await field(page, 'x min').fill('-2pi');
    await field(page, 'x max').fill('2pi');
    await field(page, 'y min').fill('-2');
    await field(page, 'y max').fill('2');
    await button(page, 'Apply bounds').click();
    await expect(summary(page)).toContainText('Showing x from -6.28319 to 6.28319 and y from -2 to 2.');
    expect((await stored(page)).viewport).toEqual({ xMin: -6.28318530718, xMax: 6.28318530718, yMin: -2, yMax: 2 });
    await settled(page);
    await expect(legend(page).nth(2).locator('.Graph__facts')).toContainText('Roots at x = -6.28319, -3.14159, 0, 3.14159, 6.28319.');
    await snap(page, 'manual-bounds');
    // Changing one field leaves the others at their exact stored value, not their six-digit text.
    await field(page, 'y max').fill('3');
    await field(page, 'y max').press('Enter');
    await expect(summary(page)).toContainText('y from -2 to 3.');
    expect((await stored(page)).viewport.xMax).toBe(6.28318530718);
  });

  test('refuses bounds that cannot be drawn, says which, and changes nothing', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const before = await stored(page);
    await field(page, 'x min').fill('5');
    await field(page, 'x max').fill('1');
    await button(page, 'Apply bounds').click();
    await expect(page.getByRole('alert').filter({ hasText: 'x min must be less than x max.' })).toBeVisible();
    await expect(field(page, 'x min')).toHaveAttribute('aria-invalid', 'true');
    await expect(field(page, 'y min')).not.toHaveAttribute('aria-invalid', 'true');
    await field(page, 'x min').fill('abc');
    await field(page, 'x max').fill('10');
    await button(page, 'Apply bounds').click();
    await expect(page.getByRole('alert').filter({ hasText: 'x min: enter a number' })).toBeVisible();
    await field(page, 'x min').fill('0');
    await field(page, 'x max').fill('1e12');
    await button(page, 'Apply bounds').click();
    await expect(page.getByRole('alert').filter({ hasText: 'x bounds must be between -1e9 and 1e9.' })).toBeVisible();
    await field(page, 'x max').fill('1e-12');
    await button(page, 'Apply bounds').click();
    await expect(page.getByRole('alert').filter({ hasText: 'too close together' })).toBeVisible();
    expect((await stored(page)).viewport).toEqual(before.viewport);
  });
});

const ORANGE: Colour = [176, 58, 0]; // the second function's colour (draw.ts CURVE_STYLES)

/** Types bounds and applies them; the status line then states them and the graph has been redrawn for them. */
async function setView(page: Page, bounds: { x0: string; x1: string; y0: string; y1: string }, stated: string): Promise<void> {
  await field(page, 'x min').fill(bounds.x0);
  await field(page, 'x max').fill(bounds.x1);
  await field(page, 'y min').fill(bounds.y0);
  await field(page, 'y max').fill(bounds.y1);
  await button(page, 'Apply bounds').click();
  await expect(summary(page)).toContainText(stated);
  await settled(page);
}
const rowField = (page: Page, row: number) => page.getByLabel(`Row ${row}`, { exact: true });

/** Where (x, y) lies in canvas CSS pixels for the given view. */
async function pointIn(page: Page, view: { x0: number; x1: number; y0: number; y1: number }, x: number, y: number): Promise<{ x: number; y: number }> {
  const { width, height } = await canvas(page).evaluate(element => ({ width: element.clientWidth, height: element.clientHeight }));
  return {
    x: MARGIN.left + (x - view.x0) / (view.x1 - view.x0) * (width - MARGIN.left - MARGIN.right),
    y: MARGIN.top + (view.y1 - y) / (view.y1 - view.y0) * (height - MARGIN.top - MARGIN.bottom)
  };
}

test.describe('graph panel: what a curve claims (review findings of #348)', () => {
  test('does not list the pole of 1/x as a root when the view is thousands wide', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await setView(page, { x0: '-5000', x1: '5000', y0: '-5000', y1: '5000' }, 'Showing x from -5000 to 5000 and y from -5000 to 5000.');
    const facts = legend(page).nth(1).locator('.Graph__facts');
    await expect(facts).toContainText('The curve breaks near x = 0.');
    await expect(facts).toContainText('No roots in view.');
    await expect(facts).not.toContainText('Roots at');
    await snap(page, 'pole-no-root');
  });

  test('keeps both branches of 1/x whole when the view is thousands of times wider than it is tall', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const view = { x0: -1000, x1: 1003, y0: -1, y1: 1 };
    await setView(page, { x0: '-1000', x1: '1003', y0: '-1', y1: '1' }, 'Showing x from -1000 to 1003 and y from -1 to 1.');
    await expect(legend(page).nth(1).locator('.Graph__facts')).toContainText('Drawn in 2 separate pieces.');
    // The right branch hugs y = 0 all the way out to x = 1003 and the left one all the way back; neither stops short.
    for (const x of [-990, -600, -200, 200, 600, 990]) {
      const at = await pointIn(page, view, x, 1 / x);
      expect(await countColour(page, { x0: at.x - 6, y0: at.y - 4, x1: at.x + 6, y1: at.y + 4 }, ORANGE), `1/x near x = ${x}`).toBeGreaterThan(0);
    }
    await snap(page, 'coarse-zoom-branches');
  });

  test('says a jump a few pixels high is a jump, and does not call 1/sin-like noise one piece', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await rowField(page, 1).fill('floor(x)/20');
    const facts = legend(page).nth(0).locator('.Graph__facts');
    await expect(facts).toContainText('Drawn in 20 separate pieces.');
    await expect(facts).not.toContainText('one piece');
    await rowField(page, 1).fill('sin(1/x)');
    await expect(facts).toContainText('The curve breaks near x = 0.');
    await expect(facts).not.toContainText('Drawn as one piece');
    await snap(page, 'jump-legend');
  });

  test('says the sampling is too coarse, and lists no roots, for tan(x) over a hundred million units', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await rowField(page, 1).fill('tan(x)');
    await setView(page, { x0: '-1e8', x1: '1e8', y0: '-10', y1: '10' }, 'Showing x from -100000000 to 100000000 and y from -10 to 10.');
    const facts = legend(page).nth(0).locator('.Graph__facts');
    await expect(facts).toContainText('Too coarse to read at this zoom');
    await expect(facts).not.toContainText('Roots at');
    await expect(facts).not.toContainText('breaks near');
  });

  test('keeps the digits that tell points apart when the view is a thousandth wide at x = 1000', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await setView(page, { x0: '1000', x1: '1000.001', y0: '-1', y1: '1' }, 'Showing x from 1000 to 1000.001 and y from -1 to 1.');
    await expect(canvas(page)).toHaveAccessibleName(/x from 1000 to 1000\.001, y from -1 to 1\./);
    // The trace starts at the middle of the view, and reads it out with the digits that view can tell apart.
    await expect(readout(page)).toContainText('x = 1000.0005,');
    // The table over the same view: start 1000, step 0.0001 is ten rows of different x, not twenty-one 1000s.
    await field(page, 'Start x').fill('1000');
    await field(page, 'Step').fill('0.0001');
    await button(page, 'Update table').click();
    await tableSettled(page);
    const heads = page.locator('.Graph__table tbody tr th');
    await expect(heads.nth(0)).toHaveText('1000');
    await expect(heads.nth(1)).toHaveText('1000.0001');
    await expect(heads.nth(5)).toHaveText('1000.0005');
    await expect(heads.nth(20)).toHaveText('1000.002');
    const texts = await heads.allInnerTexts();
    expect(new Set(texts).size).toBe(texts.length);
    await snap(page, 'deep-zoom');
  });

  test('fits the table to a view only 1e-9 wide with a step that gives every row its own x', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await setView(page, { x0: '0', x1: '1e-9', y0: '-1', y1: '1' }, 'Showing x from 0 to 1e-9 and y from -1 to 1.');
    await button(page, 'Fit table to view').click();
    await tableSettled(page);
    await expect(page.getByRole('alert')).toHaveCount(0);
    const texts = await page.locator('.Graph__table tbody tr th').allInnerTexts();
    expect(texts).toHaveLength(21);
    expect(new Set(texts).size).toBe(21);
  });
});

test.describe('graph panel: tracing', () => {
  test('moves along the curve by keyboard and reads every point out as text', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await expect(readout(page)).toHaveText('y1: x = 0, y = -3.');
    const slider = page.getByRole('slider', { name: 'Trace position' });
    await slider.focus();
    await page.keyboard.press('ArrowRight');
    await expect(readout(page)).toHaveText('y1: x = 0.2, y = -2.96.');
    await page.keyboard.press('ArrowRight');
    await expect(readout(page)).toHaveText('y1: x = 0.4, y = -2.84.');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    await expect(readout(page)).toHaveText('y1: x = -0.2, y = -2.96.');
    await page.keyboard.press('End');
    await expect(readout(page)).toHaveText('y1: x = 10, y = 97. The point is above the view.');
    // The same text is the slider's spoken value.
    await expect(slider).toHaveAttribute('aria-valuetext', 'y1: x = 10, y = 97. The point is above the view.');
    await snap(page, 'tracing');
  });

  test('traces another function, says where it is undefined and why, and where a point is off the screen', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await page.getByLabel('Function', { exact: true }).selectOption({ label: 'f(x)' });
    await field(page, 'x').fill('0');
    await field(page, 'x').press('Enter');
    await expect(readout(page)).toHaveText('f(x) is undefined at x = 0: Division by zero.');
    await field(page, 'x').fill('0.05');
    await field(page, 'x').press('Enter');
    await expect(readout(page)).toHaveText('f(x): x = 0.05, y = 20. The point is above the view.');
    await page.getByLabel('Function', { exact: true }).selectOption({ label: 'g(x)' });
    await field(page, 'x').fill('pi/2');
    await field(page, 'x').press('Enter');
    await expect(readout(page)).toHaveText('g(x): x = 1.5708, y = 1.');
    await field(page, 'x').fill('2+');
    await field(page, 'x').press('Enter');
    await expect(readout(page)).toContainText('Enter a number for x.');
  });

  test('jumps to the next and previous root of the traced function', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=roots');
    await page.getByLabel('Function', { exact: true }).selectOption({ label: 'g(x)' });
    await expect(readout(page)).toContainText('g(x): x = 0, y = 0.');
    await button(page, 'Next root').click();
    await expect(readout(page)).toContainText('g(x): x = 3.14159,');
    await button(page, 'Next root').click();
    await expect(readout(page)).toContainText('g(x): x = 6.28319,');
    await button(page, 'Previous root').click();
    await button(page, 'Previous root').click();
    await button(page, 'Previous root').click();
    await expect(readout(page)).toContainText('g(x): x = -3.14159,');
    for (let step = 0; step < 4; step += 1) await button(page, 'Previous root').click();
    await expect(readout(page)).toHaveText('No more roots in this direction.');
  });
});

test.describe('graph panel: table of values', () => {
  const sampleRows = [-10, -9, -8, -2, 0, 3, 10];
  const roundTo6 = (value: number) => String(Number(value.toPrecision(6)));

  test('lists values that match independent calculations', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const table = page.locator('.Graph__table');
    await expect(table.locator('thead th')).toHaveText(['x', 'y1', 'f(x)', 'g(x)']);
    await expect(table.locator('tbody tr')).toHaveCount(21);
    for (const x of sampleRows) {
      const row = table.locator('tbody tr').nth(x + 10); // start -10, step 1
      await expect(row.locator('th')).toHaveText(String(x));
      await expect(row.locator('td').nth(0)).toHaveText(roundTo6(x * x - 3));
      await expect(row.locator('td').nth(1)).toHaveText(x === 0 ? 'undefined' : roundTo6(1 / x));
      await expect(row.locator('td').nth(2)).toHaveText(roundTo6(Math.sin(x)));
    }
    await snap(page, 'table');
  });

  test('changes its start and step, pages, and fits itself to the view', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await field(page, 'Start x').fill('0');
    await field(page, 'Step').fill('0.25');
    await button(page, 'Update table').click();
    const rows = page.locator('.Graph__table tbody tr');
    await expect(page.locator('.Graph__table caption')).toHaveText('Values of each function from x = 0 in steps of 0.25.');
    for (const index of [0, 1, 7, 20]) {
      const x = index * 0.25;
      await expect(rows.nth(index).locator('th')).toHaveText(String(x));
      await expect(rows.nth(index).locator('td').nth(0)).toHaveText(roundTo6(x * x - 3));
    }
    await button(page, 'Later rows').click();
    await expect(rows.nth(0).locator('th')).toHaveText('5');
    await button(page, 'Earlier rows').click();
    await button(page, 'Earlier rows').click();
    await expect(rows.nth(0).locator('th')).toHaveText('-5');
    await button(page, 'Zoom in').click();
    await button(page, 'Fit table to view').click();
    // The view is now x from -6.66667 to 6.66667: 13.3 / 20 rounds up to a step of 1, from the first multiple inside.
    await expect(rows.nth(0).locator('th')).toHaveText('-6');
    await expect(rows.nth(20).locator('th')).toHaveText('14');
    expect((await stored(page)).tables[0]).toEqual({ start: -6, step: 1 });
  });

  test('refuses a step of zero and a start that is not a number, and keeps the table', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await field(page, 'Step').fill('0');
    await button(page, 'Update table').click();
    await expect(page.getByRole('alert').filter({ hasText: 'Step must be a number from 1e-12 to 1e9 that gives every row a different x.' })).toBeVisible();
    await field(page, 'Step').fill('1');
    await field(page, 'Start x').fill('abc');
    await button(page, 'Update table').click();
    await expect(page.getByRole('alert').filter({ hasText: 'Start x must be a number' })).toBeVisible();
    await expect(page.locator('.Graph__table tbody tr').first().locator('th')).toHaveText('-10');
  });
});

test.describe('graph panel: keyboard and focus', () => {
  test('visits every control once, in reading order, and the graph and the table can be reached', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await button(page, 'Add row').focus();
    const names: string[] = [];
    for (let step = 0; step < 25; step += 1) {
      await page.keyboard.press('Tab');
      names.push(await page.evaluate(() => {
        const element = document.activeElement as HTMLElement | null;
        if (!element) return 'none';
        const labelled = element.getAttribute('aria-label') ?? (element as HTMLInputElement).labels?.[0]?.textContent?.trim() ?? element.textContent?.trim() ?? '';
        return `${element.tagName.toLowerCase()}:${labelled.slice(0, 40)}`;
      }));
    }
    expect(names).toEqual([
      'button:Pan left', 'button:Pan right', 'button:Pan up', 'button:Pan down', 'button:Zoom in', 'button:Zoom out', 'button:Reset view',
      expect.stringMatching(/^canvas:Graph of y1, f\(x\), g\(x\)\./),
      'select:Function', 'input:Trace position', 'input:x', 'button:Previous root', 'button:Next root',
      'input:x min', 'input:x max', 'input:y min', 'input:y max', 'button:Apply bounds',
      'input:Start x', 'input:Step', 'button:Update table', 'button:Earlier rows', 'button:Later rows', 'button:Fit table to view',
      'div:Table of values, scrollable'
    ]);
  });

  test('shows a focus ring on the graph and on the table region', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await page.keyboard.press('Tab'); // anything focusable first
    await canvas(page).focus();
    await page.keyboard.press('ArrowRight'); // keyboard modality, so :focus-visible applies
    const ring = (locator: Locator) => locator.evaluate(element => getComputedStyle(element).outlineStyle + ' ' + getComputedStyle(element).outlineWidth);
    expect(await ring(canvas(page))).toBe('solid 3px');
    await page.locator('.Graph__tableWrap').focus();
    await page.keyboard.press('ArrowDown');
    expect(await ring(page.locator('.Graph__tableWrap'))).toBe('solid 3px');
  });

  test('answers a key press within 50 ms and finishes redrawing within 250 ms (ADR 0004 targets, provisional)', async ({ page, appUrl }) => {
    await openLab(page, appUrl, 'preset=asymptotes');
    await canvas(page).focus();
    const timings = await page.evaluate(async () => {
      const element = document.querySelector('canvas.Graph__canvas') as HTMLCanvasElement;
      const status = document.querySelector('.Graph__view')!;
      const results: { feedback: number; refreshed: number }[] = [];
      for (const key of ['ArrowRight', 'ArrowLeft', '+', '-']) {
        const result = await new Promise<{ feedback: number; refreshed: number }>(resolve => {
          let feedback = -1;
          let drawing = false;
          const start = performance.now();
          const text = status.textContent;
          // `done` counts only after the status line has changed and the graph has been seen drawing (data-render
          // pending) for that change: a `done` left over from the previous picture is not a refresh. A render that
          // never starts is reported as a very late one rather than hanging the test.
          const finish = (refreshed: number): void => { watch.disconnect(); clearTimeout(giveUp); resolve({ feedback, refreshed }); };
          const giveUp = setTimeout(() => finish(Number.POSITIVE_INFINITY), 3000);
          const watch = new MutationObserver(() => {
            if (feedback < 0 && status.textContent !== text) feedback = performance.now() - start;
            if (feedback < 0) return;
            if (element.dataset.render === 'pending') drawing = true;
            else if (drawing && element.dataset.render === 'done') finish(performance.now() - start);
          });
          watch.observe(status, { childList: true, characterData: true, subtree: true });
          watch.observe(element, { attributes: true });
          element.dispatchEvent(new KeyboardEvent('keydown', { key, bubbles: true, cancelable: true }));
        });
        results.push(result);
        await new Promise(resolve => setTimeout(resolve, 50));
      }
      return results;
    });
    for (const timing of timings) {
      expect(timing.feedback).toBeLessThan(50);
      expect(timing.refreshed).toBeLessThan(250);
    }
  });
});

test.describe('graph panel: narrow window and zoom', () => {
  async function everyControlReachable(page: Page): Promise<void> {
    await expectNoHorizontalOverflow(page);
    const controls = page.locator('.Graph button, .Graph input, .Graph select, .Graph canvas, .Graph .Graph__tableWrap');
    const count = await controls.count();
    expect(count).toBe(25);
    for (let index = 0; index < count; index += 1) {
      const control = controls.nth(index);
      await expectInView(control, page);
      const box = (await control.boundingBox())!;
      expect(box.height, `control ${index} height`).toBeGreaterThanOrEqual(24);
      expect(box.width, `control ${index} width`).toBeGreaterThanOrEqual(24);
    }
  }

  test.describe('at 320 CSS pixels wide', () => {
    test.use({ viewport: { width: 320, height: 640 } });
    test('keeps every control in view and usable with no sideways scrolling', async ({ page, appUrl }) => {
      await openLab(page, appUrl, 'preset=asymptotes');
      await everyControlReachable(page);
      expect((await canvas(page).boundingBox())!.width).toBeLessThanOrEqual(320);
      await expectNoHorizontalOverflow(page);
      await snap(page, 'narrow-320');
      // The controls still work there.
      await button(page, 'Zoom in').click();
      await expect(summary(page)).toContainText('x from -6.66667 to 6.66667');
      await settled(page);
      await field(page, 'x min').fill('-1');
      await field(page, 'x max').fill('1');
      await button(page, 'Apply bounds').click();
      await expect(summary(page)).toContainText('x from -1 to 1');
      await settled(page);
      await canvas(page).focus();
      await page.keyboard.press('ArrowRight');
      await expect(summary(page)).toContainText('x from -0.8 to 1.2');
    });

    test('keeps the table readable by scrolling inside its own region, not the page', async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      const wrap = page.locator('.Graph__tableWrap');
      await wrap.scrollIntoViewIfNeeded();
      const box = (await wrap.boundingBox())!;
      expect(box.x + box.width).toBeLessThanOrEqual(320.5);
      await expectNoHorizontalOverflow(page);
      await expect(page.locator('.Graph__table thead th').first()).toBeVisible();
    });
  });

  test.describe('at 200% zoom (a 1280 pixel window zoomed to 640 CSS pixels)', () => {
    test.use({ viewport: { width: 640, height: 400 }, deviceScaleFactor: 2 });
    test('keeps every control in view and usable, and draws the canvas at the zoomed pixel density', async ({ page, appUrl }) => {
      await openLab(page, appUrl, 'preset=quadratics');
      expect(await page.evaluate(() => window.devicePixelRatio)).toBe(2);
      await everyControlReachable(page);
      const sizes = await canvas(page).evaluate(element => { const target = element as HTMLCanvasElement; return { width: target.width, css: target.clientWidth }; });
      expect(sizes.width).toBe(sizes.css * 2);
      await snap(page, 'zoom-200');
      await canvas(page).focus();
      await page.keyboard.press('+');
      await expect(summary(page)).toContainText('x from -6.66667 to 6.66667');
      await settled(page);
      await expect(legend(page).nth(0).locator('.Graph__facts')).toContainText('Roots at x = -1.73205, 1.73205.');
    });

    test('keeps the focused control inside the window while tabbing through every control', async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      // The table fills in after the graph: tabbing while rows are still arriving moves the layout under the focus.
      await tableSettled(page);
      await button(page, 'Add row').focus();
      for (let step = 0; step < 25; step += 1) {
        await page.keyboard.press('Tab');
        const box = await page.evaluate(() => {
          const rect = document.activeElement!.getBoundingClientRect();
          return { left: rect.left, right: rect.right, top: rect.top, bottom: rect.bottom, width: innerWidth, height: innerHeight };
        });
        expect(box.left).toBeGreaterThanOrEqual(-0.5);
        expect(box.right).toBeLessThanOrEqual(box.width + 0.5);
        // Focusing scrolls the control into the window, and scrolling is asynchronous in WebKit: look again until it has.
        // Part of a tall region may stay below the window.
        await expect.poll(() => page.evaluate(() => {
          const rect = document.activeElement!.getBoundingClientRect();
          return rect.top < innerHeight && rect.bottom > 0;
        }), { message: `control ${step} is in the window` }).toBe(true);
      }
    });
  });
});

test.describe('graph panel: leaving and reopening', () => {
  async function setUpAttempt(page: Page): Promise<void> {
    await field(page, 'x min').fill('-5');
    await field(page, 'x max').fill('5');
    await field(page, 'y min').fill('-2');
    await field(page, 'y max').fill('8');
    await button(page, 'Apply bounds').click();
    await field(page, 'Start x').fill('2');
    await field(page, 'Step').fill('0.5');
    await button(page, 'Update table').click();
    await expect(summary(page)).toContainText('Showing x from -5 to 5 and y from -2 to 8.');
    await expect(page.locator('.Graph__table tbody tr').first().locator('th')).toHaveText('2');
  }
  const visible = async (page: Page) => ({
    summary: await summary(page).innerText(),
    firstRow: await page.locator('.Graph__table tbody tr').first().innerText(),
    facts: await legend(page).locator('.Graph__facts').allInnerTexts(),
    name: await canvas(page).getAttribute('aria-label')
  });

  test('brings back exactly what was saved when the calculator is closed and reopened, every time', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await setUpAttempt(page);
    await settled(page);
    const before = { stored: await page.locator('#graph-lab-stored').innerText(), shown: await visible(page) };
    for (let round = 0; round < 3; round += 1) {
      await button(page, 'Close calculator').click();
      await expect(page.getByText('The calculator is closed.')).toBeVisible();
      await expect(canvas(page)).toHaveCount(0);
      await button(page, 'Reopen calculator').click();
      await settled(page);
      expect(await page.locator('#graph-lab-stored').innerText(), `stored after round ${round}`).toBe(before.stored);
      expect(await visible(page), `shown after round ${round}`).toEqual(before.shown);
    }
    // A reload reads the same record.
    await page.reload();
    await settled(page);
    expect(await page.locator('#graph-lab-stored').innerText()).toBe(before.stored);
    expect(await visible(page)).toEqual(before.shown);
  });

  test('keeps each attempt\'s state apart: editing one never changes the other', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await setUpAttempt(page);
    const first = await page.locator('#graph-lab-stored').innerText();
    const view2 = ['x from -10 to 10', 'x from -6.66667 to 6.66667', 'x from -4.44444 to 4.44444'];
    const states: string[] = [];
    for (let round = 0; round < 2; round += 1) {
      await button(page, 'Attempt 2').click();
      await settled(page);
      // Attempt 2 opens on the defaults the first time, and afterwards on what attempt 2 itself saved: never on attempt 1's.
      await expect(summary(page)).toContainText(view2[round]!);
      if (round === 0) await expect(page.locator('.Graph__table tbody tr').first().locator('th')).toHaveText('-10');
      const own = await page.locator('#graph-lab-stored').innerText();
      expect(own).not.toBe(first);
      if (round > 0) expect(own).toBe(states[round - 1]);
      await button(page, 'Zoom in').click();
      await expect(summary(page)).toContainText(view2[round + 1]!);
      states.push(await page.locator('#graph-lab-stored').innerText());
      await button(page, 'Attempt 1').click();
      await settled(page);
      expect(await page.locator('#graph-lab-stored').innerText(), `attempt 1 after round ${round}`).toBe(first);
      await expect(summary(page)).toContainText('Showing x from -5 to 5 and y from -2 to 8.');
    }
    const keys = await page.evaluate(() => Object.keys(localStorage).sort());
    expect(keys).toEqual(['apcy.graphlab.attempt-1', 'apcy.graphlab.attempt-2']);
    const second = await page.evaluate(() => JSON.parse(localStorage.getItem('apcy.graphlab.attempt-2')!));
    expect(second.viewport.xMax).toBeCloseTo(4.44444444444, 10);
    expect(second.viewport.xMin).toBe(-second.viewport.xMax);
    expect(JSON.parse(first).viewport).toEqual({ xMin: -5, xMax: 5, yMin: -2, yMax: 8 });
  });

  test('replaces a saved record it cannot use with the defaults and says so', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await page.evaluate(() => localStorage.setItem('apcy.graphlab.attempt-1', JSON.stringify({ v: 7, anything: true })));
    await page.reload();
    await settled(page);
    await expect(page.getByRole('status').filter({ hasText: 'Saved state for this attempt could not be used' })).toBeVisible();
    await expect(summary(page)).toContainText('Showing x from -10 to 10 and y from -10 to 10.');
    await page.evaluate(() => localStorage.setItem('apcy.graphlab.attempt-1', JSON.stringify({ v: 1, expressions: [{ id: 'row-1', text: 'x', visible: true }], viewport: { xMin: 3, xMax: 1, yMin: 0, yMax: 1 }, tables: [{ start: 0, step: 0 }] })));
    await page.reload();
    await settled(page);
    await expect(page.getByRole('status').filter({ hasText: 'Saved state for this attempt could not be used' })).toBeVisible();
    await expect(summary(page)).toContainText('Showing x from -10 to 10 and y from -10 to 10.');
  });

  test('works with every request kept inside the app (the fixture fails the test on any other)', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    await button(page, 'Zoom in').click();
    await settled(page);
    await expect(summary(page)).toContainText('x from -6.66667 to 6.66667');
  });
});
