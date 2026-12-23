import type { Locator, Page } from '@playwright/test';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { repoRoot } from './support/paths.ts';
import {
  assistiveClick, characterMiddle, collected, countedClick, doubleClickReleasedAt, drag, holdWeakly, onePixelDrag, outside, pressEnterOn,
  scriptedClickInside, selectedText, selectionReaches, shiftClick,
} from './support/choice-gestures.ts';
import { paragraphs, planVersioned, visitVersionedRuns } from '../src/render/versioned-plan.ts';
import type { VersionedBlock } from '../src/content/versioned.ts';
import { mathLabText } from '../src/text/math-lab.ts';
import { mathText } from '../src/text/math.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * Formulas of schema-v2 content (#342, ADR 0005) on the formula lab (dist/gallery-math.html, development builds), over
 * HTTP in Chromium and WebKit. The lab opens the synthetic formula exam (exams/fixtures/fx-math, compiled into
 * e2e/fixtures/plans/fx-math) through the versioned loader, so the data is the same on every run. Expected reading
 * order comes from the source plan through the app's own planner, not from the browser. The file:// project checks the
 * lab's fonts in offline-subset check 8.
 */
type Module = { id: string; directions: string[]; items: { id: string; kind: string; stem: VersionedBlock[]; options?: string[] }[] };
const plan = JSON.parse(readFileSync(join(repoRoot, 'exams', 'fixtures', 'fx-math', 'plan.json'), 'utf8')) as { modules: Module[] };
const steps = plan.modules.flatMap(module => module.items.map(item => ({ module, item })));
/** The notation each question of the fixture exercises, and an element its drawing must contain. */
const NOTATION: [string, string][] = [
  ['fractions', 'mfrac'], ['radicals', 'mroot'], ['matrices', 'mtable'], ['limits', 'munder'], ['series', 'munderover'],
  ['piecewise', 'mtable.Math__table--cases'], ['integrals', 'msubsup'], ['table', 'td math'], ['wide', 'mtable'], ['diagram', '.Flow math'],
];
const LAB_SIZE = { width: 1280, height: 768 };
const NARROW = { width: 480, height: 800 };
// ADR 0002: 200% webview zoom of a 1280 × 768 window is a 640 × 384 CSS viewport at device scale 2.
const ZOOM = { width: 640, height: 384 };

const rubric = (JSON.parse(readFileSync(join(repoRoot, 'exams', 'fixtures', 'fx-math', 'keys', 'm2.json'), 'utf8')) as
  Record<string, { scoring: { criteria: { text: string }[] } }>)['fx-math-m2-q01'].scoring.criteria;

/** Spoken text of every formula of some content, in document order, from the app's own planner. */
function speechOf(blocks: readonly VersionedBlock[]): string[] {
  const said: string[] = [];
  visitVersionedRuns(planVersioned(blocks), run => { if (run.math) said.push(run.math.speech); });
  return said;
}
/** Spoken text of every formula on a question screen, in document order: directions, stem, then each choice. */
function expectedSpeech(index: number): string[] {
  const { module, item } = steps[index];
  return [paragraphs(module.directions), item.stem, ...(item.options ?? []).map(option => paragraphs([option]))].flatMap(speechOf);
}

function collectErrors(page: Page): string[] {
  const errors: string[] = [];
  page.on('console', message => { if (message.type() === 'error') errors.push(message.text()); });
  page.on('pageerror', error => errors.push(error.message));
  return errors;
}
/** Playwright hides the caret with a style sheet the page's policy refuses; WebKit logs that. It is the tool's, not the page's. */
const pageErrors = (errors: string[]) => errors.filter(message => !/^Refused to apply a stylesheet because its hash, its nonce, or 'unsafe-inline'/.test(message));

/**
 * Policy violations of the page itself. WebKit also reports the style sheet a screenshot injects, so each check covers
 * what happened since the last screenshot, and a screenshot is taken only after a clean check.
 */
async function policyWatch(page: Page) {
  const violations = await recordCspViolations(page);
  let settled = 0;
  return {
    async clean(what: string) { expect((await violations()).slice(settled), `${what}: no policy violation`).toEqual([]); },
    async shotTaken() { settled = (await violations()).length; },
  };
}

async function openLab(page: Page, appUrl: string) {
  await page.goto(new URL('gallery-math.html', appUrl).href);
  await expect(page.locator('main.MathLab')).toHaveAttribute('data-ready', 'true');
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
  await expect(page.locator('#screen')).toHaveAttribute('data-item', steps[0].item.id);
}
async function goTo(page: Page, index: number) {
  const screen = page.locator('#screen');
  for (;;) {
    const current = await screen.getAttribute('data-item');
    const at = steps.findIndex(step => step.item.id === current);
    if (at === index) break;
    const next = at < index ? at + 1 : at - 1;
    await page.locator(at < index ? '#next' : '#back').click();
    await expect(screen).toHaveAttribute('data-item', steps[next].item.id);
  }
  await page.evaluate(() => document.fonts.ready.then(() => undefined));
}
const setLayout = (page: Page, layout: 'column' | 'split') => page.locator(`#layout-toggle [data-value="${layout}"]`).click();

