import { REGION_ATTRIBUTE, REGIONS } from './focus';

/**
 * The least scroll that brings a box into a scroll container's visible part, as `scrollIntoView` with `nearest` makes,
 * along one axis. `start` and `size` are the box's client position and length; `viewStart` and `viewEnd` the
 * container's visible part. Returns how far to add to the container's scroll offset, 0 when the box is already wholly
 * inside. A box longer than the view is brought to show its start.
 *
 * Below the 960 × 540 floor the frame scrolls as a whole (DEC-02, ADR 0001 section 13): the frame uses this to bring a
 * control that takes focus wholly into the window (DEC-10), and the line reader to keep a band moved by the keyboard
 * in it (DEC-53).
 */
export function revealShift(start: number, size: number, viewStart: number, viewEnd: number): number {
  if (start < viewStart) return start - viewStart;
  if (start + size > viewEnd) return Math.min(start + size - viewEnd, start - viewStart);
  return 0;
}

type ClientBox = { left: number; top: number; width: number; height: number };

/**
 * WebKit keeps whole-pixel scroll offsets. Round out to reveal the requested edge. When a box is too large,
 * that edge is its start even on a forward scroll: rounding up would put part of its ring behind the gutter.
 */
function wholeShift(start: number, size: number, viewStart: number, viewSize: number): number {
  const shift = revealShift(start, size, viewStart, viewStart + viewSize);
  return shift > 0 && size < viewSize ? Math.ceil(shift - 0.001) : Math.floor(shift + 0.001);
}

/** Scrolls `container`, and nothing inside or around it, so that `box` (client px) lies inside its visible part. */
export function revealIn(container: HTMLElement, box: ClientBox, axes: { x: boolean; y: boolean } = { x: true, y: true }): void {
  const view = container.getBoundingClientRect();
  const left = view.left + container.clientLeft;
  const top = view.top + container.clientTop;
  const x = axes.x ? wholeShift(box.left, box.width, left, container.clientWidth) : 0;
  const y = axes.y ? wholeShift(box.top, box.height, top, container.clientHeight) : 0;
  if (x) container.scrollLeft += x;
  if (y) container.scrollTop += y;
}

/**
 * How far the focus ring of `element` reaches outside its border box: the outline's width plus its offset, 0 for no
 * outline or one drawn inside the edges (a scroll region's ring, DEC-10).
 */
export function ringExtent(style: Pick<CSSStyleDeclaration, 'outlineStyle' | 'outlineWidth' | 'outlineOffset'>): number {
  if (!style.outlineStyle || style.outlineStyle === 'none') return 0;
  const reach = (Number.parseFloat(style.outlineWidth) || 0) + (Number.parseFloat(style.outlineOffset) || 0);
  return Math.max(0, reach);
}

/** `box` grown by `by` px on every side. */
export function inflate(box: ClientBox, by: number): ClientBox {
  return { left: box.left - by, top: box.top - by, width: box.width + 2 * by, height: box.height + 2 * by };
}

const scrolls = (value: string) => value === 'auto' || value === 'scroll';

/**
 * Brings `element` and the whole of its focus ring into view in every box that scrolls it, from the innermost out to
 * `outer` included, each by the least scroll as `scrollIntoView` with `nearest` would (DEC-10: the ring of a focused
 * control is never cut off by a pane, the content band or, below the 960 × 540 floor, the frame). A box that only
 * clips, or has nothing to scroll, is left alone. A control too large to fit shows its start, except that a
 * growing editor can already show the restored caret deep in a response (DEC-55, DEC-60).
 */
export function revealWithRing(element: Element, outer: HTMLElement): void {
  const ring = ringExtent(getComputedStyle(element));
  for (let node = element.parentElement; node; node = node.parentElement) {
    const style = getComputedStyle(node);
    const x = scrolls(style.overflowX) && node.scrollWidth > node.clientWidth;
    const y = scrolls(style.overflowY) && node.scrollHeight > node.clientHeight;
    if (x || y) {
      const rect = element.getBoundingClientRect();
      const view = node.getBoundingClientRect();
      const keepCaret = element.matches('[contenteditable="true"]') && rect.height > node.clientHeight &&
        rect.top < view.bottom && rect.bottom > view.top;
      const box = inflate(rect, ring);
      // Logs and numbered tables include the sticky number column and the ring in scroll padding.
      // Native focus scrolling can ignore it. Keep the right edge unchanged.
      const leftPadding = Number.parseFloat(style.scrollPaddingLeft) || 0;
      const extraLeft = x ? Math.max(0, leftPadding - ring) : 0;
      box.left -= extraLeft;
      box.width += extraLeft;
      revealIn(node, box, { x, y: y && !keepCaret });
      // At native zoom WebKit can move the box half a pixel less than requested.
      // Correct only an actual shortfall, so oversized marks keep their visible width.
      if (extraLeft && node.scrollLeft > 0) {
        const gap = element.getBoundingClientRect().left - view.left - node.clientLeft;
        if (gap < leftPadding) node.scrollLeft -= Math.ceil(leftPadding - gap);
      }
    }
    if (node === outer) break;
  }
}

/**
 * The panels that may lie over the content band (#481): the calculator's, which floats over it (#350, #377); docked, it
 * lies beside the band and covers nothing.
 */
export const FLOATING_PANELS = `[${REGION_ATTRIBUTE}="${REGIONS.calculator}"] > *`;

