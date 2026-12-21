import { copyFileSync, mkdirSync } from 'node:fs';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { text } from '../src/text/catalogue.ts';
import { mathText } from '../src/text/math.ts';
import { expect, test } from './fixtures.ts';
import {
  beginPlan, confirmEnd, endSection, openReview, planCard, planEntry, promptPane, routePlans, startSection, type PlanEntry,
} from './support/plan-flow.ts';

/**
 * v2 figure blocks (#448, ADR 0008) in the built app over HTTP, in Chromium and WebKit. The form is the compiled
 * fixture fx-figure: a single graph with a caption, a four-panel figure lettered A to D whose choices read "Graph A",
 * a two-panel data graphic in a passage beside its question (#373), and a handwritten question with a small sign chart
 * in its passage and a graph in a written part, all our own synthetic drawings.
 * Each figure is an image of the package's own file, with its long description in a disclosure closed until opened;
 * one that cannot be shown leaves a box with its alt text; none of it is text a highlight can take. Each state is
 * captured; with APCY_SHOTS_448 set, the captures are also copied there, one folder per engine.
 */
test.use({ viewport: { width: 1280, height: 800 }, deviceScaleFactor: 1, timezoneId: 'UTC', locale: 'en-US' });

const TITLE = 'Synthetic Figures';
const ALT = {
  single: 'Graph of y = f(x): five marked points joined by straight segments, for x from 0 to 6.',
  panels: 'Four graphs lettered A to D in a two-by-two grid, each showing one curve.',
  data: 'Two panels: a bar graph of weekly visitors and a line graph of average visit length, for weeks 1 to 4.',
  part: 'Graph of the velocity v(t) for t from 0 to 8 seconds: four marked points joined by straight segments.',
  chart: 'Sign chart of v(t) on a number line from 0 to 8: plus from 0 to 7 and minus from 7 to 8.',
} as const;
/** Each figure file's own width and height, in CSS pixels. */
const SIZE = { single: [360, 320], panels: [480, 380], data: [600, 270], part: [400, 312], chart: [160, 64] } as const;
const itemId = (number: number) => number <= 3 ? `fx-figure-m1-q0${number}` : 'fx-figure-m2-q01';

let entry: PlanEntry;
test.beforeAll(async () => { entry = await planEntry('fx-figure'); });

async function open(page: Page, appUrl: string) {
  const requests = await routePlans(page, [entry]);
  await page.goto(appUrl);
  await expect(planCard(page, TITLE)).toBeVisible();
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  return requests;
}

/** Begin untimed: the first section's first prompt opens. */
async function begin(page: Page) {
  await beginPlan(page, TITLE);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(1));
}

/** Copy a capture into the evidence folder named by APCY_SHOTS_448, under the engine's name. */
function keep(path: string, engine: string) {
  const root = process.env.APCY_SHOTS_448;
  if (!root) return;
  const folder = join(root, engine);
  mkdirSync(folder, { recursive: true });
  copyFileSync(path, join(folder, path.split('/').pop()!));
}

