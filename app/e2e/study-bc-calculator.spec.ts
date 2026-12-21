import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import type { Locator, Page } from '@playwright/test';
import { expect, test } from './fixtures.ts';
import { repoRoot } from './support/paths.ts';

async function openLab(page: Page, appUrl: string): Promise<Locator> {
  await page.goto(new URL('gallery-calculator.html', appUrl).href);
  await page.getByRole('group', { name: 'Module calculator policy' })
    .getByRole('radio', { name: 'Graphing', exact: true }).check();
  const calculator = page.getByRole('region', { name: 'Calculator workspace' });
  await calculator.getByRole('radio', { name: 'Radians', exact: true }).check();
  await calculator.getByRole('button', { name: 'Reset view', exact: true }).click();
  return calculator;
}

const row = (calculator: Locator, number: number) =>
  calculator.getByRole('textbox', { name: `Expression ${number}`, exact: true });

async function enterRows(calculator: Locator, texts: readonly string[], first = 1): Promise<void> {
  for (const [index, text] of texts.entries()) {
    const field = row(calculator, first + index);
    await field.fill(text);
    await field.press('Enter');
  }
}

async function trace(calculator: Locator, parameter: string, value: string, readout: string | RegExp): Promise<void> {
  const path = calculator.getByRole('group', { name: 'Trace a path or sequence' });
  const field = path.getByRole('textbox', { name: `Value of ${parameter}`, exact: true });
  await field.fill(value);
  await field.press('Enter');
  await expect(path.getByRole('status')).toHaveText(readout);
}

async function labBlocks(unit: number): Promise<string[]> {
  const worksheet = await readFile(join(repoRoot, `study-bc/practice/unit-${unit}.md`), 'utf8');
  const sections = worksheet.split(/^\*\*Calculator lab — [^\n]+\*\*$/m);
  expect(sections, `one calculator lab in Unit ${unit}`).toHaveLength(2);
  const lab = sections[1]!.split(/^(?:#{1,6} |\*\*Paper route\.\*\*)/m, 1)[0]!;
  return [...lab.matchAll(/^```text\n([\s\S]*?)\n```$/gm)].map(match => match[1]!);
}

test('Unit 9 worksheet inputs draw polar paths, find the angle roots, and evaluate the area @file', async ({ page, appUrl }) => {
  const blocks = await labBlocks(9);
  expect(blocks.map(block => block.split('\n').length)).toEqual([2, 1, 1]);
  const [polar, gap, area] = blocks as [string, string, string];

  const calculator = await openLab(page, appUrl);
  await enterRows(calculator, polar.split('\n'));
  await expect(row(calculator, 1)).toHaveAccessibleDescription('Graphed as polar1');
  await expect(row(calculator, 2)).toHaveAccessibleDescription('Graphed as polar2');
  const graph = calculator.getByRole('img', { name: /^Graph of polar1, polar2\./ });
  await expect(graph).toHaveAttribute('data-render', 'done');

  const path = calculator.getByLabel('Path or sequence', { exact: true });
  await path.selectOption({ label: 'polar1' });
  await trace(calculator, 'theta', '0', 'polar1: theta = 0 radians, r = 5, x = 5, y = 0.');
  await trace(calculator, 'theta', '1', /^polar1: theta = 1 radians, r = 6\.68294\d*,/);
  await path.selectOption({ label: 'polar2' });
  await trace(calculator, 'theta', '0', 'polar2: theta = 0 radians, r = 6, x = 6, y = 0.');
  await trace(calculator, 'theta', '1', /^polar2: theta = 1 radians, r = 5\.08060\d*,/);

  await calculator.getByRole('button', { name: 'Clear all', exact: true }).click();
  await enterRows(calculator, [gap]);
  await calculator.getByLabel('Show', { exact: true }).selectOption({ label: 'Roots' });
  const list = calculator.getByRole('listbox', { name: 'Points found' });
  const roots = list.getByRole('option');
  await expect(roots).toHaveText([/^Root of y1\([\d.]+, 0\)$/, /^Root of y1\([\d.]+, 0\)$/]);
  const [a, b] = (await roots.allTextContents()).map(text => /\(([\d.]+), 0\)/.exec(text)![1]!);
  // Independent angle solutions of sin(theta - pi/4) = -1/(2*sqrt(2)).
  expect(Number(a)).toBeCloseTo(0.4240310394907405, 6);
  expect(Number(b)).toBeCloseTo(4.288357940893949, 6);

  // Feed the displayed roots back to the app. The expected area comes from the hand antiderivative.
  await enterRows(calculator, [`a=${a}`, `b=${b}`, area], 2);
  await expect(row(calculator, 4)).toHaveAccessibleDescription(/^= 41\.20123\d*$/);
});

for (const [unit, result] of [[2, 4], [3, 108], [4, -2], [6, 1.5], [7, 0], [8, 2]] as const) {
  test(`Unit ${unit} worksheet evaluates the hand result in the calculator @file`, async ({ page, appUrl }) => {
    const calculator = await openLab(page, appUrl);
    const inputs = await labBlocks(unit);
    expect(inputs).toHaveLength(1);
    await enterRows(calculator, inputs);
    const field = row(calculator, 1);
    await expect(field).toHaveAccessibleDescription(/^= /);
    const description = await field.evaluate(element => {
      const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
      return ids.map(id => document.getElementById(id)?.textContent).join(' ').trim();
    });
    expect(Number(description.replace(/^= /, '').replace('−', '-'))).toBeCloseTo(result, 6);
  });
}

for (const [unit, radius] of [[1, Math.SQRT2], [5, 2]] as const) {
  test(`Unit ${unit} worksheet finds both crossings in the text list @file`, async ({ page, appUrl }) => {
    const calculator = await openLab(page, appUrl);
    const inputs = await labBlocks(unit);
    expect(inputs).toHaveLength(1);
    await enterRows(calculator, inputs);
    await calculator.getByLabel('Show', { exact: true }).selectOption({ label: 'Roots' });
    const roots = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
    await expect(roots).toHaveCount(2);
    const labels = await roots.allTextContents();
    for (const [index, expected] of [-radius, radius].entries()) {
      const match = /^Root of y1\(([-\d.]+), 0\)$/.exec(labels[index]!.replace('−', '-'));
      expect(Number(match?.[1])).toBeCloseTo(expected, 5);
    }
  });
}

test('Unit 10 worksheet traces three finite geometric sums @file', async ({ page, appUrl }) => {
  const calculator = await openLab(page, appUrl);
  const inputs = await labBlocks(10);
  expect(inputs).toHaveLength(1);
  await enterRows(calculator, inputs);
  await expect(row(calculator, 1)).toHaveAccessibleDescription('Graphed as seq1');
  for (const n of [1, 3, 5]) {
    await trace(calculator, 'n', String(n), `seq1: n = ${n}, term = ${1 - 2 ** -n}.`);
  }
});
