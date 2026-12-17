import { useEffect, useMemo, useReducer, useRef, useState } from 'preact/hooks';
import type { QuestionPackage } from '../engine';
import { readCatalogue } from '../content/exam-catalogue';
import { ExamFrame, frameModel } from '../screens/frame';
import { Completion } from '../screens/completion';
import { createLocalStorage } from '../storage';
import { text } from '../text/catalogue';
import { App } from './app';
import { EngineContext, useDispatch, useEngineState } from './hooks';
import { finishedAttempts, openSitting, type SaveState, type Sitting } from './session';
import { startTicker } from './ticker';

/** The save status of the open sitting, redrawn on every report. */
function useSaveStatus(save: SaveState) {
  const [, redraw] = useReducer((count: number) => count + 1, 0);
  useEffect(() => save.subscribe(() => redraw(0)), [save]);
  return save.status;
}

/** The exams of a usable catalogue, or none. */
const examsOf = (catalogue: unknown) => { const reading = readCatalogue(catalogue); return reading.ok ? reading.exams : []; };

/**
 * S10 (#94). Opening it asks storage to finalize the attempt locally (DEC-30); the line under the heading then says
 * what storage did. Return to Homepage and Home both request the save again before opening home (DEC-31).
 */
function CompletionScreen({ sitting }: { sitting: Sitting }) {
  const save = useSaveStatus(sitting.save);
  const heading = useRef<HTMLHeadingElement>(null);
  useEffect(() => { sitting.storage.flush(); heading.current?.focus(); }, [sitting]);
  const returnHome = () => {
    sitting.storage.flush();
    sitting.engine.dispatch({ type: 'exitToHome' });
  };
  return <Completion save={save} headingRef={heading} onReturnHome={returnHome} onRetry={() => sitting.storage.flush()} />;
}

/**
 * Home after a finished sitting (#94): the catalogue with this attempt listed as completed and its Results control
 * focused (practice-and-results, "Results and self-scoring"). The sitting stays open underneath, so an attempt that
 * storage refused is still held in memory, the warning stays, and Retry can write it.
 */
function HomeScreen({ sitting, catalogue }: { sitting: Sitting; catalogue: unknown }) {
  const save = useSaveStatus(sitting.save);
  const attemptId = useEngineState(state => state.attempt?.id ?? null);
  const results = useRef<HTMLButtonElement>(null);
  useEffect(() => { results.current?.focus(); }, []);
  const attempts = finishedAttempts(sitting.storage, examsOf(catalogue));
  const unsaved = save === 'failed' || save === 'unavailable';
  return <App catalogue={catalogue} attempts={attempts} focusAttempt={attemptId} resultsRef={results}
    onRetrySave={unsaved ? () => sitting.storage.flush() : undefined} />;
}

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); a finished sitting shows the completion screen and, after it, home (#94). The content band and the frame's
 * panels are slots that B1.3 to B2.5 fill. Any other phase is not drawn by this build yet.
 */
export function SittingScreen({ sitting, catalogue }: { sitting: Sitting; catalogue: unknown }) {
  const phase = useEngineState(state => state.phase.kind);
  if (phase === 'finished') return <CompletionScreen sitting={sitting} />;
  if (phase === 'home') return <HomeScreen sitting={sitting} catalogue={catalogue} />;
  return <FramedScreen questions={sitting.questions} />;
}

function FramedScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => frameModel(state, questions));
  const dispatch = useDispatch();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  if (!model) return <main class="Pending"><p>{text.screenPending}</p></main>;
  return <ExamFrame model={model} onCommand={command => { dispatch(command); }}
    onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)} />;
}

/**
 * The page root. It shows the catalogue screen, with any finished attempts, and, if storage holds a sitting this
 * build can draw, reopens it and runs the ticker for as long as it is open.
 */
export function Root({ catalogue }: { catalogue: unknown }) {
  const [sitting, setSitting] = useState<Sitting | null>(null);
  const finished = useMemo(() => {
    const exams = examsOf(catalogue);
    return exams.length ? finishedAttempts(createLocalStorage(), exams) : [];
  }, [catalogue]);
  useEffect(() => {
    const reading = readCatalogue(catalogue);
    if (!reading.ok) return undefined;
    let live = true;
    openSitting(reading.exams).then(
      opened => { if (live) setSitting(opened); else opened?.dispose(); },
      () => { /* An unreadable package leaves the catalogue screen in place. */ });
    return () => { live = false; };
  }, [catalogue]);
  useEffect(() => {
    if (!sitting) return undefined;
    const stop = startTicker(sitting.engine, sitting.storage);
    return () => { stop(); sitting.dispose(); };
  }, [sitting]);
  if (!sitting) return <App catalogue={catalogue} attempts={finished} />;
  return <EngineContext.Provider value={sitting.engine}><SittingScreen sitting={sitting} catalogue={catalogue} /></EngineContext.Provider>;
}
