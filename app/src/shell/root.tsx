import { useCallback, useEffect, useMemo, useRef, useState } from 'preact/hooks';
import type { Phase, QuestionPackage } from '../engine';
import { readCatalogue } from '../content/exam-catalogue';
import type { CatalogueEntry } from '../content/types';
import { ExamFrame, formatClock, frameModel } from '../screens/frame';
import { UnscheduledBreak, beneathBreak, useMoreTools } from '../screens/more';
import { createLocalStorage } from '../storage';
import { text } from '../text/catalogue';
import { App, type ResumeOffer } from './app';
import { EngineContext, useDispatch, useEngineState } from './hooks';
import { chooseRecord, openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/**
 * A phase this build does not draw yet (the scheduled break of B3.3, completion of B3.6). It takes focus when it
 * appears, so a deadline that moves the flow on while a dialog is open leaves focus on the new screen.
 */
function PhasePending({ kind }: { kind: Phase['kind'] }) {
  const main = useRef<HTMLElement>(null);
  useEffect(() => { main.current?.focus({ preventScroll: true }); }, [kind]);
  return <main ref={main} class="Pending" tabIndex={-1} data-phase={kind}><p>{text.screenPending}</p></main>;
}

/**
 * The phase-to-screen switch for an open sitting. Section I's working screens and review page sit in the exam frame
 * (#76); the content band and the frame's panels are slots that B1.3 to B2.5 fill. The More menu (#86) fills the More
 * slot and the overlay. During an unscheduled break the frame stays mounted, inert, under the break view, so the screen
 * comes back with its scroll and selection (DEC-27). A confirmed exit reaches `onHome`. Any other phase is not drawn by
 * this build yet.
 */
export function SittingScreen({ questions, onHome }: { questions: QuestionPackage; onHome?: () => void }) {
  const model = useEngineState(state => frameModel(beneathBreak(state), questions));
  const kind = useEngineState(state => state.phase.kind);
  const dispatch = useDispatch();
  const more = useMoreTools();
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  const home = useRef(onHome);
  home.current = onHome;
  useEffect(() => { if (kind === 'home') home.current?.(); }, [kind]);
  if (kind === 'home') return null;
  if (!model) return <PhasePending kind={kind} />;
  const onBreak = kind === 'unscheduledBreak';
  return <>
    <div class="SittingFrame" inert={onBreak}>
      <ExamFrame model={model} onCommand={command => { dispatch(command); }}
        controls={{ moreOpen: more.open, onMore: more.toggle, moreRef: more.moreRef }}
        moreMenu={more.menu} overlay={more.overlay}
        onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)} />
    </div>
    {onBreak ? <UnscheduledBreak formatClock={formatClock} /> : null}
  </>;
}

/** The unfinished sitting home offers to resume after an exit (a stand-in for B3.2's list, DEC-29). */
function resumeOffer(exams: readonly CatalogueEntry[], onResume: () => void): ResumeOffer | null {
  const chosen = chooseRecord(createLocalStorage(), exams);
  if (!chosen?.record.attempt) return null;
  return { title: chosen.entry.title, studentName: chosen.record.attempt.studentName, onResume };
}

/**
 * The page root. It shows the catalogue screen and, if storage holds a sitting this build can draw, reopens it and
 * runs the ticker for as long as it is open. Exit the Exam closes the sitting and shows the catalogue with a Resume
 * button for it; Resume reopens the stored sitting, which the engine reconciles with the clock before any input.
 */
export function Root({ catalogue }: { catalogue: unknown }) {
  const [sitting, setSitting] = useState<Sitting | null>(null);
  const [offer, setOffer] = useState<ResumeOffer | null>(null);
  const exams = useMemo(() => { const reading = readCatalogue(catalogue); return reading.ok ? reading.exams : null; }, [catalogue]);
  const generation = useRef(0);
  const reopen = useCallback(() => {
    if (!exams) return;
    const ticket = ++generation.current;
    openSitting(exams).then(
      opened => { if (ticket === generation.current) { setSitting(opened); if (opened) setOffer(null); } else opened?.dispose(); },
      () => { /* An unreadable package leaves the catalogue screen in place. */ });
  }, [exams]);
  useEffect(() => { reopen(); return () => { generation.current += 1; }; }, [reopen]);
  useEffect(() => {
    if (!sitting) return undefined;
    const stop = startTicker(sitting.engine, sitting.storage);
    return () => { stop(); sitting.dispose(); };
  }, [sitting]);
  const toHome = useCallback(() => {
    sitting?.storage.flush();
    setSitting(null);
    setOffer(exams ? resumeOffer(exams, reopen) : null);
  }, [sitting, exams, reopen]);
  if (!sitting) return <App catalogue={catalogue} resume={offer ?? undefined} />;
  return <EngineContext.Provider value={sitting.engine}><SittingScreen questions={sitting.questions} onHome={toHome} /></EngineContext.Provider>;
}
