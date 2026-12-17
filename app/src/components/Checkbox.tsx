import type { ComponentChildren, Ref } from 'preact';
import { Icon } from './Icon';
import { classes, stateClass, type ForcedState } from './state';
import './Checkbox.css';

/**
 * The acknowledgment checkbox of the confirmation dialogs (UI-DLG-01, UI-DLG-06, UI-DLG-08). A real checkbox input,
 * so Space toggles it and assistive technology reads its state; the visible box is ours.
 */
export type CheckboxProps = {
  checked: boolean;
  onChange?: (checked: boolean) => void;
  disabled?: boolean;
  state?: ForcedState;
  inputRef?: Ref<HTMLInputElement>;
  children?: ComponentChildren;
};

export function Checkbox({ checked, onChange, disabled = false, state, inputRef, children }: CheckboxProps) {
  return <label class={classes('Checkbox', checked && 'Checkbox--checked', disabled && 'Checkbox--disabled', stateClass(state))}>
    <input class="Checkbox__input" type="checkbox" ref={inputRef} checked={checked} disabled={disabled}
      onChange={(event) => onChange?.((event.currentTarget as HTMLInputElement).checked)} />
    <span class="Checkbox__box" aria-hidden="true"><Icon icon="check" class="Checkbox__tick" /></span>
    <span class="Checkbox__label">{children}</span>
  </label>;
}
