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
    let settle: ((_: 'cancelled') => void) | null = null;
    const waiting = { ...folder, pick: () => new Promise<'cancelled'>(done => { settle = done; }) };
    // A pass under the test's control: it asks for the folder's state, and ends when told to.
    let state: SyncState = { folder: 'ready', label: 'x', error: null, passedAt: NOW, unsynced: false, devices: [], newer: 0, lacking: [] };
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
    // The chooser opens once the note that a folder is being chosen is written.
    await vi.waitFor(() => expect(settle).not.toBeNull());
    settle!('cancelled');
    await chosen;
    ends();
    expect(state.error).toBe('missing');
    expect(setup.view().pass).toMatchObject({ folder: 'ready', error: null });
  });
});

describe('the question about a folder that was chosen (#687)', () => {
  beforeEach(() => { vi.stubGlobal('document', { visibilityState: 'visible', addEventListener: () => {} }); });
  afterEach(() => { vi.unstubAllGlobals(); });

  type Parts = Awaited<ReturnType<typeof device>>;
  const KEPT = 'trainer/sync.json';
  /** The question names what the folder holds: this device's own records, and the other's that are new here. */
  const QUESTION = { kind: 'holds', devices: [{ name: 'Laptop', answers: 1 }, { name: 'Pixel', answers: 1 }] };
  const kept = ({ store }: Pick<Parts, 'store'>) => JSON.parse(store.files.get(KEPT) ?? '{}') as { missing?: object; choosing?: boolean };
  const answers = ({ log }: Pick<Parts, 'log'>) => log.lines().filter(({ type }) => type === 'answer').length;
  /** A start of the app, as far as its look at the folder. */
  async function started({ store, log, folder }: Pick<Parts, 'store' | 'log'> & { folder: Parts['folder'] | Parameters<typeof openSyncSetup>[0]['folder'] }) {
    const setup = openSyncSetup({ log, store, folder, platform: 'linux', clock: () => NOW, createSync });
    await vi.waitFor(() => expect(setup.view().busy).toBeNull());
    return setup;
  }
  /**
   * A device that used the folder and stopped, and now chooses it again. Its own records are there, and one of another
   * device that it does not hold. The question is on the screen, and that is where the app is closed.
   */
  async function asked() {
    const parts = await device();
    const { store, shared, log, folder } = parts;
    folder.setState('ready');
    const first = await started(parts);
    await first.log.append(answer(1));
    await first.retry();
    expect([...shared.keys()]).toEqual([`v1/${log.dev}/2026-12.jsonl`]);
    await first.stop();
    const other = fakePrivateStore();
    await (await openEventLog(other, () => NOW, random, describeAs('Pixel'))).append(answer(2));
    shared.set('v1/00000000000000aa/2026-12.jsonl', [...other.files].find(([path]) => path.startsWith('trainer/own/'))![1]);
    await first.choose();
    expect(first.view().review).toMatchObject({ kind: 'holds' });
    expect(kept(parts).choosing).toBe(true);
    expect(answers(parts)).toBe(1);
    return { ...parts, before: new Map(shared), log: await openEventLog(store, () => NOW, random, describeAs('Laptop')) };
  }

  it('is asked again at the next start, though the folder holds records of this device', async () => {
    const parts = await asked();
    const again = await started(parts);
    expect(again.view().review).toMatchObject(QUESTION);
    // No pass gets at the folder before the yes.
    await again.retry();
    expect(answers(parts)).toBe(1);
    expect(parts.shared).toEqual(parts.before);
    expect(kept(parts).choosing).toBe(true);
    await again.accept();
    expect(answers(parts)).toBe(2);
    // The yes took the note away, and the start after it asks nothing.
    expect(kept(parts)).not.toHaveProperty('choosing');
    expect((await started(parts)).view()).toMatchObject({ review: null, pass: { folder: 'ready', error: null } });
  });

  it.each(['missing', 'no-permission', 'read-only'] as const)('stays closed while the folder is %s at the start, says so, and asks when it is back', async state => {
    const parts = await asked();
    parts.folder.setState(state);
    const again = await started(parts);
    expect(again.view()).toMatchObject({ review: null, pass: { folder: state, error: null } });
    await again.retry();
    expect(again.view()).toMatchObject({ review: null, pass: { folder: state } });
    parts.folder.setState('ready');
    // The next pass finds the gate closed, and has the folder looked at.
    await again.retry();
    await vi.waitFor(() => expect(again.view().review).toMatchObject(QUESTION));
    await again.retry();
    expect(answers(parts)).toBe(1);
    expect(parts.shared).toEqual(parts.before);
    expect(kept(parts).choosing).toBe(true);
    await again.accept();
    expect(answers(parts)).toBe(2);
  });

  it('stays closed when the folder cannot be looked at when the app starts', async () => {
    const parts = await asked();
    parts.folder.fail('status', 'io');
    const again = await started(parts);
    expect(again.view().review).toMatchObject({ kind: 'unreadable' });
    parts.folder.fail('status', null);
    await again.retry();
    expect(answers(parts)).toBe(1);
    expect(parts.shared).toEqual(parts.before);
    // The start after that asks.
    expect((await started(parts)).view().review).toMatchObject({ kind: 'holds' });
  });

  it('goes by the folder\'s devices when there is no note, as an app that was updated has none', async () => {
    const parts = await asked();
    parts.store.files.set(KEPT, '{"v":1,"missing":{}}\n');
    const again = await started(parts);
    await vi.waitFor(() => expect(again.view().pass?.passedAt).toBe(NOW));
    expect(again.view().review).toBeNull();
  });

  it('opens no chooser when the note cannot be written', async () => {
    const parts = await device();
    const pick = vi.spyOn(parts.folder, 'pick');
    const setup = await started(parts);
    parts.store.fail('replace', 'no-space');
    await setup.choose();
    expect(pick).not.toHaveBeenCalled();
    expect(setup.view()).toMatchObject({ failed: 'choose', review: null, pass: { folder: 'off' } });
    parts.store.fail('replace', null);
    await setup.choose();
    expect(pick).toHaveBeenCalledOnce();
  });

  it('has the note while the chooser is open, and none after a folder that is used without a question', async () => {
    const parts = await device();
    let during: unknown;
    const { pick } = parts.folder;
    parts.folder.pick = async () => {
      during = kept(parts).choosing;
      return pick();
    };
    const setup = await started(parts);
    await setup.choose();
    expect(during).toBe(true);
    expect(setup.view()).toMatchObject({ review: null, pass: { folder: 'ready', error: null } });
    expect(kept(parts)).not.toHaveProperty('choosing');
  });

  it('takes the note away when nothing was chosen, unless a question is still open', async () => {
    const parts = await device();
    const { pick } = parts.folder;
    let cancel = true, during: unknown;
    parts.folder.pick = async () => {
      during = kept(parts).choosing;
      return cancel ? 'cancelled' : pick();
    };
    const setup = await started(parts);
    await setup.choose();
    expect(during).toBe(true);
    expect(kept(parts)).not.toHaveProperty('choosing');
    expect(setup.view()).toMatchObject({ review: null, pass: { folder: 'off' } });

    // A folder with a record that is not held here: the question. Then the chooser again, and nothing chosen.
    const other = fakePrivateStore();
    await (await openEventLog(other, () => NOW, random, describeAs('Pixel'))).append(answer(2));
    parts.shared.set('v1/00000000000000aa/2026-12.jsonl', [...other.files].find(([path]) => path.startsWith('trainer/own/'))![1]);
    cancel = false;
    await setup.choose();
    expect(setup.view().review).toMatchObject({ kind: 'holds' });
    cancel = true;
    await setup.choose();
    expect(setup.view().review).toMatchObject({ kind: 'holds' });
    expect(kept(parts).choosing).toBe(true);
    // "Do not sync": no folder is chosen any more.
    await setup.stop();
    expect(kept(parts)).not.toHaveProperty('choosing');
    expect(setup.view()).toMatchObject({ review: null, pass: { folder: 'off' } });
    expect(parts.log.lines().filter(({ type }) => type === 'answer')).toHaveLength(0);
  });

  it('keeps the note when a pass writes the same file, and what the pass keeps when the note is written', async () => {
    const parts = await asked();
    let forPass = parts.store as Pick<typeof parts.store, 'replace'>;
    const setup = openSyncSetup({
      ...parts, platform: 'linux', clock: () => NOW,
      createSync: options => {
        forPass = options.store;
        return createSync(options);
      }
    });
    await vi.waitFor(() => expect(setup.view().busy).toBeNull());
    // A pass that began before the chooser opened may still be writing what it keeps.
    await forPass.replace(KEPT, '{"v":1,"missing":{"00000000000000aa":5}}\n');
    expect(kept(parts)).toEqual({ v: 1, missing: { '00000000000000aa': 5 }, choosing: true });
    await setup.accept();
    expect(kept(parts)).not.toHaveProperty('choosing');
    await setup.choose();
    expect(kept(parts)).toHaveProperty('missing');
  });
});
