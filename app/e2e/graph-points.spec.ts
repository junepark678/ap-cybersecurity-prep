import { mkdirSync } from 'node:fs';
import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { build, type Plugin } from 'esbuild';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow } from './harness.ts';
import { appRoot } from './support/paths.ts';
import { resumeFromHome, seedSitting, sittingRecord } from './support/sitting.ts';
import { calculatorText as words, ct } from '../src/text/calculator.ts';
import { text } from '../src/text/catalogue.ts';
import { graphText } from '../src/text/graph.ts';

/**
 * Point discovery (#349) in the production calculator tool, inside a sitting (G5 of #348). The app is the shipped
 * `src/main.tsx`, built here with one change: the module's tools say `graphing` where every package today says `off`
 * (screens/frame/tools.ts; no exam package runs a calculator module yet, #339 and #341 bring them). Everything else, the
 * sitting, the frame's Calculator tool, its panel, the workspace and its graph, is the real code: what the student sees.
 * Each test seeds the same Cybersecurity sitting from an empty profile, so the data is the same on every run. Set
 * `APCY_POINTS_SHOTS` to a directory to keep a screenshot of every state.
 */
test.use({ deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const ID = 'e2e-points';
const SHOTS = process.env.APCY_POINTS_SHOTS;

/** The module's tools, as a calculator module would give them: the one change to the shipped app. */
const graphingModule: Plugin = {
  name: 'graphing-module',
  setup(builder) {
    builder.onLoad({ filter: /[\\/]src[\\/]screens[\\/]frame[\\/]tools\.ts$/ }, async args => {
      const source = await readFile(args.path, 'utf8');
      const patched = source.replace('return LEGACY_TOOLS;',
        "return Object.freeze({ calculator: Object.freeze({ mode: 'graphing', onEnter: 'keep' }), reference: false }) as ModuleTools;");
      if (patched === source) throw new Error('screens/frame/tools.ts no longer returns LEGACY_TOOLS: update this harness');
      return { contents: patched, loader: 'ts' };
    });
  }
};

let bundle: Promise<string> | null = null;
const appScript = (): Promise<string> => (bundle ??= build({
  entryPoints: [join(appRoot, 'src', 'main.tsx')], bundle: true, write: false, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
  // The page loads the built dist/app.css; fonts are its business.
  loader: { '.css': 'empty' }, external: ['fonts/*'], define: { __APCY_RELEASE__: 'false' }, plugins: [graphingModule]
}).then(result => result.outputFiles[0]!.text));

/** Opens the seeded sitting from Home in the app with a graphing module, and the Calculator panel in it. */
async function openSitting(page: Page, appUrl: string): Promise<Locator> {
  const script = await appScript();
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script }));
  await seedSitting(page, sittingRecord({ id: ID }));
  await page.goto(appUrl);
  await resumeFromHome(page, ID);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return openCalculator(page);
}

async function openCalculator(page: Page): Promise<Locator> {
  await page.getByRole('button', { name: words.calculator, exact: true }).click();
  const panel = page.getByRole('dialog', { name: words.calculator });
  await expect(panel).toBeVisible();
  // A graphing module: the workspace opens in graphing mode, with the graph above the rows.
  await expect(panel.locator('.Calc')).toHaveAttribute('data-mode', 'graphing');
  return panel;
}

const field = (scope: Locator, number: number) => scope.getByRole('textbox', { name: ct('expressionLabel', { number }), exact: true });
const points = (scope: Locator) => scope.getByRole('listbox', { name: graphText.pointsList });
const chosen = (scope: Locator) => points(scope).locator('[role="option"][aria-selected="true"]');
const readout = (scope: Locator) => scope.locator('.Graph__readout');
const pointsStatus = (scope: Locator) => scope.locator('.Graph__pointsStatus');
const viewSummary = (scope: Locator) => scope.locator('.Graph__view');
const canvas = (scope: Locator) => scope.locator('canvas.Graph__canvas');

