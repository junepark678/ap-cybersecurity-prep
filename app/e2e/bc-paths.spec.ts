import type { Locator, Page } from '@playwright/test';
import { activePaths, expected, graphSearches, limitTable, scalarChecks, tableSamples, tolerance, verticalWindow } from '../src/testing/bc-paths.ts';
import { workspaceText as words, wt } from '../src/text/calculator-workspace.ts';
import { expect, test } from './fixtures.ts';

/** Digits of a row's value, and of a point's coordinates as the graph says them. */
const VALUE_DIGITS = 10;
const POINT_DIGITS = 5;

const row = (calculator: Locator, number: number) => calculator.getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
const canvas = (calculator: Locator) => calculator.locator('.Wk__graph canvas');
const menu = (calculator: Locator) => calculator.locator('.WkBar [data-part="menu"]');
const plain = (text: string) => text.replace(/−/g, '-').replace(/×10\^/, 'e');

/**
 * Steps that are written with a fraction and something after it at the same level. Typed key by key, what follows
 * stays in the denominator until the right arrow leaves it, so they give another value: they are put in as text from
 * elsewhere until they are written again (brackets around the fraction, or the fraction last).
 */
const READ_OTHERWISE_TYPED = new Set(['bc-4-mcq-b-q05.2', 'bc-4-mcq-b-q13.2', 'bc-5-mcq-b-q01.2']);

/** Types rows key by key from the first on, with Enter between them, as a student does; `pasted` puts them in as text. */
async function typeRows(page: Page, calculator: Locator, texts: readonly string[], pasted = false) {
  await row(calculator, 1).focus();
  for (const [index, text] of texts.entries()) {
    if (index) await page.keyboard.press('Enter');
    if (!pasted) { await page.keyboard.type(text); continue; }
    await page.evaluate(line => {
      const data = new DataTransfer();
      data.setData('text/plain', line);
      document.activeElement!.dispatchEvent(new ClipboardEvent('paste', { clipboardData: data, bubbles: true, cancelable: true }));
    }, text);
  }
}

/** The value at the end of a row. */
async function readout(calculator: Locator, number = 1) {
  const result = calculator.locator('.WkRow').nth(number - 1).locator('.WkResult');
  await expect(result).toHaveAttribute('data-value', /\d/);
  return Number(plain((await result.getAttribute('data-value'))!));
}

function rounded(value: number, digits: number) {
  return Number(value.toPrecision(digits));
}

/** Half a unit of the last digit shown. */
const rounding = (reference: number, digits: number) => (reference === 0 ? 0 : 0.5 * 10 ** (Math.floor(Math.log10(Math.abs(reference))) - digits + 1));

/** The edges of the view, typed in the menu. */
async function setView(page: Page, calculator: Locator, edges: readonly [number, number, number, number]) {
  await menu(calculator).click();
  for (const [index, name] of [words.xFrom, words.xTo, words.yFrom, words.yTo].entries()) {
    await page.getByRole('textbox', { name, exact: true }).fill(String(rounded(edges[index]!, VALUE_DIGITS)));
  }
  await page.keyboard.press('Escape');
  await expect(canvas(calculator)).toHaveAttribute('data-render', 'done', { timeout: 15_000 });
}

/** What Tab on the graph says at each dot of the chosen curve: the kind of point and where it is. */
async function dots(page: Page, calculator: Locator) {
  await canvas(calculator).focus();
  const said: { kind: string; x: number; y: number }[] = [];
  for (let count = 0; count < 40; count += 1) {
    await page.keyboard.press('Tab');
    if (!await canvas(calculator).evaluate(element => element === document.activeElement)) break;
    // A point out of sight is brought into it first, and said once the view rests.
    await expect(canvas(calculator)).toHaveAttribute('data-render', 'done', { timeout: 15_000 });
    const text = plain((await calculator.locator('.GraphSurface__live').textContent())!);
    const match = /^(\w+) of .*: \((-?[\d.e+-]+), (-?[\d.e+-]+)\)$/.exec(text);
    if (match) said.push({ kind: match[1]!.toLowerCase(), x: Number(match[2]), y: Number(match[3]) });
  }
  return said;
}

async function clear(page: Page, calculator: Locator) {
  await menu(calculator).click();
  await page.locator('[data-part="clear"]').click();
  await expect(calculator.locator('.WkRow')).toHaveCount(1);
}

