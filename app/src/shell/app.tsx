import { text } from '../text/catalogue';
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
 * The screen for a catalogue that cannot be used. `catalogue` is whatever exams/catalog.js registered, unchecked; it
 * is read here before anything is drawn, so a bad file ends in a sentence on screen and never in an exception. A
 * usable catalogue opens home instead (`Root`), so this draws nothing for one.
 */
export function App({ catalogue }: { catalogue: unknown }) {
  if (catalogue === undefined) return <LoadFailure />;
  const reading = readCatalogue(catalogue);
  if (!reading.ok) return <LoadFailure detail={describeCatalogueProblem(reading.problems[0])} />;
  return null;
}
