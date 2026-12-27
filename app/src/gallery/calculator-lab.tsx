import { render } from 'preact';
import { useMemo } from 'preact/hooks';
import '../styles/index.css';
import './calculator-lab.css';
import { CalculatorStores, useCalculatorTool, type CalculatorPersistence, type CalculatorPolicy, type CalculatorState } from '../calculator/ui';
import { ExamFrame, partTools, type FrameModel } from '../screens/frame';
import { useShortcuts } from '../shell/keys';
import { regionShortcuts } from '../shell/sitting-keys';
import { calculatorBenchText, calculatorLabText as labText } from '../text/calculator-lab';
import { CalculatorBench } from './calculator-bench';

/**
 * The calculator lab (development builds only, dist/gallery-calculator.html): the calculator in a box of any size, in
 * both looks (`CalculatorBench`), and with `?view=frame` in the real exam frame through the same tool hook and panel
 * a sitting uses (#350), under the policy `?policy=off|scientific|graphing|switchable` and for the lab attempt
 * `?attempt=A|B`. A lab attempt's state is the ADR 0004 shape, kept in local storage under its own key, which stands
 * in for the attempt's `tools.calculator`.
 */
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
  }
};

const POLICIES: readonly CalculatorPolicy[] = ['off', 'scientific', 'graphing', 'switchable'];
const params = new URLSearchParams(document.documentElement.dataset.query ?? location.search);
const pick = <T extends string>(value: string | null, allowed: readonly T[], fallback: T): T =>
  allowed.includes(value as T) ? value as T : fallback;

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

function Frame() {
  const stores = useMemo(() => new CalculatorStores(persistence), []);
  return <FrameView stores={stores} policy={pick(params.get('policy'), POLICIES, 'graphing')} attempt={pick(params.get('attempt'), ['A', 'B'] as const, 'A')} />;
}

const frame = params.get('view') === 'frame';
document.title = frame ? labText.windowTitle : calculatorBenchText.windowTitle;
render(frame ? <Frame /> : <CalculatorBench />, document.getElementById('lab')!);
