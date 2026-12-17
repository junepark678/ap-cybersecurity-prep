import type { ComponentChildren, Ref } from 'preact';
import { Icon, type IconName } from './Icon';
import { classes, stateClass, type ForcedState } from './state';
import './ToolButton.css';

/**
 * A header tool: an icon over a label (UI-HEAD-07). `open` draws the 2 px dark underline under the label while its
 * menu or panel is open (UI-HEAD-08, UI-HEAD-10, UI-MORE-03); `muted` is the mid-grey look of Annotate while the
 * annotation sheet is open, with no underline (UI-ANN-18). The focus ring box is the button box, 34 by 51 px at the
 * least (UI-HEAD-10).
 */
export type ToolButtonProps = {
  icon: IconName;
  open?: boolean;
  muted?: boolean;
  /** `aria-expanded` when it differs from `open`: the annotation sheet is open without the underline (UI-ANN-18). */
  expanded?: boolean;
  /** Shown but not operable: the disabled ink, no hover or press, and `onClick` is not called. */
  disabled?: boolean;
  onClick?: (event: MouseEvent) => void;
  state?: ForcedState;
  buttonRef?: Ref<HTMLButtonElement>;
  'aria-haspopup'?: 'menu' | 'dialog';
  children?: ComponentChildren;
};

export function ToolButton({ icon, open = false, muted = false, expanded, disabled = false, onClick, state, buttonRef, children, ...aria }: ToolButtonProps) {
  return <button type="button" ref={buttonRef}
    class={classes('ToolButton', open && 'ToolButton--open', muted && 'ToolButton--muted', stateClass(state))}
    aria-expanded={aria['aria-haspopup'] ? (expanded ?? open) : undefined} aria-disabled={disabled ? 'true' : undefined} {...aria}
    onClick={disabled ? undefined : onClick}>
    <Icon icon={icon} class="ToolButton__icon" />
    <span class="ToolButton__label">{children}</span>
  </button>;
}
