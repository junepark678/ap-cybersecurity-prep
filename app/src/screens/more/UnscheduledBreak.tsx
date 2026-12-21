import type { ComponentChildren } from 'preact';
import { useEffect, useRef } from 'preact/hooks';
import { Pill } from '../../components';
import { t, text } from '../../text/catalogue';
import { useDispatch, useEngineState } from '../../shell/hooks';

/**
 * Step two of the unscheduled break (UI-UBK-03 to UI-UBK-12, DEC-27): a full-screen dark view over the screen it was
 * taken from. At the left, a thin white box names the section and shows its live clock, which keeps running
 * (UI-UBK-09); at the right, a heading, two lines of guidance and Resume Testing, which returns to that same screen.
 * If the section's time runs out here, the engine moves the flow on and this view goes with it (UI-UBK-10). An untimed
 * section shows that it has no limit in place of digits. `formatClock` is the frame's DEC-22 format.
 */
export function UnscheduledBreak({ formatClock }: { formatClock: (seconds: number) => string }) {
  const dispatch = useDispatch();
  const view = useEngineState(state => {
    const { phase, attempt } = state;
    if (phase.kind !== 'unscheduledBreak' || !attempt) return null;
    return { section: phase.section, seconds: attempt.sections[phase.section].remainingSeconds };
  });
  if (!view) return null;
  return <UnscheduledBreakView section={view.section === 'I' ? text.sectionI : text.sectionII} seconds={view.seconds}
    formatClock={formatClock} onResume={() => { dispatch({ type: 'endUnscheduledBreak' }); }} />;
}

/**
 * The unscheduled break drawn from its values alone, for any part (#435): the part's full title, its seconds left
 * (null when untimed) and Resume, which returns to the screen the break was taken from and takes focus. A plan sitting
 * adds its own `actions` after Resume (Export and Leave Attempt), and draws its dialog and warnings as `children`, inside
 * the break's layer, so they show over it.
 */
export function UnscheduledBreakView({ section, seconds, formatClock, onResume, actions, children }: {
  section: string; seconds: number | null; formatClock: (seconds: number) => string; onResume: () => void;
  actions?: ComponentChildren; children?: ComponentChildren;
}) {
  const resume = useRef<HTMLButtonElement>(null);
  useEffect(() => { resume.current?.focus({ preventScroll: true }); }, []);
  const untimed = seconds === null;
  return <div class="UnscheduledBreak" role="region" aria-label={text.breakRegion}>
    <div class="UnscheduledBreak__box">
      <p class="UnscheduledBreak__caption">{t(untimed ? 'breakCaptionUntimed' : 'ubkCaption', { section })}</p>
      <p class={untimed ? 'UnscheduledBreak__clock UnscheduledBreak__clock--untimed' : 'UnscheduledBreak__clock'} role="timer">
        {seconds === null ? text.breakUntimed : formatClock(seconds)}
      </p>
    </div>
    <div class="UnscheduledBreak__group">
      <h1 class="UnscheduledBreak__heading">{text.breakHeading}</h1>
      <ul class="UnscheduledBreak__list">
        <li>{text.breakBulletDevice}</li>
        <li>{untimed ? text.breakBulletUntimed : text.breakBulletTime}</li>
      </ul>
      <Pill variant="attention" size="resume" buttonRef={resume} onClick={onResume}>{text.breakResume}</Pill>
      {actions ? <div class="UnscheduledBreak__actions">{actions}</div> : null}
    </div>
    {children}
  </div>;
}
