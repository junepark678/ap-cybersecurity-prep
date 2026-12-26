import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { TrainerPackError, type TrainerPackErrorCode, type TrainerPackLoader } from '../content/trainer-packs';
import type { NativeError } from '../native/types';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../trainer/fakes';
import type { Line, TrainerIndex } from '../trainer/types';
import { arrivedFrom } from '../screens/trainer';
import { holdScreen, IDLE_MS, openBackend, packsArrival } from './trainer-host';
import { appVersion } from './version';

const loader = (index: () => Promise<TrainerIndex>): TrainerPackLoader => ({ index, pack: () => Promise.reject(new Error('unused')) });
const holding = (...ids: string[]) => ({ packs: ids.map(id => ({ id })), skills: [] as TrainerIndex['skills'] }) as TrainerIndex;
/** As little of a browser's storage as the log needs. */
const storage = (values = new Map<string, string>()) => ({
  get length() { return values.size; }, key: (n: number) => [...values.keys()][n] ?? null, getItem: (key: string) => values.get(key) ?? null,
  setItem: (key: string, value: string) => { values.set(key, value); }, removeItem: (key: string) => { values.delete(key); }, clear: () => values.clear(),
}) satisfies Storage;
const fault = (code: TrainerPackErrorCode) => loader(() => Promise.reject(new TrainerPackError(code, null)));

it('opens on the index of a build with questions, and hands on the way to read a pack', async () => {
  const index = holding('bc-u3-chain');
  const from = loader(async () => index);
  const backend = await openBackend(from, null, storage());
  expect(backend.index).toBe(index);
  expect(backend.pack).toBe(from.pack);
});

