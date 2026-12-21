import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { openCalculator, openGraphingSitting, rowField } from './support/graphing-sitting.ts';
import { resumeFromHome } from './support/sitting.ts';
import { calculatorText as words } from '../src/text/calculator.ts';
import { text } from '../src/text/catalogue.ts';
import { graphText } from '../src/text/graph.ts';

/**
 * Relations on the graph (#376) in the production calculator tool, inside the seeded Cybersecurity sitting: vertical lines,
 * circles, strict and inclusive inequalities with their shading, systems whose regions overlap or cannot, a tangent, and the
 * comparisons the graph does not draw. Every expectation is worked out by hand (the corpus, relations-corpus.json, has the
 * derivations), and the canvas is read back pixel by pixel at points chosen from them: the line x = 3 is in its pixel column,
 * a strict boundary has gaps and an inclusive one none, each region is hatched in its own colour and nowhere else, and their
 * overlap carries both. Then forced colours and more contrast, 320 px and 200% zoom, the focus order, the state kept across
 * closing, questions, a break and leaving, and (on the graph lab) two attempts kept apart.
 *
 * Set `APCY_RELATIONS_SHOTS` to a directory to keep the screenshots, one folder per engine.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US', viewport: { width: 1280, height: 900 } });

const SHOTS = process.env.APCY_RELATIONS_SHOTS;
const canvas = (scope: Locator | Page) => scope.locator('canvas.Graph__canvas');
const graph = (scope: Locator) => scope.locator('.Graph');
const legend = (scope: Locator) => scope.getByRole('list', { name: graphText.legend }).getByRole('listitem');
const overlap = (scope: Locator) => scope.locator('.Graph__overlap');
const points = (scope: Locator) => scope.getByRole('listbox', { name: graphText.pointsList });
const readout = (scope: Locator) => scope.locator('.Graph__readout');
const pointsStatus = (scope: Locator) => scope.locator('.Graph__pointsStatus');
const viewSummary = (scope: Locator) => scope.locator('.Graph__view');
const rowResult = (scope: Locator, number: number) => scope.locator('.CalcRow__result').nth(number - 1);

/**
 * A screenshot of `target` (the calculator panel, or the window) into the engine's folder (chromium, webkit), with `show`
 * scrolled to the top of the panel first: the graph's legend, its overlap line and its canvas, or the points.
 */
async function snap(name: string, target: Locator | Page, show?: Locator): Promise<void> {
  if (!SHOTS) return;
  const engine = test.info().project.name.split('-')[0]!;
  const folder = join(SHOTS, engine);
  mkdirSync(folder, { recursive: true });
  if (show) await show.evaluate(element => element.scrollIntoView({ block: 'start' }));
  await target.screenshot({ path: join(folder, `${name}.png`), animations: 'disabled' });
}

/** Types each row as the student would, committing it with Enter, and waits for the drawing and its points. */
async function typeRows(panel: Locator, rows: readonly string[]): Promise<void> {
  for (const [index, row] of rows.entries()) {
    await rowField(panel, index + 1).fill(row);
    await rowField(panel, index + 1).press('Enter');
  }
  await settled(panel);
}
async function settled(panel: Locator): Promise<void> {
  await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
  await expect(pointsStatus(panel)).not.toHaveText(graphText.pointsBusy);
  if (await overlap(panel).count()) await expect(overlap(panel)).not.toHaveText(graphText.overlapBusy);
}

// The layout the graph draws with (draw.ts MARGINS), written out again so the pixel checks are independent of the code.
const MARGIN = { left: 60, right: 18, top: 14, bottom: 34 };
type Colour = readonly [number, number, number];
/** The first two curve colours (draw.ts CURVE_STYLES), written out again. */
const BLUE: Colour = [0, 86, 158];
const ORANGE: Colour = [176, 58, 0];

/** The math point (x, y) in canvas CSS pixels, for the default view of x and y from -10 to 10. */
async function at(scope: Locator, x: number, y: number): Promise<{ x: number; y: number }> {
  const { width, height } = await canvas(scope).evaluate(element => ({ width: element.clientWidth, height: element.clientHeight }));
  return { x: MARGIN.left + (x + 10) / 20 * (width - MARGIN.left - MARGIN.right), y: MARGIN.top + (10 - y) / 20 * (height - MARGIN.top - MARGIN.bottom) };
}

