import { useEffect, useState } from 'preact/hooks';
import type { QuestionPackage } from '../engine';
import { readCatalogue } from '../content/exam-catalogue';
import { DirectionsLead, DirectionsPanel, DirectionsScrim, ExamFrame, frameModel, introModel, SectionIntro, sectionDirections, useDirections } from '../screens/frame';
import { text } from '../text/catalogue';
import { App } from './app';
import { EngineContext, useDispatch, useEngineState } from './hooks';
import { openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); the content band and the frame's panels are slots that B1.3 to B2.5 fill. #81 draws the Section I intro, the
 * directions panel and Section II's frame with its directions lead. Any other phase is not drawn by this build yet.
 */
export function SittingScreen({ questions }: { questions: QuestionPackage }) {
  const model = useEngineState(state => frameModel(state, questions));
  const intro = useEngineState(state => introModel(state, questions));
  const dispatch = useDispatch();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  // #81: the directions panel of the section on screen, and the untimed Section I intro (S2, DEC-20).
  const directions = useDirections(model?.section ?? null);
  if (intro) return <SectionIntro model={intro} onStart={() => { dispatch({ type: 'beginSection' }); }} />;
  if (!model) return <main class="Pending"><p>{text.screenPending}</p></main>;
  const blocks = sectionDirections(questions, model.section);
  return <ExamFrame model={model} onCommand={command => { dispatch(command); }}
    onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
    controls={{ directionsOpen: directions.open, onDirections: directions.toggle }}
    directionsPanel={directions.open ? <DirectionsPanel section={model.section} title={model.title} exam={questions.exam} blocks={blocks} onClose={directions.close} /> : null}
    overlay={directions.open ? <DirectionsScrim onPress={directions.close} /> : null}>
    {model.section === 'II' ? <DirectionsLead exam={questions.exam} blocks={blocks}><p class="DirectionsLead__pending">{text.partsPending}</p></DirectionsLead> : null}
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
