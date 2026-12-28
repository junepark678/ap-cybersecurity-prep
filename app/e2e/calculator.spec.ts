import type { Browser, Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { expectNoHorizontalOverflow, measure, pressCode } from './harness.ts';
import { resumeFromHome, seedSitting, sittingRecord, storedRecord } from './support/sitting.ts';
import { calculatorText as words } from '../src/text/calculator.ts';
import { workspaceText as rowWords, wt } from '../src/text/calculator-workspace.ts';
import { text } from '../src/text/catalogue.ts';

/**
 * The calculator as a practice exam has it (#347, #350, #719), in the built app over HTTP in Chromium and WebKit. It
 * runs on the calculator lab (dist/gallery-calculator.html?view=frame, development builds): the real exam frame with
 * the tool hook and panel a sitting uses, under the rule `?policy=` names, for the lab attempt `?attempt=` names. A lab
 * attempt keeps its ADR 0004 state in local storage under its own key, standing in for the attempt's
 * `tools.calculator`. The rows, the keys and the graph themselves are tested on the bench (calculator-workspace.spec.ts).
 * The last test opens a real Cybersecurity sitting, which must not change.
 */
test.use({ deviceScaleFactor: 1 });

type Viewport = { width: number; height: number };
const DESKTOP: Viewport = { width: 1280, height: 900 };
/** A 1280×768 window at 200% zoom: half the CSS pixels at twice the device scale. */
const ZOOMED: Viewport = { width: 640, height: 384 };
const STATE_KEYS = ['angle', 'expressions', 'mode', 'tables', 'v', 'viewport'];
type Policy = 'off' | 'scientific' | 'graphing' | 'switchable';

async function openFrame(page: Page, appUrl: string, policy: Policy, attempt = 'A', viewport: Viewport = DESKTOP) {
  await page.setViewportSize(viewport);
  await page.goto(new URL(`gallery-calculator.html?view=frame&policy=${policy}&attempt=${attempt}`, appUrl).href);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

const opener = (page: Page) => page.getByRole('button', { name: words.calculator, exact: true });
const dialog = (page: Page) => page.getByRole('dialog', { name: words.calculator });
const box = (scope: Page | Locator, number: number) => scope.getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
const result = (scope: Page | Locator, number: number) => scope.locator('.WkRow').nth(number - 1).locator('.WkResult');
const graph = (scope: Page | Locator) => scope.locator('.Wk__graph');

async function openPanel(page: Page, focusedRow: number | 'last' = 1) {
  await opener(page).click();
  if (focusedRow === 'last') await expect(dialog(page).locator('.WkRow').last().locator('.MathField__box')).toBeFocused();
  else await expect(box(dialog(page), focusedRow)).toBeFocused();
  return dialog(page);
}

/** Types rows from where the caret is, each ended with Enter but the last. */
async function typeRows(page: Page, rows: readonly string[]) {
  for (const [index, row] of rows.entries()) {
    if (index) await page.keyboard.press('Enter');
    await page.keyboard.type(row);
  }
}

/** What the lab stored for an attempt: the raw local storage value, parsed. */
async function stored(page: Page, attempt = 'A'): Promise<Record<string, unknown> | null> {
  return JSON.parse(await page.evaluate(key => localStorage.getItem(key), `apcy-calculator-lab:${attempt}`) ?? 'null');
}
const storedTexts = async (page: Page, attempt = 'A') => ((await stored(page, attempt))?.expressions as { text: string }[] | undefined)?.map(row => row.text);

/** Puts a state in an attempt's place before the page first loads, once. */
async function seed(page: Page, state: unknown, attempt = 'A') {
  await page.addInitScript(([key, value]) => {
    if (sessionStorage.getItem('seeded')) return;
    sessionStorage.setItem('seeded', '1');
    localStorage.setItem(key!, value!);
  }, [`apcy-calculator-lab:${attempt}`, JSON.stringify(state)]);
}

async function zoomedPage(browser: Browser, appUrl: string, policy: Policy) {
  const context = await browser.newContext({ viewport: ZOOMED, deviceScaleFactor: 2 });
  const page = await context.newPage();
  await page.goto(new URL(`gallery-calculator.html?view=frame&policy=${policy}`, appUrl).href);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  expect(await page.evaluate(() => [window.innerWidth, window.devicePixelRatio])).toEqual([ZOOMED.width, 2]);
  return { page, context };
}

/** What the held message channels report (see `holdEvaluation`). */
type Held = { hold: boolean; ran: number; closed: number; readonly held: number; release(): number };
declare global { interface Window { calculatorHold?: Held } }

/**
 * Lets a test hold the calculator's evaluation: each slice of a job runs through a message channel
 * (calculator/ui/evaluation.ts), and in this page, while `hold` is on, channels keep their messages until `release`
 * sends them. The page also counts slices that ran and schedulers closed, so a test can see that closing the panel
 * stops a queued job at once. Test side only: nothing enters the bundle.
 */
async function holdEvaluation(page: Page) {
  await page.addInitScript(() => {
    type Handler = ((event: MessageEvent) => void) | null;
    const Native = window.MessageChannel;
    const waiting: (() => void)[] = [];
    const control: Held = {
      hold: false, ran: 0, closed: 0,
      get held() { return waiting.length; },
      release() { control.hold = false; const sends = waiting.splice(0); for (const send of sends) send(); return sends.length; }
    };
    window.calculatorHold = control;
    window.MessageChannel = class {
      readonly port1: { onmessage: Handler; close(): void };
      readonly port2: { postMessage(message: unknown): void; close(): void };
      constructor() {
        const channel = new Native();
        let handler: Handler = null;
        this.port1 = {
          get onmessage() { return handler; },
          set onmessage(value: Handler) {
            handler = value;
            channel.port1.onmessage = value ? event => { control.ran += 1; value(event); } : null;
          },
          close() { control.closed += 1; channel.port1.close(); }
        };
        this.port2 = {
          postMessage(message: unknown) {
            if (control.hold) waiting.push(() => channel.port2.postMessage(message)); else channel.port2.postMessage(message);
          },
          close() { channel.port2.close(); }
        };
      }
    } as unknown as typeof MessageChannel;
  });
}

test.describe('the Calculator tool in the exam frame', () => {
  test('appears only where the module\'s rule allows it, opens a labelled panel and returns focus on close', async ({ page, appUrl, browser, shot }) => {
    await openFrame(page, appUrl, 'off');
    const tools = page.locator('.ExamFrame__zone--right .ToolButton');
    await expect(tools).toHaveText([text.annotate, text.more]);
    await expect(page.getByRole('button', { name: words.calculator })).toHaveCount(0);

    await openFrame(page, appUrl, 'scientific');
    await expect(tools).toHaveText([words.calculator, text.annotate, text.more]);
    await expect(opener(page)).toHaveAttribute('aria-haspopup', 'dialog');
    await expect(opener(page)).toHaveAttribute('aria-expanded', 'false');
    // The label sits left of Annotate without touching it.
    const [calculatorBox, annotateBox] = [await measure(opener(page).locator('.ToolButton__label')), await measure(page.locator('.ExamFrame__tool--annotate .ToolButton__label'))];
    expect(calculatorBox.x + calculatorBox.width).toBeLessThan(annotateBox.x - 4);

    const panel = await openPanel(page);
    await expect(panel).toBeVisible();
    await expect(opener(page)).toHaveAttribute('aria-expanded', 'true');
    // F6 and Shift+F6, through the shell's own key dispatcher, visit the panel as a region of its own, between the
    // content band and the footer; arriving there focuses its first control, the handle that moves it (#350).
    const region = () => page.evaluate(() => document.activeElement?.closest('[data-region]')?.getAttribute('data-region') ?? null);
    const cycle = async (steps: readonly (readonly [string, boolean])[]) => {
      for (const [name, back] of steps) {
        await pressCode(page, 'F6', back ? ['Shift'] : []);
        expect(await region(), `${back ? 'Shift+F6' : 'F6'} → ${name}`).toBe(name);
      }
    };
    await cycle([['footer', false], ['header', false], ['content', false], ['calculator', false],
      ['content', true], ['header', true], ['footer', true], ['calculator', true]]);
    await expect(page.getByRole('button', { name: words.movePanel })).toBeFocused();
    await box(panel, 1).focus();
    await typeRows(page, ['2^10']);
    await expect(result(panel, 1)).toHaveAttribute('data-value', '1024');
    // Docked, as it opens, the content band narrows instead of being covered.
    await expect(panel).toHaveAttribute('data-placement', 'docked');
    const [content, dock] = [await measure(page.locator('.ExamFrame__content')), await measure(panel)];
    expect(content.x + content.width).toBeLessThanOrEqual(dock.x + 0.5);
    await expectNoHorizontalOverflow(page);
    await shot('frame-panel-open', 'viewport');

    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    await expect(opener(page)).toBeFocused();
    await opener(page).click();
    await expect(box(dialog(page), 2)).toBeFocused();
    expect(await storedTexts(page)).toEqual(['2^10']);
    await expect(result(dialog(page), 1)).toHaveAttribute('data-value', '1024');
    await page.getByRole('button', { name: words.closeCalculator }).click();
    await expect(opener(page)).toBeFocused();
    await expect(page.locator('.ExamFrame__toolLayer, .CalcPanel')).toHaveCount(0);
    // With the panel gone, the regions are the header, content band and footer again.
    await cycle([['content', false], ['footer', false], ['header', false], ['footer', true], ['content', true]]);
    await expect(page.locator('[data-region="calculator"]')).toHaveCount(0);

    // 200% zoom: the panel fits beside the header tools, nothing of it is cut off sideways, and a row can be typed.
    const zoomed = await zoomedPage(browser, appUrl, 'scientific');
    const zoomedPanel = await openPanel(zoomed.page);
    await expectNoHorizontalOverflow(zoomed.page);
    await zoomed.page.keyboard.type('7*6');
    await expect(result(zoomedPanel, 1)).toHaveAttribute('data-value', '42');
    const cut = await zoomedPanel.locator('button:visible, [role="textbox"]:visible').evaluateAll((elements, width) => elements
      .map(element => ({ name: element.getAttribute('aria-label') ?? element.className, box: element.getBoundingClientRect() }))
      .filter(({ box }) => box.x < -0.5 || box.x + box.width > width + 0.5).map(({ name }) => name), ZOOMED.width);
    expect(cut).toEqual([]);
    await shot('frame-zoom-200', zoomed.page.locator('.ExamFrame'));
    await zoomed.context.close();
  });

  test('a part without graphing has no graph, and a graphing and a switchable part have the same calculator', async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, 'scientific');
    let panel = await openPanel(page);
    await typeRows(page, ['y=x^2', 'sqrt(2)']);
    await expect(result(panel, 2)).toHaveAttribute('data-value', /^1\.41421356/);
    await expect(graph(panel)).toHaveCount(0);
    await expect(panel.locator('canvas')).toHaveCount(0);
    await shot('frame-scientific', panel);

    for (const policy of ['graphing', 'switchable'] as const) {
      await openFrame(page, appUrl, policy, 'B');
      await page.evaluate(() => localStorage.removeItem('apcy-calculator-lab:B'));
      await page.reload();
      panel = await openPanel(page);
      await expect(graph(panel)).toHaveCount(0);
      await typeRows(page, ['y=x^2', 'sqrt(2)']);
      await expect(graph(panel)).toBeVisible();
      await expect(result(panel, 2)).toHaveAttribute('data-value', /^1\.41421356/);
      // No choice of mode anywhere: nothing to answer before typing.
      await expect(panel.locator('.Segmented, [role="radiogroup"]')).toHaveCount(0);
      expect(Object.keys((await stored(page, 'B'))!).sort()).toEqual(STATE_KEYS);
      if (policy === 'graphing') await shot('frame-graphing', panel);
    }
  });

  test('Escape in the calculator\'s menu puts the menu away and leaves the panel open, with the caret back in its row', async ({ page, appUrl }) => {
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await typeRows(page, ['2*3']);
    await panel.locator('[data-part="menu"]').click();
    const menu = page.getByRole('dialog', { name: rowWords.menu, exact: true });
    await expect(menu).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(menu).toHaveCount(0);
    await expect(panel).toBeVisible();
    await expect(box(panel, 1)).toBeFocused();
    await page.keyboard.type('+1');
    await expect(result(panel, 1)).toHaveAttribute('data-value', '7');
    // The next Escape is the panel's.
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    await expect(opener(page)).toBeFocused();
  });

  test('reopening after a question puts new work in an empty row at the end', async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, 'graphing');
    let panel = await openPanel(page);
    await typeRows(page, ['k', '(17-5)/3', '7*8']);
    await expect(result(panel, 2)).toHaveAttribute('data-value', '4');
    await expect(result(panel, 3)).toHaveAttribute('data-value', '56');
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);

    panel = await openPanel(page, 4);
    await expect(box(panel, 4)).toBeFocused();
    await shot('d-reopened-empty-row', panel);
    await page.keyboard.type('k');
    await page.keyboard.press('Enter');
    await page.keyboard.type('(37-2)/5');
    await expect(result(panel, 5)).toHaveAttribute('data-value', '7');
    expect(await storedTexts(page)).toEqual(['k', '(17-5)/3', '7*8', 'k', '(37-2)/5']);
  });

  test('a table at the end gets a fresh row on reopen', async ({ page, appUrl }) => {
    await openFrame(page, appUrl, 'graphing', 'table-last');
    let panel = await openPanel(page);
    await panel.locator('[data-part="add"]').click();
    await page.getByRole('menuitem', { name: rowWords.table, exact: true }).click();
    await page.keyboard.type('1');
    await page.keyboard.press('Enter');
    await page.keyboard.type('2');
    await page.keyboard.press('Escape');
    await expect(panel).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    panel = await openPanel(page, 2);
    await page.keyboard.type('4*5');
    await expect(result(panel, 2)).toHaveAttribute('data-value', '20');
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  test('a slider row at the end gets a fresh row on reopen', async ({ page, appUrl }) => {
    await openFrame(page, appUrl, 'graphing', 'slider-last');
    let panel = await openPanel(page);
    await page.keyboard.type('y=ax');
    await panel.locator('.WkRow').first().locator('[data-offer="a"]').click();
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    panel = await openPanel(page, 3);
    await page.keyboard.type('2+2');
    await expect(result(panel, 3)).toHaveAttribute('data-value', '4');
  });

  test('Escape in a slider end cancels that edit and returns typing to the row', async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await page.keyboard.type('y=ax+b');
    await panel.locator('.WkRow').first().locator('[data-offer="a"]').click();
    const slider = panel.getByRole('slider', { name: /a/ });
    await expect(slider).toBeVisible();
    await panel.getByRole('button', { name: /from/ }).click();
    const end = panel.locator('.WkSlider__end--edit');
    await expect(end).toBeFocused();
    await page.keyboard.press('Control+a');
    await page.keyboard.type('9');
    await page.keyboard.press('Escape');
    await expect(panel).toBeVisible();
    await expect(box(panel, 2)).toBeFocused();
    await shot('e-slider-edit-cancelled', panel);
    await page.keyboard.type('8');
    await expect(box(panel, 2)).toHaveValue('a equals 18');
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  for (const [width, height] of [[360, 800], [412, 915], [960, 540], [1440, 900]] as const) {
    test(`a slider end returns focus to its row at ${width}×${height}`, async ({ page, appUrl, shot }) => {
      await openFrame(page, appUrl, 'graphing', `escape-${width}`, { width, height });
      await opener(page).click();
      const panel = dialog(page);
      await expect(panel).toBeVisible();
      await box(panel, 1).focus();
      await page.keyboard.type('y=ax');
      await panel.locator('.WkRow').first().locator('[data-offer="a"]').click();
      await panel.getByRole('button', { name: /from/ }).click();
      await page.keyboard.press('Control+a');
      await page.keyboard.type('9');
      await page.keyboard.press('Escape');
      await expect(panel).toBeVisible();
      await expect(box(panel, 2)).toBeFocused();
      await shot(`e-slider-cancelled-${width}x${height}`, panel);
      await page.keyboard.press('Escape');
      await expect(panel).toHaveCount(0);
    });
  }

  test('Escape in a table cell restores its value, leaves the calculator open and gives the cell back', async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await panel.locator('[data-part="add"]').click();
    await page.getByRole('menuitem', { name: rowWords.table, exact: true }).click();
    const cell = panel.locator('.WkTable__cell').first();
    await cell.fill('12');
    await page.keyboard.press('Enter');
    await cell.focus();
    await cell.fill('99');
    await page.keyboard.press('Escape');
    await expect(panel).toBeVisible();
    await expect(cell).toHaveValue('12');
    await expect(panel.locator('.WkRow--table')).toBeFocused();
    await shot('e-table-cell-cancelled', panel);
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  test('Escape in a function value cell restores the value and returns to its expression', async ({ page, appUrl }) => {
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await page.keyboard.type('y=x^2');
    await panel.locator('.WkRow').first().locator('[data-part="menu"]').click();
    await page.getByRole('menuitemradio', { name: rowWords.table, exact: true }).click();
    const cell = panel.locator('.WkValues__x').first();
    const original = await cell.inputValue();
    await cell.fill('99');
    await page.keyboard.press('Escape');
    await expect(panel).toBeVisible();
    await expect(cell).toHaveValue(original);
    await expect(box(panel, 1)).toBeFocused();
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  test('Escape in a path range returns to its expression before the next Escape closes the calculator', async ({ page, appUrl, shot }) => {
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await page.keyboard.type('r=2+cos(theta)');
    const range = panel.locator('[data-part="range"]');
    await expect(range).toBeVisible();
    await range.focus();
    await page.keyboard.press('Escape');
    await expect(panel).toBeVisible();
    await expect(box(panel, 1)).toBeFocused();
    await shot('e-path-range-cancelled', panel);
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
  });

  test('closing a sideways scrolled long row does not call the removed field scroller', async ({ page, appUrl, shot }) => {
    const errors: string[] = [];
    page.on('pageerror', error => errors.push(error.message));
    await openFrame(page, appUrl, 'scientific');
    const panel = await openPanel(page);
    await page.keyboard.type(`${'1+'.repeat(100)}1`);
    const scroller = panel.locator('.MathField__line').first();
    await expect.poll(() => scroller.evaluate(element => element.scrollWidth > element.clientWidth)).toBe(true);
    await shot('long-row-scrolled-before-close', panel);
    await page.keyboard.press('Escape');
    await expect(panel).toHaveCount(0);
    await page.waitForTimeout(50);
    expect(errors).toEqual([]);
    await shot('long-row-closed-without-error', 'viewport');
  });

  test('closing and reloading keep each attempt as it was, and attempts never share a state', async ({ page, appUrl }) => {
    await openFrame(page, appUrl, 'graphing', 'A');
    let panel = await openPanel(page);
    await typeRows(page, ['k=3', 'k^2']);
    await expect(result(panel, 2)).toHaveAttribute('data-value', '9');
    const storedA = await stored(page, 'A');
    expect(Object.keys(storedA!).sort()).toEqual(STATE_KEYS);
    expect(storedA).toMatchObject({ v: 1, expressions: [{ text: 'k=3', visible: true }, { text: 'k^2', visible: true }] });

    // Closed, nothing is written; opened again, the same rows.
    await page.keyboard.press('Escape');
    await expect(dialog(page)).toHaveCount(0);
    expect(await stored(page, 'A')).toEqual(storedA);
    panel = await openPanel(page, 3);
    await expect(result(panel, 2)).toHaveAttribute('data-value', '9');

    // Attempt B starts empty and its typing never reaches A.
    await openFrame(page, appUrl, 'graphing', 'B');
    expect(await stored(page, 'B')).toBeNull();
    panel = await openPanel(page);
    await expect(panel.locator('.WkRow')).toHaveCount(1);
    await typeRows(page, ['k=100']);
    await expect.poll(() => storedTexts(page, 'B')).toEqual(['k=100']);
    expect(await stored(page, 'A')).toEqual(storedA);

    // A reload builds A again from its stored text alone.
    await openFrame(page, appUrl, 'graphing', 'A');
    panel = await openPanel(page, 3);
    await expect(panel.locator('.WkRow')).toHaveCount(3);
    await expect(result(panel, 2)).toHaveAttribute('data-value', '9');
    expect(await stored(page, 'A')).toEqual(storedA);
    expect(await storedTexts(page, 'B')).toEqual(['k=100']);
  });

  test('a stored state of another version opens empty and says so', async ({ page, appUrl, shot }) => {
    await seed(page, { v: 2, angle: 'degrees', expressions: [{ id: 'e1', text: 'old', visible: true }] });
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page);
    await expect(panel.getByRole('note')).toContainText(rowWords.reset);
    await expect(panel.locator('.WkRow')).toHaveCount(1);
    await shot('reset-notice', panel);
  });

  test('an attempt begun with the calculator before this one opens with its rows, table and view', async ({ page, appUrl, shot }) => {
    // As the calculator of #347 to #375 stored it: a mode, the graph's view, its table of values first, then the paired data.
    const old = {
      v: 1, angle: 'degrees', mode: 'graphing',
      expressions: [{ id: 'e1', text: 'f(x)=x^2-3', visible: true }, { id: 'e2', text: 'f(2)', visible: true }, { id: 'e3', text: 'sin(30)', visible: false }],
      viewport: { xMin: -4, xMax: 6, yMin: -5, yMax: 9 },
      tables: [{ start: -2, step: 0.5 }, { kind: 'paired-data', rows: [['1', '2'], ['2', '4'], ['3', '6']], model: 'linear', prediction: '4' }]
    };
    await seed(page, old);
    await openFrame(page, appUrl, 'graphing');
    const panel = await openPanel(page, 'last');
    await expect(panel.getByRole('note')).toHaveCount(0);
    await expect(panel.locator('.WkRow:not(.WkRow--table)')).toHaveCount(4);
    await expect(result(panel, 2)).toHaveAttribute('data-value', '1');
    await expect(result(panel, 3)).toHaveAttribute('data-value', '0.5');
    await expect(panel.locator('.WkBar__deg')).toBeVisible();
    // Its table, with the line it had fitted.
    const table = panel.locator('.WkRow--table');
    await expect(table).toHaveCount(1);
    await expect(table.locator('input').first()).toHaveValue('1');
    await expect(table.locator('[data-part="equation"]')).toContainText('2x');
    // Its view.
    await expect(graph(panel).locator('canvas')).toHaveAttribute('aria-label', /x from −4 to 6, y from −5 to 9\./);
    await shot('old-attempt', panel);
    // Opening it changes nothing that is stored.
    expect(await stored(page)).toEqual(old);
  });

  test('closing the panel stops a queued evaluation at once', async ({ page, appUrl }) => {
    await holdEvaluation(page);
    await openFrame(page, appUrl, 'scientific');
    const panel = await openPanel(page);
    await typeRows(page, ['3^3']);
    await expect(result(panel, 1)).toHaveAttribute('data-value', '27');
    await page.evaluate(() => { window.calculatorHold!.hold = true; });
    await page.keyboard.type('+1');
    await expect.poll(() => page.evaluate(() => window.calculatorHold!.held)).toBeGreaterThan(0);
    // Escape, then every held slice is sent before Preact's after-paint work can run: none of them may run.
    const after = await page.evaluate(async () => {
      const control = window.calculatorHold!;
      const before = { ran: control.ran, closed: control.closed };
      document.activeElement!.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true, cancelable: true }));
      await Promise.resolve();
      const closed = control.closed - before.closed;
      control.release();
      await new Promise(resolve => setTimeout(resolve, 100));
      return { closed, ran: control.ran - before.ran, calculators: document.querySelectorAll('.Wk').length };
    });
    expect(after).toEqual({ closed: 1, ran: 0, calculators: 0 });
  });
});

