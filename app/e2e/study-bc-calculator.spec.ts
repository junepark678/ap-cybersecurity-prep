import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { repoRoot } from './support/paths.ts';
import { workspaceText, wt } from '../src/text/calculator-workspace.ts';

/** The labs of the ten worksheets, done as they are written: no rows, Radians in the menu, the rows typed key by key. */
async function openLab(page: Page, appUrl: string): Promise<Locator> {
  await page.goto(new URL('gallery-calculator.html', appUrl).href);
  const calculator = page.getByRole('region', { name: workspaceText.calculator, exact: true });
  await expect(calculator.locator('.WkRow')).toHaveCount(1);
  await calculator.getByRole('button', { name: workspaceText.menu, exact: true }).click();
  await page.getByRole('radio', { name: workspaceText.radians, exact: true }).click();
  await page.keyboard.press('Escape');
  return calculator;
}

const row = (calculator: Locator, number: number) => calculator.getByRole('textbox', { name: wt('rowLabel', { number }), exact: true });
const canvas = (calculator: Locator) => calculator.locator('.Wk__graph canvas');

/** Types the rows from row `first` on, with Enter between them. */
async function typeRows(page: Page, calculator: Locator, texts: readonly string[], first = 1): Promise<void> {
  await row(calculator, first).focus();
  for (const [index, text] of texts.entries()) {
    if (index) await page.keyboard.press('Enter');
    await page.keyboard.type(text);
  }
}

/** The value at the end of a row. */
async function valueOf(calculator: Locator, number: number): Promise<number> {
  const result = calculator.locator('.WkRow').nth(number - 1).locator('.WkResult');
  await expect(result).toHaveAttribute('data-value', /\d/);
  return Number((await result.getAttribute('data-value'))!.replace('−', '-'));
}

/** What Tab on the graph says at each dot, in order. */
async function dots(page: Page, calculator: Locator): Promise<string[]> {
  await expect(canvas(calculator)).toHaveAttribute('data-render', 'done', { timeout: 15_000 });
  await canvas(calculator).focus();
  const said: string[] = [];
  for (let count = 0; count < 12; count += 1) {
    await page.keyboard.press('Tab');
    if (!await canvas(calculator).evaluate(element => element === document.activeElement)) break;
    said.push((await calculator.locator('.GraphSurface__live').textContent())!.replace(/−/g, '-'));
  }
  return said;
}

/** The x of each root among what the dots said. */
const rootsOf = (said: readonly string[]): number[] => said.flatMap(text => {
  const match = /^Root of .+: \((-?[\d.]+), 0\)$/.exec(text);
  return match ? [Number(match[1])] : [];
});

async function labBlocks(unit: number): Promise<string[]> {
  const worksheet = await readFile(join(repoRoot, `study-bc/practice/unit-${unit}.md`), 'utf8');
  const sections = worksheet.split(/^\*\*Calculator lab — [^\n]+\*\*$/m);
  expect(sections, `one calculator lab in Unit ${unit}`).toHaveLength(2);
  const lab = sections[1]!.split(/^(?:#{1,6} |\*\*Paper route\.\*\*)/m, 1)[0]!;
  return [...lab.matchAll(/^```text\n([\s\S]*?)\n```$/gm)].map(match => match[1]!);
}

test('Unit 9 worksheet inputs draw polar paths, give the radii, find the angle roots, and evaluate the area @file', async ({ page, appUrl }) => {
  const blocks = await labBlocks(9);
  expect(blocks.map(block => block.split('\n').length)).toEqual([2, 4, 1, 1]);
  const [polar, radii, gap, area] = blocks as [string, string, string, string];

  const calculator = await openLab(page, appUrl);
  await typeRows(page, calculator, [...polar.split('\n'), ...radii.split('\n')]);
  await expect(canvas(calculator)).toHaveAttribute('aria-label', /^Graph of r=5\+2\*sin\(theta\):0<=theta<=2\*pi, r=4\+2\*cos\(theta\):0<=theta<=2\*pi\./);
  await expect(canvas(calculator)).toHaveAttribute('data-render', 'done', { timeout: 15_000 });
  // The scanner and the bed at 0 and at 1: their order turns round between the two angles.
  for (const [index, radius] of [5, 6, 5 + 2 * Math.sin(1), 4 + 2 * Math.cos(1)].entries()) {
    expect(await valueOf(calculator, 3 + index)).toBeCloseTo(radius, 6);
  }

  await calculator.getByRole('button', { name: workspaceText.menu, exact: true }).click();
  await page.locator('[data-part="clear"]').click();
  await expect(calculator.locator('.WkRow')).toHaveCount(1);
  await typeRows(page, calculator, [gap]);
  const [a, b] = rootsOf(await dots(page, calculator)) as [number, number];
  // Independent angle solutions of sin(theta - pi/4) = -1/(2*sqrt(2)); a dot shows five digits.
  expect(a).toBeCloseTo(0.4240310394907405, 4);
  expect(b).toBeCloseTo(4.288357940893949, 3);

  // The roots as they were shown go back in. The expected area comes from the hand antiderivative.
  await row(calculator, 1).focus();
  await page.keyboard.press('Enter');
  await typeRows(page, calculator, [`a=${a}`, `b=${b}`, area], 2);
  expect(await valueOf(calculator, 4)).toBeCloseTo(41.2012328559, 3);
});

for (const [unit, result] of [[2, 4], [3, 108], [4, -2], [6, 1.5], [7, 0], [8, 2]] as const) {
  test(`Unit ${unit} worksheet evaluates the hand result in the calculator @file`, async ({ page, appUrl }) => {
    const calculator = await openLab(page, appUrl);
    const inputs = await labBlocks(unit);
    expect(inputs).toHaveLength(1);
    await typeRows(page, calculator, inputs);
    expect(await valueOf(calculator, 1)).toBeCloseTo(result, 6);
  });
}

for (const [unit, radius] of [[1, Math.SQRT2], [5, 2]] as const) {
  test(`Unit ${unit} worksheet finds both crossings at the graph's dots @file`, async ({ page, appUrl }) => {
    const calculator = await openLab(page, appUrl);
    const inputs = await labBlocks(unit);
    expect(inputs).toHaveLength(1);
    await typeRows(page, calculator, inputs);
    const roots = rootsOf(await dots(page, calculator));
    expect(roots).toHaveLength(2);
    for (const [index, expected] of [-radius, radius].entries()) expect(roots[index]).toBeCloseTo(expected, 4);
  });
}

test('Unit 10 worksheet reads three finite geometric sums at the sequence\'s dots @file', async ({ page, appUrl }) => {
  const calculator = await openLab(page, appUrl);
  const inputs = await labBlocks(10);
  expect(inputs).toHaveLength(1);
  await typeRows(page, calculator, inputs);
  const said = await dots(page, calculator);
  expect(said).toHaveLength(5);
  for (const n of [1, 3, 5]) expect(said[n - 1]).toBe(`${inputs[0]}: (${n}, ${1 - 2 ** -n})`);
});
