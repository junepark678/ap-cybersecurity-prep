import type { EngineState, Phase } from '../../engine';

/**
 * The working screen an unscheduled break covers (DEC-27): its question or review page, so the shell keeps that screen
 * mounted under the break, with its scroll positions and selection, and returns to it unchanged. Any other state is
 * returned as it is.
 */
export function beneathBreak(state: Readonly<EngineState>): Readonly<EngineState> {
  const { phase, attempt } = state;
  if (phase.kind !== 'unscheduledBreak' || !attempt) return state;
  const under: Phase = phase.returnTo === 'review' ? { kind: 'review', section: phase.section } :
    { kind: 'question', section: phase.section, index: attempt.sections[phase.section].index };
  return { ...state, phase: under };
}

/** The screens More is offered on (UI-EXT-01, DEC-27): the working and review screens of either section. */
export const offersMore = (phase: Phase): boolean => phase.kind === 'question' || phase.kind === 'review';

/** What a change of screen is measured by: a deadline or a confirmation that moves the flow on closes every view. */
export const screenOf = (phase: Phase): string => `${phase.kind}:${'section' in phase ? phase.section : ''}`;
