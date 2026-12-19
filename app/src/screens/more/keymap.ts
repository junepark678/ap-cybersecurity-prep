import type { text } from '../../text/catalogue';

/**
 * One row of More → Shortcuts (UI-MORE-07, DEC-64): the action's catalogue label, its primary chords on Windows and
 * Linux (Linux follows Windows) and on Mac, and the second key of the Control + comma fallback. Chords are key names,
 * not prose. This is a static copy of the platform table in specs/ui/flow-tools-section-2.md section 8 and the
 * fallback table of DEC-64 until B2.6 (#87) supplies the live keymap; Pause, Calculator, Reference and fifth-choice
 * bindings are left out (DEC-64), and choices run A to D (DEC-33).
 */
export type ShortcutRow = {
  /** The requirement the binding comes from. */
  id: string;
  action: keyof typeof text;
  windows: string;
  mac: string;
  /** The key pressed after Control + comma; null where the host owns the keys (zoom, DEC-02). */
  fallback: string | null;
};

export const SHORTCUTS: readonly ShortcutRow[] = [
  { id: 'UI-KEY-01', action: 'shortcutBackNext', windows: 'Ctrl+Alt+B / Ctrl+Alt+X', mac: 'Cmd+Ctrl+B / Cmd+Ctrl+X', fallback: 'B / X' },
  { id: 'UI-KEY-02', action: 'shortcutRegions', windows: 'F6 / Shift+F6', mac: 'F6 / Shift+F6', fallback: '] / [' },
  { id: 'UI-KEY-03', action: 'shortcutQuestionMenu', windows: 'Ctrl+Alt+G', mac: 'Cmd+Ctrl+G', fallback: 'G' },
  { id: 'UI-KEY-04', action: 'shortcutDirections', windows: 'Ctrl+Alt+Shift+D', mac: 'Cmd+Ctrl+Shift+D', fallback: 'D' },
  { id: 'UI-KEY-05', action: 'shortcutTimer', windows: 'Ctrl+Alt+T', mac: 'Cmd+Opt+T', fallback: 'T' },
  { id: 'UI-KEY-06', action: 'shortcutMark', windows: 'Ctrl+Alt+V / Alt+P', mac: 'Cmd+Shift+V', fallback: 'V' },
  { id: 'UI-KEY-07', action: 'shortcutAnnotate', windows: 'Ctrl+H', mac: 'Ctrl+H', fallback: 'H' },
  { id: 'UI-KEY-08', action: 'shortcutEliminator', windows: 'Ctrl+Alt+O', mac: 'Cmd+Ctrl+O', fallback: 'O' },
  { id: 'UI-KEY-09', action: 'shortcutEliminate', windows: 'Ctrl+Alt+1–4', mac: 'Cmd+Opt+1–4', fallback: '6–9' },
  { id: 'UI-KEY-10', action: 'shortcutSelect', windows: 'Ctrl+Shift+1–4', mac: 'Cmd+Ctrl+1–4', fallback: '1–4' },
  { id: 'UI-KEY-11', action: 'shortcutLineReader', windows: 'Ctrl+L', mac: 'Cmd+L', fallback: 'L' },
  { id: 'UI-KEY-12', action: 'shortcutZoom', windows: 'Ctrl+Plus / Ctrl+Minus / Ctrl+0', mac: 'Cmd+Plus / Cmd+Minus / Cmd+0', fallback: null },
  { id: 'UI-KEY-13', action: 'shortcutListHelp', windows: 'F1 / Ctrl+Alt+H', mac: 'F1 / Cmd+Ctrl+H', fallback: '/ / F' },
  { id: 'UI-KEY-14', action: 'shortcutFormat', windows: 'Ctrl+B / Ctrl+I / Ctrl+U', mac: 'Cmd+B / Cmd+I / Cmd+U', fallback: 'R / I / U' },
  { id: 'UI-KEY-15', action: 'shortcutScript', windows: 'Ctrl+Shift+Plus / Ctrl+Shift+Minus', mac: 'Cmd+Shift+Plus / Cmd+Shift+Minus', fallback: 'P / S' },
  { id: 'UI-KEY-16', action: 'shortcutUndo', windows: 'Ctrl+Z / Ctrl+Y', mac: 'Cmd+Z / Cmd+Shift+Z', fallback: 'Z / Y' },
  { id: 'UI-KEY-17', action: 'shortcutSymbols', windows: 'Ctrl+Shift+/', mac: 'Cmd+Shift+/', fallback: 'J' },
  { id: 'UI-KEY-18', action: 'shortcutToolbar', windows: 'Alt+F10', mac: 'Opt+F10', fallback: 'K' },
  { id: 'UI-KEY-21', action: 'shortcutClipboard', windows: 'Ctrl+X / Ctrl+C / Ctrl+V', mac: 'Cmd+X / Cmd+C / Cmd+V', fallback: 'A / C / W' },
];

/** The column for the system in use (UI-MORE-07): Mac, or Windows for everything else (DEC-64: Linux follows Windows). */
export function platformOf(platform: string): 'mac' | 'windows' {
  return /Mac|iPhone|iPad/i.test(platform) ? 'mac' : 'windows';
}