/** What MathML layout must have done: fractions stacked, radicals drawn, limits under and over, tables in rows, fences stretched. */
const layoutProblems = (page: Page) => page.evaluate(() => {
  const problems: string[] = [];
  const box = (element: Element) => element.getBoundingClientRect();
  const kids = (element: Element) => Array.from(element.children);
  const all = (selector: string) => Array.from(document.querySelectorAll(`#screen ${selector}, #results ${selector}`));
  for (const math of all('math')) if (box(math).width < 4 || box(math).height < 4) problems.push(`empty formula ${math.getAttribute('aria-label')}`);
  for (const fraction of all('mfrac')) {
    const [num, den] = kids(fraction);
    if (box(num).bottom > box(den).top + 1) problems.push('a fraction is not stacked');
  }
  for (const root of all('msqrt')) {
    const left = Math.min(...kids(root).map(child => box(child).left));
    if (left - box(root).left < 3) problems.push('a square root has no radical sign');
  }
  for (const root of all('mroot')) {
    const [base, index] = kids(root);
    if (box(index).left >= box(base).left || box(index).height >= box(base).height) problems.push('a root index is misplaced');
  }
  for (const under of all('math[displaystyle] munder')) {
    const [base, script] = kids(under);
    if (box(script).top < box(base).bottom - 2) problems.push(`a limit is not under ${base.textContent}`);
  }
  for (const both of all('math[displaystyle] munderover')) {
    const [base, under, over] = kids(both);
    if (box(under).top < box(base).bottom - 2 || box(over).bottom > box(base).top + 2) problems.push(`limits are not under and over ${base.textContent}`);
  }
  for (const scripts of all('msubsup')) {
    const [base, sub, sup] = kids(scripts);
    if (!(box(sub).top > box(sup).top) || box(sup).left < box(base).left) problems.push(`scripts of ${base.textContent} are not placed`);
  }
  for (const table of all('mtable')) {
    const rows = kids(table).map(box);
    for (let index = 1; index < rows.length; index += 1) if (rows[index].top < rows[index - 1].bottom - 1) problems.push('table rows overlap');
    for (const fence of kids(table.parentElement!).filter(item => item.localName === 'mo' && item.getAttribute('stretchy') === 'true'))
      if (box(fence).height < box(table).height * 0.8) problems.push(`fence ${fence.textContent} does not stretch`);
  }
  // An inline run is as wide as its formula: no gap before the next word (WebKit's preferred widths run wide).
  for (const run of all('.Math--inline')) {
    const math = run.querySelector('math');
    if (math && Math.abs(box(run).width - box(math).width) > 1) problems.push(`${run.getAttribute('data-apcy-atom')} is ${(box(run).width - box(math).width).toFixed(1)}px wider than its formula`);
  }
  return problems;
});

/**
 * Every formula is either wholly inside the box that frames it or inside a box that scrolls to it and takes focus. A
 * scrolling box never starts a formula left of its own left edge, which no scrolling could reach.
 */
const clipping = (page: Page) => page.evaluate(() => {
  const problems: string[] = [];
  for (const atom of Array.from(document.querySelectorAll('#screen .Math, #results .Math'))) {
    const name = atom.getAttribute('data-apcy-atom');
    // An inline run's own box is a band of the text's height; the formula's box is the <math> inside it.
    const box = (atom.querySelector('math') ?? atom).getBoundingClientRect();
    let frame = atom.parentElement;
    while (frame && frame !== document.body && getComputedStyle(frame).overflowX === 'visible' && getComputedStyle(frame).overflowY === 'visible') frame = frame.parentElement;
    if (!frame || frame === document.body) continue;
    const edge = frame.getBoundingClientRect();
    const inner = { left: edge.left + frame.clientLeft, right: edge.left + frame.clientLeft + frame.clientWidth };
    if (box.left + frame.scrollLeft < inner.left - 1) problems.push(`${name} starts left of ${frame.className}`);
    if (box.right > inner.right + 1 && frame.scrollWidth <= frame.clientWidth) problems.push(`${name} is cut by ${frame.className}`);
    if (getComputedStyle(frame).overflowY === 'hidden' && (box.top < edge.top - 1 || box.bottom > edge.bottom + 1)) problems.push(`${name} is cut vertically by ${frame.className}`);
    if (frame.scrollWidth > frame.clientWidth + 1 && frame.tabIndex < 0) problems.push(`${frame.className} scrolls ${name} but takes no focus`);
  }
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1) problems.push('the page scrolls sideways');
  return problems;
});

/** A mouse drag from the first character of a scope to the middle of one of its formulas. */
async function dragIntoFormula(page: Page, scope: string, source: string) {
  const root = page.locator(`[data-apcy-scope="${scope}"]`);
  const from = (await root.locator('.Blocks__text').first().boundingBox())!;
  const to = (await root.locator(atom(source)).boundingBox())!;
  await page.mouse.move(from.x + 1, from.y + from.height / 2);
  await page.mouse.down();
  await page.mouse.move(to.x + to.width / 2, to.y + to.height / 2, { steps: 8 });
  await page.mouse.up();
}

/** A real mouse drag from just left of a box to just right of another, at the middle of each. */
async function dragAcross(page: Page, from: Locator, to: Locator) {
  await from.scrollIntoViewIfNeeded();
  const start = (await from.boundingBox())!;
  const end = (await to.boundingBox())!;
  await page.mouse.move(start.x - 4, start.y + start.height / 2);
  await page.mouse.down();
  await page.mouse.move(end.x + end.width + 6, end.y + end.height / 2, { steps: 8 });
  await page.mouse.up();
}

/** Select from inside one formula or text to inside another, as a drag would, by DOM points. */
const selectBetween = (page: Page, from: string, fromOffset: number, to: string, toOffset: number) => page.evaluate(([a, aAt, b, bAt]) => {
  const point = (selector: string) => {
    const element = document.querySelector(selector);
    if (!element) throw new Error(`No ${selector}`);
    const walker = document.createTreeWalker(element, NodeFilter.SHOW_TEXT);
    const text = walker.nextNode();
    if (!text) throw new Error(`No text in ${selector}`);
    return text;
  };
  const range = document.createRange();
  range.setStart(point(a), aAt);
  range.setEnd(point(b), bAt);
  const selection = document.getSelection()!;
  selection.removeAllRanges();
  selection.addRange(range);
}, [from, fromOffset, to, toOffset] as const);
const atom = (source: string) => `[data-apcy-atom="${source.replace(/\\/g, '\\\\').replace(/"/g, '\\"')}"]`;
const painted = (page: Page, order: number) => page.locator(`[data-apcy-mark~="${order}"]`).evaluateAll(marks =>
  marks.map(mark => mark.getAttribute('data-apcy-atom') ?? mark.textContent));

/** The element with focus, named the way the test expects it. */
const focused = (page: Page) => page.evaluate(() => {
  const element = document.activeElement as HTMLElement | null;
  if (!element || element === document.body) return 'body';
  if (element.id) return `#${element.id}`;
  const role = element.getAttribute('role');
  if (role) return `${role}: ${element.getAttribute('aria-label') ?? ''}`;
  const input = element as HTMLInputElement;
  return input.type === 'radio' ? `radio ${input.value}` : element.localName;
});
async function walk(page: Page, presses: number) {
  const seen: string[] = [];
  for (let press = 0; press < presses; press += 1) {
    await page.keyboard.press('Tab');
    seen.push(await focused(page));
    const box = await page.evaluate(() => {
      const rect = document.activeElement!.getBoundingClientRect();
      return { visible: rect.bottom > 0 && rect.right > 0 && rect.top < innerHeight && rect.left < innerWidth };
    });
    expect(box.visible, `${seen[seen.length - 1]} is in the window when focused`).toBe(true);
  }
  return seen;
}

