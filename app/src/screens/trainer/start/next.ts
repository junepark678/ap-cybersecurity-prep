import { fill } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';
import { startText } from '../../../text/trainer-start';
import type { SetChoice } from '../../../trainer/next-up';
import type { LearnerState, Line, SetPlan, TrainerIndex } from '../../../trainer/types';
import { choicePlan, currentChoice, type Choice, type Note } from './choice';

export type { SetChoice };

/**
 * The set that is offered next. This is the only place that decides it: for the button on Start, for the questions of
 * Next up, and at the end of a set, with that set as `after`. Another of the same kind follows a set, and what is
 * chosen on Start follows a placement.
 */
export function nextSet(state: LearnerState, index: TrainerIndex, lines: readonly Line[], note: Note, { after, minutes = state.prefs.minutes }: {
  after?: SetPlan; minutes?: number;
} = {}): SetChoice {
  if (after && after.mode !== 'placement') return { mode: after.mode, minutes: after.minutes, program: after.program, skills: after.skills };
  return choicePlan(currentChoice(lines, note, state, index), minutes);
}

/** What the button that goes on after `plan` says. */
export const goOnWords = ({ mode }: SetPlan, { minutes }: SetChoice): string =>
  fill(mode === 'placement' ? startText.start : skillsText.again, { minutes });

export const isEverything = ({ program, skills }: Choice): boolean => !program && !skills.length;
