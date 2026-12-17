import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Artwork, ExportButton, Icon, Pill, TextButton, type AttemptFile } from '../../components';
import type { SaveStatus } from '../../storage';
import { text } from '../../text/catalogue';
import './Completion.css';

export interface CompletionProps {
  /** What storage last reported for this sitting; null before its first report. */
  save: SaveStatus | null;
  /** Return to Homepage and the strip's Home link (UI-END-04, DEC-31): the shell saves, then opens home. */
  onReturnHome: () => void;
  /** Asks storage to write the unsaved attempt again (DEC-30). */
  onRetry: () => void;
  /** A recovery file pinned to this window's unsaved, locked attempt. */
  recovery?: AttemptFile;
  onHelp: () => void;
}

/** The three guidance groups of the card (UI-END-03): our own words about saving and results, not proctors. */
export const GUIDANCE = [
  [text.guideDeviceTitle, text.guideDevice],
  [text.guideResultsTitle, text.guideResults],
  [text.guideAgainTitle, text.guideAgain],
] as const;

/**
 * S10, the completion screen (UI-FLOW-19, UI-END-01 to UI-END-04, DEC-30, DEC-31). A thin white strip with Help at the
 * left and Home at the right; below it a full-bleed dark blue stage with our own motif; a centred heading and the save
 * line; a white card holding our illustration and three guidance groups; and one yellow Return to Homepage pill below
 * the card. There is no Results control here: Results opens from the finished attempt on home (practice-and-results,
 * "Results").
 */
export function Completion({ save, onReturnHome, onRetry, onHelp, recovery }: CompletionProps) {
  const heading = useRef<HTMLHeadingElement>(null);
  const primary = useRef<HTMLButtonElement>(null);
  const [retries, setRetries] = useState(0);
  const readOnly = save === 'superseded';
  const warning = save === 'failed' ? text.completionFailed : save === 'unavailable' ? text.completionUnavailable : null;
  const line = save === 'saved' ? text.completionSaved : readOnly ? text.completionSuperseded : text.completionSaving;
  // The initial status describes the focused heading. Later writes update the same live region, including when
  // the retry controls disappear. Give focus to the next action only after the student requested a retry.
  useLayoutEffect(() => { heading.current?.focus({ preventScroll: true }); }, []);
  useLayoutEffect(() => {
    if (retries && save === 'saved' && document.activeElement === document.body) primary.current?.focus();
  }, [retries, save]);
  return <div class="Completion" inert={readOnly}>
    <nav class="Completion__strip" aria-label={text.completionLinks}>
      <TextButton icon="help" aria-haspopup="dialog" onClick={event => {
        (event.currentTarget as HTMLButtonElement).focus();
        onHelp();
      }}>{text.helpTitle}</TextButton>
      <TextButton onClick={onReturnHome}>{text.home}</TextButton>
    </nav>
    <main class="Completion__stage">
      <Artwork art="completion-motif" cover class="Completion__motif" />
      <div class="Completion__body">
        <h1 class="Completion__heading" tabIndex={-1} ref={heading}
          aria-describedby={warning ? 'completion-warning' : 'completion-status'}>{text.completionHeading}</h1>
        <div class={warning ? 'Completion__status Completion__status--problem' : 'Completion__status'}>
          <p id="completion-status" class="Completion__statusText" role="status" aria-atomic="true">{warning ? null : line}</p>
          {warning ? <>
            <Icon icon="warning" class="Completion__statusIcon" />
            <p id="completion-warning" class="Completion__statusText" role="alert" aria-atomic="true">
              <span key={retries}>{warning}</span>
            </p>
            <Pill variant="on-dark" size="break" onClick={() => { setRetries(value => value + 1); onRetry(); }}>{text.saveRetry}</Pill>
            {recovery ? <ExportButton file={recovery} /> : null}
          </> : null}
        </div>
        <section class="Completion__card" aria-label={text.completionGuidance}>
          <Artwork art="completion-illustration" class="Completion__illustration" />
          <div class="Completion__guidance">
            {GUIDANCE.map(([title, body]) => <div class="Completion__group" key={title}>
              <h2 class="Completion__groupTitle">{title}</h2>
              <p class="Completion__groupText">{body}</p>
            </div>)}
          </div>
        </section>
        <div class="Completion__action">
          <Pill variant="attention" size="resume" buttonRef={primary} onClick={onReturnHome}>{text.returnHome}</Pill>
        </div>
      </div>
    </main>
  </div>;
}
