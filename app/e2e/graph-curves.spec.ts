import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { openCalculator, openGraphingSitting, rowField } from './support/graphing-sitting.ts';
import { resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { calculatorText as words } from '../src/text/calculator.ts';
import { text } from '../src/text/catalogue.ts';
import { graphText } from '../src/text/graph.ts';

/**
 * Piecewise functions, parametric and polar paths, parameters, finite sums and sequences on the graph (#363), in the production
 * calculator tool inside the seeded Cybersecurity sitting and on the graph lab. Every expectation is worked out by hand (the
 * corpus, curves-corpus.json, has the derivations) and the canvas is read back pixel by pixel at points chosen from them: an
 * open end is a ring with an empty centre, a closed one a filled dot, and no stroke joins the two sides of a jump; the unit
 * circle and a cardioid are on their own points in radians and in degrees; a sequence is dots. The parameter is moved by keyboard,
 * its range and step are edited, and both are compared after the panel is closed, the question changed, a break taken and the
 * attempt left and resumed, and on the graph lab between two attempts. Then the too-fine cue, the refusals, 320 px and 200% zoom,
 * the focus order, and a Cybersecurity sitting whose own tools are unchanged.
 *
 * Set `APCY_CURVES_SHOTS` to a directory to keep the screenshots, one folder per engine.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US', viewport: { width: 1280, height: 900 } });

const SHOTS = process.env.APCY_CURVES_SHOTS;
const canvas = (scope: Locator | Page) => scope.locator('canvas.Graph__canvas');
const graph = (scope: Locator) => scope.locator('.Graph');
const legend = (scope: Locator) => scope.getByRole('list', { name: graphText.legend }).getByRole('listitem');
const facts = (scope: Locator, index: number) => legend(scope).nth(index).locator('.Graph__facts');
const parameters = (scope: Locator) => scope.locator('.Graph__parameters');
const curveTrace = (scope: Locator) => scope.locator('.Graph__curveTrace');
const curveReadout = (scope: Locator) => curveTrace(scope).locator('.Graph__readout');
const rowResult = (scope: Locator, number: number) => scope.locator('.CalcRow__result').nth(number - 1);
const slider = (scope: Locator, name: string) => scope.getByRole('slider', { name: new RegExp(`^Value of ${name}`) });
const field = (scope: Locator, label: string) => scope.getByLabel(label, { exact: true });

async function snap(name: string, target: Locator | Page, show?: Locator): Promise<void> {
  if (!SHOTS) return;
  const engine = test.info().project.name.split('-')[0]!;
  const folder = join(SHOTS, engine);
  mkdirSync(folder, { recursive: true });
  if (show) await show.evaluate(element => element.scrollIntoView({ block: 'start' }));
  await target.screenshot({ path: join(folder, `${name}.png`), animations: 'disabled' });
}

async function typeRows(panel: Locator, rows: readonly string[]): Promise<void> {
  for (const [index, row] of rows.entries()) {
    await rowField(panel, index + 1).fill(row);
    await rowField(panel, index + 1).press('Enter');
  }
  await settled(panel);
}
async function settled(panel: Locator): Promise<void> {
  await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
  await expect(panel.locator('.Graph__pointsStatus')).not.toHaveText(graphText.pointsBusy);
}

// The layout the graph draws with (draw.ts MARGINS), written out again so the pixel checks are independent of the code.
const MARGIN = { left: 60, right: 18, top: 14, bottom: 34 };
type Colour = readonly [number, number, number];
const BLUE: Colour = [0, 86, 158];
const ORANGE: Colour = [176, 58, 0];

async function at(scope: Locator, x: number, y: number): Promise<{ x: number; y: number }> {
  const { width, height } = await canvas(scope).evaluate(element => ({ width: element.clientWidth, height: element.clientHeight }));
  return { x: MARGIN.left + (x + 10) / 20 * (width - MARGIN.left - MARGIN.right), y: MARGIN.top + (10 - y) / 20 * (height - MARGIN.top - MARGIN.bottom) };
}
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
async function boxAround(scope: Locator, x: number, y: number, half = 8): Promise<Colour[]> {
  const centre = await at(scope, x, y);
  const places: { x: number; y: number }[] = [];
  for (let dx = -half; dx <= half; dx += 1) for (let dy = -half; dy <= half; dy += 1) places.push({ x: centre.x + dx, y: centre.y + dy });
  return pixelsAt(scope, places);
}
const near = (pixel: Colour, colour: Colour, within = 48): boolean => pixel.every((value, index) => Math.abs(value - colour[index]!) <= within);
const white = (pixel: Colour): boolean => pixel.every(value => value >= 235);
const tinted = (pixel: Colour, colour: Colour): boolean => (colour === BLUE ? pixel[2] - pixel[0] > 40 : pixel[0] - pixel[2] > 40 && pixel[0] - pixel[1] > 30);
/** Whether any pixel within `half` CSS pixels of the math point (x, y) is in `colour`. */
const hasInk = async (scope: Locator, x: number, y: number, colour: Colour = BLUE, half = 3): Promise<boolean> =>
  (await boxAround(scope, x, y, half)).some(pixel => tinted(pixel, colour));

test.describe('piecewise functions in the calculator tool of a sitting (#363)', () => {
  test('draws an open end as a ring and a closed one as a dot, and joins nothing across the jump', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-jump');
    await typeRows(panel, ['{x < -4: x + 2, x >= -4: 4}']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as y1');
    await expect(facts(panel, 0)).toContainText('Ends of its pieces: open at x = -4, y = -2; closed at x = -4, y = 4.');
    // The key to the dots and rings is written once under the legend, not in every row's facts.
    await expect(facts(panel, 0)).not.toContainText('A solid dot');
    await expect(graph(panel).locator('.Graph__hint', { hasText: graphText.piecesKey })).toHaveCount(1);
    await snap('piecewise-jump', panel, graph(panel));
    // Open at (-4, -2): the centre of the ring is the page colour; closed at (-4, 4): the centre is the curve colour.
    const [open, closed] = await pixelsAt(panel, [await at(panel, -4, -2), await at(panel, -4, 4)]);
    expect(white(open!), 'the ring at (-4, -2) is empty').toBe(true);
    expect(near(closed!, BLUE, 24), 'the dot at (-4, 4) is filled').toBe(true);
    expect(await hasInk(panel, -4, -2, BLUE, 7), 'a ring is drawn around (-4, -2)').toBe(true);
    // Both pieces are drawn: y = x + 2 at x = -8 and y = 4 at x = 7.
    expect(await hasInk(panel, -8, -6)).toBe(true);
    expect(await hasInk(panel, 7, 4)).toBe(true);
    // Nothing joins them: the column x = -4 between the ring and the dot is empty.
    for (let y = -1; y <= 3; y += 0.25) expect(await hasInk(panel, -4, y, BLUE, 1), `x = -4 at y = ${y}`).toBe(false);
    // The piece x + 2 ends at x = -4: none of it beyond (it would pass through (-2, 0) and (2, 4)).
    expect(await hasInk(panel, -2, 0, BLUE, 3)).toBe(false);
  });

  test('shows the plot syntax in a disclosure that is closed until it is opened, and the key sentence once', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-syntax');
    const help = panel.locator('details.Graph__syntax');
    await expect(help).toBeVisible();
    await expect(help).not.toHaveAttribute('open', '');
    await expect(help.getByText('seq(2n + 1, n, 1, 8)')).toBeHidden();
    await help.getByText(graphText.syntaxHelp, { exact: true }).click();
    await expect(help.getByText('seq(2n + 1, n, 1, 8)')).toBeVisible();
    await expect(help).toContainText('r = 3 : 0 <= theta <= 2pi');
    await snap('syntax-help-open', panel, graph(panel));
    await typeRows(panel, ['{x < 0: -x, 0 <= x < 3: x^2, 5}', '(cos(t), sin(t))']);
    await expect(graph(panel).locator('.Graph__hint', { hasText: graphText.piecesKey })).toHaveCount(1);
  });

  test('draws only inside a written domain, with closed ends, and says where a piece has no value', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-domain');
    await typeRows(panel, ['y = {1 <= x <= 3: x^2}', '{x < 0: -x, 0 < x < 2: x^2 + 3, 2 <= x: 7}']);
    await expect(facts(panel, 0)).toContainText('Ends of its pieces: closed at x = 1, y = 1; closed at x = 3, y = 9.');
    await expect(facts(panel, 1)).toContainText('Ends of its pieces: open at x = 0, y = 0; open at x = 0, y = 3; closed at x = 2, y = 7.');
    await snap('piecewise-domain', panel, graph(panel));
    // The first row is x^2 from 1 to 3 and nothing else; the second is -x, then x^2 + 3, then 7 (continuous at 2).
    expect(await hasInk(panel, 2, 4)).toBe(true);
    expect(await hasInk(panel, 1.5, 5.25, ORANGE, 5)).toBe(true);
    expect(await hasInk(panel, -4, 4, ORANGE, 5)).toBe(true);
    expect(await hasInk(panel, 6, 7, ORANGE, 5)).toBe(true);
    expect(await hasInk(panel, -2, 4, BLUE, 2), 'nothing of the first row left of 1').toBe(false);
    expect(await hasInk(panel, 0.5, 0.25, BLUE, 2), 'nothing of the first row left of 1').toBe(false);
    const [startOpen, endClosed] = await pixelsAt(panel, [await at(panel, 0, 3), await at(panel, 2, 7)]);
    expect(white(startOpen!), 'the open end at (0, 3) is a ring').toBe(true);
    expect(near(endClosed!, ORANGE, 24), 'the closed end at (2, 7) is a dot').toBe(true);
  });

  test('says plainly that a condition whose ends it cannot place is not graphed, and draws the rest', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-refused');
    await typeRows(panel, ['{x^2 < 4: 1, 0}', '(cos(t), sin(t)) : 0 <= t', 'seq(n, n, 1, 501)', 'x/2']);
    await expect(rowResult(panel, 1)).not.toContainText('Graphed as');
    await expect(rowResult(panel, 4)).toHaveText('Graphed as y4');
    await expect(facts(panel, 0)).toContainText('Not graphed.');
    await expect(canvas(panel)).toHaveAttribute('aria-label', 'Graph of y4. x from -10 to 10, y from -10 to 10.');
    await snap('unsupported-diagnostics', panel, graph(panel));
  });
});

