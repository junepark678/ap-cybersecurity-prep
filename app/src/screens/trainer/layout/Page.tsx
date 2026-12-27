import type { ComponentChildren } from 'preact';
import { useContext } from 'preact/hooks';
import { Icon } from '../../../components';
import { classes } from '../../../components/state';
import { Corners } from './corners';

/** One screen of the Trainer. `styles/trainer-tokens.ts` says what goes into each slot. */
export function Page({ title, bar, trailing, notice, action, class: extra, children }: {
  title: string;
  /** A row of its own over the heading: what the page is set to, with the way to Settings and Home. */
  bar?: ComponentChildren;
  /** The end of the heading's row: a count, a short label, a quiet button. */
  trailing?: ComponentChildren;
  notice?: ComponentChildren;
  /** What follows from reading the page: a row of buttons at its end. */
  action?: ComponentChildren;
  class?: string;
  children?: ComponentChildren;
}) {
  const { home, settings } = useContext(Corners);
  return <main class={classes('TrainerPage', extra)}>
    {bar ? <div class="TrainerPage__bar">{home}{bar}{settings}</div> : null}
    <header class="TrainerPage__header">
      {bar ? null : home}
      <h1 class="TrainerPage__title" tabIndex={-1}>{title}</h1>
      {trailing || (settings && !bar) ? <div class="TrainerPage__trailing">{trailing}{bar ? null : settings}</div> : null}
    </header>
    {/* Kept in place while empty, so that a notice is a change a screen reader announces. */}
    <div class="TrainerPage__notice" role="status">{notice}</div>
    <div class="TrainerPage__body">{children}</div>
    {action ? <div class="TrainerPage__action">{action}</div> : null}
  </main>;
}

/** The Trainer's button, of one size and as wide as its word. `primary` is for a page's one main action. A `busy` one keeps its place and focus and does nothing. */
export function Button({ variant = 'quiet', busy, focusFirst, onClick, children }: { variant?: 'primary' | 'quiet'; busy?: boolean; focusFirst?: boolean; onClick: () => void; children: ComponentChildren }) {
  return <button type="button" class={`TrainerButton TrainerButton--${variant}`} aria-disabled={busy || undefined} data-focus-first={focusFirst || undefined} onClick={busy ? undefined : onClick}>{children}</button>;
}

/** One sentence that needs attention, with at most one action. `check` is for good news. */
export function Notice({ icon = 'warning', action, onAction, children }: { icon?: 'warning' | 'check'; action?: string; onAction?: () => void; children: ComponentChildren }) {
  return <div class="TrainerNotice">
    <Icon icon={icon} />
    <p>{children}</p>
    {action && onAction ? <button type="button" class="TrainerNotice__action" onClick={onAction}>{action}</button> : null}
  </div>;
}
