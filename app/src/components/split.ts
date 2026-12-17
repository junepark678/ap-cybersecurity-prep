/**
 * The divider arithmetic of the split layout (DEC-39), kept apart from the component so it can be tested without a
 * DOM. A ratio is the left pane's share of the width beside the divider: 0.5 is equal halves (DEC-38), and the
 * student can move it from 0.3 to 0.7. The engine stores the same number as the `dividerRatio` preference, with null
 * for the initial position.
 */
export const SPLIT_RATIO = { min: 0.3, max: 0.7, initial: 0.5, step: 0.05 } as const;

/** Four decimal places: enough for a pixel at any window width, and free of floating-point residue after steps. */
const round = (ratio: number) => Math.round(ratio * 10_000) / 10_000;

/** A ratio inside the decided range, rounded; anything that is not a finite number gives the initial position. */
export function clampRatio(ratio: number): number {
  if (!Number.isFinite(ratio)) return SPLIT_RATIO.initial;
  return round(Math.min(SPLIT_RATIO.max, Math.max(SPLIT_RATIO.min, ratio)));
}

/** The ratio a stored preference stands for: null (never moved) is the initial position. */
export const ratioOf = (stored: number | null | undefined): number => (stored === null || stored === undefined ? SPLIT_RATIO.initial : clampRatio(stored));

/** The left share as a whole percentage, as the divider reports it to assistive technology. */
export const percentOf = (ratio: number): number => Math.round(clampRatio(ratio) * 100);

/**
 * Where a key moves the focused divider (DEC-39), or null when the key does not move it: Left and Right move five
 * percentage points, Home and End reach the limits, and Enter resets to equal halves.
 */
export function keyRatio(key: string, ratio: number): number | null {
  switch (key) {
    case 'ArrowLeft': return clampRatio(ratio - SPLIT_RATIO.step);
    case 'ArrowRight': return clampRatio(ratio + SPLIT_RATIO.step);
    case 'Home': return SPLIT_RATIO.min;
    case 'End': return SPLIT_RATIO.max;
    case 'Enter': case 'NumpadEnter': return SPLIT_RATIO.initial;
    default: return null;
  }
}

/**
 * The ratio that puts the divider's centre under the pointer: `pointerX` and `left` in the same coordinates, `width`
 * the whole split and `divider` the divider's own width, which neither pane gets.
 */
export function pointerRatio(pointerX: number, left: number, width: number, divider: number): number {
  const room = width - divider;
  if (!(room > 0)) return SPLIT_RATIO.initial;
  return clampRatio((pointerX - left - divider / 2) / room);
}