/** Any curve colour near the point. */
const hasAnyInk = async (scope: Locator, x: number, y: number, half = 3): Promise<boolean> =>
  (await hasInk(scope, x, y, BLUE, half)) || (await hasInk(scope, x, y, ORANGE, half));
const angleOption = (scope: Locator, label: string) => scope.locator('.Segmented__option', { hasText: label });
const traceValue = (scope: Locator, parameter: string) => curveTrace(scope).getByLabel(`Value of ${parameter}`, { exact: true });

test.describe('parametric and polar paths, traced by their parameter (#363)', () => {
  test('draws an ellipse from (3 cos t, 2 sin t) and reports t, x and y where the student traces it', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-path');
    await typeRows(panel, ['(3 cos(t), 2 sin(t))']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as path1');
    await expect(facts(panel, 0)).toContainText('Drawn for t from 0 (included) to 6.28319 (included). No range was written, so it runs over one turn.');
    // The ellipse x^2/9 + y^2/4 = 1: on it at (3, 0), (0, 2), (-3, 0), (0, -2); nowhere near (2, 2) or (0, 0).
    for (const [x, y] of [[3, 0], [0, 2], [-3, 0], [0, -2], [3 * Math.cos(1), 2 * Math.sin(1)]] as const) expect(await hasAnyInk(panel, x, y, 2), `on the ellipse at (${x}, ${y})`).toBe(true);
    for (const [x, y] of [[0, 0], [-1, -0.5], [-2.5, 2]] as const) expect(await hasAnyInk(panel, x, y, 3), `off the ellipse at (${x}, ${y})`).toBe(false);
    await expect(curveReadout(panel)).toContainText('path1: t = ');
    await traceValue(panel, 't').fill('1');
    await traceValue(panel, 't').press('Enter');
    await expect(curveReadout(panel)).toHaveText(/^path1: t = 1, x = 1\.62091, y = 1\.68294\d*\.$/);
    await traceValue(panel, 't').fill('0');
    await traceValue(panel, 't').press('Enter');
    await expect(curveReadout(panel)).toHaveText('path1: t = 0, x = 3, y = 0.');
    // By keyboard along the range: End is t = 2 pi, Home is 0, and the readout says which.
    const along = curveTrace(panel).getByRole('slider', { name: graphText.curveTraceSlider });
    await along.focus();
    await page.keyboard.press('End');
    await expect(curveReadout(panel)).toHaveText(/^path1: t = 6\.2831853, x = 3, y = -?\d\.\d+e-16\.$/);
    await page.keyboard.press('Home');
    await expect(curveReadout(panel)).toHaveText('path1: t = 0, x = 3, y = 0.');
    await snap('parametric-traced', panel, curveTrace(panel));
    await snap('parametric-graph', panel, graph(panel));
  });

  test('says where a path has no value and draws nothing across it; a written range has open and closed ends', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-gap');
    await typeRows(panel, ['(t, 1/t) : -2 <= t < 2', '(t, 2t + 1) : -1 <= t < 3']);
    await snap('parametric-gap-and-ends', panel, graph(panel));
    await expect(facts(panel, 0)).toContainText('Drawn for t from -2 (included) to 2 (not included).');
    await expect(facts(panel, 0)).toContainText('It has no value, or jumps, near t = 0; nothing is drawn across the gap.');
    // 1/t is drawn on each side of 0 and not through the axes' meeting point; the line has a ring at t = 3, (3, 7), and a dot at (-1, -1).
    expect(await hasAnyInk(panel, 0.25, 4, 2)).toBe(true);
    expect(await hasAnyInk(panel, -0.5, -2, 2)).toBe(true);
    expect(await hasAnyInk(panel, 0, 0, 2), 'nothing through the gap at the origin').toBe(false);
    const [ring, dot] = await pixelsAt(panel, [await at(panel, 3, 7), await at(panel, -1, -1)]);
    expect(white(ring!), 'the ring at t = 3, (3, 7)').toBe(true);
    expect(dot!.some(value => value < 200), 'the dot at t = -1, (-1, -1)').toBe(true);
    await expect(facts(panel, 1)).toContainText('Drawn for t from -1 (included) to 3 (not included).');
    // Tracing the line inside its range reads where it stands.
    await curveTrace(panel).getByLabel(graphText.curveTraceCurve, { exact: true }).selectOption({ label: 'path2' });
    await traceValue(panel, 't').fill('2');
    await traceValue(panel, 't').press('Enter');
    await expect(curveReadout(panel)).toHaveText('path2: t = 2, x = 2, y = 5.');
  });

  test('breaks the stroke where a path jumps, so no chord is drawn across a step', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-floor');
    await typeRows(panel, ['(t, 4floor(t)) : -2 <= t <= 2']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as path1');
    // The trace label sits to the right of the traced point and covers pixels: trace near the right end, where it covers none of the steps read below.
    await traceValue(panel, 't').fill('1.9');
    await traceValue(panel, 't').press('Enter');
    await expect(curveReadout(panel)).toHaveText('path1: t = 1.9, x = 1.9, y = 4.');
    await snap('path-floor-jumps', panel, graph(panel));
    // Level steps y = -8, -4, 4 over x in [-2, -1), [-1, 0), [1, 2); each is drawn.
    for (const [x, y] of [[-1.5, -8], [-0.5, -4], [1.2, 4]] as const) expect(await hasAnyInk(panel, x, y, 1), `a step at (${x}, ${y})`).toBe(true);
    // The risers between them are not: a chord would pass through these points.
    for (const [x, y] of [[-1, -6], [0, -2], [1, 2]] as const) expect(await hasAnyInk(panel, x, y, 1), `no chord at (${x}, ${y})`).toBe(false);
  });

  test('draws a circle from a constant radius with a written range, and points a bare r = 3 to that form', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-circle');
    await typeRows(panel, ['r = 3']);
    await expect(legend(panel).nth(0)).toContainText('r = 3 : 0 <= theta <= 2pi');
    await typeRows(panel, ['r = 3 : 0 <= theta <= 2pi']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as polar1');
    await snap('polar-constant-radius', panel, graph(panel));
    for (const [x, y] of [[3, 0], [0, 3], [-3, 0], [0, -3]] as const) expect(await hasAnyInk(panel, x, y, 2), `on the circle at (${x}, ${y})`).toBe(true);
    for (const [x, y] of [[0, 0], [2, 0], [4, 0]] as const) expect(await hasAnyInk(panel, x, y, 2), `off the circle at (${x}, ${y})`).toBe(false);
  });

  test('draws a cardioid in radians and in degrees, over one turn by default, and says which unit theta is in', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-polar');
    await typeRows(panel, ['r = 1 + cos(theta)']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as polar1');
    await expect(facts(panel, 0)).toContainText('theta from 0 (included) to 6.28319 (included)');
    await expect(facts(panel, 0)).toContainText('theta is in radians.');
    // The cardioid r = 1 + cos(theta) passes through (2, 0), (0, 1), (0, -1) and the origin, and (1, sqrt(3)) at 60 degrees: r = 1.5.
    const onCardioid = async (unit: string): Promise<void> => {
      // The canvas is redrawn after a change of unit: each point is waited for, and only then the points that must be empty are read.
      await settled(panel);
      for (const [x, y] of [[2, 0], [0, 1], [0, -1], [1.5 * Math.cos(Math.PI / 3), 1.5 * Math.sin(Math.PI / 3)]] as const) {
        await expect.poll(() => hasAnyInk(panel, x, y, 2), `on the cardioid in ${unit} at (${x}, ${y})`).toBe(true);
      }
      for (const [x, y] of [[-1, 0], [1, 0], [2, 2]] as const) expect(await hasAnyInk(panel, x, y, 2), `off the cardioid in ${unit} at (${x}, ${y})`).toBe(false);
    };
    await onCardioid('radians');
    await traceValue(panel, 'theta').fill('1.5707963267949');
    await traceValue(panel, 'theta').press('Enter');
    await expect(curveReadout(panel)).toHaveText(/^polar1: theta = 1\.5707963\d* radians, r = 1, x = [-\d.e]+, y = 1\.$/);
    await snap('polar-radians', panel, graph(panel));
    await angleOption(panel, words.degrees).click();
    await settled(panel);
    await expect(facts(panel, 0)).toContainText('theta from 0 (included) to 360 (included)');
    await expect(facts(panel, 0)).toContainText('theta is in degrees.');
    // The same curve: the unit changes how theta is written, not where the points are.
    // The trace stays where it was, now read as degrees; put it back at theta = 0, (2, 0), so its label is clear of the curve.
    await traceValue(panel, 'theta').fill('0');
    await traceValue(panel, 'theta').press('Enter');
    await expect(curveReadout(panel)).toHaveText('polar1: theta = 0 degrees, r = 2, x = 2, y = 0.');
    await onCardioid('degrees');
    await traceValue(panel, 'theta').fill('90');
    await traceValue(panel, 'theta').press('Enter');
    await expect(curveReadout(panel)).toHaveText(/^polar1: theta = 90 degrees, r = 1, x = [-\d.e]+, y = 1\.$/);
    await traceValue(panel, 'theta').fill('180');
    await traceValue(panel, 'theta').press('Enter');
    await expect(curveReadout(panel)).toHaveText(/^polar1: theta = 180 degrees, r = [-\d.e]+, x = [-\d.e]+, y = [-\d.e]+\.$/);
    await snap('polar-degrees', panel, graph(panel));
    // A half turn written in degrees draws the upper half only.
    await typeRows(panel, ['r = 1 + cos(theta) : 0 <= theta <= 180']);
    await expect(facts(panel, 0)).toContainText('theta from 0 (included) to 180 (included)');
    expect(await hasAnyInk(panel, 0, 1, 2)).toBe(true);
    expect(await hasAnyInk(panel, 0, -1, 2)).toBe(false);
  });
});