it('opens the log while the index is still read', async () => {
  let give = (_: TrainerIndex) => {};
  const values = new Map<string, string>();
  const opening = openBackend(loader(() => new Promise(done => { give = done; })), null, storage(values));
  await vi.waitFor(() => expect(values.size).toBeGreaterThan(0));
  give(holding('bc-u3'));
  expect((await opening).index).not.toBeNull();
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
  const bank = loader(async () => holding('sat-rw-c-01'));
  const prefs = { type: 'prefs' as const, minutes: 10 };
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
    expect(lines).toEqual([expect.objectContaining({ type: 'device', name: 'Pixel', platform: 'android', app: appVersion }), expect.objectContaining({ type: 'prefs', minutes: 10 })]);
  });

  it('takes one device record from a new version of the app, and none when it opens again', async () => {
    const native = app(), dev = 'a1'.repeat(8), old = { v: 1, id: 'b2'.repeat(16), dev, seq: 1, t: 1_798_163_441_379, type: 'device', name: 'My phone', platform: 'android', app: '0.1.0', tz: Intl.DateTimeFormat().resolvedOptions().timeZone };
    native.store.files.set('trainer/device.json', JSON.stringify({ v: 1, dev }));
    native.store.files.set('trainer/own/2026-12.jsonl', `${JSON.stringify(old)}\n`);
    for (let start = 0; start < 3; start++) {
      const { log } = await openBackend(bank, native, storage());
      expect(log.lines().map(({ raw }) => JSON.parse(raw) as Record<string, unknown>)).toEqual([old, expect.objectContaining({ type: 'device', name: 'My phone', app: appVersion })]);
    }
  });

  it('holds back the line about arrived progress on a device that has some of its own, also under a new id', async () => {
    const native = app();
    const answer = { type: 'answer' as const, set: 'ab'.repeat(16), n: 1, item: 'sat-rw-c-01-s01', rev: 1, skill: 'sat-rw-c-01', d: 'e' as const, kind: 'choice' as const, given: 'a', ok: true, ms: 1000, why: 'new' as const };
    const backend = await openBackend(bank, native, storage()), { log } = backend;
    expect(backend.arrivalSeen).toBe(false);
    await log.append(answer);
    // What the engine does when it finds another installation with the same id: a copy of this one, or a backup put back.
    await log.rotateDevice();
    expect(arrivedFrom(log.lines(), log.dev), 'the old id now looks like another device').toEqual(['Pixel']);
    expect(backend.arrivalSeen).toBe(true);
    expect((await openBackend(bank, native, storage())).arrivalSeen, 'at the next start').toBe(true);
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

describe('the devices whose progress has arrived', () => {
  const record = (dev: string, type: string, more: object = {}): Line => {
    const line = { v: 1, id: `${dev}${type}`.padEnd(32, '0'), dev, seq: 1, t: 1, type, ...more };
    return { ...line, raw: JSON.stringify(line) } as Line;
  };
  const from = (dev: string, name: string) => [record(dev, 'device', { name }), record(dev, 'answer')];
  const own = record('me', 'device', { name: 'Phone' });

  it('are named, while this one has made no progress of its own', () => {
    expect(arrivedFrom([own], 'me')).toEqual([]);
    expect(arrivedFrom([own, record('me', 'prefs'), ...from('a', 'Laptop'), record('b', 'answer')], 'me')).toEqual(['Laptop', 'another device']);
    expect(arrivedFrom([own, record('a', 'device', { name: 'Laptop' }), record('a', 'prefs')], 'me'), 'goals are no progress').toEqual([]);
    expect(arrivedFrom([own, ...from('a', 'Laptop'), record('me', 'answer')], 'me')).toEqual([]);
    expect(arrivedFrom([own, ...from('a', 'Laptop'), record('me', 'evidence')], 'me'), 'mock exams were taken in here').toEqual([]);
  });
});

describe('the wait for a dropped pack', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });
  const never = new Promise<true>(() => {});
  type View = ReturnType<Parameters<typeof packsArrival>[1]['view']>;
  function sync(first: Partial<View> = {}) {
    let view = { pass: null, review: null, ...first } as View;
    const listeners = new Set<() => void>();
    return {
      view: () => view, listeners,
      subscribe(listener: () => void) { listeners.add(listener); return () => { listeners.delete(listener); }; },
      show(next: Partial<View>) { view = { ...view, ...next }; for (const listener of [...listeners]) listener(); },
    };
  }
  const passed = { pass: { folder: 'missing' } } as unknown as Partial<View>;
  const review = { review: { kind: 'unreadable' } } as unknown as Partial<View>;

  it('is over as soon as the packs have been looked at, also when a pass has ended by then', async () => {
    await expect(packsArrival(Promise.resolve(true), sync())).resolves.toBe(true);
    await expect(packsArrival(Promise.resolve(true), sync(passed))).resolves.toBe(true);
  });

  it.each([['a pass that ended without them', passed], ['a folder that waits to be agreed to', review]])('is over, with no look, at %s', async (_, next) => {
    // Already so, or coming to be so while it is waited for. No time passes in either.
    await expect(packsArrival(never, sync(next))).resolves.toBe(false);
    const later = sync();
    const found = packsArrival(never, later);
    later.show(next);
    await expect(found).resolves.toBe(false);
    expect(later.listeners.size).toBe(0);
  });

  it('gives up after five seconds on a folder that does not answer', async () => {
    let found: boolean | undefined;
    void packsArrival(never, sync()).then(looked => { found = looked; });
    await vi.advanceTimersByTimeAsync(4999);
    expect(found).toBeUndefined();
    await vi.advanceTimersByTimeAsync(1);
    expect(found).toBe(false);
  });
});

describe('the screen', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });

  const open = (hidden = false) => {
    const page = Object.assign(new EventTarget(), { hidden });
    const said: boolean[] = [];
    const see = (shown: boolean) => { page.hidden = !shown; page.dispatchEvent(new Event('visibilitychange')); };
    const release = holdScreen(on => said.push(on), page as unknown as Document);
    return { page, said, see, release };
  };

  it('stays on while the page is used, goes back to the system after a while without a touch, and is held again by the next', () => {
    const { page, said } = open();
    vi.advanceTimersByTime(IDLE_MS - 1);
    page.dispatchEvent(new Event('scroll'));
    vi.advanceTimersByTime(IDLE_MS - 1);
    expect(said).toEqual([true]);
    vi.advanceTimersByTime(1);
    expect(said).toEqual([true, false]);
    page.dispatchEvent(new Event('pointerdown'));
    page.dispatchEvent(new Event('keydown'));
    expect(said).toEqual([true, false, true]);
  });

  it('is not held for a page out of sight, and is let go when the page is left', () => {
    const { said, see, release, page } = open(true);
    vi.advanceTimersByTime(IDLE_MS);
    expect(said).toEqual([]);
    see(true);
    see(false);
    see(true);
    release();
    page.dispatchEvent(new Event('pointerdown'));
    expect(said).toEqual([true, false, true, false]);
    expect(vi.getTimerCount()).toBe(0);
  });
});