async function next(page: Page, number: number) {
  await page.getByRole('button', { name: text.next, exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(number));
}

const figureIn = (scope: Locator) => scope.locator('[data-apcy-figure]');
/** The passage drawn beside the open prompt's question pane (#373); the third prompt's data graphic is in it. */
const passagePane = (page: Page) => page.locator('.PlanPassage');
/** Where a prompt's figure is: the data graphic in the passage, the rest in the question pane. */
const figureOf = (page: Page, number: number) => figureIn(number === 3 ? passagePane(page) : promptPane(page));
const description = (figure: Locator) => figure.locator('details');
const summary = (figure: Locator) => figure.getByText(mathText.figureDescription, { exact: true });

/** The figure's image is drawn: decoded at its file's size, and as wide as its file or its column, whichever is less. */
async function expectDrawn(figure: Locator, name: keyof typeof ALT) {
  const image = figure.getByRole('img', { name: ALT[name], exact: true });
  await expect(image).toBeVisible();
  await expect.poll(() => image.evaluate((element: HTMLImageElement) => element.complete && element.naturalWidth)).toBe(SIZE[name][0]);
  const [width, height] = SIZE[name];
  const { drawn, tall, column } = await image.evaluate((element: HTMLImageElement) => ({
    drawn: element.getBoundingClientRect().width, tall: element.getBoundingClientRect().height,
    column: element.parentElement!.clientWidth - parseFloat(getComputedStyle(element.parentElement!).paddingLeft) * 2,
  }));
  expect(drawn).toBeCloseTo(Math.min(width, Math.max(column, 240)), 0);
  // The aspect is kept.
  expect(tall / drawn).toBeCloseTo(height / width, 2);
  return image;
}

test('each figure of a section is drawn with its caption, and its description opens from the keyboard', async ({ page, appUrl, shot, browserName }) => {
  const requests = await open(page, appUrl);
  await begin(page);
  const single = figureIn(promptPane(page));
  await expectDrawn(single, 'single');
  await expect(single.locator('figcaption')).toHaveText('Figure 1. The graph of f');
  await expect(description(single)).not.toHaveAttribute('open');
  await expect(description(single).locator('p').first()).toBeHidden();
  keep(await shot('single-closed', promptPane(page)), browserName);

  // The disclosure is in the tab order after Mark for Review, and Enter opens it.
  await page.getByRole('button', { name: text.markForReview }).focus();
  for (let step = 0; step < 6 && !(await summary(single).evaluate(element => element === document.activeElement)); step++)
    await page.keyboard.press('Tab');
  await expect(summary(single)).toBeFocused();
  await page.keyboard.press('Enter');
  await expect(description(single)).toHaveAttribute('open', '');
  await expect(description(single).locator('p')).toHaveCount(2);
  await expect(description(single).locator('p').first()).toBeVisible();
  await expect(description(single).locator('p').first()).toHaveText(/^Axes with x from 0 to 6 and y from −2 to 4/);
  keep(await shot('single-description-open', promptPane(page)), browserName);
  await page.keyboard.press('Space');
  await expect(description(single)).not.toHaveAttribute('open');

  await next(page, 2);
  const panels = figureIn(promptPane(page));
  await expectDrawn(panels, 'panels');
  await expect(panels.locator('figcaption')).toHaveCount(0);
  // The next prompt's description starts closed.
  await expect(description(panels)).not.toHaveAttribute('open');
  await expect(promptPane(page).getByRole('radio')).toHaveText(['Graph A', 'Graph B', 'Graph C', 'Graph D'].map(name => new RegExp(name)));
  keep(await shot('four-panel', promptPane(page)), browserName);

  // A figure in a passage (#373) is drawn in the passage pane, beside the question, as it is in a stem.
  await next(page, 3);
  await expect(passagePane(page)).toHaveAttribute('data-passage', itemId(3));
  await expect(figureIn(promptPane(page))).toHaveCount(0);
  const data = figureOf(page, 3);
  await expectDrawn(data, 'data');
  await expect(data.locator('figcaption')).toHaveText('Visitors to a small museum and their average visit length (synthetic data)');
  await summary(data).click();
  await expect(description(data).locator('p').first()).toHaveText(/^Panel 1, Visitors/);
  keep(await shot('data-two-panel', 'viewport'), browserName);

  // Only the plan, the open section's questions and the figures drawn load: no answers.
  expect(requests).toEqual(['fx-figure/plan.js', 'fx-figure/questions/m1.js', 'fx-figure/figures/graph-single.svg',
    'fx-figure/figures/graph-panels.svg', 'fx-figure/figures/data-two-panel.svg']);
});

test('a figure in a written part, an included prompt\'s figure and a prompt reopened from review are all drawn', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  await begin(page);
  // Reopened from the review page.
  await openReview(page);
  await page.locator('.ReviewCard').getByRole('button', { name: /^Question 2, / }).press('Enter');
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(2));
  await expectDrawn(figureIn(promptPane(page)), 'panels');
  keep(await shot('review-reopened', 'viewport'), browserName);

  await openReview(page);
  await confirmEnd(page);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(4));
  // The written question's passage (#373) holds a small figure, drawn at its own size beside the question.
  await expect(passagePane(page)).toHaveAttribute('data-passage', itemId(4));
  await expectDrawn(figureIn(passagePane(page)), 'chart');
  const part = page.locator('.PaperPart[data-part="a"]');
  const velocity = figureIn(part);
  await expectDrawn(velocity, 'part');
  await summary(velocity).click();
  await expect(description(velocity).locator('p').first()).toBeVisible();
  keep(await shot('written-part', part), browserName);

  await page.getByRole('button', { name: text.next, exact: true }).press('Enter');
  await expect(promptPane(page)).toHaveAccessibleName('Earlier prompt 1 from Section 1');
  await expectDrawn(figureIn(promptPane(page)), 'single');
  await figureIn(promptPane(page)).scrollIntoViewIfNeeded();
  keep(await shot('included-prompt', 'viewport'), browserName);
});

