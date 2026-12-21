import { useEffect, useId, useRef, useState } from 'preact/hooks';
import { Pill, Separator } from '../../components';
import { useRadioFocus } from '../../components/focus';
import type { SubjectPart, SubjectView } from '../../content/subject';
import { t, text } from '../../text/catalogue';
import { partContents, TIMINGS, type Timing } from './model';
import './Setup.css';

/** What Begin fixes for a plan sitting (#339's options, less the exit rule the shell keeps). */
export interface PlanChoices { timing: Timing; allowEarlyEnd: boolean }

export interface PlanSetupProps {
  /** The form's name as Home lists it. */
  title: string;
  /** The form's subject view: its sections, breaks and routes in path order, with their minutes and response kinds. */
  subject: SubjectView;
  storageAvailable: boolean;
  onBack(): void;
  onBegin(choices: PlanChoices): void;
}

const TIMING_LABELS: Record<Timing, keyof typeof text> = { standard: 'timingStandard', extended: 'timingExtended', untimed: 'timingUntimed' };
const TIMING_HINTS: Record<Timing, keyof typeof text> = { standard: 'setupStandardHint', extended: 'setupExtendedHint', untimed: 'setupUntimedHint' };
const TIMING_FIELD = 'plan-timing';

/** A part's minutes under a timing, as #339's `modulePolicy` gives them: one and a half times rounded up when extended. */
export function planMinutes(part: Pick<SubjectPart, 'minutes'>, timing: Timing): number | null {
  return timing === 'untimed' ? null : timing === 'extended' ? Math.ceil(part.minutes * 1.5) : part.minutes;
}

/**
 * The plan setup (#435): the setup page of a versioned form, opened by Choose on its Home card. It lists the form's
 * sections, breaks and routes in path order with each section's contents and minutes under the chosen timing, then the
 * timing choice and the early-finish switch, which Untimed holds on. Back returns to Home; Begin starts the sitting
 * with these choices fixed. A plan sitting takes no name: its attempt record (#340) carries none.
 */
export function PlanSetup({ title, subject, storageAvailable, onBack, onBegin }: PlanSetupProps) {
  const [timing, setTiming] = useState<Timing>('standard');
  const [early, setEarly] = useState(true);
  const heading = useRef<HTMLHeadingElement>(null);
  const timingFocus = useRadioFocus();
  const ids = { timing: useId(), early: useId(), earlyHint: useId(), summary: useId() };
  useEffect(() => { heading.current?.focus(); }, []);

  const untimed = timing === 'untimed';
  const allowEarlyEnd = untimed || early;
  const earlyHint = untimed ? text.planSetupEarlyUntimed : early ? text.planSetupEarlyOn : text.planSetupEarlyOff;
  const duration = (part: SubjectPart) => {
    const minutes = planMinutes(part, timing);
    return minutes === null ? text.durationUntimed : t('durationMinutes', { minutes });
  };

  return <div class="Setup Setup--plan">
    <header class="Setup__header">
      <div class="Setup__headerInner">
        <h1 class="Setup__title" ref={heading} tabIndex={-1}>{title}</h1>
        <p class="Setup__lead">{text.planSetupLead}</p>
      </div>
      <Separator placement="band" />
    </header>
    <main class="Setup__main">
      <div class="Setup__notices">
        {!storageAvailable ? <p class="Notice Notice--warning Notice--storage" role="alert">{text.storageUnavailable}</p> : null}
      </div>

      <section class="Setup__summary" aria-labelledby={ids.summary}>
        <h2 class="Setup__heading" id={ids.summary}>{text.setupSummary}</h2>
        <ul class="Setup__facts">
          {subject.steps.map((step, index) => {
            if (step.kind === 'break') return <li key={index} class="Setup__fact Setup__fact--break">{t('planSetupBreak', { minutes: step.minutes })}</li>;
            const [part] = step.parts;
            const section = t('sectionTitle', { label: step.label });
            return <li key={index} class="Setup__fact">
              {t('setupPart', { title: section, what: partContents(part), duration: duration(part) })}
              {step.parts.length > 1 ? <span class="Setup__factNote"> {t('planSetupRoute', { title: section })}</span> : null}
            </li>;
          })}
        </ul>
      </section>

      <form class="Setup__form" noValidate onSubmit={event => { event.preventDefault(); onBegin({ timing, allowEarlyEnd }); }}>
        <fieldset class="Setup__field Setup__timing" {...timingFocus}>
          <legend class="Setup__label">{text.setupTiming}</legend>
          {TIMINGS.map(choice => {
            const id = `${ids.timing}-${choice}`;
            return <div class="Setup__choice" key={choice}>
              <input id={id} class="Setup__radio" type="radio" name={TIMING_FIELD} value={choice} checked={timing === choice}
                aria-describedby={`${id}-hint`} onChange={() => setTiming(choice)} />
              <div class="Setup__choiceText">
                <label class="Setup__choiceLabel" for={id}>{text[TIMING_LABELS[choice]]}</label>
                <span class="Setup__hint" id={`${id}-hint`}>{text[TIMING_HINTS[choice]]}</span>
              </div>
            </div>;
          })}
        </fieldset>

        <div class="Setup__field Setup__practice">
          <input id={ids.early} class="Setup__switch" type="checkbox" role="switch" checked={allowEarlyEnd} disabled={untimed}
            aria-describedby={ids.earlyHint} onChange={event => setEarly((event.currentTarget as HTMLInputElement).checked)} />
          <div class="Setup__choiceText">
            <label class="Setup__choiceLabel" for={ids.early}>{text.planSetupEarly}</label>
            <span class="Setup__hint" id={ids.earlyHint}>{earlyHint}</span>
          </div>
        </div>

        <p class="Setup__fixed">{text.planSetupFixed}</p>
        <p class="Setup__fixed">{text.homeStorage}</p>

        <div class="Setup__actions">
          <Pill variant="secondary" size="nav" onClick={onBack}>{text.setupBack}</Pill>
          <Pill variant="primary" size="nav" onClick={() => onBegin({ timing, allowEarlyEnd })}>{text.setupBegin}</Pill>
        </div>
      </form>
    </main>
  </div>;
}
