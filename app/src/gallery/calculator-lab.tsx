import { render } from 'preact';
import { useEffect, useMemo, useState } from 'preact/hooks';
import '../styles/index.css';
import './calculator-lab.css';
import {
  CalculatorStores, CalculatorWorkspace, policyModes, useCalculatorTool, type CalculatorStore,
  type CalculatorPersistence, type CalculatorPolicy, type CalculatorState
} from '../calculator/ui';
import { Segmented, TextButton } from '../components';
import { ExamFrame, type FrameModel } from '../screens/frame';
import { bindAction, useShortcuts } from '../shell/keys';
import { cycleRegion, hasRegions } from '../shell/regions';
import { actsFromFields } from '../shell/sitting-keys';
import { calculatorLabText as labText } from '../text/calculator-lab';
import { CalculatorLabGraph } from './calculator-lab-graph';

/**
 * The calculator lab (development builds only, dist/gallery-calculator.html): the shipped calculator workspace of
 * #347 on its own, and mounted in the real exam frame through the same tool hook the sitting uses, under a policy the
 * lab chooses (no exam package runs a calculator module yet; #339 and #341 bring versioned plans to the sitting).
 * Each lab attempt's state is the ADR 0004 shape, kept in local storage under its own key, which stands in for the
 * attempt's `tools.calculator` until #350 stores it with the attempt.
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
const params = new URLSearchParams(location.search);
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

function GraphSlot({ store }: { store: CalculatorStore | null }) {
  if (params.has('fit') && store) return <CalculatorLabGraph store={store} />;
  return <div class="CalcLab__graphSlot">{labText.graphSlot}</div>;
}

/**
 * The region keys (F6 and Shift+F6, and their fallbacks) through the shell's own key dispatcher, bound as the sitting
 * binds them (shell/sitting-keys.ts), so the frame view cycles its regions, the calculator panel among them, as a
 * sitting does.
 */
function useRegionKeys() {
  const shortcuts = useMemo(() => (['regionNext', 'regionPrevious'] as const).map(id => bindAction(id, {
    inEditable: actsFromFields(id), available: () => hasRegions(), run: () => { cycleRegion(id === 'regionNext' ? 1 : -1); }
  })), []);
  useShortcuts(shortcuts, 'calculator-lab');
}

function FrameView({ stores, policy, attempt }: { stores: CalculatorStores; policy: CalculatorPolicy; attempt: Attempt }) {
  const modes = policyModes(policy);
  const store = modes.length ? stores.get(attempt, modes) : null;
  const tool = useCalculatorTool({ policy, attempt, stores, graphPanel: <GraphSlot store={store} /> });
  useRegionKeys();
  const model: FrameModel = {
    section: 'I', title: labText.frameTitle, studentName: labText.frameStudent, review: false, back: false, next: true,
    // A legacy section's frame: no policy tools (#341); its Calculator is the docked one, under the lab's own policy.
    partsMenu: false, tools: [],
    timer: { remainingSeconds: 30 * 60, hidden: false, warning: false, noticeOpen: false },
    position: { number: 1, total: 3, label: labText.frameQuestion.replace('{number}', '1').replace('{total}', '3') }
  };
  return <ExamFrame model={model} onCommand={() => {}}
    calculator={tool.available ? { open: tool.open, onToggle: tool.toggle, buttonRef: tool.buttonRef } : undefined}
    dockPanel={tool.panel}>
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
        : open ? <div class="CalcLab__card"><CalculatorWorkspace key={attempt} store={store} id={`lab-${attempt}`} graphPanel={<GraphSlot store={store} />} /></div>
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

document.title = labText.windowTitle;
render(<Lab />, document.getElementById('lab')!);