/** Two equations, y = x^2 - 2 and y = x: typed as the student would, each committed with Enter. */
async function typeRows(panel: Locator): Promise<void> {
  await field(panel, 1).fill('x^2-2');
  await field(panel, 1).press('Enter');
  await field(panel, 2).fill('x');
  await field(panel, 2).press('Enter');
  await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
  await expect(pointsStatus(panel)).toHaveText('6 points found.');
}

/** A screenshot of `target`, or of the page, with `show` first scrolled into view inside the panel. */
async function snap(page: Page, name: string, target?: Locator, show?: Locator): Promise<void> {
  if (!SHOTS) return;
  mkdirSync(SHOTS, { recursive: true });
  const path = join(SHOTS, `${test.info().project.name}-${name}.png`);
  if (show) await show.scrollIntoViewIfNeeded();
  if (target) await target.screenshot({ path, animations: 'disabled' });
  else await page.screenshot({ path, animations: 'disabled' });
}

const POINT_LIST = [
  'Root of y1(-1.41421356237, 0)',
  'Intersection of y1 and y2(-1, -1)',
  'Root of y2(0, 0)',
  'Minimum of y1(0, -2)',
  'Root of y1(1.41421356237, 0)',
  'Intersection of y1 and y2(2, 2)'
];

test.describe('points in the calculator tool of a sitting (#349)', () => {
  test.use({ viewport: { width: 1280, height: 900 } });

  test('finds the roots, intersections and the minimum of two equations, and the student chooses each by keyboard', async ({ page, appUrl }) => {
    const panel = await openSitting(page, appUrl);
    await typeRows(panel);
    await expect(points(panel).getByRole('option')).toHaveText(POINT_LIST);
    await snap(page, 'points-listed', panel, panel.locator('.Graph__points'));
    await snap(page, 'points-listed-graph', canvas(panel));

    // Into the list from the filter by Tab, as the focus order has it; Down chooses the first point.
    await panel.getByLabel(graphText.pointsShow, { exact: true }).focus();
    await page.keyboard.press('Tab');
    await expect(points(panel)).toBeFocused();
    await page.keyboard.press('ArrowDown');
    await expect(chosen(panel)).toHaveText(POINT_LIST[0]!);
    await expect(readout(panel)).toHaveText('Root of y1: x = -1.41421356237, y = 0.');
    await expect(points(panel)).toHaveAttribute('aria-activedescendant', /.+/);
    await snap(page, 'root-chosen', panel);
    await snap(page, 'root-chosen-graph', canvas(panel));

    // Solving x^2 - 2 = x graphically: the intersection, by keyboard.
    await page.keyboard.press('ArrowDown');
    await expect(chosen(panel)).toHaveText(POINT_LIST[1]!);
    await expect(readout(panel)).toHaveText('Intersection of y1 and y2: x = -1, y = -1.');
    await snap(page, 'intersection-chosen', panel);
    await snap(page, 'intersection-chosen-graph', canvas(panel));

    await page.keyboard.press('ArrowDown');
    await expect(readout(panel)).toHaveText('Root of y2: x = 0, y = 0.');
    await page.keyboard.press('ArrowDown');
    await expect(readout(panel)).toHaveText('Minimum of y1: x = 0, y = -2.');
    // The trace follows the choice: its function and its x.
    await expect(panel.getByLabel(graphText.traceFunction, { exact: true })).toHaveValue(/.+/);
    await expect(panel.locator('.Graph__trace input[type="text"]')).toHaveValue('0');
    await snap(page, 'minimum-chosen', panel);
    await snap(page, 'minimum-chosen-graph', canvas(panel));

    await page.keyboard.press('End');
    await expect(readout(panel)).toHaveText('Intersection of y1 and y2: x = 2, y = 2.');
    await page.keyboard.press('Home');
    await expect(chosen(panel)).toHaveText(POINT_LIST[0]!);

    // Only the maxima and minima, then only the intersections.
    await panel.getByLabel(graphText.pointsShow, { exact: true }).selectOption('extrema');
    await expect(points(panel).getByRole('option')).toHaveText(['Minimum of y1(0, -2)']);
    await panel.getByLabel(graphText.pointsShow, { exact: true }).selectOption('intersections');
    await expect(points(panel).getByRole('option')).toHaveText([POINT_LIST[1]!, POINT_LIST[5]!]);
    await snap(page, 'filter-intersections', panel);
  });

  test('chooses a point by pointer on its marker, and says in words what it cannot list', async ({ page, appUrl }) => {
    const panel = await openSitting(page, appUrl);
    await typeRows(panel);
    // The marker of (2, 2): the plot area starts 60 px from the left and 14 px from the top of the canvas (draw.ts MARGINS).
    const box = (await canvas(panel).boundingBox())!;
    const plot = { left: 60, top: 14, width: box.width - 60 - 18, height: box.height - 14 - 34 };
    await canvas(panel).click({ position: { x: plot.left + (2 + 10) / 20 * plot.width + 3, y: plot.top + (10 - 2) / 20 * plot.height - 2 } });
    await expect(chosen(panel)).toHaveText(POINT_LIST[5]!);
    await expect(readout(panel)).toHaveText('Intersection of y1 and y2: x = 2, y = 2.');
    await snap(page, 'pointer-chosen', panel);
    await snap(page, 'pointer-chosen-graph', canvas(panel));

    // A malformed row: a diagnostic in words, and no point of it, nor any intersection with it.
    await field(panel, 2).fill('2x+');
    await field(panel, 2).press('Enter');
    await expect(pointsStatus(panel)).toHaveText('3 points found.');
    await expect(points(panel).getByRole('option')).toHaveText([POINT_LIST[0]!, POINT_LIST[3]!, POINT_LIST[4]!]);
    await expect(panel.locator('.Graph__notes li')).toHaveText([/^y2 has no points listed: /]);
    await snap(page, 'malformed-row', panel);
    await snap(page, 'malformed-row-note', panel, panel.locator('.Graph__notes'));

    // Poles and jumps are not roots: 1/x and abs(x)/x have none. They meet where 1/x = 1 and where 1/x = -1.
    await field(panel, 1).fill('1/x');
    await field(panel, 2).fill('abs(x)/x');
    await field(panel, 2).press('Enter');
    await expect(points(panel).getByRole('option')).toHaveText(['Intersection of y1 and y2(-1, -1)', 'Intersection of y1 and y2(1, 1)']);
    await expect(panel.locator('.Graph__notes')).toHaveCount(0);
    await snap(page, 'poles-and-jumps', panel, panel.locator('.Graph__points'));
    await snap(page, 'poles-and-jumps-graph', canvas(panel));
  });

  test('steps through the roots the list shows, and says a hole and two close roots right, at the calculator\'s own size (review round 1)', async ({ page, appUrl }) => {
    const panel = await openSitting(page, appUrl);
    // Two roots a thousandth apart: the list, the legend and the root buttons give both.
    await field(panel, 1).fill('(x-1)(x-1.001)');
    await field(panel, 1).press('Enter');
    await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
    await expect(pointsStatus(panel)).toHaveText('3 points found.');
    await expect(points(panel).getByRole('option')).toHaveText(['Root of y1(1, 0)', 'Minimum of y1(1.0005, -2.5e-7)', 'Root of y1(1.001, 0)']);
    await expect(panel.locator('.Graph__facts')).toContainText('Roots at x = 1, 1.001.');
    await points(panel).focus();
    await page.keyboard.press('End');
    await expect(readout(panel)).toHaveText('Root of y1: x = 1.001, y = 0.');
    await panel.getByRole('button', { name: graphText.tracePrevious, exact: true }).click();
    await expect(readout(panel)).toHaveText('Root of y1: x = 1, y = 0.');
    await expect(chosen(panel)).toHaveText('Root of y1(1, 0)');
    await panel.getByRole('button', { name: graphText.tracePrevious, exact: true }).click();
    await expect(readout(panel)).toHaveText(graphText.traceNoRoot);
    await snap(page, 'close-roots-stepped', panel);

    // A hole is not a root, and two roots a fiftieth apart are both listed.
    await field(panel, 1).fill('(x^2-1)/(x-1)-2');
    await field(panel, 2).fill('x^2-0.0001');
    await field(panel, 2).press('Enter');
    await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
    await expect(points(panel).getByRole('option')).toHaveText(['Root of y2(-0.01, 0)', 'Minimum of y2(0, -0.0001)', 'Root of y2(0.01, 0)']);
    await expect(panel.locator('.Graph__notes li')).toContainText(['y1 is not defined at x = 1, so the point its graph approaches there is not listed.']);
    await snap(page, 'hole-and-close-roots', panel, panel.locator('.Graph__points'));
    await snap(page, 'hole-and-close-roots-graph', canvas(panel));

    // Stretches end where they really do, not where samples fell.
    await field(panel, 1).fill('floor(x)/100');
    await field(panel, 2).fill('max(1,x^2)');
    await field(panel, 2).press('Enter');
    await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
    await expect(panel.locator('.Graph__notes li')).toHaveText([
      'y1 is zero from x = 0 to 1: every x there is a root, so no single root is listed.',
      'y2 is level at its lowest, y = 1, from x = -1 to 1, so no single minimum is listed.'
    ]);
    await snap(page, 'stretch-ends', panel, panel.locator('.Graph__notes'));

    // Where a domain starts on the axis, and on the line: a root and endpoint, and an intersection.
    await field(panel, 1).fill('sqrt(x-1)');
    await field(panel, 2).fill('x-1');
    await field(panel, 2).press('Enter');
    await expect(canvas(panel)).toHaveAttribute('data-render', 'done');
    await expect(points(panel).getByRole('option')).toHaveText([
      'Root and endpoint of y1(1, 0)', 'Root of y2(1, 0)', 'Intersection of y1 and y2(1, 0)', 'Intersection of y1 and y2(2, 1)'
    ]);
    await snap(page, 'endpoint-roots', panel, panel.locator('.Graph__points'));
    await snap(page, 'endpoint-roots-graph', canvas(panel));
  });

  test('keeps the plot when the panel is closed, the question changes, a break is taken, and the attempt is left and resumed', async ({ page, appUrl }) => {
    let panel = await openSitting(page, appUrl);
    await typeRows(panel);
    await panel.getByRole('button', { name: graphText.zoomIn, exact: true }).click();
    await expect(viewSummary(panel)).toContainText('x from -6.66667 to 6.66667');
    await expect(pointsStatus(panel)).toHaveText('6 points found.');
    const keptView = await viewSummary(panel).textContent();
    const expectKept = async (where: string): Promise<void> => {
      await expect(field(panel, 1), where).toHaveValue('x^2-2');
      await expect(field(panel, 2), where).toHaveValue('x');
      await expect(viewSummary(panel), where).toHaveText(keptView!);
      await expect(points(panel).getByRole('option'), where).toHaveText(POINT_LIST);
    };

    // Closing and opening the panel again.
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    panel = await openCalculator(page);
    await expectKept('closed and opened');

    // Another question and back.
    await page.getByRole('button', { name: text.next, exact: true }).click();
    await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
    await expectKept('on question 2');
    await page.getByRole('button', { name: text.back, exact: true }).click();

    // An unscheduled break closes the panel; after it, the same plot.
    await page.locator('.ExamFrame__tool--more .ToolButton').click();
    await page.getByRole('menuitem', { name: text.moreUnscheduledBreak, exact: true }).click();
    const pause = page.getByRole('dialog', { name: text.ubkTitle });
    await pause.getByRole('checkbox', { name: text.ubkAcknowledge }).check();
    await pause.getByRole('button', { name: text.ubkConfirm }).click();
    await expect(page.getByRole('dialog', { name: words.calculator })).toHaveCount(0);
    await page.getByRole('button', { name: text.breakResume, exact: true }).click();
    panel = await openCalculator(page);
    await expectKept('after the break');

    // Exit to Home and Resume: the same window keeps the attempt's calculator.
    await page.locator('.ExamFrame__tool--more .ToolButton').click();
    await page.getByRole('menuitem', { name: text.moreExit, exact: true }).click();
    const exit = page.getByRole('dialog', { name: text.exitTitle });
    await exit.getByRole('checkbox', { name: text.exitAcknowledge }).check();
    await exit.getByRole('button', { name: text.moreExit }).click();
    await expect(page.locator('.ExamFrame')).toHaveCount(0);
    await resumeFromHome(page, ID);
    panel = await openCalculator(page);
    await expectKept('left and resumed');
    await snap(page, 'resumed', panel, panel.locator('.Graph__points'));
    await snap(page, 'resumed-graph', canvas(panel));
  });

  test('visits the points controls once each, in reading order, between the trace and the bounds', async ({ page, appUrl }) => {
    const panel = await openSitting(page, appUrl);
    await typeRows(panel);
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
    // A visible focus ring on the list.
    await points(panel).focus();
    await page.keyboard.press('ArrowDown');
    expect(await points(panel).evaluate(element => getComputedStyle(element).outlineStyle)).toBe('solid');
    await snap(page, 'list-focused', points(panel));
  });
});

