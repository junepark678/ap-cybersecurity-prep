import { useState } from 'preact/hooks';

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

/**
 * WebKit can drop :focus-visible when native arrow navigation focuses another radio. Remember that input
 * on the fieldset until a pointer press (including on a label), leaving selection and focus to the browser.
 */
export function useRadioFocus() {
  const [arrows, setArrows] = useState(false);
  return {
    'data-radio-arrows': arrows || undefined,
    onKeyDown(event: KeyboardEvent) {
      if (isKey(event, 'ArrowLeft') || isKey(event, 'ArrowRight') || isKey(event, 'ArrowUp') || isKey(event, 'ArrowDown')) setArrows(true);
    },
    onPointerDown() { setArrows(false); },
  };
}

/**
 * The frame's focus regions (UI-KEY-02, UI-FOCUS-03): the attribute F6 and Shift+F6 cycle through, and the region
 * names. The header, content band and footer carry it, and so does the annotation sheet, which covers the footer, the
 * calculator panel docked beside the content band where a module allows one (#347), and the reference sheet's panel
 * where a module allows that (#377).
 */
export const REGION_ATTRIBUTE = 'data-region';
export const REGIONS = {
  header: 'header', content: 'content', footer: 'footer', sheet: 'sheet', calculator: 'calculator', reference: 'reference'
} as const;
export const region = (name: keyof typeof REGIONS) => ({ [REGION_ATTRIBUTE]: REGIONS[name] });
