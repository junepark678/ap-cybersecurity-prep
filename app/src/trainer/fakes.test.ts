import { describe, expect, it, vi } from 'vitest';
import { validateTrainerEventShape } from '../content/generated/validators';
import { FOLDER_READ_PATH, NATIVE_ERRORS, PRIVATE_PATH, folderWritePath } from '../native/types';
import { fakeDeviceHost, fakeEventLog, fakeLearner, fakePicker, fakePrivateStore, fakeSyncFolder, type StoreCall } from './fakes';
import type { NewEvent, Pick, SetPlan, TrainerIndex } from './types';

const A = 'a1a1a1a1a1a1a1a1', B = 'b2b2b2b2b2b2b2b2';
const own = 'trainer/own/2026-12.jsonl', mine = `v1/${A}/2026-12.jsonl`;
const sheet: NewEvent = { type: 'sheet', skill: 'cy-3-4', rev: 1, ms: 1000 };
const index: TrainerIndex = {
  format: 1, content_version: '0', packs: [], pools: {}, sheets: [], voids: [],
  skills: [{ id: 'cy-3-4', program: 'cy', group: 'cy-3', group_title: 'Unit 3', title: 'Topic 3.4', order: 1, source: '3.4' }]
};

describe('stores', () => {
  it('append at the expected size, replace, and read in pieces', async () => {
    const store = fakePrivateStore();
    expect(await store.append(own, 'one\n', 0)).toBe(4);
    expect(await store.append(own, 'two\n', 4)).toBe(8);
    await expect(store.append(own, 'x\n', 4)).rejects.toMatchObject({ code: 'size-mismatch' });
    expect(await store.read(own, 0, 5)).toEqual({ text: 'one\nt', eof: false });
    expect(await store.read(own, 5, 5)).toEqual({ text: 'wo\n', eof: true });
    await expect(store.replace(own, 'x\n', 4)).rejects.toMatchObject({ code: 'size-mismatch' });
    await store.replace(own, 'old\n', 8);
    await store.replace(own, 'new\n');
    expect(await store.list()).toEqual([{ path: own, size: 4, mtime: 0 }]);
    await expect(store.read('trainer/draft.json', 0, 9)).rejects.toMatchObject({ code: 'missing' });
  });

  it('let two installations share a folder, each writing only its own part', async () => {
    let now = 10;
    const shared = new Map<string, string>();
    const a = fakeSyncFolder(() => A, shared, () => now), b = fakeSyncFolder(() => B, shared, () => now);
    await a.append(mine, 'one\n', 0);
    expect(await b.read(mine, 0, 99)).toEqual({ text: 'one\n', eof: true });
    await expect(b.append(mine, 'two\n', 4)).rejects.toMatchObject({ code: 'bad-path' });
    expect((await b.list())[0].mtime).toBe(10);
    now = 20;
    shared.set(mine, 'on');
    expect(await b.list()).toEqual([{ path: mine, size: 2, mtime: 20 }]);
  });

  it('follow the state of the folder', async () => {
    const folder = fakeSyncFolder(() => A);
    folder.setState('read-only');
    expect(await folder.list()).toEqual([]);
    await expect(folder.replace(mine, '', 0)).rejects.toMatchObject({ code: 'read-only' });
    await folder.forget();
    expect(await folder.status()).toEqual({ state: 'off', label: null });
    await expect(folder.list()).rejects.toMatchObject({ code: 'missing' });
    expect(await folder.pick()).toBe('picked');
    expect((await folder.status()).state).toBe('ready');
  });

  it.each(NATIVE_ERRORS)('fail with %s on request, in every call, and write nothing', async code => {
    const store = fakePrivateStore(), folder = fakeSyncFolder(() => A);
    const calls: [StoreCall, () => Promise<unknown>][] = [
      ...([[store, own], [folder, mine]] as const).flatMap(([io, path]): [StoreCall, () => Promise<unknown>][] => [
        ['list', () => io.list()], ['read', () => io.read(path, 0, 1)],
        ['append', () => io.append(path, 'x', 0)], ['replace', () => io.replace(path, 'x')]
      ]),
      ['status', () => folder.status()], ['pick', () => folder.pick()], ['forget', () => folder.forget()]
    ];
    for (const [call, run] of calls) {
      store.fail(call, code); folder.fail(call, code);
      await expect(run(), call).rejects.toMatchObject({ code });
      store.fail(call, null); folder.fail(call, null);
    }
    expect([store.files.size, folder.files.size]).toEqual([0, 0]);
    await expect(store.append(own, 'x', 0)).resolves.toBe(1);
  });

  it('give the device facts and keep the screen on', async () => {
    const host = fakeDeviceHost({ platform: 'android' });
    expect((await host.info()).platform).toBe('android');
    await host.keepAwake(true);
    expect(host.awake).toBe(true);
  });
});

