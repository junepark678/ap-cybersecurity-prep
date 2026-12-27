import { render } from 'preact';
import { useEffect, useMemo, useState } from 'preact/hooks';
import '../styles/index.css';
import './calculator-lab.css';
import {
  CalculatorStores, CalculatorWorkspace, policyModes, useCalculatorTool,
  type CalculatorPersistence, type CalculatorPolicy, type CalculatorState
} from '../calculator/ui';
import { Segmented, TextButton } from '../components';
import { ExamFrame, partTools, type FrameModel } from '../screens/frame';
import { useShortcuts } from '../shell/keys';
import { regionShortcuts } from '../shell/sitting-keys';
import { calculatorBenchText, calculatorLabText as labText } from '../text/calculator-lab';
import { CalculatorBench } from './calculator-bench';

/**
 * The calculator lab (development builds only, dist/gallery-calculator.html): the shipped calculator workspace of
 * #347, with its graph (#348, #349) in graphing mode, on its own, and mounted in the real exam frame through the same
 * tool hook and panel a sitting uses (#350), under a policy the lab chooses. Each lab attempt's state is the ADR 0004
 * shape, kept in local storage under its own key, which stands in for the attempt's `tools.calculator` (a plan sitting
 * keeps it with the attempt itself).
 *
 * `?view=workspace|frame`, `?policy=off|scientific|graphing|switchable` and `?attempt=A|B` choose what is shown.
 */
type View = 'workspace' | 'frame';
type Attempt = 'A' | 'B';

const storageKey = (attempt: string) => `apcy-calculator-lab:${attempt}`;

const persistence: CalculatorPersistence = {
  read(attempt) {
    try {
      const raw = localStorage.getItem(storageKey(attempt));
      return raw === null ? undefined : JSON.parse(raw);
    } catch { return undefined; }
  },
  write(attempt, state: CalculatorState) {
    try { localStorage.setItem(storageKey(attempt), JSON.stringify(state)); } catch { /* the lab runs without storage too */ }
    window.dispatchEvent(new Event('calculator-lab-stored'));
  }
};

/** Form names of the lab's own choices. */
const FIELDS = { attempt: 'lab-attempt', policy: 'lab-policy', view: 'lab-view' } as const;
const POLICIES: readonly CalculatorPolicy[] = ['off', 'scientific', 'graphing', 'switchable'];
const params = new URLSearchParams(document.documentElement.dataset.query ?? location.search);
const pick = <T extends string>(value: string | null, allowed: readonly T[], fallback: T): T =>
  allowed.includes(value as T) ? value as T : fallback;

function useStored(attempt: Attempt): string | null {
  const [, setVersion] = useState(0);
  useEffect(() => {
    const changed = () => setVersion(version => version + 1);
    window.addEventListener('calculator-lab-stored', changed);
    return () => window.removeEventListener('calculator-lab-stored', changed);
  }, []);
  try { return localStorage.getItem(storageKey(attempt)); } catch { return null; }
}

/**
 * The region keys (F6 and Shift+F6, and their fallbacks) through the shell's own key dispatcher, bound as the sittings
 * bind them (`regionShortcuts`, shell/sitting-keys.ts), so the frame view cycles its regions, the calculator panel
 * among them, as a sitting does.
 */
function useRegionKeys() {
  const shortcuts = useMemo(() => regionShortcuts(() => true), []);
  useShortcuts(shortcuts, 'calculator-lab');
}

function FrameView({ stores, policy, attempt }: { stores: CalculatorStores; policy: CalculatorPolicy; attempt: Attempt }) {
  const tool = useCalculatorTool({ policy, attempt, stores });
  useRegionKeys();
  const model: FrameModel = {
    section: 'I', title: labText.frameTitle, studentName: labText.frameStudent, review: false, back: false, next: true,
    // The part's tools (#341) under the lab's own policy: the frame draws the Calculator from them, as in a sitting.
    partsMenu: false, tools: partTools({ calculator: policy, reference: false }),
    timer: { remainingSeconds: 30 * 60, hidden: false, warning: false, noticeOpen: false },
    position: { number: 1, total: 3, label: labText.frameQuestion.replace('{number}', '1').replace('{total}', '3') }
  };
  return <ExamFrame model={model} onCommand={() => {}}
    controls={{ calculatorOpen: tool.open, calculatorRef: tool.buttonRef, onTool: id => { if (id === 'calculator') tool.toggle(); } }}
    calculatorPanel={tool.panel} calculatorDocked={tool.docked}>
    <div class="CalcLab__frameContent"><p>{labText.frameContent}</p></div>
  </ExamFrame>;
}

