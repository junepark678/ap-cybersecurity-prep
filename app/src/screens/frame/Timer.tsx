import type { Command } from '../../engine';
import { Icon, IconButton, Pill } from '../../components';
import { text } from '../../text/catalogue';
import { formatClock } from './model';
import { toggleCommand, type TimerModel } from './timer-model';
import './Timer.css';

export interface TimerProps {
  timer: TimerModel;
  /** Hide, Show and Close send their commands here; the shell passes them to the engine. */
  onCommand: (command: Command) => void;
}

/**
 * The section timer in the header centre (#82), the same in both sections: the digits over the Hide pill on the page
 * axis (UI-HEAD-05, UI-HEAD-06) and, below the header rule, the five-minute notice. It keeps no state: the engine
 * decides every change, so hiding can never touch the deadline (UI-TIMER-08, UI-TIMER-13, UI-TIMER-21).
 *
 * - DEC-22: total minutes, unpadded, then two digits of seconds.
 * - DEC-23: Hide puts our 16 px timer icon, named "Timer hidden", in the digits' place and the pill reads Show.
 * - DEC-24: at 5:00 or less the digits are red and visible and Hide is disabled in place. Once per section a
 *   nonmodal notice opens under the timer; it never takes focus. Close, or the timer shortcut, dismisses only it.
 *
 * The notice sits inside a polite live region that is always present, so a screen reader announces it once, when it
 * opens, without interrupting typing; a notice already open when the frame is drawn (a reload) is not announced again.
 */
export function Timer({ timer, onCommand }: TimerProps) {
  const toggle = toggleCommand(timer);
  const close = (event: MouseEvent) => {
    // Close takes focus only when it had it (a keyboard press, or a pointer press in Chromium): hand it to the pill
    // beside it rather than let it fall to the page. A press that left focus in a typing field leaves it there.
    const button = event.currentTarget as HTMLElement | null;
    const pill = button?.closest('.Timer')?.querySelector<HTMLElement>(':scope > .Pill');
    const focused = !!button && button.ownerDocument.activeElement === button;
    onCommand({ type: 'dismissFiveMinuteNotice' });
    if (focused) pill?.focus();
  };
  const state = timer.warning ? 'Timer--warning' : timer.hidden ? 'Timer--hidden' : 'Timer--normal';
  return <div class={`Timer ${state}`}>
    <div class="Timer__clock" role="timer" aria-label={text.timeRemaining}>
      {timer.hidden
        ? <span class="Timer__hidden" role="img" aria-label={text.timerHidden}><Icon icon="clock" class="Timer__icon" /></span>
        : <span class="Timer__digits">{formatClock(timer.remainingSeconds)}</span>}
    </div>
    <Pill variant="secondary" size="hide" disabled={!toggle} onClick={() => { if (toggle) onCommand(toggle); }}>
      {timer.hidden ? text.showTimer : text.hideTimer}
    </Pill>
    <div class="Timer__live" role="status">
      {timer.noticeOpen
        ? <div class="Timer__notice" onMouseDown={event => {
          // Keep the editor's caret and selection intact on pointer dismissal.
          const active = event.currentTarget.ownerDocument.activeElement;
          if (active instanceof HTMLElement && (active.isContentEditable || active.matches('input, textarea')))
            event.preventDefault();
        }}>
          <p class="Timer__message">{text.fiveMinuteNotice}</p>
          <IconButton icon="close" size="close" label={text.close} onClick={close} />
        </div>
        : null}
    </div>
  </div>;
}
