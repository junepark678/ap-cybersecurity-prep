import { readFile } from 'node:fs/promises';
import { join } from 'node:path';
import { build, type Plugin } from 'esbuild';
import { expect, type Locator, type Page } from '@playwright/test';
import { appRoot } from './paths.ts';
import { resumeFromHome, seedSitting, sittingRecord } from './sitting.ts';
import { calculatorText as words, ct } from '../../src/text/calculator.ts';

/**
 * The production calculator tool inside a sitting, in graphing mode (G5 of #348). The app is the shipped `src/main.tsx`,
 * built here with one change: the module's tools say `graphing` where every package today says `off` (screens/frame/tools.ts;
 * no exam package runs a calculator module yet, #339 and #341 bring them). Everything else, the sitting, the frame's
 * Calculator tool, its panel, the workspace and its graph, is the real code. The sitting is the seeded Cybersecurity one, from
 * an empty profile, so the data is the same on every run. The same harness as e2e/graph-points.spec.ts.
 */
const graphingModule: Plugin = {
  name: 'graphing-module',
  setup(builder) {
    builder.onLoad({ filter: /[\\/]src[\\/]screens[\\/]frame[\\/]tools\.ts$/ }, async args => {
      const source = await readFile(args.path, 'utf8');
      const patched = source.replace('return LEGACY_TOOLS;',
        "return Object.freeze({ calculator: Object.freeze({ mode: 'graphing', onEnter: 'keep' }), reference: false }) as ModuleTools;");
      if (patched === source) throw new Error('screens/frame/tools.ts no longer returns LEGACY_TOOLS: update this harness');
      return { contents: patched, loader: 'ts' };
    });
  }
};

let bundle: Promise<string> | null = null;
const appScript = (): Promise<string> => (bundle ??= build({
  entryPoints: [join(appRoot, 'src', 'main.tsx')], bundle: true, write: false, format: 'iife', target: ['es2020', 'safari16.4', 'chrome111'],
  loader: { '.css': 'empty' }, external: ['fonts/*'], define: { __APCY_RELEASE__: 'false' }, plugins: [graphingModule]
}).then(result => result.outputFiles[0]!.text));

/** Opens the seeded sitting `id` from Home in the app with a graphing module, and the Calculator panel in it. */
export async function openGraphingSitting(page: Page, appUrl: string, id: string): Promise<Locator> {
  const script = await appScript();
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: script }));
  await seedSitting(page, sittingRecord({ id }));
  await page.goto(appUrl);
  await resumeFromHome(page, id);
  await expect(page.locator('.ExamFrame')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
  return openCalculator(page);
}

/** Opens the frame's Calculator panel, which a graphing module opens in graphing mode. */
export async function openCalculator(page: Page): Promise<Locator> {
  await page.getByRole('button', { name: words.calculator, exact: true }).click();
  const panel = page.getByRole('dialog', { name: words.calculator });
  await expect(panel).toBeVisible();
  await expect(panel.locator('.Calc')).toHaveAttribute('data-mode', 'graphing');
  return panel;
}

/** The text field of row `number` of the workspace. */
export const rowField = (scope: Locator, number: number): Locator =>
  scope.getByRole('textbox', { name: ct('expressionLabel', { number }), exact: true });
