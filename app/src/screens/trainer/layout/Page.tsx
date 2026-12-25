import type { ComponentChildren } from 'preact';
import { Icon } from '../../../components';
import { classes } from '../../../components/state';

/** One screen of the Trainer. `styles/trainer-tokens.ts` says what goes into each slot. */
export function Page({ title, notice, action, class: extra, children }: {
  title: string;
  notice?: ComponentChildren;
  action?: ComponentChildren;
  class?: string;
  children?: ComponentChildren;
}) {
  return <main class={classes('TrainerPage', extra)}>
    <h1 class="TrainerPage__title" tabIndex={-1}>{title}</h1>
    {/* Kept in place while empty, so that a notice is a change a screen reader announces. */}
    <div class="TrainerPage__notice" role="status">{notice}</div>
    <div class="TrainerPage__body">{children}</div>
    {action ? <div class="TrainerPage__action">{action}</div> : null}
  </main>;
}

/** The Trainer's button at thumb size. `primary` is for a page's one main action. */
export function Button({ variant = 'quiet', onClick, children }: { variant?: 'primary' | 'quiet'; onClick: () => void; children: ComponentChildren }) {
  return <button type="button" class={`TrainerButton TrainerButton--${variant}`} onClick={onClick}>{children}</button>;
}

/** One sentence that needs attention, with at most one action. */
export function Notice({ action, onAction, children }: { action?: string; onAction?: () => void; children: ComponentChildren }) {
  return <div class="TrainerNotice">
    <Icon icon="warning" />
    <p>{children}</p>
    {action && onAction ? <button type="button" class="TrainerNotice__action" onClick={onAction}>{action}</button> : null}
  </div>;
}
