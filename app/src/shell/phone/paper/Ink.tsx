// Writing with a finger on the scratch paper (#721): large, anywhere over the paper. A moment after the finger has
// stopped, what was written shrinks onto the line where the next key would go, and stands there with what is typed.
// Nothing reads it: it is ink.
import { useLayoutEffect, useRef } from 'preact/hooks';
import { EDGE, still } from '../swipe';
import type { Ink } from './line';

/** How wide the finger writes, in px, and how much smaller the writing stands on the line. */
const WIDE = 7;
export const SHRINK = 0.24;
/**
 * How long after the last stroke any other one still belongs to it, and how much longer one does that begins over it or
 * close beside it: the second stroke of a slow "=" or "+". One that begins elsewhere then sends it to the line at once.
 */
const ANY_MS = 620, NEAR_MS = 1500;
/** Close is this part of its size, and so many px at the least and at the most. */
const NEAR_PART = 0.7, NEAR_PX = 44, NEAR_MOST_PX = 90;
/** A dot gives no measure of the sign yet. Leave half a large division bar on either side of it. */
const NEAR_DOT_PX = 64;
const FLY_MS = 190;
/** The units of ink on a line: so many to a px of the line being written. */
export const UNITS = 10;
/** A touch that moved less than this wrote a dot, or meant what lies under it. */
const DOT = 5;
const SVG = 'http://www.w3.org/2000/svg';

type Strokes = readonly (readonly number[])[];
function around(strokes: Strokes): { left: number; right: number; top: number; bottom: number } {
  let left = Infinity, right = -Infinity, top = Infinity, bottom = -Infinity;
  for (const stroke of strokes) for (let at = 0; at < stroke.length; at += 2) {
    left = Math.min(left, stroke[at]); right = Math.max(right, stroke[at]);
    top = Math.min(top, stroke[at + 1]); bottom = Math.max(bottom, stroke[at + 1]);
  }
  return { left, right, top, bottom };
}
/** Whether a stroke that begins at a point belongs to what was written a while ago. */
export function near(strokes: Strokes, x: number, y: number): boolean {
  const { left, right, top, bottom } = around(strokes), size = Math.max(right - left, bottom - top);
  const by = size < DOT ? NEAR_DOT_PX : Math.min(NEAR_MOST_PX, Math.max(NEAR_PX, NEAR_PART * size));
  return x > left - by && x < right + by && y > top - by && y < bottom + by;
}
/** What was written, as it stands on the line: from its left edge, around its middle. */
export function shrunk(strokes: Strokes): { ink: Ink; left: number; middle: number } {
  const { left, top, bottom } = around(strokes), middle = (top + bottom) / 2, by = SHRINK * UNITS;
  return { ink: { ink: strokes.map(stroke => stroke.map((value, at) => Math.round((value - (at % 2 ? middle : left)) * by))) }, left, middle };
}

/** Ink on a line. Its size follows the line's: an older line is smaller. */
export function Written({ ink }: { ink: Ink }) {
  let right = 0, reach = 0;
  for (const stroke of ink.ink) for (let at = 0; at < stroke.length; at += 2) { right = Math.max(right, stroke[at]); reach = Math.max(reach, Math.abs(stroke[at + 1])); }
  const line = WIDE * SHRINK * UNITS, pad = line, width = right + 2 * pad, height = 2 * (reach + pad), em = 24 * UNITS;
  // As large as the line's letters are: `--paper-size` is the size of the line it stands in.
  const size = (units: number) => `calc(${units / em} * var(--paper-size, 24px))`;
  return <svg class="PaperInk" viewBox={`${-pad} ${-height / 2} ${width} ${height}`} style={{ width: size(width), height: size(height) }} aria-hidden="true" focusable="false">
    {ink.ink.map((stroke, at) => <polyline key={at} points={(stroke.length === 2 ? [...stroke, ...stroke] : stroke).join(' ')} stroke-width={line} />)}
  </svg>;
}