test.describe('finite sums and sequences (#363)', () => {
  test('plots a sequence as dots, traces its index n, and evaluates a finite sum', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-sequence');
    await typeRows(panel, ['seq(n^2 - 3, n, -2, 5)', 'sum(k^2, k, 1, 10)']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as seq1');
    await expect(rowResult(panel, 2)).toHaveText('= 385');
    await expect(facts(panel, 0)).toContainText('Terms for n from -2 to 5: 8 points.');
    // The terms n^2 - 3: (-2, 1), (-1, -2), (0, -3), (1, -2), (2, 1), (3, 6), (4, 13 - out of view), and nothing between them.
    for (const [x, y] of [[-2, 1], [-1, -2], [0, -3], [1, -2], [2, 1], [3, 6]] as const) {
      const [centre] = await pixelsAt(panel, [await at(panel, x, y)]);
      expect(near(centre!, BLUE, 40) || near(centre!, ORANGE, 40), `a dot at (${x}, ${y})`).toBe(true);
    }
    expect(await hasAnyInk(panel, 0.5, -3, 1), 'no line between the dots').toBe(false);
    await traceValue(panel, 'n').fill('3');
    await traceValue(panel, 'n').press('Enter');
    await expect(curveReadout(panel)).toHaveText('seq1: n = 3, term = 6.');
    const along = curveTrace(panel).getByRole('slider', { name: graphText.curveTraceSlider });
    await along.focus();
    await page.keyboard.press('Home');
    await expect(curveReadout(panel)).toHaveText('seq1: n = -2, term = 1.');
    await page.keyboard.press('End');
    await expect(curveReadout(panel)).toHaveText('seq1: n = 5, term = 22.');
    await page.keyboard.press('ArrowLeft');
    await expect(curveReadout(panel)).toHaveText('seq1: n = 4, term = 13.');
    await snap('sequence-and-sum', panel, graph(panel));
  });

  test('reads the angle unit in a sequence: sin(90n) in degrees is 1, 0, -1, 0', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-seq-degrees');
    await angleOption(panel, words.degrees).click();
    await typeRows(panel, ['seq(sin(90n), n, 1, 4)']);
    await expect(rowResult(panel, 1)).toHaveText('Graphed as seq1');
    await snap('sequence-degrees', panel, graph(panel));
    for (const [x, y] of [[1, 1], [3, -1]] as const) {
      await expect.poll(async () => { const [centre] = await pixelsAt(panel, [await at(panel, x, y)]); return near(centre!, BLUE, 40) || near(centre!, ORANGE, 40); }, `a dot at (${x}, ${y})`).toBe(true);
    }
    await traceValue(panel, 'n').fill('3');
    await traceValue(panel, 'n').press('Enter');
    await expect(curveReadout(panel)).toHaveText(/^seq1: n = 3, term = -1\.$/);
  });

  test('traces exactly what is typed: a fractional index, an index past the end and a parameter past the range are refused, not rounded or clamped', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-trace-exact');
    await typeRows(panel, ['seq(n, n, 1, 4)', '(t, t) : 0 < t <= 2']);
    const entered = async (parameter: string, value: string): Promise<void> => {
      await traceValue(panel, parameter).fill(value);
      await traceValue(panel, parameter).press('Enter');
    };
    await entered('n', '2.5');
    await expect(curveReadout(panel)).toHaveText('seq1 has no value at n = 2.5: 2.5 is not an index of this sequence, which runs from 1 to 4.');
    await expect(traceValue(panel, 'n')).toHaveValue('2.5');
    await entered('n', '5');
    await expect(curveReadout(panel)).toHaveText('seq1 has no value at n = 5: 5 is not an index of this sequence, which runs from 1 to 4.');
    await expect(traceValue(panel, 'n')).toHaveValue('5');
    await entered('n', '4');
    await expect(curveReadout(panel)).toHaveText('seq1: n = 4, term = 4.');
    await curveTrace(panel).getByLabel(graphText.curveTraceCurve, { exact: true }).selectOption({ label: 'path2' });
    // The range 0 < t <= 2 excludes 0, so the trace starts inside it.
    await expect(curveReadout(panel)).toHaveText('path2: t = 1, x = 1, y = 1.');
    await entered('t', '3');
    await expect(curveReadout(panel)).toContainText('path2 has no value at t = 3');
    await expect(traceValue(panel, 't')).toHaveValue('3');
    await entered('t', '0');
    await expect(curveReadout(panel)).toContainText('path2 has no value at t = 0');
    await entered('t', '2');
    await expect(curveReadout(panel)).toHaveText('path2: t = 2, x = 2, y = 2.');
  });

  test('writes one turn as 360 in degrees and 2pi in radians in the hint and the syntax help', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-turn');
    await typeRows(panel, ['r = 3']);
    const help = panel.locator('details.Graph__syntax');
    await help.getByText(graphText.syntaxHelp, { exact: true }).click();
    await expect(legend(panel).nth(0)).toContainText('r = 3 : 0 <= theta <= 2pi');
    await expect(help.locator('code', { hasText: 'r = 3 :' })).toHaveText('r = 3 : 0 <= theta <= 2pi');
    await angleOption(panel, words.degrees).click();
    await expect(legend(panel).nth(0)).toContainText('r = 3 : 0 <= theta <= 360');
    await expect(help.locator('code', { hasText: 'r = 3 :' })).toHaveText('r = 3 : 0 <= theta <= 360');
    await expect(help.locator('code', { hasText: '(cos(t)' })).toHaveText('(cos(t), sin(t)) : 0 <= t <= 360');
  });

  test('says which index has no term, and refuses a sum or sequence over the length limit with its count', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-limits');
    await typeRows(panel, ['seq(1/(n - 2), n, 0, 4)', 'sum(k, k, 1, 1001)', 'sum(k, k, 1, 1000)']);
    await expect(facts(panel, 0)).toContainText('It has no value at n = 2.');
    await expect(rowResult(panel, 2)).toContainText('1000');
    await expect(rowResult(panel, 2)).not.toContainText('= ');
    await expect(rowResult(panel, 3)).toHaveText('= 500500');
  });
});

