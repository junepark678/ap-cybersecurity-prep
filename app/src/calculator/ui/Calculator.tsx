import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Icon } from '../../components';
import type { MathFieldHandle } from '../field';
import type { Model } from '../fit/state';
import { CURVE_COUNT, curveLook, GraphSurface, type GraphHandle, type Viewport } from '../graph';
import { sameViewport, viewportProblem } from '../plot/viewport';
import { wt } from '../../text/calculator-workspace';
import type { Angle } from '../types';
import type { Typing } from './Cell';
import { useEvaluation } from './evaluation';
import { useFocusNet } from './focus';
import { useHeld } from './held';
import { typedSign } from './keys';
import { layoutOf, MEASURES, splitAt, type Layout, type Look } from './layout';
import { MainMenu } from './MainMenu';
import { Pad } from './Pad';
import type { PadPage } from './pad-keys';
import { anchorAt, anchorOf, Choices, Popup, type Anchor, type ChoiceItem } from './Popup';
import { rangeText, readRows, shownOf, valuesAt, type Reading } from './reading';
import { Row, type RowHandlers } from './Row';
import { colourOf } from './sheet';
import type { CalculatorStore } from './store';
import { Table, type TableHandlers } from './Table';
import './Calculator.css';
import { PART } from './parts';

export interface CalculatorProps {
  readonly store: CalculatorStore;
  /** The exam's look (tokens.css) or the phone's (Material, from `--md-*`). The exam's by default. */
  readonly look?: Look;
  /** Curve colours for a dark page. */
  readonly dark?: boolean;
  /**
   * Our keypad is the keyboard: it is always there and the system's never comes up. So on a phone by default; on a
   * desktop the keypad is closed until the key in the bar opens it.
   */
  readonly ownKeyboard?: boolean;
  /** Prefix of every DOM id inside; unique on the page. */
  readonly id?: string;
  /** Puts the caret in the first row as the calculator comes up. */
  readonly autoFocus?: boolean;
  /** False while the calculator is out of sight: the graph's work stops. */
  readonly active?: boolean;
  /** A tick under the finger, for the phone's haptics: a key going down, and a held key giving its relative. */
  readonly onTick?: (kind: 'key' | 'hold') => void;
  /** What the host lays in the lower right corner of the rows and the graph, over the keypad: a panel's grip. */
  readonly corner?: ComponentChildren;
}

/** Whether every curve needs a second sign beside its colour: more contrast is asked for, or the colours are forced. */
function useStyled(): boolean {
  const read = () => typeof matchMedia === 'function' && (matchMedia('(forced-colors: active)').matches || matchMedia('(prefers-contrast: more)').matches);
  const [styled, setStyled] = useState(read);
  useEffect(() => {
    if (typeof matchMedia !== 'function') return;
    const queries = [matchMedia('(forced-colors: active)'), matchMedia('(prefers-contrast: more)')];
    const change = () => setStyled(read());
    for (const query of queries) query.addEventListener('change', change);
    return () => { for (const query of queries) query.removeEventListener('change', change); };
  }, []);
  return styled;
}

/** Re-renders on every change of the store; ended while the workspace unmounts, as the evaluation is. */
function useStore(store: CalculatorStore): void {
  const [, setVersion] = useState(0);
  useLayoutEffect(() => store.subscribe(() => setVersion(version => version + 1)), [store]);
}

/** The size of the calculator's own box. */
function useBox(): [{ current: HTMLElement | null }, { width: number; height: number } | null] {
  const element = useRef<HTMLElement | null>(null);
  const [box, setBox] = useState<{ width: number; height: number } | null>(null);
  useLayoutEffect(() => {
    const root = element.current;
    if (!root) return;
    const measure = () => {
      const next = { width: root.clientWidth, height: root.clientHeight };
      setBox(previous => (previous && previous.width === next.width && previous.height === next.height ? previous : next));
    };
    measure();
    if (typeof ResizeObserver !== 'function') return;
    const observer = new ResizeObserver(measure);
    observer.observe(root);
    return () => observer.disconnect();
  }, []);
  return [element, box];
}

/** How much larger than written the text is drawn at most on a key, whatever the text's size. */
const KEY_TEXT_MOST = 1.3;

/**
 * How much larger than written the text is drawn: the phone's web view zooms it by the system's font size, and a page
 * may ask for more. Measured on a line written 100 px high.
 */
function useTextSize(): [{ current: HTMLElement | null }, number] {
  const probe = useRef<HTMLElement | null>(null);
  const [size, setSize] = useState(1);
  useLayoutEffect(() => {
    const line = probe.current;
    if (!line) return;
    const measure = () => { const height = line.getBoundingClientRect().height; if (height > 0) setSize(Math.round(height) / 100); };
    measure();
    if (typeof ResizeObserver !== 'function') return;
    const observer = new ResizeObserver(measure);
    observer.observe(line);
    return () => observer.disconnect();
  }, []);
  return [probe, size];
}

/** One polite region that stays mounted; the same words twice are said twice. */
function useAnnouncer(): [string, (message: string) => void] {
  const [message, setMessage] = useState('');
  return [message, next => setMessage(previous => (previous === next ? `${next} ` : next))];
}

/** The stored view as the graph takes it: four numbers it can use, or null for home. */
function viewOf(stored: unknown): Viewport | null {
  if (typeof stored !== 'object' || stored === null) return null;
  const { xMin, xMax, yMin, yMax } = stored as Record<string, unknown>;
  if (typeof xMin !== 'number' || typeof xMax !== 'number' || typeof yMin !== 'number' || typeof yMax !== 'number') return null;
  const view = { xMin, xMax, yMin, yMax };
  return viewportProblem(view) ? null : view;
}

/** A moved view is kept this long after it came to rest: the host saves every change, and a pan is sixty a second. */
const VIEW_SAVE_MS = 250;

