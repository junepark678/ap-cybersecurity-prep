import { useLayoutEffect, useRef } from 'preact/hooks';
import { EDITOR_COMMAND_EVENT, EDITOR_SCOPE_ATTRIBUTE } from '../components';
import { EDITOR_SHORTCUT_EVENT } from '../editor';
import { KEY_ACTIONS, type KeyAction, type KeyActionId } from './hooks/keymap.generated';

/**
 * The shell's one keyboard dispatcher (ADR 0001 section 12; ADR 0002 section 5; #87). It listens once, in the capture
 * phase, and runs the shortcut whose chord matches exactly. Every binding comes from the generated keymap
 * (`hooks/keymap.generated.ts`, made from the flow spec's section 8 table and DEC-64 by `scripts/keymap.mjs`); a screen
 * supplies only what each action does and when it is available.
 *
 * Rules, from ADR 0002 section 5 and DEC-64:
 * - Exact modifiers. Linux and Windows use the Windows column (Ctrl); Mac uses its own (Cmd).
 * - A letter matches by `key` where the layout gives an ASCII letter, otherwise by physical `code`; digits, function
 *   keys and punctuation always match by `code`, because Shift or Option changes their glyph, and a key reported as
 *   `Unidentified` (WebKitGTK under injected input) matches by `code` too.
 * - Composition, dead keys and AltGraph belong to text input. A modal dialog owns its own shortcuts exclusively.
 * - In a typing field native editing wins: a shortcut runs there only when it opts in (`inEditable`) and its chord
 *   cannot type or edit text: a function key, or Ctrl or Cmd held together with Alt, Option or the other of the two.
 *   Letter chords with one modifier (Ctrl+H, Ctrl+L, Alt+P, Cmd+Shift+V, Ctrl+Shift+1) and unmodified keys never act
 *   in a field. The editor handles its own commands (UI-KEY-14 to UI-KEY-18, DEC-63) and reports the physical
 *   key so the same repeat guard works across focus changes.
 * - A key that runs nothing is left alone: its default is prevented only when a shortcut handles it. Zoom keys are never
 *   handled, so the host zooms (DEC-02).
 * - A held chord runs once: its repeats are consumed and do nothing.
 * - The fallback for every shortcut: Control + comma on any platform, released, then one unmodified key matched by
 *   physical code. The prefix keeps selection, caret and focus. Escape, focus loss (focus moving to another element
 *   or leaving the window) or a change of screen cancels it; a second key that names no available shortcut is
 *   consumed and does nothing. The second key is consumed until it is released, its repeats included. A second key
 *   that names a response-editor function goes to the editor that holds focus, and to no other (DEC-64).
 */
export type Platform = 'mac' | 'standard';

type NavigatorLike = { platform?: string; userAgentData?: { platform?: string } };

/** Mac gets the Mac column of the shortcut table; every other platform, Linux included, the Windows column. */
export function platformOf(navigator: NavigatorLike): Platform {
  const name = navigator.userAgentData?.platform || navigator.platform || '';
  return /^(mac|iphone|ipad|ipod)/i.test(name) ? 'mac' : 'standard';
}

export type Chord = {
  /** The physical key, as `event.code` reports it. */
  code: string;
  /** The character, lower case, as `event.key` reports it on a layout that has it; derived from `code` when omitted. */
  key?: string;
  ctrl?: boolean;
  alt?: boolean;
  shift?: boolean;
  meta?: boolean;
};

export interface Shortcut {
  /** The action, for the tests and the help list: `lineReader`. */
  id: string;
  /** The requirement that defines it: `UI-KEY-11`. */
  requirement?: string;
  standard: Chord | readonly Chord[];
  mac: Chord | readonly Chord[];
  /** The physical key that follows the Control + comma prefix (DEC-64 fallbacks). */
  fallback: string | null;
  /** May run from a typing field, by a chord that cannot type (see above) or by its fallback. Off by default. */
  inEditable?: boolean;
  /** The `data-key-scope` of a modal dialog that owns this shortcut: it runs while that dialog is open (DEC-17). */
  modalScope?: string;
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
  /** The open modal dialog's `data-key-scope`, if it declares one. */
  modalScope?(): string | null;
  /** The key went to a typing field. */
  editable(target: EventTarget | null): boolean;
  /**
   * Hands a fallback's second key to the response editor that holds `target` (DEC-64: editor sequences go only to the
   * active editor). Returns whether an editor took it.
   */
  editorFallback?(target: EventTarget | null, code: string): boolean;
}