/** The least a part of a control must show each way to count as uncovered: more than its 3 px ring (DEC-10). */
const SHOWN = 4;

type Box = { left: number; top: number; right: number; bottom: number };
const boxOf = (element: Element): Box => {
  const { left, top, right, bottom } = element.getBoundingClientRect();
  return { left, top, right, bottom };
};
const shows = (box: Box) => box.right - box.left >= SHOWN && box.bottom - box.top >= SHOWN;
/** Whether `a` and `b` share at least `SHOWN` px along the horizontal (`x`) or the vertical axis. */
const meetsOn = (a: Box, b: Box, axis: 'x' | 'y') => axis === 'x'
  ? Math.min(a.right, b.right) - Math.max(a.left, b.left) >= SHOWN
  : Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) >= SHOWN;

/** What of `box` is left with `over` taken out: the strips left and right of it, above and below it, as many as show. */
function without(box: Box, over: Box): Box[] {
  if (over.right <= box.left || over.left >= box.right || over.bottom <= box.top || over.top >= box.bottom) return [box];
  const left = Math.max(box.left, over.left);
  const right = Math.min(box.right, over.right);
  return [
    { ...box, right: over.left }, { ...box, left: over.right },
    { left, right, top: box.top, bottom: over.top }, { left, right, top: over.bottom, bottom: box.bottom },
  ].filter(shows);
}

/**
 * The parts of `element` no panel of `overlays` lies over, leaving out a panel that holds it: the whole of it where
 * none does, nothing where one leaves only slivers. A control with no size is not covered.
 */
export function uncovered(element: HTMLElement, overlays: readonly HTMLElement[]): Box[] {
  const box = boxOf(element);
  if (box.right <= box.left || box.bottom <= box.top) return [box];
  return overlays.filter(overlay => !overlay.contains(element))
    .reduce((parts, overlay) => parts.flatMap(part => without(part, boxOf(overlay))), [box]);
}

/** The nearest box that scrolls both `element` and every one of `overlays` (the frame, below its floor), if any. */
function scrollerOf(element: HTMLElement, overlays: readonly HTMLElement[]): HTMLElement | null {
  for (let node = element.parentElement; node; node = node.parentElement) {
    const box = node;
    if (!overlays.every(overlay => box.contains(overlay))) continue;
    const style = getComputedStyle(box);
    if ([style.overflowX, style.overflowY].some(value => value === 'auto' || value === 'scroll')) return box;
  }
  return null;
}

/**
 * For the focused `element` (#481): if every part of it the window shows lies under a floating panel (`overlays`, by
 * default those on the page), scrolls the box that holds both just enough to show the uncovered part nearest, along an
 * axis only where none of the part shows already. A part longer than the box shows is brought in from the control's
 * own edge, so its ring shows with it. Nothing moves where a part already shows, where no panel lies over the element,
 * or where it lies under one whole.
 *
 * Below the 960 × 540 floor the frame scrolls as a whole, the panel with it, so a band wider than the window can show
 * only its covered part. Region cycling applies this on arrival, and the frame each time it brings focus into view
 * (DEC-10), on focus and as the window changes size, after its own reveal, which shows the start of a box too large.
 */
export function revealUncovered(element: HTMLElement, overlays: readonly HTMLElement[] = Array.from(element.ownerDocument.querySelectorAll<HTMLElement>(FLOATING_PANELS))): void {
  const over = overlays.filter(overlay => !overlay.contains(element));
  const parts = over.length ? uncovered(element, over) : [];
  const scroller = parts.length ? scrollerOf(element, over) : null;
  if (!scroller) return;
  const frame = scroller.getBoundingClientRect();
  const host = element.ownerDocument.defaultView;
  const view: Box = {
    left: Math.max(0, frame.left + scroller.clientLeft), top: Math.max(0, frame.top + scroller.clientTop),
    right: Math.min(host?.innerWidth ?? Infinity, frame.left + scroller.clientLeft + scroller.clientWidth),
    bottom: Math.min(host?.innerHeight ?? Infinity, frame.top + scroller.clientTop + scroller.clientHeight),
  };
  if (parts.some(part => meetsOn(part, view, 'x') && meetsOn(part, view, 'y'))) return;
  const edge = boxOf(element);
  const options = parts.map(part => {
    const width = Math.min(part.right - part.left, view.right - view.left);
    const height = Math.min(part.bottom - part.top, view.bottom - view.top);
    // Cut to what the box can show at once, from the control's edge where the part has one on that side only.
    const fromEnd = (start: number, end: number, own: number, ownEnd: number) => Math.abs(start - own) >= 0.5 && Math.abs(end - ownEnd) < 0.5;
    const box = {
      left: fromEnd(part.left, part.right, edge.left, edge.right) ? part.right - width : part.left,
      top: fromEnd(part.top, part.bottom, edge.top, edge.bottom) ? part.bottom - height : part.top,
      width, height,
    };
    const axes = { x: !meetsOn(part, view, 'x'), y: !meetsOn(part, view, 'y') };
    const cost = (axes.x ? Math.abs(revealShift(box.left, width, view.left, view.right)) : 0)
      + (axes.y ? Math.abs(revealShift(box.top, height, view.top, view.bottom)) : 0);
    return { box, axes, cost };
  });
  const nearest = options.reduce((best, option) => (option.cost < best.cost ? option : best));
  revealIn(scroller, nearest.box, nearest.axes);
}
