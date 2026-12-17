import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { focusables, isKey } from './focus';
import { classes } from './state';
import './Popover.css';

/**
 * A white popup with a pointer toward the control that opened it (UI-NAV-01, UI-NAV-02, UI-DIR-01): about 8 px
 * corners, a soft shadow about 7 px wide and a caret centred on its anchor. Place it inside `PopoverAnchor` with the
 * opening control; `above` opens upward (the question menu over its pill), `below` drops down (the directions panel).
 * Escape calls `onDismiss`; the opener decides where focus goes.
 */
export function Popover({ placement = 'above', label, onDismiss, children }: { placement?: 'above' | 'below'; label: string; onDismiss?: () => void; children?: ComponentChildren }) {
  const popup = useRef<HTMLDivElement>(null);
  const interactive = Boolean(onDismiss);
  useLayoutEffect(() => {
    const root = popup.current;
    if (interactive && root) (focusables(root)[0] ?? root).focus({ preventScroll: true });
  }, [interactive]);
  return <div ref={popup} tabIndex={interactive ? -1 : undefined} class={classes('Popover', `Popover--${placement}`)} role="dialog" aria-label={label}
    onKeyDown={(event) => { if (onDismiss && isKey(event, 'Escape')) { event.preventDefault(); onDismiss(); } }}>
    <span class="Popover__caret" aria-hidden="true" />
    <div class="Popover__body">{children}</div>
  </div>;
}

export function PopoverAnchor({ children }: { children?: ComponentChildren }) {
  return <span class="PopoverAnchor">{children}</span>;
}
