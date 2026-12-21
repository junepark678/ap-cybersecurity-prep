import { focusables, REGION_ATTRIBUTE, REGIONS } from '../components/focus';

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
 * control the panel lies over whole, its ring included, is passed over for the region's next control, and a region
 * with nothing left uncovered is passed over itself. A control only partly under the panel is still the region's
 * entry, with the rest of it and of its ring in view. The frame then brings the control into the window (DEC-10).
 */

/** The calculator's panel, the one region laid over another (the content band) when it floats; docked, it lies beside. */
const OVERLAYS = `[${REGION_ATTRIBUTE}="${REGIONS.calculator}"] > *`;

/** Whether one of `overlays` other than the element's own lies over the whole of it, to half a pixel. */
function buried(element: HTMLElement, overlays: readonly HTMLElement[]): boolean {
  const box = element.getBoundingClientRect();
  if (!box.width || !box.height) return false;
  return overlays.some(overlay => {
    if (overlay.contains(element)) return false;
    const over = overlay.getBoundingClientRect();
    return over.left <= box.left + 0.5 && over.top <= box.top + 0.5 && over.right >= box.right - 0.5 && over.bottom >= box.bottom - 0.5;
  });
}

/**
 * Where focus goes in a region: the region itself if it takes focus, else its first control, leaving out any that a
 * floating panel buries and, with it, everything inside it (a scroll region's own stops, which lie within it or are
 * scrolled out of it).
 */
function entry(region: HTMLElement, overlays: readonly HTMLElement[]): HTMLElement | null {
  if (region.tabIndex >= 0 && region.matches('[tabindex]')) return buried(region, overlays) ? null : region;
  let under: HTMLElement | null = null;
  for (const element of focusables(region)) {
    if (under?.contains(element)) continue;
    if (!buried(element, overlays)) return element;
    under = element;
  }
  return null;
}

/** Every region in document order, each with where focus would go in it, or null where it is passed over. */
function regions(root: ParentNode): { region: HTMLElement; entry: HTMLElement | null }[] {
  const overlays = Array.from(root.querySelectorAll<HTMLElement>(OVERLAYS));
  return Array.from(root.querySelectorAll<HTMLElement>(`[${REGION_ATTRIBUTE}]`)).map(region => ({
    region, entry: region.closest('[inert]') || region.getClientRects().length === 0 ? null : entry(region, overlays),
  }));
}

/**
 * Moves focus one region on (`1`) or back (`-1`) from the region focus is in, passed over or not, so a student who
 * reached a buried control by Tab still moves to the region after it. Returns the region it moved to, or null when
 * there is none.
 */
export function cycleRegion(direction: 1 | -1, root: ParentNode = document): HTMLElement | null {
  const list = regions(root);
  if (!list.some(item => item.entry)) return null;
  const active = document.activeElement;
  const current = list.findIndex(({ region }) => region.contains(active));
  // From outside every region, the first step lands on the first region going forward and on the last going back.
  let index = current < 0 ? (direction === 1 ? -1 : 0) : current;
  do index = (index + direction + list.length) % list.length; while (!list[index].entry);
  const { region, entry: target } = list[index];
  target!.focus({ preventScroll: false });
  return region;
}

/** Whether a frame with regions is on screen, so the region keys have somewhere to go. */
export const hasRegions = (root: ParentNode = document): boolean => regions(root).some(item => item.entry !== null);
