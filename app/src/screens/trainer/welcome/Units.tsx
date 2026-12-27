import { fill } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { Unit } from './placement';

/** What a placement found in each unit, as counts. */
export function Units({ units }: { units: readonly Unit[] }) {
  return <section aria-labelledby="summary-units">
    <h2 id="summary-units">{goalsText.units}</h2>
    <ul class="TrainerList">{units.map(({ id, title, right, count }) => <li key={id} class="SummaryRow">
      <span class="SummaryRow__title">{title}</span>
      <span class="TrainerList__state">{count ? fill(goalsText.unitRight, { right, count }) : goalsText.unitNone}</span>
    </li>)}</ul>
  </section>;
}