test.describe('the curves the graph cannot draw, and curves too fine to follow (#363, #348)', () => {
  test('keeps a cue on the canvas for a curve too fine to draw, and the label does not claim it is drawn', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-fine');
    await typeRows(panel, ['sin(1000000x)', 'x/2']);
    await expect(facts(panel, 0)).toContainText(/Too (fine to resolve|coarse to read)|too fine/i);
    const label = await canvas(panel).getAttribute('aria-label');
    expect(label).toMatch(/^Graph of y2\. x from -10 to 10, y from -10 to 10\. Not drawn: y1 \(too fine to draw at this zoom\)\.$/);
    // On the canvas: a note in the top left, with its dashed swatch in the curve's colour and a frame round it.
    const swatch = await Promise.all(Array.from({ length: 12 }, async (_, k) => (await pixelsAt(panel, [{ x: MARGIN.left + 15 + 2 * k, y: MARGIN.top + 8 + 10 }]))[0]!));
    expect(swatch.some(pixel => tinted(pixel, BLUE) || tinted(pixel, ORANGE)), 'a coloured swatch in the note').toBe(true);
    const gaps = swatch.filter(pixel => white(pixel)).length;
    expect(gaps, 'the swatch is dashed').toBeGreaterThan(0);
    await snap('too-fine-cue', panel, graph(panel));
    // Zoomed in far enough it is drawn, and the note and the claim go.
    await panel.getByRole('button', { name: graphText.zoomIn, exact: true }).click();
    await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
  });

  test('lists the rows it refuses, each with the reason, and draws the rest', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-refusals');
    await typeRows(panel, ['{x^2 < 4: 1, 0}', '(cos(t), sin(t)) : 0 <= t', 'seq(n, n, 1, 501)', '(cos(t), sin(t)) : 3 <= t <= 1', '(t, t) : 0 <= t <= 2000000', 'x/2']);
    for (const number of [1, 2, 3, 4, 5]) await expect(rowResult(panel, number)).not.toContainText('Graphed as');
    await expect(rowResult(panel, 6)).toHaveText('Graphed as y6');
    await expect(legend(panel).nth(0)).toContainText('Not graphed. The graph marks the ends of a piece whose condition compares x with numbers');
    await expect(legend(panel).nth(1)).toContainText('Not graphed. The range of t is written with the parameter between two bounds, such as 0 <= t <= 10.');
    await expect(legend(panel).nth(2)).toContainText('A sequence can have at most 500 terms; this one has 501.');
    await expect(legend(panel).nth(3)).toContainText(/range|upward|below/i);
    await expect(legend(panel).nth(4)).toContainText(/1000000|too long|limit/i);
    await expect(canvas(panel)).toHaveAttribute('aria-label', 'Graph of y6. x from -10 to 10, y from -10 to 10.');
    await snap('unsupported-diagnostics', panel, legend(panel).nth(0));
  });
});

