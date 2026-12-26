import { migrate } from '../storage/snapshot';
import type { AttemptSnapshot } from '../engine';
import type { PlanSnapshot } from '../engine/plan-snapshot';

type Held = Pick<Storage, 'length' | 'key' | 'getItem' | 'setItem' | 'removeItem'>;

/** There only while the Trainer is what was used last. A note of this device, in no log and no folder. */
const NOTE = 'apcy:opens-in-trainer';
const V1 = 'apcy:v1:attempt:', V2 = 'apcy:v2:attempt:';

/** Remembers for the next start which of the two is on screen. Where nothing can be kept the app opens with Home. */
export function noteTrainer(open: boolean, storage: () => Held = () => localStorage): void {
  try {
    if (open) storage().setItem(NOTE, '1');
    else storage().removeItem(NOTE);
  } catch { /* see above */ }
}

/** Whether the clock of a sitting's open section or break is still going, by its saved record alone. */
function running(key: string, raw: string | null, now: number): boolean {
  try {
    const record = JSON.parse(raw ?? 'null');
    if (key.startsWith(V2)) {
      const { phase, deadline, left, frozen } = (record.snapshot as PlanSnapshot).state;
      const until = phase.kind === 'break' ? phase.deadline : left && frozen !== null ? null : deadline;
      return until !== null && until > now;
    }
    const { phase, attempt } = migrate('snapshot' in record ? record.snapshot : record) as AttemptSnapshot;
    if (phase.kind === 'break') return attempt.break.deadline !== null && attempt.break.deadline > now;
    if (phase.kind !== 'question' && phase.kind !== 'review' && phase.kind !== 'unscheduledBreak') return false;
    const { timer } = attempt.sections[phase.section];
    return timer.mode === 'deadline' && timer.deadline > now;
  } catch {
    // Home says what is wrong with it. It has no clock that anyone could go back to.
    return false;
  }
}

/** Whether the app opens with the Trainer: it was used last, and no mock exam is waiting with its clock running. */
export function opensInTrainer(now: number, storage: () => Held = () => localStorage): boolean {
  try {
    const held = storage();
    if (held.getItem(NOTE) === null) return false;
    const keys = Array.from({ length: held.length }, (_, at) => held.key(at) ?? '');
    return !keys.some(key => (key.startsWith(V1) || key.startsWith(V2)) && running(key, held.getItem(key), now));
  } catch {
    return false;
  }
}
