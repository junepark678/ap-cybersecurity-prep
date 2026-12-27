// What the phone's pages of skills ask of the engine (#708): the choice that the grid keeps, a set on one skill, a
// focus session, the quick checks of a sheet, and what the question page is told of a session's clock and of the trap
// a wrong answer ran into. Each is what the desktop's pages do (`screens/trainer/sheets/Sheets.tsx`,
// `skills/Progress.tsx`, `choose/Choose.tsx`). `host.tsx` calls them.
import { choiceOf, choosable, loadSheet, type Choice, type Items } from '../../screens/trainer';
import { checksNow, sessionSteps } from '../../trainer/focus';
import { gradeAnswer } from '../../trainer/grade';
import type { SetController, SetView, Step } from '../../trainer/set';
import type { SetPlan, TrainerPack, TrainerSheet } from '../../trainer/types';
import type { Program, QuestionPart } from './contract';
import type { Learner } from './parts';

type ReadPack = (skill: string) => Promise<TrainerPack>;

/**
 * The choice of the skills selected on the grid. All of a program is that program and all of them is everything, so
 * that a skill that is added later is part of it.
 */
export const choiceFor = ({ state, index }: Learner, program: Program | null, skills: readonly string[]): Choice =>
  skills.length ? choiceOf(new Set(skills), choosable(state, index)) : { program, skills: [] };

/** Begins a set in place of any open one, as a skill's page and a sheet do. False when it did not start. */
async function begin(sets: SetController, plan: Omit<SetPlan, 'set'>, steps?: readonly Step[]): Promise<boolean> {
  // An answer that could not be saved is tried once more first: no set starts over it.
  await sets.retry();
  return sets.start(plan, steps);
}

const only = ({ state }: Learner, skill: string): Omit<SetPlan, 'set'> => ({ mode: 'skill', minutes: state.prefs.minutes, program: null, skills: [skill] });

/** A set on one skill. It is no choice of what is practised: Start goes on as before. */
export const drill = (known: Learner, sets: SetController, skill: string): Promise<boolean> => begin(sets, only(known, skill));

/** A focus session on one skill: its sheet, the quick checks of it, then questions for so many minutes. */
export async function focus(known: Learner, sets: SetController, pack: ReadPack, skill: string, minutes: number): Promise<boolean> {
  const { index, state, now } = known, sheet = await loadSheet(index, pack, skill);
  return begin(sets, { mode: 'focus', minutes, program: null, skills: [skill] }, sessionSteps(sheet ? [sheet] : [], state, index, now));
}

/** Goes on with the focus session that was left open on that skill, in memory or on the device. False when it is there no more. */
export async function focusOn(sets: SetController, skill: string): Promise<boolean> {
  const mine = (plan: SetPlan) => plan.mode === 'focus' && plan.skills[0] === skill;
  const view = sets.view();
  if (view.phase !== 'idle' && view.phase !== 'ended') return mine(view.plan);
  const left = await sets.resumable();
  // One whose time ran out while it was away ends as it is opened, and its page is left.
  return !!left && mine(left.plan) && (await sets.resume() || sets.view().phase === 'ended');
}

/** The quick checks of a sheet: those left of the set that is open on them, which goes on, or all that can be asked now. */
export async function quickChecks(known: Learner, sets: SetController, sheet: TrainerSheet, clock: () => number): Promise<boolean> {
  const { index, state } = known, now = checksNow(sheet, state, index, clock(), await sets.resumable());
  if (now.open && await sets.resume()) {
    // The feedback on the last answer was seen when it was given.
    const view = sets.view();
    if (view.phase === 'checked' && view.saved === 'saved') await sets.next();
    return true;
  }
  return begin(sets, only(known, sheet.skill), now.steps);
}

/** The trap that the wrong answer on screen ran into, where the question names one. */
export function trapOf(items: Items | undefined, view: SetView): string | null {
  if (view.phase !== 'checked' || view.ok || view.given === null) return null;
  const item = items?.ready(view.pick);
  const grade = item ? gradeAnswer(item.answer, view.given) : null;
  return grade && grade.status === 'wrong' ? grade.trap : null;
}

/**
 * The clock of a focus session as the question page shows it, and of a set of so many minutes from Start (`minutes`):
 * their time ends them. `onPage`: the set is on screen, where its time runs.
 */
export function clockOf(sets: SetController, view: SetView, onPage: boolean, minutes = false): QuestionPart['clock'] {
  if (view.phase === 'idle' || view.phase === 'ended' || !(view.plan.mode === 'focus' || (minutes && view.plan.mode === 'quick'))) return null;
  const { ms, limit } = sets.time();
  return { left: Math.max(0, limit - ms), runs: onPage && view.phase !== 'timeup', shown: sets.clockShown() };
}