const range = (scope: Locator, name: string) => scope.getByRole('group', { name: `Range of ${name}` });
const parameterSlider = (scope: Locator, name: string) => slider(range(scope, name), name);
const bound = (scope: Locator, name: string, which: 'Smallest' | 'Largest' | 'Step') => range(scope, name).getByLabel(which, { exact: true });

/** What the student sees of a parameter: its row, its slider's value and its range. */
async function parameterState(panel: Locator, name: string, row: number) {
  return {
    row: await rowField(panel, row).inputValue(),
    slider: await parameterSlider(panel, name).getAttribute('aria-valuetext'),
    min: await bound(panel, name, 'Smallest').inputValue(),
    max: await bound(panel, name, 'Largest').inputValue(),
    step: await bound(panel, name, 'Step').inputValue(),
    sliderMin: await parameterSlider(panel, name).getAttribute('min'),
    sliderMax: await parameterSlider(panel, name).getAttribute('max'),
    sliderStep: await parameterSlider(panel, name).getAttribute('step')
  };
}

test.describe('a parameter moved by keyboard, with a range and step that stay (#363)', () => {
  test('moves a by one step, ten steps, and to either end of its range, rewriting its row and redrawing', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-parameter');
    await typeRows(panel, ['a = 2', 'y = a x']);
    await expect(parameters(panel).getByRole('heading', { name: graphText.parametersTitle }).or(parameters(panel).locator('legend'))).toContainText(graphText.parametersTitle);
    const thumb = parameterSlider(panel, 'a');
    await expect(thumb).toHaveAttribute('aria-valuetext', 'a = 2');
    expect(await parameterState(panel, 'a', 1)).toMatchObject({ min: '-10', max: '10', step: '0.1', sliderMin: '-10', sliderMax: '10', sliderStep: '0.1' });
    const row = rowField(panel, 1);
    await thumb.focus();
    // One step is 0.1 and is written as such, never as 2.1000000000000001; Page Up and Down are ten steps.
    await page.keyboard.press('ArrowRight');
    await expect(row).toHaveValue('a = 2.1');
    await page.keyboard.press('ArrowLeft');
    await page.keyboard.press('ArrowLeft');
    await expect(row).toHaveValue('a = 1.9');
    await page.keyboard.press('PageUp');
    await expect(row).toHaveValue('a = 2.9');
    await page.keyboard.press('Home');
    await expect(row).toHaveValue('a = -10');
    await page.keyboard.press('End');
    await expect(row).toHaveValue('a = 10');
    await page.keyboard.press('PageDown');
    await expect(row).toHaveValue('a = 9');
    await page.keyboard.press('ArrowLeft');
    await expect(row).toHaveValue('a = 8.9');
    // The line y = a x follows the row: a = 1 is y = x, through (4, 4); the exact field takes a value between steps.
    const exactField = range(panel, 'a').getByLabel('Exact value of a', { exact: true });
    await exactField.fill('1');
    await exactField.press('Enter');
    await expect(row).toHaveValue('a = 1');
    await settled(panel);
    await expect.poll(() => hasAnyInk(panel, 4, 4, 2)).toBe(true);
    expect(await hasAnyInk(panel, 4, 8, 2)).toBe(false);
    await thumb.focus();
    await page.keyboard.press('PageUp');
    await expect(row).toHaveValue('a = 2');
    await settled(panel);
    await expect.poll(() => hasAnyInk(panel, 4, 8, 2)).toBe(true);
    await snap('parameter-mid-adjustment', panel, parameters(panel));
    await expect(rowResult(panel, 1)).not.toContainText('Graphed as');
    await snap('parameter-keyboard-end', panel, parameters(panel));
  });

  test('takes a range and a step the student writes, refuses one that cannot be walked, and keeps both', async ({ page, appUrl }) => {
    const id = 'e2e-curves-range';
    let panel = await openGraphingSitting(page, appUrl, id);
    await typeRows(panel, ['a = 2', 'y = a x']);
    await bound(panel, 'a', 'Smallest').fill('0');
    await bound(panel, 'a', 'Largest').fill('5');
    await bound(panel, 'a', 'Step').fill('0.5');
    await range(panel, 'a').getByRole('button', { name: graphText.parameterApply }).click();
    await expect(range(panel, 'a').locator('.Graph__notice')).toHaveText('Range of a updated: 0 to 5 in steps of 0.5.');
    const thumb = parameterSlider(panel, 'a');
    await thumb.focus();
    await page.keyboard.press('Home');
    await expect(rowField(panel, 1)).toHaveValue('a = 0');
    await page.keyboard.press('End');
    await expect(rowField(panel, 1)).toHaveValue('a = 5');
    await page.keyboard.press('ArrowLeft');
    await expect(rowField(panel, 1)).toHaveValue('a = 4.5');
    await page.keyboard.press('PageDown');
    await expect(rowField(panel, 1)).toHaveValue('a = 0');
    // An exact value, between the steps.
    const exact = range(panel, 'a').getByLabel('Exact value of a', { exact: true });
    await exact.fill('3.25');
    await exact.press('Enter');
    await expect(rowField(panel, 1)).toHaveValue('a = 3.25');
    await exact.fill('three');
    await exact.press('Enter');
    await expect(range(panel, 'a').getByRole('alert').first()).toContainText('Enter a number for a.');
    await expect(rowField(panel, 1)).toHaveValue('a = 3.25');
    // Ranges that cannot be used: the smallest at or above the largest, a step of zero, one that makes too many positions.
    const apply = range(panel, 'a').getByRole('button', { name: graphText.parameterApply });
    const bad = async (min: string, max: string, step: string, message: string): Promise<void> => {
      await bound(panel, 'a', 'Smallest').fill(min);
      await bound(panel, 'a', 'Largest').fill(max);
      await bound(panel, 'a', 'Step').fill(step);
      await apply.click();
      await expect(range(panel, 'a').getByRole('alert').last()).toContainText(message);
    };
    await bad('6', '5', '1', 'a: the smallest value must be below the largest.');
    await bad('0', '5', '0', 'a: the step must be at least 0.000001');
    await bad('0', '20000', '0.5', 'a: the range must have at most 20000 steps.');
    await bad('0', '2000000', '1', 'a: bounds must be between -1000000 and 1000000.');
    await snap('parameter-range-errors', panel, parameters(panel));
    // None of that changed the range: the slider still walks 0 to 5 by 0.5.
    expect(await parameterState(panel, 'a', 1)).toMatchObject({ sliderMin: '0', sliderMax: '5', sliderStep: '0.5', row: 'a = 3.25' });
    // A value outside the range is said, and the slider shows the nearest end; the row is not changed.
    await rowField(panel, 1).fill('a = 8');
    await rowField(panel, 1).press('Enter');
    await expect(range(panel, 'a').getByRole('status').filter({ hasText: 'lies outside' })).toHaveText('a = 8 lies outside this range; the slider shows the nearest end.');
    await expect(rowField(panel, 1)).toHaveValue('a = 8');
    await snap('parameter-outside-range', panel, parameters(panel));
  });

  test('restores the value, the range and the step exactly after the panel is closed, a question is visited, a break is taken and the attempt is left and resumed', async ({ page, appUrl }) => {
    const id = 'e2e-curves-restore';
    let panel = await openGraphingSitting(page, appUrl, id);
    await typeRows(panel, ['a = 2', '(a cos(t), 3 sin(t))', '{x < a: x, 3}']);
    await bound(panel, 'a', 'Smallest').fill('-1.5');
    await bound(panel, 'a', 'Largest').fill('7.5');
    await bound(panel, 'a', 'Step').fill('0.25');
    await range(panel, 'a').getByRole('button', { name: graphText.parameterApply }).click();
    await parameterSlider(panel, 'a').focus();
    for (let step = 0; step < 5; step += 1) await page.keyboard.press('ArrowRight');
    await expect(rowField(panel, 1)).toHaveValue('a = 3.25');
    await settled(panel);
    await traceValue(panel, 't').fill('1');
    await traceValue(panel, 't').press('Enter');
    const capture = async () => ({
      parameter: await parameterState(panel, 'a', 1),
      rows: await Promise.all([1, 2, 3].map(number => rowField(panel, number).inputValue())),
      legend: await legend(panel).allTextContents()
    });
    const kept = await capture();
    expect(kept.parameter).toMatchObject({ row: 'a = 3.25', min: '-1.5', max: '7.5', step: '0.25', sliderMin: '-1.5', sliderMax: '7.5', sliderStep: '0.25' });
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
    // And it still walks: one step from the restored value.
    await parameterSlider(panel, 'a').focus();
    await page.keyboard.press('ArrowRight');
    await expect(rowField(panel, 1)).toHaveValue('a = 3.5');
  });
});

