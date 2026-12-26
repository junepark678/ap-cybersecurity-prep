import { describe, expect, it } from 'vitest';
import { syncStates } from '../../../text/trainer-sync';
import { messages } from './messages';
import type { SyncView } from './setup';

const NOW = Date.UTC(2026, 11, 25, 9);

describe('what Sync says (#536)', () => {
  const view = (change: Partial<SyncView>): SyncView => ({
    pass: { folder: 'ready', label: 'x', error: null, passedAt: NOW, unsynced: false, devices: [], newer: 0, lacking: [] },
    review: null, busy: null, failed: null, unsaved: false, waiting: false, ownStorage: false, lastOwn: null, ...change
  });
  const ready = view({}).pass!;
  it.each<[string, Partial<SyncView>]>([
    ['an unsaved record', { unsaved: true }], ['a record on its way', { waiting: true }],
    ['a pass that failed', { pass: { ...ready, error: 'io' } }], ['a folder that cannot be written', { pass: { ...ready, folder: 'read-only' } }],
    ['no pass yet', { pass: null }], ['a gap', { pass: { ...ready, devices: [{ dev: 'a', name: null, lastAnswer: 1, gap: 2 }] } }],
    ['a folder that lacks what another device wrote', { pass: { ...ready, lacking: ['a'] } }],
    ['a folder that nothing copies', { pass: { ...ready, unsynced: true } }], ['newer records', { pass: { ...ready, newer: 1 } }], ['a clock set back', { lastOwn: NOW + 600_000 }]
  ])('never says "Up to date" with %s', (_, change) => {
    expect(messages(view({}), 'linux', NOW).map(({ short }) => short)).toEqual([syncStates.ready.short]);
    expect(messages(view(change), 'linux', NOW).map(({ words }) => words).join()).not.toContain('Up to date');
  });

  it('says calmly, and not on Start, that the folder lacks what another device wrote (#687)', () => {
    const devices = [{ dev: 'a', name: 'Phone', lastAnswer: 1, gap: 0 }, { dev: 'b', name: null, lastAnswer: 2, gap: 0 }];
    const said = (change: Partial<NonNullable<SyncView['pass']>>, more: Partial<SyncView> = {}) =>
      messages(view({ pass: { ...ready, devices, ...change }, ...more }), 'linux', NOW).map(({ state, words, attention, action }) => ({ state, words, attention, action }));
    expect(said({ lacking: ['a'] })).toEqual([{
      state: 'lacks', attention: false, action: undefined,
      words: 'The folder does not have everything from Phone yet. That device puts it there itself, or this one does within a day.'
    }]);
    expect(said({ lacking: ['b'] })[0].words).toContain('everything from another device yet');
    expect(said({ lacking: ['a', 'b'] })).toMatchObject([{ state: 'lacksMany', attention: false, words: expect.stringContaining('from 2 other devices yet') }]);
    // What is wrong, or still on its way, is said instead.
    expect(said({ lacking: ['a'], error: 'io' }).map(({ state }) => state)).toEqual(['unwritten']);
    expect(said({ lacking: ['a'] }, { waiting: true }).map(({ state }) => state)).toEqual(['waiting']);
    expect(said({ lacking: [] }).map(({ state }) => state)).toEqual(['readyFrom']);
  });
});