/** Pixels of the canvas (as [r, g, b]) at canvas CSS pixel positions. */
async function pixelsAt(scope: Locator, places: readonly { x: number; y: number }[]): Promise<Colour[]> {
  return canvas(scope).evaluate((element, spots) => {
    const target = element as HTMLCanvasElement;
    const scale = target.width / target.clientWidth;
    const context = target.getContext('2d')!;
    return spots.map(spot => {
      const { data } = context.getImageData(Math.round(spot.x * scale), Math.round(spot.y * scale), 1, 1);
      return [data[0]!, data[1]!, data[2]!] as const;
    });
  }, places);
}

/** Every pixel of a box of the canvas around the math point (x, y), `half` CSS pixels each way. */
async function boxAround(scope: Locator, x: number, y: number, half = 8): Promise<Colour[]> {
  const centre = await at(scope, x, y);
  const places: { x: number; y: number }[] = [];
  for (let dx = -half; dx <= half; dx += 1) for (let dy = -half; dy <= half; dy += 1) places.push({ x: centre.x + dx, y: centre.y + dy });
  return pixelsAt(scope, places);
}

/** A pixel of a hatch line or boundary in this colour: nearer it than any other colour of the graph (grey, white, the other). */
const tinted = (pixel: Colour, colour: Colour): boolean => {
  const [r, g, b] = pixel;
  return colour === BLUE ? b - r > 40 : r - b > 40 && r - g > 30;
};
const near = (pixel: Colour, colour: Colour, within = 48): boolean => pixel.every((value, index) => Math.abs(value - colour[index]!) <= within);

