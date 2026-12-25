import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createSync } from '../sync/engine';
import { fakePrivateStore, fakeSyncFolder } from '../trainer/fakes';
import { openEventLog } from '../trainer/log';
import { openSyncSetup } from '../screens/trainer';

/* What the browser tests cannot time: a pass that is running while another folder is chosen. */
const NOW = Date.UTC(2026, 11, 25, 9);
const answer = (n: number) => ({
  type: 'answer' as const, set: String(n).padStart(32, '0'), n: 1, item: 'bc-u3-chain-s01', rev: 1, skill: 'bc-u3-chain', d: 'e' as const,
  kind: 'choice' as const, given: 'a', ok: true, ms: 1000, why: 'due' as const,
});
let seed = 0;
const random = (bytes: number) => (++seed).toString(16).padStart(bytes * 2, '0');
const describeAs = (name: string) => async () => ({ name, platform: 'linux' as const, app: '1', tz: 'UTC' });

async function device() {
  const store = fakePrivateStore(), shared = new Map<string, string>();
  const log = await openEventLog(store, () => NOW, random, describeAs('Laptop'));
  const folder = fakeSyncFolder(() => log.dev, shared);
  folder.setState('off');
  return { store, shared, log, folder };
}

describe('the sync setup (#536)', () => {
  beforeEach(() => { vi.stubGlobal('document', { visibilityState: 'visible', addEventListener: () => {} }); });
  afterEach(() => { vi.unstubAllGlobals(); });

  it('keeps a pass that began before the choice out of the folder that was chosen', async () => {
    const { store, shared, log, folder } = await device();
    const other = fakePrivateStore();
    await (await openEventLog(other, () => NOW, random, describeAs('Pixel'))).append(answer(1));
    folder.setState('ready');
    let release = () => {};
    const slow = { ...folder, list: vi.fn(folder.list) };
    const setup = openSyncSetup({ log, store, folder: slow, platform: 'linux', clock: () => NOW, createSync });
    await vi.waitFor(() => expect(setup.view().pass?.passedAt).toBe(NOW));
    // The pass lists the old folder, and hears back only after the chooser has closed.
    slow.list.mockImplementationOnce(() => new Promise(done => { release = () => { void folder.list().then(done); }; }));
    const calls = slow.list.mock.calls.length;
    const saved = setup.log.append(answer(2)).then(() => setup.retry());
    await vi.waitFor(() => expect(slow.list.mock.calls.length).toBe(calls + 1));
    shared.clear();
    shared.set('v1/00000000000000aa/2026-12.jsonl', [...other.files].find(([path]) => path.startsWith('trainer/own/'))![1]);
    await setup.choose();
    release();
    await saved;
    expect(setup.view().review).toMatchObject({ kind: 'holds', devices: [{ name: 'Pixel', answers: 1 }] });
    expect(log.lines().filter(({ type }) => type === 'answer')).toHaveLength(1);
    expect([...shared.keys()]).toEqual(['v1/00000000000000aa/2026-12.jsonl']);
    await setup.accept();
    expect(log.lines().filter(({ type }) => type === 'answer')).toHaveLength(2);
    expect(shared.size).toBe(2);
  });
});