test.describe('the curves on the graph lab, two attempts', () => {
  test.use({ viewport: { width: 1000, height: 900 } });
  test('keeps each attempt\'s parameter, range and curves apart: editing one never changes the other', async ({ page, appUrl }) => {
    await page.goto(new URL('gallery-graph.html?preset=parametric', appUrl).href);
    const scope = page.locator('body');
    await settled(scope);
    const first = await page.locator('#graph-lab-stored').innerText();
    expect(JSON.parse(first).expressions.map((row: { text: string }) => row.text)).toEqual(['a = 4', '(a cos(t), 3 sin(t))', '(t, 1/t) : -2 <= t <= 2']);
    await expect(facts(scope, 1)).toContainText('Drawn for t from 0 (included) to 6.28319 (included).');
    await page.getByRole('button', { name: 'Attempt 2', exact: true }).click();
    await settled(scope);
    // Attempt 2 starts from the preset, and the student changes the range and the value there.
    await expect(page.getByLabel('Row 1', { exact: true })).toHaveValue('a = 4');
    await bound(scope, 'a', 'Smallest').fill('0');
    await bound(scope, 'a', 'Largest').fill('6');
    await bound(scope, 'a', 'Step').fill('0.5');
    await range(scope, 'a').getByRole('button', { name: graphText.parameterApply }).click();
    await parameterSlider(scope, 'a').focus();
    await page.keyboard.press('End');
    await expect(page.getByLabel('Row 1', { exact: true })).toHaveValue('a = 6');
    await settled(scope);
    const second = await page.locator('#graph-lab-stored').innerText();
    expect(JSON.parse(second).tables.at(-1)).toEqual({ kind: 'parameters', list: [{ name: 'a', min: 0, max: 6, step: 0.5 }] });
    await page.getByRole('button', { name: 'Attempt 1', exact: true }).click();
    await settled(scope);
    expect(await page.locator('#graph-lab-stored').innerText(), 'attempt 1 unchanged').toBe(first);
    await expect(page.getByLabel('Row 1', { exact: true })).toHaveValue('a = 4');
    expect(await parameterSlider(scope, 'a').getAttribute('max')).toBe('10');
    await page.getByRole('button', { name: 'Close calculator', exact: true }).click();
    await page.getByRole('button', { name: 'Reopen calculator', exact: true }).click();
    await settled(scope);
    expect(await page.locator('#graph-lab-stored').innerText(), 'reopened').toBe(first);
    await page.getByRole('button', { name: 'Attempt 2', exact: true }).click();
    await settled(scope);
    expect(await page.locator('#graph-lab-stored').innerText(), 'attempt 2 kept').toBe(second);
    expect(await parameterSlider(scope, 'a').getAttribute('max')).toBe('6');
  });
});

