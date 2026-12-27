// What the phone shows outside the app's window: the widget, the launcher shortcuts and the daily reminder (#711). The
// native side draws them from the last `practice` part, with no engine running, so the part says when things change.
import { outlook } from '../../screens/trainer';
import type { SetController } from '../../trainer/set';
import type { Learner } from './parts';

/** A time by which every skill that has a date is due. */
const LATE = Number.MAX_SAFE_INTEGER;

/** When each skill of the programs in use becomes due, earliest first, and 0 for one that is. */
export function dueDates({ index, state, now }: Learner): number[] {
  const due = new Set(outlook(state, index, now).due.map(({ id }) => id));
  return outlook(state, index, LATE).due.map(({ id }) => due.has(id) ? 0 : state.skills.get(id)!.dueAt!).sort((a, b) => a - b);
}

/** Whether the question on screen has its answer, and the answer is kept: Start then goes on to the one after it. */
export function answered(sets: SetController): boolean {
  const view = sets.view();
  return view.phase === 'checked' && view.saved === 'saved';
}

/** Whether the question on screen holds something that is not kept yet: what was entered, or an answer that was not saved. */
export function entered(sets: SetController): boolean {
  const view = sets.view();
  return view.phase === 'question' ? view.text !== '' : view.phase === 'checked' && view.saved !== 'saved';
}
