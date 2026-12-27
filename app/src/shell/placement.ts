import { latestPrefs } from '../trainer/prefs';
import type { SetController } from '../trainer/set';
import type { EventLog, Program } from '../trainer/types';

/**
 * Goes on with the open placement of that program, or begins one. Null: the programs that are on, together. A set with
 * nothing left to ask ends as it is continued.
 */
export async function openPlacement({ sets, log }: { sets: SetController | null; log: EventLog }, program: Program | null): Promise<boolean> {
  if (!sets) return false;
  await sets.retry();
  const plan = (await sets.resumable())?.plan;
  if (plan?.mode === 'placement' && plan.program === program) return await sets.resume() || sets.view().phase === 'ended';
  return sets.start({ mode: 'placement', minutes: latestPrefs(log.lines()).minutes, program, skills: [] });
}
