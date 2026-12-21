import { render } from 'preact';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../src/content/versioned';
import { createPlanSession } from '../../src/engine/plan-session';
import { PlanResults } from '../../src/screens/results';
import { PlanSittingScreen } from '../../src/shell/plan-sitting';
import './plan-frame-boundary';

// The framed sitting (#435) over a compiled fixture, with the review scope of each module named by `all` widened to
// "all" in memory. No committed fixture reviews its includes, so this is how the review card's read-only rows are seen
// (ADR 0003 section 5). The session is exposed so a test can move through earlier parts at once.
const params = new URLSearchParams(location.search);
const { planCatalogue } = (self as unknown as { APCY_DATA: { planCatalogue: VersionedCatalogueEntry[] } }).APCY_DATA;
const entry = planCatalogue.find(({ id }) => id === params.get('form'))!;
void createVersionedDataLoader().open(entry).then(exam => {
  for (const id of params.getAll('all')) exam.manifest.plan.modules.find(module => module.id === id)!.review = 'all';
  // With `budget`, an edit fits only while `control.refuse` is false: how a test sees an attempt with no room left for
  // a highlight (#452) without filling one. Nothing is stored.
  const control = { refuse: false };
  const session = createPlanSession({
    exam, id: 'plan-frame', clock: Date, options: { timing: 'untimed', allowEarlyEnd: true, clockOnExit: 'runs' },
    persistence: params.has('budget') ? { save: () => {}, owns: () => true, fitsEdit: () => !control.refuse } : undefined,
  });
  window.planFrame = { session, control };
  render(<PlanSittingScreen session={session} title={exam.manifest.plan.title} onLeave={() => {}}
    results={view => <PlanResults {...view} />} />, document.getElementById('app')!);
});
