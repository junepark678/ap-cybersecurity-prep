// The Trainer's bank in a page (#526): the development build's Trainer page over the fixture packs, over HTTP and from
// file://, under the shipped policy. The page is a stub until #531.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { expect, recordCspViolations, test } from './fixtures.ts';
import { appRoot } from './support/paths.ts';

const registered = (path: string) => {
  const registry: Record<string, unknown> = {};
  new Function('self', readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled', path), 'utf8'))({ APCY_DATA: registry });
  return Object.values(registry)[0];
};
const index = registered('index.js') as { packs: { id: string; file: string }[] };
const lines = index.packs.map(pack => `${pack.id} ${(registered(pack.file) as { items: unknown[] }).items.length}`);

test('loads and checks every group pack under the policy', { tag: '@file' }, async ({ page, appUrl }) => {
  const violations = await recordCspViolations(page);
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await expect(page.getByRole('listitem')).toHaveCount(1 + lines.length);
  expect((await page.getByRole('listitem').allTextContents()).slice(1)).toEqual(lines);
  expect(await violations()).toEqual([]);
});

test('names a missing, a cut-short and an altered pack and still loads the rest', { tag: '@file' }, async ({ page, appUrl }) => {
  // Over file:// nothing can be intercepted, so the loader's own tests cover the three faults there.
  test.skip(appUrl.startsWith('file:'));
  const [gone, cut, altered] = index.packs;
  const text = (file: string) => readFileSync(join(appRoot, 'e2e/fixtures/trainer/compiled', file), 'utf8');
  await page.route(`**/trainer/${gone.file}`, route => route.fulfill({ status: 404, body: '' }));
  await page.route(`**/trainer/${cut.file}`, route => route.fulfill({ contentType: 'text/javascript', body: text(cut.file).slice(0, 500) }));
  await page.route(`**/trainer/${altered.file}`, route => route.fulfill({ contentType: 'text/javascript',
    body: text(altered.file).replace('"rev":1', '"rev":2') }));
  await page.goto(new URL('gallery-trainer.html', appUrl).href);
  await expect(page.getByRole('listitem')).toHaveText([/^[a-f0-9]+$/, `${gone.id} missing`, `${cut.id} broken`,
    `${altered.id} wrong-hash`, ...lines.slice(3)]);
});
