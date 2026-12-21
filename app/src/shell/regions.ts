import { focusables, REGION_ATTRIBUTE, REGIONS } from '../components/focus';
import { revealIn, revealShift } from '../components/reveal';

/**
 * Region cycling (UI-KEY-02, UI-FOCUS-03): F6 moves focus to the next of the frame's regions, Shift+F6 to the previous,
 * wrapping at either end. The regions are the elements that carry `data-region`, in document order: the header, the
 * content band and the footer. The annotation sheet carries it too, because it covers the footer while it is open
 * (UI-ANN-17), and so do the panels a part's tools open beside the band (the reference sheet, then the calculator); a
 * closed panel is not in the document. A region that is inert (dimmed under the directions panel or a modal, or covered
 * by the sheet) is passed over, so focus never lands where a pointer cannot act.
 *
 * Arriving in a region focuses its own scroll region where it has one (the content band, which takes the focus ring
 * per DEC-10), and otherwise its first control. Focus outside every region (the page itself) starts at the header going
 * forward and at the last region going back.
 *
 * A floating calculator lies over the content band (#350, #377), so the same rule holds for what it covers (#481): a
 * control the panel lies over whole, or all but a sliver thinner than its ring, is passed over for the region's next
 * control, and a region with nothing left uncovered is passed over itself. A control only partly under the panel is
 * still the region's entry. The frame brings it into the window (DEC-10); below the 960 × 540 floor, where the frame
 * scrolls and the panel with it, the window may then show only the covered part (a band wider than the window, a panel
 * moved over all of the band the window shows), so the frame scrolls on to the nearest part the panel leaves, at the
 * control's own edge, where its ring is drawn.
 */

/** The calculator's panel, the one region laid over another (the content band) when it floats; docked, it lies beside. */
const OVERLAYS = `[${REGION_ATTRIBUTE}="${REGIONS.calculator}"] > *`;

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
function uncovered(element: HTMLElement, overlays: readonly HTMLElement[]): Box[] {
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
 * Once focus is on `element`: if every part of it the window shows lies under a panel of `overlays`, scrolls the box
 * that holds both just enough to show the uncovered part nearest, along an axis only where none of the part shows
 * already. A part longer than the box shows is brought in from the control's own edge, so its ring shows with it.
 */
function reveal(element: HTMLElement, overlays: readonly HTMLElement[]): void {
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

/**
 * Where focus goes in a region: the region itself if it takes focus, else its first control, leaving out any that a
 * floating panel buries and, with it, everything inside it (a scroll region's own stops, which lie within it or are
 * scrolled out of it).
 */
function entry(region: HTMLElement, overlays: readonly HTMLElement[]): HTMLElement | null {
  const buried = (element: HTMLElement) => uncovered(element, overlays).length === 0;
  if (region.tabIndex >= 0 && region.matches('[tabindex]')) return buried(region) ? null : region;
  let under: HTMLElement | null = null;
  for (const element of focusables(region)) {
    if (under?.contains(element)) continue;
    if (!buried(element)) return element;
    under = element;
  }
  return null;
}

/**
 * Every region in document order, each with where focus would go in it, or null where it is passed over, and the
 * panels that may lie over them.
 */
function regions(root: ParentNode): { overlays: HTMLElement[]; list: { region: HTMLElement; entry: HTMLElement | null }[] } {
  const overlays = Array.from(root.querySelectorAll<HTMLElement>(OVERLAYS));
  return {
    overlays,
    list: Array.from(root.querySelectorAll<HTMLElement>(`[${REGION_ATTRIBUTE}]`)).map(region => ({
      region, entry: region.closest('[inert]') || region.getClientRects().length === 0 ? null : entry(region, overlays),
    })),
  };
}

/**
 * Moves focus one region on (`1`) or back (`-1`) from the region focus is in, passed over or not, so a student who
 * reached a buried control by Tab still moves to the region after it. Returns the region it moved to, or null when
 * there is none.
 */
export function cycleRegion(direction: 1 | -1, root: ParentNode = document): HTMLElement | null {
  const { overlays, list } = regions(root);
  if (!list.some(item => item.entry)) return null;
  const active = document.activeElement;
  const current = list.findIndex(({ region }) => region.contains(active));
  // From outside every region, the first step lands on the first region going forward and on the last going back.
  let index = current < 0 ? (direction === 1 ? -1 : 0) : current;
  do index = (index + direction + list.length) % list.length; while (!list[index].entry);
  const { region, entry: target } = list[index];
  target!.focus({ preventScroll: false });
  reveal(target!, overlays);
  return region;
}

/** Whether a frame with regions is on screen, so the region keys have somewhere to go. */
export const hasRegions = (root: ParentNode = document): boolean => regions(root).list.some(item => item.entry !== null);
