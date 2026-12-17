// A test entry point until sitting screens exist. Never imported by the app.
import { readCatalogue } from '../../src/content/exam-catalogue';
import { createExamDataLoader } from '../../src/content/loader';
import { createEngine, type Command } from '../../src/engine';
import { attachStorage, browserDependencies, createLocalStorage, downloadAttempt, type SaveStatus } from '../../src/storage';

async function sitting() {
  const catalogue = readCatalogue(window.APCY_DATA?.catalog);
  if (!catalogue.ok) throw new Error('Invalid catalogue');
  const entry = catalogue.exams.find(exam => exam.id === 'fx-mini')!;
  const loader = createExamDataLoader();
  const pack = await loader.questions(entry);
  const engine = createEngine(browserDependencies(id => id === entry.id ? pack : undefined));
  const statuses: SaveStatus[] = [];
  const saves = attachStorage(engine, createLocalStorage(), status => statuses.push(status));
  function send(command: Command) {
    const result = engine.dispatch(command);
    if (!result.ok) throw new Error(command.type + '/' + result.reason);
  }
  function start() {
    send({ type: 'openSetup', examId: entry.id });
    send({ type: 'startAttempt', studentName: 'Robin', options: {
      timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs', breakMinutes: 10
    } });
    send({ type: 'beginSection' });
    return engine.getState().attempt!.id;
  }
  function end() {
    send({ type: 'openReview' });
    send({ type: 'endSection', confirmed: true });
  }
  return { start, send, end, engine, saves, statuses, downloadAttempt };
}

declare global {
  interface Window { sitting: ReturnType<typeof sitting> }
}
window.sitting = sitting();
