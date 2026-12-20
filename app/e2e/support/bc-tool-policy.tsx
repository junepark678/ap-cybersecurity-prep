import { render } from 'preact';
import { CalculatorSession, type SessionUpdate } from '../../src/calculator/session';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../src/content/versioned';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../../src/engine/plan-snapshot';
import { createPlanSession } from '../../src/engine/plan-session';
import { PlanSitting } from '../../src/screens/plan/PlanSitting';
import { createLocalStorage } from '../../src/storage';
import { createPlanAttempts } from '../../src/storage/plan-attempts';

export interface BoundaryHarness {
  session: ReturnType<typeof createPlanSession>;
  calculator: CalculatorSession;
  updates: SessionUpdate[];
  setTime(value: number): void;
}

declare global {
  interface Window { bcBoundary?: BoundaryHarness }
}

// Use the sitting's real tool slot while the calculator panel is developed separately.
const { planCatalogue } = (self as unknown as { APCY_DATA: { planCatalogue: VersionedCatalogueEntry[] } }).APCY_DATA;
const entry = planCatalogue.find(({ id }) => id === 'calculus-bc/may-2027/fx-bc-timed')!;
void createVersionedDataLoader().open(entry).then(exam => {
  const id = 'bc-tool-policy';
  const persistent = new URLSearchParams(location.search).has('persistent');
  const options = { timing: 'standard', allowEarlyEnd: persistent, clockOnExit: 'runs' } as const;
  let now = 0;
  const updates: SessionUpdate[] = [];
  const calculator = new CalculatorSession({ schedule: queueMicrotask, now: () => 0, onResult: update => updates.push(update) });
  const persistence = persistent ? createPlanAttempts({ inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot })
    .start(exam, { id, examId: entry.id, examHash: entry.hash, options }) : undefined;
  const session = createPlanSession({
    exam, id, clock: persistent ? { now: () => now } : Date, checkpoint: createLocalStorage().routes,
    options, persistence, calculator: persistent ? calculator : undefined
  });
  if (persistent) {
    calculator.request([{ id: 'first', text: '7*7' }]);
    window.bcBoundary = { session, calculator, updates, setTime(value) { now = value; } };
  }
  render(<PlanSitting session={session} onLeave={() => {}} tools={({ calculator, reference }) => <>
    {calculator && <output aria-label="Calculator policy">{calculator.mode} / {calculator.onEnter}</output>}
    {reference && <output aria-label="Reference policy">Available</output>}
  </>} />, document.getElementById('app')!);
});
