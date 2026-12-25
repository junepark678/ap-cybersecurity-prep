import { expect, it } from 'vitest';
import { TrainerPackError, type TrainerPackErrorCode, type TrainerPackLoader } from '../content/trainer-packs';
import type { TrainerIndex } from '../trainer/types';
import { openBackend } from './trainer-host';

const loader = (index: () => Promise<TrainerIndex>): TrainerPackLoader => ({ index, pack: () => Promise.reject(new Error('unused')) });
const holding = (...ids: string[]) => ({ packs: ids.map(id => ({ id })) }) as TrainerIndex;
/** As little of a browser's storage as the log needs. */
const storage = (values = new Map<string, string>()) => ({
  get length() { return values.size; }, key: (n: number) => [...values.keys()][n] ?? null, getItem: (key: string) => values.get(key) ?? null,
  setItem: (key: string, value: string) => { values.set(key, value); }, removeItem: (key: string) => { values.delete(key); }, clear: () => values.clear(),
}) satisfies Storage;
const fault = (code: TrainerPackErrorCode) => loader(() => Promise.reject(new TrainerPackError(code, null)));

it('opens on the index of a build with questions, and hands on the way to read a pack', async () => {
  const index = holding('bc-u3');
  const from = loader(async () => index);
  const backend = await openBackend(from, storage());
  expect(backend.index).toBe(index);
  expect(backend.pack).toBe(from.pack);
});

it.each(['missing', 'broken'] as const)('has no questions where the index is %s', async code => {
  expect((await openBackend(fault(code), storage())).index).toBeNull();
});

it('has no questions where the index lists no pack', async () => {
  expect((await openBackend(loader(async () => holding()), storage())).index).toBeNull();
});

// A backend that rejects is what the host shows as its failure message, with Try again.
it.each(['wrong-hash', 'invalid'] as const)('fails to open on a %s index', async code => {
  await expect(openBackend(fault(code), storage())).rejects.toMatchObject({ code });
});
