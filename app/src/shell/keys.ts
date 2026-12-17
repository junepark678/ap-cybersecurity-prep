import { useEffect, useRef } from 'preact/hooks';

/**
 * The shell's keyboard dispatcher (ADR 0001 section 12; ADR 0002 section 5). It listens once, in the capture phase,
 * and runs the shortcut whose chord matches exactly. #88 registers the line reader (UI-KEY-11); B2.6 (#87) adds the
 * rest of the table of the flow spec, section 8, to the same list and builds the shortcut help from it.
 *
 * Rules, from ADR 0002 section 5 and DEC-64:
 * - Exact modifiers. Linux and Windows use the Windows column (Ctrl); Mac uses its own (Cmd).
 * - A letter matches by `key`; where the layout gives no ASCII character for it, by physical `code`.
 * - Nothing runs during IME composition, with AltGraph held, behind a modal dialog, or (unless the shortcut says
 *   so) from a typing field, where native editing wins. A key that runs nothing is left alone: its default is
 *   prevented only when a shortcut handles it. Zoom keys are never handled, so the host zooms (DEC-02).
 * - The fallback for every shortcut: Control + comma on any platform, released, then one unmodified key matched by
 *   physical code. The prefix keeps selection, caret and focus. Escape, focus loss (focus moving to another element
 *   or leaving the window) or a change of screen cancels it; a second key that names no available shortcut is
 *   consumed and does nothing. The second key is consumed until it is released, its repeats included.
 */
export type Platform = 'mac' | 'standard';

type NavigatorLike = { platform?: string; userAgentData?: { platform?: string } };

/** Mac gets the Mac column of the shortcut table; every other platform, Linux included, the Windows column. */
export function platformOf(navigator: NavigatorLike): Platform {
  const name = navigator.userAgentData?.platform || navigator.platform || '';
  return /^(mac|iphone|ipad|ipod)/i.test(name) ? 'mac' : 'standard';
}

export type Chord = {
  /** The character, lower case, as `event.key` reports it on a layout that has it. */
  key: string;
  /** The physical key, as `event.code` reports it. */
  code: string;
  ctrl?: boolean;
  alt?: boolean;
  shift?: boolean;
  meta?: boolean;
};

export interface Shortcut {
  /** The requirement that defines it, for the help list and the tests: `UI-KEY-11`. */
  id: string;
  standard: Chord;
  mac: Chord;
  /** The physical key that follows the Control + comma prefix (DEC-64 fallbacks). */
  fallback: string;
  /** Run from a typing field too. Off by default: native editing wins there (DEC-64). */
  inEditable?: boolean;
  /** Whether the shortcut means anything on the current screen; when not, its keys pass through untouched. */
  available(): boolean;
  run(): void;
}

/** What the dispatcher reads from a keydown; a real `KeyboardEvent` satisfies it. */
export interface KeyEventLike {
  key: string;
  code: string;
  ctrlKey: boolean;
  altKey: boolean;
  shiftKey: boolean;
  metaKey: boolean;
  repeat?: boolean;
  isComposing?: boolean;
  keyCode?: number;
  target: EventTarget | null;
  getModifierState?(key: string): boolean;
  preventDefault(): void;
  stopPropagation(): void;
}

export interface KeyEnvironment {
  platform: Platform;
  /** A modal dialog is open (`aria-modal="true"`): nothing behind it may act. */
  modalOpen(): boolean;
  /** The key went to a typing field. */
  editable(target: EventTarget | null): boolean;
}

/** The prefix of every fallback sequence: Control + comma on every platform, by physical key (DEC-64). */
export const PREFIX_CODE = 'Comma';
const isPrefix = (event: KeyEventLike) => event.code === PREFIX_CODE && event.ctrlKey && !event.altKey && !event.shiftKey && !event.metaKey;
const MODIFIER_KEYS = new Set(['Control', 'Shift', 'Alt', 'Meta', 'AltGraph', 'CapsLock', 'Fn', 'OS', 'Hyper', 'Super']);
const printable = (key: string) => key.length === 1 && key >= ' ' && key <= '~';

export function matches(event: KeyEventLike, chord: Chord): boolean {
  if (event.ctrlKey !== !!chord.ctrl || event.altKey !== !!chord.alt || event.shiftKey !== !!chord.shift || event.metaKey !== !!chord.meta) return false;
  return printable(event.key) ? event.key.toLowerCase() === chord.key : event.code === chord.code;
}

const consume = (event: KeyEventLike) => { event.preventDefault(); event.stopPropagation(); };

/**
 * A dispatcher over a live list of shortcuts. `keydown` returns whether it handled the event (and then has prevented
 * its default and stopped it); `keyup` does the same for the release of a key it consumed; `cancel` drops an armed
 * prefix, and `release` also forgets a held second key (focus left the window, so its release may never arrive).
 *
 * The key that follows the prefix is consumed as a physical key: its press, every repeat while it is held, and its
 * release, so a held Escape, Enter or Space never reaches a control, a panel or the line reader after the first press
 * was taken as the second key.
 */
