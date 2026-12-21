import type { ComponentChildren, Ref } from 'preact';
import type { Command } from '../../engine';
import { Pill, PopoverAnchor, revealIn, revealWithRing, Separator, TextButton, ToolButton } from '../../components';
import { region } from '../../components/focus';
import { calculatorText } from '../../text/calculator';
import { text } from '../../text/catalogue';
import type { FrameTool, FrameView } from './model';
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
function revealFocus(frame: HTMLElement, target: Element) {
  if (ringShown(target)) { revealWithRing(target, frame); return; }
  if (frame.scrollWidth <= frame.clientWidth && frame.scrollHeight <= frame.clientHeight) return;
  revealIn(frame, target.getBoundingClientRect());
}

function onFocusIn(event: FocusEvent) {
  if (event.target instanceof Element) revealFocus(event.currentTarget as HTMLElement, event.target);
}

/**
 * Attach once when the notice opens (including on restore), before the line reader measures the panes.
 * Reserve the live region's height including both gaps. Only follow focus that was already in view, since
 * the student may have scrolled away from the response to read another part.
 */
function reserveNotice(body: HTMLDivElement | null) {
  const live = body?.querySelector<HTMLElement>('.Timer__live');
  if (!body || !live) return undefined;
  const focused = body.ownerDocument.activeElement;
  const pane = focused?.closest<HTMLElement>('.SplitPanes__scroll, .ExamFrame__content');
  const selection = body.ownerDocument.getSelection();
  const range = focused?.matches('[contenteditable="true"]') && selection?.rangeCount && focused.contains(selection.focusNode)
    ? selection.getRangeAt(0).cloneRange() : null;
  const view = pane?.getBoundingClientRect();
  const target = (range ?? focused)?.getBoundingClientRect();
  body.style.setProperty('--timer-notice-space', `${live.offsetHeight}px`);
  if (focused && pane && body.contains(pane) && view && target && target.top < view.bottom && target.bottom > view.top) {
    if (range && target.height) {
      // For a selection longer than the pane, keep its moving end visible without changing the actual selection.
      if (target.height > pane.clientHeight && selection?.focusNode) {
        range.setStart(selection.focusNode, selection.focusOffset);
        range.collapse(true);
      }
      revealIn(pane, range.getBoundingClientRect(), { x: false, y: true });
    } else if (ringShown(focused)) revealWithRing(focused, body);
  }
  return () => { body.style.removeProperty('--timer-notice-space'); };
}

/**
 * Host zoom can leave a clicked button focused without a ring. Apply the same scroll rules as on focusin
 * to the current control on each resize, without changing focus. The ref cleanup ends the observer with the frame.
 */
