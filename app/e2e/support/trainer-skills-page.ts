import { readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect } from '../fixtures.ts';
import { expectNoHorizontalOverflow } from '../harness.ts';
import { appRoot } from './paths.ts';
import './trainer-skills-boundary.ts';

/** The page of `trainer-skills-harness.tsx`: the real host over the real log and learner model, with a made-up learner and the fixture's questions. */
const compiled = join(appRoot, 'e2e/fixtures/trainer/compiled');
const INDEX = readFileSync(join(compiled, 'index.js'), 'utf8');
const PACKS = readdirSync(join(compiled, 'packs')).map(name => readFileSync(join(compiled, 'packs', name), 'utf8')).join('\n');

let harness: Promise<string> | undefined;
const script = () => harness ??= build({
  entryPoints: [join(appRoot, 'e2e/support/trainer-skills-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
}).then(({ outputFiles: [file] }) => file.text);

export async function openHarness(page: Page, appUrl: string, options = '') {
  const body = await script();
  await page.addInitScript(`${INDEX}\n${PACKS}`);
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body }));
  await page.goto(`${appUrl}?${options}`);
  await expect(page.getByRole('heading', { level: 1 })).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

export const heading = (page: Page, name: string) => page.getByRole('heading', { level: 1, name, exact: true });
export const button = (page: Page, name: string) => page.getByRole('button', { name, exact: true });
export const go = (page: Page, place: Parameters<NonNullable<Window['progress']>['nav']['go']>[0]) => page.evaluate(to => window.progress!.nav.go(to), place);

/** Nothing leaves the window sideways, on the page or inside its scrolling part, and every control is at least 40 px. */
export async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  expect(await page.evaluate(() => {
    const wide = [...document.querySelectorAll('.Trainer, .Trainer *')].filter(element => {
      const box = element.getBoundingClientRect(), style = getComputedStyle(element);
      if (style.clipPath !== 'none' || box.width === 0 || element.closest('.Blocks__scroll, .Math__scroll, .Math__inline, .PlanFigure__scroll, math')) return false;
      return box.left < -0.5 || box.right > innerWidth + 0.5 || (style.overflowX !== 'visible' && element.scrollWidth > element.clientWidth + 1);
    });
    const small = [...document.querySelectorAll('.Trainer button, .Trainer label:has(input)')].filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 40 || box.height < 40);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className) };
  })).toEqual({ wide: [], small: [] });
  // Progress and the numbers of a skill give shares of right answers, each with its count (#677).
  expect(await page.evaluate(() => [...document.querySelectorAll('.Trainer :not(style)')].flatMap(element => element.closest('.Numbers, .SkillPage__numbers') ? [] : [...element.childNodes].filter(({ nodeType }) => nodeType === 3).map(node => node.nodeValue)).join(' ')), 'no share').not.toMatch(/%/);
  expect(await page.evaluate(() => document.querySelector('.Trainer')!.textContent), 'no score or comparison').not.toMatch(/\bpercentile|\bpredict|\bscore|\bstreak/i);
}