export function createKeyDispatcher(shortcuts: () => readonly Shortcut[], environment: KeyEnvironment) {
  let armed = false;
  // A second fallback may start before the previous key is released.
  const held = new Set<string>();
  const runnable = (shortcut: Shortcut, target: EventTarget | null) =>
    (shortcut.inEditable || !environment.editable(target)) && shortcut.available();
  return {
    get armed() { return armed; },
    isHeld(code: string) { return held.has(code); },
    cancel() { armed = false; },
    release() { armed = false; held.clear(); },
    keyup(event: KeyEventLike): boolean {
      if (!held.delete(event.code)) return false;
      consume(event);
      return true;
    },
    keydown(event: KeyEventLike): boolean {
      // A fresh keydown proves a release occurred even if its keyup was lost.
      if (!event.repeat) held.delete(event.code);
      if (held.has(event.code)) {
        consume(event);
        return true;
      }
      if (event.isComposing || event.keyCode === 229 || event.getModifierState?.('AltGraph')) return false;
      if (environment.modalOpen()) { armed = false; return false; }
      if (armed) {
        if (MODIFIER_KEYS.has(event.key)) return false;
        if (event.repeat && event.code === PREFIX_CODE) {
          consume(event);
          return true;
        }
        armed = false;
        if (event.code) held.add(event.code);
        consume(event);
        const plain = !event.ctrlKey && !event.altKey && !event.shiftKey && !event.metaKey;
        const shortcut = plain ? shortcuts().find(item => item.fallback === event.code) : undefined;
        if (shortcut && !event.repeat && runnable(shortcut, event.target)) shortcut.run();
        return true;
      }
      if (isPrefix(event)) {
        consume(event);
        if (!event.repeat) armed = true;
        return true;
      }
      const shortcut = shortcuts().find(item => matches(event, item[environment.platform]));
      if (!shortcut || !runnable(shortcut, event.target)) return false;
      consume(event);
      if (!event.repeat) shortcut.run();
      return true;
    },
  };
}

/** Typing fields: text inputs, text areas, selects and editable content. Buttons, radios and checkboxes are not. */
export function isEditable(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  if (target.isContentEditable || target instanceof HTMLTextAreaElement || target instanceof HTMLSelectElement) return true;
  return target instanceof HTMLInputElement && !['button', 'checkbox', 'radio', 'range', 'color', 'file', 'image', 'reset', 'submit'].includes(target.type);
}

/**
 * Installs the dispatcher for as long as the calling component is mounted. It listens on the window in the capture
 * phase, the first place a key press reaches, so a key it consumes (a shortcut it runs, the prefix, or the key after
 * the prefix) reaches no other listener: Escape after the prefix cancels the prefix and does not also close the
 * directions panel or the navigator, and no other chord acts as the prefix's second key. A key it does not handle
 * goes on untouched. `shortcuts` is read at each key press, so it may close over fresh state; `screen` names the
 * current screen, and a change of it cancels an armed prefix (DEC-64).
 */
export function useShortcuts(shortcuts: readonly Shortcut[], screen: string): void {
  const latest = useRef(shortcuts);
  latest.current = shortcuts;
  const dispatcher = useRef<ReturnType<typeof createKeyDispatcher> | null>(null);
  useEffect(() => {
    const keys = createKeyDispatcher(() => latest.current, {
      platform: platformOf(navigator as NavigatorLike),
      modalOpen: () => document.querySelector('[aria-modal="true"]') !== null,
      editable: isEditable,
    });
    dispatcher.current = keys;
    const onKeyDown = (event: KeyboardEvent) => {
      // The response editor already owns the prefix for its field and toolbar (DEC-64). Let it preserve the
      // selection and handle its own second key, including a request to focus the toolbar.
      if (isPrefix(event) && event.target instanceof Element && event.target.closest('.ResponseEditor')) return;
      keys.keydown(event);
    };
    const onKeyUp = (event: KeyboardEvent) => { keys.keyup(event); };
    const onBlur = () => keys.release();
    // DEC-64: focus loss cancels, inside the window too: focus moving to another control (a click on Directions,
    // a panel taking focus) drops the armed prefix, so the next key acts where focus now is.
    const onFocusMove = () => keys.cancel();
    window.addEventListener('keydown', onKeyDown, true);
    window.addEventListener('keyup', onKeyUp, true);
    window.addEventListener('blur', onBlur);
    document.addEventListener('focusin', onFocusMove, true);
    document.addEventListener('focusout', onFocusMove, true);
    return () => {
      window.removeEventListener('keydown', onKeyDown, true);
      window.removeEventListener('keyup', onKeyUp, true);
      window.removeEventListener('blur', onBlur);
      document.removeEventListener('focusin', onFocusMove, true);
      document.removeEventListener('focusout', onFocusMove, true);
      dispatcher.current = null;
    };
  }, []);
  useEffect(() => { dispatcher.current?.cancel(); }, [screen]);
}
