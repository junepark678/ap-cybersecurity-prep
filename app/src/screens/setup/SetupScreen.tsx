import { useEffect, useId, useRef, useState } from 'preact/hooks';
import { Pill, Separator } from '../../components';
import { useRadioFocus } from '../../components/focus';
import { legacySubject } from '../../content/subject';
import type { PracticeOptions, QuestionPackage, SectionId } from '../../engine';
import { t, text } from '../../text/catalogue';
import { chooseTiming, DEFAULT_CHOICES, partContents, practiceOptions, sectionMinutes, TIMINGS, type Timing } from './model';
import './Setup.css';

export interface SetupProps {
  /** The form's title, "Practice Exam N" (R14). */
  title: string;
  pack: QuestionPackage;
  storageAvailable: boolean;
  /** An unfinished attempt of this exam has a running clock (B3.1 history ruling: warn, and keep it). */
  earlierRunning: boolean;
  onBack(): void;
  onBegin(studentName: string, options: PracticeOptions): void;
}

/** ADR 0001 section 13: setup advises a larger window below 1280×768, which zooming in also produces. */
const SUPPORTED = { width: 1280, height: 768 };
const small = () => typeof window !== 'undefined' && (window.innerWidth < SUPPORTED.width || window.innerHeight < SUPPORTED.height);
function useSmallWindow(): boolean {
  const [value, setValue] = useState(small);
  useEffect(() => {
    const update = () => setValue(small());
    window.addEventListener('resize', update);
    return () => window.removeEventListener('resize', update);
  }, []);
  return value;
}

const TIMING_LABELS: Record<Timing, keyof typeof text> = { standard: 'timingStandard', extended: 'timingExtended', untimed: 'timingUntimed' };
const TIMING_HINTS: Record<Timing, keyof typeof text> = { standard: 'setupStandardHint', extended: 'setupExtendedHint', untimed: 'setupUntimedHint' };
const NAME_FIELD = 'studentName';
const TIMING_FIELD = 'timing';
const NO_AUTOFILL = 'off';

/**
 * Setup (S1), our own screen under R11 (DEC-18, DEC-19 and the B3.1 setup table): the form's title and what the
 * sitting holds, a typed name or alias that starts empty on every visit, the timing choice, the Practice mode switch,
 * where work is kept, and Back and Begin. Begin is enabled once the trimmed name is nonblank and fixes the options.
 */
