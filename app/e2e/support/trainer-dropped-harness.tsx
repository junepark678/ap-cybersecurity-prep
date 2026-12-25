import { render } from 'preact';
import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { openBackend, TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { fakeDeviceHost, fakePrivateStore, fakeSyncFolder } from '../../src/trainer/fakes';
import './trainer-dropped-boundary';

// The Trainer as the app opens it, over the built bank, with a private store and a sync folder that are fakes. The
// folder holds `window.FOLDER` at the start and is in use, unless the address says `off`.
async function start(): Promise<void> {
  const files = new Map(Object.entries(window.FOLDER ?? {}));
  let dev = '';
  const store = fakePrivateStore(Date.now);
  const folder = fakeSyncFolder(() => dev, files, Date.now);
  if (new URLSearchParams(location.search).has('off')) folder.setState('off');
  const native = { store, folder, device: fakeDeviceHost({ name: 'Phone', platform: 'android', app: '0.1.0' }) };
  const backend = await openBackend(createTrainerPackLoader(), native, localStorage);
  dev = backend.log.dev;
  const nav = createTrainerNav();
  window.dropped = {
    nav, files,
    pass: () => { document.dispatchEvent(new Event('visibilitychange')); },
    forget: () => { void backend.sync!.stop(); },
    ask: async steps => {
      const skills = [...new Set(steps.flatMap(step => 'ask' in step ? [step.skill] : []))];
      const started = await backend.sets!.start({ mode: 'focus', minutes: 15, program: null, skills }, steps);
      if (started) nav.go('set');
      return started;
    },
    view: () => backend.sets!.view(),
    lines: type => backend.log.lines().filter(line => line.type === type).map(line => JSON.parse(line.raw) as Record<string, unknown>),
  };
  render(<TrainerHost nav={nav} open={async () => backend} />, document.getElementById('app')!);
  document.documentElement.dataset.ready = 'yes';
}
void start();
