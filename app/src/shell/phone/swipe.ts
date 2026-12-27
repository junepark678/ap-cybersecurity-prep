// A swipe to the left goes on to the next question (#706), as the pages of a phone go: the page is under the finger
// and moves with it, goes on when it is let go far enough or fast enough, and comes back otherwise. The question that
// follows comes beside it as one strip, so that no frame is empty: from the moment it is let go, the page that leaves
// is a picture of itself, held where it was until the next one is there.
import type { RefObject } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';

/** A swipe without a page under the finger: this far, this much flatter than it is tall. */
const SWIPE = 64, FLAT = 2;
/** Not from the edges, where Back begins. */
export const EDGE = 28;
/** The way of the finger is read once it has gone this far. */
export const SLOP = 10;
/** Let go, the page goes on from a third of the width, or at this speed in px/ms once it has left its place. */
export const FAR = 1 / 3, FAST = 0.5, LEFT = 24;
/** The speed is that of the last tenth of a second. */
const LATELY = 100;
/** A page that was sent on and is still here after this long comes back. */
const GRACE_MS = 600;
/** A page that is to follow is waited for this long, and the picture of the one before is kept no longer than this. */
const WAIT_MS = 1200, KEEP_MS = 3000;
/** A page that comes to rest. */
export const REST = 'cubic-bezier(0.2, 0.6, 0.2, 1)';

export const still = (): boolean => matchMedia('(prefers-reduced-motion: reduce)').matches;

/** Where the page was at a moment. */
export interface Sample { t: number; x: number }

/** How fast the page went at the end, in px/ms. To the left is less than nothing. */
export function speed(samples: readonly Sample[]): number {
  const last = samples[samples.length - 1] as Sample | undefined, first = last && samples.find(({ t }) => last.t - t <= LATELY);
  return last && first && last.t > first.t ? (last.x - first.x) / (last.t - first.t) : 0;
}

/** Whether a page let go at `x`, which is nothing or less, goes on. One that is thrown back stays. */
export const goesOn = (x: number, v: number, width: number): boolean => (v < -FAST && x < -LEFT) || (x < -width * FAR && v < FAST / 2);

/** The page that was let go on its way out, for the one that follows it. */
interface Leaving { x: number; v: number; ghost: HTMLElement | null; met: boolean }
let leaving: Leaving | null = null;

export const across = (x: number): string => `translate3d(${x}px, 0, 0)`;

/**
 * A table or a formula under the finger that is wider than its box: it moves under the finger, and nothing else does.
 * Only a box that scrolls counts, and never the page: what is moved aside reaches past the page for a moment.
 */
export function scrollsAcross(target: EventTarget | null): boolean {
  for (let box = target instanceof Element ? target : null; box && box !== document.body; box = box.parentElement) {
    if (box.scrollWidth > box.clientWidth + 1 && /^(auto|scroll)$/.test(getComputedStyle(box).overflowX)) return true;
  }
  return false;
}

/**
 * Moves a box across, and leaves nothing on it when it is there. It is held at its end until then: WebKit shows where
 * it set out from for one more frame otherwise.
 */
export function slide(box: HTMLElement, from: number, to: number, how: KeyframeAnimationOptions): Promise<void> {
  const going = box.animate([{ transform: across(from) }, { transform: across(to) }], { ...how, fill: 'forwards' });
  const done = () => going.cancel();
  return going.finished.then(done, done);
}

/**
 * A picture of the page where it is on the screen, which stays when the page itself is taken away. It is made while
 * the page is still there, and not as it goes: by then it may be out of the document.
 */
function pictureOf(page: HTMLElement, x: number): HTMLElement {
  const box = page.getBoundingClientRect(), veil = document.createElement('div'), copy = page.cloneNode(true) as HTMLElement;
  veil.className = 'PhoneGhost';
  veil.setAttribute('aria-hidden', 'true');
  veil.inert = true;
  veil.style.transform = across(x);
  copy.classList.remove('PhoneDoc--in');
  Object.assign(copy.style, { position: 'absolute', top: `${box.top}px`, left: `${box.left - x}px`, width: `${box.width}px`, transform: '', willChange: '' });
  for (const named of copy.querySelectorAll('[id]')) named.removeAttribute('id');
  // What was typed, and how far a table was moved, are not in the copy.
  const fields = page.querySelectorAll('input'), moved = page.querySelectorAll('[data-overflow]');
  copy.querySelectorAll('input').forEach((field, n) => { field.value = fields[n].value; });
  veil.append(copy);
  document.body.append(veil);
  copy.querySelectorAll('[data-overflow]').forEach((box, n) => { box.scrollLeft = moved[n].scrollLeft; });
  return veil;
}

function forget(left: Leaving): void {
  left.ghost?.remove();
  left.ghost = null;
  if (leaving === left) leaving = null;
}

