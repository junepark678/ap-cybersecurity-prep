import { expect, it } from 'vitest';
import { TrainerPackError, type TrainerPackErrorCode, type TrainerPackLoader } from '../content/trainer-packs';
import type { TrainerIndex } from '../trainer/types';
import { openBackend } from './trainer-host';

const loader = (index: () => Promise<TrainerIndex>): TrainerPackLoader => ({ index, pack: () => Promise.reject(new Error('unused')) });
const holding = (...ids: string[]) => ({ packs: ids.map(id => ({ id })) }) as TrainerIndex;
const fault = (code: TrainerPackErrorCode) => loader(() => Promise.reject(new TrainerPackError(code, null)));

it('opens on the index of a build with questions, and hands on the way to read a pack', async () => {
  const index = holding('bc-u3');
  const from = loader(async () => index);
  const backend = await openBackend(from);
  expect(backend.index).toBe(index);
  expect(backend.pack).toBe(from.pack);
});

it.each(['missing', 'broken'] as const)('has no questions where the index is %s', async code => {
  expect((await openBackend(fault(code))).index).toBeNull();
});

it('has no questions where the index lists no pack', async () => {
  expect((await openBackend(loader(async () => holding()))).index).toBeNull();
});

// A backend that rejects is what the host shows as its failure message, with Try again.
it.each(['wrong-hash', 'invalid'] as const)('fails to open on a %s index', async code => {
  await expect(openBackend(fault(code))).rejects.toMatchObject({ code });
});
