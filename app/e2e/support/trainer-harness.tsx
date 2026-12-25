import { render } from 'preact';
import { Button, Page, TrainerLayout } from '../../src/screens/trainer';
import { TrainerHost, foldChoices } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { DEVICE, LEARNERS, NOW, PHONE, type LearnerName } from '../../src/testing/trainer-learners';
import { fakeEventLog } from '../../src/trainer/fakes';
import type { TrainerIndex } from '../../src/trainer/types';
import './trainer-boundary';

// The Trainer alone, as the phone app draws it, over a synthetic learner named in the address. The learner's skills
// are fixed; the set length and the open sets come from the log, which `window.trainer` hands to the test.
const params = new URLSearchParams(location.search);
const index = window.APCY_DATA!['trainer/index'] as TrainerIndex;
const learner = LEARNERS[params.get('learner') as LearnerName](index);
let now = NOW - 3_600_000;
const log = fakeEventLog(() => now, DEVICE);
for (const [dev, { plan: { set, mode, minutes, program, skills } }] of learner.openSets) {
  const source = dev === PHONE ? fakeEventLog(() => now, PHONE) : log;
  void source.append({ type: 'set_start', set, mode, minutes, program, skills });
  void log.importLines(source.stored());
}
now = NOW;
if (params.has('minutes')) void log.append({ type: 'prefs', ...learner.prefs, minutes: Number(params.get('minutes')) });

const control = { refuseToOpen: params.has('refuse') };
const nav = createTrainerNav();
window.trainer = { nav, log, control };
// A page as the question screen will fill it: every slot in use, and a passage longer than the window.
const PASSAGE = 'The lighthouse keeper wrote down the weather four times a day for thirty-one years. Most entries are a few words long, and none says why the record was kept. '
  + 'Read together, they show the harbour ice arriving later and leaving sooner, which no single entry could have told the person who wrote it. ';
const sample = <TrainerLayout at={null} onGo={() => {}}>
  <Page title="Central Ideas and Details" trailing={<><span>3 of 5</span><span>Due</span><Button onClick={() => {}}>Leave</Button></>}
    action={<Button variant="primary" onClick={() => {}}>Check answer</Button>}>
    <div class="Passage" style="font: var(--trainer-reading)/var(--trainer-reading-line) var(--font-reading); max-width: var(--trainer-measure)">{PASSAGE.repeat(4)}</div>
  </Page>
</TrainerLayout>;

render(params.has('sample') ? sample : <TrainerHost nav={nav} open={async () => {
  if (control.refuseToOpen) throw new Error('refused');
  return {
    index, log, clock: () => now,
    pack: () => Promise.reject(new Error('the harness has no packs')),
    fold: lines => {
      const { prefs, openSets } = foldChoices(lines, index);
      const written = lines.some(({ type }) => type === 'prefs');
      for (const [dev, open] of openSets) {
        const known = learner.openSets.get(dev);
        if (known?.plan.set === open.plan.set) open.done = known.done;
      }
      return { ...learner, prefs: written ? prefs : learner.prefs, openSets };
    },
  };
}} />, document.getElementById('app')!);