function WorkspaceView({ stores, policy, attempt }: { stores: CalculatorStores; policy: CalculatorPolicy; attempt: Attempt }) {
  const [open, setOpen] = useState(true);
  const modes = policyModes(policy);
  const stored = useStored(attempt);
  const store = modes.length ? stores.get(attempt, modes) : null;
  return <div class="CalcLab__body">
    <div class="CalcLab__bench">
      <TextButton variant="link" onClick={() => setOpen(value => !value)}>{open ? labText.leave : labText.reopen}</TextButton>
      {!store ? <p class="CalcLab__note" id="lab-off">{labText.off}</p>
        : open ? <div class="CalcLab__card"><CalculatorWorkspace key={attempt} store={store} id={`lab-${attempt}`} /></div>
          : <p class="CalcLab__note" id="lab-left">{labText.left}</p>}
    </div>
    <section class="CalcLab__stored" aria-labelledby="lab-stored-title">
      <h2 class="CalcLab__heading" id="lab-stored-title">{labText.stored}</h2>
      <pre class="CalcLab__json" id="lab-stored">{stored === null ? labText.nothingStored : JSON.stringify(JSON.parse(stored), null, 2)}</pre>
    </section>
  </div>;
}

function Lab() {
  const stores = useMemo(() => new CalculatorStores(persistence), []);
  const [view, setView] = useState<View>(pick(params.get('view'), ['workspace', 'frame'] as const, 'workspace'));
  const [policy, setPolicy] = useState<CalculatorPolicy>(pick(params.get('policy'), POLICIES, 'switchable'));
  const [attempt, setAttempt] = useState<Attempt>(pick(params.get('attempt'), ['A', 'B'] as const, 'A'));
  const remember = (key: string, value: string) => {
    params.set(key, value);
    history.replaceState(null, '', `?${params.toString()}`);
  };
  if (view === 'frame') return <FrameView stores={stores} policy={policy} attempt={attempt} />;
  return <main class="CalcLab">
    <header class="CalcLab__masthead">
      <p class="CalcLab__eyebrow">{labText.devNote}</p>
      <h1 class="CalcLab__title">{labText.title}</h1>
      <p class="CalcLab__intro">{labText.intro}</p>
      <div class="CalcLab__controls">
        <Segmented name={FIELDS.attempt} legend={labText.attempt} value={attempt}
          options={[{ value: 'A', label: labText.attemptA }, { value: 'B', label: labText.attemptB }]}
          onChange={value => { setAttempt(value); remember('attempt', value); }} />
        <Segmented name={FIELDS.policy} legend={labText.policy} value={policy}
          options={[{ value: 'off', label: labText.policyOff }, { value: 'scientific', label: labText.policyScientific },
            { value: 'graphing', label: labText.policyGraphing }, { value: 'switchable', label: labText.policySwitchable }]}
          onChange={value => { setPolicy(value); remember('policy', value); }} />
        <Segmented name={FIELDS.view} legend={labText.view} value={view}
          options={[{ value: 'workspace', label: labText.viewWorkspace }, { value: 'frame', label: labText.viewFrame }]}
          onChange={value => { setView(value); remember('view', value); }} />
      </div>
    </header>
    <WorkspaceView stores={stores} policy={policy} attempt={attempt} />
  </main>;
}

// `?new` is the bench of the new calculator (#717); everything above is the old one's lab, until #719 takes it away.
const bench = params.has('new');
document.title = bench ? calculatorBenchText.windowTitle : labText.windowTitle;
render(bench ? <CalculatorBench /> : <Lab />, document.getElementById('lab')!);
