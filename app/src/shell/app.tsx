import type { Ref } from 'preact';
import { Pill } from '../components';
import { text, t } from '../text/catalogue';
import { describeCatalogueProblem, readCatalogue } from '../content/exam-catalogue';
import type { FinishedAttempt } from './session';

/** What the page shows when the catalogue cannot be used: that it failed, and, when it loaded, what was wrong with it. */
function LoadFailure({ detail }: { detail?: string }) {
  return <main class="App">
    <h1>{text.heading}</h1>
    <p role="alert">{text.loadError}</p>
    {detail ? <p>{detail}</p> : null}
  </main>;
}

export interface AppProps {
  catalogue: unknown;
  /** Finished attempts of exams in the catalogue (#94), listed under their exam as completed. */
  attempts?: readonly FinishedAttempt[];
  /** The attempt just finished: its Results control receives `resultsRef`, which the shell focuses. */
  focusAttempt?: string | null;
  resultsRef?: Ref<HTMLButtonElement>;
  /** Present while a finished attempt is held only in memory (DEC-30, DEC-31): the warning shows with a retry. */
  onRetrySave?: () => void;
}

/**
 * The first screen. `catalogue` is whatever exams/catalog.js registered, unchecked; it is read here
 * before anything is drawn, so a bad file ends in a sentence on screen and never in an exception.
 * Every string shown is a catalogue string or a field of the checked catalogue, drawn as text.
 *
 * Under each exam it lists that exam's finished attempts as completed, each with a Results control (#94). Results
 * itself is B3.7's screen; until it exists the control is drawn and focusable but inert.
 */
export function App({ catalogue, attempts = [], focusAttempt, resultsRef, onRetrySave }: AppProps) {
  if (catalogue === undefined) return <LoadFailure />;
  const reading = readCatalogue(catalogue);
  if (!reading.ok) return <LoadFailure detail={describeCatalogueProblem(reading.problems[0])} />;
  const exams = [...reading.exams].sort((a, b) => a.order - b.order);
  return <main class="App">
    <p class="App__eyebrow">{text.fixtureNote}</p>
    <h1>{text.heading}</h1>
    {onRetrySave ? <div class="App__warning" role="alert">
      <p>{text.homeSaveWarning}</p>
      <Pill variant="secondary" size="break" onClick={onRetrySave}>{text.saveRetry}</Pill>
    </div> : null}
    <ul class="ExamList">{exams.map((exam) => {
      const finished = attempts.filter(attempt => attempt.examId === exam.id);
      return <li class="ExamList__item" key={exam.id}>
        <h2>{exam.title}</h2><p>{t('questionCount', { count: exam.question_count })}</p>
        {finished.length ? <ul class="ExamList__attempts" aria-label={text.finishedAttempts}>{finished.map(attempt =>
          <li class="ExamList__attempt" key={attempt.id} data-attempt={attempt.id}>
            <span class="ExamList__attemptLabel">{t('attemptFinished', { name: attempt.studentName })}</span>
            <Pill variant="outlined" size="review" aria-label={t('resultsFor', { name: attempt.studentName })}
              buttonRef={attempt.id === focusAttempt ? resultsRef : undefined}>{text.results}</Pill>
          </li>)}</ul> : null}
      </li>;
    })}</ul>
  </main>;
}
