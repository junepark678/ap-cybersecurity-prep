/** Elements that take keyboard focus inside `root`, in document order (a disabled-looking aria-disabled control stays in). */
export function focusables(root: HTMLElement): HTMLElement[] {
  const selector = 'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"]), [contenteditable="true"]';
  return Array.from(root.querySelectorAll<HTMLElement>(selector)).filter(element => !element.hidden && element.getClientRects().length > 0);
}

/** Keyboard names by key and, where an engine reports the key as Unidentified, by physical code (ADR 0002 section 5). */
export const isKey = (event: KeyboardEvent, name: 'Escape' | 'Tab' | 'ArrowDown' | 'ArrowUp' | 'ArrowLeft' | 'ArrowRight' | 'Home' | 'End'): boolean =>
  event.key === name || event.code === name;

/**
 * The frame's focus regions (UI-KEY-02, UI-FOCUS-03): the attribute F6 and Shift+F6 cycle through, and the region
 * names. The header, content band and footer carry it, and so does the annotation sheet, which covers the footer.
 */
export const REGION_ATTRIBUTE = 'data-region';
export const REGIONS = { header: 'header', content: 'content', footer: 'footer', sheet: 'sheet' } as const;
export const region = (name: keyof typeof REGIONS) => ({ [REGION_ATTRIBUTE]: REGIONS[name] });