/** What a finger wrote that is not on the line yet. */
export interface Pending {
  /** Takes the last stroke back. Says whether there was one. */
  back: () => boolean;
  /** Brings back the stroke that was taken back last. Says whether there was one. */
  again: () => boolean;
  /** Puts it on the line now, as a key that follows it needs it there. */
  land: () => void;
}

/**
 * Where the finger writes: over the paper, while writing is on. `onInk` gets what was written once it is on the line.
 * `caret` says where the line takes it. Two fingers scroll the paper under it, and a stroke that begins at the side
 * of the screen is the system's gesture for Back.
 */
export function InkArea({ caret, onInk, onTap, onScroll, pending }: {
  caret: () => DOMRect | null;
  onInk: (ink: Ink) => void;
  /** A touch that wrote nothing: what lies under it is meant. Says whether something did. */
  onTap: (x: number, y: number) => boolean;
  onScroll: (by: number) => void;
  /** Is given the hold on what is written and not on the line yet. */
  pending: { current: Pending | null };
}) {
  const area = useRef<SVGSVGElement>(null);
  const asks = useRef({ caret, onInk, onTap, onScroll });
  asks.current = { caret, onInk, onTap, onScroll };
  // Before the next frame: a finger that is already on its way writes.
  useLayoutEffect(() => {
    const box = area.current!;
    let group = box.appendChild(document.createElementNS(SVG, 'g'));
    let strokes: number[][] = [];
    /** The strokes that delete took back since the last one was drawn. */
    let gone: { points: number[]; path: Element }[] = [];
    let pen: { pointer: number; points: number[]; path: SVGPolylineElement } | null = null;
    /** A finger that came down at the side of the screen. */
    let edge: { pointer: number; x: number; y: number } | null = null;
    /** Two fingers: the paper is scrolled, and nothing is written. */
    const fingers = new Map<number, number>();
    let timer: ReturnType<typeof setTimeout> | undefined;
    /** When the last stroke ended. */
    let ended = 0;
    const flights = new Set<ReturnType<typeof setTimeout>>();
    const at = (event: PointerEvent): [number, number] => { const from = box.getBoundingClientRect(); return [event.clientX - from.left, event.clientY - from.top]; };

    function settle() {
      timer = undefined;
      if (!strokes.length) return;
      const flying = group, { ink, left, middle } = shrunk(strokes);
      strokes = [];
      gone = [];
      group = box.appendChild(document.createElementNS(SVG, 'g'));
      const to = asks.current.caret(), from = box.getBoundingClientRect();
      const land = () => { flying.remove(); asks.current.onInk(ink); };
      if (still() || !to) return land();
      // It shrinks onto the line, to where the next key would go.
      flying.style.transformOrigin = '0 0';
      flying.style.transition = `transform ${FLY_MS}ms cubic-bezier(0.3, 0, 0.2, 1)`;
      flying.style.transform = `translate(${to.left - from.left - left * SHRINK}px, ${(to.top + to.bottom) / 2 - from.top - middle * SHRINK}px) scale(${SHRINK})`;
      const flight = setTimeout(() => { flights.delete(flight); land(); }, FLY_MS);
      flights.add(flight);
    }
    const wait = () => {
      clearTimeout(timer);
      if (!strokes.length) return;
      ended = performance.now();
      timer = setTimeout(settle, ANY_MS + NEAR_MS);
    };
    const drop = () => { pen?.path.remove(); pen = null; };
    // Delete takes back the stroke that was drawn last, while it still stands large.
    pending.current = {
      back() {
        if (!pen && !strokes.length) return false;
        if (pen) drop(); else { gone.push({ points: strokes.pop()!, path: group.lastElementChild! }); group.lastElementChild!.remove(); }
        wait();
        return true;
      },
      again() {
        const last = gone.pop();
        if (!last) return false;
        strokes.push(last.points);
        group.append(last.path);
        wait();
        return true;
      },
      land() {
        clearTimeout(timer);
        timer = undefined;
        gone = [];
        if (!strokes.length) return;
        const { ink } = shrunk(strokes);
        strokes = [];
        group.replaceChildren();
        asks.current.onInk(ink);
      },
    };

    function down(event: PointerEvent) {
      fingers.set(event.pointerId, event.clientY);
      if (fingers.size > 1) { drop(); wait(); return; }
      if (strokes.length && performance.now() - ended > ANY_MS && !near(strokes, ...at(event))) { clearTimeout(timer); settle(); }
      // A stroke from the side of the screen is the system's. A touch there may still mean what lies under it.
      if (event.clientX < EDGE || event.clientX > window.innerWidth - EDGE) { edge = { pointer: event.pointerId, x: event.clientX, y: event.clientY }; return; }
      event.preventDefault();
      clearTimeout(timer);
      const path = group.appendChild(document.createElementNS(SVG, 'polyline'));
      pen = { pointer: event.pointerId, points: at(event), path };
      path.setAttribute('points', `${pen.points.join(' ')} ${pen.points.join(' ')}`);
      try { box.setPointerCapture(event.pointerId); } catch { /* A pointer that is already gone. */ }
    }
    function move(event: PointerEvent) {
      if (fingers.size > 1) {
        const before = fingers.get(event.pointerId);
        if (before !== undefined) { asks.current.onScroll((before - event.clientY) / fingers.size); fingers.set(event.pointerId, event.clientY); }
        return;
      }
      if (!pen || pen.pointer !== event.pointerId) return;
      for (const part of event.getCoalescedEvents?.().length ? event.getCoalescedEvents() : [event]) {
        const [x, y] = at(part), n = pen.points.length;
        if (Math.hypot(x - pen.points[n - 2], y - pen.points[n - 1]) >= 1.5) pen.points.push(Math.round(x * 10) / 10, Math.round(y * 10) / 10);
      }
      pen.path.setAttribute('points', pen.points.join(' '));
    }
    function up(event: PointerEvent) {
      fingers.delete(event.pointerId);
      if (edge?.pointer === event.pointerId) { if (!strokes.length && Math.hypot(event.clientX - edge.x, event.clientY - edge.y) < DOT) asks.current.onTap(edge.x, edge.y); edge = null; }
      if (!pen || pen.pointer !== event.pointerId) return;
      const { points } = pen;
      let reach = 0;
      for (let k = 2; k < points.length; k += 2) reach = Math.max(reach, Math.hypot(points[k] - points[0], points[k + 1] - points[1]));
      // With nothing else written, a touch that did not move may mean what lies under it.
      if (reach < DOT && !strokes.length && asks.current.onTap(event.clientX, event.clientY)) drop();
      else { strokes.push(points); gone = []; pen = null; }
      wait();
    }
    function cancel(event: PointerEvent) {
      fingers.delete(event.pointerId);
      edge = null;
      if (pen?.pointer === event.pointerId) drop();
      wait();
    }
    box.addEventListener('pointerdown', down);
    box.addEventListener('pointermove', move);
    box.addEventListener('pointerup', up);
    box.addEventListener('pointercancel', cancel);
    return () => {
      // What was written and not yet on the line goes there now: nothing is lost by leaving.
      pending.current = null;
      clearTimeout(timer);
      for (const flight of flights) clearTimeout(flight);
      if (strokes.length) asks.current.onInk(shrunk(strokes).ink);
      box.removeEventListener('pointerdown', down);
      box.removeEventListener('pointermove', move);
      box.removeEventListener('pointerup', up);
      box.removeEventListener('pointercancel', cancel);
    };
  }, []);
  return <svg ref={area} class="PaperInkArea" stroke-width={WIDE} aria-hidden="true" focusable="false" onContextMenu={event => event.preventDefault()} />;
}
