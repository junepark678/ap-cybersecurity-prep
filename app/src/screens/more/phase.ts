import type { Phase } from '../../engine';
export { beneathBreak } from '../../shell/hooks';

/** The screens More is offered on (UI-EXT-01, DEC-27): the working and review screens of either section. */
export const offersMore = (phase: Phase): boolean => phase.kind === 'question' || phase.kind === 'review';

/** What a change of screen is measured by: a deadline or a confirmation that moves the flow on closes every view. */
export const screenOf = (phase: Phase): string => `${phase.kind}:${'section' in phase ? phase.section : ''}`;
