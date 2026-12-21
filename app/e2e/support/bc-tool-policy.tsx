import { useState } from 'preact/hooks';
import { render } from 'preact';
import { CalculatorStores, CalculatorWorkspace, type CalculatorPolicy } from '../../src/calculator/ui';
import { CalculatorLabGraph } from '../../src/gallery/calculator-lab-graph';
import { CalculatorSession, type SessionUpdate } from '../../src/calculator/session';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../src/content/versioned';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../../src/engine/plan-snapshot';
import { createPlanSession, type PlanSession } from '../../src/engine/plan-session';
import { PlanSittingScreen } from '../../src/shell/plan-sitting';
import { createLocalStorage } from '../../src/storage';
import { createPlanAttempts } from '../../src/storage/plan-attempts';

// Use the sitting's real tool slot while the calculator panel is developed separately.
const { planCatalogue } = (self as unknown as { APCY_DATA: { planCatalogue: VersionedCatalogueEntry[] } }).APCY_DATA;
const entry = planCatalogue.find(({ id }) => id === 'calculus-bc/may-2027/fx-bc-timed')!;
function FitWorkspace({ session, policy }: { session: PlanSession; policy: CalculatorPolicy }) {
  const [stores] = useState(() => new CalculatorStores({
    read: () => session.getState().tools.calculator,
    write: (_attempt, value) => { void session.dispatch({ type: 'calculator', value }); }
  }));
  if (policy !== 'graphing') return null;
  const store = stores.get(session.id, ['graphing']);
  return <CalculatorWorkspace store={store} graphPanel={<CalculatorLabGraph store={store} />} />;
}

void createVersionedDataLoader().open(entry).then(async exam => {
  const id = 'bc-tool-policy';
  const params = new URLSearchParams(location.search);
  const fit = params.has('fit');
  const persistent = fit || params.has('persistent');
  const options = { timing: 'standard', allowEarlyEnd: persistent, clockOnExit: 'runs' } as const;
  let now = 0;
  const updates: SessionUpdate[] = [];
  const calculator = new CalculatorSession({ schedule: queueMicrotask, now: () => 0, onResult: update => updates.push(update) });
  const attempts = createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot });
  const persistence = fit && attempts.list().some(attempt => attempt.id === id)
    ? await attempts.open(exam, id)
    : persistent ? attempts.start(exam, { id, examId: entry.id, examHash: entry.hash, options }) : undefined;
  const session = createPlanSession({
    exam, id, clock: persistent ? { now: () => now } : Date, checkpoint: createLocalStorage().routes,
    options, persistence, calculator: persistent ? calculator : undefined
  });
  if (persistent) {
    calculator.request([{ id: 'first', text: '7*7' }]);
    window.bcBoundary = { session, calculator, updates, setTime(value) { now = value; } };
  }
  render(<PlanSittingScreen session={session} title={exam.manifest.plan.title} onLeave={() => {}} tools={({ calculator, reference }) => <>
    {fit && calculator && <FitWorkspace session={session} policy={calculator.mode} />}
    {calculator && <output aria-label="Calculator policy">{calculator.mode} / {calculator.onEnter}</output>}
    {reference && <output aria-label="Reference policy">Available</output>}
  </>} />, document.getElementById('app')!);
});
