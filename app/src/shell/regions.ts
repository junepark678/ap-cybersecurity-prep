import { focusables, REGION_ATTRIBUTE } from '../components/focus';

/**
 * Region cycling (UI-KEY-02, UI-FOCUS-03): F6 moves focus to the next of the frame's regions, Shift+F6 to the previous,
 * wrapping at either end. The regions are the elements that carry `data-region`, in document order: the header, the
 * content band and the footer. The annotation sheet carries it too, because it covers the footer while it is open
 * (UI-ANN-17); a region that is inert (dimmed under the directions panel or a modal, or covered by the sheet) is passed
 * over, so focus never lands where a pointer cannot act.
 *
 * Arriving in a region focuses its own scroll region where it has one (the content band, which takes the focus ring
 * per DEC-10), and otherwise its first control. Focus outside every region (the page itself) starts at the header going
 * forward and at the last region going back.
 */

function regions(root: ParentNode): HTMLElement[] {
  return Array.from(root.querySelectorAll<HTMLElement>(`[${REGION_ATTRIBUTE}]`))
    .filter(region => !region.closest('[inert]') && region.getClientRects().length > 0 && entry(region) !== null);
}

/** Where focus goes in a region: the region itself if it takes focus, else its first control. */
function entry(region: HTMLElement): HTMLElement | null {
  if (region.tabIndex >= 0 && region.matches('[tabindex]')) return region;
  return focusables(region)[0] ?? null;
}

/** Moves focus one region on (`1`) or back (`-1`). Returns the region it moved to, or null when there is none. */
export function cycleRegion(direction: 1 | -1, root: ParentNode = document): HTMLElement | null {
  const list = regions(root);
  if (!list.length) return null;
  const active = document.activeElement;
  const current = list.findIndex(region => region.contains(active));
  const index = current < 0 ? (direction === 1 ? 0 : list.length - 1) : (current + direction + list.length) % list.length;
  const region = list[index];
  entry(region)?.focus({ preventScroll: false });
  return region;
}

/** Whether a frame with regions is on screen, so the region keys have somewhere to go. */
export const hasRegions = (root: ParentNode = document): boolean => regions(root).length > 0;
