import type { ComponentChildren } from 'preact';
import { useRadioFocus } from './focus';
import { classes } from './state';
import './Segmented.css';

export interface SegmentedOption<T extends string> {
  value: T;
  label: ComponentChildren;
  /** A modifier for the option's checked colour: `positive`, `negative` or the default accent. */
  tone?: 'positive' | 'negative' | 'neutral';
}

export type SegmentedProps<T extends string> = {
  /** The group's name: the radios' shared `name`, unique on the page. */
  name: string;
  /** The group's visible or accessible label. */
  legend: ComponentChildren;
  /** Draw the legend for assistive technology only. */
  hideLegend?: boolean;
  options: readonly SegmentedOption<T>[];
  value: T;
  onChange?: (value: T) => void;
  /** Every option stays readable but none can be chosen (a read-only window). */
  disabled?: boolean;
  /** `compact` for a row of short choices inside a dense list. */
  size?: 'regular' | 'compact';
};

/**
 * A single choice drawn as joined segments (own design, #95): native radio inputs inside a fieldset, so arrow keys,
 * Space and the group's one Tab stop work as for any radio group and assistive technology reads the legend and the
 * checked option. The checked segment is filled; its label stays in place, so a choice never moves the row. The
 * DEC-10 ring goes around the focused segment.
 */
export function Segmented<T extends string>({ name, legend, hideLegend, options, value, onChange, disabled = false, size = 'regular' }: SegmentedProps<T>) {
  const focus = useRadioFocus();
  return <fieldset class={classes('Segmented', `Segmented--${size}`, disabled && 'Segmented--disabled')} disabled={disabled} {...focus}>
    <legend class={classes('Segmented__legend', hideLegend && 'Segmented__legend--hidden')}>{legend}</legend>
    <div class="Segmented__options">
      {options.map(option => <label key={option.value}
        class={classes('Segmented__option', option.value === value && 'Segmented__option--checked', option.tone && `Segmented__option--${option.tone}`)}>
        <input class="Segmented__input" type="radio" name={name} value={option.value} checked={option.value === value} disabled={disabled}
          onChange={() => { if (!disabled) onChange?.(option.value); }} />
        <span class="Segmented__label">{option.label}</span>
      </label>)}
    </div>
  </fieldset>;
}