async function scrollFormulaToEnd(page: Page, formula: Locator) {
  const atEnd = () => formula.evaluate(element => element.scrollLeft + element.clientWidth >= element.scrollWidth - 1);
  // WebKit animates arrow-key scrolls. Give it a frame between presses and
  // observe the final position after the last key's animation settles.
  for (let press = 0; press < 40 && !(await atEnd()); press += 1) {
    await page.keyboard.press('ArrowRight');
    await page.evaluate(() => new Promise<void>(resolve => requestAnimationFrame(() => resolve())));
  }
  await expect.poll(atEnd, "the keyboard reaches the formula's end").toBe(true);
}

test.describe('formulas in schema-v2 content', () => {
  test.use({ viewport: LAB_SIZE, deviceScaleFactor: 1 });

  test('every notation is laid out as MathML in the vendored math face and read in order', async ({ page, appUrl, shot }) => {
    const errors = collectErrors(page);
    const policy = await policyWatch(page);
    await openLab(page, appUrl);
    expect(await page.evaluate(() => document.fonts.check('16px "Noto Sans Math"'))).toBe(true);
    for (const [index, [name, selector]] of NOTATION.entries()) {
      await goTo(page, index);
      const screen = page.locator('#screen');
      await expect(screen.locator('.Math__fallback'), 'no formula falls back to text where MathML is laid out').toHaveCount(0);
      expect(await screen.locator(selector).count(), `${name} draws ${selector}`).toBeGreaterThan(0);
      expect(await screen.locator('math').evaluateAll(maths => maths.map(math => math.getAttribute('aria-label'))), `${name}: spoken text in reading order`)
        .toEqual(expectedSpeech(index));
      expect(await screen.locator('math').first().evaluate(math => getComputedStyle(math).fontFamily)).toMatch(/^"?Noto Sans Math"?,/);
      expect(await layoutProblems(page), name).toEqual([]);
      expect(await clipping(page), name).toEqual([]);
      await policy.clean(name);
      await shot(`notation-${index + 1}-${name}`);
      await policy.shotTaken();
    }
    // The diagram reads its steps in order, each label with its formula.
    const flow = page.locator('figure.Flow');
    await expect(flow).toHaveAttribute('aria-label', /^Diagram: /);
    await expect(flow.locator('li')).toHaveCount(4);
    expect(await flow.locator('.Flow__label').evaluateAll(labels => labels.map(label => label.getAttribute('data-n')))).toEqual(['Step 1', 'Step 2', 'Step 3', 'Step 4']);
    expect(pageErrors(errors)).toEqual([]);
    await policy.clean('the diagram');
  });

  test('a drag through a formula highlights all of it, in a stem, a choice, a table and the directions', async ({ page, appUrl, shot }) => {
    const requested: string[] = [];
    page.on('request', request => requested.push(request.url()));
    await openLab(page, appUrl);
    // A real drag from the start of the stem to the middle of its inline formula.
    const stem = page.locator('[data-apcy-scope="I:m:m1:fx-math-m1-q01:stem"]');
    await dragIntoFormula(page, 'I:m:m1:fx-math-m1-q01:stem', '\\(\\frac{3}{4} + \\frac{1}{6}\\)');
    await page.locator('#highlight').click();
    expect(await painted(page, 1)).toEqual(['Simplify ', '\\(\\frac{3}{4} + \\frac{1}{6}\\)']);
    await expect(stem.locator('mark.Math')).toHaveAttribute('data-apcy-mark', '1');
    // A real drag across choice C's fraction: the selection outlives the click that ends it, so the choice's label
    // chooses nothing, and the highlight takes the whole formula. Highlighting never answers.
    const choice = '[data-apcy-scope$=":choice:C"]';
    await dragAcross(page, page.locator(`${choice} mfrac > :first-child`), page.locator(`${choice} mfrac > :last-child`));
    await expect(page.locator('input[type="radio"]:checked'), 'a drag over a choice does not choose it').toHaveCount(0);
    expect(await page.evaluate(() => document.getSelection()!.isCollapsed), 'the drag leaves its selection').toBe(false);
    await page.locator('#highlight').click();
    expect(await painted(page, 2)).toEqual(['\\(\\dfrac{2}{5}\\)']);
    await expect(page.locator('input[type="radio"]:checked')).toHaveCount(0);
    // From the directions' text into its formula.
    await selectBetween(page, '.MathLab__directions .Blocks__text', 'Give exact '.length, '.MathLab__directions mn', 0);
    await page.locator('#highlight').click();
    expect(await painted(page, 3)).toEqual(['values: write ', '\\(\\sqrt{2}\\)']);
    await shot('highlight-stem-choice-directions');
    // A formula in a table cell, on question 8.
    await goTo(page, 7);
    const cell = page.locator('[data-apcy-scope="I:m:m1:fx-math-m1-q08:stem"] td .Math').first();
    const source = (await cell.getAttribute('data-apcy-atom'))!;
    await selectBetween(page, `td ${atom(source)} mi, td ${atom(source)} mn`, 0, `td ${atom(source)} mi, td ${atom(source)} mn`, 1);
    await page.locator('#highlight').click();
    expect(await painted(page, 4)).toEqual([source]);
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '4');
    expect(await clipping(page)).toEqual([]);
    await shot('highlight-table');
    // Remove: a selection over the painted formula takes its highlight away.
    await selectBetween(page, `td ${atom(source)} mi, td ${atom(source)} mn`, 0, `td ${atom(source)} mi, td ${atom(source)} mn`, 1);
    await page.locator('#unhighlight').click();
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '3');
    // A plain click on a choice still chooses it.
    await page.locator('#screen label[data-letter="B"] math').click();
    await expect(page.locator('#screen input[value="B"]')).toBeChecked();
    expect(requested.filter(url => /\/answers\//.test(url)), 'no answers before the results').toEqual([]);
  });

  test('split panes keep formulas whole, scrollable and selectable', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    await setLayout(page, 'split');
    for (const index of [2, 5, 7, 8, 9]) {
      await goTo(page, index);
      await expect(page.locator('.SplitPanes')).toBeVisible();
      expect(await page.locator('.SplitPanes__scroll--left math').count()).toBeGreaterThan(0);
      expect(await layoutProblems(page), NOTATION[index][0]).toEqual([]);
      expect(await clipping(page), NOTATION[index][0]).toEqual([]);
      await shot(`split-${index + 1}-${NOTATION[index][0]}`);
    }
    // Highlights work across the divider's left pane as in one column.
    await goTo(page, 5);
    const cases = page.locator('.SplitPanes__scroll--left .Math--display').first();
    const source = (await cases.getAttribute('data-apcy-atom'))!;
    await selectBetween(page, `.SplitPanes__scroll--left ${atom(source)} mn`, 0, `.SplitPanes__scroll--left ${atom(source)} mn`, 1);
    await page.locator('#highlight').click();
    expect(await painted(page, 1)).toEqual([source]);
    expect(await clipping(page)).toEqual([]);
    await shot('split-highlight-piecewise');
  });

  test('the divider resizes the panes by keyboard and pointer, and formulas stay whole at either limit', async ({ page, appUrl, shot }) => {
    await openLab(page, appUrl);
    await setLayout(page, 'split');
    await goTo(page, 8);
    const divider = page.locator('.SplitPanes__divider');
    const share = () => page.evaluate(() => {
      const box = (selector: string) => document.querySelector(selector)!.getBoundingClientRect().width;
      return box('.SplitPanes__pane--left') / (box('.SplitPanes') - box('.SplitPanes__divider'));
    });
    await expect(divider).toHaveAttribute('aria-valuenow', '50');
    // Left moves five points a press and stops at 30%, however often it is pressed.
    await divider.focus();
    for (const expected of ['45', '40', '35', '30', '30']) {
      await page.keyboard.press('ArrowLeft');
      await expect(divider).toHaveAttribute('aria-valuenow', expected);
    }
    expect(await share()).toBeCloseTo(0.3, 2);
    // The question pane at its narrowest: the wide inline formula scrolls in its own box, and nothing is cut off.
    const left = page.locator('.SplitPanes__scroll--left');
    await expect(left.locator('.Blocks__paragraph .Math__inline[data-wide]')).toHaveCount(1);
    await expect(left.locator('.Math__scroll[tabindex="0"]')).toHaveCount(1);
    expect(await layoutProblems(page), 'question pane at 30%').toEqual([]);
    expect(await clipping(page), 'question pane at 30%').toEqual([]);
    await shot('split-narrowest-question');
    // Right and End go the other way, and stop at 70%: the answer pane at its narrowest.
    await page.keyboard.press('ArrowRight');
    await expect(divider).toHaveAttribute('aria-valuenow', '35');
    await page.keyboard.press('End');
    await expect(divider).toHaveAttribute('aria-valuenow', '70');
    await page.keyboard.press('ArrowRight');
    await expect(divider).toHaveAttribute('aria-valuenow', '70');
    expect(await share()).toBeCloseTo(0.7, 2);
    await expect(left.locator('.Blocks__paragraph .Math__inline[data-wide]'), 'the formula fits again').toHaveCount(0);
    expect(await layoutProblems(page), 'answer pane at 30%').toEqual([]);
    expect(await clipping(page), 'answer pane at 30%').toEqual([]);
    await shot('split-narrowest-answer');
    await page.keyboard.press('Home');
    await expect(divider).toHaveAttribute('aria-valuenow', '30');
    await page.keyboard.press('Enter');
    await expect(divider).toHaveAttribute('aria-valuenow', '50');
    // A drag moves the divider and it stays where it was released, on this question and the next.
    const grip = (await divider.boundingBox())!;
    const split = (await page.locator('.SplitPanes').boundingBox())!;
    await page.mouse.move(grip.x + grip.width / 2, grip.y + grip.height / 2);
    await page.mouse.down();
    await page.mouse.move(split.x + split.width * 0.4, grip.y + grip.height / 2, { steps: 6 });
    await page.mouse.up();
    await expect(divider).toHaveAttribute('aria-valuenow', '40');
    await goTo(page, 7);
    await expect(divider).toHaveAttribute('aria-valuenow', '40');
    expect(await clipping(page)).toEqual([]);
  });

  test('a formula wider than its line scrolls in its own box, inline and in a diagram label', async ({ page, appUrl, shot }) => {
    await page.setViewportSize(NARROW);
    await openLab(page, appUrl);
    await goTo(page, 8);
    // The paragraph's one-line vector is wider than the column: it scrolls in a box of the line's width.
    const wide = page.locator('#screen .MathLab__stem .Blocks__paragraph .Math__inline[data-wide]');
    await expect(wide).toHaveCount(1);
    await expect(wide).toHaveAttribute('tabindex', '0');
    await expect(wide).toHaveAttribute('role', 'region');
    await expect(wide).toHaveAttribute('aria-label', mathText.formulaScroll);
    await expect(wide, 'the hidden end is shaded').toHaveAttribute('data-overflow', 'end');
    const contained = (locator: Locator) => locator.evaluate(element => {
      const box = element.getBoundingClientRect();
      const line = element.closest('.Blocks__paragraph, .Flow__label')!.getBoundingClientRect();
      return box.left >= line.left - 1 && box.right <= line.right + 1 && element.scrollWidth > element.clientWidth;
    });
    expect(await contained(wide), 'inside its paragraph, with more to scroll to').toBe(true);
    // The short formulas of the same paragraph stay inline runs on the text's line.
    expect(await page.locator('#screen [data-apcy-scope$=":stem"] .Math__inline:not([data-wide])').evaluateAll(boxes =>
      boxes.map(box => getComputedStyle(box).display))).toEqual(['inline', 'inline']);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await shot('narrow-inline-wide');
    await wide.focus();
    await page.keyboard.press('ArrowRight');
    await expect.poll(() => wide.evaluate(element => element.scrollLeft), 'Right scrolls the focused formula').toBeGreaterThan(0);
    await scrollFormulaToEnd(page, wide);
    await expect(wide, 'at the end, the hidden start is shaded').toHaveAttribute('data-overflow', 'start');
    // The diagram's second label holds a formula wider than the label: it scrolls inside the label, which keeps its width.
    await goTo(page, 9);
    const label = page.locator('#screen .Flow__label').nth(1);
    const inLabel = label.locator('.Math__inline[data-wide]');
    await expect(inLabel).toHaveCount(1);
    await expect(inLabel).toHaveAttribute('tabindex', '0');
    expect(await contained(inLabel), 'inside its label, with more to scroll to').toBe(true);
    expect(await label.evaluate(element => element.scrollWidth <= element.clientWidth + 1), 'the label itself does not overflow').toBe(true);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await shot('narrow-diagram-label');
    // Tab reaches the label's formula, and the keyboard scrolls it.
    await page.locator('#next').focus();
    for (let press = 0; press < 12 && await focused(page) !== `region: ${mathText.formulaScroll}`; press += 1) await page.keyboard.press('Tab');
    expect(await inLabel.evaluate(element => element === document.activeElement)).toBe(true);
    await page.keyboard.press('ArrowRight');
    await expect.poll(() => inLabel.evaluate(element => element.scrollLeft), 'Right scrolls the label\'s formula').toBeGreaterThan(0);
    // Wide enough again, the formulas are inline runs once more.
    await page.setViewportSize(LAB_SIZE);
    await expect(page.locator('#screen .Math__inline[data-wide]')).toHaveCount(0);
    expect(await clipping(page)).toEqual([]);
  });

  test('a box that held a highlighted formula measures the wider formula the next question puts in its place', async ({ page, appUrl, shot }) => {
    await page.setViewportSize(NARROW);
    await openLab(page, appUrl);
    // Question 8's choice D is a short formula; question 9's choice D, drawn in the same box, is wider than the line.
    await goTo(page, 7);
    const choice = '#screen [data-apcy-scope$=":choice:D"]';
    const box = page.locator(`${choice} .Math__inline`);
    const source = (await page.locator(`${choice} .Math`).getAttribute('data-apcy-atom'))!;
    await box.evaluate(element => { (element as HTMLElement & { keep?: boolean }).keep = true; });
    // Highlight the formula, then take the highlight away: each redraws the run inside the box.
    await selectBetween(page, `${choice} ${atom(source)} mn`, 0, `${choice} ${atom(source)} mn`, 1);
    await page.locator('#highlight').click();
    await expect(page.locator(`${choice} mark.Math`)).toHaveAttribute('data-apcy-mark', '1');
    await selectBetween(page, `${choice} ${atom(source)} mn`, 0, `${choice} ${atom(source)} mn`, 1);
    await page.locator('#unhighlight').click();
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '0');
    await expect(page.locator(`${choice} mark`)).toHaveCount(0);
    await expect(box).not.toHaveAttribute('data-wide');
    await goTo(page, 8);
    expect(await box.evaluate(element => (element as HTMLElement & { keep?: boolean }).keep), 'the same box holds the wider formula').toBe(true);
    await expect(box).toHaveAttribute('data-wide', '');
    await expect(box).toHaveAttribute('tabindex', '0');
    await expect(box).toHaveAttribute('role', 'region');
    await expect(box).toHaveAttribute('aria-label', mathText.formulaScroll);
    await expect(box, 'the hidden end is shaded').toHaveAttribute('data-overflow', 'end');
    expect(await page.evaluate(() => document.documentElement.scrollWidth), 'the page is no wider than the window').toBeLessThanOrEqual(NARROW.width);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await shot('narrow-reused-box-wide');
    await box.focus();
    await page.keyboard.press('ArrowRight');
    await expect.poll(() => box.evaluate(element => element.scrollLeft), 'Right scrolls the focused formula').toBeGreaterThan(0);
  });

  test('a narrow window scrolls a wide formula in its own box, by keyboard too', async ({ page, appUrl, shot }) => {
    await page.setViewportSize(NARROW);
    await openLab(page, appUrl);
    for (const index of [2, 5, 8]) {
      await goTo(page, index);
      expect(await layoutProblems(page), NOTATION[index][0]).toEqual([]);
      expect(await clipping(page), NOTATION[index][0]).toEqual([]);
      await shot(`narrow-${index + 1}-${NOTATION[index][0]}`);
    }
    const scroller = page.locator('#screen .Math__scroll[tabindex="0"]');
    await expect(scroller).toHaveCount(1);
    await expect(scroller).toHaveAttribute('role', 'region');
    await expect(scroller).toHaveAttribute('aria-label', mathText.formulaScroll);
    await expect(scroller, 'the hidden end is shaded').toHaveAttribute('data-overflow', 'end');
    await scroller.focus();
    await page.keyboard.press('ArrowRight');
    await expect.poll(() => scroller.evaluate(element => element.scrollLeft), 'Right scrolls the focused formula').toBeGreaterThan(0);
    await scrollFormulaToEnd(page, scroller);
    await expect(scroller, 'at the end, the hidden start is shaded').toHaveAttribute('data-overflow', 'start');
    await shot('narrow-wide-scrolled');
    // A formula that fits takes no focus of its own.
    await goTo(page, 0);
    await expect(page.locator('#screen .Math__scroll[tabindex]')).toHaveCount(0);
  });

  test('leaving and reopening the question screen changes nothing, and attempts stay apart', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const screen = page.locator('#screen');
    const snapshot = () => screen.evaluate(element => element.outerHTML);
    const radio = (letter: string) => page.locator(`#screen input[type="radio"][value="${letter}"]`);
    // Attempt 1: a response and a highlight over a formula on question 1.
    await radio('A').check();
    await dragIntoFormula(page, 'I:m:m1:fx-math-m1-q01:stem', '\\(\\frac{3}{4} + \\frac{1}{6}\\)');
    await page.locator('#highlight').click();
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '1');
    const before = await snapshot();
    // Leave the screen and come back.
    await page.locator('#leave').click();
    await expect(screen).toHaveCount(0);
    await expect(page.locator('#screen-closed')).toHaveText(mathLabText.left);
    await page.locator('#leave').click();
    expect(await snapshot()).toBe(before);
    // Move away and back.
    await goTo(page, 4);
    await goTo(page, 0);
    expect(await snapshot()).toBe(before);
    await expect(radio('A')).toBeChecked();
    // Attempt 2 starts clean and keeps its own state.
    await page.locator('#attempt-toggle [data-value="2"]').click();
    await expect(page.locator('main.MathLab')).toHaveAttribute('data-attempt', '2');
    await expect(page.locator('#screen mark')).toHaveCount(0);
    await expect(page.locator('#screen input[type="radio"]:checked')).toHaveCount(0);
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '0');
    await radio('C').check();
    // Back in attempt 1, nothing changed.
    await page.locator('#attempt-toggle [data-value="1"]').click();
    expect(await snapshot()).toBe(before);
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '1');
  });

  test('a double or triple click that selects a formula in a choice leaves the answer as it was, after reopening too', async ({ page, appUrl }) => {
    await openLab(page, appUrl);
    const screen = page.locator('#screen');
    const radio = (letter: string) => page.locator(`#screen input[type="radio"][value="${letter}"]`);
    const selected = () => page.evaluate(() => !document.getSelection()!.isCollapsed);
    await radio('C').check();
    // Choice B is 4/10: the first click of a double click on the 4 chooses B at once; the second selects the formula,
    // and C comes back.
    const numerator = page.locator('#screen label[data-letter="B"] mfrac > :first-child');
    await numerator.dblclick();
    expect(await selected(), 'the double click selects the formula').toBe(true);
    await expect(radio('C')).toBeChecked();
    await expect(radio('B')).not.toBeChecked();
    // So does a triple click.
    await numerator.click({ clickCount: 3 });
    expect(await selected(), 'the triple click selects the formula').toBe(true);
    await expect(radio('C')).toBeChecked();
    // Highlighting the selection, leaving and reopening keep C.
    await page.locator('#highlight').click();
    await expect(page.locator('#highlight-count')).toHaveAttribute('data-count', '1');
    await page.locator('#leave').click();
    await expect(screen).toHaveCount(0);
    await page.locator('#leave').click();
    await expect(radio('C')).toBeChecked();
    await expect(page.locator('#screen input[type="radio"]:checked')).toHaveCount(1);
    // A single click still chooses at once, and so does the keyboard.
    await numerator.click();
    await expect(radio('B'), 'no wait for a second click').toBeChecked({ timeout: 250 });
    await radio('B').focus();
    await page.keyboard.press('ArrowDown');
    await expect(radio('C')).toBeChecked({ timeout: 250 });
    await page.locator('#leave').click();
    await page.locator('#leave').click();
    await expect(radio('C')).toBeChecked();
  });

  test.describe('a gesture that selects text in a choice changes nothing (#447, ADR 0005 section 5)', () => {
    const label = (page: Page, letter: string) => page.locator(`#screen label[data-letter="${letter}"]`);
    const radio = (page: Page, letter: string) => page.locator(`#screen input[type="radio"][value="${letter}"]`);
    const letterOf = (page: Page, letter: string) => label(page, letter).locator('.MathLab__letter');
    /** The response on screen: the lab keeps it in the attempt, drawn again on reopening; there are no strikes. */
    async function expectState(page: Page, selected: string) {
      for (const letter of ['A', 'B', 'C', 'D']) {
        if (letter === selected) await expect(radio(page, letter), `${letter} checked`).toBeChecked();
        else await expect(radio(page, letter), `${letter} not checked`).not.toBeChecked();
      }
    }
    /** The same after leaving the question screen and opening it again, which draws it from the attempt. */
    async function expectAfterReopening(page: Page, selected: string) {
      await page.locator('#leave').click();
      await expect(page.locator('#screen')).toHaveCount(0);
      await page.locator('#leave').click();
      await expectState(page, selected);
    }
    /** C chosen: where each gesture starts. */
    async function chosenC(page: Page, appUrl: string) {
      await openLab(page, appUrl);
      await radio(page, 'C').check();
      await expectState(page, 'C');
    }
    /** B's letter, and a point in the gap between the B and C labels, outside every choice. */
    async function points(page: Page) {
      const middle = await characterMiddle(letterOf(page, 'B'), 0);
      const [b, c] = [(await label(page, 'B').boundingBox())!, (await label(page, 'C').boundingBox())!];
      const gap = { x: Math.round(middle.x), y: Math.round((b.y + b.height + c.y) / 2) };
      expect(await outside(page, gap, 'label'), 'the gap is outside every choice').toBe(true);
      return { letter: { x: Math.round(middle.x), y: middle.y }, gap };
    }

    test('a double click on a formula whose second press is released in the gap below the choice (R19)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { gap } = await points(page);
      const numerator = (await label(page, 'B').locator('mfrac > :first-child').boundingBox())!;
      await doubleClickReleasedAt(page, { x: Math.round(numerator.x + numerator.width / 2), y: Math.round(numerator.y + numerator.height / 2) }, gap);
      await expectState(page, 'C');
      expect(await selectionReaches(label(page, 'B')), 'the double click selected text in B').toBe(true);
      await expectAfterReopening(page, 'C');
    });

    test('a 1 px drag across a character (R20)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      await onePixelDrag(page, letterOf(page, 'B'), 0);
      await expectState(page, 'C');
      expect(await selectedText(page), 'the letter').toBe('B');
      await expectAfterReopening(page, 'C');
      // A single click still chooses at once.
      await label(page, 'B').locator('mfrac > :first-child').click();
      await expect(radio(page, 'B'), 'no wait for a second click').toBeChecked({ timeout: 250 });
    });

    test('a Shift-click that extends a selection in the choice (R20)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      // A drag from B's letter over its formula, then a Shift-click past the formula, inside the label.
      const { letter } = await points(page);
      const formula = (await label(page, 'B').locator('mfrac').boundingBox())!;
      await drag(page, { x: letter.x - 3, y: letter.y }, { x: Math.round(formula.x + formula.width / 2), y: letter.y });
      const dragged = await selectedText(page);
      await shiftClick(page, { x: Math.round(formula.x + formula.width + 30), y: letter.y });
      await expectState(page, 'C');
      expect((await selectedText(page)).length, 'the Shift-click extended the selection').toBeGreaterThan(dragged.length);
      expect(await selectionReaches(label(page, 'B'))).toBe(true);
      await expectAfterReopening(page, 'C');
    });

    test('assistive technology chooses even after a drag left text selected in the choice (R22)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter, gap } = await points(page);
      await drag(page, { x: letter.x - 3, y: letter.y }, gap);
      await expectState(page, 'C');
      expect(await selectionReaches(label(page, 'B'))).toBe(true);
      await assistiveClick(label(page, 'B'));
      await expectState(page, 'B');
      await expectAfterReopening(page, 'B');
    });

    test('the click a label hands its radio is part of the same activation, so a double click still puts back the answer', async ({ page, appUrl, browserName }) => {
      await chosenC(page, appUrl);
      // Every click that reaches a radio, with its count.
      await page.evaluate(() => {
        const counts: number[] = [];
        (window as unknown as { radioClicks: number[] }).radioClicks = counts;
        document.addEventListener('click', event => { if ((event.target as Element).matches('input[type="radio"]')) counts.push(event.detail); }, true);
      });
      const radioClicks = () => page.evaluate(() => (window as unknown as { radioClicks: number[] }).radioClicks);
      const { letter } = await points(page);
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      // WebKit hands the label's click to the radio as a click with no count, which alone would count as a change the
      // gesture did not make. Chromium hands it on with the click's own count.
      expect(await radioClicks(), 'the label handed its click to the radio').toEqual([browserName === 'webkit' ? 0 : 1]);
      await countedClick(page, 2);
      await expectState(page, 'C');
      expect(await selectionReaches(label(page, 'B')), 'the double click selected the letter').toBe(true);
      expect(await radioClicks(), 'the refused second click is not handed on').toHaveLength(1);
      await expectAfterReopening(page, 'C');
    });

    test('assistive technology choosing between the clicks of a double click keeps its answer, after reopening too (R25)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter } = await points(page);
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      await assistiveClick(label(page, 'A'));
      await expectState(page, 'A');
      await countedClick(page, 2);
      await expectState(page, 'A');
      expect(await selectionReaches(label(page, 'B')), 'the double click selected B\'s letter').toBe(true);
      await expectAfterReopening(page, 'A');
    });

    test('assistive technology choosing during the second press keeps its answer through a third click, after reopening too (R25)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter } = await points(page);
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      await page.mouse.down({ clickCount: 2 });
      await assistiveClick(label(page, 'A'));
      await expectState(page, 'A');
      await page.mouse.up({ clickCount: 2 });
      await expectState(page, 'A');
      await countedClick(page, 3);
      await expectState(page, 'A');
      expect(await selectionReaches(label(page, 'B')), 'the triple click selected B\'s text').toBe(true);
      await expectAfterReopening(page, 'A');
    });

    test('assistive technology chooses while a press that selects text is held, and that press then chooses nothing (R22)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const d = await characterMiddle(letterOf(page, 'D'), 0);
      await page.mouse.move(Math.round(d.x) - 3, d.y);
      await page.mouse.down();
      await page.mouse.move(Math.round(d.x) + 40, d.y, { steps: 4 });
      expect(await selectionReaches(label(page, 'D')), 'the held press selects text in D').toBe(true);
      await assistiveClick(label(page, 'A'));
      await expectState(page, 'A');
      await page.mouse.up();
      await expectState(page, 'A');
      await expectAfterReopening(page, 'A');
    });

    test('Space on a radio while a press that selects text is held keeps that answer, after reopening too (R24)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter } = await points(page);
      await page.mouse.move(letter.x - 3, letter.y);
      await page.mouse.down();
      await page.mouse.move(letter.x + 30, letter.y, { steps: 4 });
      expect(await selectionReaches(label(page, 'B')), 'the held press selects text in B').toBe(true);
      // A native radio takes Space (Enter does not check one); focus comes to D's radio while the press is held.
      await radio(page, 'D').focus();
      await page.keyboard.press('Space');
      await expectState(page, 'D');
      await page.mouse.up();
      await expectState(page, 'D');
      await expectAfterReopening(page, 'D');
    });

    test('a script choosing another answer inside the first click\'s activation keeps its change, after reopening too (R29)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter } = await points(page);
      // Once B's radio has taken the click its label handed on, a script clicks A's label in the same dispatch.
      await scriptedClickInside(page, '#screen input[type="radio"][value="B"]', '#screen label[data-letter="A"]');
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'A');
      await countedClick(page, 2);
      await expectState(page, 'A');
      expect(await selectionReaches(label(page, 'B')), 'the double click selected the letter').toBe(true);
      await expectAfterReopening(page, 'A');
    });

    test('Enter on an unrelated control between the clicks of a double click still lets it put the answer back (R30)', async ({ page, appUrl }) => {
      await chosenC(page, appUrl);
      const { letter } = await points(page);
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      // Remove Highlight, from the keyboard: a click with no count that, with nothing highlighted, changes nothing.
      await pressEnterOn(page.locator('#unhighlight'));
      await expectState(page, 'B');
      await countedClick(page, 2);
      await expectState(page, 'C');
      expect(await selectionReaches(label(page, 'B')), 'the double click selected the letter').toBe(true);
      await expectAfterReopening(page, 'C');
    });

    /** Attempt `n`, chosen from the keyboard as a student who tabbed to the toggle does. */
    async function switchAttempt(page: Page, n: number) {
      await pressEnterOn(page.locator(`#attempt-toggle [data-value="${n}"]`));
      await expect(page.locator('main.MathLab')).toHaveAttribute('data-attempt', String(n));
    }
    /** Each attempt's response, read by switching to it, after leaving the question screen and opening it again. */
    async function expectAttempts(page: Page, responses: Record<number, string>) {
      await page.locator('#leave').click();
      await expect(page.locator('#screen')).toHaveCount(0);
      await page.locator('#leave').click();
      for (const [n, selected] of Object.entries(responses)) {
        await switchAttempt(page, Number(n));
        await expectState(page, selected);
      }
    }

    test('a press held on a choice while the attempt changes chooses nothing in the new attempt (R33)', async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      await expectState(page, '');
      const { letter } = await points(page);
      await page.mouse.move(letter.x, letter.y);
      await page.mouse.down();
      await switchAttempt(page, 2);
      await expectState(page, '');
      await page.mouse.up();
      await expectState(page, '');
      await expectAttempts(page, { 1: '', 2: '' });
    });

    /** The layout, chosen from the keyboard. */
    async function chooseLayout(page: Page, layout: 'column' | 'split') {
      await pressEnterOn(page.locator(`#layout-toggle [data-value="${layout}"]`));
      await expect(page.locator('#screen .MathLab__split')).toHaveCount(layout === 'split' ? 1 : 0);
    }

    test('a press held on a choice while the attempt changes chooses nothing in the new attempt, in the split layout (R33)', async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      await chooseLayout(page, 'split');
      await expectState(page, '');
      const { letter } = await points(page);
      await page.mouse.move(letter.x, letter.y);
      await page.mouse.down();
      await switchAttempt(page, 2);
      expect(await outside(page, letter, 'label[data-letter="B"]'), 'the release lands on the new attempt\'s B').toBe(false);
      await page.mouse.up();
      await expectState(page, '');
      await expectAttempts(page, { 1: '', 2: '' });
    });

    for (const layout of ['column', 'split'] as const) {
      test(`a press held on a choice while Next opens another question chooses nothing there, in the ${layout} layout (R34)`, async ({ page, appUrl }) => {
        // Questions 4 and 5 draw their choices in the same place in both layouts.
        await openLab(page, appUrl);
        await chooseLayout(page, layout);
        await goTo(page, 3);
        await expectState(page, '');
        const { letter } = await points(page);
        await page.mouse.move(letter.x, letter.y);
        await page.mouse.down();
        await pressEnterOn(page.locator('#next'));
        await expect(page.locator('#screen')).toHaveAttribute('data-item', steps[4].item.id);
        expect(await outside(page, letter, 'label[data-letter="B"]'), 'the release lands on question 5\'s B').toBe(false);
        await page.mouse.up();
        await expectState(page, '');
        await expectAfterReopening(page, '');
        await goTo(page, 3);
        await expectState(page, '');
      });
    }

    test('a double click whose second press is held while the attempt changes puts nothing into the new attempt (R33)', async ({ page, appUrl }) => {
      await openLab(page, appUrl);
      // Attempt 2 answers B; attempt 1 answers C.
      await switchAttempt(page, 2);
      await radio(page, 'B').check();
      await switchAttempt(page, 1);
      await radio(page, 'C').check();
      await expectState(page, 'C');
      const { letter } = await points(page);
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      await page.mouse.down({ clickCount: 2 });
      await switchAttempt(page, 2);
      await expectState(page, 'B');
      await page.mouse.up({ clickCount: 2 });
      await expectState(page, 'B');
      // Attempt 1 keeps the first click's B: its gesture ended with its choices, before any press selected text.
      await expectAttempts(page, { 1: 'B', 2: 'B' });
    });

    test('keeps no choice the layout replaced while a gesture was unfinished (R31)', async ({ page, appUrl, browserName }) => {
      await chosenC(page, appUrl);
      await holdWeakly(label(page, 'B'), 'B');
      const { letter } = await points(page);
      // One click, which a second could still join, then the split layout from the keyboard: the same question, drawn
      // with new labels.
      await page.mouse.click(letter.x, letter.y);
      await expectState(page, 'B');
      await pressEnterOn(page.locator('#layout-toggle [data-value="split"]'));
      await expect(page.locator('#screen .MathLab__split')).toHaveCount(1);
      await page.mouse.move(5, 5);
      await expect.poll(collected(page, browserName, 'B'), { timeout: 15_000 }).toBe(true);
    });
  });

  test('answers load only with the results, which draw explanation and rubric formulas', async ({ page, appUrl, shot }) => {
    const requested: string[] = [];
    page.on('request', request => requested.push(new URL(request.url()).pathname));
    await openLab(page, appUrl);
    for (let index = 1; index < steps.length; index += 1) await goTo(page, index);
    expect(requested.filter(path => /\/questions\/m[12]\.js$/.test(path))).toHaveLength(2);
    expect(requested.filter(path => /\/answers\//.test(path)), 'no answer asset before the results').toEqual([]);
    expect(await page.evaluate(() => Object.keys((window as unknown as { APCY_DATA?: object }).APCY_DATA ?? {}).filter(key => key.includes('/answers/')))).toEqual([]);
    await page.locator('#results-toggle').click();
    await expect(page.locator('#results-title')).toBeFocused();
    expect(requested.filter(path => /\/answers\/m[12]\.js$/.test(path))).toHaveLength(2);
    const results = page.locator('#results');
    await expect(results.locator('.MathLab__result')).toHaveCount(steps.length);
    expect(await results.locator('.MathLab__explanation math').count()).toBeGreaterThan(0);
    await expect(results.locator('.MathLab__criterion')).toHaveCount(3);
    expect(await results.locator('.MathLab__criterion math').evaluateAll(maths => maths.map(math => math.getAttribute('aria-label'))))
      .toEqual(rubric.flatMap(criterion => speechOf(paragraphs([criterion.text]))));
    await expect(results.locator('.Math__fallback')).toHaveCount(0);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await shot('results-explanations-rubric');
  });
});

