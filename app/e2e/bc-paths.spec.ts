import { readFile, readdir } from 'node:fs/promises';
import { join } from 'node:path';
import type { Locator } from '@playwright/test';
import { parse } from 'yaml';
import { expect, test } from './fixtures.ts';
import { repoRoot } from './support/paths.ts';

type Step = { op: string; expr?: string; exprs?: string[]; at?: string; from?: string; to?: string; interval?: [string, string]; window?: { x: [string, string]; y: [string, string] }; reads: string };
type Item = { id: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[]; parts?: { part: string; slot?: { calculator?: { class?: string } }; calculator_path?: Step[] }[] };
const enabled = process.env.APCY_BC_PATHS === '1';
const dir = join(repoRoot, 'items/calculus-bc/bc-2');

// Expected public readouts are explicit: prose can contain several unrelated numbers.
const expected: Record<string, number> = {
  'bc-2-mcq-b-q01.1': 2.957886,
  'bc-2-mcq-b-q03.1': 0.540302, 'bc-2-mcq-b-q03.2': 0.880689,
  'bc-2-mcq-b-q04.1': 1.233701,
  'bc-2-mcq-b-q05.1': -0.2161468365, 'bc-2-mcq-b-q05.2': 1.772154,
  'bc-2-mcq-b-q06.1': 1.819271,
  'bc-2-mcq-b-q08.1': 4.311726,
  'bc-2-mcq-b-q10.1': 0.693147,
  'bc-2-mcq-b-q12.1': 1.04719755, 'bc-2-mcq-b-q12.2': 14.19692,
  'bc-2-frq-a-q01.b.1': 144.993762, 'bc-2-frq-a-q01.d.1': 2.5487667,
  'bc-2-frq-a-q02.a.1': 1.570796327, 'bc-2-frq-a-q02.a.2': 2.3926991,
  'bc-2-frq-a-q02.b.1': 0.6656854, 'bc-2-frq-a-q02.c.1': -0.8660254,
};

