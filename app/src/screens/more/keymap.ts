import { KEY_ACTIONS, KEY_ROWS, TAKEN_CHORDS, type KeyRow, type TakenChord } from '../../shell/hooks/keymap.generated';

const PUNCTUATION: Record<string, string> = { BracketRight: ']', BracketLeft: '[', Slash: '/' };
/** How a fallback's physical key is shown: `KeyT` → `T`, `Digit6` → `6`, `BracketRight` → `]`. */
export const keyLabel = (code: string): string => PUNCTUATION[code] ?? code.replace(/^(Key|Digit)/, '');

/** The keys pressed after Control + comma for a kept chord's actions ("T", "] or ["), by the generated keymap. */
export function takenFallback(item: TakenChord, or: string): string {
  const codes = (item.actions ?? []).map(id => KEY_ACTIONS.find(action => action.id === id)?.fallback).filter((code): code is string => !!code);
  return codes.map(keyLabel).join(` ${or} `);
}

/**
 * More → Shortcuts (UI-MORE-07, DEC-64) renders from the same generated keymap the shell's dispatcher binds (#87), so
 * the list cannot drift from the keys that work: one row per spec row, with the action's catalogue label, its primary
 * chords on Windows and Linux (Linux follows Windows) and on Mac, and the second key of the Control + comma fallback.
 * Pause, Calculator, Reference and fifth-choice bindings are left out (DEC-64), and choices run A to D (DEC-33).
 */
export type ShortcutRow = KeyRow;
export const SHORTCUTS: readonly ShortcutRow[] = KEY_ROWS;

/** The chords a system may keep from every app (ADR 0002 section 5), which the list names with their fallbacks. */
export const TAKEN: readonly TakenChord[] = TAKEN_CHORDS;

/** The column for the system in use (UI-MORE-07): Mac, or Windows for everything else (DEC-64: Linux follows Windows). */
export function platformOf(platform: string): 'mac' | 'windows' {
  return /Mac|iPhone|iPad/i.test(platform) ? 'mac' : 'windows';
}
