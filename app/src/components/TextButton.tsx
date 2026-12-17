import type { ComponentChildren, Ref } from 'preact';
import { Icon, type IconName } from './Icon';
import { classes, stateClass, type ForcedState } from './state';
import './TextButton.css';

/**
 * A text control (DEC-11): plain near-black text such as Directions or Mark for Review; `underlined` bold text such
 * as Undo (UI-CHOICE-09); `link` blue text that stands in for a secondary pill (UI-DLG-07, UI-DLG-12); `danger` red
 * text such as Delete (DEC-50). `pressed` shows a toggled-on label in bold (Mark for Review when marked, UI-QBAR-04).
 */
export type TextButtonVariant = 'plain' | 'underlined' | 'link' | 'danger';

export type TextButtonProps = {
  variant?: TextButtonVariant;
  icon?: IconName;
  iconFilled?: boolean;
  iconAfter?: IconName;
  pressed?: boolean;
  disabled?: boolean;
  onClick?: (event: MouseEvent) => void;
  state?: ForcedState;
  buttonRef?: Ref<HTMLButtonElement>;
  'aria-expanded'?: boolean;
  'aria-haspopup'?: 'dialog';
  'aria-label'?: string;
  children?: ComponentChildren;
};

export function TextButton({ variant = 'plain', icon, iconFilled, iconAfter, pressed, disabled = false, onClick, state, buttonRef, children, ...aria }: TextButtonProps) {
  return <button type="button" ref={buttonRef}
    class={classes('TextButton', `TextButton--${variant}`, pressed && 'TextButton--pressed', stateClass(state))}
    aria-pressed={pressed}
    aria-disabled={disabled ? 'true' : undefined}
    onClick={(event) => { if (disabled) { event.preventDefault(); return; } onClick?.(event); }}
    {...aria}>
    {icon ? <Icon icon={icon} filled={iconFilled} class="TextButton__icon" /> : null}
    <span class="TextButton__label">{children}</span>
    {iconAfter ? <Icon icon={iconAfter} class="TextButton__icon TextButton__icon--after" /> : null}
  </button>;
}
