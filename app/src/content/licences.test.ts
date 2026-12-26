import { expect, it } from 'vitest';
import { createLicences } from './licences';

/** A page whose scripts do what `files` says: register a list, register nothing, or fail to load. */
function page(files: Record<string, unknown[] | 'nothing' | 'missing'>) {
  const registry: Record<string, unknown> = {}, injected: string[] = [];
  const licences = createLicences({ registry, async inject(path) {
    injected.push(path);
    const file = files[path];
    if (file === 'missing') throw new Error(path);
    if (file !== 'nothing') registry[path.replace('.js', '')] = file;
  } });
  return { licences, injected };
}

it('reads the list without the texts, and each of them once', async () => {
  const { licences, injected } = page({ 'licences/index.js': [{ id: 'web', packages: [] }], 'licences/texts.js': ['A text.'] });
  expect(await licences.list()).toEqual([{ id: 'web', packages: [] }]);
  await licences.list();
  expect(injected).toEqual(['licences/index.js']);
  expect(await licences.texts()).toEqual(['A text.']);
  await licences.texts();
  expect(injected).toEqual(['licences/index.js', 'licences/texts.js']);
});

it.each(['nothing', 'missing'] as const)('fails on a script that gives %s, and reads it again when asked', async what => {
  const files: Parameters<typeof page>[0] = { 'licences/texts.js': what };
  const { licences } = page(files);
  await expect(licences.texts()).rejects.toThrow();
  files['licences/texts.js'] = ['A text.'];
  expect(await licences.texts()).toEqual(['A text.']);
});