/** The page that leaves and the one that follows move as one strip. */
function join(page: HTMLElement, left: Leaving): void {
  const width = window.innerWidth, way = width + left.x, duration = Math.round(180 + 140 * way / width);
  // The strip sets out as fast as the finger let it go, and comes to rest.
  const start = Math.min(4, Math.max(1, -left.v * duration / Math.max(1, way)));
  const how = { duration, easing: `cubic-bezier(0.2, ${(0.2 * start).toFixed(3)}, 0.3, 1)` };
  left.met = true;
  if (leaving === left) leaving = null;
  page.style.transform = '';
  void slide(page, way, 0, how);
  const { ghost } = left;
  if (ghost) void slide(ghost, left.x, -width, how).then(() => forget(left));
}

/**
 * The page is pulled to the left by a finger once `follows` allows it, and `onNext` is asked for when it is let go far
 * or fast enough. `onNext` gives null when nothing goes on. Where the page does not follow, because nothing comes
 * after it, or because the phone shows no movement, a swipe across asks for `onNext` as it is.
 */
export function useSwipe(page: RefObject<HTMLElement | null>, follows: () => boolean, onNext: () => Promise<void> | null): void {
  const asks = useRef({ follows, onNext });
  asks.current = { follows, onNext };
  useEffect(() => {
    const node = page.current;
    if (!node) return undefined;
    let from: { x: number; y: number; read: boolean } | null = null;
    let drag: { by: number; x: number; top: number; samples: Sample[] } | null = null;
    let sent: Leaving | null = null, here = true;

    const back = (x: number) => {
      node.style.transform = '';
      node.style.willChange = '';
      if (x) void slide(node, x, 0, { duration: 220, easing: REST });
    };
    const drop = () => {
      if (drag) back(drag.x);
      drag = null;
      from = null;
    };
    const down = ({ touches, target }: TouchEvent) => {
      if (drag) return drop();
      const { clientX: x, clientY: y } = touches[0];
      // A table or a formula that is wider than the page moves under the finger instead.
      from = !sent && touches.length === 1 && !scrollsAcross(target) && x > EDGE && x < window.innerWidth - EDGE ? { x, y, read: false } : null;
    };
    const move = ({ touches, timeStamp }: TouchEvent) => {
      if (!from) return;
      if (touches.length !== 1) return drop();
      const dx = touches[0].clientX - from.x, dy = touches[0].clientY - from.y;
      if (!drag) {
        if (from.read || (Math.abs(dx) < SLOP && Math.abs(dy) < SLOP)) return;
        from.read = true;
        // Up or down the page scrolls, and the system does that.
        if (dx >= 0 || -dx <= Math.abs(dy) || still() || !asks.current.follows()) return;
        drag = { by: dx, x: 0, top: window.scrollY, samples: [] };
        node.style.willChange = 'transform';
      }
      // The page scrolls after all: it is not pulled two ways.
      if (Math.abs(window.scrollY - drag.top) > 2) return drop();
      drag.x = Math.min(0, dx - drag.by);
      drag.samples.push({ t: timeStamp, x: drag.x });
      if (drag.samples.length > 12) drag.samples.shift();
      node.style.transform = across(drag.x);
    };
    const up = ({ changedTouches }: TouchEvent) => {
      if (!from) return;
      const dx = changedTouches[0].clientX - from.x, dy = changedTouches[0].clientY - from.y, held = drag;
      from = null;
      drag = null;
      if (!held) {
        if (dx < -SWIPE && -dx > FLAT * Math.abs(dy)) void asks.current.onNext();
        return;
      }
      const v = speed(held.samples), going = goesOn(held.x, v, window.innerWidth) ? asks.current.onNext() : null;
      if (!going) return back(held.x);
      const left: Leaving = { x: held.x, v, ghost: pictureOf(node, held.x), met: false };
      sent = leaving = left;
      node.style.visibility = 'hidden';
      // Nothing came of it: the page is where it was again.
      const stay = () => setTimeout(() => {
        if (!here || sent !== left) return;
        sent = null;
        forget(left);
        node.style.visibility = '';
        back(left.x);
      }, GRACE_MS);
      going.then(stay, stay);
    };
    document.addEventListener('touchstart', down, { passive: true });
    document.addEventListener('touchmove', move, { passive: true });
    document.addEventListener('touchend', up, { passive: true });
    document.addEventListener('touchcancel', drop, { passive: true });
    return () => {
      here = false;
      document.removeEventListener('touchstart', down);
      document.removeEventListener('touchmove', move);
      document.removeEventListener('touchend', up);
      document.removeEventListener('touchcancel', drop);
      // The page is taken away now. Its picture stays for the page that follows, and not for long without one.
      const left = sent;
      if (left && !left.met) setTimeout(() => { if (!left.met) forget(left); }, KEEP_MS);
    };
  }, []);
}

/**
 * A page that follows one that was pulled away comes beside it, once it is `settled` and has something to show. True
 * for such a page: it has no other way in.
 */
export function useArrival(page: RefObject<HTMLElement | null>, settled: boolean): boolean {
  const [left] = useState(() => leaving);
  useLayoutEffect(() => {
    const node = page.current;
    if (!left || left.met || !node) return undefined;
    if (settled) return join(node, left);
    // It waits beside the page that leaves.
    node.style.transform = across(window.innerWidth + left.x);
    const timer = setTimeout(() => { if (!left.met) join(node, left); }, WAIT_MS);
    return () => clearTimeout(timer);
  }, [settled]);
  return left !== null;
}