const CURVE_ROWS = ['a = 2', 'y = a x', '(a cos(t), 3 sin(t))', '{x < a: x, 3}'] as const;

test.describe('every control of the curves is reachable, in order, and large enough (#363)', () => {
  test('visits the parameter, the trace of the curve and the graph\'s other controls once each, in reading order', async ({ page, appUrl }) => {
    const panel = await openGraphingSitting(page, appUrl, 'e2e-curves-focus');
    await typeRows(panel, CURVE_ROWS);
    await canvas(panel).focus();
    const names: string[] = [];
    for (let step = 0; step < 18; step += 1) {
      await page.keyboard.press('Tab');
      names.push(await page.evaluate(() => {
        const element = document.activeElement as HTMLElement | null;
        if (!element) return 'none';
        const labelled = element.getAttribute('aria-label') ?? (element as HTMLInputElement).labels?.[0]?.textContent?.trim() ?? element.textContent?.trim() ?? '';
        return `${element.tagName.toLowerCase()}:${labelled.slice(0, 40)}`;
      }));
    }
    expect(names).toEqual([
      'input:Value of a: 2', 'input:Exact value of a', 'input:Smallest', 'input:Largest', 'input:Step', 'button:Apply range',
      'select:Function', 'input:Trace position', 'input:x', 'button:Previous root', 'button:Next root',
      'input:Position along the range', 'input:Value of t',
      'select:Show', 'ul:Points found', 'input:x min', 'input:x max', 'input:y min'
    ]);
  });
});

