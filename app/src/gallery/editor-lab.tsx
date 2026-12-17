import { render } from 'preact';
import { useEffect, useMemo, useState } from 'preact/hooks';
import '../styles/index.css';
import './editor-lab.css';
import { ResponseEditor } from '../components';
import { readCatalogue } from '../content/exam-catalogue';
import { createExamDataLoader } from '../content/loader';
import { ResponseView } from '../editor';
import { createEngine, type Engine, type EngineState } from '../engine';
import { attachStorage, browserDependencies, createLocalStorage } from '../storage';
import { commitResponseInput, createSaveStatusStore, useResponseEditor, useSaveStatus, type SaveStatusStore } from '../shell/hooks/response-editor';
import { KEY_ACTIONS } from '../shell/hooks/keymap.generated';
import { bindAction, useShortcuts } from '../shell/keys';
import { actsFromFields } from '../shell/sitting-keys';
import { t } from '../text/catalogue';
import { labText } from '../text/editor-lab';

/**
 * The response-editor lab (development builds only, dist/gallery-editor.html): the shipped response boxes on a real
 * engine and the real storage adapter, in a Section II sitting of a development fixture. It stands in for the
 * Section II screen (B3.4) and the shell ticker until those exist, and is what the browser tests of #93 drive.
 *
 * `?exam=<id>` picks the fixture (default fx-mini). An attempt of that exam already in storage is resumed.
 */
type Storage = ReturnType<typeof attachStorage>;

function useEngine(engine: Engine): Readonly<EngineState> {
  const [state, setState] = useState(engine.getState());
  useEffect(() => engine.subscribe(() => setState(engine.getState())), [engine]);
  return state;
}

function Part({ engine, part, storage, status }: { engine: Engine; part: string; storage: Storage; status: SaveStatusStore }) {
  const mount = useResponseEditor({ engine, part, flush: storage.flush });
  const saveStatus = useSaveStatus(status);
  return <ResponseEditor id={`part-${part}`} label={t('partResponse', { part })} mount={mount} saveStatus={saveStatus} />;
}

const clock = (seconds: number | null) => seconds === null ? labText.untimed :
  `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;

/**
 * The shell's key dispatcher, as the sitting installs it (#87): the response boxes' Control + comma functions reach the
 * focused box through it, and each app action, with the same rules for typing fields as on the sitting screen, only
 * names itself in the status line, so the tests can see which keys a box keeps and which reach the app.
 */
function useLabShortcuts(onAction: (id: string) => void) {
  const shortcuts = useMemo(() => KEY_ACTIONS.filter(action => action.owner === 'shell').map(action => bindAction(action.id, {
    inEditable: actsFromFields(action.id), available: () => true, run: () => onAction(action.id),
  })), [onAction]);
  useShortcuts(shortcuts, 'lab');
}

function Lab({ engine, storage, status }: { engine: Engine; storage: Storage; status: SaveStatusStore }) {
  const state = useEngine(engine);
  const saveStatus = useSaveStatus(status);
  const [lastShortcut, setLastShortcut] = useState<string | null>(null);
  useLabShortcuts(setLastShortcut);
  const parts = Object.keys(state.attempt?.responses ?? {}).sort();
  return <main class="Lab">
    <header class="Lab__masthead">
      <p class="Lab__eyebrow">{labText.devNote}</p>
      <h1 class="Lab__title">{labText.title}</h1>
      <p class="Lab__intro">{labText.intro}</p>
      <dl class="Lab__status">
        <div><dt>{labText.phase}</dt><dd id="lab-phase">{state.phase.kind}</dd></div>
        <div><dt>{labText.timeLeft}</dt><dd id="lab-time-left">{clock(state.attempt?.sections.II.remainingSeconds ?? null)}</dd></div>
        <div><dt>{labText.saveStatus}</dt><dd id="lab-save-status">{saveStatus ?? labText.none}</dd></div>
        <div><dt>{labText.lastShortcut}</dt><dd id="lab-shortcut">{lastShortcut ?? labText.none}</dd></div>
      </dl>
    </header>
    <div class="Lab__body">
      <section class="Lab__editors">
        {parts.map(part => <Part key={part} engine={engine} part={part} storage={storage} status={status} />)}
      </section>
      <section class="Lab__stored" aria-labelledby="stored-title">
        <h2 class="Lab__heading" id="stored-title">{labText.storedTitle}</h2>
        {parts.map(part => <div class="Lab__storedPart" key={part}>
          <h3 class="Lab__subheading">{t('partResponse', { part })}</h3>
          <ResponseView id={`stored-${part}`} doc={state.attempt!.responses[part]} label={t('partResponse', { part })} />
        </div>)}
      </section>
    </div>
  </main>;
}

async function start(root: HTMLElement) {
  render(<p class="Lab__loading">{labText.loading}</p>, root);
  const reading = readCatalogue((window as { APCY_DATA?: { catalog?: unknown } }).APCY_DATA?.catalog);
  if (!reading.ok) throw new Error('catalogue');
  const wanted = new URLSearchParams(location.search).get('exam') ?? 'fx-mini';
  const entry = reading.exams.find(exam => exam.id === wanted);
  if (!entry) throw new Error(wanted);
  const pack = await createExamDataLoader().questions(entry);
  const engine = createEngine(browserDependencies(id => (id === pack.exam ? pack : undefined)));
  const status = createSaveStatusStore();
  // Read pending DOM edits before the storage binding observes a deadline or flushes.
  document.addEventListener('visibilitychange', commitResponseInput);
  window.addEventListener('pagehide', commitResponseInput);
  window.addEventListener('pageshow', commitResponseInput);
  window.addEventListener('blur', commitResponseInput);
  const storage = attachStorage(engine, createLocalStorage(), status.report);

  const resumable = storage.list().find(id => {
    const saved = storage.read(id);
    return saved?.attempt.examId === pack.exam && saved.phase.kind !== 'finished';
  });
  if (!resumable || !storage.resume(resumable).ok) {
    for (const command of [
      { type: 'openSetup', examId: pack.exam },
      { type: 'startAttempt', studentName: 'Lab', options: { timing: 'standard', allowEarlyEnd: true, breakMinutes: 10, clockOnExit: 'runs' } },
      { type: 'beginSection' }, { type: 'openReview' }, { type: 'endSection', confirmed: true }, { type: 'skipBreak' }
    ] as const) {
      const result = engine.dispatch(command);
      if (!result.ok) throw new Error(`${command.type}: ${result.reason}`);
    }
  }

  // The shell's ticker and lifecycle flushes (ADR 0001 sections 5 and 6), with editor input committed first.
  const tick = () => {
    if (engine.getState().readOnly) return;
    commitResponseInput();
    engine.dispatch({ type: 'tick' });
  };
  setInterval(tick, 250);
  render(<Lab engine={engine} storage={storage} status={status} />, root);
}

const failure = (error: unknown) => labText.failed.replace('{reason}', String((error as Error)?.message ?? error));
const root = document.getElementById('lab')!;
document.title = labText.windowTitle;
start(root).catch((error: unknown) => {
  render(<p class="Lab__loading" role="alert">{failure(error)}</p>, root);
});
