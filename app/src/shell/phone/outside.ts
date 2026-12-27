// What the phone shows outside the app's window: the widget, the launcher shortcuts and the daily reminder (#711). The
// native side draws them from the last `practice` part, with no engine running, so the part says when things change.
import { outlook } from '../../screens/trainer';
import type { Learner } from './parts';

/** A time by which every skill that has a date is due. */
const LATE = Number.MAX_SAFE_INTEGER;

/** When each skill of the programs in use becomes due, earliest first, and 0 for one that is. */
export function dueDates({ index, state, now }: Learner): number[] {
  const due = new Set(outlook(state, index, now).due.map(({ id }) => id));
  return outlook(state, index, LATE).due.map(({ id }) => due.has(id) ? 0 : state.skills.get(id)!.dueAt!).sort((a, b) => a - b);
}