export function SetupScreen({ title, pack, storageAvailable, earlierRunning, onBack, onBegin }: SetupProps) {
  const [name, setName] = useState('');
  const [choices, setChoices] = useState({ ...DEFAULT_CHOICES, timedPractice: DEFAULT_CHOICES.practice });
  const nameInput = useRef<HTMLInputElement>(null);
  const timingFocus = useRadioFocus();
  const smallWindow = useSmallWindow();
  const ids = { name: useId(), nameHint: useId(), timing: useId(), practice: useId(), practiceHint: useId() };
  useEffect(() => { nameInput.current?.focus(); }, []);

  const studentName = name.trim();
  const minutes = sectionMinutes(pack, choices.timing);
  const duration = (value: number | undefined) => value === undefined ? text.durationUntimed : t('durationMinutes', { minutes: value });
  const untimed = choices.timing === 'untimed';
  const practiceHint = untimed ? text.setupPracticeUntimed : choices.practice ? text.setupPracticeOn : text.setupPracticeOff;
  const begin = () => { if (studentName) onBegin(studentName, practiceOptions(pack, choices)); };

  return <div class="Setup">
    <header class="Setup__header">
      <div class="Setup__headerInner">
        <h1 class="Setup__title">{title}</h1>
        <p class="Setup__lead">{text.setupLead}</p>
      </div>
      <Separator placement="band" />
    </header>
    <main class="Setup__main">
      <div class="Setup__notices">
        {!storageAvailable ? <p class="Notice Notice--warning Notice--storage" role="alert">{text.storageUnavailable}</p> : null}
        {smallWindow ? <p class="Notice Notice--window" role="status">{text.setupSmallWindow}</p> : null}
        {earlierRunning ? <p class="Notice Notice--running" role="status">{text.setupEarlierRunning}</p> : null}
      </div>

      <section class="Setup__summary" aria-labelledby="setup-summary">
        <h2 class="Setup__heading" id="setup-summary">{text.setupSummary}</h2>
        <ul class="Setup__facts">
          {/* Each part and break in plan order, with what the part holds and its minutes under the chosen timing (#341). */}
          {legacySubject(pack).steps.map((step, index) => step.kind === 'break'
            ? <li key={index} class="Setup__fact Setup__fact--break">{t('setupBreak', { minutes: step.minutes })}</li>
            : <li key={index} class={`Setup__fact Setup__fact--${step.parts[0].id}`}>{t('setupPart', {
              title: t('sectionTitle', { label: step.label }), what: partContents(step.parts[0]),
              duration: duration(minutes?.[step.parts[0].id as SectionId]) })}</li>)}
        </ul>
      </section>

      <form class="Setup__form" noValidate onSubmit={event => { event.preventDefault(); begin(); }}>
        <div class="Setup__field">
          <label class="Setup__label" for={ids.name}>{text.setupName} <span class="Setup__required">{text.setupRequired}</span></label>
          {/* Required, but Begin (not the browser's own bubble) holds the form until the trimmed name is nonblank. */}
          <input ref={nameInput} id={ids.name} class="Setup__input" type="text" name={NAME_FIELD} autoComplete={NO_AUTOFILL}
            spellcheck={false} value={name} required aria-describedby={ids.nameHint}
            onInput={event => setName((event.currentTarget as HTMLInputElement).value)} />
          <p class="Setup__hint" id={ids.nameHint}>{text.setupNameHint}</p>
        </div>

        <fieldset class="Setup__field Setup__timing" {...timingFocus}>
          <legend class="Setup__label">{text.setupTiming}</legend>
          {TIMINGS.map(timing => {
            const id = `${ids.timing}-${timing}`;
            return <div class="Setup__choice" key={timing}>
              <input id={id} class="Setup__radio" type="radio" name={TIMING_FIELD} value={timing} checked={choices.timing === timing}
                aria-describedby={`${id}-hint`} onChange={() => setChoices(current => chooseTiming(current, timing))} />
              {/* The hint is the description only, outside the label, so it is not read twice as name and description. */}
              <div class="Setup__choiceText">
                <label class="Setup__choiceLabel" for={id}>{text[TIMING_LABELS[timing]]}</label>
                <span class="Setup__hint" id={`${id}-hint`}>{text[TIMING_HINTS[timing]]}</span>
              </div>
            </div>;
          })}
        </fieldset>

        <div class="Setup__field Setup__practice">
          <input id={ids.practice} class="Setup__switch" type="checkbox" role="switch" checked={choices.practice} disabled={untimed}
            aria-describedby={ids.practiceHint}
            onChange={event => { const practice = (event.currentTarget as HTMLInputElement).checked; setChoices(current => ({ ...current, practice, timedPractice: practice })); }} />
          <div class="Setup__choiceText">
            <label class="Setup__choiceLabel" for={ids.practice}>{text.setupPractice}</label>
            <span class="Setup__hint" id={ids.practiceHint}>{practiceHint}</span>
          </div>
        </div>

        <p class="Setup__fixed">{text.setupFixed}</p>
        <p class="Setup__fixed">{text.homeStorage}</p>

        <div class="Setup__actions">
          <Pill variant="secondary" size="nav" onClick={onBack}>{text.setupBack}</Pill>
          <Pill variant="primary" size="nav" disabled={!studentName} onClick={begin}>{text.setupBegin}</Pill>
        </div>
      </form>
    </main>
  </div>;
}
