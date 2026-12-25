import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { render } from 'preact';
import type { NativeError } from '../../src/native/types';
import { TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { nativeFailure } from '../../src/trainer/fakes';
import { openEventLog } from '../../src/trainer/log';
import { foldLearner } from '../../src/trainer/model';
import { createSetController } from '../../src/trainer/set';
import { webPrivateStore } from '../../src/trainer/store-web';
import type { PoolEntry } from '../../src/trainer/types';
import { packWithTestItems, withTestItems } from './trainer-set-bank';
import './trainer-boundary';

// The Trainer over its real log, model, set controller and question packs, kept in the browser's storage, so a reload
// is a restart. Only the choice of questions is the test's: `?ask=` names them in order, and `why` gives the reason.
const params = new URLSearchParams(location.search);
const asked = (params.get('ask') ?? '').split(',');
const hex = (bytes: number) => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

const set = { failure: null as NativeError | null, delay: 0, appends: 0, packDelay: 0, packFails: false };
window.trainerSet = set;
const wait = (ms: number) => ms ? new Promise(done => { setTimeout(done, ms); }) : Promise.resolve();

const nav = createTrainerNav();
render(<TrainerHost nav={nav} open={async () => {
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
  const index = withTestItems(await loader.index());
  const where = (id: string) => Object.entries(index.pools).flatMap(([skill, pool]) => pool.filter((entry: PoolEntry) => entry.id === id).map(entry => ({ skill, rev: entry.rev })))[0];
  const sets = createSetController({
    log, store, index, fold: foldLearner, clock: Date.now, random: hex,
    pick: (_state, _index, _plan, done) => done.length < asked.length
      ? { item: asked[done.length], ...where(asked[done.length]), why: (params.get('why') as 'weak' | null) ?? 'weak' } : null,
  });
  const pack = async (group: string) => {
    await wait(set.packDelay);
    if (set.packFails) throw new Error('refused');
    return packWithTestItems(index, await loader.pack(group));
  };
  return { bank: { index, sets, pack }, log, fold: foldLearner, clock: Date.now };
}} />, document.getElementById('app')!);