/**
 * Below 960 x 540 the sitting's frame keeps that size and scrolls as a whole (ADR 0001 section 13), the calculator panel with it;
 * the page itself never scrolls sideways. Every control of the parameter and of the trace of a curve can be scrolled into the
 * window and is at least 24 px each way, and the legend, with its facts for the ends of pieces, the path and the sequence, fits.
 */
async function expectUsable(page: Page, panel: Locator, width: number, name: string): Promise<void> {
  await typeRows(panel, [...CURVE_ROWS, 'seq(n^2 - 3, n, -2, 5)']);
  await expectNoHorizontalOverflow(page);
  for (const index of [0, 1, 2, 3]) {
    const part = legend(panel).nth(index);
    await part.scrollIntoViewIfNeeded();
    const box = (await part.boundingBox())!;
    expect(Math.min(box.x + box.width, width) - Math.max(box.x, 0), `legend ${index} in the window`).toBeGreaterThanOrEqual(Math.min(box.width, width) - 1);
  }
  const controls = [
    ...await parameters(panel).locator('input, button').all(), ...await curveTrace(panel).locator('input, select').all(), canvas(panel),
    panel.getByLabel(graphText.traceFunction, { exact: true })
  ];
  expect(controls.length).toBeGreaterThanOrEqual(11);
  for (const control of controls) {
    await control.scrollIntoViewIfNeeded();
    const box = (await control.boundingBox())!;
    expect(Math.min(box.x + box.width, width) - Math.max(box.x, 0), 'width in the window').toBeGreaterThanOrEqual(Math.min(box.width, width) - 1);
    expect(box.height, 'height').toBeGreaterThanOrEqual(24);
    expect(box.width, 'width').toBeGreaterThanOrEqual(24);
  }
  await parameterSlider(panel, 'a').focus();
  await page.keyboard.press('ArrowRight');
  await expect(rowField(panel, 1)).toHaveValue('a = 2.1');
  await expect(curveReadout(panel)).toContainText('path');
  await expectNoHorizontalOverflow(page);
  await snap(name, page, graph(panel));
  await snap(`${name}-parameter`, page, parameters(panel));
}

test.describe('the curves at 320 CSS pixels wide', () => {
  test.use({ viewport: { width: 320, height: 640 } });
  test('keeps the parameter, the trace of a curve and the legend in view and usable', async ({ page, appUrl }) => {
    await expectUsable(page, await openGraphingSitting(page, appUrl, 'e2e-curves-320'), 320, 'narrow-320');
  });
});

test.describe('the curves at 200% zoom (a 1280 pixel window at 640 CSS pixels)', () => {
  test.use({ viewport: { width: 640, height: 400 }, deviceScaleFactor: 2 });
  test('keeps the parameter, the trace of a curve and the legend in view and usable', async ({ page, appUrl }) => {
    expect(await page.evaluate(() => window.devicePixelRatio)).toBe(2);
    await expectUsable(page, await openGraphingSitting(page, appUrl, 'e2e-curves-200'), 640, 'zoom-200');
  });
});

test.describe('a Cybersecurity sitting with no calculator is unchanged (#363)', () => {
  test('opens the seeded sitting as before: no Calculator tool, no curve controls, its question and navigation', async ({ page, appUrl }) => {
    await seedSitting(page, sittingRecord({ id: 'e2e-curves-unchanged' }));
    await page.goto(appUrl);
    await resumeFromHome(page, 'e2e-curves-unchanged');
    await expect(page.locator('.ExamFrame')).toBeVisible();
    await expect(page.getByRole('button', { name: words.calculator, exact: true })).toHaveCount(0);
    await expect(page.locator('.Graph')).toHaveCount(0);
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 1');
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
    await page.getByRole('button', { name: text.back, exact: true }).click();
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 1');
    await snap('cybersecurity-unchanged', page);
  });
});