test.describe('formulas at 200% zoom', () => {
  test.use({ viewport: ZOOM, deviceScaleFactor: 2 });

  test('every control and formula stays reachable by keyboard, in one column and split', async ({ page, appUrl, shot }) => {
    const policy = await policyWatch(page);
    await openLab(page, appUrl);
    expect(await page.evaluate(() => window.devicePixelRatio), 'the device scale of 200% zoom').toBe(2);
    await goTo(page, 5);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await policy.clean('one column');
    await shot('zoom-200-column-piecewise');
    await policy.shotTaken();
    await setLayout(page, 'split');
    await goTo(page, 8);
    expect(await layoutProblems(page)).toEqual([]);
    expect(await clipping(page)).toEqual([]);
    await policy.clean('split');
    await shot('zoom-200-split-wide');
    await policy.shotTaken();
    // Focus order from Next: the question pane, the wide formulas inside it (inline, then display), the divider, the
    // answer pane, the choices.
    await page.locator('#next').focus();
    expect(await walk(page, 6)).toEqual([
      `region: ${mathLabText.questionPane}`, `region: ${mathText.formulaScroll}`, `region: ${mathText.formulaScroll}`,
      `separator: ${text.resizePanes}`, `region: ${mathLabText.answerPane}`, 'radio A',
    ]);
    await page.keyboard.press('ArrowDown');
    expect(await focused(page)).toBe('radio B');
    await expect(page.locator('#screen input[value="B"]')).toBeChecked();
    // Back to the start: every header control is reached in order and is in the window when focused.
    await page.locator('#layout-toggle [data-value="column"]').focus();
    expect(await walk(page, 9)).toEqual(['button', 'button', 'button', '#highlight', '#unhighlight', '#leave', '#results-toggle', '#back', '#next']);
    await policy.clean('the focus walk');
    await shot('zoom-200-focus-header', 'viewport');
  });
});
