/**
 * A pointer or focus state drawn on purpose, so the gallery can show hover, pressed and keyboard focus side by side
 * without a pointer or keyboard. Screens never pass it; real :hover, :active and :focus-visible draw the same styles.
 */
export type ForcedState = 'hover' | 'pressed' | 'focus';

export const stateClass = (state?: ForcedState): string => (state ? `is-${state}` : '');

export const classes = (...names: (string | false | null | undefined)[]): string => names.filter(Boolean).join(' ');