test.describe('relations in the calculator tool of a sitting (#376)', () => {
  test('draws the vertical line x = 3 in its own pixel column and lists where it meets a parabola', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-vertical');
    await typeRows(panel, ['x=3', 'y=x^2-4']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as r1');
    await expect(rowResult(panel, 2)).toHaveText('Graphed as y2');
    await expect(legend(panel).nth(0)).toContainText('Drawn as a curve.');
    await expect(points(panel).getByRole('option')).toHaveText([
      'Root of y2(-2, 0)', 'Minimum of y2(0, -4)', 'Root of y2(2, 0)', 'Root of r1(3, 0)', 'Intersection of r1 and y2(3, 5)'
    ]);
    // The line x = 3, from y = -9.5 to -5 and from 6.5 to 9.5 (clear of the trace's readout, which stands right of (0, -4), and
    // of the points marked at y = 0 and 5): its pixel column is blue all the way, the columns a unit either side are not.
    const ys = [...Array.from({ length: 19 }, (_, k) => -9.5 + k / 4), ...Array.from({ length: 13 }, (_, k) => 6.5 + k / 4)];
    const column = async (x: number) => pixelsAt(panel, await Promise.all(ys.map(y => at(panel, x, y))));
    expect((await column(3)).filter(pixel => near(pixel, BLUE)).length).toBe(ys.length);
    expect((await column(2)).filter(pixel => tinted(pixel, BLUE)).length).toBe(0);
    expect((await column(4)).filter(pixel => tinted(pixel, BLUE)).length).toBe(0);
    await snap('vertical-line', panel, graph(panel));
  });

  test('lists where a circle and a line cross, and the student chooses one by keyboard', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-circle');
    await typeRows(panel, ['x^2+y^2=25', 'y=x+1']);
    const listed = ['Root of r1(-5, 0)', 'Intersection of r1 and y2(-4, -3)', 'Root of y2(-1, 0)', 'Intersection of r1 and y2(3, 4)', 'Root of r1(5, 0)'];
    await expect(points(panel).getByRole('option')).toHaveText(listed);
    await points(panel).focus();
    for (let step = 0; step < 4; step += 1) await page.keyboard.press('ArrowDown');
    await expect(readout(panel)).toHaveText('Intersection of r1 and y2: x = 3, y = 4.');
    // The circle of radius 5 passes through (3, -4), (-3, 4) and (0, -5); its centre and (0, 2) are off it.
    for (const [x, y] of [[3, -4], [-3, 4], [0, -5], [-5 * Math.cos(1), -5 * Math.sin(1)]] as const) {
      expect((await boxAround(panel, x, y, 2)).some(pixel => near(pixel, BLUE)), `circle at (${x}, ${y})`).toBe(true);
    }
    for (const [x, y] of [[0, 2.5], [-2, -2], [7, 7]] as const) {
      expect((await boxAround(panel, x, y, 3)).some(pixel => tinted(pixel, BLUE)), `nothing of the circle at (${x}, ${y})`).toBe(false);
    }
    await snap('circle-line', panel, points(panel));
    await snap('circle-line-graph', panel, graph(panel));
  });

  test('dashes a strict boundary, draws an inclusive one solid, and hatches each region in its own colour and direction', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-strict');
    await typeRows(panel, ['y<2x+1', 'y>=-x-2']);
    await expect(legend(panel).nth(0)).toContainText('Shaded below its boundary. Hatched with lines rising to the right. Its boundary is dashed: points on it are not included.');
    await expect(legend(panel).nth(1)).toContainText('Shaded above its boundary. Hatched with lines falling to the right. Its boundary is solid: points on it are included.');
    // Along y = 2x + 1 from x = 1 to 4 (clear of the axes, the other line and the labels) the dashes leave gaps; along
    // y = -x - 2 from x = 1 to 7 there are none.
    const along = async (f: (x: number) => number, from: number, to: number) =>
      pixelsAt(panel, await Promise.all(Array.from({ length: 121 }, (_, k) => at(panel, from + (to - from) * k / 120, f(from + (to - from) * k / 120)))));
    const strict = await along(x => 2 * x + 1, 1, 4);
    const strictOn = strict.filter(pixel => near(pixel, BLUE, 40)).length;
    expect(strictOn, 'dashes').toBeGreaterThan(30);
    expect(strict.length - strictOn, 'gaps between the dashes').toBeGreaterThan(25);
    const inclusive = await along(x => -x - 2, 1, 7);
    expect(inclusive.filter(pixel => near(pixel, ORANGE, 40)).length, 'a solid line').toBeGreaterThanOrEqual(118);
    // Regions: (-3, -8) is in r1 only, (-6, 8) in r2 only, (4, -5) in both, (-8, -8) in neither.
    const kinds = async (x: number, y: number) => {
      const box = await boxAround(panel, x, y, 9);
      return { blue: box.some(pixel => tinted(pixel, BLUE)), orange: box.some(pixel => tinted(pixel, ORANGE)) };
    };
    expect(await kinds(-3, -8)).toEqual({ blue: true, orange: false });
    expect(await kinds(-6, 8)).toEqual({ blue: false, orange: true });
    expect(await kinds(4, -5)).toEqual({ blue: true, orange: true });
    expect(await kinds(-8, -8)).toEqual({ blue: false, orange: false });
    await expect(overlap(panel)).toHaveText(/^The shaded regions of r1 and r2 overlap, where their hatching crosses\. For example, \(-?[\d.]+, -?[\d.]+\) is in all of them\.$/);
    await expect(points(panel).getByRole('option')).toHaveText(['Root of r2(-2, 0)', 'Intersection of r1 and r2(-1, -1)', 'Root of r1(-0.5, 0)']);
    await snap('strict-inclusive', panel, graph(panel));
  });

  test('says where a system of two inequalities overlaps, at a point that satisfies both', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-system');
    await typeRows(panel, ['y<=-0.5x+4', 'y>x-2']);
    const line = await overlap(panel).textContent();
    const [, x, y] = /\((-?[\d.]+), (-?[\d.]+)\)/.exec(line ?? '')!.map(Number);
    expect(y! <= -0.5 * x! + 4 && y! > x! - 2, `(${x}, ${y}) satisfies both`).toBe(true);
    await expect(points(panel).getByRole('option')).toContainText(['Intersection of r1 and r2(4, 2)']);
    await snap('system-overlap', panel, graph(panel));
  });

  test('says a system of two parallel strict inequalities has no overlap in the view, and shades neither between them', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-empty');
    await typeRows(panel, ['y>x+1', 'y<x-1']);
    await expect(overlap(panel)).toHaveText('Sampling every 4 pixels found no point that is in all the shaded regions of r1 and r2 in this view. They may still meet along a boundary or in a strip narrower than that. Zoom in to look closer, or out to look further.');
    // Boxes 4 px each way: a band 2 units high is 20 px here, and the box must stay inside it.
    const kinds = async (px: number, py: number) => {
      const box = await boxAround(panel, px, py, 4);
      return { blue: box.some(pixel => tinted(pixel, BLUE)), orange: box.some(pixel => tinted(pixel, ORANGE)) };
    };
    expect(await kinds(-5, 5)).toEqual({ blue: true, orange: false });
    expect(await kinds(5, -5)).toEqual({ blue: false, orange: true });
    expect(await kinds(5, 5)).toEqual({ blue: false, orange: false });
    await expect(points(panel).getByRole('option')).toHaveText(['Root of r1(-1, 0)', 'Root of r2(1, 0)']);
    await snap('empty-system', panel, graph(panel));
  });

  test('finds where a line touches a circle, and says it touches without crossing', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-tangent');
    await typeRows(panel, ['x^2+y^2=25', 'y=5']);
    await expect(points(panel).getByRole('option')).toHaveText(['Root of r1(-5, 0)', 'Intersection of r1 and y2(0, 5)', 'Root of r1(5, 0)']);
    await points(panel).getByRole('option').nth(1).click();
    await expect(readout(panel)).toHaveText('Intersection of r1 and y2: x = 0, y = 5. The curves touch here without crossing.');
    await snap('tangent', panel, graph(panel));
  });

  test('says plainly that a chain of comparisons is not graphed and draws the rest', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-unsupported');
    await typeRows(panel, ['1<x<3', 'x^2+y^2<9']);
    await expect(legend(panel).nth(0)).toContainText('Not graphed. A chain of comparisons, such as 1 < x < 3, is not graphed. Write each comparison on its own row; the graph shades where their regions overlap.');
    await expect(rowResult(panel, 1)).not.toContainText('Graphed as');
    await expect(rowResult(panel, 2)).toHaveText('Graphed as r2');
    await expect(canvas(panel)).toHaveAttribute('aria-label', 'Graph of r2. x from -10 to 10, y from -10 to 10.');
    await expect(panel.locator('.Graph__notes li')).toHaveText([/^r1 has no points listed: A chain of comparisons/]);
    // Nothing is drawn for x between 1 and 3 outside the disc: no band was shaded wrongly.
    expect((await boxAround(panel, 2, 7, 9)).some(pixel => tinted(pixel, BLUE) || tinted(pixel, ORANGE))).toBe(false);
    await snap('unsupported', panel, graph(panel));
  });

  test('draws in the system\'s colours alone when colours are forced, and without tint when more contrast is asked for', async ({ page, appUrl, browserName }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-contrast');
    await typeRows(panel, ['y<2x+1', 'x^2+y^2<=25']);
    await page.emulateMedia({ forcedColors: 'active' });
    const forced = await page.evaluate(() => matchMedia('(forced-colors: active)').matches);
    if (forced) {
      await settled(panel);
      const { ink, page: paper } = await canvas(panel).evaluate(element => ({ ink: getComputedStyle(element).color, page: getComputedStyle(element).backgroundColor }));
      const rgb = (css: string): Colour => css.match(/\d+/g)!.slice(0, 3).map(Number) as unknown as Colour;
      await expect.poll(async () => (await boxAround(panel, 8, -8, 12)).some(pixel => near(pixel, rgb(ink), 60)), 'the hatching is in the system ink').toBe(true);
      const all = await boxAround(panel, 0, 0, 120);
      expect(all.some(pixel => near(pixel, BLUE, 20) || near(pixel, ORANGE, 20)), 'no curve colour').toBe(false);
      expect(rgb(ink)).not.toEqual(rgb(paper));
      await snap('forced-colours', panel, graph(panel));
    }
    // WebKit cannot emulate forced colours; both engines draw for more contrast: hatching and no tint.
    await page.emulateMedia({ forcedColors: 'none', contrast: 'more' });
    expect(await page.evaluate(() => matchMedia('(prefers-contrast: more)').matches)).toBe(true);
    await settled(panel);
    // The light tint of normal contrast (10% blue over white) is gone: inside r1 only, every pixel is white, grid or hatch.
    await expect.poll(async () => (await boxAround(panel, 8, -8, 9)).some(pixel => near(pixel, [230, 238, 245], 6))).toBe(false);
    expect((await boxAround(panel, 8, -8, 9)).some(pixel => near(pixel, BLUE, 40))).toBe(true);
    if (!forced) await snap('forced-colours', panel, graph(panel));
    await snap('more-contrast', panel, graph(panel));
    test.info().annotations.push({ type: 'contrast', description: `${browserName}: forced colours ${forced ? 'emulated' : 'not emulated; more contrast shown'}` });
  });

  test('visits the graph\'s controls once each, in reading order, with relations graphed', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-relations-focus');
    await typeRows(panel, ['y<2x+1', 'y>=-x-2', 'x=3']);
    await canvas(panel).focus();
    const names: string[] = [];
    for (let step = 0; step < 12; step += 1) {
      await page.keyboard.press('Tab');
      names.push(await page.evaluate(() => {
        const element = document.activeElement as HTMLElement | null;
        if (!element) return 'none';
        const labelled = element.getAttribute('aria-label') ?? (element as HTMLInputElement).labels?.[0]?.textContent?.trim() ?? element.textContent?.trim() ?? '';
        return `${element.tagName.toLowerCase()}:${labelled.slice(0, 40)}`;
      }));
    }
    expect(names).toEqual([
      'select:Function', 'input:Trace position', 'input:x', 'button:Previous root', 'button:Next root',
      'select:Show', 'ul:Points found',
      'input:x min', 'input:x max', 'input:y min', 'input:y max', 'button:Apply bounds'
    ]);
  });

  test('keeps the relations, the view, the overlap and the points when the panel is closed, the question changes, a break is taken, and the attempt is left and resumed', async ({ page, appUrl }) => {
    const id = 'e2e-relations-kept';
    let panel = await openGraphingSitting(page, appUrl, id);
    await typeRows(panel, ['y<2x+1', 'y>=-x-2', 'x=3']);
    await panel.getByRole('button', { name: graphText.zoomIn, exact: true }).click();
    await settled(panel);
    const capture = async () => ({
      rows: await Promise.all([1, 2, 3].map(number => rowField(panel, number).inputValue())),
      view: await viewSummary(panel).textContent(),
      legend: await legend(panel).allTextContents(),
      overlap: await overlap(panel).textContent(),
      points: await points(panel).getByRole('option').allTextContents()
    });
    const kept = await capture();
    expect(kept.view).toContain('x from -6.66667 to 6.66667');
    expect(kept.points).toContain('Intersection of r1 and r3(3, 7), above the view');
    const expectKept = async (where: string): Promise<void> => {
      await settled(panel);
      expect(await capture(), where).toEqual(kept);
    };

    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    panel = await openCalculator(page);
    await expectKept('closed and opened');

    await page.getByRole('button', { name: text.next, exact: true }).click();
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
    await expectKept('on question 2');
    await page.getByRole('button', { name: text.back, exact: true }).click();

    await page.locator('.ExamFrame__tool--more .ToolButton').click();
    await page.getByRole('menuitem', { name: text.moreUnscheduledBreak, exact: true }).click();
    const pause = page.getByRole('dialog', { name: text.ubkTitle });
    await pause.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
    await pause.getByRole('button', { name: text.ubkConfirm }).click();
    await expect(page.getByRole('dialog', { name: words.calculator })).toHaveCount(0);
    await page.getByRole('button', { name: text.breakResume, exact: true }).click();
    panel = await openCalculator(page);
    await expectKept('after the break');

    await page.locator('.ExamFrame__tool--more .ToolButton').click();
    await page.getByRole('menuitem', { name: text.moreExit, exact: true }).click();
    const exit = page.getByRole('dialog', { name: text.exitTitle });
    await exit.getByRole('checkbox', { name: text.exitAcknowledge }).check();
    await exit.getByRole('button', { name: text.moreExit }).click();
    await expect(page.locator('.ExamFrame')).toHaveCount(0);
    await resumeFromHome(page, id);
    panel = await openCalculator(page);
    await expectKept('left and resumed');
  });
});

