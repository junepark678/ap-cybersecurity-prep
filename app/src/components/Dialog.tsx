import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useId, useRef } from 'preact/hooks';
import { Icon, type IconName } from './Icon';
import { IconButton } from './IconButton';
import { focusables, isKey } from './focus';
import { classes } from './state';
import './Dialog.css';

/**
 * A dimmed layer over the page. `dialog` is the confirmation scrim (white reads #323232, UI-DLG-05); `panel` is the
 * lighter dim of the directions panel (white reads #b3b3b3, UI-DIR-02). `contained` fills its positioned parent
 * instead of the window (the gallery's samples).
 */
export function Scrim({ variant = 'dialog', contained = false, onPress }: { variant?: 'dialog' | 'panel'; contained?: boolean; onPress?: () => void }) {
  return <div class={classes('Scrim', `Scrim--${variant}`, contained && 'Scrim--contained')} aria-hidden="true"
    onPointerDown={(event) => { event.preventDefault(); onPress?.(); }} />;
}

export type DialogProps = {
  title: string;
  /** Accessible name of the title-row close control. */
  closeLabel: string;
  onClose: () => void;
  /** A status icon of ours beside the title (the red warning of the move-on variant, UI-DLG-07). */
  icon?: IconName;
  /** The button row, aligned right (UI-DLG-06). */
  actions?: ComponentChildren;
  /** Drawn in place without trapping focus or dimming the window: the gallery's static samples. */
  inline?: boolean;
  scrollable?: boolean;
  /** An extra class on the dialog layer, for a screen's own variant (the scrollable views of DEC-17). */
  class?: string;
  /**
   * Names the dialog for the shell's key dispatcher (`data-key-scope`): shortcuts that declare the same scope still run
   * while it is open (DEC-17: the shortcut that opened Help or Shortcuts closes it); every other shortcut does not.
   */
  keyScope?: string;
  children?: ComponentChildren;
};

/**
 * A modal confirmation dialog (UI-DLG-01, UI-DLG-08): a white panel centred over a dimmed page, a title row with a
 * close control at the right, body lines and a right-aligned button row. While open it traps focus: focus moves into
 * the panel on open, Tab and Shift+Tab cycle inside it, and focus that lands outside is brought back. Escape and the
 * close control call `onClose`. When the dialog closes, focus returns to the element that had it when it opened.
 * The panel is 900 px wide (UI-DLG-02), at least 251 px tall (UI-DLG-03), its top 38% down the window (UI-DLG-04).
 */
export function Dialog({ title, closeLabel, onClose, icon, actions, inline = false, scrollable = false, class: extra, keyScope, children }: DialogProps) {
  const panel = useRef<HTMLDivElement>(null);
  const titleId = useId();
  const close = useRef(onClose);
  close.current = onClose;
  useLayoutEffect(() => {
    if (inline || !panel.current) return undefined;
    const root = panel.current;
    const opener = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    const first = () => focusables(root)[0] ?? root;
    // The control that a dialog marks as its safe answer. A dialog taller than the window stays at its title all the same.
    const marked = root.querySelector<HTMLElement>('[data-focus-first]');
    if (marked) marked.focus({ preventScroll: true });
    // Else the first control after the title row, so a keyboard user starts in the body rather than on Close.
    else (focusables(root).find(element => !element.closest('.Dialog__titleRow')) ?? first()).focus();
    const onKeyDown = (event: KeyboardEvent) => {
      if (isKey(event, 'Escape')) { event.preventDefault(); event.stopPropagation(); close.current(); return; }
      if (!isKey(event, 'Tab')) return;
      const items = focusables(root);
      if (!items.length) { event.preventDefault(); root.focus(); return; }
      const active = document.activeElement;
      const outside = !root.contains(active);
      if (event.shiftKey && (outside || active === items[0])) { event.preventDefault(); items[items.length - 1].focus(); }
      else if (!event.shiftKey && (outside || active === items[items.length - 1])) { event.preventDefault(); items[0].focus(); }
    };
    const onFocusIn = (event: FocusEvent) => { if (!root.contains(event.target as Node)) first().focus(); };
    document.addEventListener('keydown', onKeyDown, true);
    document.addEventListener('focusin', onFocusIn);
    return () => {
      document.removeEventListener('keydown', onKeyDown, true);
      document.removeEventListener('focusin', onFocusIn);
      // Let the frame remove inert and the dialog unmount before returning focus.
      queueMicrotask(() => {
        if (opener?.isConnected && document.activeElement === document.body) opener.focus();
      });
    };
  }, [inline]);
  return <div class={classes('Dialog', inline && 'Dialog--inline', extra)}>
    <Scrim variant="dialog" contained={inline} />
    <div ref={panel} class="Dialog__panel" role="dialog" aria-modal={inline ? undefined : 'true'} aria-labelledby={titleId} tabIndex={-1}
      data-key-scope={keyScope}>
      <div class="Dialog__titleRow">
        {icon ? <Icon icon={icon} class="Dialog__icon" /> : null}
        <h2 class="Dialog__title" id={titleId}>{title}</h2>
        <IconButton icon="close" size="close" label={closeLabel} onClick={onClose} />
      </div>
      <div class="Dialog__body" tabIndex={scrollable ? 0 : undefined}
        role={scrollable ? 'region' : undefined} aria-labelledby={scrollable ? titleId : undefined}>{children}</div>
      {actions ? <div class="Dialog__actions">{actions}</div> : null}
    </div>
  </div>;
}
