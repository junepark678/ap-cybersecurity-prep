import type { Locator } from '@playwright/test';
import { activePaths, expected, limitTable, scalarInput, tolerance, verticalWindow } from '../src/testing/bc-paths.ts';
import { expect, test } from './fixtures.ts';

const row = (calculator: Locator, n: number) => calculator.getByRole('textbox', { name: `Expression ${n}`, exact: true });

async function enter(calculator: Locator, expression: string, n = 1) {
  const field = row(calculator, n);
  await field.fill(expression);
  await field.press('Enter');
  return field;
}

async function readout(field: Locator) {
  const description = await field.evaluate(element => {
    const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
    return ids.map(ref => document.getElementById(ref)?.textContent).join(' ');
  });
  return Number(description.replace('−', '-').match(/=\s*(-?[\d.]+(?:e[+-]?\d+)?)/i)?.[1]);
}

function rounded(value: number, digits: number) {
  return Number(value.toPrecision(digits));
}

test.describe('BC-2, BC-3, and BC-4 active calculator paths @file', () => {
  test.skip(process.env.APCY_BC_PATHS !== '1', 'Set APCY_BC_PATHS=1 to run this offline qualification suite.');

  for (const form of ['bc-2', 'bc-3', 'bc-4']) test(`replays ${form} through the standalone graphing calculator`, async ({ page, appUrl }) => {
    await page.goto(new URL('gallery-calculator.html', appUrl).href);
    await page.getByRole('group', { name: 'Module calculator policy' }).getByRole('radio', { name: 'Graphing', exact: true }).check();
    const calculator = page.getByRole('region', { name: 'Calculator workspace' });
    await calculator.getByRole('radio', { name: 'Radians', exact: true }).check();

    const paths = activePaths(form);
    expect(paths.map(item => item.id).sort()).toEqual(Object.keys(expected).filter(key => key.startsWith(`${form}-`)).sort());
    for (const { id, step } of paths) {
      test.info().annotations.push({ type: 'path-step', description: `${id}: ${step.op}` });
      const target = expected[id]!;
      if (step.op === 'table') {
        const { start, step: increment } = limitTable(step.reads);
        await enter(calculator, step.expr);
        await calculator.getByLabel('Start x', { exact: true }).fill(String(start));
        await calculator.getByLabel('Step', { exact: true }).fill(String(increment));
        await calculator.getByRole('button', { name: 'Update table', exact: true }).click();
        const rows = calculator.locator('.Graph__table tbody tr');
        for (const [index, x] of [-0.001, 0.001].entries()) {
          const row = rows.nth(index + 1);
          await expect(row.locator('th')).toHaveText(String(x));
          await expect(row.locator('td').first()).toHaveText(String(rounded(target, 6)));
        }
      } else if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot' || step.op === 'extremum') {
        // BC-2 B10 specifies a crossing without an interval. Zoom in around it.
        const [left, right] = step.op === 'plot' ? ['-1', '2'] : step.interval;
        const value = (s: string) => s === 'pi' ? Math.PI : Number(s);
        expect(target, id).toBeGreaterThanOrEqual(value(left));
        expect(target, id).toBeLessThanOrEqual(value(right));
        await calculator.getByLabel('x min', { exact: true }).fill(left);
        await calculator.getByLabel('x max', { exact: true }).fill(right);
        const [yMin, yMax] = verticalWindow(id, step);
        const bottom = String(yMin);
        const top = String(yMax);
        await calculator.getByLabel('y min', { exact: true }).fill(bottom);
        await calculator.getByLabel('y max', { exact: true }).fill(top);
        await calculator.getByRole('button', { name: 'Apply bounds', exact: true }).click();
        await expect(calculator.locator('.Graph__view')).toContainText(
          `Showing x from ${rounded(value(left), 6)} to ${rounded(value(right), 6)} and y from ${bottom} to ${top}`
        );

        const expressions = step.op === 'intersect' ? step.exprs : [step.expr];
        for (const [i, expr] of expressions.entries()) {
          const field = await enter(calculator, expr, i + 1);
          if (step.op === 'plot') await expect(field).toHaveAccessibleDescription(/^Graphed as y/);
        }
        await expect(calculator.getByRole('img', { name: /Graph of/ })).toHaveAttribute('data-render', 'done');
        await calculator.getByLabel('Show', { exact: true }).selectOption({ label: step.op === 'intersect' ? 'Intersections' : step.op === 'extremum' || step.op === 'plot' ? 'Maxima and minima' : 'Roots' });
        const options = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
        await expect.poll(async () => {
          const contents = await options.allTextContents();
          if (step.op === 'plot') {
            const minima = contents.filter(text => /minimum/i.test(text)).map(text => Number(text.replace('−', '-').match(/\(([-\d.]+),/)?.[1]));
            return minima.some(x => x < 0) && minima.some(x => rounded(x, 6) === rounded(target, 6));
          }
          return contents.some(text => {
          if ((step.op === 'extremum' || step.op === 'plot') && !/minimum/i.test(text)) return false;
          const x = Number(text.replace('−', '-').match(/\(([-\d.]+),/)?.[1]);
          return rounded(x, 6) === rounded(target, 6);
          });
        }, { message: id }).toBe(true);

        if (step.op === 'extremum') {
          const reported = /approximately ([−-]?[\d.]+)/.exec(step.reads)?.[1]?.replace('−', '-');
          expect(reported, id).toBeDefined();
          const value = await readout(await enter(calculator, step.expr.replace(/\bx\b/g, `(${target})`)));
          expect(Math.abs(value - Number(reported)), id).toBeLessThanOrEqual(1e-6);
          await calculator.getByRole('button', { name: 'Clear all', exact: true }).click();
          continue;
        }
        if (step.op === 'plot') {
          const probe = (x: number) => step.expr.replace(/\bx\b/g, `(${x})`);
          const before = await enter(calculator, probe(target - 0.1));
          await expect.poll(() => readout(before), { message: `${id} below axis before crossing` }).toBeLessThan(0);
          const after = await enter(calculator, probe(target + 0.1));
          await expect.poll(() => readout(after), { message: `${id} above axis after crossing` }).toBeGreaterThan(0);
        }
      } else {
        const field = await enter(calculator, scalarInput(step));
        // The UI rounds to twelve significant digits. Vitest checks the unrounded value.
        const rounding = 0.5 * 10 ** (Math.floor(Math.log10(Math.abs(target))) - 11);
        await expect.poll(async () => Math.abs(await readout(field) - target), { message: id })
          .toBeLessThanOrEqual(tolerance(step.op, target) + rounding);
      }
      await calculator.getByRole('button', { name: 'Clear all', exact: true }).click();
    }
  });
});
