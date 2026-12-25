import { describe, expect, it } from 'vitest';
import { syncStates } from '../../../text/trainer-sync';
import { messages } from './messages';
import type { SyncView } from './setup';

const NOW = Date.UTC(2026, 11, 25, 9);

describe('what Sync says (#536)', () => {
  const view = (change: Partial<SyncView>): SyncView => ({
    pass: { folder: 'ready', label: 'x', error: null, passedAt: NOW, unsynced: false, devices: [], newer: 0 },
    review: null, busy: null, failed: null, unsaved: false, waiting: false, ownStorage: false, lastOwn: null, ...change
  });
  const ready = view({}).pass!;
  it.each<[string, Partial<SyncView>]>([
    ['an unsaved record', { unsaved: true }], ['a record on its way', { waiting: true }],
    ['a pass that failed', { pass: { ...ready, error: 'io' } }], ['a folder that cannot be written', { pass: { ...ready, folder: 'read-only' } }],
    ['no pass yet', { pass: null }], ['a gap', { pass: { ...ready, devices: [{ dev: 'a', name: null, lastAnswer: 1, gap: 2 }] } }],
    ['a folder that nothing copies', { pass: { ...ready, unsynced: true } }], ['newer records', { pass: { ...ready, newer: 1 } }], ['a clock set back', { lastOwn: NOW + 600_000 }]
  ])('never says "Up to date" with %s', (_, change) => {
    expect(messages(view({}), 'linux', NOW).map(({ short }) => short)).toEqual([syncStates.ready.short]);
    expect(messages(view(change), 'linux', NOW).map(({ words }) => words).join()).not.toContain('Up to date');
  });
});