test('the results draw the written question\'s passage and part figures for marking, its highlight painted to read', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  await begin(page);
  await endSection(page);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(4));
  // Highlight "sign chart" in the passage's paragraph while sitting (ADR 0007).
  const surface = `P:${itemId(4)}:passage`;
  await page.evaluate(surface => {
    const words = document.querySelector(`[data-apcy-annotations="${surface}"] [data-apcy-block="0"] .Blocks__text`)!.firstChild as Text;
    const range = document.createRange();
    range.setStart(words, 2);
    range.setEnd(words, 12);
    getSelection()!.removeAllRanges();
    getSelection()!.addRange(range);
  }, surface);
  await page.getByRole('button', { name: text.annotate, exact: true }).click();
  await expect(page.locator('.AnnotationSheet')).toBeVisible();
  await page.getByRole('button', { name: text.save, exact: true }).click();
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  await endSection(page);
  await expect(page.getByRole('heading', { name: 'Practice exam complete' })).toBeFocused();
  await page.getByRole('tab', { name: 'Mark written questions', exact: true }).click();
  const mark = page.locator('.PlanMark').first();

  // The passage comes first, as in the question review, with its figure and the figure's description.
  const passage = mark.locator('.PlanMark__passage');
  await expect(passage.getByRole('heading', { name: text.planReviewPassage, exact: true })).toBeVisible();
  const chart = figureIn(passage);
  await chart.scrollIntoViewIfNeeded();
  await expectDrawn(chart, 'chart');
  await expect(description(chart)).not.toHaveAttribute('open');
  await summary(chart).focus();
  await page.keyboard.press('Enter');
  await expect(description(chart).locator('p').first()).toHaveText(/^A number line for t from 0 to 8 seconds/);
  // The passage's highlight is painted to read only: no keyboard stop (the figure's summary is the passage's only
  // stop), and a click opens no note.
  const painted = passage.locator(`[data-apcy-annotations="${surface}"]`);
  await expect.poll(async () => (await painted.locator('mark').allTextContents()).join('')).toBe('sign chart');
  await expect(painted.locator('[data-apcy-start], mark[tabindex]')).toHaveCount(0);
  await expect(painted.locator('[tabindex="0"]')).toHaveCount(1);
  await expect(painted.locator('[tabindex="0"]')).toHaveText(mathText.figureDescription);
  await painted.locator('mark').first().click();
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  await expect(figureIn(passage).locator('mark')).toHaveCount(0);
  keep(await shot('results-marking-passage', passage), browserName);

  const velocity = figureIn(mark.locator('.PlanMark__part[data-part="a"]'));
  await velocity.scrollIntoViewIfNeeded();
  await expectDrawn(velocity, 'part');
  await expect(description(velocity)).not.toHaveAttribute('open');
  keep(await shot('results-marking', mark.locator('.PlanMark__part[data-part="a"]')), browserName);
});

