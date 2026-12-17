import type { ComponentChildren, Ref } from 'preact';
import { Icon, type IconName } from './Icon';
import { classes, stateClass, type ForcedState } from './state';
import './Pill.css';

/**
 * primary: solid accent blue (Next, Back, Save). secondary: white with a thin dark outline (dialog return, Hide).
 * outlined: white with an accent outline and label (Go to Review Page). dark: near-black (Question N of M).
 * attention: yellow (Directions Close, Resume Testing). on-dark: white outline on a dark screen (Skip Break).
 */
export type PillVariant = 'primary' | 'secondary' | 'outlined' | 'dark' | 'attention' | 'on-dark';
/** The measured sizes: each sets the height and the minimum width the spec records for that pill. */
export type PillSize = 'nav' | 'question' | 'hide' | 'review' | 'close' | 'save' | 'resume' | 'break';

export type PillProps = {
  variant?: PillVariant;
  size?: PillSize;
  /** Shown greyed, with no hover, press or activation (DEC-11, DEC-13); it stays focusable so it can be announced. */
  disabled?: boolean;
  icon?: IconName;
  iconAfter?: IconName;
  onClick?: (event: MouseEvent) => void;
  state?: ForcedState;
  buttonRef?: Ref<HTMLButtonElement>;
  'aria-label'?: string;
  'aria-expanded'?: boolean;
  'aria-haspopup'?: 'menu' | 'dialog';
  children?: ComponentChildren;
};

export function Pill({ variant = 'primary', size = 'nav', disabled = false, icon, iconAfter, onClick, state, buttonRef, children, ...aria }: PillProps) {
  return <button type="button" ref={buttonRef}
    class={classes('Pill', `Pill--${variant}`, `Pill--${size}`, stateClass(state))}
    aria-disabled={disabled ? 'true' : undefined}
    onClick={(event) => { if (disabled) { event.preventDefault(); return; } onClick?.(event); }}
    {...aria}>
    {icon ? <Icon icon={icon} /> : null}
    <span class="Pill__label">{children}</span>
    {iconAfter ? <Icon icon={iconAfter} /> : null}
  </button>;
}
