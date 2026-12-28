import { useImperativeHandle, useLayoutEffect, useMemo, useReducer, useRef } from 'preact/hooks';
import { NO_NAMES } from '../names';
import { draw, keyOf } from './draw';
import {
  backspace, caretAt, deleteForward, endOf, extend, insertText, isCaret, leap, lineOf, linesOf, move, pressKey, rangeOf, remove, selectAll, startOf, tabbed, tokenAt, typeChar, vertical,
  type Place, type State
} from './edit';
import './MathField.css';
import { FieldModel } from './model';
import { measure, nearestGap, nearestPlace, tighten, type Area, type Places } from './places';
import type { Row } from './tree';
import type { FieldPlace, MathFieldProps } from './types';
import { words } from './words';

/** The line is source text: nothing completes, corrects or checks it. */
const SOURCE = { autoComplete: 'off', autoCapitalize: 'off', autoCorrect: 'off', spellcheck: false, enterKeyHint: 'next' } as const;
const KEYBOARD = { shown: 'text', hidden: 'none' } as const;
const COMMANDS = /^(?:Arrow|Home$|End$|Backspace$|Delete$|Enter$|Undo$|Redo$|SelectAll$)/;
/** Room kept between the caret and the edge of a line that scrolls. */
const MARGIN = 36;

interface KeyState { readonly shiftKey?: boolean; readonly word?: boolean }

/**
 * One line of the calculator as mathematics (#715). What is seen is a drawing; what has the focus is a text box over it
 * whose value is the formula in words. The box never edits anything itself: every key is turned into a step on the tree.
 */