test.describe('BC-2 through BC-5 active calculator paths @file', () => {
  test.skip(process.env.APCY_BC_PATHS !== '1', 'Set APCY_BC_PATHS=1 to run this offline qualification suite.');

  for (const form of ['bc-2', 'bc-3', 'bc-4', 'bc-5']) test(`replays ${form} through the standalone calculator`, async ({ page, appUrl }) => {
    test.setTimeout(600_000);
    await page.goto(new URL('gallery-calculator.html?bare&fresh', appUrl).href);
    const calculator = page.getByRole('region', { name: words.calculator, exact: true });
    await expect(calculator.locator('.WkRow')).toHaveCount(1);
    await menu(calculator).click();
    await page.getByRole('radio', { name: words.radians, exact: true }).click();
    await page.keyboard.press('Escape');

    const paths = activePaths(form);
    expect(paths.map(item => item.id).sort()).toEqual(Object.keys(expected).filter(key => key.startsWith(`${form}-`)).sort());
    for (const { id, step } of paths) {
      test.info().annotations.push({ type: 'path-step', description: `${id}: ${step.op}` });
      const target = expected[id]!;
      if (step.op === 'table') {
        // A function's table of values: the x of each line is typed, from the start by the step.
        const { start, step: increment } = limitTable(step.reads);
        await typeRows(page, calculator, [`f(x)=${step.expr}`]);
        await calculator.locator('.WkRow').first().locator('[data-part="menu"]').click();
        await page.getByRole('menuitemradio', { name: words.table, exact: true }).click();
        const xs = calculator.locator('.WkValues__x');
        const ys = calculator.locator('.WkValues__y');
        const samples = tableSamples(form, target);
        const lines = Math.max(...samples.map(sample => sample.row)) + 1;
        for (let line = 0; line < lines; line += 1) {
          await xs.nth(line).fill(String(rounded(start + line * increment, VALUE_DIGITS)));
        }
        let total = 0;
        for (const { row: line, x, value } of samples) {
          await expect(xs.nth(line)).toHaveValue(String(x).replace('-', '−'));
          await expect(ys.nth(line)).toHaveText(/\d/);
          const shown = Number(plain((await ys.nth(line).innerText()).replace(/\s/g, '')));
          expect(Math.abs(shown - value), `${id} at ${x}`).toBeLessThanOrEqual(rounding(value, VALUE_DIGITS));
          total += shown;
        }
        if (form === 'bc-5') expect((total / samples.length).toFixed(3)).toBe(target.toFixed(3));
      } else if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot' || step.op === 'extremum') {
        const expressions = step.op === 'intersect' ? step.exprs : [step.expr];
        await typeRows(page, calculator, expressions.map(text => (/[=<>]/.test(text) ? text : `y=${text}`)));
        await expect(canvas(calculator)).toHaveAttribute('aria-label', /^Graph of /);
        for (const { range: [left, right], kind, features } of graphSearches(id, step)) {
          const value = (s: string) => s === 'pi' ? Math.PI : s === 'pi/2' ? Math.PI / 2 : Number(s);
          for (const { x } of features) {
            expect(x, id).toBeGreaterThanOrEqual(value(left));
            expect(x, id).toBeLessThanOrEqual(value(right));
          }
          const [yMin, yMax] = verticalWindow(id, step);
          await setView(page, calculator, [value(left), value(right), yMin, yMax]);
          await expect(canvas(calculator)).toHaveAttribute('aria-label', new RegExp(
            `x from ${String(rounded(value(left), 4)).replace('-', '−')}\\d* to ${String(rounded(value(right), 4)).replace('-', '−')}\\d*, y from `
          ));
          const said = await dots(page, calculator);
          for (const { x, y } of features) {
            // A point is said with five digits: it is found where the reference is, to the last digit said.
            const found = said.some(point => point.kind === kind
              && Math.abs(point.x - x) <= rounding(x, POINT_DIGITS) + tolerance(step.op, x)
              && (y === undefined || Math.abs(point.y - y) <= rounding(y, POINT_DIGITS) + tolerance(step.op, y)));
            expect(found, `${id}: ${kind} at ${rounded(x, POINT_DIGITS)} among ${JSON.stringify(said)}`).toBe(true);
          }
        }
        if (step.op === 'plot' && id === 'bc-2-mcq-b-q10.1') {
          const probe = (x: number) => step.expr.replace(/\bx\b/g, `(${x})`);
          await clear(page, calculator);
          await typeRows(page, calculator, [probe(target - 0.1), probe(target + 0.1)]);
          await expect.poll(() => readout(calculator, 1), { message: `${id} below axis before crossing` }).toBeLessThan(0);
          await expect.poll(() => readout(calculator, 2), { message: `${id} above axis after crossing` }).toBeGreaterThan(0);
        }
      } else {
        for (const { input, reference } of scalarChecks(id, step)) {
          await typeRows(page, calculator, [input], READ_OTHERWISE_TYPED.has(id));
          // A value is shown with ten digits. Vitest checks the unrounded value.
          await expect.poll(async () => Math.abs(await readout(calculator) - reference), { message: id })
            .toBeLessThanOrEqual(tolerance(step.op, reference) + rounding(reference, VALUE_DIGITS));
          await clear(page, calculator);
        }
        continue;
      }
      await clear(page, calculator);
    }
  });
});
