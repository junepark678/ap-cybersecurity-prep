import { render } from 'preact';
import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { openSyncSetup } from '../../src/screens/trainer';
import { TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { createSync } from '../../src/sync/engine';
import { fakePrivateStore, fakeSyncFolder, nativeFailure } from '../../src/trainer/fakes';
import { openEventLog } from '../../src/trainer/log';
import { foldLearner } from '../../src/trainer/model';
import { createSetController } from '../../src/trainer/set';
import type { DeviceDescription, NewEvent, TrainerIndex } from '../../src/trainer/types';
import type { SyncControl } from './trainer-sync-boundary';

// The Trainer alone over the real log, sync pass and sync setup, with the fake private store and the fake folder below
// them. The address names the state to start in. `window.sync` plays the system, the other devices and the learner's disk.
const params = new URLSearchParams(location.search);
const state = params.get('state') ?? 'off';
const platform = params.get('platform') === 'android' ? 'android' as const : 'linux' as const;
const index = window.APCY_DATA!['trainer/index'] as TrainerIndex;

const HOUR = 3_600_000;
let now = Date.UTC(2026, 11, 25, 9);
const clock = () => now;
const own = platform === 'android' ? 'Phone' : 'Laptop';
/** Synthetic answers over the fixture bank. */
const answer = (n: number): NewEvent => ({
  type: 'answer', set: n.toString(16).padStart(32, '5'), n: 1, item: 'bc-u3-chain-s01', rev: 1, skill: 'bc-u3-chain', d: 'e',
  kind: 'choice', given: 'a', ok: n % 3 > 0, ms: 20_000, why: 'due',
});
const seeded = (seed: number) => (bytes: number): string => Array.from({ length: bytes }, () => {
  seed = (seed * 1_103_515_245 + 12_345) % 2_147_483_648;
  return Math.floor(seed / 8_388_608).toString(16).padStart(2, '0');
}).join('');
const describe = (name: string, os: DeviceDescription['platform']) => async (): Promise<DeviceDescription> =>
  ({ name, platform: os, app: '0.1.0', tz: 'UTC' });

const store = fakePrivateStore(clock);
const shared = new Map<string, string>();
let dev = '';
const folder = fakeSyncFolder(() => dev, shared, clock);

/** What another device wrote: `count` answers, the last one at `last`. */
async function other(name: string, seed: number, count: number, last: number): Promise<string> {
  const from = fakePrivateStore();
  let at = last - count * 60_000;
  const log = await openEventLog(from, () => at, seeded(seed), describe(name, 'android'));
  for (let n = 1; n <= count; n++) { at += 60_000; await log.append(answer(seed * 1000 + n)); }
  const text = [...from.files].filter(([path]) => path.startsWith('trainer/own/')).map(([, lines]) => lines).join('');
  shared.set(`v1/${log.dev}/2026-12.jsonl`, text);
  return log.dev;
}

const control: SyncControl = {
  store, folder,
  label: platform === 'android' ? 'Documents/apcy-sync' : '/home/learner/Documents/apcy-sync', nested: null, marker: true, chooser: 'picked', chooserOpen: 0, settle: null,
  answer: async (n = 900) => { await control.log().append(answer(n)); },
  other, answerOf: answer,
  tick(ms) { now += ms; },
  pass: () => { document.dispatchEvent(new Event('visibilitychange')); },
  log: () => { throw new Error('not open yet'); },
  relaunch: async () => { await boot(); },
};
window.sync = control;

const chosen = {
  ...folder,
  async status() { return { ...await folder.status(), ...(control.nested ? { nested: control.nested } : {}), marker: control.marker, label: (await folder.status()).label && control.label }; },
  async pick() {
    control.chooserOpen++;
    if (control.chooser === 'refuse') throw nativeFailure('io');
    const result = control.chooser === 'wait' ? await new Promise<'picked' | 'cancelled'>(done => { control.settle = done; }) : control.chooser;
    if (result === 'picked') await folder.pick();
    return result;
  },
};

async function boot(): Promise<void> {
  const log = await openEventLog(store, clock, seeded(7), describe(own, platform));
  dev = log.dev;
  const sync = params.has('browser') ? undefined : openSyncSetup({ log, store, folder: chosen, platform, clock, createSync });
  control.log = () => sync?.log ?? log;
  const nav = createTrainerNav();
  control.nav = nav;
  render(null, document.getElementById('app')!);
  const sets = createSetController({ log: control.log(), store, index, fold: foldLearner, clock, random: seeded(8) });
  const { pack } = createTrainerPackLoader();
  render(<TrainerHost nav={nav} open={async () => ({ index, sets, pack, log: control.log(), sync, fold: foldLearner, clock })} />, document.getElementById('app')!);
}

// ---- The state to start in ------------------------------------------------------------------------------------------

async function start(): Promise<void> {
  folder.setState('off');
  if (!['off', 'holds'].includes(state)) {
    // A folder in use: this device's answers and another's are in it, and here.
    now -= 20 * HOUR;
    const before = await openEventLog(store, clock, seeded(7), describe(own, platform));
    dev = before.dev;
    for (let n = 1; n <= 6; n++) await before.append(answer(n));
    for (const [path, text] of store.files) if (path.startsWith('trainer/own/')) shared.set(path.replace('trainer/own', `v1/${dev}`), text);
    now += 20 * HOUR;
    if (state !== 'alone') await other('Pixel', 3, 40, now - HOUR + 14 * 60_000);
    folder.setState('ready');
  }
  if (state === 'holds') {
    await other('Pixel', 3, 40, now - 24 * HOUR);
    await other('Old laptop', 4, 212, now - 30 * 24 * HOUR);
  }
  if (state === 'gap') {
    const [path, text] = [...shared].find(([key]) => !key.includes(dev))!;
    const lines = text.split('\n');
    lines.splice(20, Number(params.get('gap') ?? 3));
    shared.set(path, lines.join('\n'));
  }
  if (state === 'newer') {
    const [path, text] = [...shared].find(([key]) => !key.includes(dev))!;
    shared.set(path, `${text}{"v":1,"id":"${'9'.repeat(32)}","dev":"${path.split('/')[1]}","seq":42,"t":${now - HOUR},"type":"essay"}\n`);
  }
  await boot();
  document.documentElement.dataset.ready = 'yes';
}
void start();