/** The prefix of every fallback sequence: Control + comma on every platform, by physical key (DEC-64). */
export const PREFIX_CODE = 'Comma';
const isPrefix = (event: KeyEventLike) => event.code === PREFIX_CODE && event.ctrlKey && !event.altKey && !event.shiftKey && !event.metaKey;
const MODIFIER_KEYS = new Set(['Control', 'Shift', 'Alt', 'Meta', 'AltGraph', 'CapsLock', 'Fn', 'OS', 'Hyper', 'Super']);
const printable = (key: string) => key.length === 1 && key >= ' ' && key <= '~';
const chordsOf = (value: Chord | readonly Chord[]): readonly Chord[] => (Array.isArray(value) ? value : [value as Chord]);

/** The character a chord's key types on a US layout, lower case: `KeyL` → `l`, `Digit1` → `1`; null for other keys. */
function letterOf(chord: Chord): string | null {
  if (chord.key) return chord.key;
  const match = /^(?:Key([A-Z])|Digit(\d))$/.exec(chord.code);
  return match ? (match[1] ?? match[2]).toLowerCase() : null;
}

export function matches(event: KeyEventLike, chord: Chord): boolean {
  if (event.ctrlKey !== !!chord.ctrl || event.altKey !== !!chord.alt || event.shiftKey !== !!chord.shift || event.metaKey !== !!chord.meta) return false;
  const letter = letterOf(chord);
  if (event.getModifierState?.('AltGraph') || event.key === 'Dead') return false;
  // Letters follow the layout; everything else, and a key the engine cannot name, is the physical key.
  if (/^Key[A-Z]$/.test(chord.code) && printable(event.key) && /^[a-z]$/i.test(event.key)) return event.key.toLowerCase() === letter;
  return event.code === chord.code;
}

/** A chord that cannot type or edit text in a field: a function key, or Ctrl or Cmd with Alt, Option or each other. */
export function typingSafe(chord: Chord): boolean {
  if (/^F\d{1,2}$/.test(chord.code)) return true;
  return (!!chord.ctrl || !!chord.meta) && (!!chord.alt || (!!chord.ctrl && !!chord.meta));
}

const consume = (event: KeyEventLike) => { event.preventDefault(); event.stopPropagation(); };

/**
 * A dispatcher over a live list of shortcuts. `keydown` returns whether it handled the event (and then has prevented
 * its default and stopped it); `keyup` does the same for the release of a key it consumed. Losing focus cancels
 * the prefix but does not prove a key was released. Only keyup or a fresh press of that key does.
 *
 * The key that follows the prefix is consumed as a physical key: its press, every repeat while it is held, and its
 * release, so a held Escape, Enter or Space never reaches a control, a panel or the line reader after the first press
 * was taken as the second key.
 */
export function createKeyDispatcher(shortcuts: () => readonly Shortcut[], environment: KeyEnvironment) {
  let armed = false;
  // A second fallback may start before the previous key is released.
  const held = new Set<string>();
  const hold = (code: string) => { if (code) held.add(code); };
  /** The shortcuts that may act now: under a modal, only the ones it owns. */
  const inScope = () => {
    if (!environment.modalOpen()) return shortcuts();
    const scope = environment.modalScope?.() ?? null;
    return scope === null ? [] : shortcuts().filter(item => item.modalScope === scope);
  };
  const runnable = (shortcut: Shortcut, target: EventTarget | null, chord: Chord | null) =>
    (!environment.editable(target) || (!!shortcut.inEditable && (chord === null || typingSafe(chord)))) && shortcut.available();
  return {
    get armed() { return armed; },
    isHeld(code: string) { return held.has(code); },
    hold,
    cancel() { armed = false; },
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
      if (event.isComposing || event.keyCode === 229) return false;
      if (event.getModifierState?.('AltGraph') || event.key === 'Dead') return false;
      const scoped = inScope();
      if (environment.modalOpen() && !scoped.length) { armed = false; return false; }
      if (armed) {
        if (MODIFIER_KEYS.has(event.key)) return false;
        if (event.repeat && event.code === PREFIX_CODE) {
          consume(event);
          return true;
        }
        armed = false;
        hold(event.code);
        consume(event);
        const plain = !event.ctrlKey && !event.altKey && !event.shiftKey && !event.metaKey;
        if (!plain || event.repeat) return true;
        const shortcut = scoped.find(item => item.fallback === event.code);
        if (shortcut) {
          if (runnable(shortcut, event.target, null)) shortcut.run();
        } else if (!environment.modalOpen()) {
          environment.editorFallback?.(event.target, event.code);
        }
        return true;
      }
      if (isPrefix(event)) {
        hold(event.code);
        consume(event);
        if (!event.repeat) armed = true;
        return true;
      }
      for (const shortcut of scoped) {
        const chord = chordsOf(shortcut[environment.platform]).find(item => matches(event, item));
        if (!chord) continue;
        if (!runnable(shortcut, event.target, chord)) return false;
        // Modifier release can turn the next repeat into ordinary text in a newly focused field.
        hold(event.code);
        consume(event);
        if (!event.repeat) shortcut.run();
        return true;
      }
      return false;
    },
  };
}

