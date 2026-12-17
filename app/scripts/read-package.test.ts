import { resolve } from 'node:path';
import { expect, it } from 'vitest';
import { installedExams, readPackage } from './read-package.ts';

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

it('limits import metadata to one-point ids from the installed exam builds', async () => {
  for (const release of [false, true]) {
    const { packages, define } = await installedExams(release);
    const expected = Object.fromEntries(packages.map(pack => [pack.exam + ':' + pack.exam_hash,
      pack.answers.scoring.parts.flatMap(p => p.earn_rules.filter(r => r.points === 1)
        .map(r => (p.sub ? p.part + '.' + p.sub : p.part) + '.' + r.id))]));
    expect(JSON.parse(define.__ATTEMPT_CRITERIA__)).toEqual(expected);
  }
}, 60_000); // A populated release also runs the compiler and the council checks.
