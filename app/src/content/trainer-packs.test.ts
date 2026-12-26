import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { expect, it } from 'vitest';
import type { TrainerIndex } from './generated/trainer';
import { validateTrainerPackShape } from './generated/validators';
import { createTrainerPackLoader, TrainerPackError } from './trainer-packs';
import { trainerScript } from './trainer-script';

const bank = new URL('../../e2e/fixtures/trainer/compiled/', import.meta.url);
const read = (path: string) => readFileSync(new URL(path, bank), 'utf8');
const register = (text: string, registry: Record<string, unknown>) => { new Function('self', text)({ APCY_DATA: registry }); };

/** A page whose files are the fixture's, except those `changed` replaces; `null` is a file that is not there. */
function page(changed: Record<string, string | null> = {}) {
  const registry: Record<string, unknown> = {};
  const injected: string[] = [];
  const env = {
    registry,
    async inject(path: string) {
      injected.push(path);
      const name = path.replace('trainer/', '');
      const text = name in changed ? changed[name] : read(name);
      if (text === null) throw new Error(path);
      // A script with a syntax error still fires `load`; it just registers nothing.
      try { register(text, registry); } catch { /* reported by the page, not to the loader */ }
    },
  };
  return { loader: createTrainerPackLoader(env), injected, changed };
}

const index = (() => {
  const registry: Record<string, unknown> = {};
  register(read('index.js'), registry);
  return registry['trainer/index'] as TrainerIndex;
})();

it('loads the index, then the pack of each skill when it is wanted, checked against the hash the compiler wrote', async () => {
  const { loader, injected } = page();
  expect((await loader.index()).content_version).toBe(index.content_version);
  expect(injected).toEqual(['trainer/index.js']);
  for (const { id } of index.packs) expect((await loader.pack(id)).id).toBe(id);
  await loader.pack(index.packs[0].id);
  expect(injected).toHaveLength(1 + index.packs.length);
});

it.each([
  ['missing', null],
  ['broken', read('packs/bc-u3-chain.js').slice(0, 2000)],
  ['wrong-hash', read('packs/bc-u3-chain.js').replace('"difficulty":"easy"', '"difficulty":"hard"')],
] as const)('names the skill of a %s pack, leaves the others working and reads it again when asked', async (code, text) => {
  const { loader, changed } = page({ 'packs/bc-u3-chain.js': text });
  const error = await loader.pack('bc-u3-chain').catch(error => error);
  expect(error).toBeInstanceOf(TrainerPackError);
  expect(error).toMatchObject({ code, skill: 'bc-u3-chain' });
  expect(error.message).toContain('bc-u3-chain');
  expect((await loader.pack('cy-3-4')).id).toBe('cy-3-4');
  delete changed['packs/bc-u3-chain.js'];
  expect((await loader.pack('bc-u3-chain')).id).toBe('bc-u3-chain');
});

it('trusts the build for a pack with the listed hash, and still checks a value from elsewhere', async () => {
  const text = trainerScript('trainer/pack/bc-u3-chain', { format: 1, id: 'bc-u3-chain', items: [], sheets: [] });
  const listed = structuredClone(index);
  listed.packs.find(pack => pack.id === 'bc-u3-chain')!.hash = createHash('sha256').update(text).digest('hex');
  const { loader } = page({ 'index.js': trainerScript('trainer/index', listed), 'packs/bc-u3-chain.js': text });
  const taken = await loader.pack('bc-u3-chain');
  expect(taken.items).toEqual([]);
  // The schema wants at least one item, so this would be refused if the loader validated it.
  expect(validateTrainerPackShape(taken)).toBe(false);
});

it('refuses an index that is not its schema', async () => {
  const { loader } = page({ 'index.js': trainerScript('trainer/index', { format: 1 }) });
  await expect(loader.index()).rejects.toMatchObject({ code: 'invalid', skill: null });
});

it('reports a broken index without a skill', async () => {
  await expect(page({ 'index.js': '' }).loader.index()).rejects.toMatchObject({ code: 'broken', skill: null });
});
