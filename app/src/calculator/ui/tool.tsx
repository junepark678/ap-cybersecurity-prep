import type { ComponentChildren, Ref } from 'preact';
import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Icon, IconButton, Segmented } from '../../components';
import { calculatorText } from '../../text/calculator';
import {
  arrowStep, DOCKED, growRect, moveRect, PanelPlacementHolder, resizeRect,
  type PanelBounds, type PanelEdges, type PanelPlacement, type PanelRect
} from './placement';
import { policyModes, type CalculatorMode, type CalculatorPolicy, type CalculatorState } from './state';
import { CalculatorStore } from './store';
import { CalculatorWorkspace } from './Workspace';

/**
 * Where a host keeps each attempt's calculator state between windows: the attempt's `tools.calculator` value in the
 * ADR 0004 shape. Reading returns whatever was stored (or undefined); the store validates it.
 */
export interface CalculatorPersistence {
  read(attempt: string): unknown;
  write(attempt: string, state: CalculatorState): void;
}

/**
 * One store per attempt, created on first use from what the host persisted. A store never serves another attempt, so
 * nothing typed in one attempt can appear in another. A change of the allowed modes for the same attempt starts a new
 * store from the current state (the expressions are kept; a mode no longer allowed falls back).
 *
 * The key is the host's: a plan sitting keys each part of an attempt on its own (`<attempt>/<part>`), so each part's
 * store is read from the attempt as the part opened it, after the profile's reset rule (`onEnter`) has been applied.
 */
export class CalculatorStores {
  private readonly stores = new Map<string, CalculatorStore>();

  constructor(private readonly persistence?: CalculatorPersistence) {}

  get(attempt: string, modes: readonly CalculatorMode[]): CalculatorStore {
    const existing = this.stores.get(attempt);
    if (existing && existing.modes.join() === modes.join()) return existing;
    const store = new CalculatorStore({
      stored: existing ? existing.state : this.persistence?.read(attempt),
      modes,
      onChange: state => this.persistence?.write(attempt, state)
    });
    this.stores.set(attempt, store);
    return store;
  }
}

export interface CalculatorTool {
  /** The active module's policy allows a calculator here, and nothing blocks it: the frame draws the Calculator tool. */
  readonly available: boolean;
  readonly open: boolean;
  readonly toggle: () => void;
  readonly close: () => void;
  readonly buttonRef: Ref<HTMLButtonElement>;
  /** The panel to mount in the frame while open; null otherwise. */
  readonly panel: ComponentChildren;
  /**
   * The panel is open and docked at the right of the content band, which narrows by its width (`ExamFrame`). Never
   * while `crowded`: the panel then floats over the band instead.
   */
  readonly docked: boolean;
  /**
   * The modes the policy allows (none when it is off), the one the calculator is in, and a way to change it: the seam
   * the mode switch drives (#377). A `switchable` policy allows both and opens in scientific mode; `setMode` ignores a
   * mode the policy does not allow, and the change is kept with the attempt like any other. The panel's title bar
   * draws the switch, on this same `setMode`.
   */
  readonly modes: readonly CalculatorMode[];
  readonly mode: CalculatorMode | null;
  readonly setMode: (mode: CalculatorMode) => void;
}

export interface CalculatorToolOptions {
  /** The active module's calculator policy (ADR 0003 section 5). `off` hides the tool. */
  readonly policy: CalculatorPolicy;
  /** The key of the store to use (an attempt, or a part of one); null when no attempt is open. */
  readonly attempt: string | null;
  /** Access is lost for now (time up, a read-only window, an open modal): the panel closes and its work stops. */
  readonly blocked?: boolean;
  readonly stores: CalculatorStores;
  /** Replaces the workspace's own graph in graphing mode (a gallery lab's stand-in); by default the store's graph is drawn. */
  readonly graphPanel?: ComponentChildren;
  /**
   * Keeps the panel's place between openings for as long as the host keeps it (a sitting window keeps one for every
   * part). By default it lasts as long as the hook is mounted.
   */
  readonly placement?: PanelPlacementHolder;
  /**
   * Another panel takes the room the dock needs (#377: the reference sheet, in a window too narrow for both to dock
   * beside the question). A docked panel then floats at the band's right, over the question, without changing where
   * it is kept: it docks again once there is room. Dock is not offered meanwhile.
   */
  readonly crowded?: boolean;
}

