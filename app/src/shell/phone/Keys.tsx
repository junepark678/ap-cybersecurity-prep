// Keys under a thumb (#721): the paper's, the calculator's and the pad for a number answer. A key is taken when the
// finger leaves it, or when a second finger comes down, so that two thumbs typing fast lose nothing; a key with
// nothing around it is taken as it is touched. A flick from a key takes one of the small signs around it, and shows
// which while the finger is still down; holding the key shows them all. Nothing here waits for a click.
import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon, type IconName } from '../../components';

export type Way = 'up' | 'down' | 'left' | 'right';
export interface Flick<Act> { face: string | { icon: IconName }; name: string; act: Act; /** Nothing to do now. */ idle?: boolean }
export interface Key<Act> extends Partial<Record<Way, Flick<Act>>> {
  id: string;
  face: string | { icon: IconName };
  /** What a screen reader calls it. */
  name: string;
  act: Act;
  /** Held down, it is taken again and again. */
  repeat?: boolean;
  tone?: 'digit' | 'act' | 'go';
  /** Its face is a word. */
  small?: boolean;
  /** Nothing to do now. */
  idle?: boolean;
  /** Held down, it opens more of its kind where the page shows them. What a screen reader calls that. */
  hold?: string;
  /** How many places wide. */
  span?: number;
  /** No key: places that stay empty. */
  gap?: boolean;
}

/** How far a finger moves before it is a flick, how long it rests before the signs around the key show, and how long before what the key holds does: a slow tap is still a tap. */
const FLICK_PX = 14, SIGNS_MS = 350, HOLD_MS = 450;
const REPEAT_MS = 420, EVERY_MS = 70;
/** A finger that comes down on the board beside a key is on the nearest one, up to so far. */
const BESIDE_PX = 14;
const WAYS: readonly Way[] = ['up', 'left', 'right', 'down'];

interface Press<Act> { pointer: number; key: Key<Act>; box: HTMLElement; x: number; y: number; way: Way | null; taken: boolean; /** It was held until it opened more of its kind: lifted where it is, it writes nothing. */ held: boolean; timer: ReturnType<typeof setTimeout> | undefined }
interface Pop { id: string; way: Way | 'all' }

/**
 * How much larger than written the phone sets its letters: its web view enlarges the letters alone, and no length.
 * The keys and the lines of the paper grow with them, up to what fits a key. The box and what is in it are told, and
 * told again when the phone's text size changes while the box stands: a letter that nobody sees is watched for that,
 * since the window hears nothing of it. Gives the size, for what is fitted by hand.
 */
export function useTextZoom(box: { current: HTMLElement | null }): number {
  const [now, setNow] = useState(1);
  useLayoutEffect(() => {
    const probe = document.createElement('span');
    probe.textContent = '0';
    probe.setAttribute('aria-hidden', 'true');
    Object.assign(probe.style, { position: 'absolute', top: '0', left: '0', visibility: 'hidden', pointerEvents: 'none', fontSize: '20px', width: '1em', overflow: 'hidden' });
    document.body.append(probe);
    const tell = () => {
      const { fontSize, width } = getComputedStyle(probe), by = parseFloat(fontSize) / parseFloat(width);
      const zoom = by > 0 && Number.isFinite(by) ? Math.round(by * 100) / 100 : 1;
      if (box.current && box.current.style.getPropertyValue('--phone-zoom') !== String(zoom)) box.current.style.setProperty('--phone-zoom', String(zoom));
      setNow(zoom);
    };
    tell();
    const sizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(tell);
    sizes?.observe(probe);
    return () => { sizes?.disconnect(); probe.remove(); };
  }, []);
  return now;
}

/**
 * The click that a finger's touch ends in is nobody's: its key was taken when the finger came down, and by the time
 * the finger is up something else may stand where the key was. It is stopped before anything hears it.
 */
const fingers = new Map<number, number>();
let listening = false;
function noClickAfter(event: PointerEvent): void {
  if (event.pointerType !== 'touch' && event.pointerType !== 'pen') return;
  const now = performance.now();
  for (const [finger, began] of fingers) if (now - began > 5000) fingers.delete(finger);
  fingers.set(event.pointerId, now);
  if (listening) return;
  listening = true;
  window.addEventListener('click', click => {
    const began = fingers.get((click as PointerEvent).pointerId);
    if (began === undefined) return;
    fingers.delete((click as PointerEvent).pointerId);
    if (performance.now() - began > 5000 || (click.target as Element | null)?.closest?.('.PhoneKeys')) return;
    click.stopPropagation();
    click.preventDefault();
  }, true);
}

