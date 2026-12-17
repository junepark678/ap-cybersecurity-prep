import { useEffect, useState } from 'preact/hooks';
import type { QuestionPackage } from '../engine';
import { readCatalogue } from '../content/exam-catalogue';
import { ExamFrame, frameModel } from '../screens/frame';
import { QuestionScreen } from '../screens/question';
import { Navigator, ReviewPage, useNavigatorState } from '../screens/navigator';
import { text } from '../text/catalogue';
import { App } from './app';
import { EngineContext, useDispatch, useEngineState } from './hooks';
import { openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); a question fills the content band with the question view (#78). The review page's content and the frame's
 * panels are slots that B1.4 to B2.5 fill. Any other phase is not drawn by this build yet.
 */
export function SittingScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => frameModel(state, questions));
  const dispatch = useDispatch();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  // B1.5: the navigator opens only over a question's pill; the review page fills the content band (DEC-46).
  const menu = useNavigatorState(Boolean(model?.position));
  if (!model) return <main class="Pending"><p>{text.screenPending}</p></main>;
  const navigatorOpen = menu.open;
  return <ExamFrame model={model} onCommand={command => { dispatch(command); }}
    onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
    controls={{ navigatorOpen, onNavigator: menu.toggle }}
    navigatorPopover={navigatorOpen ? <Navigator questions={questions} onClose={menu.close} /> : null}>
    {model.position ? <QuestionScreen questions={questions} /> : <ReviewPage questions={questions} />}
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
