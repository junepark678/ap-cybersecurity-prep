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
