import { fill, trainerText } from '../../../text/trainer';
import type { SetPlan } from '../../../trainer/types';
import { Button, Page } from '../layout';

/** Stands in for the question screen, which #532 puts here. The set is open in the log, so Start offers to continue it. */
export function SetPlaceholder({ plan, onLeave }: { plan: SetPlan; onLeave: () => void }) {
  return <Page title={fill(trainerText.setTitle, { minutes: plan.minutes })} action={<Button onClick={onLeave}>{trainerText.leaveSet}</Button>}>
    <p>{trainerText.setPending}</p>
  </Page>;
}
