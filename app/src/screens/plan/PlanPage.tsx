import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { Pill, TextButton } from '../../components';
import { text } from '../../text/catalogue';
import './plan.css';

export interface PlanPageProps {
  /** The page's heading, which takes focus when the page opens or its heading changes, so the change is announced. */
  heading: string;
  /** The form's name, above the heading. */
  form: string;
  /** What `data-plan-screen` names: the phase or state the page stands for, for the browser tests. */
  screen: string;
  /** The page's sentences; an alert or status among them is announced as it appears. */
  children?: ComponentChildren;
  actions?: ComponentChildren;
  /** A busy page (a part loading, a route being chosen) says so to assistive technology. */
  busy?: boolean;
}

/**
 * A plan sitting's page outside the exam frame (#435): a part or route still loading, a part that could not load, an
 * attempt that was left or taken over in another window. A column on the white page holds the form's name, the
 * heading, what happened and the way on. It keeps no state.
 */
export function PlanPage({ heading, form, screen, children, actions, busy = false }: PlanPageProps) {
  const title = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { title.current?.focus({ preventScroll: true }); }, [heading]);
  return <main class="PlanPage" data-plan-screen={screen} aria-busy={busy || undefined}>
    <div class="PlanPage__column">
      <p class="PlanPage__form">{form}</p>
      <h1 class="PlanPage__title" ref={title} tabIndex={-1}>{heading}</h1>
      {children}
      {actions ? <div class="PlanPage__actions">{actions}</div> : null}
    </div>
  </main>;
}

/**
 * A plan sitting's alert over whatever screen is showing (#435): an edit the session refused, or a save that failed
 * with Retry. It sits at the bottom of the window, clear of the footer's controls, and is announced as it appears.
 */
export function PlanAlert({ message, onRetry, children }: { message: string; onRetry?: () => void; children?: ComponentChildren }) {
  return <div class="PlanAlert" role="alert">
    <p class="PlanAlert__text">{message}</p>
    {onRetry ? <TextButton variant="link" onClick={onRetry}>{text.planRetry}</TextButton> : null}
    {children}
  </div>;
}

/** A page action: the way on is primary, any other secondary. */
export function PlanAction({ primary = false, disabled, onClick, children }: { primary?: boolean; disabled?: boolean; onClick: () => void; children: ComponentChildren }) {
  return <Pill variant={primary ? 'primary' : 'secondary'} size="nav" disabled={disabled} onClick={onClick}>{children}</Pill>;
}
