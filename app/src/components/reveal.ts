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

/** Scrolls `container`, and nothing inside or around it, so that `box` (client px) lies inside its visible part. */
export function revealIn(container: HTMLElement, box: { left: number; top: number; width: number; height: number }): void {
  const view = container.getBoundingClientRect();
  const left = view.left + container.clientLeft;
  const top = view.top + container.clientTop;
  const x = revealShift(box.left, box.width, left, left + container.clientWidth);
  const y = revealShift(box.top, box.height, top, top + container.clientHeight);
  if (x) container.scrollLeft += x;
  if (y) container.scrollTop += y;
}