function watchResize(frame: HTMLDivElement | null): (() => void) | undefined {
  if (!frame || typeof ResizeObserver === 'undefined') return undefined;
  const observer = new ResizeObserver(() => {
    const focused = document.activeElement;
    if (!focused || focused === frame || !frame.contains(focused)) return;
    const { scrollLeft, scrollTop } = frame;
    revealFocus(frame, focused);
    // At fractional native zoom WebKitGTK can move less than the requested whole CSS pixels.
    // Check the resulting bounds once so a fraction of the ring isn't left behind a scrollbar.
    if (frame.scrollLeft !== scrollLeft || frame.scrollTop !== scrollTop) revealFocus(frame, focused);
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
  /** The More button itself, so the menu can return focus to it (DEC-16, DEC-17). */
  moreRef: Ref<HTMLButtonElement>;
  /** B1.5: the question navigator (UI-FOOT-03). */
  navigatorOpen: boolean;
  questionButton: (button: HTMLButtonElement | null) => void;
  onNavigator: () => void;
  /** B3.3: review Next opens the early-end confirmation (S5, DEC-25). */
  onEndSection: () => void;
  /** #341: the policy tool whose panel is open, and its toggle. */
  toolOpen: FrameTool['id'] | null;
  onTool: (tool: FrameTool['id']) => void;
}

/**
 * The Calculator tool (#347), drawn only where the active module's tool policy allows a calculator (ADR 0003 section
 * 5, ADR 0004). It sits left of Annotate (UI-HEAD-13); a module whose policy is off, and every
 * Cybersecurity sitting (DEC-15), has no Calculator control, panel, shortcut or focus stop.
 */
export interface FrameCalculator {
  open: boolean;
  onToggle: () => void;
  buttonRef?: Ref<HTMLButtonElement>;
}

export interface ExamFrameProps {
  onDismissWindowNotice?: () => void;
  model: FrameView;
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
  /** Drops under the open policy tool's button (#341). */
  toolPanel?: ComponentChildren;
  /** Layers over the whole frame: the annotation sheet, dialogs and scrims (B2.x). The timer draws its own notice. */
  overlay?: ComponentChildren;
  /**
   * The docked Calculator tool (#347), where the active module allows one; absent otherwise. Where it is given, the
   * policy tools (`model.tools`, #341) draw no Calculator of their own, so a frame never shows two (#350 joins them).
   */
  calculator?: FrameCalculator;
  /**
   * A tool panel docked at the right of the content band, between the header and the footer: the calculator panel
   * (#347) while it is open. The content band narrows by the panel's width, so nothing is covered.
   */
  dockPanel?: ComponentChildren;
  modalOpen?: boolean;
  /**
   * The annotation sheet is open (B2.4): it covers the whole footer (UI-ANN-17), so the footer leaves the Tab order
   * and the pointer path while it is. The content band ends at the top of the sheet.
   */
  sheetOpen?: boolean;
  /**
   * Drops under Annotate: a plan sitting's offer of whole blocks when nothing is selected (#452, ADR 0007), so the
   * keyboard alone can highlight. The legacy sitting has none.
   */
  annotateMenu?: ComponentChildren;
}

/**
 * The fixed frame every in-exam screen sits in (UI-FRAME-01): a header band 84 px tall above our dashed rule (DEC-01,
 * R2), a content band that alone scrolls (UI-FRAME-05), and a footer 75 px tall from the top of its rule (UI-FRAME-03),
 * edge to edge on white (UI-FRAME-02). It is drawn from the model alone and keeps no state of its own.
 *
 * Header (UI-HEAD-01): the section title over Directions at the left, the timer over Hide on the page axis (#82), and the
 * tools the decisions keep at the right: Annotate and More (DEC-15 omits Reference and Calculator; DEC-01 omits the
 * device readout). Footer (UI-FOOT-01): the student's name, the question pill on the page axis, and Back and Next.
 * Document order is visual order, so Tab visits the controls left to right, header, content, footer. The three bands
 * carry `data-region`, which F6 and Shift+F6 cycle through (UI-KEY-02, UI-FOCUS-03; the shell's `regions.ts`).
 */
export function ExamFrame({ model, onCommand, onDismissWindowNotice, controls = {}, children, panes = false, contentRef, contentOverlay, directionsPanel, navigatorPopover, moreMenu, toolPanel, overlay, modalOpen = false, sheetOpen = false, calculator, dockPanel, annotateMenu }: ExamFrameProps) {
  const { directionsOpen = false, navigatorOpen = false, moreOpen = false, annotateMuted = false, toolOpen = null } = controls;
  // Until #350 joins them, the docked calculator (#347) and the policy tools (#341) can both offer a Calculator: where
  // the docked one is given, the policy one is skipped.
  const policyTools = calculator || dockPanel ? model.tools.filter(tool => tool.id !== 'calculator') : model.tools;
  // Inert removes the dimmed or covered bands from focus and accessibility navigation.
  // Also intercept direct activation from clients holding a previous button reference.
  const blocked = (inactive: boolean) => ({
    'aria-hidden': inactive || undefined,
    ref: (band: HTMLElement | null) => { band?.toggleAttribute('inert', inactive); },
    onClickCapture: inactive ? (event: MouseEvent) => {
      event.preventDefault();
      event.stopPropagation();
    } : undefined,
  });
  const content = blocked(directionsOpen || modalOpen || (navigatorOpen && model.partsMenu));
  return <div class={sheetOpen ? 'ExamFrame ExamFrame--sheet' : 'ExamFrame'} ref={watchResize} data-section={model.section} onFocusIn={onFocusIn}>
    {onDismissWindowNotice && <div {...blocked(modalOpen)} class="ExamFrame__notice">
      {text.smallWindow}
      <TextButton variant="underlined" onClick={onDismissWindowNotice}>{text.close}</TextButton>
    </div>}
    <div class={dockPanel ? 'ExamFrame__body ExamFrame__body--tool' : 'ExamFrame__body'} ref={model.timer?.noticeOpen ? reserveNotice : undefined}>
    <header {...blocked(modalOpen)} class="ExamFrame__header" aria-label={text.examHeader} {...region('header')}>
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
          {calculator ? <span class="ExamFrame__tool ExamFrame__tool--docked">
            <ToolButton icon="calculator" open={calculator.open} aria-haspopup="dialog" buttonRef={calculator.buttonRef} onClick={calculator.onToggle}>{calculatorText.calculator}</ToolButton>
          </span> : null}
          {/* #341: the tools the active part's policy allows, before Annotate. A legacy section has none (DEC-15). */}
          {policyTools.map(tool => <span key={tool.id} class={`ExamFrame__tool ExamFrame__tool--${tool.id}`}>
            <PopoverAnchor>
              <ToolButton icon={tool.id} open={toolOpen === tool.id} aria-haspopup="dialog" onClick={() => controls.onTool?.(tool.id)}>
                {tool.id === 'calculator' ? text.toolCalculator : text.toolReference}
              </ToolButton>
              {toolOpen === tool.id ? toolPanel : null}
            </PopoverAnchor>
          </span>)}
          {/* A press on Annotate must not take the student's text selection or focus away before it is read (DEC-47). */}
          <span class="ExamFrame__tool ExamFrame__tool--annotate" onMouseDown={controls.onAnnotate ? (event: MouseEvent) => event.preventDefault() : undefined}>
            {/* One button whether or not the offer is open, so focus can return to it when the offer closes (#452). */}
            <PopoverAnchor>
              <ToolButton icon="pencil" muted={annotateMuted} expanded={sheetOpen || !!annotateMenu} aria-haspopup="dialog" onClick={controls.onAnnotate}>{text.annotate}</ToolButton>
              {annotateMenu}
            </PopoverAnchor>
          </span>
          <span class="ExamFrame__tool ExamFrame__tool--more">
            <PopoverAnchor>
              <ToolButton icon="more" open={moreOpen} aria-haspopup="menu" buttonRef={controls.moreRef} onClick={controls.onMore}>{text.more}</ToolButton>
              {moreMenu}
            </PopoverAnchor>
          </span>
        </div>
      </div>
      <Separator placement="band" />
    </header>

    <main {...content} ref={(band: HTMLElement | null) => { content.ref(band); assignRef(contentRef, band); }}
      class={panes ? 'ExamFrame__content ExamFrame__content--panes' : 'ExamFrame__content'} tabIndex={panes ? undefined : 0}
      aria-label={text.examContent} {...region('content')}>{children}</main>
    {contentOverlay ? <div class="ExamFrame__contentOverlay">{contentOverlay}</div> : null}
    {dockPanel ? <div {...blocked(directionsOpen || modalOpen)} class="ExamFrame__toolPanel" {...region('calculator')}>{dockPanel}</div> : null}

    <footer {...blocked(directionsOpen || modalOpen || sheetOpen)} class="ExamFrame__footer" aria-label={text.examFooter} {...region('footer')}>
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
          {/* On the review page Next never ends the section by itself: it opens the early-end confirmation (B3.3,
              DEC-25), and only that dialog's End Section sends the confirmed command. */}
          {model.next ? <Pill variant="primary" size="nav" aria-haspopup={model.review ? 'dialog' : undefined}
            onClick={event => {
              if (!model.review) return onCommand({ type: 'next' });
              // WebKit does not focus a pointer-activated button. Give the dialog a return target.
              (event.currentTarget as HTMLButtonElement | null)?.focus({ preventScroll: true });
              controls.onEndSection?.();
            }}>{text.next}</Pill> : null}
        </div>
      </div>
    </footer>
    {overlay}
  </div></div>;
}
