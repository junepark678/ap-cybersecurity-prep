// The Trainer's bank in a page (#526): the loader over the fixture packs of the development build, over HTTP and from
// file://, under the shipped policy.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { build } from 'esbuild';
import type { Page } from '@playwright/test';
import type { createTrainerPackLoader, TrainerPackError } from '../src/content/trainer-packs.ts';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { appRoot } from './support/paths.ts';

const registered = (path: string) => {
  const registry: Record<string, unknown> = {};
  new Function('self', readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled', path), 'utf8'))({ APCY_DATA: registry });
  return Object.values(registry)[0];
};
const index = registered('index.js') as { packs: { id: string; file: string }[] };
const lines = index.packs.map(pack => `${pack.id} ${(registered(pack.file) as { items: unknown[] }).items.length}`);

let loader: string;
test.beforeAll(async () => {
  const { outputFiles: [script] } = await build({
    entryPoints: [join(appRoot, 'src/content/trainer-packs.ts')], bundle: true, write: false, format: 'iife', globalName: 'trainerPacks',
  });
  loader = script.text;
});

/** The number of questions of every group's pack, or the code of its failure, as the page's own loader gives it. */
async function load(page: Page, appUrl: string): Promise<string[]> {
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await page.evaluate(`${loader};globalThis.trainerPacks = trainerPacks`);
  return page.evaluate(async () => {
    const packs = (globalThis as unknown as { trainerPacks: { createTrainerPackLoader: typeof createTrainerPackLoader } }).trainerPacks.createTrainerPackLoader();
    return Promise.all((await packs.index()).packs.map(async ({ id }) =>
      `${id} ${await packs.pack(id).then(pack => pack.items.length, (error: TrainerPackError) => error.code)}`));
  });
}

test('loads and checks every group pack under the policy', { tag: '@file' }, async ({ page, appUrl }) => {
  const violations = await recordCspViolations(page);
  expect(await load(page, appUrl)).toEqual(lines);
  expect(await violations()).toEqual([]);
});

// Over HTTP only: from file:// nothing can be intercepted, and the loader's own tests cover the three faults.
test('names a missing, a cut-short and an altered pack and still loads the rest', async ({ page, appUrl }) => {
  const [gone, cut, altered] = index.packs;
  const text = (file: string) => readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled', file), 'utf8');
  await page.route(`**/trainer/${gone.file}`, route => route.fulfill({ status: 404, body: '' }));
  await page.route(`**/trainer/${cut.file}`, route => route.fulfill({ contentType: 'text/javascript', body: text(cut.file).slice(0, 500) }));
  await page.route(`**/trainer/${altered.file}`, route => route.fulfill({ contentType: 'text/javascript',
    body: text(altered.file).replace('"rev":1', '"rev":2') }));
  expect(await load(page, appUrl)).toEqual([`${gone.id} missing`, `${cut.id} broken`, `${altered.id} wrong-hash`, ...lines.slice(3)]);
});
