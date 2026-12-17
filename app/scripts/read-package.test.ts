import { resolve } from 'node:path';
import { expect, it } from 'vitest';
import { readPackage } from './read-package.ts';

const samples = resolve('../schemas/samples');
it.each(['duplicate-key', 'duplicate-key-nested'])('build rejects %s before parsing', async name => {
  await expect(readPackage(resolve(samples, 'invalid', name + '.json'))).rejects.toThrow(/duplicate key/);
});
it('build requires every referenced figure', async () => {
  await expect(readPackage(resolve(samples, 'invalid/missing-figure.json'))).rejects.toThrow(/ENOENT.*svg/);
  await expect(readPackage(resolve(samples, 'valid/with-figure.json'))).resolves.toHaveProperty('exam');
});
it('build refuses swapped catalogue entries', async () => {
  await expect(readPackage(resolve('../exams/fixtures/fx-mini/package.json'), 'fx-full')).rejects.toThrow(/expected exam fx-full/);
});