describe('paths', () => {
  it.each([own, `trainer/seen/${B}.jsonl`, 'trainer/device.json', 'trainer/sync.json', 'trainer/draft.json'])('private %s', path => {
    expect(path).toMatch(PRIVATE_PATH);
  });
  it.each(['trainer/own/2026-13.jsonl', 'trainer/seen/../device.json', '/trainer/draft.json', 'trainer/own/.syncthing.2026-12.jsonl.tmp'])('not private %s', path => {
    expect(path).not.toMatch(PRIVATE_PATH);
  });
  it.each([mine, `v1/${A}/carry-${B}.jsonl`, `v1/${A}/2026-12.sync-conflict-20261225-013015-K7PQ2MX.jsonl`, 'packs/limits2.json', `reports/${A}.json`])('readable %s', path => {
    expect(path).toMatch(FOLDER_READ_PATH);
  });
  it.each([`v1/${A}/.syncthing.2026-12.jsonl.tmp`, `v1/${A}/~syncthing~2026-12.jsonl.tmp`, 'app/trainer-0.2.0.apk', `v1/${A}/../${B}/2026-12.jsonl`])('not readable %s', path => {
    expect(path).not.toMatch(FOLDER_READ_PATH);
  });
  it('writable only under the own id', () => {
    const rule = folderWritePath(A);
    for (const path of [mine, `v1/${A}/carry-${B}.jsonl`, `reports/${A}.json`]) expect(path).toMatch(rule);
    for (const path of [`v1/${B}/2026-12.jsonl`, `reports/${B}.json`, 'packs/limits2.json']) expect(path).not.toMatch(rule);
  });
});

describe('event log', () => {
  it('stamps valid ASCII records after its device record, tells its listeners, and stores nothing when it fails', async () => {
    const log = fakeEventLog(() => 100, A, { name: 'Büro', platform: 'linux', app: '0', tz: 'UTC' }), heard = vi.fn();
    const stop = log.subscribe(heard);
    const line = await log.append(sheet);
    expect(line).toMatchObject({ dev: A, seq: 2, t: 101, type: 'sheet' });
    expect(log.lines().map(({ type }) => type)).toEqual(['device', 'sheet']);
    for (const { raw } of log.lines()) {
      expect(raw).toMatch(/^[\x20-\x7e]+$/);
      expect(validateTrainerEventShape(JSON.parse(raw))).toBe(true);
    }
    for (const code of NATIVE_ERRORS) {
      log.fail(code);
      await expect(log.append(sheet)).rejects.toMatchObject({ code });
      await expect(log.importLines([line])).rejects.toMatchObject({ code });
      await expect(log.rotateDevice()).rejects.toMatchObject({ code });
    }
    expect(log.lines()).toHaveLength(2);
    expect(heard).toHaveBeenCalledTimes(1);
    stop();
  });

  it('stores lines by their bytes and counts records by their id', async () => {
    const evidence: NewEvent = { type: 'evidence', id: 'e'.repeat(32), attempt: 'x', form: 'mock', question: 'q07', skill: 'cy-3-4', d: 'm', ok: true, taken: null };
    const early = fakeEventLog(() => 5, A), late = fakeEventLog(() => 9, B);
    const first = await early.append(evidence);
    expect(await early.append(evidence)).toBe(first);
    await late.append(evidence);
    // Each takes the other's device record and its line for the same question, also the one that loses.
    expect(await late.importLines(early.stored())).toBe(2);
    expect(await early.importLines(late.stored())).toBe(2);
    expect(await early.importLines(late.stored())).toBe(0);
    expect(late.lines()).toEqual(early.lines());
    expect([early.stored().length, early.lines().length]).toEqual([4, 3]);
    expect(late.lines().find(line => line.type === 'evidence')).toEqual(first);
  });

  it('starts again at seq 1 under a new device id', async () => {
    const log = fakeEventLog();
    await log.append(sheet);
    const before = log.dev, next = await log.rotateDevice();
    expect(next).not.toBe(before);
    expect(log.lines().map(line => [line.dev, line.seq, line.type])).toEqual([[before, 1, 'device'], [before, 2, 'sheet'], [next, 1, 'device']]);
  });
});

it('a new learner and a scripted picker satisfy the model contracts', () => {
  const learner = fakeLearner(index, { 'cy-3-4': { n: 3, band: 'shaky', strength: 0.4 } });
  expect(learner.skills.get('cy-3-4')).toMatchObject({ n: 3, band: 'shaky', step: 0, dueAt: null });
  const pick: Pick = { item: 'cy-3-4-s01', rev: 1, skill: 'cy-3-4', why: 'weak' };
  const plan: SetPlan = { set: '5'.repeat(32), mode: 'quick', minutes: 5, program: null, skills: [] };
  const next = fakePicker([pick]);
  expect(next(learner, index, plan, [], 0)).toBe(pick);
  expect(next(learner, index, plan, [{ item: pick.item, skill: pick.skill, d: 'e', ok: true, why: 'weak' }], 0)).toBeNull();
});
