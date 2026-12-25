// The Trainer's bank in a page (#526), over HTTP and from file://, under the shipped policy: the loader on a page of its
// own over the development build's fixture packs, and the build's Trainer page opening on them.
import { cpSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { appRoot, distDir, outDir } from './support/paths.ts';
import { trainerText } from '../src/text/trainer.ts';

const compiled = (path: string) => readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled', path), 'utf8');
const registered = (path: string) => {
  const registry: Record<string, unknown> = {};
  new Function('self', compiled(path))({ APCY_DATA: registry });
  return Object.values(registry)[0];
};
const index = registered('index.js') as { packs: { id: string; file: string }[] };
const lines = index.packs.map(pack => `${pack.id} ${(registered(pack.file) as { items: unknown[] }).items.length}`);

/** The Trainer's own page, its policy included, with the harness in place of the app. */
const html = readFileSync(join(appRoot, 'index-trainer.html'), 'utf8')
  .replace('<link rel="stylesheet" href="app.css">', '').replace('"app.js"', '"trainer-packs-harness.js"');

let harness: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({ entryPoints: [join(appRoot, 'e2e/support/trainer-packs-harness.ts')], bundle: true, write: false });
  harness = script.text;
});

/**
 * Opens the harness beside the build's bank. `faults` replaces files of the bank, `null` being a file that is not there:
 * over HTTP by answering for them, from file:// in a copy of the bank, where nothing can be intercepted.
 */
async function openHarness(page: Page, appUrl: string, folder: string, faults: Record<string, string | null> = {}) {
  if (!appUrl.startsWith('file:')) {
    await page.route('**/trainer-packs-harness.html', route => route.fulfill({ contentType: 'text/html', body: html }));
    await page.route('**/trainer-packs-harness.js', route => route.fulfill({ contentType: 'text/javascript', body: harness }));
    for (const [file, body] of Object.entries(faults))
      await page.route(`**/trainer/${file}`, route => body === null ? route.fulfill({ status: 404, body: '' }) : route.fulfill({ contentType: 'text/javascript', body }));
    await page.goto(new URL('trainer-packs-harness.html', appUrl).href);
    return;
  }
  const root = join(outDir(), 'file root', folder);
  rmSync(root, { recursive: true, force: true });
  mkdirSync(root, { recursive: true });
  cpSync(join(distDir(), 'trainer'), join(root, 'trainer'), { recursive: true });
  for (const [file, body] of Object.entries(faults)) {
    if (body === null) rmSync(join(root, 'trainer', file));
    else writeFileSync(join(root, 'trainer', file), body);
  }
  writeFileSync(join(root, 'trainer-packs-harness.html'), html);
  writeFileSync(join(root, 'trainer-packs-harness.js'), harness);
  await page.goto(pathToFileURL(join(root, 'trainer-packs-harness.html')).href);
}

test('loads and checks every group pack under the policy', { tag: '@file' }, async ({ page, appUrl }, testInfo) => {
  const violations = await recordCspViolations(page);
  await openHarness(page, appUrl, `trainer packs ü ${testInfo.workerIndex}`);
  await expect(page.getByRole('listitem')).toHaveCount(1 + lines.length);
  expect((await page.getByRole('listitem').allTextContents()).slice(1)).toEqual(lines);
  expect(await violations()).toEqual([]);
});

test('names a missing, a cut-short and an altered pack and still loads the rest', { tag: '@file' }, async ({ page, appUrl }, testInfo) => {
  const [gone, cut, altered] = index.packs;
  await openHarness(page, appUrl, `trainer faults ü ${testInfo.workerIndex}`, {
    [gone.file]: null,
    [cut.file]: compiled(cut.file).slice(0, 500),
    [altered.file]: compiled(altered.file).replace('"rev":1', '"rev":2'),
  });
  await expect(page.getByRole('listitem')).toHaveText([/^[a-f0-9]+$/, `${gone.id} missing`, `${cut.id} broken`,
    `${altered.id} wrong-hash`, ...lines.slice(3)]);
});

test('the Trainer page opens on Start with the fixture packs', { tag: '@file' }, async ({ page, appUrl }) => {
  const violations = await recordCspViolations(page);
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await expect(page.getByRole('heading', { level: 1, name: trainerText.area, exact: true })).toBeVisible();
  await expect(page.getByRole('button', { name: /^Start 5 minutes/ })).toBeVisible();
  await expect(page.getByText(trainerText.noQuestions)).toHaveCount(0);
  expect(await violations()).toEqual([]);
});