/**
 * Below 960 x 540 the sitting's frame keeps that size and scrolls as a whole (ADR 0001 section 13), the calculator panel with
 * it; the page itself never scrolls sideways. The legend, the overlap line, the canvas and every graph control can be scrolled
 * into the window and are at least 24 px each way.
 */
async function expectUsable(page: Page, panel: Locator, width: number, name: string): Promise<void> {
  await typeRows(panel, ['y<2x+1', 'y>=-x-2']);
  await expectNoHorizontalOverflow(page);
  for (const part of [legend(panel).nth(0), legend(panel).nth(1), overlap(panel)]) {
    await part.scrollIntoViewIfNeeded();
    const box = (await part.boundingBox())!;
    expect(Math.min(box.x + box.width, width) - Math.max(box.x, 0), 'width in the window').toBeGreaterThanOrEqual(Math.min(box.width, width) - 1);
  }
  const controls = [
    ...await panel.locator('.Graph__tools button').all(), canvas(panel), panel.getByLabel(graphText.traceFunction, { exact: true }),
    panel.getByLabel(graphText.pointsShow, { exact: true }), points(panel), ...await points(panel).getByRole('option').all()
  ];
  for (const control of controls) {
    await control.scrollIntoViewIfNeeded();
    const box = (await control.boundingBox())!;
    expect(Math.min(box.x + box.width, width) - Math.max(box.x, 0), 'width in the window').toBeGreaterThanOrEqual(Math.min(box.width, width) - 1);
    expect(box.height, 'height').toBeGreaterThanOrEqual(24);
    expect(box.width, 'width').toBeGreaterThanOrEqual(24);
  }
  await points(panel).focus();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await expect(readout(panel)).toHaveText('Intersection of r1 and r2: x = -1, y = -1.');
  await expectNoHorizontalOverflow(page);
  await snap(name, page, graph(panel));
  await snap(`${name}-points`, page, points(panel));
}

