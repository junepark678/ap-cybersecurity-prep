import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { TrainerPackError, type TrainerPackErrorCode, type TrainerPackLoader } from '../content/trainer-packs';
import type { NativeError } from '../native/types';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../trainer/fakes';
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
  const backend = await openBackend(from, null, storage());
  expect(backend.index).toBe(index);
  expect(backend.pack).toBe(from.pack);
});

it.each(['missing', 'broken'] as const)('has no questions where the index is %s', async code => {
  expect((await openBackend(fault(code), null, storage())).index).toBeNull();
});

it('has no questions where the index lists no pack', async () => {
  expect((await openBackend(loader(async () => holding()), null, storage())).index).toBeNull();
});

// A backend that rejects is what the host shows as its failure message, with Try again.
it.each(['wrong-hash', 'invalid'] as const)('fails to open on a %s index', async code => {
  await expect(openBackend(fault(code), null, storage())).rejects.toMatchObject({ code });
});

describe('the store', () => {
  beforeEach(() => { vi.stubGlobal('document', { visibilityState: 'visible', addEventListener: () => {} }); });
  afterEach(() => { vi.unstubAllGlobals(); });
  const bank = loader(async () => holding('sat-rw-c'));
  const prefs = { type: 'prefs' as const, programs: { cy: { on: true, exam: null }, bc: { on: true, exam: null }, 'sat-rw': { on: true, exam: null }, 'sat-math': { on: true, exam: null } }, minutes: 10, stars: [] };
  const app = () => {
    const store = fakePrivateStore(), folder = fakeSyncFolder(() => '');
    folder.setState('off');
    return { store, folder, device: fakeDeviceHost({ name: 'Pixel', platform: 'android', app: '0.2.0' }) };
  };

  it('is the app\'s own files inside the app, with sync over them, and nothing goes to the browser\'s storage', async () => {
    const native = app(), values = new Map<string, string>();
    const backend = await openBackend(bank, native, storage(values));
    await backend.log.append(prefs);
    expect(values.size).toBe(0);
    expect(backend.device).toBe(native.device);
    expect(backend.sync!.log, 'what is written passes through sync').toBe(backend.log);
    expect(backend.sync!.platform).toBe('android');
    const lines = [...native.store.files].flatMap(([path, text]) => path.startsWith('trainer/own/') ? text.trimEnd().split('\n') : []).map(line => JSON.parse(line) as Record<string, unknown>);
    expect(lines).toEqual([expect.objectContaining({ type: 'device', name: 'Pixel', platform: 'android', app: '0.2.0' }), expect.objectContaining({ type: 'prefs', minutes: 10 })]);
  });

  it('is the browser\'s storage in a browser, which has no sync', async () => {
    const values = new Map<string, string>();
    const backend = await openBackend(bank, null, storage(values));
    await backend.log.append(prefs);
    expect([backend.sync, backend.device]).toEqual([undefined, undefined]);
    expect([...values.keys()].some(key => key.includes('trainer/own/'))).toBe(true);
  });

  it.each<[string, (native: ReturnType<typeof app>, code: NativeError) => void]>([
    ['cannot be listed', ({ store }, code) => store.fail('list', code)],
    ['cannot be written', ({ store }, code) => store.fail('replace', code)],
    ['does not say what device it is', ({ device }, code) => { device.info = () => Promise.reject(Object.assign(new Error(code), { code })); }],
  ])('fails to open where the app\'s own %s, and opens when asked again', async (_name, breaks) => {
    const native = app(), values = new Map<string, string>(), { info } = native.device;
    breaks(native, 'io');
    await expect(openBackend(bank, native, storage(values))).rejects.toMatchObject({ code: 'io' });
    expect(values.size, 'the browser\'s storage is no way out').toBe(0);
    native.store.fail('list', null);
    native.store.fail('replace', null);
    native.device.info = info;
    expect((await openBackend(bank, native, storage(values))).sync).toBeDefined();
  });
});
