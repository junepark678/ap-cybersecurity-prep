import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect } from '../fixtures.ts';
import { expectNoHorizontalOverflow } from '../harness.ts';
import { appRoot } from './paths.ts';
import './trainer-boundary.ts';

/** What the specs of the sheets and of the focus sessions share (#533), over the harness of the question screen (#532). */
export const SIZES = [[360, 640], [412, 915], [960, 540], [1440, 900]] as const;
/** Longer than the time in which a second tap is taken for a slip. */
const SETTLED = 400;

export async function buildHarness(): Promise<string> {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'e2e/support/trainer-set-harness.tsx')], bundle: true, write: false, jsx: 'automatic', jsxImportSource: 'preact', loader: { '.css': 'empty' },
    plugins: [{ name: 'test-picker', setup: ({ onResolve }) => {
      onResolve({ filter: /^\.\/picker$/ }, ({ importer }) => importer.endsWith('/trainer/set.ts') ? { path: join(appRoot, 'e2e/support/trainer-set-picker.ts') } : null);
    } }],
  });
  return script.text;
}

export async function openTrainer(page: Page, appUrl: string, harness: string, query = '') {
  await page.route('**/app.js', route => route.fulfill({ contentType: 'application/javascript', body: harness }));
  await page.goto(`${appUrl}?${query}`);
  await expect(button(page, 'Sheets')).toBeVisible();
  await page.evaluate(() => document.fonts.ready);
}

export const button = (page: Page, name: string | RegExp) => page.getByRole('button', typeof name === 'string' ? { name, exact: true } : { name });
export const title = (page: Page, name: string | RegExp) => page.getByRole('heading', typeof name === 'string' ? { level: 1, name, exact: true } : { level: 1, name });
export const primary = (page: Page) => page.locator('.TrainerButton--primary');
export const settle = (page: Page) => page.waitForTimeout(SETTLED);

/** The records of that type in the browser's own log, oldest first. */
export const records = (page: Page, type: string) => page.evaluate(wanted => Object.entries(localStorage)
  .filter(([key]) => key.includes('trainer/own/')).flatMap(([, value]) => value.slice(value.indexOf(':') + 1).trimEnd().split('\n'))
  .map(line => JSON.parse(line)).filter(record => record.type === wanted), type);
export const breakStore = (page: Page, failure: 'no-space' | null) => page.evaluate(code => { window.trainerSet!.failure = code; }, failure);
export const strength = (page: Page, skill: string) => page.evaluate(id => window.trainerRun!.strength(id), skill);

/** Puts the app in the background, or back. */
export const setHidden = (page: Page, hidden: boolean) => page.evaluate(value => {
  Object.defineProperty(document, 'hidden', { configurable: true, get: () => value });
  document.dispatchEvent(new Event('visibilitychange'));
}, hidden);

/** Until the page has stopped scrolling. */
export const still = (page: Page) => page.locator('.TrainerPage').evaluate(element => new Promise<void>(done => {
  let top = -1;
  const look = () => { if (element.scrollTop === top) done(); else { top = element.scrollTop; setTimeout(look, 80); } };
  look();
}));

/** Nothing runs out of the window sideways or over a neighbour, and every control is big enough for a thumb. */
export async function expectFits(page: Page) {
  await expectNoHorizontalOverflow(page);
  const problems = await page.evaluate(() => {
    const inScroller = (element: Element) => !!element.parentElement?.closest('.Blocks__scroll, .Math__scroll, .Math__inline[data-wide], .PlanFigure__scroll, .TrainerSet__announcer');
    const wide = [...document.querySelectorAll('.Trainer *')].filter(element => {
      const box = element.getBoundingClientRect();
      return box.width > 0 && !inScroller(element) && (box.left < -0.5 || box.right > innerWidth + 0.5);
    });
    // A checkbox or a radio is as big as the label around it.
    const small = [...document.querySelectorAll('.Trainer button, .Trainer [role="radio"], .Trainer input')].map(element => element.closest('label') ?? element).filter(element => {
      const box = element.getBoundingClientRect();
      return element.checkVisibility() && (box.width < 44 || box.height < 44);
    });
    return { wide: wide.map(element => element.className || element.tagName), small: small.map(element => element.className || element.tagName) };
  });
  expect(problems).toEqual({ wide: [], small: [] });
  expect(await page.locator('.Trainer').evaluate(frame => [frame.scrollTop, frame.scrollHeight - frame.clientHeight]), 'only the page scrolls, not its frame').toEqual([0, 0]);
}
