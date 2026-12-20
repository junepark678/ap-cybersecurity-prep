import { render } from 'preact';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../src/content/versioned';
import { createPlanSession } from '../../src/engine/plan-session';
import { PlanSitting } from '../../src/screens/plan/PlanSitting';
import { createLocalStorage } from '../../src/storage';

// Use the sitting's real tool slot while the calculator panel is developed separately.
const { planCatalogue } = (self as unknown as { APCY_DATA: { planCatalogue: VersionedCatalogueEntry[] } }).APCY_DATA;
const entry = planCatalogue.find(({ id }) => id === 'calculus-bc/may-2027/fx-bc-timed')!;
void createVersionedDataLoader().open(entry).then(exam => {
  const session = createPlanSession({
    exam, id: 'bc-tool-policy', clock: Date, checkpoint: createLocalStorage().routes,
    options: { timing: 'standard', allowEarlyEnd: false, clockOnExit: 'runs' }
  });
  render(<PlanSitting session={session} onLeave={() => {}} tools={({ calculator, reference }) => <>
    {calculator && <output aria-label="Calculator policy">{calculator.mode} / {calculator.onEnter}</output>}
    {reference && <output aria-label="Reference policy">Available</output>}
  </>} />, document.getElementById('app')!);
});
