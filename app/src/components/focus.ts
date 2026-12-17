/** Elements that take keyboard focus inside `root`, in document order (a disabled-looking aria-disabled control stays in). */
export function focusables(root: HTMLElement): HTMLElement[] {
  const selector = 'button:not([disabled]), [href], input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"]), [contenteditable="true"]';
  return Array.from(root.querySelectorAll<HTMLElement>(selector)).filter(element => !element.hidden && element.getClientRects().length > 0);
}

/**
 * Typing fields whose native editing wins over app shortcuts (DEC-64: "Native editing wins in typing fields") and
 * over the shell's context-menu suppression (ADR 0002 section 3): the response boxes, which carry
 * `data-native-context-menu="true"` (B3.5), and ordinary form fields. Shortcut dispatchers that would otherwise
 * consume a key (annotate, the line reader's arrows, #85 and #88) test the event target with `inNativeEditing`.
 */
export const NATIVE_EDITING = '[data-native-context-menu="true"], input, textarea, select, [contenteditable="true"]';
export const inNativeEditing = (target: EventTarget | null): boolean =>
  !!target && typeof (target as Element).closest === 'function' && !!(target as Element).closest(NATIVE_EDITING);
/** Only a response box keeps the webview's own context menu; the shell suppresses it everywhere else in a sitting. */
export const allowsNativeContextMenu = (target: EventTarget | null): boolean =>
  !!target && typeof (target as Element).closest === 'function' && !!(target as Element).closest('[data-native-context-menu="true"]');

/** Keyboard names by key and, where an engine reports the key as Unidentified, by physical code (ADR 0002 section 5). */
export const isKey = (event: KeyboardEvent, name: 'Escape' | 'Tab' | 'ArrowDown' | 'ArrowUp' | 'ArrowLeft' | 'ArrowRight' | 'Home' | 'End'): boolean =>
  event.key === name || event.code === name;
