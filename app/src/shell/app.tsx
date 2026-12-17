import { useEffect, useRef } from 'preact/hooks';
import { Pill } from '../components';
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

/** An unfinished sitting home can reopen (DEC-29): its exam title, the student's name and the action. */
export type ResumeOffer = { title: string; studentName: string; onResume: () => void };

/**
 * A minimal stand-in for home's unfinished-attempt list (DEC-18, DEC-29) until B3.2 builds home: the sitting just left
 * by Exit the Exam, with a Resume button that takes focus when home appears.
 */
function ResumeCard({ offer }: { offer: ResumeOffer }) {
  const button = useRef<HTMLButtonElement>(null);
  useEffect(() => { button.current?.focus({ preventScroll: true }); }, []);
  return <section class="ResumeCard" aria-labelledby="resume-heading">
    <h2 id="resume-heading">{text.resumeHeading}</h2>
    <p>{t('resumeDetail', { exam: offer.title, name: offer.studentName })}</p>
    <Pill variant="primary" size="nav" buttonRef={button} onClick={offer.onResume}>{text.resume}</Pill>
  </section>;
}

/**
 * The first screen. `catalogue` is whatever exams/catalog.js registered, unchecked; it is read here
 * before anything is drawn, so a bad file ends in a sentence on screen and never in an exception.
 * Every string shown is a catalogue string or a field of the checked catalogue, drawn as text.
 */
export function App({ catalogue, resume }: { catalogue: unknown; resume?: ResumeOffer }) {
  if (catalogue === undefined) return <LoadFailure />;
  const reading = readCatalogue(catalogue);
  if (!reading.ok) return <LoadFailure detail={describeCatalogueProblem(reading.problems[0])} />;
  const exams = [...reading.exams].sort((a, b) => a.order - b.order);
  return <main class="App">
    <p class="App__eyebrow">{text.fixtureNote}</p>
    <h1>{text.heading}</h1>
    {resume ? <ResumeCard offer={resume} /> : null}
    <ul class="ExamList">{exams.map((exam) => <li class="ExamList__item" key={exam.id}>
      <h2>{exam.title}</h2><p>{t('questionCount', { count: exam.question_count })}</p>
    </li>)}</ul>
  </main>;
}
