import { h, render } from 'preact';
import { text, t } from './text/catalogue';
import type { ExamCatalogue } from './content/types';
import './styles/app.css';

function App() {
  const catalogue = window.APCY_DATA?.catalog as ExamCatalogue | undefined;
  if (!catalogue || catalogue.schema_version !== 1 || !Array.isArray(catalogue.exams))
    return <main class="App"><h1>{text.heading}</h1><p role="alert">{text.loadError}</p></main>;
  const exams = [...catalogue.exams].sort((a, b) => a.order - b.order);
  return <main class="App">
    <p class="App__eyebrow">{text.fixtureNote}</p>
    <h1>{text.heading}</h1>
    <ul class="ExamList">{exams.map((exam) => <li class="ExamList__item" key={exam.id}>
      <h2>{exam.title}</h2><p>{t('questionCount', { count: exam.question_count })}</p>
    </li>)}</ul>
  </main>;
}

document.title = text.windowTitle;
render(<App />, document.getElementById('app')!);
