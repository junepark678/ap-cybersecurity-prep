import { useCallback, useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import type { QuestionPackage } from '../../engine';
import { IconButton, Pill, Popover } from '../../components';
import { focusables, isKey } from '../../components/focus';
import { useDispatch, useEngineState } from '../../shell/hooks';
import { text } from '../../text/catalogue';
import { Legend, NAVIGATOR_LEGEND, PARTS_LEGEND } from './Legend';
import { navigatorModel, sameNavigator, type GridCell, type NavigatorModel } from './model';
import { GridGroups, QuestionGrid } from './QuestionGrid';
import './navigator.css';

/**
 * Whether the navigator is open: view state of the sitting window, never part of the attempt. `available` is false
 * where there is no question pill (the review page, DEC-46); leaving a question screen closes the navigator, so it
 * never reopens by itself on return.
 */
export function useNavigatorState(available: boolean) {
  const [open, setOpen] = useState(false);
  useEffect(() => { if (!available) setOpen(false); }, [available]);
  return {
    open: open && available,
    toggle: useCallback(() => setOpen(value => !value), []),
    close: useCallback(() => setOpen(false), []),
  };
}

/** Swallows the click that ends a press already used to dismiss the popup, so it reaches nothing underneath (DEC-43). */
function consumeNextClick() {
  const swallow = (event: MouseEvent) => {
    done();
    if (event.detail === 0) return; // keyboard or assistive activation
    event.preventDefault();
    event.stopPropagation();
  };
  // A press that never becomes a click (a drag off the page) must not swallow the next real click.
  const done = () => { window.removeEventListener('click', swallow, true); window.removeEventListener('pointerdown', done, true); };
  window.addEventListener('click', swallow, true);
  window.addEventListener('pointerdown', done, true);
}

/** The question pill that opened the popover: the frame draws it beside the popover in the same anchor. */
const openerOf = (element: Element | null) =>
  element?.closest('.PopoverAnchor')?.querySelector<HTMLElement>(':scope > button[aria-haspopup="dialog"]') ?? null;

/**
 * The question navigator (UI-NAV-01 to UI-NAV-13, DEC-42, DEC-43): a labelled popover above the question pill with
 * a title and Close, a legend, the grid of every Section I question and Go to Review Page. In Section II it is the
 * parts menu (DEC-59, DEC-61): the five letters with the current part and the no-answer state, and no marks. A cell jumps to its
 * question and Go to Review Page opens the review page, both through the engine, and both close the popover. Close,
 * Escape and a press anywhere outside (including the pill) dismiss it and return focus to the pill; that press is
 * consumed and acts on nothing else (DEC-43).
 */
export function Navigator({ questions, onClose, onJump }: {
  questions: QuestionPackage; onClose: () => void;
  /**
   * After a cell's jump has gone to the engine. Section II's parts menu (DEC-59) uses it to put focus in the chosen
   * part's editor in place of the pill.
   */
  onJump?: (cell: GridCell) => void;
}) {
  const model = useEngineState(state => navigatorModel(state, questions), sameNavigator);
  const dispatch = useDispatch();
  if (!model) return null;
  return <NavigatorPopover model={model} onClose={onClose}
    onChoose={cell => {
      dispatch({ type: 'goToQuestion', index: cell.index });
      onJump?.(cell);
    }}
    onReview={() => dispatch({ type: 'openReview' })} />;
}

/**
 * The navigator popover drawn from a grid model (#341): the legacy sitting passes the engine's grid, a plan part the
 * grid of what its policy makes visible. A cell or Go to Review Page closes it first, then calls back. With no
 * `onReview` the part has no review page (review "none"), so Go to Review Page is not offered.
 */
export function NavigatorPopover({ model, onClose, onChoose, onReview }: {
  model: NavigatorModel; onClose: () => void; onChoose: (cell: GridCell) => void; onReview?: () => void;
}) {
  const root = useRef<HTMLDivElement>(null);
  const latest = useRef(onClose);
  latest.current = onClose;

  /** Close, and on a dismissal or a jump return focus to the pill, which stays on a question screen. */
  const leave = useCallback((focusPill: boolean) => {
    const pill = openerOf(root.current);
    latest.current();
    if (focusPill) pill?.focus({ preventScroll: true });
  }, []);

  // Install dismissal in the same commit that focuses the grid. A quick outside press can otherwise
  // arrive after the popover is visible but before the first passive effect (DEC-43).
  useLayoutEffect(() => {
    const press = (event: PointerEvent) => {
      const popup = root.current?.closest('.Popover');
      if (!popup || popup.contains(event.target as Node)) return;
      event.preventDefault();
      event.stopPropagation();
      if (event.button === 0) consumeNextClick();
      leave(true);
    };
    const escape = (event: KeyboardEvent) => {
      if (event.defaultPrevented || !isKey(event, 'Escape') || document.querySelector('[aria-modal="true"]')) return;
      event.preventDefault();
      leave(true);
    };
    window.addEventListener('pointerdown', press, true);
    window.addEventListener('keydown', escape);
    return () => {
      window.removeEventListener('pointerdown', press, true);
      window.removeEventListener('keydown', escape);
    };
  }, [leave]);

  const choose = (cell: GridCell) => {
    leave(true);
    onChoose(cell);
  };
  // The parts menu can cover the last response. Keep Tab on its Close, grid and review controls until dismissed.
  const onKeyDown = (event: KeyboardEvent) => {
    if (!model.parts || !isKey(event, 'Tab') || !root.current) return;
    const items = focusables(root.current);
    const first = items[0], last = items[items.length - 1];
    if (event.target !== (event.shiftKey ? first : last)) return;
    event.preventDefault();
    (event.shiftKey ? last : first).focus();
  };
  return <Popover placement="above" class="Navigator__popover" label={model.title} onDismiss={() => leave(true)}>
    <div ref={root} class="Navigator" onKeyDown={onKeyDown}>
      <div class="Navigator__head">
        <h2 class="Navigator__title">{model.title}</h2>
        <span class="Navigator__close"><IconButton icon="close" size="close" label={text.close} onClick={() => leave(true)} /></span>
      </div>
      <div class="Navigator__legend"><Legend entries={model.parts ? PARTS_LEGEND : NAVIGATOR_LEGEND} parts={model.parts} /></div>
      {/* One scrolling box for the part's grid and its included parts' grids, so none is squeezed (#341, R12). */}
      <div class="Navigator__grids">
        <QuestionGrid cells={model.cells} label={model.title} showCurrent autoFocusCurrent onChoose={choose} />
        <GridGroups groups={model.groups} showCurrent autoFocusCurrent onChoose={choose} />
      </div>
      {onReview ? <div class="Navigator__foot">
        <Pill variant="outlined" size="review" onClick={() => {
          leave(false);
          onReview();
        }}>{text.goToReview}</Pill>
      </div> : null}
    </div>
  </Popover>;
}
