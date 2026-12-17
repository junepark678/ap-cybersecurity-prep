import type { Ref } from 'preact';
import { Artwork, Icon, Pill, TextButton } from '../../components';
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
  /** Opens the in-app help view (DEC-31); until that view exists the link is drawn but inert. */
  onHelp?: () => void;
  /** Receives the heading, which the shell focuses when the screen opens. */
  headingRef?: Ref<HTMLHeadingElement>;
}

/** The three guidance groups of the card (UI-END-03): our own words about saving and results, not proctors. */
export const GUIDANCE = [
  [text.guideDeviceTitle, text.guideDevice],
  [text.guideResultsTitle, text.guideResults],
  [text.guideAgainTitle, text.guideAgain],
] as const;

/** The status line under the heading. It claims a save only when storage accepted the write (DEC-30). */
function SaveLine({ save, onRetry }: Pick<CompletionProps, 'save' | 'onRetry'>) {
  if (save === 'failed' || save === 'unavailable') {
    return <div class="Completion__status Completion__status--problem" role="alert">
      <Icon icon="warning" class="Completion__statusIcon" />
      <p class="Completion__statusText">{save === 'failed' ? text.saveFailed : text.saveUnavailable}</p>
      <Pill variant="on-dark" size="break" onClick={onRetry}>{text.saveRetry}</Pill>
    </div>;
  }
  const line = save === 'saved' ? text.saveSaved : save === 'superseded' ? text.saveSuperseded : text.saveSaving;
  return <div class="Completion__status" role="status"><p class="Completion__statusText">{line}</p></div>;
}

/**
 * S10, the completion screen (UI-FLOW-19, UI-END-01 to UI-END-04, DEC-30, DEC-31). A thin white strip with Help at the
 * left and Home at the right; below it a full-bleed dark blue stage with our own motif; a centred heading and the save
 * line; a white card holding our illustration and three guidance groups; and one yellow Return to Homepage pill below
 * the card. There is no Results control here: Results opens from the finished attempt on home (practice-and-results,
 * "Results"). It is drawn from its props alone and keeps no state.
 */
export function Completion({ save, onReturnHome, onRetry, onHelp, headingRef }: CompletionProps) {
  return <div class="Completion">
    <nav class="Completion__strip" aria-label={text.completionLinks}>
      <TextButton icon="help" onClick={onHelp}>{text.help}</TextButton>
      <TextButton onClick={onReturnHome}>{text.home}</TextButton>
    </nav>
    <main class="Completion__stage">
      <Artwork art="completion-motif" cover class="Completion__motif" />
      <div class="Completion__body">
        <h1 class="Completion__heading" tabIndex={-1} ref={headingRef}>{text.completionHeading}</h1>
        <SaveLine save={save} onRetry={onRetry} />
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
          <Pill variant="attention" size="resume" onClick={onReturnHome}>{text.returnHome}</Pill>
        </div>
      </div>
    </main>
  </div>;
}
