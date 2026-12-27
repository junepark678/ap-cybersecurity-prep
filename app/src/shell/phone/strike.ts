// Striking a choice out with a finger (#714): a swipe across a choice of the phone's question page, either way,
// strikes it out or brings it back. What that means, and where it is kept, is the Trainer's on every device
// (`screens/trainer/set/strike.ts`). With Strikeout on in the menu of the page each choice has a button for it too.
import type { RefObject } from 'preact';
import { useEffect, useRef } from 'preact/hooks';
import { across, EDGE, FAR, FAST, LEFT, REST, scrollsAcross, slide, SLOP, speed, still, type Sample } from './swipe';

/**
 * Whether a choice that was let go `x` px to either side of its place, at `v` px/ms, is struck or brought back: past a
 * third of its width, or thrown the way it was pulled once it has left its place. One that is thrown back stays.
 */
export function strikesOut(x: number, v: number, width: number): boolean {
  const far = Math.abs(x), along = v * Math.sign(x);
  return (along > FAST && far > LEFT) || (far > width * FAR && along > -FAST / 2);
}

/** A swipe that shows no movement strikes from this far, this much flatter than it is tall. */
const SWIPE = 64, FLAT = 2;
/** A tap that the system makes of the end of a swipe is not a choice. */
const TAP_MS = 400;

/**
 * A choice under `page` goes with a finger that moves across it while `allows`, and `onStrike` is told its option when
 * it is let go far or fast enough. The way of the finger is read once, as for the page: up or down scrolls and never
 * strikes, and across never scrolls. A table or a formula that is wider than its choice moves instead, and the edges
 * are the system's way back.
 */
export function useStrike(page: RefObject<HTMLElement | null>, allows: () => boolean, onStrike: (option: string) => void): void {
  const asks = useRef({ allows, onStrike });
  asks.current = { allows, onStrike };
  useEffect(() => {
    const node = page.current;
    if (!node) return undefined;
    let from: { x: number; y: number; row: HTMLElement; read: boolean; flat: boolean } | null = null;
    let drag: { by: number; x: number; top: number; samples: Sample[] } | null = null;
    let swiped = 0;

    const rest = (row: HTMLElement, x: number) => {
      row.style.transform = '';
      row.style.willChange = '';
      if (x) void slide(row, x, 0, { duration: 200, easing: REST });
    };
    const drop = () => {
      if (from && drag) rest(from.row, drag.x);
      drag = null;
      from = null;
    };
    const down = ({ touches, target }: TouchEvent) => {
      if (drag) return drop();
      const row = target instanceof Element ? target.closest<HTMLElement>('.PhoneChoice') : null;
      const { clientX: x, clientY: y } = touches[0];
      from = row && node.contains(row) && touches.length === 1 && !scrollsAcross(target) && x > EDGE && x < window.innerWidth - EDGE && asks.current.allows()
        ? { x, y, row, read: false, flat: false } : null;
    };
    const move = ({ touches, timeStamp }: TouchEvent) => {
      if (!from) return;
      if (touches.length !== 1) return drop();
      const dx = touches[0].clientX - from.x, dy = touches[0].clientY - from.y;
      if (!drag) {
        if (from.read || (Math.abs(dx) < SLOP && Math.abs(dy) < SLOP)) return;
        from.read = true;
        // Up or down the page scrolls, and the system does that.
        if (Math.abs(dx) <= Math.abs(dy)) return;
        from.flat = true;
        if (still()) return;
        drag = { by: dx, x: 0, top: window.scrollY, samples: [] };
        from.row.style.willChange = 'transform';
      }
      // The page scrolls after all: it is not pulled two ways.
      if (Math.abs(window.scrollY - drag.top) > 2) return drop();
      const most = from.row.offsetWidth * 0.6;
      drag.x = Math.max(-most, Math.min(most, dx - drag.by));
      drag.samples.push({ t: timeStamp, x: drag.x });
      if (drag.samples.length > 12) drag.samples.shift();
      from.row.style.transform = across(drag.x);
    };
    const up = ({ changedTouches, timeStamp }: TouchEvent) => {
      if (!from) return;
      const dx = changedTouches[0].clientX - from.x, dy = changedTouches[0].clientY - from.y, { row, flat } = from, held = drag;
      from = null;
      drag = null;
      if (held) rest(row, held.x);
      const struck = held ? strikesOut(held.x, speed(held.samples), row.offsetWidth) : flat && Math.abs(dx) > SWIPE && Math.abs(dx) > FLAT * Math.abs(dy);
      if (held || flat) swiped = timeStamp;
      if (struck && row.dataset.option && asks.current.allows()) asks.current.onStrike(row.dataset.option);
    };
    const tap = (event: MouseEvent) => {
      if (!swiped || event.timeStamp - swiped > TAP_MS) return;
      swiped = 0;
      event.stopPropagation();
      event.preventDefault();
    };
    document.addEventListener('touchstart', down, { passive: true });
    document.addEventListener('touchmove', move, { passive: true });
    document.addEventListener('touchend', up, { passive: true });
    document.addEventListener('touchcancel', drop, { passive: true });
    node.addEventListener('click', tap, true);
    return () => {
      document.removeEventListener('touchstart', down);
      document.removeEventListener('touchmove', move);
      document.removeEventListener('touchend', up);
      document.removeEventListener('touchcancel', drop);
      node.removeEventListener('click', tap, true);
    };
  }, []);
}
