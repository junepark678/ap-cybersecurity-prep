import type { Ref } from 'preact';
import { Icon, type IconName } from './Icon';
import { classes, stateClass, type ForcedState } from './state';
import './IconButton.css';

/**
 * An icon-only button; `label` is its accessible name. `plain` has no frame at rest (Close, the per-choice
 * eliminate control). `toggle` is the framed square of the Option Eliminator (UI-QBAR-06): a thin dark-grey
 * border and white inside when off, solid blue-violet with a white icon when on; `pressed` sets it on.
 */
export type IconButtonProps = {
  icon: IconName;
  label: string;
  variant?: 'plain' | 'toggle';
  size?: 'eliminator' | 'close' | 'choice' | 'regular';
  pressed?: boolean;
  disabled?: boolean;
  onClick?: (event: MouseEvent) => void;
  state?: ForcedState;
  buttonRef?: Ref<HTMLButtonElement>;
};

export function IconButton({ icon, label, variant = 'plain', size = 'regular', pressed, disabled = false, onClick, state, buttonRef }: IconButtonProps) {
  return <button type="button" ref={buttonRef} aria-label={label}
    class={classes('IconButton', `IconButton--${variant}`, `IconButton--${size}`, pressed && 'IconButton--on', stateClass(state))}
    aria-pressed={variant === 'toggle' ? Boolean(pressed) : undefined}
    aria-disabled={disabled ? 'true' : undefined}
    onClick={(event) => { if (disabled) { event.preventDefault(); return; } onClick?.(event); }}>
    <Icon icon={icon} class="IconButton__icon" />
  </button>;
}
