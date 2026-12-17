import { text, t } from '../text/catalogue';
import { describeCatalogueProblem, readCatalogue } from '../content/exam-catalogue';

/** What the page shows when the catalogue cannot be used: that it failed, and, when it loaded, what was wrong with it. */
function LoadFailure({ detail }: { detail?: string }) {
  return <main class="App">
    <h1>{text.heading}</h1>
    <p role="alert">{text.loadError}</p>
    {detail ? <p>{detail}</p> : null}
  </main>;
}

/**
 * The first screen. `catalogue` is whatever exams/catalog.js registered, unchecked; it is read here
 * before anything is drawn, so a bad file ends in a sentence on screen and never in an exception.
 * Every string shown is a catalogue string or a field of the checked catalogue, drawn as text.
 */
export function App({ catalogue }: { catalogue: unknown }) {
  if (catalogue === undefined) return <LoadFailure />;
  const reading = readCatalogue(catalogue);
  if (!reading.ok) return <LoadFailure detail={describeCatalogueProblem(reading.problems[0])} />;
  const exams = [...reading.exams].sort((a, b) => a.order - b.order);
  return <main class="App">
    <p class="App__eyebrow">{text.fixtureNote}</p>
    <h1>{text.heading}</h1>
    <ul class="ExamList">{exams.map((exam) => <li class="ExamList__item" key={exam.id}>
      <h2>{exam.title}</h2><p>{t('questionCount', { count: exam.question_count })}</p>
    </li>)}</ul>
  </main>;
}