/** The key that a touch at a place of the board is on. A place without a key is nobody's, and so is the strip of the system under the board. */
function keyAt(board: HTMLElement, x: number, y: number): HTMLElement | null {
  const inset = parseFloat(getComputedStyle(board).getPropertyValue('--phone-inset-bottom')) || 0;
  if (y > board.getBoundingClientRect().bottom - inset) return null;
  let nearest: HTMLElement | null = null, least = BESIDE_PX;
  for (const place of board.querySelectorAll<HTMLElement>('[data-key], [data-gap]')) {
    const box = place.getBoundingClientRect();
    const far = Math.hypot(Math.max(box.left - x, 0, x - box.right), Math.max(box.top - y, 0, y - box.bottom));
    if (far < least) { least = far; nearest = place; }
  }
  return nearest?.dataset.key ? nearest : null;
}

const face = (shown: string | { icon: IconName }): ComponentChildren => typeof shown === 'string' ? shown : <Icon icon={shown.icon} />;

export function Keys<Act>({ keys, columns, label, class: look = '', onAct, onTick, onHold }: {
  keys: readonly Key<Act>[];
  columns: number;
  label: string;
  /** A class of its own, as the calculator's keys have. */
  class?: string;
  onAct: (act: Act, repeated?: boolean) => void;
  /** A key was taken: the phone ticks. */
  onTick?: () => void;
  /** A key that holds more of its kind was held, or a screen reader asked for them. */
  onHold?: (id: string) => void;
}) {
  const [pop, setPop] = useState<Pop | null>(null);
  const down = useRef(new Map<number, Press<Act>>());
  /** The key that is down and not taken yet. */
  const open = useRef<Press<Act> | null>(null);
  const touched = useRef(0);
  const root = useRef<HTMLDivElement>(null);
  useTextZoom(root);
  useEffect(() => {
    const box = root.current;
    if (!box) return undefined;
    const tell = () => {
      const rows = [...box.querySelectorAll<HTMLElement>('[data-key]')];
      if (!rows.length) return;
      const first = rows[0].getBoundingClientRect(), last = rows[rows.length - 1].getBoundingClientRect();
      window.PhoneShell?.gestureExclusion(first.top, last.bottom);
    };
    tell();
    const sizes = typeof ResizeObserver === 'undefined' ? null : new ResizeObserver(tell);
    sizes?.observe(box);
    window.addEventListener('resize', tell);
    // They slide up as they come: where they stand is known when that has ended.
    document.addEventListener('animationend', tell);
    return () => {
      sizes?.disconnect();
      window.removeEventListener('resize', tell);
      document.removeEventListener('animationend', tell);
      window.PhoneShell?.clearGestureExclusion();
    };
  }, []);
  const act = useRef(onAct), tick = useRef(onTick), list = useRef(keys), hold = useRef(onHold);
  act.current = onAct; tick.current = onTick; list.current = keys; hold.current = onHold;

  const take = (press: Press<Act>) => {
    if (press.taken) return;
    press.taken = true;
    clearTimeout(press.timer);
    const flick = press.way ? press.key[press.way] : undefined;
    if ((press.way && !flick) || flick?.idle || (press.held && !press.way)) return;
    tick.current?.();
    act.current((flick ?? press.key).act);
  };
  const leave = (pointer: number) => {
    const press = down.current.get(pointer);
    if (!press) return;
    clearTimeout(press.timer);
    press.box.classList.remove('PhoneKey--down');
    down.current.delete(pointer);
    if (open.current === press) { open.current = null; setPop(null); }
  };
  useEffect(() => () => { for (const press of down.current.values()) clearTimeout(press.timer); }, []);

  function onPointerDown(event: PointerEvent) {
    const box = (event.target as Element).closest<HTMLElement>('[data-key]') ?? keyAt(root.current!, event.clientX, event.clientY);
    const key = box && list.current.find(({ id }) => id === box.dataset.key);
    if (!box || !key) return;
    // The page keeps what has the keyboard's place, and no mouse event follows.
    event.preventDefault();
    noClickAfter(event);
    touched.current = performance.now();
    // The second finger down completes the first key.
    if (open.current) { take(open.current); setPop(null); open.current = null; }
    if (key.idle) return;
    const press: Press<Act> = { pointer: event.pointerId, key, box, x: event.clientX, y: event.clientY, way: null, taken: false, held: false, timer: undefined };
    down.current.set(event.pointerId, press);
    box.classList.add('PhoneKey--down');
    try { box.setPointerCapture(event.pointerId); } catch { /* A pointer that is already gone. */ }
    if (key.repeat) {
      const again = () => { act.current(key.act, true); press.timer = setTimeout(again, EVERY_MS); };
      if (WAYS.some(way => key[way])) {
        // With a sign around it, it is taken as the others are, and again and again once the finger has rested on it.
        open.current = press;
        press.timer = setTimeout(() => { if (press.way) return; take(press); press.timer = setTimeout(again, EVERY_MS); }, REPEAT_MS);
      } else { take(press); press.timer = setTimeout(again, REPEAT_MS); }
    } else if (key.hold || WAYS.some(way => key[way])) {
      open.current = press;
      press.timer = setTimeout(() => {
        if (open.current !== press || press.way) return;
        setPop({ id: key.id, way: 'all' });
        if (key.hold) press.timer = setTimeout(() => {
          if (open.current !== press || press.way || !hold.current) return;
          press.held = true; tick.current?.(); hold.current(key.id);
        }, HOLD_MS - SIGNS_MS);
      }, SIGNS_MS);
    } else take(press);
  }
  function onPointerMove(event: PointerEvent) {
    const press = down.current.get(event.pointerId);
    if (!press || press.taken) return;
    const dx = event.clientX - press.x, dy = event.clientY - press.y;
    const moved: Way | null = Math.hypot(dx, dy) < FLICK_PX ? null : Math.abs(dx) > Math.abs(dy) ? dx < 0 ? 'left' : 'right' : dy < 0 ? 'up' : 'down';
    // Delete is meant wherever the finger slips to, but for its own sign.
    const way = press.key.repeat && moved && !press.key[moved] ? null : moved;
    if (way === press.way) return;
    press.way = way;
    setPop(way && press.key[way] ? { id: press.key.id, way } : null);
  }
  function onPointerUp(event: PointerEvent) {
    const press = down.current.get(event.pointerId);
    if (press) { take(press); touched.current = performance.now(); }
    leave(event.pointerId);
  }
  /** A screen reader and a keyboard press a key with a click, which no finger made. */
  function onClick(event: MouseEvent) {
    if (performance.now() - touched.current < 700) return;
    const box = (event.target as Element).closest<HTMLElement>('[data-key]');
    const key = box && list.current.find(({ id }) => id === box.dataset.key);
    if (!key || key.idle) return;
    if ((event.target as Element).closest('[data-hold]')) { hold.current?.(key.id); return; }
    const way = (event.target as Element).closest<HTMLElement>('[data-way]')?.dataset.way as Way | undefined;
    const meant = way ? key[way]! : key;
    if (!meant.idle) act.current(meant.act);
  }

  return <div ref={root} class={`PhoneKeys ${look}`} role="group" aria-label={label} style={{ '--phone-keys': columns }}
    onPointerDown={onPointerDown} onPointerMove={onPointerMove} onPointerUp={onPointerUp}
    onPointerCancel={event => leave(event.pointerId)} onLostPointerCapture={event => leave(event.pointerId)}
    onClick={onClick} onContextMenu={event => event.preventDefault()}>
    {keys.map(key => {
      if (key.gap) return <span key={key.id} data-gap="" style={{ gridColumn: `span ${key.span ?? 1}` }} />;
      const shown = pop?.id === key.id ? pop.way : null;
      return <div key={key.id} class={`PhoneKey${key.tone ? ` PhoneKey--${key.tone}` : ''}${key.small ? ' PhoneKey--word' : ''}${key.idle ? ' PhoneKey--idle' : ''}${key.up && !key.down ? ' PhoneKey--low' : ''}`} data-key={key.id}
        style={key.span ? { gridColumn: `span ${key.span}` } : undefined}>
        <button type="button" class="PhoneKey__face" tabIndex={-1} aria-label={key.name} aria-disabled={key.idle || undefined}>{face(key.face)}</button>
        {WAYS.map(way => key[way] ? <span key={way} class={`PhoneKey__sign PhoneKey__sign--${way}${key[way].idle ? ' PhoneKey__sign--idle' : ''}`} aria-hidden="true">{face(key[way].face)}</span> : null)}
        {/* The signs around it, for a screen reader, which makes no flick. */}
        {WAYS.map(way => key[way] ? <button key={way} type="button" class="PhoneKey__more" tabIndex={-1} data-way={way} aria-label={key[way].name} aria-disabled={key[way].idle || undefined} /> : null)}
        {key.hold ? <button type="button" class="PhoneKey__more" tabIndex={-1} data-hold="" aria-label={key.hold} /> : null}
        {shown === 'all' ? <span class="PhoneKey__around" aria-hidden="true">{WAYS.map(way => key[way] ? <span key={way} class={`PhoneKey__pop PhoneKey__pop--${way}${key[way].idle ? ' PhoneKey__pop--idle' : ''}`}>{face(key[way].face)}</span> : null)}</span>
          : shown ? <span class={`PhoneKey__pop PhoneKey__pop--taken${key[shown]!.idle ? ' PhoneKey__pop--idle' : ''}`} aria-hidden="true">{face(key[shown]!.face)}</span> : null}
      </div>;
    })}
  </div>;
}