test('a figure that cannot be shown leaves a box with its alt text, and its description still opens', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  // One file that is not an image, and one that cannot be had at all.
  await page.route(/\/exams\/fx-figure\/figures\/graph-panels\.svg$/, route =>
    route.fulfill({ contentType: 'image/svg+xml', body: 'not a drawing' }));
  await page.route(/\/exams\/fx-figure\/figures\/graph-single\.svg$/, route => route.fulfill({ status: 404, body: '' }));
  await begin(page);
  for (const [number, name] of [[1, 'single'], [2, 'panels']] as const) {
    if (number === 2) await next(page, 2);
    const figure = figureIn(promptPane(page));
    const box = figure.getByRole('img', { name: `Figure could not be shown: ${ALT[name]}`, exact: true });
    await expect(box).toBeVisible();
    await expect(box).toHaveText(`Figure could not be shown: ${ALT[name]}`);
    await expect(figure.locator('img')).toHaveCount(0);
    await summary(figure).focus();
    await page.keyboard.press('Enter');
    await expect(description(figure).locator('p').first()).toBeVisible();
    keep(await shot(`missing-fallback-${name}`, promptPane(page)), browserName);
  }
});

test('a selection that starts or ends in a figure is refused, and one around it takes only the text', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  await begin(page);
  const stem = page.locator(`[data-apcy-annotations="P:${itemId(1)}:stem"]`);
  const annotate = page.getByRole('button', { name: text.annotate, exact: true });
  await summary(figureIn(stem)).click();
  // From the first paragraph into the caption, then from the description into the last paragraph.
  for (const [from, to] of [['first', 'caption'], ['description', 'last']] as const) {
    await page.evaluate(([from, to]) => {
      const root = document.querySelector('[data-apcy-annotations$=":stem"]')!;
      const textOf = (selector: string) => {
        const walker = document.createTreeWalker(root.querySelector(selector)!, NodeFilter.SHOW_TEXT);
        return walker.nextNode() as Text;
      };
      const points: Record<string, [Text, number]> = {
        first: [textOf('[data-apcy-block="0"] .Blocks__text'), 0],
        caption: [textOf('figcaption'), 6],
        description: [textOf('details p'), 4],
        last: [textOf('[data-apcy-block="2"] .Blocks__text'), 4],
      };
      const range = document.createRange();
      range.setStart(...points[from]);
      range.setEnd(...points[to]);
      getSelection()!.removeAllRanges();
      getSelection()!.addRange(range);
    }, [from, to]);
    await annotate.click();
    await expect(page.locator('.AnnotateHint[role="status"]')).toHaveText(text.annotateNeedsSelection);
    await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  }
  keep(await shot('annotate-refused', 'viewport'), browserName);

  // Around the figure: the sheet opens, and what it saves is the text alone.
  await page.evaluate(() => {
    const root = document.querySelector('[data-apcy-annotations$=":stem"]')!;
    const first = root.querySelector('[data-apcy-block="0"] .Blocks__text')!.firstChild as Text;
    const last = root.querySelector('[data-apcy-block="2"] .Blocks__text')!.firstChild as Text;
    const range = document.createRange();
    range.setStart(first, 0);
    range.setEnd(last, 4);
    getSelection()!.removeAllRanges();
    getSelection()!.addRange(range);
  });
  await annotate.click();
  await expect(page.locator('.AnnotationSheet')).toBeVisible();
  await page.getByRole('button', { name: text.save, exact: true }).click();
  await expect(page.locator('.AnnotationSheet')).toHaveCount(0);
  await expect(stem.locator('mark')).not.toHaveCount(0);
  await expect(figureIn(stem).locator('mark')).toHaveCount(0);
  keep(await shot('annotate-around', promptPane(page)), browserName);
});

