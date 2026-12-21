import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { parse } from 'yaml';
import { expect, test } from './fixtures.ts';
import { repoRoot } from './support/paths.ts';

type Step = { op: string; expr?: string; exprs?: string[]; at?: string; from?: string; to?: string; interval?: string[]; reads: string };
type Item = { id: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[]; parts?: { part: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[] }[] };
const enabled = process.env.APCY_BC_PATHS === '1';
const dir = join(repoRoot, 'items/calculus-bc/bc-2');

async function activePaths() {
  const files = (await (await import('node:fs/promises')).readdir(dir)).filter(name => name.endsWith('.yaml')).sort();
  const cases: { id: string; step: Step }[] = [];
  for (const file of files) {
    const item = parse(await readFile(join(dir, file), 'utf8')) as Item;
    if (item.slot?.calculator?.class === 'active') for (const [index, step] of (item.calculator_path ?? []).entries()) cases.push({ id: `${item.id}.${index + 1}`, step });
    for (const part of item.parts ?? []) if (part.slot?.calculator?.class === 'active') {
      for (const [index, step] of (part.calculator_path ?? []).entries()) cases.push({ id: `${item.id}.${part.part}.${index + 1}`, step });
    }
  }
  return cases;
}

test.describe('BC-2 active calculator paths @file', () => {
  test.skip(!enabled, 'Set APCY_BC_PATHS=1 to run this offline qualification suite.');

  test('runs authored paths through the standalone graphing calculator', async ({ page, appUrl }) => {
    const cases = await activePaths();
    expect(cases.length).toBeGreaterThan(0);
    await page.goto(new URL('gallery-calculator.html', appUrl).href);
    await page.getByRole('group', { name: 'Module calculator policy' }).getByRole('radio', { name: 'Graphing', exact: true }).check();
    const calculator = page.getByRole('region', { name: 'Calculator workspace' });
    await calculator.getByRole('radio', { name: 'Radians', exact: true }).check();

    let row = 1;
    for (const { id, step } of cases) {
      test.info().annotations.push({ type: 'path-step', description: `${id}: ${step.op}` });
      if (step.op === 'plot') {
        const field = calculator.getByRole('textbox', { name: `Expression ${row}`, exact: true });
        await field.fill(step.expr!); await field.press('Enter');
        await expect(field, id).toHaveAccessibleDescription(/^Graphed as y/);
        await expect(calculator.getByRole('img', { name: /Graph of/ })).toHaveAttribute('data-render', 'done');
        await calculator.getByRole('button', { name: 'Clear all', exact: true }).click(); row = 1;
        continue;
      }
      if (step.op === 'root') {
        const field = calculator.getByRole('textbox', { name: `Expression ${row}`, exact: true });
        await field.fill(step.expr!); await field.press('Enter');
        await calculator.getByLabel('Show', { exact: true }).selectOption({ label: 'Roots' });
        const opts = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
        const expected = Number(step.reads.match(/(-?\d+\.\d+)/g)?.at(-1));
        await expect.poll(async () => (await opts.allTextContents()).some(text => Math.abs(Number(text.match(/\(([-\d.]+),/)?.[1]) - expected) < 1e-4), { message: id }).toBe(true);
        await calculator.getByRole('button', { name: 'Clear all', exact: true }).click(); row = 1;
        continue;
      }
      if (step.op === 'intersect') {
        for (const [i, expr] of step.exprs!.entries()) {
          const field = calculator.getByRole('textbox', { name: `Expression ${i + 1}`, exact: true });
          await field.fill(expr); await field.press('Enter');
        }
        await calculator.getByLabel('Show', { exact: true }).selectOption({ label: 'Intersections' });
        const opts = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
        const expected = Number(step.reads.match(/(-?\d+\.\d+)/g)?.at(-1));
        await expect.poll(async () => (await opts.allTextContents()).some(text => Math.abs(Number(text.match(/\(([-\d.]+),/)?.[1]) - expected) < 1e-4), { message: id }).toBe(true);
        await calculator.getByRole('button', { name: 'Clear all', exact: true }).click(); row = 1;
        continue;
      }
      const expression = step.op === 'derivative' ? `derivative(${step.expr},${step.at})`
        : step.op === 'integral' ? `integral(${step.expr},${step.from},${step.to})` : step.expr!;
      const entered = step.op === 'evaluate' && step.at
        ? expression.replace(/\bx\b/g, `(${step.at})`) : expression;
      const field = calculator.getByRole('textbox', { name: `Expression ${row}`, exact: true });
      await field.fill(entered); await field.press('Enter');
      const expected = Number(step.reads.match(/(-?\d+\.\d+)/g)?.at(-1));
      const description = await field.evaluate(element => {
        const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
        return ids.map(id => document.getElementById(id)?.textContent).join(' ');
      });
      const actual = Number(description.match(/=\s*(-?[\d.]+)/)?.[1]);
      expect(Math.abs(actual - expected), id).toBeLessThanOrEqual(Math.max(0.00002, Math.abs(expected) * 2e-6));
      row++;
    }
  });
});
