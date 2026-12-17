import type { ComponentChildren, Ref } from 'preact';
import type { Command } from '../../engine';
import { Pill, PopoverAnchor, revealIn, revealWithRing, Separator, TextButton, ToolButton } from '../../components';
import { text } from '../../text/catalogue';
import type { FrameModel } from './model';
import { Timer } from './Timer';
import './ExamFrame.css';

/** Whether `element` shows the keyboard focus ring (DEC-10); an engine without `:focus-visible` counts every focus. */
function ringShown(element: Element): boolean {
  try { return element.matches(':focus-visible'); } catch { return true; }
}

/**
 * Below the 960 × 540 floor the frame keeps that size and scrolls as a whole (DEC-02, ADR 0001 section 13). A control
 * that takes focus there is brought wholly into the window, as far as it fits (DEC-10); the engines' own focus
 * scrolling stops once any part of it shows. A control that takes keyboard focus is brought into view with the whole
 * of its outward ring, in its pane or the content band as well as in the frame, so no scroll edge cuts the ring off.
 * A pointer focus moves only the frame, and leaves a pane alone under the pointer. Above the floor the frame does not
 * scroll.
 */
function revealFocus(event: FocusEvent) {
  const frame = event.currentTarget as HTMLElement;
  if (!(event.target instanceof Element)) return;
  if (ringShown(event.target)) { revealWithRing(event.target, frame); return; }
  if (frame.scrollWidth <= frame.clientWidth && frame.scrollHeight <= frame.clientHeight) return;
  revealIn(frame, event.target.getBoundingClientRect());
}

/**
 * When the window changes size (the host zooms in, DEC-02, or the window shrinks below the floor), the control that
 * has keyboard focus is brought back into view with its ring, as if it had just taken focus. A ref callback, the same
 * function on every render, so the frame stays free of hooks and state; its cleanup ends the observer with the frame.
 */
function watchResize(frame: HTMLDivElement | null): (() => void) | undefined {
  if (!frame || typeof ResizeObserver === 'undefined') return undefined;
  const observer = new ResizeObserver(() => {
    const focused = document.activeElement;
    if (focused && focused !== frame && frame.contains(focused) && ringShown(focused)) revealWithRing(focused, frame);
  });
  observer.observe(frame);
  return () => observer.disconnect();
}

/** Hands an element to a ref given as a callback or an object. */
function assignRef<T>(ref: Ref<T> | undefined, value: T | null) {
  if (typeof ref === 'function') ref(value);
  else if (ref) ref.current = value;
}

/**
 * The header and footer controls whose behaviour later issues own. The frame draws each control in its place and
 * state; a missing handler leaves the control drawn and focusable but inert until its issue wires it.
 */
export interface FrameControls {
  /** B1.6: the directions panel (UI-HEAD-04). */
  directionsOpen: boolean;
  onDirections: () => void;
  /** B2.4: the annotate tool (UI-HEAD-09, DEC-47). */
  annotateMuted: boolean;
  onAnnotate: () => void;
  /** B2.5: the More menu (UI-HEAD-10). */
  moreOpen: boolean;
  onMore: () => void;
  /** B1.5: the question navigator (UI-FOOT-03). */
  navigatorOpen: boolean;
  questionButton: (button: HTMLButtonElement | null) => void;
  onNavigator: () => void;
}

export interface ExamFrameProps {
  onDismissWindowNotice?: () => void;
  model: FrameModel;
  /** Back, Next and the timer's Hide, Show and Close send their commands here; the shell passes them to the engine. */
  onCommand: (command: Command) => void;
  controls?: Partial<FrameControls>;
  /** The scrolling content band (B1.3 question column, B1.4 split panes, B1.5 review page). */
  children?: ComponentChildren;
  /**
   * The content scrolls inside its own panes (the split layout, DEC-40): the band then neither scrolls nor takes a
   * Tab stop, and its content fills it edge to edge.
   */
  panes?: boolean;
  /** The content band's element: the pane the single column scrolls and the line reader follows (#88). */
  contentRef?: Ref<HTMLElement>;
  /**
   * Laid exactly over the content band, above its content and below the header, the footer and their panels: the
   * line reader mask of the single column (DEC-53). It takes no pointer events.
   */
  contentOverlay?: ComponentChildren;
  /** Drops from the Directions toggle (B1.6, UI-DIR-01). */
  directionsPanel?: ComponentChildren;
  /** Opens above the question pill (B1.5, UI-NAV-01). */
  navigatorPopover?: ComponentChildren;
  /** Drops under the More button (B2.5, UI-MORE-03). */
  moreMenu?: ComponentChildren;
  /** Layers over the whole frame: the annotation sheet, dialogs and scrims (B2.x). The timer draws its own notice. */
  overlay?: ComponentChildren;
}