/** Re-renders on every change of `store` for which `pick` gives a new value. */
function useStoreValue<T>(store: CalculatorStore | null, pick: (store: CalculatorStore) => T): T | null {
  const [, setVersion] = useState(0);
  const value = store ? pick(store) : null;
  const shown = useRef(value);
  shown.current = value;
  useLayoutEffect(() => store?.subscribe(() => {
    if (!Object.is(pick(store), shown.current)) setVersion(version => version + 1);
  }), [store]);
  return value;
}

/**
 * The calculator tool of the exam frame: whether it is offered, whether its panel is open, where the panel sits, and
 * the panel itself. When the policy turns off or access is blocked, the panel unmounts at once, which cancels any
 * evaluation still running (ADR 0004 section 5), and it stays closed until the student opens it again. Closing returns
 * focus to the Calculator button. The panel's place survives closing and opening it.
 */
export function useCalculatorTool({ policy, attempt, blocked = false, stores, graphPanel, placement: holder, crowded = false }: CalculatorToolOptions): CalculatorTool {
  const modes = useMemo(() => policyModes(policy), [policy]);
  const available = modes.length > 0 && attempt !== null && !blocked;
  const [open, setOpen] = useState(false);
  const [ownHolder] = useState(() => new PanelPlacementHolder());
  const kept = holder ?? ownHolder;
  const [placement, setPlacementState] = useState<PanelPlacement>(kept.placement);
  const buttonRef = useRef<HTMLButtonElement>(null);
  useLayoutEffect(() => { if (!available) setOpen(false); }, [available]);
  const store = available ? stores.get(attempt!, modes) : null;
  const mode = useStoreValue(store, current => current.state.mode);
  const close = () => {
    setOpen(false);
    buttonRef.current?.focus();
  };
  const setMode = (next: CalculatorMode) => { store?.setMode(next); };
  const place = (next: PanelPlacement) => {
    kept.placement = next;
    setPlacementState(next);
  };
  const shown = available && open && store !== null;
  return {
    available, open: shown, close, buttonRef, docked: shown && placement.docked && !crowded,
    modes: available ? modes : [], mode, setMode,
    toggle: () => { if (available) setOpen(value => !value); },
    panel: shown ? <CalculatorPanel key={attempt} store={store} onClose={close} graphPanel={graphPanel}
      placement={placement} onPlacement={place} onMode={setMode} crowded={crowded} /> : null
  };
}

/** The panel as drawn at the start of a move or resize (`measure`). */
interface Measured {
  rect: PanelRect;
  bounds: PanelBounds;
  inset: number;
  /** The height the area gives up for a while (`heldRoom`). */
  held: number;
}

/**
 * The height the band gives up for a while (#481): the room the tool layer leaves for the open annotation sheet below
 * it (AnnotationSheet.css) and for the timer's five-minute notice the header reserves above it (`--timer-notice-space`,
 * ExamFrame.css). Both go once the sheet or the notice closes.
 */
function heldRoom(area: HTMLElement): number {
  const style = getComputedStyle(area);
  return Math.max(0, Number.parseFloat(style.bottom) || 0) + Math.max(0, Number.parseFloat(style.getPropertyValue('--timer-notice-space')) || 0);
}

/**
 * The panel's box and the size of the area it may use, measured from the page as drawn: the start of every move and
 * resize. Both are in the area's own px; `inset` is how far the area starts right of the band's left edge (the open
 * reference sheet's width, #377, else 0), which `toBand` adds back, so a kept box is always in the band's px.
 */
function measure(panel: HTMLElement | null): Measured | null {
  const area = panel?.parentElement;
  if (!panel || !area) return null;
  const box = panel.getBoundingClientRect();
  const frame = area.getBoundingClientRect();
  return {
    rect: { x: box.left - frame.left - area.clientLeft, y: box.top - frame.top - area.clientTop, width: box.width, height: box.height },
    bounds: { width: area.clientWidth, height: area.clientHeight },
    inset: area.offsetLeft,
    held: heldRoom(area)
  };
}

/**
 * The size the panel keeps through a move or resize (#481), which the band may draw smaller for a while: a floating
 * box's is the one the student chose, and a docked panel's (crowded or not) the dock's, the band's whole height, with
 * the room the band gives up for a while (`heldRoom`) given back.
 */
const intendedSize = (placement: PanelPlacement, start: Measured): Pick<PanelRect, 'width' | 'height'> => placement.docked
  ? { width: start.rect.width, height: start.rect.height + start.held }
  : { width: placement.rect.width, height: placement.rect.height };

