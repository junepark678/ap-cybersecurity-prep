import type { ComponentChildren } from 'preact';
import { Icon } from './Icon';
import { classes } from './state';
import './Disclosure.css';

/**
 * A button that shows or hides a region (own design, #95): our chevron turns from right to down when open, and the
 * button reports `aria-expanded` for the region it controls. The caller draws the region and keeps the state.
 */
export function Disclosure({ open, onToggle, controls, label, children }: {
  open: boolean; onToggle: () => void; controls: string; /** A fuller accessible name than the visible text. */ label?: string; children: ComponentChildren;
}) {
  return <button type="button" class={classes('Disclosure', open && 'Disclosure--open')} aria-expanded={open} aria-controls={controls}
    aria-label={label} onClick={onToggle}>
    <Icon icon="chevron-right" class="Disclosure__icon" />
    <span class="Disclosure__label">{children}</span>
  </button>;
}
