import type { ComponentChildren, Ref } from 'preact';
import { useLayoutEffect, useRef } from 'preact/hooks';
import { Pill } from '../../components';
import { text } from '../../text/catalogue';
import type { BreakModel } from './break-model';
import './Break.css';

const TIPS = [text.breakTip1, text.breakTip2, text.breakTip3, text.breakTip4, text.breakTip5] as const;

/**
 * The scheduled break (S6; UI-BRK-01 to UI-BRK-09, UI-FLOW-16, R17, DEC-26). A dark full-bleed screen without the
 * exam frame (UI-BRK-01, UI-BRK-02): at the left centre a thin white-outlined box with our caption over the very
 * large countdown (UI-BRK-03); at the right a two-line heading, one sentence about the resume control, a lead-in and
 * five lines of break guidance, all in our own words (UI-BRK-04); the student's name at the bottom left.
 *
 * One control sits below the guidance from the first instant (R17, UI-BRK-07): Skip Break, a white-outlined pill, while
 * the countdown runs; at 0:00 the digits hold and Resume Testing Now, a yellow pill, takes its place (UI-BRK-05,
 * UI-BRK-09). It is the same button element, so focus stays on it across the change. Either label opens Section II at
 * part A at once (UI-BRK-08). The heading takes focus when the screen opens so the change of screen is announced; one
 * Tab then reaches the control.
 */
export function BreakScreen({ model, onContinue, actions }: BreakViewProps) {
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { heading.current?.focus({ preventScroll: true }); }, []);
  return <BreakView model={model} onContinue={onContinue} headingRef={heading} actions={actions} />;
}

type BreakViewProps = {
  model: BreakModel; onContinue: () => void;
  /** Further actions after Skip Break, which stays the first: a plan sitting's Export and Leave Attempt (#435). */
  actions?: ComponentChildren;
};
// Only one break screen is ever drawn, so its ids can be fixed.
const HEADING_ID = 'break-heading';
const CAPTION_ID = 'break-caption';

/** The break screen drawn from its model alone, with no state or effects of its own. */
export function BreakView({ model, onContinue, headingRef, actions }: BreakViewProps & { headingRef?: Ref<HTMLHeadingElement> }) {
  return <main class="BreakScreen" aria-labelledby={HEADING_ID} data-ended={model.ended || undefined}>
    <div class="BreakScreen__stage">
      <div class="BreakScreen__box" role="timer" aria-labelledby={CAPTION_ID}>
        <p class="BreakScreen__caption" id={CAPTION_ID}>{text.breakCaption}</p>
        <p class="BreakScreen__digits">{model.clock}</p>
      </div>
      <section class="BreakScreen__group">
        <h1 class="BreakScreen__heading" id={HEADING_ID} ref={headingRef} tabIndex={-1}>
          <span class="BreakScreen__line">{model.over ?? text.breakHeadingFirst}</span>
          <span class="BreakScreen__line">{text.breakHeadingSecond}</span>
        </h1>
        <p class="BreakScreen__note">{model.note ?? text.breakResumeNote}</p>
        <p class="BreakScreen__lead">{text.breakLeadIn}</p>
        <ol class="BreakScreen__tips">{(model.tips ?? TIPS).map(tip => <li key={tip}>{tip}</li>)}</ol>
        <div class="BreakScreen__actions">
          <Pill variant={model.ended ? 'attention' : 'on-dark'} size={model.ended ? 'resume' : 'break'} onClick={onContinue}>
            {model.ended ? text.resumeTestingNow : text.skipBreak}
          </Pill>
          {actions}
        </div>
      </section>
    </div>
    <p class="BreakScreen__name" title={model.studentName}>{model.studentName}</p>
    <div class="BreakScreen__status" role="status">{model.ended ? text.breakEnded : null}</div>
  </main>;
}
