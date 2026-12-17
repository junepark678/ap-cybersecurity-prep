import { useEffect, useState } from 'preact/hooks';
import type { Phase, QuestionPackage } from '../engine';
import { readCatalogue } from '../content/exam-catalogue';
import { useAnnotateTool } from '../screens/annotate';
import { ExamFrame, frameModel } from '../screens/frame';
import { questionModel, QuestionScreen } from '../screens/question';
import { text } from '../text/catalogue';
import { App } from './app';
import { AnnotationViewContext, EngineContext, useDispatch, useEngineState } from './hooks';
import { openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); a question fills the content band with the question view (#78), or with the split panes of a question that
 * shows its stimulus beside it (#79). The review page's content and the frame's panels are slots that B1.5 to B2.5
 * fill. Any other phase is not drawn by this build yet.
 */
export function SittingScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => frameModel(state, questions));
  const split = useEngineState(state => questionModel(state, questions)?.layout === 'split');
  const place = useEngineState(state => screenKey(state.phase), Object.is);
  const dispatch = useDispatch();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  // B2.4: the annotate tool (#85). Its sheet covers the footer; leaving the question discards an open draft.
  const annotate = useAnnotateTool({ resetKey: place });
  if (!model) return <main class="Pending"><p>{text.screenPending}</p></main>;
  return <ExamFrame model={model} onCommand={command => { dispatch(command); }}
    onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)} panes={split}
    controls={{ annotateMuted: annotate.open, onAnnotate: annotate.activate }} sheetOpen={annotate.open} overlay={annotate.overlay}>
    <AnnotationViewContext.Provider value={annotate.view}>
      {model.position ? <QuestionScreen questions={questions} /> : null}
    </AnnotationViewContext.Provider>
  </ExamFrame>;
}

/** One value per screen and question, so a change of either can be noticed. */
function screenKey(phase: Phase): string {
  return [phase.kind, 'section' in phase ? phase.section : '', 'index' in phase ? phase.index : ''].join(':');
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