/**
 * The box a move or resize from `start` keeps, in the band's px: where the panel is drawn now (`next`, in the area's
 * px), and the size it is drawn at only along an axis the gesture changed. Along any other the panel keeps `size`, so
 * a band shortened for a while (the annotation sheet, the five-minute notice) or a smaller window never becomes the
 * size it keeps, and the panel is drawn at that size again once there is room (#481).
 */
function keptBox(next: PanelRect, start: Measured, size: Pick<PanelRect, 'width' | 'height'>): PanelRect {
  const changed = (now: number, before: number) => Math.abs(now - before) >= 0.5;
  return toBand({
    ...next,
    width: changed(next.width, start.rect.width) ? next.width : size.width,
    height: changed(next.height, start.rect.height) ? next.height : size.height,
  }, start.inset);
}

/** A box in the area's px (`measure`) as the band's px, which a floating placement keeps. */
const toBand = (rect: PanelRect, inset: number): PanelRect => ({ ...rect, x: rect.x + inset });

/**
 * Where a docked panel floats while `crowded`: the dock's own box at the band's right, drawn by the floating rules
 * (Workspace.css), which keep it inside the area it may use.
 */
const CROWDED_BOX = {
  '--calc-panel-x': '100%', '--calc-panel-y': '0px', '--calc-panel-width': 'var(--tool-panel-width)', '--calc-panel-height': '100%'
};

/** Scrolls whatever holds `panel` just enough to show the control focused in it, if one is. */
function revealFocus(panel: HTMLElement | null) {
  const focused = panel?.ownerDocument.activeElement;
  if (!panel || !(focused instanceof HTMLElement) || !panel.contains(focused)) return;
  // jsdom draws nothing and has no scrolling.
  if (typeof focused.scrollIntoView === 'function') focused.scrollIntoView({ block: 'nearest', inline: 'nearest' });
}

/** The title bar's own controls: its buttons and the mode switch (#377), which a press works and never drags. */
const BAR_CONTROLS = 'button, .CalcPanel__modes';

/**
 * A press on the title bar or an edge, outside a control, leaves focus where it was (in an expression, say) instead of
 * dropping it on the page: dragging the panel is not a reason to lose the student's place.
 */
const keepFocus = (event: MouseEvent) => {
  if (!(event.target as Element).closest(BAR_CONTROLS)) event.preventDefault();
};

/** The bar's mode switch (#377): its radios' shared name, unique on the page, and its size, the workspace toolbar's. */
const MODE_SWITCH = 'calculator-panel-mode';
const COMPACT = 'compact';

/** Pointer travel under which a press on the bar or a handle is a click, not a drag. */
const DRAG_THRESHOLD = 3;

type Gesture = 'move' | PanelEdges;
const EDGES: readonly (readonly [string, PanelEdges])[] = [
  ['left', { x: -1, y: 0 }], ['right', { x: 1, y: 0 }], ['bottom', { x: 0, y: 1 }], ['bottomLeft', { x: -1, y: 1 }]
];

export interface CalculatorPanelProps {
  store: CalculatorStore;
  onClose: () => void;
  graphPanel?: ComponentChildren;
  /** Docked (the default) or floating at a box; the panel asks for a new one with `onPlacement`. */
  placement?: PanelPlacement;
  onPlacement?: (next: PanelPlacement) => void;
  /** Changes the mode, from the title bar's switch (#377); by default the store's own `setMode`. */
  onMode?: (mode: CalculatorMode) => void;
  /** No room to dock (#377, `CalculatorToolOptions.crowded`): a docked panel floats at the band's right, without Dock. */
  crowded?: boolean;
}

/**
 * The frame's calculator panel (#347, #350): a non-modal dialog with a title bar, the workspace, and a resize grip.
 * Opening puts focus in its first expression; Escape anywhere in the panel closes it. Under a `switchable` policy the
 * title bar holds the mode switch (#377), the only one: the workspace below draws none of its own.
 *
 * It opens docked at the right of the content band. Dragging its title bar moves it, and dragging its edges or the grip
 * resizes it; either way it floats over the band from then on, and Dock puts it back. From the keyboard, the arrow keys
 * on Move panel move it and on Resize panel resize it (Shift for larger steps). It always stays inside the band, and
 * after a move from the keyboard, Dock, or a change of the band's size, the focused control is scrolled into view.
 */
