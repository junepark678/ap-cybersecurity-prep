// Made-up states of Settings and of the sync folder, one for each thing its pages can show (#710). The tests make
// `fixtures/settings.json` from them, which the Kotlin test reads and a debug build can show (docs/android-ui.md).
// Nothing here is anybody's progress.
import type { ListedPack, SyncView } from '../screens/trainer';
import type { SyncVisit } from '../shell/phone/settings';
import { DEVICE, NOW, PHONE } from './trainer-learners';

type Pass = NonNullable<SyncView['pass']>;

const HOUR = 3_600_000;
const LAPTOP = { dev: DEVICE, name: 'Laptop', lastAnswer: NOW - 20 * HOUR, gap: 0 };
const TABLET = { dev: '00000000000000f3', name: null, lastAnswer: NOW - 50 * HOUR, gap: 0 };
const READY: Pass = { folder: 'ready', label: 'Documents/apcy-sync', error: null, passedAt: NOW - 120_000, unsynced: false, devices: [LAPTOP], newer: 0, lacking: [] };
const QUIET: SyncView = { pass: READY, review: null, busy: null, failed: null, unsaved: false, waiting: false, ownStorage: false, lastOwn: NOW - HOUR };
const OFF: Pass = { ...READY, folder: 'off', label: null, passedAt: null, devices: [] };

const view = (change: Partial<SyncView> = {}): SyncView => ({ ...QUIET, ...change });
const pass = (change: Partial<Pass>): SyncView => view({ pass: { ...READY, ...change } });
const found = [
  { dev: DEVICE, name: 'Laptop', answers: 1204, lastAnswer: NOW - 20 * HOUR },
  { dev: TABLET.dev, name: null, answers: 1, lastAnswer: NOW - 50 * HOUR },
  { dev: '00000000000000a4', name: 'Old phone', answers: 0, lastAnswer: null },
];

/** The view of the folder in use with nothing to say: what the fixture of the whole snapshot shows. */
export const SYNC_READY = QUIET;

/** Every state of the Sync page, by a name that says what it is. */
export const SYNC_STATES: Record<string, { view: SyncView; visit?: SyncVisit }> = {
  off: { view: view({ pass: OFF }) },
  choosing: { view: view({ pass: OFF, busy: 'choosing' }) },
  'choose-failed': { view: view({ pass: OFF, failed: 'choose' }) },
  checking: { view: view({ pass: null, busy: 'opening' }) },
  'review-holds': { view: view({ pass: null, review: { kind: 'holds', label: 'Documents/apcy-sync', devices: found } }) },
  'review-empty': { view: view({ pass: null, review: { kind: 'holds', label: 'Documents/apcy-sync', devices: [found[2]] } }) },
  'review-inside': { view: view({ pass: null, review: { kind: 'inside', label: 'Documents/apcy-sync/v1' } }) },
  'review-above': { view: view({ pass: null, review: { kind: 'above', label: 'Documents', nested: 'apcy-sync' } }) },
  'review-own': { view: view({ pass: null, review: { kind: 'own', label: 'Documents/apcy-sync/.stfolder', shared: 'apcy-sync' } }) },
  'review-unreadable': { view: view({ pass: null, review: { kind: 'unreadable', label: null } }) },
  'review-unsaved': { view: view({ pass: null, unsaved: true, review: { kind: 'holds', label: 'Documents/apcy-sync', devices: found } }) },
  ready: { view: view() },
  'ready-alone': { view: pass({ devices: [] }) },
  'ready-many': { view: pass({ devices: [LAPTOP, TABLET] }) },
  waiting: { view: view({ waiting: true }) },
  unsynced: { view: pass({ unsynced: true, devices: [] }) },
  'gap-one': { view: pass({ devices: [{ ...LAPTOP, gap: 1 }] }) },
  gap: { view: pass({ devices: [{ ...LAPTOP, gap: 14 }, { ...TABLET, gap: 3 }] }) },
  lacks: { view: pass({ lacking: [DEVICE] }) },
  'lacks-many': { view: pass({ devices: [LAPTOP, TABLET], lacking: [DEVICE, TABLET.dev] }) },
  newer: { view: pass({ newer: 12 }) },
  clock: { view: view({ lastOwn: NOW + HOUR }) },
  unsaved: { view: view({ unsaved: true }) },
  missing: { view: pass({ folder: 'missing', passedAt: NOW - 26 * HOUR }) },
  withdrawn: { view: pass({ folder: 'no-permission', passedAt: NOW - 26 * HOUR }) },
  unwritten: { view: pass({ error: 'io', passedAt: NOW - 3 * HOUR }) },
  'unwritten-read-only': { view: pass({ folder: 'read-only', passedAt: null }) },
  'unwritten-no-space': { view: pass({ error: 'no-space', passedAt: NOW - 3 * HOUR }) },
  'own-storage': { view: { ...pass({ error: 'no-space', passedAt: NOW - 3 * HOUR }), ownStorage: true } },
  everything: { view: { ...pass({ devices: [{ ...LAPTOP, gap: 2 }], newer: 3, unsynced: true }), unsaved: true, lastOwn: NOW + HOUR } },
  writing: { view: view({ busy: 'writing' }) },
  wrote: { view: view(), visit: { wrote: true, renameFailed: false } },
  'not-wrote': { view: pass({ error: 'io' }), visit: { wrote: false, renameFailed: false } },
  stopping: { view: view({ busy: 'stopping' }) },
  'stop-failed': { view: view({ failed: 'stop' }) },
  'rename-failed': { view: view(), visit: { wrote: null, renameFailed: true } },
};

/** The packs of a folder: loaded, refused for each reason, and still arriving. */
export const PACKS: readonly ListedPack[] = [
  { name: 'boundaries', pack: { items: Array.from({ length: 12 }) } },
  { name: 'chainrule', pack: { items: [null] } },
  { name: 'draft', arriving: true },
  { name: 'figures', refused: { reason: 'Question 3 has a figure. Packs cannot hold figures.' } },
  { name: 'huge', refused: 'size' },
  { name: 'late', refused: 'count' },
  { name: 'torn', refused: 'unfinished' },
  { name: 'locked', refused: 'unreadable' },
];