/**
 * The fixed frame every in-exam screen sits in (UI-FRAME-01): a header band 84 px tall above our dashed rule (DEC-01,
 * R2), a content band that alone scrolls (UI-FRAME-05), and a footer 75 px tall from the top of its rule (UI-FRAME-03),
 * edge to edge on white (UI-FRAME-02). It is drawn from the model alone and keeps no state of its own.
 *
 * Header (UI-HEAD-01): the section title over Directions at the left, the timer over Hide on the page axis (#82), and the
 * tools the decisions keep at the right: Annotate and More (DEC-15 omits Reference and Calculator; DEC-01 omits the
 * device readout). Footer (UI-FOOT-01): the student's name, the question pill on the page axis, and Back and Next.
 * Document order is visual order, so Tab visits the controls left to right, header, content, footer.
 */
export function ExamFrame({ model, onCommand, onDismissWindowNotice, controls = {}, children, panes = false, contentRef, contentOverlay, directionsPanel, navigatorPopover, moreMenu, overlay }: ExamFrameProps) {
  const { directionsOpen = false, navigatorOpen = false, moreOpen = false, annotateMuted = false } = controls;
  // Inert removes the dimmed bands from focus and accessibility navigation.
  // Also intercept direct activation from clients holding a previous button reference.
  const dimmed = {
    'aria-hidden': directionsOpen || undefined,
    ref: (band: HTMLElement | null) => { band?.toggleAttribute('inert', directionsOpen); },
    onClickCapture: directionsOpen ? (event: MouseEvent) => {
      event.preventDefault();
      event.stopPropagation();
    } : undefined,
  };
  return <div class="ExamFrame" ref={watchResize} data-section={model.section} onFocusIn={revealFocus}>
    {onDismissWindowNotice && <div class="ExamFrame__notice">
      {text.smallWindow}
      <TextButton variant="underlined" onClick={onDismissWindowNotice}>{text.close}</TextButton>
    </div>}
    <div class="ExamFrame__body">
    <header class="ExamFrame__header" aria-label={text.examHeader}>
      <div class="ExamFrame__head">
        <div class="ExamFrame__zone ExamFrame__zone--left">
          <h1 class="ExamFrame__title">{model.title}</h1>
          <PopoverAnchor>
            <TextButton iconAfter={directionsOpen ? 'chevron-up' : 'chevron-down'} aria-haspopup="dialog" aria-expanded={directionsOpen} onClick={controls.onDirections}>{text.directions}</TextButton>
            {directionsPanel}
          </PopoverAnchor>
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--centre">
          {model.timer ? <Timer timer={model.timer} onCommand={onCommand} /> : null}
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--right">
          <span class="ExamFrame__tool ExamFrame__tool--annotate">
            <ToolButton icon="pencil" muted={annotateMuted} onClick={controls.onAnnotate}>{text.annotate}</ToolButton>
          </span>
          <span class="ExamFrame__tool ExamFrame__tool--more">
            <PopoverAnchor>
              <ToolButton icon="more" open={moreOpen} aria-haspopup="menu" onClick={controls.onMore}>{text.more}</ToolButton>
              {moreMenu}
            </PopoverAnchor>
          </span>
        </div>
      </div>
      <Separator placement="band" />
    </header>

    <main {...dimmed} ref={(band: HTMLElement | null) => { dimmed.ref(band); assignRef(contentRef, band); }}
      class={panes ? 'ExamFrame__content ExamFrame__content--panes' : 'ExamFrame__content'} tabIndex={panes ? undefined : 0}
      aria-label={text.examContent}>{children}</main>
    {contentOverlay ? <div class="ExamFrame__contentOverlay">{contentOverlay}</div> : null}

    <footer {...dimmed} class="ExamFrame__footer" aria-label={text.examFooter}>
      <Separator placement="band" />
      <div class="ExamFrame__foot">
        <div class="ExamFrame__zone ExamFrame__zone--left">
          <span class="ExamFrame__name" title={model.studentName}>{model.studentName}</span>
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--centre">
          {model.position ? <PopoverAnchor>
            <Pill variant="dark" size="question" buttonRef={controls.questionButton} iconAfter={navigatorOpen ? 'chevron-down' : 'chevron-up'} aria-expanded={navigatorOpen} aria-haspopup="dialog" onClick={controls.onNavigator}>{model.position.label}</Pill>
            {navigatorPopover}
          </PopoverAnchor> : null}
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--right">
          {model.back ? <Pill variant="primary" size="nav" onClick={() => onCommand({ type: 'back' })}>{text.back}</Pill> : null}
          {/* On the review page Next asks the engine to end the section; it refuses until the student confirms, and the
              confirmation dialog (B3.3, DEC-25) answers that refusal. */}
          {model.next ? <Pill variant="primary" size="nav" onClick={() => onCommand(model.position ? { type: 'next' } : { type: 'endSection', confirmed: false })}>{text.next}</Pill> : null}
        </div>
      </div>
    </footer>
    {overlay}
  </div></div>;
}