/** Typing fields: text inputs, text areas, selects and editable content. Buttons, radios and checkboxes are not. */
export function isEditable(target: EventTarget | null): boolean {
  if (!(target instanceof HTMLElement)) return false;
  if (target.isContentEditable || target instanceof HTMLTextAreaElement || target instanceof HTMLSelectElement) return true;
  return target instanceof HTMLInputElement && !['button', 'checkbox', 'radio', 'range', 'color', 'file', 'image', 'reset', 'submit'].includes(target.type);
}

const BY_ID = new Map(KEY_ACTIONS.map(action => [action.id, action]));

/** The generated binding of `id`; throws for an id the keymap does not have, which the type already rules out. */
export function keyAction(id: KeyActionId): KeyAction {
  const action = BY_ID.get(id);
  if (!action) throw new Error(`No key action ${id}`);
  return action;
}

/** What a screen supplies for one shell action of the keymap: when it means something, and what it does. */
export interface ActionHandler {
  available(): boolean;
  run(): void;
  inEditable?: boolean;
  modalScope?: string;
}

/** A shortcut whose chords and fallback are the generated keymap's for `id` (#87). */
export function bindAction(id: KeyActionId, handler: ActionHandler): Shortcut {
  const action = keyAction(id);
  if (action.owner !== 'shell') throw new Error(`${id} belongs to the ${action.owner}, not the shell's dispatcher`);
  return { id, requirement: action.requirement, standard: action.standard, mac: action.mac, fallback: action.fallback, ...handler };
}

/** The editor-owned function a fallback's second key names (DEC-64), or null. */
export function editorFallbackAction(code: string): KeyActionId | null {
  return KEY_ACTIONS.find(action => action.owner === 'editor' && action.fallback === code)?.id ?? null;
}

/** Sends an editor fallback to the response editor holding `target`, as the editor's command event. */
export function deliverEditorFallback(target: EventTarget | null, code: string): boolean {
  const action = editorFallbackAction(code);
  if (!action || !(target instanceof Element)) return false;
  const editor = target.closest(`[${EDITOR_SCOPE_ATTRIBUTE}]`);
  if (!editor) return false;
  editor.dispatchEvent(new CustomEvent(EDITOR_COMMAND_EVENT, { detail: action }));
  return true;
}

/** The open modal dialog, which is what the dispatcher must not act behind. */
const openModal = () => document.querySelector<HTMLElement>('[aria-modal="true"]');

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
  useLayoutEffect(() => {
    const keys = createKeyDispatcher(() => latest.current, {
      platform: platformOf(navigator as NavigatorLike),
      modalOpen: () => openModal() !== null,
      modalScope: () => openModal()?.getAttribute('data-key-scope') ?? null,
      editable: isEditable,
      editorFallback: deliverEditorFallback,
    });
    dispatcher.current = keys;
    const onKeyDown = (event: KeyboardEvent) => { keys.keydown(event); };
    const onKeyUp = (event: KeyboardEvent) => { keys.keyup(event); };
    // The editor owns the initial command. Its physical key can repeat in a different box or control.
    const onEditorShortcut = (event: Event) => keys.hold((event as CustomEvent<string>).detail);
    // DEC-64: focus loss cancels, inside the window too: focus moving to another control (a click on Directions,
    // a panel taking focus) drops the armed prefix, so the next key acts where focus now is.
    const onFocusMove = () => keys.cancel();
    window.addEventListener('keydown', onKeyDown, true);
    window.addEventListener('keyup', onKeyUp, true);
    window.addEventListener(EDITOR_SHORTCUT_EVENT, onEditorShortcut);
    window.addEventListener('blur', onFocusMove);
    document.addEventListener('focusin', onFocusMove, true);
    document.addEventListener('focusout', onFocusMove, true);
    return () => {
      window.removeEventListener('keydown', onKeyDown, true);
      window.removeEventListener('keyup', onKeyUp, true);
      window.removeEventListener(EDITOR_SHORTCUT_EVENT, onEditorShortcut);
      window.removeEventListener('blur', onFocusMove);
      document.removeEventListener('focusin', onFocusMove, true);
      document.removeEventListener('focusout', onFocusMove, true);
      dispatcher.current = null;
    };
  }, []);
  // Cancel during the transition. A post-paint effect could cancel a new prefix typed at the destination.
  useLayoutEffect(() => { dispatcher.current?.cancel(); }, [screen]);
}
