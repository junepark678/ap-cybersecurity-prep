import type { Engine, EngineState } from '../engine';
import { bindAction, type Shortcut } from './keys';

/**
 * The line reader's switch (UI-LNR-01, DEC-53). It is the attempt's `lineReader` preference: off when the attempt
 * starts, kept through navigation, review and the change of section, saved with the attempt so a reload finds it
 * again, and never shared with another sitting. The engine accepts it wherever the header is live.
 */
export function lineReaderSwitchable(state: Readonly<EngineState>): boolean {
  return !!state.attempt && !state.readOnly && (state.phase.kind === 'question' || state.phase.kind === 'review');
}

/** The mask is drawn only on the working screens, S3 and S8 (DEC-53), and only while the switch is on. */
export function lineReaderShown(state: Readonly<EngineState>): boolean {
  return !!state.attempt?.prefs.lineReader && state.phase.kind === 'question';
}

/**
 * Turns the switch over for the shortcut. The Assistive Technology panel's switch (DEC-16, #86) sets the same
 * preference.
 */
export function toggleLineReader(engine: Engine): void {
  const state = engine.getState();
  if (!lineReaderSwitchable(state)) return;
  engine.dispatch({ type: 'setPref', key: 'lineReader', value: !state.attempt!.prefs.lineReader });
}

/**
 * UI-KEY-11: Ctrl+L, Cmd+L on Mac; the DEC-64 fallback is Control + comma, then L. The chords come from the generated
 * keymap (#87). `live` lets the sitting screen withhold it while its frame is not live (the time-up hand-off).
 */
export function lineReaderShortcut(engine: Engine, live: () => boolean = () => true): Shortcut {
  return bindAction('lineReader', {
    available: () => live() && lineReaderSwitchable(engine.getState()),
    run: () => toggleLineReader(engine),
  });
}
