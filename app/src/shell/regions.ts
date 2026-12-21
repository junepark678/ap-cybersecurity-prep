import { focusables, REGION_ATTRIBUTE } from '../components/focus';
import { FLOATING_PANELS, revealUncovered, uncovered } from '../components/reveal';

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
 * control's own edge, where its ring is drawn (`revealUncovered`, which the frame applies again whenever the window
 * changes size).
 */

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
  const overlays = Array.from(root.querySelectorAll<HTMLElement>(FLOATING_PANELS));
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
  revealUncovered(target!, overlays);
  return region;
}

/** Whether a frame with regions is on screen, so the region keys have somewhere to go. */
export const hasRegions = (root: ParentNode = document): boolean => regions(root).list.some(item => item.entry !== null);