async function activePaths() {
  const files = (await readdir(dir)).filter(name => name.endsWith('.yaml')).sort();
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

const row = (calculator: Locator, n: number) => calculator.getByRole('textbox', { name: `Expression ${n}`, exact: true });

async function visibleValue(calculator: Locator, expression: string): Promise<number> {
  const field = row(calculator, 1);
  await field.fill(expression); await field.press('Enter');
  await expect.poll(async () => {
    const description = await field.evaluate(element => {
      const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
      return ids.map(ref => document.getElementById(ref)?.textContent).join(' ');
    });
    return Number(description.replace('−', '-').match(/=\s*(-?[\d.]+)/)?.[1]);
  }).not.toBeNaN();
  const description = await field.evaluate(element => {
    const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
    return ids.map(ref => document.getElementById(ref)?.textContent).join(' ');
  });
  return Number(description.replace('−', '-').match(/=\s*(-?[\d.]+)/)?.[1]);
}

const displayedPoint = (value: string): number => Number(value.replace('−', '-').match(/\(([-\d.]+),/)?.[1]);

test.describe('BC-2 active calculator paths @file', () => {
  test.skip(!enabled, 'Set APCY_BC_PATHS=1 to run this offline qualification suite.');

  test('runs authored paths through the standalone graphing calculator', async ({ page, appUrl }) => {
    const cases = await activePaths();
    expect(cases.map(item => item.id).sort()).toEqual(Object.keys(expected).sort());
    await page.goto(new URL('gallery-calculator.html', appUrl).href);
    await page.getByRole('group', { name: 'Module calculator policy' }).getByRole('radio', { name: 'Graphing', exact: true }).check();
    const calculator = page.getByRole('region', { name: 'Calculator workspace' });
    await calculator.getByRole('radio', { name: 'Radians', exact: true }).check();
    await calculator.getByRole('button', { name: 'Reset view', exact: true }).click();

    for (const { id, step } of cases) {
      test.info().annotations.push({ type: 'path-step', description: `${id}: ${step.op}` });
      const target = expected[id]!;
      if (step.window) {
        const bounds = calculator.getByRole('group', { name: 'Bounds', exact: true });
        for (const [label, value] of [['x min', step.window.x[0]], ['x max', step.window.x[1]], ['y min', step.window.y[0]], ['y max', step.window.y[1]]] as const) {
          await bounds.getByRole('textbox', { name: label, exact: true }).fill(value);
        }
        await bounds.getByRole('button', { name: 'Apply bounds', exact: true }).click();
        await expect(calculator.getByRole('status').filter({ hasText: /x:/ })).toContainText(step.window.x[0]);
        await expect(calculator.getByRole('status').filter({ hasText: /x:/ })).toContainText(step.window.x[1]);
        await expect(calculator.getByRole('status').filter({ hasText: /y:/ })).toContainText(step.window.y[0]);
        await expect(calculator.getByRole('status').filter({ hasText: /y:/ })).toContainText(step.window.y[1]);
      }
      if (step.op === 'plot') {
        const field = row(calculator, 1);
        await field.fill(step.expr!); await field.press('Enter');
        await expect(field).toHaveAccessibleDescription(/^Graphed as y/);
        await expect(calculator.getByRole('img', { name: /Graph of/ })).toHaveAttribute('data-render', 'done');
        await calculator.getByLabel('Show', { exact: true }).selectOption({ label: 'Roots' });
        const options = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
        await expect.poll(async () => (await options.allTextContents()).some(value => Math.abs(displayedPoint(value) - target) < 1e-4), { message: id }).toBe(true);
        const near = 0.1;
        const before = await visibleValue(calculator, step.expr!.replace(/\bx\b/g, `(${target - near})`));
        const after = await visibleValue(calculator, step.expr!.replace(/\bx\b/g, `(${target + near})`));
        expect(before * after, `${id} sign must change across the plotted zero`).toBeLessThan(0);
      } else if (step.op === 'root' || step.op === 'intersect') {
        for (const [i, expr] of (step.exprs ?? [step.expr!]).entries()) {
          const field = row(calculator, i + 1); await field.fill(expr); await field.press('Enter');
        }
        await calculator.getByLabel('Show', { exact: true }).selectOption({ label: step.op === 'root' ? 'Roots' : 'Intersections' });
        const options = calculator.getByRole('listbox', { name: 'Points found' }).getByRole('option');
        const interval = step.interval?.map(value => value === 'pi' ? Math.PI : Number(value)) as [number, number] | undefined;
        await expect.poll(async () => (await options.allTextContents()).some(value => {
          const x = displayedPoint(value);
          return Math.abs(x - target) < 1e-4 && (!interval || (x >= interval[0] - 1e-4 && x <= interval[1] + 1e-4));
        }), { message: `${id} target in authored interval ${step.interval?.join(' to ') ?? '(unspecified)'}` }).toBe(true);
        if (interval) {
          const endpointDiffs: number[] = [];
          for (const x of interval) {
            const left = await visibleValue(calculator, (step.exprs?.[0] ?? step.expr!).replace(/\bx\b/g, `(${x})`));
            const right = step.op === 'intersect' ? await visibleValue(calculator, step.exprs![1]!.replace(/\bx\b/g, `(${x})`)) : 0;
            endpointDiffs.push(left - right);
          }
          expect(endpointDiffs[0]! * endpointDiffs[1]!, `${id} must cross or touch within its authored interval`).toBeLessThanOrEqual(0);
        }
      } else {
        const expression = step.op === 'derivative' ? `derivative(${step.expr},${step.at})`
          : step.op === 'integral' ? `integral(${step.expr},${step.from},${step.to})` : step.expr!;
        const entered = step.op === 'evaluate' && step.at ? expression.replace(/\bx\b/g, `(${step.at})`) : expression;
        const field = row(calculator, 1); await field.fill(entered); await field.press('Enter');
        await expect.poll(async () => {
          const description = await field.evaluate(element => {
            const ids = element.getAttribute('aria-describedby')?.split(/\s+/) ?? [];
            return ids.map(ref => document.getElementById(ref)?.textContent).join(' ');
          });
          const actual = Number(description.replace('−','-').match(/=\s*(-?[\d.]+)/)?.[1]);
          return Math.abs(actual - target);
        }, { message: `${id} visible calculator readout` }).toBeLessThanOrEqual(5e-5);
      }
      await calculator.getByRole('button', { name: 'Clear all', exact: true }).click();
    }
  });
});
