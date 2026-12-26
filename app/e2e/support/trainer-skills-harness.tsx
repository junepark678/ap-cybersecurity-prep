import { render } from 'preact';
import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { downloadTrainerLog } from '../../src/storage/files';
import { DEVICE, NOW } from '../../src/testing/trainer-learners';
import { lineWriter, syntheticLog } from '../../src/testing/trainer-log';
import { explain } from '../../src/trainer/explain';
import { fakePrivateStore, nativeFailure } from '../../src/trainer/fakes';
import { openEventLog, parseSegment } from '../../src/trainer/log';
import { foldLearner } from '../../src/trainer/model';
import { createSetController } from '../../src/trainer/set';
import { webPrivateStore } from '../../src/trainer/store-web';
import type { Program, TrainerIndex, TrainerPack } from '../../src/trainer/types';
import './trainer-skills-boundary';

// The real host over the real log and learner model, with a made-up learner named in the address:
//   answers, days   the size of the log; none is a new learner
//   drift           how much likelier a right answer gets each week
//   programs        the programs that are on, by comma
//   web             keeps the log in this page's storage, as the browser build does
//   home            the exam app surrounds the Trainer
const params = new URLSearchParams(location.search);
const data = window.APCY_DATA!, index = data['trainer/index'] as TrainerIndex;
const packs = Object.entries(data).filter(([name]) => name.startsWith('trainer/pack/')).map(([, pack]) => pack as TrainerPack);
const answers = Number(params.get('answers') ?? 0);
const OTHER = '00000000000000f3';

async function start() {
  const store = params.has('web') ? webPrivateStore(localStorage) : fakePrivateStore();
  if (!params.has('web')) await store.replace('trainer/device.json', `{"v":1,"dev":"${DEVICE}"}\n`);
  const clock = () => NOW;
  const random = (bytes: number) => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');
  const append = store.append.bind(store);
  store.append = async (...given) => { if (window.progress?.failWrites) throw nativeFailure('no-space'); await window.progress?.slowWrites; return append(...given); };
  const log = await openEventLog(store, clock, random, async () => ({ name: 'Test device', platform: 'web', app: '0.1.0', tz: 'UTC' }));
  if (answers) await log.importLines(syntheticLog(index, { answers, days: Number(params.get('days') ?? 365), drift: Number(params.get('drift') ?? 0), items: packs.flatMap(pack => pack.items) }));
  const programs = params.get('programs');
  if (programs !== null) {
    const on = (id: Program) => ({ on: programs.split(',').includes(id) });
    await log.append({ type: 'prefs', programs: { cy: on('cy'), bc: on('bc'), 'sat-rw': on('sat-rw'), 'sat-math': on('sat-math') } });
  }
  const write = lineWriter(1_000_000);
  const onHome = params.has('home') ? () => {} : undefined;
  const nav = createTrainerNav(onHome);
  window.progress = {
    nav, log, now: NOW, failWrites: false,
    async receive(events) {
      const lines = events.map(event => write(OTHER, event));
      await log.importLines(lines);
      return lines.map(({ id }) => id);
    },
    async importText(text) {
      const { lines, bad } = parseSegment(text);
      return { stored: await log.importLines(lines), bad };
    },
    state: () => JSON.stringify(foldLearner(log.lines(), index), (_key, value: unknown) => value instanceof Map ? [...value] : value instanceof Set ? [...value] : value),
    explain: skill => explain(foldLearner(log.lines(), index), skill, NOW),
  };
  const sets = createSetController({ log, store, index, fold: foldLearner, clock, random });
  const { pack } = createTrainerPackLoader();
  render(<TrainerHost nav={nav} onHome={onHome} saveFile={onHome && downloadTrainerLog} open={async () => ({ index, sets, pack, log, clock, fold: foldLearner })} />, document.getElementById('app')!);
}
void start();
