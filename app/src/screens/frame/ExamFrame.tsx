import type { ComponentChildren, Ref } from 'preact';
import type { Command } from '../../engine';
import { Pill, PopoverAnchor, Separator, TextButton, ToolButton } from '../../components';
import { text } from '../../text/catalogue';
import { formatClock, type FrameModel } from './model';
import './ExamFrame.css';

/**
 * The header and footer controls whose behaviour later issues own. The frame draws each control in its place and
 * state; a missing handler leaves the control drawn and focusable but inert until its issue wires it.
 */
export interface FrameControls {
  /** B1.6: the directions panel (UI-HEAD-04). */
  directionsOpen: boolean;
  onDirections: () => void;
  /** B2.1: hide and show the digits (UI-HEAD-06). */
  onHideTimer: () => void;
  /** B2.4: the annotate tool (UI-HEAD-09, DEC-47). */
  annotateMuted: boolean;
  onAnnotate: () => void;
  /** B2.5: the More menu (UI-HEAD-10). */
  moreOpen: boolean;
  onMore: () => void;
  /** B1.5: the question navigator (UI-FOOT-03). */
  navigatorOpen: boolean;
  onNavigator: () => void;
}

export interface ExamFrameProps {
  onDismissWindowNotice?: () => void;
  model: FrameModel;
  /** Back and Next send their commands here; the shell passes them to the engine. */
  onCommand: (command: Command) => void;
  controls?: Partial<FrameControls>;
  /** The scrolling content band (B1.3 question column, B1.4 split panes, B1.5 review page). */
  children?: ComponentChildren;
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
  /** Layers over the whole frame: the timer notice, annotation sheet, dialogs and scrims (B2.x). */
  overlay?: ComponentChildren;
}

/**
 * The fixed frame every in-exam screen sits in (UI-FRAME-01): a header band 84 px tall above our dashed rule (DEC-01,
 * R2), a content band that alone scrolls (UI-FRAME-05), and a footer 75 px tall from the top of its rule (UI-FRAME-03),
 * edge to edge on white (UI-FRAME-02). It is drawn from the model alone and keeps no state of its own.
 *
 * Header (UI-HEAD-01): the section title over Directions at the left, the timer over Hide on the page axis, and the
 * tools the decisions keep at the right: Annotate and More (DEC-15 omits Reference and Calculator; DEC-01 omits the
 * device readout). Footer (UI-FOOT-01): the student's name, the question pill on the page axis, and Back and Next.
 * Document order is visual order, so Tab visits the controls left to right, header, content, footer.
 */
export function ExamFrame({ model, onCommand, onDismissWindowNotice, controls = {}, children, contentRef, contentOverlay, directionsPanel, navigatorPopover, moreMenu, overlay }: ExamFrameProps) {
  const { directionsOpen = false, navigatorOpen = false, moreOpen = false, annotateMuted = false } = controls;
  return <div class="ExamFrame" data-section={model.section}>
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
            <TextButton iconAfter={directionsOpen ? 'chevron-up' : 'chevron-down'} aria-expanded={directionsOpen} onClick={controls.onDirections}>{text.directions}</TextButton>
            {directionsPanel}
          </PopoverAnchor>
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--centre">
          <div class="ExamFrame__timer" role="timer" aria-label={text.timeRemaining}>
            {model.remainingSeconds === null ? null : <span class="ExamFrame__digits">{formatClock(model.remainingSeconds)}</span>}
          </div>
          {model.remainingSeconds === null ? null : <Pill variant="secondary" size="hide" onClick={controls.onHideTimer}>{text.hideTimer}</Pill>}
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

    <main class="ExamFrame__content" ref={contentRef} tabIndex={0} aria-label={text.examContent}>{children}</main>
    {contentOverlay ? <div class="ExamFrame__contentOverlay">{contentOverlay}</div> : null}

    <footer class="ExamFrame__footer" aria-label={text.examFooter}>
      <Separator placement="band" />
      <div class="ExamFrame__foot">
        <div class="ExamFrame__zone ExamFrame__zone--left">
          <span class="ExamFrame__name" title={model.studentName}>{model.studentName}</span>
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--centre">
          {model.position ? <PopoverAnchor>
            <Pill variant="dark" size="question" iconAfter={navigatorOpen ? 'chevron-down' : 'chevron-up'} aria-expanded={navigatorOpen} aria-haspopup="dialog" onClick={controls.onNavigator}>{model.position.label}</Pill>
            {navigatorPopover}
          </PopoverAnchor> : null}
        </div>
        <div class="ExamFrame__zone ExamFrame__zone--right">
          {model.back ? <Pill variant="primary" size="nav" onClick={() => onCommand({ type: 'back' })}>{text.back}</Pill> : null}
          {model.next ? <Pill variant="primary" size="nav" onClick={() => onCommand({ type: 'next' })}>{text.next}</Pill> : null}
        </div>
      </div>
    </footer>
    {overlay}
  </div></div>;
}