interface GraphPaneProps {
  readonly store: CalculatorStore;
  readonly reading: Reading;
  readonly angle: Angle;
  readonly chosen: string | null;
  readonly onChoose: (id: string) => void;
  readonly dark: boolean;
  readonly active: boolean;
  /** Saves a view that is still waiting, at once. */
  readonly flush: { current: (() => void) | null };
  /** Brings the points of a table into the view, if none of them is in it. */
  readonly reach: { current: ((id: string) => void) | null };
  /** Shows what is drawn. */
  readonly fit: { current: (() => void) | null };
  /** The learner moved the view. */
  readonly onMoved: () => void;
}

/** The graph, with its view kept here while it moves, so that a pan redraws the graph and nothing else. */
function GraphPane({ store, reading, angle, chosen, onChoose, dark, active, flush, reach, fit, onMoved }: GraphPaneProps) {
  const stored = viewOf(store.state.viewport);
  const [view, setView] = useState<Viewport | null>(stored);
  const kept = useRef(JSON.stringify(stored));
  const waiting = useRef<{ timer: ReturnType<typeof setTimeout>; view: Viewport | null } | null>(null);
  const handle = useRef<GraphHandle>(null);
  // A view changed elsewhere (the menu's edges, Clear) is taken over.
  const key = JSON.stringify(stored);
  useLayoutEffect(() => {
    if (kept.current === key) return;
    kept.current = key;
    setView(stored);
  }, [key]);
  const save = () => {
    const due = waiting.current;
    if (!due) return;
    clearTimeout(due.timer);
    waiting.current = null;
    kept.current = JSON.stringify(due.view);
    store.setView(due.view === null ? null : { ...due.view });
  };
  flush.current = save;
  useLayoutEffect(() => save, []);
  // The view that the graph was sent to, which is no move of the learner's; 'now' while it is being sent.
  const sent = useRef<Viewport | 'now' | null>(null);
  reach.current = id => {
    const before = sent.current;
    sent.current = 'now';
    const to = handle.current?.reach(id) ?? null;
    // Where nothing is animated the graph is there already, and has said so. Where it stays, it may still be on its way.
    if (sent.current === 'now') sent.current = to ?? before;
  };
  fit.current = () => handle.current?.fit();
  useLayoutEffect(() => () => { reach.current = null; fit.current = null; }, []);
  const theme = dark ? 'dark' : 'light';
  return <GraphSurface ref={handle} rows={reading.graphRows} points={reading.graphPoints} angle={angle} view={view} chosen={chosen} onChoose={onChoose}
    theme={theme} active={active}
    onView={next => {
      const own = sent.current === 'now' || (sent.current !== null && next !== null && sameViewport(next, sent.current));
      sent.current = null;
      if (!own) onMoved();
      setView(next);
      if (waiting.current) clearTimeout(waiting.current.timer);
      waiting.current = { view: next, timer: setTimeout(save, VIEW_SAVE_MS) };
    }} />;
}

/** The height of the list that nothing lies on. */
const roomOf = (holder: HTMLElement): number => holder.clientHeight - (Number.parseFloat(getComputedStyle(holder).paddingBottom) || 0);

/** Brings `part` of the list into sight, clear of what lies in the list's lower corner. */
function reveal(holder: HTMLElement, part: HTMLElement): void {
  const box = part.getBoundingClientRect();
  const top = box.top - holder.getBoundingClientRect().top + holder.scrollTop;
  const room = roomOf(holder);
  if (top < holder.scrollTop || box.height > room) holder.scrollTop = Math.floor(top);
  else if (top + box.height > holder.scrollTop + room) holder.scrollTop = Math.ceil(top + box.height - room);
}

type Open =
  | { readonly kind: 'main'; readonly anchor: Anchor }
  | { readonly kind: 'add'; readonly anchor: Anchor }
  | { readonly kind: 'row'; readonly id: string; readonly anchor: Anchor }
  | { readonly kind: 'fit'; readonly id: string; readonly anchor: Anchor };

/** How far a pointer travels before a press on a dot is a drag, in px. */
const DRAG_FROM = 6;
/** How far a finger travels sideways before a row follows it, and how far it must be carried to be deleted. */
const SWIPE_FROM = 12;
const SWIPE_AWAY = 96;
/** How long a finger rests on a row before its menu opens. */
const LONG_PRESS_MS = 500;
/** How long Undo is offered after something was deleted. */
const UNDO_MS = 6000;
/** How long nothing is typed before an unfinished row gets its quiet mark. */
const QUIET_MS = 700;
/** How long the graph stays after the last curve went: a letter deleted and typed again does not make the page jump. */
const GRAPH_STAYS_MS = 1200;
/** Rows narrower than this have no room for the tools at their end. */
const TIGHT_UNDER = 240;
const MODELS: readonly Model[] = ['linear', 'quadratic', 'exponential'];

/**
 * The calculator (#717): one list of rows, a graph beside or above them as soon as something can be drawn, a bar with
 * the plus and the menu, and the keypad. There are no modes: a row with a number shows it, a row in x is drawn. Where
 * the store allows no graph (a scientific calculator) there is none.
 *
 * Keys: Enter makes the next row, Up and Down go between rows, Backspace in an empty row takes it away, Alt with Up or
 * Down moves the row, Ctrl+Z and Ctrl+Shift+Z (or Ctrl+Y) undo and redo whatever the field left alone.
 */
