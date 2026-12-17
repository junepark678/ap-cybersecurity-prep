import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import type { EngineState, QuestionPackage } from '../engine';
import { LineReaderMask, useLineReader } from '../components';
import { readCatalogue } from '../content/exam-catalogue';
import { ExamFrame, frameModel } from '../screens/frame';
import { QuestionScreen } from '../screens/question';
import { text } from '../text/catalogue';
import { App } from './app';
import { EngineContext, useDispatch, useEngine, useEngineState } from './hooks';
import { useShortcuts } from './keys';
import { lineReaderShortcut, lineReaderShown } from './reader';
import { openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/** Names the screen on show, so leaving it (to another question, the review page or a new section) is a change. */
const screenKey = ({ phase }: Readonly<EngineState>) =>
  [phase.kind, 'section' in phase ? phase.section : '', 'index' in phase ? phase.index : ''].join(':');

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); a question fills the content band with the question view (#78). The review page's content and the frame's
 * panels are slots that B1.4 to B2.5 fill. Any other phase is not drawn by this build yet.
 *
 * The line reader (#88) dims the content band, which is the single column's one reading pane, and its shortcut is
 * registered with the shell's key dispatcher. The split layout (B1.4) will draw the mask per pane instead.
 */
export function SittingScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => frameModel(state, questions));
  const engine = useEngine();
  const dispatch = useDispatch();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  const content = useRef<HTMLElement>(null);
  const reader = useLineReader(content, useEngineState(lineReaderShown));
  const shortcuts = useMemo(() => [lineReaderShortcut(engine)], [engine]);
  useShortcuts(shortcuts, useEngineState(screenKey));
  if (!model) return <main class="Pending"><p>{text.screenPending}</p></main>;
  return <ExamFrame model={model} onCommand={command => { dispatch(command); }}
    onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
    contentRef={content} contentOverlay={reader === null ? null : <LineReaderMask top={reader} />}>
    {model.position ? <QuestionScreen questions={questions} /> : null}
  </ExamFrame>;
}

/**
 * The page root. It shows the catalogue screen and, if storage holds a sitting this build can draw, reopens it and
 * runs the ticker for as long as it is open.
 */
export function Root({ catalogue }: { catalogue: unknown }) {
  const [sitting, setSitting] = useState<Sitting | null>(null);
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
  if (!sitting) return <App catalogue={catalogue} />;
  return <EngineContext.Provider value={sitting.engine}><SittingScreen questions={sitting.questions} /></EngineContext.Provider>;
}