/**
 * Below 960 x 540 the sitting's frame keeps that size and scrolls as a whole (ADR 0001 section 13), the calculator panel
 * with it; the page itself never scrolls sideways. Every points control can be scrolled into the window, filling it when
 * it is wider, and is at least 24 px each way; choosing by keyboard still works there.
 */
async function expectUsablePoints(page: Page, panel: Locator, width: number, name: string): Promise<void> {
  await typeRows(panel);
  await expectNoHorizontalOverflow(page);
  const filter = panel.getByLabel(graphText.pointsShow, { exact: true });
  for (const control of [filter, points(panel), ...await points(panel).getByRole('option').all()]) {
    await control.scrollIntoViewIfNeeded();
    const box = (await control.boundingBox())!;
    const shown = Math.min(box.x + box.width, width) - Math.max(box.x, 0);
    expect(shown, 'width in the window').toBeGreaterThanOrEqual(Math.min(box.width, width) - 1);
    expect(box.height, 'height').toBeGreaterThanOrEqual(24);
    expect(box.width, 'width').toBeGreaterThanOrEqual(24);
  }
  await points(panel).focus();
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await expect(readout(panel)).toHaveText('Intersection of y1 and y2: x = -1, y = -1.');
  await expectNoHorizontalOverflow(page);
  await snap(page, name, panel.locator('.Graph__points'));
  await snap(page, `${name}-window`);
}

test.describe('points at 320 CSS pixels wide', () => {
  test.use({ viewport: { width: 320, height: 640 } });
  test('keeps the filter, the list and every point in view and usable', async ({ page, appUrl }) => {
    await expectUsablePoints(page, await openSitting(page, appUrl), 320, 'narrow-320');
  });
});

test.describe('points at 200% zoom (a 1280 pixel window at 640 CSS pixels)', () => {
  test.use({ viewport: { width: 640, height: 400 }, deviceScaleFactor: 2 });
  test('keeps the filter, the list and every point in view and usable', async ({ page, appUrl }) => {
    expect(await page.evaluate(() => window.devicePixelRatio)).toBe(2);
    await expectUsablePoints(page, await openSitting(page, appUrl), 640, 'zoom-200');
  });
});
