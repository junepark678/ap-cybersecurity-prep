import type { Command, SectionState } from '../../engine';

/** ADR 0001 section 6 and DEC-24: the five-minute state begins when 300 whole seconds or fewer remain. */
export const WARNING_SECONDS = 300;
/** UI-TIMER-20: how long the time-up hand-off holds the ended screen before the next phase draws (our design). */
// Leave time for Skip Break to appear while the countdown still reads 10:00 (DEC-26).
export const TIME_UP_MS = { I: 600, II: 1500 } as const;

/**
 * What the section timer shows (#82), read from the engine's section state alone. The engine owns every fact here:
 * the deadline, the rounded seconds, the hidden flag, whether the five-minute mark was reached and whether its notice
 * was dismissed. The view only combines them.
 */
export interface TimerModel {
  /** The engine's whole seconds left, already rounded up and floored at zero (DEC-22). */
  remainingSeconds: number;
  /** DEC-23: the digits are replaced by our timer icon and the pill reads Show. Never true in the warning state. */
  hidden: boolean;
  /** DEC-24: 5:00 or less; red digits that cannot be hidden, and a disabled Hide pill. */
  warning: boolean;
  /** DEC-24: the once-per-section notice under the timer, until Close or the shortcut dismisses it. */
  noticeOpen: boolean;
}

/** The timer of a timed section; null for an untimed one, which shows no digits and no pill. */
export function timerModel(section: Readonly<SectionState>): TimerModel | null {
  const seconds = section.remainingSeconds;
  if (seconds === null || section.timer.mode === 'untimed') return null;
  const warning = section.fiveMinuteReached || seconds <= WARNING_SECONDS;
  return {
    remainingSeconds: seconds,
    hidden: section.timerHidden && !warning,
    warning,
    noticeOpen: section.fiveMinuteReached && !section.fiveMinuteNoticeDismissed && seconds > 0,
  };
}

/** The Hide or Show pill's command: none in the warning state, where further toggles do nothing (DEC-24). */
export function toggleCommand(timer: TimerModel): Command | null {
  return timer.warning ? null : { type: 'setTimerHidden', hidden: !timer.hidden };
}

/**
 * UI-KEY-05 and UI-TIMER-22: one press of the timer shortcut closes an open notice and does nothing else; with no
 * notice open it toggles the digits, except in the warning state, where it does nothing.
 */
export function shortcutCommand(timer: TimerModel): Command | null {
  return timer.noticeOpen ? { type: 'dismissFiveMinuteNotice' } : toggleCommand(timer);
}

type KeyLike = Pick<KeyboardEvent, 'code' | 'key' | 'ctrlKey' | 'altKey' | 'shiftKey' | 'metaKey' | 'repeat' | 'isComposing'> & {
  getModifierState?: (key: string) => boolean;
};

/**
 * The timer shortcut of UI-HEAD-06 and UI-KEY-05: Ctrl+Alt+T on Windows, Linux and Chromebook (DEC-64: Linux follows
 * Windows) and Cmd+Opt+T on Mac, matched by physical key and exact modifiers. Both chords are accepted on every
 * platform, so a browser whose user agent misreports the platform still works. Repeats and composition are ignored,
 * and so is an AltGraph press that typed some other character (DEC-64); Windows reports Ctrl+Alt itself as AltGraph,
 * so AltGraph alone is not a reason to refuse. The Control+comma fallback sequence belongs to the dispatcher of B2.6.
 */
export function isTimerShortcut(event: KeyLike): boolean {
  if (event.repeat || event.isComposing) return false;
  if (event.getModifierState?.('AltGraph') && event.key.length === 1 && !/^t$/i.test(event.key)) return false;
  if (event.code !== 'KeyT' && !(event.code === '' && /^t$/i.test(event.key))) return false;
  if (!event.altKey || event.shiftKey) return false;
  return event.ctrlKey !== event.metaKey;
}
