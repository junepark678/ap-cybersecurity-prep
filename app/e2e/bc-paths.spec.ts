import type { Locator } from '@playwright/test';
import { activePaths, expected, graphSearches, limitTable, scalarChecks, tolerance, verticalWindow } from '../src/testing/bc-paths.ts';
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

test.describe('BC-2 through BC-5 active calculator paths @file', () => {
  test.skip(process.env.APCY_BC_PATHS !== '1', 'Set APCY_BC_PATHS=1 to run this offline qualification suite.');

  for (const form of ['bc-2', 'bc-3', 'bc-4', 'bc-5']) test(`replays ${form} through the standalone graphing calculator`, async ({ page, appUrl }) => {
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
        const tableXs = form === 'bc-5' ? [start, start + increment, start + 2 * increment] : [-0.001, 0.001];
        for (const [index, x] of tableXs.entries()) {
          const row = rows.nth(form === 'bc-5' ? index : index + 1);
          await expect(row.locator('th')).toHaveText(String(x));
          const reference = form === 'bc-5'
            ? (3 * x + Math.sin(x)) / Math.sqrt(7 * x ** 2 + 4) : target;
          await expect(row.locator('td').first()).toHaveText(String(rounded(reference, form === 'bc-5' ? 9 : 6)));
        }
      } else if (step.op === 'root' || step.op === 'intersect' || step.op === 'plot' || step.op === 'extremum') {
        for (const { range: [left, right], kind, features } of graphSearches(id, step)) {
          const value = (s: string) => s === 'pi' ? Math.PI : s === 'pi/2' ? Math.PI / 2 : Number(s);
          for (const { x } of features) {
            expect(x, id).toBeGreaterThanOrEqual(value(left));
            expect(x, id).toBeLessThanOrEqual(value(right));
          }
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
          const label = kind === 'intersection' ? 'Intersections' : kind === 'root' ? 'Roots' : 'Maxima and minima';
          await calculator.getByLabel('Show', { exact: true }).selectOption({ label });
          const options = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
          for (const { x, y } of features) {
            if (id === 'bc-5-mcq-b-q02.2') {
              const band = calculator.getByRole('listitem').filter({ hasText: /possible root between/ });
              await expect(band).toHaveCount(1);
              const bounds = (await band.innerText()).match(/between ([\d.]+) and ([\d.]+)\.$/);
              const lo = Number(bounds?.[1]);
              const hi = Number(bounds?.[2]);
              expect(lo).toBeLessThanOrEqual(x);
              expect(hi).toBeGreaterThanOrEqual(x);
              expect(hi - lo).toBeLessThanOrEqual(tolerance('root', x));
              continue;
            }
            await expect.poll(async () => (await options.allTextContents()).some(text => {
              if ((kind === 'minimum' || kind === 'maximum') && !text.toLowerCase().includes(kind)) return false;
              const pair = text.replace(/−/g, '-').match(/\(([-\d.]+),\s*([-\d.]+)\)/);
              return rounded(Number(pair?.[1]), 6) === rounded(x, 6)
                && (y === undefined || rounded(Number(pair?.[2]), 6) === rounded(y, 6));
            }), { message: id }).toBe(true);
          }
        }
        if (step.op === 'plot' && id === 'bc-2-mcq-b-q10.1') {
          const probe = (x: number) => step.expr.replace(/\bx\b/g, `(${x})`);
          const before = await enter(calculator, probe(target - 0.1));
          await expect.poll(() => readout(before), { message: `${id} below axis before crossing` }).toBeLessThan(0);
          const after = await enter(calculator, probe(target + 0.1));
          await expect.poll(() => readout(after), { message: `${id} above axis after crossing` }).toBeGreaterThan(0);
        }
      } else {
        for (const { input, reference } of scalarChecks(id, step)) {
          const field = await enter(calculator, input);
          // The UI rounds to twelve significant digits. Vitest checks the unrounded value.
          const rounding = 0.5 * 10 ** (Math.floor(Math.log10(Math.abs(reference))) - 11);
          await expect.poll(async () => Math.abs(await readout(field) - reference), { message: id })
            .toBeLessThanOrEqual(tolerance(step.op, reference) + rounding);
        }
      }
      await calculator.getByRole('button', { name: 'Clear all', exact: true }).click();
    }
  });
});
