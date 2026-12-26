import { render } from 'preact';
import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import type { FolderState } from '../../src/native/types';
import { openBackend, TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../../src/trainer/fakes';
import './trainer-dropped-boundary';

// The Trainer as the app opens it, over the built bank, with a private store and a sync folder that are fakes. The
// folder holds `window.FOLDER` at the start and is in use, unless the address gives it another `state`.
async function start(): Promise<void> {
  // As in `trainer-native.ts`: a phone whose learner has switched Next up off, unless the address says otherwise.
  if (!new URLSearchParams(location.search).has('next')) localStorage.setItem('apcy:next-up', 'off');
  const files = new Map(Object.entries(window.FOLDER ?? {}));
  let dev = '', back = 3_600_000;
  const store = fakePrivateStore(Date.now);
  // The folder dates a file when it first lists it, `back` milliseconds ago: what is there at the start is an hour old.
  const folder = fakeSyncFolder(() => dev, files, () => Date.now() - back);
  await folder.list();
  back = 0;
  const state = new URLSearchParams(location.search).get('state');
  if (state) folder.setState(state as FolderState);
  const device = fakeDeviceHost({ name: 'Phone', platform: 'android', app: '0.1.0' });
  let runs = 0;
  let held: Promise<void> | null = null, release = () => {};
  const element = document.getElementById('app')!;

  /** One run of the app, over the same private store and folder. */
  async function run() {
    // A closed run does nothing more with the folder: its calls stay unanswered.
    const mine = ++runs;
    const link = new Proxy(folder, {
      get: (target, key: keyof typeof folder) => mine !== runs ? () => new Promise<never>(() => {})
        : key !== 'list' ? target[key] : async () => { await held; return target.list(); }
    });
    const backend = await openBackend(createTrainerPackLoader(), { store, folder: link, device }, localStorage);
    dev = backend.log.dev;
    const nav = createTrainerNav();
    window.dropped = {
      nav, files,
      pass: () => { document.dispatchEvent(new Event('visibilitychange')); },
      old: async (path, text) => {
        back = 3_600_000;
        files.set(path, text);
        await folder.list();
        back = 0;
      },
      restart: async () => {
        render(null, element);
        await run();
      },
      hold: () => { held = new Promise(done => { release = () => { held = null; done(); }; }); },
      release: () => release(),
      state: next => folder.setState(next),
      ask: async steps => {
        const skills = [...new Set(steps.flatMap(step => 'ask' in step ? [step.skill] : []))];
        const started = await backend.sets!.start({ mode: 'focus', minutes: 15, program: null, skills }, steps);
        if (started) nav.go('set');
        return started;
      },
      view: () => backend.sets!.view(),
      lines: type => backend.log.lines().filter(line => line.type === type).map(line => JSON.parse(line.raw) as Record<string, unknown>),
    };
    render(<TrainerHost nav={nav} open={async () => backend} />, element);
  }
  await run();
  document.documentElement.dataset.ready = 'yes';
}
void start();