test.describe('relations at 320 CSS pixels wide', () => {
  test.use({ viewport: { width: 320, height: 640 } });
  test('keeps the legend, the overlap and every graph control in view and usable', async ({ page, appUrl }) => {
    await expectUsable(page, await openGraphingSitting(page, appUrl, 'e2e-relations-320'), 320, 'narrow-320');
  });
});

test.describe('relations at 200% zoom (a 1280 pixel window at 640 CSS pixels)', () => {
  test.use({ viewport: { width: 640, height: 400 }, deviceScaleFactor: 2 });
  test('keeps the legend, the overlap and every graph control in view and usable', async ({ page, appUrl }) => {
    expect(await page.evaluate(() => window.devicePixelRatio)).toBe(2);
    await expectUsable(page, await openGraphingSitting(page, appUrl, 'e2e-relations-200'), 640, 'zoom-200');
  });
});

test.describe('relations on the graph lab, two attempts', () => {
  test.use({ viewport: { width: 1000, height: 900 } });
  test('keeps each attempt\'s relations apart: editing one never changes the other', async ({ page, appUrl }) => {
    await page.goto(new URL('gallery-graph.html?preset=system', appUrl).href);
    const scope = page.locator('body');
    await settled(scope);
    const first = await page.locator('#graph-lab-stored').innerText();
    const firstOverlap = await overlap(scope).textContent();
    expect(JSON.parse(first).expressions.map((row: { text: string }) => row.text)).toEqual(['y<=-0.5x+4', 'y>x-2', 'x>=-3']);
    await page.getByRole('button', { name: 'Attempt 2', exact: true }).click();
    await settled(scope);
    await page.getByLabel('Row 3', { exact: true }).fill('x>=8');
    await settled(scope);
    await expect(overlap(scope)).toHaveText('Sampling every 4 pixels found no point that is in all the shaded regions of r1, r2 and r3 in this view. They may still meet along a boundary or in a strip narrower than that. Zoom in to look closer, or out to look further.');
    await page.getByRole('button', { name: 'Attempt 1', exact: true }).click();
    await settled(scope);
    expect(await page.locator('#graph-lab-stored').innerText()).toBe(first);
    await expect(overlap(scope)).toHaveText(firstOverlap!);
    await page.getByRole('button', { name: 'Close calculator', exact: true }).click();
    await page.getByRole('button', { name: 'Reopen calculator', exact: true }).click();
    await settled(scope);
    await expect(overlap(scope)).toHaveText(firstOverlap!);
  });
});
