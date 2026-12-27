import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { render } from 'preact';
import type { NativeError } from '../../src/native/types';
import { TrainerHost } from '../../src/shell/trainer-host';
import { TrainerStrikeKeys } from '../../src/shell/trainer-keys';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { nativeFailure } from '../../src/trainer/fakes';
import { openEventLog } from '../../src/trainer/log';
import { foldLearner } from '../../src/trainer/model';
import { createSetController } from '../../src/trainer/set';
import { webPrivateStore } from '../../src/trainer/store-web';
import { packWithTestItems, withAllSheets, withTestItems } from './trainer-set-bank';
import './trainer-boundary';

// The Trainer over its real log, model, set controller and question packs, kept in the browser's storage, so a reload
// is a restart. Only the choice of questions is the test's (`trainer-set-picker.ts`).
const hex = (bytes: number) => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

const set = { failure: null as NativeError | null, delay: 0, appends: 0, packDelay: 0, packFails: false, packLacks: null as string | null };
// `set=` in the address holds from the start: Start loads the first question ahead.
Object.assign(set, JSON.parse(new URLSearchParams(location.search).get('set') ?? '{}'));
window.trainerSet = set;
const wait = (ms: number) => ms ? new Promise(done => { setTimeout(done, ms); }) : Promise.resolve();

const nav = createTrainerNav();
// The exam's keys for striking out are bound beside the Trainer, as the exam's window does (`root.tsx`).
render(<><TrainerStrikeKeys /><TrainerHost nav={nav} open={async () => {
  const stored = webPrivateStore(localStorage);
  const store: typeof stored = {
    ...stored,
    async append(...file) {
      set.appends += 1;
      await wait(set.delay);
      if (set.failure) throw nativeFailure(set.failure);
      return stored.append(...file);
    },
  };
  const log = await openEventLog(store, Date.now, hex, async () => ({ name: 'Test', platform: 'web', app: '0.1.0', tz: 'UTC' }));
  const loader = createTrainerPackLoader();
  const bank = withTestItems(await loader.index());
  const index = new URLSearchParams(location.search).has('all') ? withAllSheets(bank) : bank;
  window.trainerRun = { nav, log, strength: skill => foldLearner(log.lines(), index).skills.get(skill)!.strength };
  const sets = createSetController({ log, store, index, fold: foldLearner, clock: Date.now, random: hex });
  const pack = async (skill: string) => {
    await wait(set.packDelay);
    if (set.packFails) throw new Error('refused');
    const pack = packWithTestItems(index, await loader.pack(skill));
    return { ...pack, items: pack.items.filter(({ id }) => id !== set.packLacks) };
  };
  return { index, sets, pack, log, fold: foldLearner, clock: Date.now };
}} /></>, document.getElementById('app')!);