export function Calculator({ store, look = 'exam', dark = false, ownKeyboard = look === 'phone', id: idPrefix = 'calc', autoFocus = false, active = true, onTick, corner }: CalculatorProps) {
  useStore(store);
  const { state, sheet } = store;
  const graphAllowed = store.modes.includes('graphing');
  const reading = useMemo(() => readRows(state, sheet, state.angle, graphAllowed), [state.expressions, state.tables, state.angle, graphAllowed]);
  const evaluation = useEvaluation(reading.engine, state.angle);
  const outputs = useHeld(evaluation);
  const [root, box] = useBox();
  const [probe, textSize] = useTextSize();
  const list = useRef<HTMLOListElement>(null);
  const fields = useRef(new Map<string, MathFieldHandle>());
  const typing = useRef<Typing | null>(null);
  const flushView = useRef<(() => void) | null>(null);
  const [caret, setCaret] = useState<string | null>(null);
  const [focused, setFocused] = useState<string | null>(null);
  const [quiet, setQuiet] = useState(true);
  const [chosen, setChosen] = useState<string | null>(null);
  const [open, setOpen] = useState<Open | null>(null);
  const [page, setPage] = useState<PadPage>('numbers');
  const [undoUntil, setUndoUntil] = useState(0);
  /** The row or table under which "full" stands: one more was asked for there and did not fit. */
  const [full, setFull] = useState<string | null>(null);
  /** The table whose fit was just chosen: its foot comes into view. */
  const [fitted, setFitted] = useState<{ readonly id: string } | null>(null);
  const [dragSplit, setDragSplit] = useState<number | null>(null);
  const [message, announce] = useAnnouncer();
  const wanted = useRef<{ id: string; place: Parameters<MathFieldHandle['focus']>[0] } | null>(null);
  const draggedDot = useRef(false);
  /** The key now read is one that goes on while held. */
  const again = useRef(false);
  /** The press now held took a row away: it takes nothing more. */
  const rowGone = useRef(false);
  const opener = useRef<HTMLElement | null>(null);
  /** Tables begun here whose view the learner has not moved since: their points are brought into it. */
  const begun = useRef(new Set<string>());
  const reach = useRef<((id: string) => void) | null>(null);
  const fitView = useRef<(() => void) | null>(null);
  const styled = useStyled();
  const showTable = (id: string) => { if (begun.current.has(id)) reach.current?.(id); };

  const items = sheet.items;
  const numberOf = (id: string) => items.findIndex(item => item.id === id) + 1;
  const theme = dark ? 'dark' : 'light';
  const colour = (id: string) => curveLook(colourOf(sheet, id), theme).colour;
  /** The line style a row's dot shows: one that tells it from another row of its colour, or from every row. */
  const dashOf = (id: string) => styled || colourOf(sheet, id) >= CURVE_COUNT ? curveLook(colourOf(sheet, id), theme, styled).dash : undefined;
  const keypadOpen = ownKeyboard || sheet.keypad === true;

  // The graph is there as soon as something can be drawn, and goes a moment after nothing can.
  const [graphShown, setGraphShown] = useState(reading.drawable);
  useEffect(() => {
    if (reading.drawable) { setGraphShown(true); return; }
    const timer = setTimeout(() => setGraphShown(false), GRAPH_STAYS_MS);
    return () => clearTimeout(timer);
  }, [reading.drawable]);
  const graph = graphAllowed && (reading.drawable || graphShown);

  const layout: Layout | null = box ? layoutOf({ ...box, graph, keypad: keypadOpen, look, split: dragSplit ?? sheet.split }) : null;

  // The caret goes where it was asked for once the rows are drawn.
  useLayoutEffect(() => {
    const request = wanted.current;
    if (!request) return;
    wanted.current = null;
    const field = fields.current.get(request.id);
    if (field) { field.focus(request.place); return; }
    list.current?.querySelector<HTMLInputElement>(`[data-table="${CSS.escape(request.id)}"] [data-cell="0:0"]`)?.focus();
  });
  // The row with the caret stays in sight: as the caret goes to it, as the keypad or the graph takes room, and as the
  // row grows under what is typed. What lies in the corner of the rows stays clear of it.
  const rowsHeight = layout?.rows.height;
  const undoShown = undoUntil > 0;
  useLayoutEffect(() => {
    const holder = list.current;
    const line = caret ? holder?.querySelector<HTMLElement>(`[data-row="${CSS.escape(caret)}"], [data-table="${CSS.escape(caret)}"]`) : null;
    if (!holder || !line) return;
    const table = line.dataset.table !== undefined;
    const show = () => {
      if (!table) { reveal(holder, line); return; }
      // Of a table, the cell that is written in, and with it the fit under the table where both have room.
      const cell = line.contains(document.activeElement) ? document.activeElement as HTMLElement : null;
      if (!cell) return;
      const foot = line.querySelector<HTMLElement>('.WkTable__fit');
      if (foot && foot.getBoundingClientRect().bottom - cell.getBoundingClientRect().top <= roomOf(holder)) reveal(holder, foot);
      reveal(holder, cell);
    };
    show();
    if (typeof ResizeObserver !== 'function') return;
    const observer = new ResizeObserver(show);
    observer.observe(line);
    return () => observer.disconnect();
  }, [caret, rowsHeight, items.length, undoShown]);
  // So does the fit that was just chosen, under its table, and the word that says there is no room for a row.
  useLayoutEffect(() => {
    const holder = list.current;
    const foot = fitted ? holder?.querySelector<HTMLElement>(`[data-table="${CSS.escape(fitted.id)}"] .WkTable__fit`) : null;
    if (holder && foot) reveal(holder, foot);
  }, [fitted]);
  useLayoutEffect(() => {
    const holder = list.current;
    const word = full ? holder?.querySelector<HTMLElement>('.Wk__full') : null;
    if (holder && word) reveal(holder, word);
  }, [full]);
  // The curve of the row that is written in is the chosen one, from the moment it is a curve.
  const writtenCurve = focused !== null && reading.curves.has(focused) ? focused : null;
  useEffect(() => { if (writtenCurve) setChosen(writtenCurve); }, [writtenCurve]);
  const focusItem = (id: string, place: Parameters<MathFieldHandle['focus']>[0] = 'end') => { wanted.current = { id, place }; setCaret(id); };

  useLayoutEffect(() => {
    if (!autoFocus) return;
    const id = store.ensureTrailingRow();
    if (id) { focusItem(id); return; }
    const last = items[items.length - 1];
    if (last?.kind === 'table') list.current?.querySelector<HTMLInputElement>(`[data-table="${CSS.escape(last.id)}"] .WkTable__cell:last-of-type`)?.focus();
    else if (last?.kind === 'row') fields.current.get(last.id)?.focus('end');
    // The open-only trailing row is added without persistence or an undo step.
  }, []);
  // Whatever had the focus and went: the caret is in its row again, or in the first; with no row, the calculator has it.
  useFocusNet(root, () => {
    const id = items.some(item => item.id === caret) ? caret! : items[0]?.id;
    const field = id === undefined ? undefined : fields.current.get(id);
    if (field) { field.focus(); return; }
    const cell = id === undefined ? null : list.current?.querySelector<HTMLElement>(`[data-table="${CSS.escape(id)}"] .WkTable__cell`);
    (cell ?? root.current)?.focus({ preventScroll: true });
  });

  // A row that is typed in has no mark until the hand rests.
  const rested = useRef<ReturnType<typeof setTimeout> | null>(null);
  const typed = () => {
    setFull(null);
    // What Undo would now take back is what was typed: it is no longer offered for the row that went.
    setUndoUntil(0);
    setQuiet(false);
    if (rested.current) clearTimeout(rested.current);
    rested.current = setTimeout(() => setQuiet(true), QUIET_MS);
  };
  useEffect(() => () => { if (rested.current) clearTimeout(rested.current); }, []);

  // Undo is offered for a few seconds after something went.
  useEffect(() => {
    if (!undoUntil) return;
    const timer = setTimeout(() => setUndoUntil(0), Math.max(0, undoUntil - Date.now()));
    return () => clearTimeout(timer);
  }, [undoUntil]);
  const offerUndo = () => setUndoUntil(Date.now() + UNDO_MS);

  const close = (refocus = true) => {
    setOpen(null);
    if (refocus) opener.current?.focus({ preventScroll: true });
    opener.current = null;
  };
  /**
   * What had the caret gets it back when the popup is put away: a press with the pointer leaves the caret in its row,
   * and a key on the button that opens it finds the caret on that button.
   */
  const openAt = (next: Open, from: Element | null) => {
    const active = document.activeElement;
    opener.current = active instanceof HTMLElement && list.current?.contains(active) ? active : from instanceof HTMLElement ? from : null;
    setOpen(next);
  };
  /** A press with the pointer on a button of the bar takes the caret from no row. */
  const keepCaret = (event: MouseEvent) => event.preventDefault();

  function travel(direction: 'undo' | 'redo') {
    const restore = direction === 'undo' ? store.undo() : store.redo();
    if (!restore) return;
    setUndoUntil(0);
    setFull(null);
    announce(wt(direction === 'undo' ? 'undone' : 'redone'));
    const now = store.sheet.items;
    const target = restore.id && now.some(item => item.id === restore.id) ? restore.id : now.find(item => item.id === caret)?.id ?? now[0]?.id;
    if (target) focusItem(target, restore.id === target && restore.caret !== null ? restore.caret : 'end');
  }

  function remove(id: string) {
    const number = numberOf(id);
    const table = items.find(item => item.id === id)?.kind === 'table';
    const next = store.removeItem(id);
    if (!next) return;
    setFull(null);
    focusItem(next);
    offerUndo();
    announce(table ? wt('tableDeleted') : wt('deleted', { number }));
  }

  function enter(id: string) {
    store.checkpoint();
    const now = store.sheet.items;
    const at = now.findIndex(item => item.id === id);
    const row = store.state.expressions.find(candidate => candidate.id === id);
    const after = now[at + 1];
    const blank = after?.kind === 'row' && store.state.expressions.find(candidate => candidate.id === after.id)?.text === '';
    if (blank) { focusItem(after!.id); return; }
    // An empty row does not make another empty row under itself.
    if (row && row.text.trim() === '') { if (after) focusItem(after.id); return; }
    const added = store.insert(id);
    if (added) focusItem(added);
    else refused(id);
  }

  /** No room for one more: the word for it stands under `id`, and is said. */
  function refused(id: string) {
    setFull(id);
    announce(wt('rowLimit'));
  }

  function move(id: string, direction: 'up' | 'down', x?: number) {
    const at = items.findIndex(item => item.id === id);
    const other = items[at + (direction === 'up' ? -1 : 1)];
    if (!other) return;
    store.checkpoint();
    if (other.kind === 'row') {
      setCaret(other.id);
      fields.current.get(other.id)?.focus(x === undefined ? 'end' : { x });
      return;
    }
    const cells = list.current?.querySelectorAll<HTMLInputElement>(`[data-table="${CSS.escape(other.id)}"] .WkTable__cell`);
    const cell = cells?.[direction === 'up' ? cells.length - 2 : 0];
    cell?.focus();
    cell?.select();
  }

  /** Gives each of `names` a row with a value, after the row `id` and the sliders already under it. */
  function offer(id: string, names: readonly string[]) {
    const now = store.sheet.items;
    let after = id;
    for (let at = now.findIndex(item => item.id === id) + 1; at < now.length && reading.sliders.has(now[at]!.id); at += 1) after = now[at]!.id;
    for (const name of names) after = store.insert(after, `${name} = 1`) ?? after;
  }

  const rowHandlers: RowHandlers = {
    onText(id, text) { store.edit(id, text); typed(); },
    onEnter: enter,
    onMove: move,
    onEmptyBackspace(id) {
      // A held Backspace empties the row and stops there.
      if (items.length < 2 || again.current) return;
      const at = items.findIndex(item => item.id === id);
      const before = items[at - 1] ?? items[at + 1]!;
      const number = numberOf(id);
      store.removeItem(id);
      rowGone.current = true;
      focusItem(before.id);
      announce(wt('deleted', { number }));
    },
    onFocus(id) {
      if (id !== caret) { store.checkpoint(); setFull(null); }
      setCaret(id);
      setFocused(id);
      setQuiet(true);
      const field = fields.current.get(id);
      typing.current = field ? { press: key => field.press(key) } : null;
    },
    onBlur(id) { setFocused(now => (now === id ? null : now)); store.checkpoint(); },
    onDot(id) {
      if (draggedDot.current) return;
      if (!reading.curves.has(id)) return;
      const visible = store.toggleVisible(id);
      if (visible !== null) announce(wt(visible ? 'shown' : 'hidden'));
    },
    onDotDown: dotDown,
    onDelete: remove,
    onMenu(id, from) { openAt({ kind: 'row', id, anchor: anchorOf(from) }, from); },
    // A chip goes once it is pressed: the caret is in its row again.
    onOffer(id, name) { offer(id, [name]); focusItem(id); },
    onOfferAll(id) { offer(id, (reading.offers.get(id) ?? []).map(one => one.name)); focusItem(id); },
    onLines(id, lines) {
      // Each line that was pasted after the first is a row of its own, and the caret ends in the last.
      const last = store.insertLines(id, lines);
      if (last !== null) { focusItem(last); return; }
      // They do not all fit: none is taken, and the first goes out of its row again.
      fields.current.get(id)?.press('Undo');
      refused(id);
    },
    onFraction(id) { store.toggleFraction(id); },
    onSlide(id, text) { store.edit(id, text); },
    onSlideStart(id) { store.beginSliderDrag(id); },
    onSlideEnd(id) { store.endSliderDrag(id); },
    onRange(spec) { store.setRange(spec); },
    onPathRange(id) {
      const path = reading.paths.get(id);
      const row = state.expressions.find(candidate => candidate.id === id);
      if (!path || !row) return;
      const text = row.text.trimEnd();
      store.checkpoint();
      store.edit(id, text + rangeText(path));
      store.checkpoint();
      // The caret stands in the first end, after its 0.
      focusItem(id, text.length + 2);
    },
    onValueCell(id, index, text) { store.setValueCell(id, index, text); },
    onTyping(next) { typing.current = next; },
    fieldRef(id, handle) { if (handle) fields.current.set(id, handle); else fields.current.delete(id); }
  };

  const tableHandlers: TableHandlers = {
    onCell(id, row, column, text) { store.setCell(id, row, column, text); setFull(null); setUndoUntil(0); },
    onFocus(id) { if (id !== caret) { store.checkpoint(); setFull(null); } setCaret(id); setFocused(id); setChosen(id); },
    onBlur(id, left) { setFocused(now => (now === id ? null : now)); if (left) showTable(id); },
    onDot(id) {
      if (draggedDot.current) return;
      const visible = store.togglePoints(id);
      if (visible !== null) announce(wt(visible ? 'shown' : 'hidden'));
    },
    onDotDown: dotDown,
    onDelete: remove,
    onFit(id, from) { openAt({ kind: 'fit', id, anchor: anchorOf(from) }, from); },
    onLeave(id, direction) { move(id, direction); },
    onTyping(next) { typing.current = next; }
  };

  /** A press on a dot: a drag carries the row or table to another place, the others making room as it passes. */
  function dotDown(id: string, event: PointerEvent) {
    draggedDot.current = false;
    const holder = list.current;
    if (event.button !== 0 || !holder) return;
    const dot = event.currentTarget as HTMLElement;
    const lines = [...holder.children].filter((child): child is HTMLElement => child instanceof HTMLElement && child.matches('.WkRow'));
    const from = lines.findIndex(line => (line.dataset.row ?? line.dataset.table) === id);
    if (from < 0 || lines.length < 2) return;
    const boxes = lines.map(line => ({ top: line.offsetTop, height: line.offsetHeight }));
    const start = { y: event.clientY, scroll: holder.scrollTop };
    let to = from;
    let moving = false;
    try { dot.setPointerCapture(event.pointerId); } catch { /* the pointer is already gone */ }
    const place = (dy: number) => {
      // It takes the place of a row once its leading edge is past that row's middle.
      const top = boxes[from]!.top + dy;
      const bottom = top + boxes[from]!.height;
      to = from;
      for (let at = from - 1; at >= 0; at -= 1) if (top < boxes[at]!.top + boxes[at]!.height / 2) to = at;
      for (let at = from + 1; at < lines.length; at += 1) if (bottom > boxes[at]!.top + boxes[at]!.height / 2) to = at;
      lines.forEach((line, at) => {
        const shift = at === from ? dy : from < to && at > from && at <= to ? -boxes[from]!.height : to < from && at >= to && at < from ? boxes[from]!.height : 0;
        line.style.setProperty('transform', shift ? `translateY(${shift}px)` : '');
      });
    };
    const onMove = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      const dy = next.clientY - start.y + holder.scrollTop - start.scroll;
      if (!moving && Math.abs(dy) < DRAG_FROM) return;
      if (!moving) { moving = true; lines[from]!.dataset.carried = ''; holder.dataset.carrying = ''; }
      next.preventDefault();
      // Near an end of the list, the list moves under the row.
      const frame = holder.getBoundingClientRect();
      if (next.clientY < frame.top + 24) holder.scrollTop -= 8;
      else if (next.clientY > frame.bottom - 24) holder.scrollTop += 8;
      const low = -boxes[from]!.top;
      const high = boxes[boxes.length - 1]!.top + boxes[boxes.length - 1]!.height - boxes[from]!.top - boxes[from]!.height;
      place(Math.max(low, Math.min(high, dy)));
    };
    const end = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      dot.removeEventListener('pointermove', onMove);
      dot.removeEventListener('pointerup', end);
      dot.removeEventListener('pointercancel', end);
      if (!moving) return;
      draggedDot.current = true;
      for (const line of lines) line.style.removeProperty('transform');
      delete lines[from]!.dataset.carried;
      delete holder.dataset.carrying;
      if (next.type === 'pointerup' && store.reorder(id, to)) announce(wt('moved', { number: to + 1 }));
    };
    dot.addEventListener('pointermove', onMove);
    dot.addEventListener('pointerup', end);
    dot.addEventListener('pointercancel', end);
  }

  /** A finger on a row: carried to the left it deletes the row; resting, it opens the row's menu. */
  function rowTouch(event: PointerEvent) {
    if (event.pointerType !== 'touch' || !event.isPrimary) return;
    const target = event.target as HTMLElement;
    const line = target.closest<HTMLElement>('.WkRow');
    if (!line || target.closest('.WkRow__dot, .WkSlider, .WkRange, .WkTool, .WkChip')) return;
    const id = (line.dataset.row ?? line.dataset.table)!;
    // A long formula that scrolls sideways keeps its own swipe.
    for (let node: HTMLElement | null = target; node && node !== line; node = node.parentElement) {
      if (node.scrollWidth > node.clientWidth + 1 && /auto|scroll/.test(getComputedStyle(node).overflowX)) return;
    }
    const start = { x: event.clientX, y: event.clientY };
    let swiping = false;
    let dx = 0;
    const press = setTimeout(() => {
      finish();
      openAt({ kind: 'row', id, anchor: anchorAt(start.x, start.y) }, null);
    }, LONG_PRESS_MS);
    const onMove = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      dx = next.clientX - start.x;
      const dy = next.clientY - start.y;
      if (!swiping) {
        if (Math.abs(dx) > 8 || Math.abs(dy) > 8) clearTimeout(press);
        if (Math.abs(dy) > SWIPE_FROM && Math.abs(dy) > Math.abs(dx)) { finish(); return; }
        if (dx > -SWIPE_FROM || Math.abs(dx) < 1.5 * Math.abs(dy)) return;
        swiping = true;
        line.dataset.swiping = '';
      }
      next.preventDefault();
      line.style.setProperty('--wk-swipe', `${Math.min(0, dx + SWIPE_FROM)}px`);
      line.toggleAttribute('data-away', dx < -SWIPE_AWAY);
    };
    function finish() {
      clearTimeout(press);
      document.removeEventListener('pointermove', onMove, true);
      document.removeEventListener('pointerup', onEnd, true);
      document.removeEventListener('pointercancel', onEnd, true);
    }
    function onEnd(next: PointerEvent) {
      if (next.pointerId !== event.pointerId) return;
      finish();
      if (!swiping) return;
      delete line!.dataset.swiping;
      line!.removeAttribute('data-away');
      if (next.type === 'pointerup' && dx < -SWIPE_AWAY) {
        // It goes on out of sight, and is then gone.
        line!.dataset.leaving = '';
        setTimeout(() => { delete line!.dataset.leaving; line!.style.removeProperty('--wk-swipe'); remove(id); }, 140);
      } else line!.style.removeProperty('--wk-swipe');
    }
    document.addEventListener('pointermove', onMove, true);
    document.addEventListener('pointerup', onEnd, true);
    document.addEventListener('pointercancel', onEnd, true);
  }

  /** The bar or the edge between graph and rows, dragged. */
  function dividerDown(event: PointerEvent) {
    if (event.button !== 0 || !layout?.graph || (event.target as Element).closest('button')) return;
    const main = root.current?.querySelector<HTMLElement>('.Wk__main');
    if (!main) return;
    event.preventDefault();
    const handle = event.currentTarget as HTMLElement;
    try { handle.setPointerCapture(event.pointerId); } catch { /* the pointer is already gone */ }
    const frame = main.getBoundingClientRect();
    const grip = layout.arrangement === 'side' ? event.clientX - frame.left - layout.rows.width : event.clientY - frame.top - layout.graph.height;
    let last: number | null = null;
    const onMove = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      const place = layout.arrangement === 'side' ? next.clientX - frame.left - grip : next.clientY - frame.top - grip;
      last = splitAt(layout, place);
      setDragSplit(last);
    };
    const end = (next: PointerEvent) => {
      if (next.pointerId !== event.pointerId) return;
      handle.removeEventListener('pointermove', onMove);
      handle.removeEventListener('pointerup', end);
      handle.removeEventListener('pointercancel', end);
      if (last !== null) store.setSplit(last);
      setDragSplit(null);
    };
    handle.addEventListener('pointermove', onMove);
    handle.addEventListener('pointerup', end);
    handle.addEventListener('pointercancel', end);
  }
  function dividerKeys(event: KeyboardEvent) {
    if (!layout?.graph) return;
    const side = layout.arrangement === 'side';
    const more = side ? 'ArrowLeft' : 'ArrowDown';
    const less = side ? 'ArrowRight' : 'ArrowUp';
    if (event.key !== more && event.key !== less && event.key !== 'Home') return;
    event.preventDefault();
    if (event.key === 'Home') { store.setSplit(null); return; }
    const whole = side ? layout.rows.width + layout.graph.width : layout.rows.height + layout.graph.height;
    const now = (side ? layout.graph.width : layout.graph.height) / whole;
    store.setSplit(Math.round(Math.max(0.05, Math.min(0.95, now + (event.key === more ? 0.04 : -0.04))) * 1000) / 1000);
  }

  function press(key: string, held = false) {
    const field = caret ? fields.current.get(caret) : undefined;
    // Nothing has the caret yet: the key goes to the row that had it last, or the first.
    if (!typing.current || (!focused && field)) {
      const target = field ?? fields.current.get(items.find(item => item.kind === 'row')?.id ?? '');
      if (!target) return;
      target.focus();
      typing.current = { press: next => target.press(next) };
    }
    if (!held) rowGone.current = false;
    else if (rowGone.current && key === 'Backspace') return;
    again.current = held;
    typing.current!.press(key);
    again.current = false;
  }

  const addItems: ChoiceItem[] = [
    { id: 'expression', label: wt('expression'), disabled: !store.canInsert, onSelect() { const id = store.insert(null); if (id) focusItem(id); } },
    { id: 'table', label: wt('table'), disabled: !store.canInsert, onSelect() { const id = store.addTable(null); if (id) { begun.current.add(id); focusItem(id); } } }
  ];
  const rowItems = (id: string): ChoiceItem[] => [
    ...(reading.functions.has(id) ? [{
      id: 'table', label: wt('table'), checked: sheet.values[id] !== undefined,
      // The choice goes with the menu, so the caret goes back into its row.
      onSelect() { store.setValues(id, sheet.values[id] === undefined ? undefined : null); focusItem(id); }
    }] : []),
    { id: 'delete', label: wt('remove'), danger: true, onSelect() { remove(id); } }
  ];
  const fitItems = (id: string): ChoiceItem[] => {
    const table = sheet.tables.find(candidate => candidate.id === id);
    const word = { linear: 'linear', quadratic: 'quadratic', exponential: 'exponential' } as const;
    return [
      ...MODELS.map(model => ({ id: model, label: wt(word[model]), checked: table?.model === model, onSelect() { store.setModel(id, model); showTable(id); setFitted({ id }); } })),
      { id: 'none', label: wt('noFit'), checked: table?.model === null, onSelect() { store.setModel(id, null); } }
    ];
  };

  const measures = MEASURES[look];
  const style = layout ? {
    '--wk-graph-width': `${layout.graph?.width ?? 0}px`, '--wk-graph-height': `${layout.graph?.height ?? 0}px`,
    '--wk-pad-width': `${layout.padWidth}px`, '--wk-key': `${measures.key}px`, '--wk-bar': `${measures.bar}px`, '--wk-row': `${measures.row}px`,
    '--wk-key-text': String(Math.min(1, KEY_TEXT_MOST / textSize)), '--graph-text': String(textSize)
  } : undefined;
  const degrees = state.angle === 'degrees';
  const tableNumber = (id: string) => sheet.tables.findIndex(table => table.id === id) + 1;

  return <section class="Wk" ref={element => { root.current = element; }} id={idPrefix} aria-label={wt('calculator')} style={style} tabIndex={-1}
    data-look={look} data-theme={theme} data-arrange={layout?.arrangement} data-pad={layout?.pad} data-angle={state.angle}
    data-moving={dragSplit === null ? undefined : ''} data-tight={layout && layout.rows.width < TIGHT_UNDER ? '' : undefined}
    data-corner={corner ? '' : undefined}
    // After a row or a table went, the first undo is the one that brings it back, wherever the caret is.
    onKeyDownCapture={event => {
      if (!store.removedLast || !(event.ctrlKey || event.metaKey) || event.altKey || event.shiftKey || event.key.toLowerCase() !== 'z') return;
      event.preventDefault();
      event.stopPropagation();
      travel('undo');
    }}
    onKeyDown={event => {
      if (event.defaultPrevented) return;
      // What is typed on a row's own button goes into the row.
      const line = typedSign(event) && event.target instanceof Element ? event.target.closest<HTMLElement>('.WkRow__dot, .WkRow__tools')?.closest<HTMLElement>('[data-row]') : null;
      const field = line ? fields.current.get(line.dataset.row!) : undefined;
      if (field) { event.preventDefault(); field.focus('end'); field.press(event.key); return; }
      if (!(event.ctrlKey || event.metaKey) || event.altKey) return;
      const key = event.key.toLowerCase();
      if (key !== 'z' && key !== 'y') return;
      event.preventDefault();
      travel(key === 'y' || event.shiftKey ? 'redo' : 'undo');
    }}>
    <div class="Wk__main">
      <div class="Wk__rows">
        <div class="WkBar" data-part={PART.bar} onPointerDown={layout?.arrangement === 'stacked' ? dividerDown : undefined}
          onDblClick={event => { if (!(event.target as Element).closest('button')) store.setSplit(null); }}>
          <button type="button" class="WkTool" data-part={PART.add} aria-label={wt('add')} aria-haspopup="menu" aria-disabled={store.canInsert ? undefined : 'true'}
            onMouseDown={keepCaret} onClick={event => openAt({ kind: 'add', anchor: anchorOf(event.currentTarget) }, event.currentTarget)}><Icon icon="plus" /></button>
          {layout?.arrangement === 'stacked' ? <span class="WkBar__grip" role="separator" tabIndex={0} aria-orientation="horizontal" aria-label={wt('divider')}
            aria-valuenow={Math.round(100 * (layout.graph!.height / Math.max(1, layout.graph!.height + layout.rows.height)))} onKeyDown={dividerKeys} /> : <span class="WkBar__space" />}
          {degrees ? <span class="WkBar__deg" data-part={PART.deg}>{wt('deg')}</span> : null}
          {ownKeyboard ? null : <button type="button" class="WkTool" data-part={PART.keypad} aria-label={wt('keypad')} aria-pressed={keypadOpen}
            onMouseDown={keepCaret} onClick={() => store.setKeypad(!keypadOpen)}><Icon icon="keypad" /></button>}
          <button type="button" class="WkTool" data-part={PART.menu} aria-label={wt('menu')} aria-haspopup="dialog"
            onMouseDown={keepCaret} onClick={event => { flushView.current?.(); openAt({ kind: 'main', anchor: anchorOf(event.currentTarget) }, event.currentTarget); }}><Icon icon="more" /></button>
        </div>
        {store.resetNotice ? <p class="Wk__notice" role="note">
          <span>{wt('reset')}</span>
          <button type="button" class="WkTool" aria-label={wt('remove')} onClick={() => store.dismissNotice()}><Icon icon="close" /></button>
        </p> : null}
        <ol class="Wk__list" ref={list} aria-label={wt('rows')} data-undo={undoShown ? '' : undefined} onPointerDown={rowTouch}
          // A click under the rows goes on writing there: in the last row while it is empty, or in a new one.
          onMouseDown={event => { if (event.target === event.currentTarget) event.preventDefault(); }}
          onClick={event => {
            if (event.target !== event.currentTarget) return;
            const last = items[items.length - 1];
            const empty = last?.kind === 'row' && store.state.expressions.find(row => row.id === last.id)?.text.trim() === '';
            if (empty) { fields.current.get(last!.id)?.focus('end'); return; }
            const id = store.insert(null);
            if (id) focusItem(id);
            else if (last) refused(last.id);
          }}
          onContextMenu={event => {
            const line = (event.target as Element).closest<HTMLElement>('.WkRow');
            if (!line) return;
            event.preventDefault();
            openAt({ kind: 'row', id: (line.dataset.row ?? line.dataset.table)!, anchor: anchorAt(event.clientX, event.clientY) }, null);
          }}
          onKeyDownCapture={event => {
            again.current = event.repeat;
            if (!event.repeat) rowGone.current = false;
            else if (rowGone.current && event.key === 'Backspace') { event.preventDefault(); event.stopPropagation(); return; }
            if (!event.altKey || event.ctrlKey || event.metaKey || (event.key !== 'ArrowUp' && event.key !== 'ArrowDown') || !caret) return;
            event.preventDefault();
            event.stopPropagation();
            const at = items.findIndex(item => item.id === caret);
            const to = at + (event.key === 'ArrowUp' ? -1 : 1);
            if (store.reorder(caret, to)) { announce(wt('moved', { number: to + 1 })); focusItem(caret, undefined); }
          }}>
          {items.map((item, index) => {
            const word = full === item.id ? <li key={PART.full} class="Wk__full" data-part={PART.full}>{wt('rowLimit')}</li> : null;
            if (item.kind === 'table') {
              const table = sheet.tables.find(candidate => candidate.id === item.id)!;
              return [<Table key={item.id} table={table} number={tableNumber(item.id)} colour={colour(item.id)} caret={caret === item.id}
                fit={reading.fits.get(item.id)} systemKeyboard={!ownKeyboard} handlers={tableHandlers} />, word];
            }
            const row = state.expressions.find(candidate => candidate.id === item.id)!;
            const output = outputs.get(row.id);
            const curve = reading.curves.has(row.id);
            const offers = reading.offers.get(row.id) ?? [];
            const xs = sheet.values[row.id];
            return [<Row key={row.id} row={row} number={index + 1} idPrefix={idPrefix} colour={colour(row.id)} dash={curve ? dashOf(row.id) : undefined} curve={curve}
              shown={shownOf(row, output, curve, reading.stated.has(row.id), offers.length > 0, graphAllowed)} caret={caret === row.id}
              marked={focused !== row.id || quiet} removable={items.length > 1 || row.text !== ''} kind={output?.kind} asFraction={sheet.fractions.includes(row.id)}
              slider={reading.sliders.get(row.id)} offers={curve ? [] : offers} path={reading.paths.get(row.id)} isFunction={reading.functions.has(row.id)}
              values={xs && reading.functions.has(row.id) ? { xs, ys: valuesAt(reading.engine, state.angle, row.id, xs) } : undefined}
              names={reading.names} systemKeyboard={!ownKeyboard} handlers={rowHandlers} />, word];
          })}
        </ol>
        {undoUntil ? <button type="button" class="Wk__undo" data-part={PART.undo} onMouseDown={event => event.preventDefault()} onClick={() => travel('undo')}>
          <Icon icon="undo" /><span>{wt('undo')}</span>
        </button> : null}
      </div>
      {layout?.graph ? <>
        {layout.arrangement === 'side' ? <div class="Wk__edge" role="separator" tabIndex={0} aria-orientation="vertical" aria-label={wt('divider')}
          aria-valuenow={Math.round(100 * (layout.graph.width / Math.max(1, layout.graph.width + layout.rows.width)))}
          onPointerDown={dividerDown} onKeyDown={dividerKeys} onDblClick={() => store.setSplit(null)} /> : null}
        <section class="Wk__graph" aria-label={wt('graph')}>
          <GraphPane store={store} reading={reading} angle={state.angle} chosen={chosen} onChoose={setChosen} dark={dark} active={active} flush={flushView}
            reach={reach} fit={fitView} onMoved={() => begun.current.clear()} />
        </section>
      </> : null}
      {corner ? <div class="Wk__corner">{corner}</div> : null}
    </div>
    {keypadOpen ? <div class="Wk__pad"><Pad page={page} onPage={setPage} onPress={press} onTick={onTick} wide={look === 'exam'} /></div> : null}
    {open?.kind === 'main' ? <Popup anchor={open.anchor} label={wt('menu')} onClose={close} end>
      <MainMenu angle={state.angle} onAngle={angle => store.setAngle(angle)}
        view={layout?.graph ? { now: viewOf(state.viewport), size: layout.graph } : null} onView={view => { begun.current.clear(); store.setView({ ...view }); }}
        onFit={() => { begun.current.clear(); fitView.current?.(); close(); }}
        canClear={store.clearable} onClear={() => { close(false); const id = store.clear(); focusItem(id); offerUndo(); announce(wt('cleared')); }}
        systemKeyboard={!ownKeyboard} onTyping={next => { typing.current = next; }} />
    </Popup> : null}
    {open?.kind === 'add' ? <Popup anchor={open.anchor} label={wt('add')} onClose={close}><Choices items={addItems} onDone={() => close(false)} /></Popup> : null}
    {open?.kind === 'row' ? <Popup anchor={open.anchor} label={wt('rowMenu', { number: numberOf(open.id) })} onClose={close} end>
      <Choices items={rowItems(open.id)} onDone={() => close(false)} />
    </Popup> : null}
    {open?.kind === 'fit' ? <Popup anchor={open.anchor} label={wt('fit')} onClose={close}><Choices items={fitItems(open.id)} onDone={close} /></Popup> : null}
    <div class="Wk__said" role="status" aria-live="polite">{message}</div>
    <span class="Wk__probe" aria-hidden="true" ref={element => { probe.current = element; }}>{0}</span>
  </section>;
}