export function CalculatorPanel({ store, onClose, graphPanel, placement = DOCKED, onPlacement, onMode, crowded = false }: CalculatorPanelProps) {
  const titleId = 'calculator-panel-title';
  const moveHintId = 'calculator-panel-move-hint';
  const resizeHintId = 'calculator-panel-resize-hint';
  const panel = useRef<HTMLDivElement>(null);
  const mode = useStoreValue(store, current => current.state.mode);
  const switchable = store.modes.length > 1;
  const floating = !placement.docked || crowded;
  const movable = !!onPlacement;
  const moveHandle = useRef<HTMLButtonElement>(null);
  // #377: Dock goes while the band has no room to dock, so a window narrowed with focus on Dock would drop focus to
  // the page. Its ref is let go while it is still in the document, so whether it had focus is known before it goes,
  // and focus moves to Move calculator, the bar's handle, once the panel is drawn without it. The ref stays one
  // function, so it is let go only when Dock goes.
  const dockHadFocus = useRef(false);
  const dockButton = useRef<HTMLButtonElement | null>(null);
  const trackDock = useRef((button: HTMLButtonElement | null) => {
    if (!button && dockButton.current && dockButton.current === document.activeElement) dockHadFocus.current = true;
    dockButton.current = button;
  }).current;
  useLayoutEffect(() => {
    if (!dockHadFocus.current) return;
    dockHadFocus.current = false;
    const active = document.activeElement;
    if (active && active !== document.body) return;
    moveHandle.current?.focus({ preventScroll: true });
    revealFocus(panel.current);
  });

  // Below the frame's 960 x 540 floor (a 320 px window, 200% zoom) the frame scrolls, and a move from the keyboard,
  // Dock, or a band that changes size under the panel can carry the focused control out of the window. So once the
  // panel is drawn at its new place, the frame scrolls just enough to show that control again. A drag with the pointer
  // is left alone: scrolling while it lasts would pull the panel out from under the pointer.
  const reveal = useRef(false);
  useLayoutEffect(() => {
    if (!reveal.current) return;
    reveal.current = false;
    revealFocus(panel.current);
  }, [placement]);
  useLayoutEffect(() => {
    const area = panel.current?.parentElement;
    if (!area || typeof ResizeObserver !== 'function') return;
    const observer = new ResizeObserver(() => revealFocus(panel.current));
    observer.observe(area);
    return () => observer.disconnect();
  }, []);

  /** Starts a drag of the bar (`move`) or of `edges`; a press that never travels past the threshold stays a click. */
  const drag = (gesture: Gesture) => (event: PointerEvent) => {
    if (!onPlacement || event.button !== 0 || !event.isPrimary) return;
    const target = event.currentTarget as HTMLElement;
    // Presses on the bar's own controls (the mode switch, Dock, Close) are theirs; Move panel is the bar's handle.
    const control = (event.target as Element).closest(BAR_CONTROLS);
    if (gesture === 'move' && control && !control.matches('.CalcPanel__move')) return;
    const start = measure(panel.current);
    if (!start) return;
    const size = intendedSize(placement, start);
    const origin = { x: event.clientX, y: event.clientY };
    let dragging = false;
    try { target.setPointerCapture(event.pointerId); } catch { /* the pointer is already gone */ }
    const onMove = (next: PointerEvent) => {
      const dx = next.clientX - origin.x;
      const dy = next.clientY - origin.y;
      if (!dragging && Math.abs(dx) < DRAG_THRESHOLD && Math.abs(dy) < DRAG_THRESHOLD) return;
      dragging = true;
      next.preventDefault();
      const rect = gesture === 'move' ? moveRect(start.rect, dx, dy, start.bounds) : resizeRect(start.rect, dx, dy, gesture, start.bounds);
      onPlacement({ docked: false, rect: keptBox(rect, start, size) });
    };
    const end = () => {
      target.removeEventListener('pointermove', onMove);
      target.removeEventListener('pointerup', end);
      target.removeEventListener('pointercancel', end);
      target.removeEventListener('lostpointercapture', end);
    };
    target.addEventListener('pointermove', onMove);
    target.addEventListener('pointerup', end);
    target.addEventListener('pointercancel', end);
    target.addEventListener('lostpointercapture', end);
  };

  /** The arrow keys on Move panel (`move`) and Resize panel (`resize`). */
  const keys = (gesture: 'move' | 'resize') => (event: KeyboardEvent) => {
    const step = arrowStep(event);
    if (!step || !onPlacement) return;
    event.preventDefault();
    const start = measure(panel.current);
    if (!start) return;
    reveal.current = true;
    const rect = gesture === 'move' ? moveRect(start.rect, step.dx, step.dy, start.bounds) : growRect(start.rect, step.dx, step.dy, start.bounds);
    onPlacement({ docked: false, rect: keptBox(rect, start, intendedSize(placement, start)) });
  };

  const style = placement.docked ? (crowded ? CROWDED_BOX : undefined) : {
    '--calc-panel-x': `${placement.rect.x}px`, '--calc-panel-y': `${placement.rect.y}px`,
    '--calc-panel-width': `${placement.rect.width}px`, '--calc-panel-height': `${placement.rect.height}px`
  };
  // The browser tests read where the panel is: a fixed attribute value, not words shown.
  const where = floating ? 'floating' : 'docked';
  return <div class={`CalcPanel CalcPanel--${where}`} ref={panel} role="dialog" aria-modal="false"
    aria-labelledby={titleId} data-mode={mode ?? undefined} data-placement={where} style={style}
    onKeyDown={event => {
      if (event.key !== 'Escape' || event.defaultPrevented) return;
      event.preventDefault();
      event.stopPropagation();
      onClose();
    }}>
    {/* #481: in a band too short for the bar, the workspace and the grip together, this scrolls, so each stays in reach. */}
    <div class="CalcPanel__scroll">
      <div class="CalcPanel__bar" onPointerDown={movable ? drag('move') : undefined} onMouseDown={keepFocus}>
        {movable ? <button type="button" class="CalcPanel__move" ref={moveHandle} aria-label={calculatorText.movePanel} aria-describedby={moveHintId}
          onKeyDown={keys('move')}>
          <Icon icon="move" class="CalcPanel__handleIcon" />
        </button> : null}
        <h2 class="CalcPanel__title" id={titleId}>{calculatorText.calculator}</h2>
        {/* #377: under a switchable policy the bar holds the one mode switch, on the tool's seam; otherwise it names the
            only mode the policy allows. Either way the mode stays in view however the workspace below is scrolled. */}
        {switchable && mode ? <div class="CalcPanel__modes">
          <Segmented name={MODE_SWITCH} legend={calculatorText.mode} hideLegend size={COMPACT} value={mode}
            options={[{ value: 'scientific', label: calculatorText.modeScientific }, { value: 'graphing', label: calculatorText.modeGraphing }]}
            onChange={next => (onMode ?? (value => store.setMode(value)))(next)} />
        </div> : mode ? <span class="CalcPanel__mode">{mode === 'graphing' ? calculatorText.modeGraphing : calculatorText.modeScientific}</span> : null}
        <span class="CalcPanel__actions">
          {/* Dock goes once the panel is docked, so focus stays in the panel, on the handle that floats it again. While
              the band has no room to dock (#377) it is not offered: the panel docks again by itself once there is. */}
          {movable && floating && !crowded ? <IconButton icon="dock" label={calculatorText.dockPanel} buttonRef={trackDock} onClick={() => {
            reveal.current = true;
            onPlacement(DOCKED);
            // Shown where it lands, once the panel is docked, not where it was.
            moveHandle.current?.focus({ preventScroll: true });
          }} /> : null}
          <IconButton icon="close" label={calculatorText.closeCalculator} onClick={onClose} />
        </span>
      </div>
      <div class="CalcPanel__body">
        <CalculatorWorkspace store={store} id="calculator-panel" graphPanel={graphPanel} autoFocus modeSwitch={!switchable} />
      </div>
      {movable ? <div class="CalcPanel__foot">
        <p class="CalcPanel__hint" id={moveHintId}>{calculatorText.moveHint}</p>
        <p class="CalcPanel__hint" id={resizeHintId}>{calculatorText.resizeHint}</p>
        <button type="button" class="CalcPanel__resize" aria-label={calculatorText.resizePanel} aria-describedby={resizeHintId}
          onKeyDown={keys('resize')} onPointerDown={drag({ x: 1, y: 1 })}>
          <Icon icon="resize" class="CalcPanel__handleIcon" />
        </button>
      </div> : null}
    </div>
    {movable && floating ? EDGES.map(([name, edges]) =>
      <span key={name} class={`CalcPanel__edge CalcPanel__edge--${name}`} aria-hidden="true" onPointerDown={drag(edges)} onMouseDown={keepFocus} />) : null}
  </div>;
}