export function MathField(props: MathFieldProps) {
  const { text, names = NO_NAMES, label, problem = null, systemKeyboard = true, id, describedBy, ref } = props;
  const model = useMemo(() => new FieldModel(text, names), []);
  const given = useRef(names);
  if (given.current !== names) {
    given.current = names;
    model.rename(names);
  }
  const seen = useRef(text);
  if (seen.current !== text) {
    seen.current = text;
    if (text !== model.text) model.replace(text);
  }
  const [, redraw] = useReducer((count: number, _: void) => count + 1, 0);
  const latest = useRef(props);
  latest.current = props;
  const active = useRef(false);
  /** The last tap was a finger's: the caret then has a grip to drag it by. */
  const finger = useRef(false);
  /** A finger came down and its click has not come. WebKit calls that click a mouse's. */
  const touched = useRef(false);
  const dragging = useRef<{ readonly dx: number; readonly dy: number } | null>(null);
  const places = useRef<Places | null>(null);
  const field = useRef<HTMLDivElement>(null);
  const scroller = useRef<HTMLDivElement>(null);
  const sheet = useRef<HTMLDivElement>(null);
  const caret = useRef<HTMLDivElement>(null);
  const chosen = useRef<HTMLDivElement>(null);
  const place = useRef<HTMLDivElement>(null);
  const grip = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);

  const measured = (): Places => (places.current ??= measure(sheet.current!));

  function take(next: State, typed?: string): void {
    const changed = model.take(next, typed);
    redraw();
    if (changed) latest.current.onText(model.text);
  }
  const type = (data: string): void => { for (const c of data) take(typeChar(model.state, c, model.names), c); };
  function paste(data: string): void {
    const [first, ...rest] = latest.current.onLines ? linesOf(data) : [data];
    if (!first?.trim()) return;
    take(insertText(model.state, first, model.names));
    if (rest.length) latest.current.onLines!(rest.map(line => lineOf(line, model.names)));
  }

  /** Where the caret stands on the page, sideways. */
  function caretX(): number {
    const { path, at } = model.state.head;
    return sheet.current!.getBoundingClientRect().left + measured().rows.get(keyOf(path))!.gaps[at]!;
  }

  function upDown(direction: 'up' | 'down'): void {
    const to = vertical(model.state, direction);
    if (!to) { latest.current.onMove?.(direction, caretX()); return; }
    const x = caretX() - sheet.current!.getBoundingClientRect().left;
    take(caretAt(model.state.row, 'at' in to ? to : nearestGap(measured().rows.get(keyOf(to.path))!, x)));
  }

  /** Does what a key of that name does; false when it is none of the field's. */
  function command(key: string, { shiftKey = false, word = false }: KeyState = {}): boolean {
    const { state } = model;
    const { row } = state;
    const to = (next: Place) => take(shiftKey ? { row, anchor: state.anchor, head: next } : caretAt(row, next));
    switch (key) {
      case 'ArrowLeft': case 'ArrowRight': {
        const direction = key === 'ArrowLeft' ? -1 : 1;
        if (word) to(leap(state, direction, model.names));
        else take(shiftKey ? extend(state, direction) : move(state, direction));
        return true;
      }
      case 'ArrowUp': case 'ArrowDown':
        if (shiftKey) to(key === 'ArrowUp' ? startOf() : endOf(row));
        else upDown(key === 'ArrowUp' ? 'up' : 'down');
        return true;
      case 'Home': to(startOf()); return true;
      case 'End': to(endOf(row)); return true;
      case 'SelectAll': take(selectAll(state)); return true;
      case 'Backspace':
        if (!row.length) latest.current.onEmptyBackspace?.();
        else take(word && isCaret(state) ? remove({ row, anchor: state.head, head: leap(state, -1, model.names) }) : backspace(state));
        return true;
      case 'Delete': take(word && isCaret(state) ? remove({ row, anchor: state.head, head: leap(state, 1, model.names) }) : deleteForward(state)); return true;
      case 'Enter': latest.current.onEnter?.(); return true;
      case 'Undo': case 'Redo': {
        const changed = model.step(key === 'Undo' ? 'undo' : 'redo');
        if (changed === null) return false;
        redraw();
        if (changed) latest.current.onText(model.text);
        return true;
      }
      default: return false;
    }
  }

  function focus(at?: FieldPlace): void {
    input.current!.focus({ preventScroll: true });
    if (at === undefined) return;
    const { row } = model.state;
    if (at === 'all') take(selectAll(model.state));
    else if (at === 'start' || at === 'end') take(caretAt(row, at === 'start' ? startOf() : endOf(row)));
    else if (typeof at === 'number') take(caretAt(row, model.gapAt(at)));
    else {
      const origin = sheet.current!.getBoundingClientRect();
      const x = at.x - origin.left;
      take(caretAt(row, at.y === undefined ? nearestGap(measured().rows.get('')!, x) : nearestPlace(measured(), x, at.y - origin.top)));
    }
  }
  useImperativeHandle(ref ?? null, () => ({
    focus,
    press(key) {
      finger.current = false;
      if (COMMANDS.test(key)) command(key);
      else take(pressKey(model.state, key, model.names), key);
    },
    insert(line) { finger.current = false; take(insertText(model.state, line, model.names)); }
  }));

  // Pointers -------------------------------------------------------------------------------------------------------------

  const under = (event: { clientX: number; clientY: number }): Place => {
    const origin = sheet.current!.getBoundingClientRect();
    return nearestPlace(measured(), event.clientX - origin.left, event.clientY - origin.top);
  };
  const onPointerDown = (event: PointerEvent) => {
    touched.current = event.pointerType === 'touch';
    if (event.button !== 0 || touched.current) return;
    finger.current = false;
    input.current!.focus({ preventScroll: true });
    const head = under(event);
    take({ row: model.state.row, anchor: event.shiftKey ? model.state.anchor : head, head });
    field.current!.setPointerCapture(event.pointerId);
    dragging.current = { dx: 0, dy: 0 };
  };
  const onPointerMove = (event: PointerEvent) => {
    const drag = dragging.current;
    if (!drag) return;
    const head = under({ clientX: event.clientX + drag.dx, clientY: event.clientY + drag.dy });
    const { state } = model;
    const next = finger.current ? caretAt(state.row, head) : { row: state.row, anchor: state.anchor, head };
    if (keyOf(head.path) !== keyOf(state.head.path) || head.at !== state.head.at) take(next);
  };
  const onPointerEnd = () => { dragging.current = null; };
  /** A second click takes the number, name or structure there, a third the line. Pressing never takes the focus away. */
  const onMouseDown = (event: MouseEvent) => {
    event.preventDefault();
    if (event.button !== 0 || finger.current) return;
    if (event.detail === 2) take(tokenAt(model.state, model.names));
    else if (event.detail > 2) take(selectAll(model.state));
  };
  /** A finger puts the caret where it is lifted, so that it can scroll the line or the page first. */
  const onClick = (event: MouseEvent) => {
    if (!touched.current) return;
    touched.current = false;
    finger.current = true;
    input.current!.focus({ preventScroll: true });
    const at = caretAt(model.state.row, under(event));
    take(event.detail === 2 ? tokenAt(at, model.names) : at);
  };
  const onGripDown = (event: PointerEvent) => {
    event.stopPropagation();
    event.preventDefault();
    const origin = sheet.current!.getBoundingClientRect();
    const { path, at } = model.state.head;
    const row = measured().rows.get(keyOf(path))!;
    // The finger stays under the caret by as much as it was when it came down.
    dragging.current = { dx: origin.left + row.gaps[at]! - event.clientX, dy: origin.top + (row.top + row.bottom) / 2 - event.clientY };
    field.current!.setPointerCapture(event.pointerId);
  };

  // Keys -----------------------------------------------------------------------------------------------------------------

  const onKeyDown = (event: KeyboardEvent) => {
    if (event.isComposing || event.altKey) return;
    const control = event.ctrlKey || event.metaKey;
    const next = event.key === 'Tab' && !control ? tabbed(model.state, event.shiftKey ? -1 : 1) : null;
    if (next) { event.preventDefault(); finger.current = false; take(next); return; }
    const key = event.key.toLowerCase();
    const named = !control ? event.key
      : key === 'a' ? 'SelectAll' : key === 'z' ? (event.shiftKey ? 'Redo' : 'Undo') : key === 'y' ? 'Redo' : /^(?:Arrow(?:Left|Right)|Backspace|Delete|Home|End)$/.test(event.key) ? event.key : '';
    if (!COMMANDS.test(named)) return;
    finger.current = false;
    if (command(named, { shiftKey: event.shiftKey, word: control })) event.preventDefault();
  };
  /** Everything that would change the box's own text changes the formula instead. */
  const onBeforeInput = (event: InputEvent) => {
    if (event.inputType === 'insertCompositionText') return;
    event.preventDefault();
    if (event.inputType.startsWith('delete')) command(event.inputType.includes('Forward') ? 'Delete' : 'Backspace', { word: event.inputType.includes('Word') });
    else if (event.inputType === 'historyUndo' || event.inputType === 'historyRedo') command(event.inputType === 'historyUndo' ? 'Undo' : 'Redo');
    else if (event.inputType === 'insertText' && event.data) { finger.current = false; type(event.data); }
    else if (/^insert(?:FromDrop|ReplacementText)$/.test(event.inputType)) paste(event.dataTransfer?.getData('text/plain') ?? event.data ?? '');
  };
  const said = words(model.state.row, model.names);
  const restore = () => { if (input.current!.value !== said) input.current!.value = said; };
  const onCompositionEnd = (event: CompositionEvent) => { type(event.data); restore(); };
  const onClip = (event: ClipboardEvent) => {
    if (isCaret(model.state)) return;
    event.preventDefault();
    event.clipboardData?.setData('text/plain', model.selected());
    if (event.type === 'cut') take(remove(model.state));
  };
  const onPaste = (event: ClipboardEvent) => { event.preventDefault(); paste(event.clipboardData?.getData('text/plain') ?? ''); };
  const onFocus = () => { active.current = true; redraw(); latest.current.onFocus?.(); };
  const onBlur = () => { active.current = false; finger.current = false; dragging.current = null; model.leave(); if (scroller.current) scroller.current.scrollLeft = 0; redraw(); latest.current.onBlur?.(); };

  // What lies over the drawing -------------------------------------------------------------------------------------------

  /** The parts of the line that `problem` is about, or the gap it stands at. */
  function problemArea({ rows, atoms }: Places, start: number, end: number): Area {
    const areas: Area[] = [];
    let foot = 0;
    const look = (row: Row, key: string): void => row.forEach((atom, at) => {
      const span = model.spans.get(atom);
      if (atom.t === 'char' || atom.t === 'word') {
        if (span && span.start < end && span.end > start) { areas.push(atoms.get(`${key}:${at}`)!); foot = Math.max(foot, rows.get(key)!.bottom); }
      } else atom.slots.forEach((slot, index) => look(slot, `${key ? `${key}/` : ''}${at}.${index}`));
    });
    look(model.state.row, '');
    if (!areas.length) {
      const { path, at } = model.gapAt(start);
      const row = rows.get(keyOf(path))!;
      return { left: row.gaps[at]! - 5, right: row.gaps[at]! + 5, top: row.top, bottom: row.bottom };
    }
    return {
      left: Math.min(...areas.map(area => area.left)), right: Math.max(...areas.map(area => area.right)),
      top: Math.min(...areas.map(area => area.top)), bottom: foot
    };
  }

  function overlay(): void {
    const line = scroller.current;
    const rowSheet = sheet.current;
    if (!line || !rowSheet) return;
    places.current = null;
    tighten(rowSheet);
    const { state } = model;
    const show = (element: HTMLElement, area: { left: number; top: number; width?: number; height?: number } | null) => {
      element.hidden = !area;
      if (!area) return;
      element.style.left = `${area.left}px`;
      element.style.top = `${area.top}px`;
      if (area.width !== undefined) element.style.width = `${area.width}px`;
      if (area.height !== undefined) element.style.height = `${area.height}px`;
    };
    const collapsed = isCaret(state);
    if (active.current) {
      const { rows, atoms } = measured();
      const row = rows.get(keyOf(state.head.path))!;
      const x = row.gaps[state.head.at]!;
      show(caret.current!, collapsed ? { left: x, top: row.top, height: row.bottom - row.top } : null);
      const { path, from, to } = rangeOf(state);
      const over = rows.get(keyOf(path))!;
      const areas = Array.from({ length: to - from }, (_, index) => atoms.get(`${keyOf(path)}:${from + index}`)!);
      const top = Math.min(over.top, ...areas.map(area => area.top));
      show(chosen.current!, collapsed ? null : { left: over.gaps[from]!, top, width: over.gaps[to]! - over.gaps[from]!, height: Math.max(over.bottom, ...areas.map(area => area.bottom)) - top });
      // The caret stays in sight in a line that is wider than the field.
      if (x < line.scrollLeft + MARGIN) line.scrollLeft = Math.max(0, x - MARGIN);
      else if (x > line.scrollLeft + line.clientWidth - MARGIN) line.scrollLeft = x - line.clientWidth + MARGIN;
      show(grip.current!, finger.current && collapsed ? { left: x - line.scrollLeft, top: row.bottom + sheet.current!.offsetTop + line.offsetTop } : null);
      if (collapsed) for (const blink of caret.current!.getAnimations?.() ?? []) blink.currentTime = 0;
      // A selection in the box as well, so that the browser offers to copy it.
      if (collapsed) input.current!.setSelectionRange(said.length, said.length);
      else input.current!.select();
    } else for (const element of [caret.current!, chosen.current!, grip.current!]) show(element, null);
    if (problem) {
      const area = problemArea(measured(), problem.start, problem.end);
      show(place.current!, { left: area.left, top: area.bottom, width: Math.max(8, area.right - area.left) });
    } else show(place.current!, null);
    edges();
  }
  /** Which sides of a long line go on. */
  function edges(): void {
    const line = scroller.current;
    if (!line) return;
    const more = [line.scrollLeft > 1 && 'start', line.scrollLeft + line.clientWidth < line.scrollWidth - 1 && 'end'].filter(Boolean).join(' ');
    if (more) line.setAttribute('data-more', more); else line.removeAttribute('data-more');
  }
  const over = useRef(overlay);
  over.current = overlay;
  useLayoutEffect(overlay);
  useLayoutEffect(() => {
    // The faces arriving, another size of text and another width all move the gaps.
    if (typeof ResizeObserver === 'undefined') return;
    const observer = new ResizeObserver(() => over.current());
    observer.observe(sheet.current!);
    observer.observe(scroller.current!);
    return () => observer.disconnect();
  }, []);

  return <div ref={field} class={`MathField${active.current ? ' MathField--active' : ''}`} onPointerDown={onPointerDown} onPointerMove={onPointerMove}
    onPointerUp={onPointerEnd} onPointerCancel={() => { touched.current = false; onPointerEnd(); }} onMouseDown={onMouseDown} onClick={onClick}>
    <div ref={scroller} class="MathField__line" onScroll={() => { edges(); if (grip.current && !grip.current.hidden) over.current(); }}>
      <div ref={sheet} class="MathField__sheet">
        <div ref={chosen} class="MathField__chosen" hidden />
        {draw(model.state.row, model.names)}
        <div ref={place} class="MathField__problem" hidden />
        <div ref={caret} class="MathField__caret" hidden />
      </div>
    </div>
    <input ref={input} id={id} class="MathField__box" type="text" aria-label={label} aria-describedby={describedBy} aria-invalid={problem ? true : undefined} value={said}
      {...SOURCE} inputMode={systemKeyboard ? KEYBOARD.shown : KEYBOARD.hidden}
      onKeyDown={onKeyDown} onBeforeInput={onBeforeInput} onInput={event => { if (!(event as InputEvent).isComposing) restore(); }} onCompositionEnd={onCompositionEnd}
      onCopy={onClip} onCut={onClip} onPaste={onPaste} onFocus={onFocus} onBlur={onBlur} />
    <div ref={grip} class="MathField__grip" hidden onPointerDown={onGripDown} />
  </div>;
}
