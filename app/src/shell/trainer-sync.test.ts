import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { createSync } from '../sync/engine';
import { fakePrivateStore, fakeSyncFolder, nativeFailure } from '../trainer/fakes';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import { createSetController } from '../trainer/set';
import { syntheticIndex } from '../trainer/simulate/content';
import { openSyncSetup } from '../screens/trainer';
import type { SyncState } from '../sync/state';

/* What the browser tests cannot time: what happens while a pass is running. */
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

  it.each(['the notice on Start', 'the set'])('writes an answer once when both "Try again" buttons are used, %s first (C4)', async first => {
    const { store, log, folder } = await device();
    const setup = openSyncSetup({ log, store, folder, platform: 'linux', clock: () => NOW, createSync });
    const sets = createSetController({ log: setup.log, store, index: syntheticIndex(), fold: foldLearner, clock: () => NOW, random });
    await sets.start({ mode: 'quick', minutes: 5, program: null, skills: [] });
    store.fail('append', 'no-space');
    await sets.check({ kind: 'choice', given: 'a', ok: true });
    expect(sets.view()).toMatchObject({ phase: 'checked', saved: 'failed' });
    expect(setup.view().unsaved).toBe(true);
    store.fail('append', null);
    if (first === 'the set') await sets.retry();
    await setup.retry();
    // "Continue" puts the set back on screen, where its own button is pressed if it is still there.
    await sets.resume();
    expect(sets.view()).toMatchObject({ phase: 'checked', saved: 'saved' });
    await sets.retry();
    expect(setup.view().unsaved).toBe(false);
    const answers = [...store.files].filter(([path]) => path.startsWith('trainer/own/'))
      .flatMap(([, text]) => text.split('\n')).filter(line => line.includes('"type":"answer"'));
    expect(answers).toHaveLength(1);
  });

  it('does not count a record as in the folder when its file was left for the next pass', async () => {
    const { store, log, folder } = await device();
    folder.setState('ready');
    const busy = { ...folder, append: vi.fn(folder.append) };
    const setup = openSyncSetup({ log, store, folder: busy, platform: 'linux', clock: () => NOW, createSync });
    await vi.waitFor(() => expect(setup.view().pass?.passedAt).toBe(NOW));
    // Another program wrote to the file after the pass had looked. The pass says nothing about it the first time.
    busy.append.mockImplementationOnce(async () => { throw nativeFailure('size-mismatch'); });
    await setup.log.append(answer(1));
    await setup.retry();
    expect(busy.append).toHaveBeenCalled();
    expect(setup.view()).toMatchObject({ pass: { error: null }, waiting: true });
    await setup.retry();
    expect(setup.view()).toMatchObject({ pass: { error: null }, waiting: false });
  });

  it('keeps a change of the goals that was not saved when another one comes after it', async () => {
    const { store, log, folder } = await device();
    const setup = openSyncSetup({ log, store, folder, platform: 'linux', clock: () => NOW, createSync });
    const { append } = store;
    const goals = () => log.lines().filter(({ type }) => type === 'prefs').map(({ raw }) => { const { minutes, stars } = JSON.parse(raw) as { minutes?: number; stars?: object }; return { minutes, stars }; });
    store.append = async () => { throw nativeFailure('no-space'); };
    await expect(setup.log.append({ type: 'prefs', minutes: 10 })).rejects.toThrow();
    await expect(setup.log.append({ type: 'prefs', stars: { 'cy-3-4': true } })).rejects.toThrow();
    expect(setup.view().unsaved).toBe(true);
    store.append = append;
    await setup.retry();
    expect(goals()).toEqual([{ minutes: 10, stars: { 'cy-3-4': true } }]);
    expect(setup.view().unsaved).toBe(false);

    store.append = async () => { throw nativeFailure('no-space'); };
    await expect(setup.log.append({ type: 'prefs', minutes: 20 })).rejects.toThrow();
    store.append = append;
    await setup.log.append({ type: 'prefs', stars: { 'cy-3-4': false } });
    expect(setup.view().unsaved).toBe(false);
    await setup.retry();
    expect(goals().slice(1)).toEqual([{ minutes: 20, stars: { 'cy-3-4': false } }]);
  });

  it('shows nothing of a pass that was shut out while the chooser was open, even if it ends later', async () => {
    const { store, log, folder } = await device();
    folder.setState('ready');
    let settle = (_: 'cancelled') => {};
    const waiting = { ...folder, pick: () => new Promise<'cancelled'>(done => { settle = done; }) };
    // A pass under the test's control: it asks for the folder's state, and ends when told to.
    let state: SyncState = { folder: 'ready', label: 'x', error: null, passedAt: NOW, unsynced: false, devices: [], newer: 0 };
    let ends = () => {}, look = async () => {};
    const setup = openSyncSetup({
      log, store, folder: waiting, platform: 'linux', clock: () => NOW,
      createSync: ({ folder: gated }) => {
        look = async () => { await gated.status().catch(() => { state = { ...state, error: 'missing' }; }); };
        const idle = async () => {};
        return {
          get state() { return state; },
          subscribe(listener) { ends = listener; return () => {}; },
          run: idle, visible: () => {}, answered: () => {}, folderChanged: idle, writeEverything: idle
        };
      }
    });
    await vi.waitFor(() => expect(setup.view().busy).toBeNull());
    await look();
    ends();
    expect(setup.view().pass).toMatchObject({ folder: 'ready', error: null });
    const chosen = setup.choose();
    await look();
    settle('cancelled');
    await chosen;
    ends();
    expect(state.error).toBe('missing');
    expect(setup.view().pass).toMatchObject({ folder: 'ready', error: null });
  });
});