for (const { label, viewport, scale, tag } of [
  { label: 'a 320 px window', viewport: { width: 320, height: 640 }, scale: 1, tag: 'narrow-320' },
  { label: '200% effective zoom', viewport: { width: 640, height: 400 }, scale: 2, tag: 'zoom-200' },
]) {
  test.describe(`figures at ${label}`, () => {
    test.use({ viewport, deviceScaleFactor: scale });

    test('each figure fits its column and the page never grows wider', async ({ page, appUrl, shot, browserName }) => {
      await open(page, appUrl);
      await begin(page);
      for (const [number, name] of [[1, 'single'], [2, 'panels'], [3, 'data']] as const) {
        if (number > 1) await next(page, number);
        const figure = figureOf(page, number);
        await figure.scrollIntoViewIfNeeded();
        await expectDrawn(figure, name);
        if (number === 1) {
          await summary(figure).click();
          await expect(description(figure).locator('p').first()).toBeVisible();
        }
        // The frame keeps its 960 px minimum and scrolls inside itself (DEC-02, ADR 0006): bring the figure's start into
        // view, as a student scrolling the frame would, for the capture.
        await figure.evaluate(element => { element.closest('.ExamFrame')!.scrollLeft += element.getBoundingClientRect().left - 8; });
        keep(await shot(`${tag}-${name}`, 'viewport'), browserName);
        // The page never scrolls sideways, and the figure adds no width to the frame past its minimum.
        const metrics = await page.evaluate(() => ({
          viewport: innerWidth, width: document.documentElement.scrollWidth, frame: document.querySelector('.ExamFrame')!.scrollWidth,
        }));
        expect(metrics).toEqual({ viewport: viewport.width, width: viewport.width, frame: 960 });
      }
    });
  });
}

test('a column narrower than 15rem scrolls the figure sideways in a focusable region with its hidden edge shaded', async ({ page, appUrl, shot, browserName }) => {
  await open(page, appUrl);
  await begin(page);
  const figure = figureIn(promptPane(page));
  const box = figure.locator('.PlanFigure__scroll');
  await expectDrawn(figure, 'single');
  // While the figure fits, its box is no stop.
  await expect(box).not.toHaveAttribute('tabindex');
  await expect(box).not.toHaveAttribute('role');
  // The style sheet policy refuses an added sheet: narrow the stem through its own style.
  await promptPane(page).locator('.QuestionPane__stem').evaluate((element: HTMLElement) => { element.style.width = '200px'; });
  const region = promptPane(page).getByRole('region', { name: mathText.figureScroll, exact: true });
  await expect(region).toHaveAttribute('tabindex', '0');
  await expect(region).toHaveAttribute('data-overflow', 'end');
  // Never narrower than 15rem.
  expect(await figure.locator('img').evaluate(element => element.getBoundingClientRect().width)).toBeCloseTo(240, 0);
  keep(await shot('overflow-region', promptPane(page)), browserName);
  // The keyboard scrolls it: past the start, both edges hide more; at the end, only the start does.
  await region.focus();
  await page.keyboard.press('ArrowRight');
  await expect(region).toHaveAttribute('data-overflow', 'start end');
  const atEnd = () => region.evaluate(element => element.scrollLeft + element.clientWidth >= element.scrollWidth - 1);
  for (let press = 0; press < 40 && !(await atEnd()); press += 1) await page.keyboard.press('ArrowRight');
  await expect(region).toHaveAttribute('data-overflow', 'start');
  const metrics = await page.evaluate(() => ({ viewport: innerWidth, width: document.documentElement.scrollWidth }));
  expect(metrics.width).toBe(metrics.viewport);
});

test('a figure smaller than 15rem keeps its own size in a narrow column and is never a scroll stop', async ({ page, appUrl, shot, browserName }) => {
  // ADR 0008 section 4: the floor is the lesser of the image's own width and 15rem, so a small drawing is never scaled
  // up, and in a 200 px column it still fits.
  await open(page, appUrl);
  await begin(page);
  await endSection(page);
  await startSection(page);
  await expect(promptPane(page)).toHaveAttribute('data-item', itemId(4));
  await passagePane(page).evaluate((element: HTMLElement) => { element.style.width = '200px'; });
  const chart = figureIn(passagePane(page));
  await expectDrawn(chart, 'chart');
  expect(await chart.locator('img').evaluate(element => element.getBoundingClientRect().width)).toBeCloseTo(160, 0);
  const box = chart.locator('.PlanFigure__scroll');
  await expect(box).not.toHaveAttribute('tabindex');
  await expect(box).not.toHaveAttribute('role');
  expect(await box.evaluate(element => element.scrollWidth <= element.clientWidth)).toBe(true);
  keep(await shot('small-figure-narrow', passagePane(page)), browserName);
});
