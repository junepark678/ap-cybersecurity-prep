import { describe, expect, it } from 'vitest';
import { PRIVATE_PATH } from '../native/types';
import { draftFile, type Draft } from './draft';
import { fakePrivateStore } from './fakes';
import { openEventLog } from './log';

const draft: Draft = { set: '5e7000000000000000000000000000f1', item: 'bc-u3-chain-s01', rev: 1, skill: 'bc-u3-chain', why: 'due', given: 'π/2' };
const open = () => {
  const store = fakePrivateStore();
  let ids = 0;
  const log = openEventLog(store, () => 1798163441379, bytes => (++ids).toString(16).padStart(bytes * 2, '0'),
    async () => ({ name: 'Test', platform: 'linux', app: '0', tz: 'UTC' }));
  return { store, log };
};

describe('the draft', () => {
  it('comes back as it was saved, in ASCII, until it is cleared', async () => {
    const { store, log } = open(), file = draftFile(store);
    expect(await file.load(await log)).toBeNull();
    const typing = [file.save({ ...draft, given: null }), file.save(draft)];
    expect(await file.load(await log)).toEqual(draft);
    await Promise.all(typing);
    expect(store.files.get('trainer/draft.json')).toMatch(/^[\x20-\x7e]+\n$/);
    expect('trainer/draft.json').toMatch(PRIVATE_PATH);
    await file.save(null);
    expect(await file.load(await log)).toBeNull();
  });

  it('is dropped once the log holds an answer for its set and item', async () => {
    const { store, log: opening } = open(), log = await opening, file = draftFile(store);
    const answer = { type: 'answer', set: draft.set, n: 1, item: draft.item, rev: 1, skill: draft.skill, d: 'm', kind: 'numeric', given: '1', ok: false, ms: 1, why: 'due' } as const;
    await file.save(draft);
    await log.append({ ...answer, item: 'bc-u3-chain-s02' });
    await log.append({ ...answer, set: '5'.repeat(32) });
    expect(await file.load(log)).toEqual(draft);
    await log.append(answer);
    expect(await file.load(log)).toBeNull();
    expect(store.files.get('trainer/draft.json')).toBe('');
  });

  it('saved just after an answered one is loaded is not erased with it', async () => {
    const { store, log: opening } = open(), log = await opening, file = draftFile(store);
    await file.save(draft);
    await log.append({ type: 'answer', set: draft.set, n: 1, item: draft.item, rev: 1, skill: draft.skill, d: 'm', kind: 'numeric', given: '1', ok: false, ms: 1, why: 'due' });
    const next: Draft = { ...draft, item: 'bc-u3-chain-s02', given: null };
    const [loaded] = await Promise.all([file.load(log), file.save(next)]);
    expect(loaded).toBeNull();
    expect(await file.load(log)).toEqual(next);
  });

  it('keeps the text it was saved with, whatever happens to the object afterwards', async () => {
    const { store, log } = open(), file = draftFile(store), typed = { ...draft };
    const saved = file.save(typed);
    typed.given = 'more';
    await saved;
    expect(await file.load(await log)).toEqual(draft);
  });

  it('is ignored when a kill cut it off', async () => {
    const { store, log } = open();
    store.files.set('trainer/draft.json', '{"set":"5e7');
    expect(await draftFile(store).load(await log)).toBeNull();
  });
});
