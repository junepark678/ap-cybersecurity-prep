import { render } from 'preact';
import { Button, Page, TrainerLayout } from '../../src/screens/trainer';
import { createTrainerPackLoader } from '../../src/content/trainer-packs';
import { TrainerHost } from '../../src/shell/trainer-host';
import { createTrainerNav } from '../../src/shell/trainer-nav';
import { DEVICE, LEARNERS, NOW, PHONE, type LearnerName } from '../../src/testing/trainer-learners';
import { fakeEventLog, fakeLearner, fakePrivateStore } from '../../src/trainer/fakes';
import { applyPrefs } from '../../src/trainer/prefs';
import { createSetController } from '../../src/trainer/set';
import type { FoldLearner, TrainerEvent, TrainerIndex } from '../../src/trainer/types';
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
// The fake learners have strengths without the answers behind them. This tells the host that they are not new.
// Some of those strengths are in Calculus BC, so the answers would name it: without one, Start would say that it is new.
if (params.get('learner') !== 'brand-new') learner.seen.set('bc-u3-chain-s01', { t: NOW - 86_400_000, ok: true });
if (params.get('learner') !== 'brand-new') void log.append({ type: 'flag', item: 'x-harness-001', rev: 1, reason: 'hide', on: false });
if (params.has('minutes')) void log.append({ type: 'prefs', minutes: Number(params.get('minutes')) });

/** Reads the choices and the open sets only. */
const foldChoices: FoldLearner = (lines, index) => {
  const state = { ...fakeLearner(index), prefs: learner.prefs };
  for (const { raw, dev, t } of lines) {
    const event = JSON.parse(raw) as TrainerEvent;
    if (event.type === 'prefs') state.prefs = applyPrefs(state.prefs, event);
    if (event.type === 'set_start') {
      const { set, mode, minutes, program, skills } = event;
      state.openSets.set(dev, { plan: { set, mode, minutes, program, skills }, done: [], lastT: t });
    }
    if (event.type === 'set_end' && state.openSets.get(dev)?.plan.set === event.set) state.openSets.delete(dev);
  }
  return state;
};
const fold: FoldLearner = lines => {
  const { prefs, openSets } = foldChoices(lines, index);
  for (const [dev, open] of openSets) {
    const known = learner.openSets.get(dev);
    if (known?.plan.set === open.plan.set) open.done = known.done;
  }
  return { ...learner, prefs, openSets };
};
let made = 0;
const random = (bytes: number) => (made += 1).toString(16).padStart(2 * bytes, 'a');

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
  const clock = () => now;
  const sets = createSetController({ log, store: fakePrivateStore(clock), index, fold, clock, random });
  return { index, pack: createTrainerPackLoader().pack, sets, log, fold, clock };
}} />, document.getElementById('app')!);