test('a Cybersecurity sitting draws no Calculator tool and keeps its stored record unchanged (DEC-15)', async ({ page, appUrl, shot }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await seedSitting(page, sittingRecord({ id: 'e2e-calc' }));
  await page.goto(appUrl);
  await resumeFromHome(page, 'e2e-calc');
  await expect(page.locator('.ExamFrame')).toBeVisible();
  const tools = page.locator('.ExamFrame__zone--right .ToolButton');
  await expect(tools).toHaveText([text.annotate, text.more]);
  await expect(page.getByRole('button', { name: words.calculator })).toHaveCount(0);
  await expect(page.locator('.ExamFrame__toolLayer, .CalcPanel, .Wk, [data-region="calculator"]')).toHaveCount(0);
  await shot('cybersecurity-sitting', 'viewport');
  // The header tools keep their axes: More 56 px and Annotate 112 px from the right edge.
  const width = await page.evaluate(() => document.documentElement.clientWidth);
  const centre = async (selector: string) => { const box = await measure(page.locator(selector)); return width - (box.x + box.width / 2); };
  expect(Math.abs(await centre('.ExamFrame__tool--annotate .ToolButton__label') - 112)).toBeLessThan(1);
  expect(Math.abs(await centre('.ExamFrame__tool--more .ToolButton__label') - 56)).toBeLessThan(1);
  // Ordinary navigation still works and the stored record carries no calculator state.
  await page.getByRole('button', { name: text.next, exact: true }).click();
  await expect(page.locator('.ExamFrame__foot .Pill--question')).toContainText('Question 2');
  const record = JSON.stringify(await storedRecord(page, 'e2e-calc'));
  expect(record).not.toMatch(/calculator|"tools"/);
  await shot('cybersecurity-sitting-header', page.locator('.ExamFrame__header'));
});
