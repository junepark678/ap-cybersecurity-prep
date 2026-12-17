import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import type { Command, Engine, EngineState, QuestionPackage } from '../engine';
import { LineReaderMask, useLineReader } from '../components';
import { readCatalogue } from '../content/exam-catalogue';
import { questionModel, QuestionScreen } from '../screens/question';
import { Navigator, ReviewPage, useNavigatorState } from '../screens/navigator';
import { DirectionsLead, DirectionsPanel, DirectionsScrim, introModel, SectionIntro, sectionDirections, useDirections } from '../screens/frame';
import { ExamFrame, frameModel, isTimerShortcut, shortcutCommand, TIME_UP_MS, TimeUp, timeUpMessage, type FrameModel } from '../screens/frame';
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
 * The timer shortcut (UI-KEY-05, UI-TIMER-22) while a framed screen is drawn: the engine decides what it does from
 * the current timer, read at the moment of the press. It never acts behind a modal dialog (DEC-64) and works with
 * focus anywhere on the page, a typing field included, which keeps its focus (DEC-24). The dispatcher of B2.6 may
 * take this over together with the Control+comma fallback.
 */
function useTimerShortcut(engine: Engine, questions: QuestionPackage, active: boolean) {
  useEffect(() => {
    if (!active) return undefined;
    const onKeyDown = (event: KeyboardEvent) => {
      if (event.defaultPrevented || !isTimerShortcut(event)) return;
      if (document.querySelector('[aria-modal="true"]')) return;
      const timer = frameModel(engine.getState(), questions)?.timer;
      if (!timer) return;
      event.preventDefault();
      const command = shortcutCommand(timer);
      // Use the same focus hand-off as keyboard activation of Close.
      const focused = document.activeElement;
      if (command?.type === 'dismissFiveMinuteNotice' && focused instanceof HTMLButtonElement &&
          focused.closest('.Timer__notice')) {
        focused.click();
        return;
      }
      if (command) engine.dispatch(command);
    };
    document.addEventListener('keydown', onKeyDown);
    return () => document.removeEventListener('keydown', onKeyDown);
  }, [engine, questions, active]);
}

/**
 * The time-up hand-off (UI-TIMER-20): when the engine ends a framed section by its clock, the frame that was showing
 * is held at 0:00 for `TIME_UP_MS`, inert, and then the new phase draws. No press is needed at any point.
 */
function useTimeUp(engine: Engine, model: FrameModel | null): FrameModel | null {
  const last = useRef(model);
  // An unframed break must not resurrect the previous question at expiry.
  last.current = model;
  const [ended, setEnded] = useState<FrameModel | null>(null);
  useEffect(() => engine.on('timeUp', event => {
    const shown = last.current;
    if (shown && shown.section === event.section) setEnded(shown);
  }), [engine]);
  useEffect(() => {
    if (!ended) return undefined;
    const handle = window.setTimeout(() => setEnded(null), TIME_UP_MS);
    return () => window.clearTimeout(handle);
  }, [ended]);
  return ended;
}

/**
 * The phase-to-screen switch for an open sitting. Each section's working screens and review page sit in the exam
 * frame (#76) with the section timer (#82). Section I questions use the question pane (#78).
 * Any other phase is not drawn by this build yet. A polite live region, always present, says the time-up message.
 *
 * The line reader (#88) dims the content band, which is the single column's one reading pane; a split question's
 * panes are dimmed by the split layout instead, so the band's own mask is off there. Its shortcut is registered with
 * the shell's key dispatcher.
 */
export function SittingScreen({ questions, warningOnRestore = false }: { questions: QuestionPackage; warningOnRestore?: boolean }) {
  const engine = useEngine();
  const model = useEngineState(state => frameModel(state, questions));
  const split = useEngineState(state => questionModel(state, questions)?.layout === 'split');
  const dispatch = useDispatch();
  const ended = useTimeUp(engine, model);
  const intro = useEngineState(state => introModel(state, questions));
  const directions = useDirections(model?.section ?? null);
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  const menu = useNavigatorState(Boolean(model?.position) && !directions.open);
  // A review cell disappears on activation. Focus the newly mounted position
  // button so keyboard users hear the destination and can reopen the grid.
  const returningFromReview = useRef(false);
  const questionButton = (button: HTMLButtonElement | null) => {
    if (button && returningFromReview.current) {
      returningFromReview.current = false;
      button.focus();
    }
  };
  const content = useRef<HTMLElement>(null);
  const lineReader = useEngineState(lineReaderShown);
  const reader = useLineReader(content, lineReader && !split);
  const shortcuts = useMemo(() => [lineReaderShortcut(engine)], [engine]);
  useShortcuts(shortcuts, useEngineState(screenKey));
  // Mount the live region empty before inserting a newly due warning.
  const [deferWarning, setDeferWarning] = useState(warningOnRestore);
  useEffect(() => { if (deferWarning) setDeferWarning(false); }, [deferWarning]);
  const visible = deferWarning && model?.timer?.noticeOpen
    ? { ...model, timer: { ...model.timer, noticeOpen: false } } : model;
  useTimerShortcut(engine, questions, !!model && !ended);
  const onCommand = (command: Command) => { dispatch(command); };
  if (intro) return <SectionIntro model={intro} onStart={() => { dispatch({ type: 'beginSection' }); }} />;
  const blocks = model ? sectionDirections(questions, model.section) : [];
  const screen = ended ? <TimeUp model={ended} />
    : visible ? <ExamFrame model={visible} panes={split} onCommand={onCommand}
      contentRef={content} contentOverlay={reader === null ? null : <LineReaderMask top={reader} />}
      onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
      navigatorPopover={menu.open ? <Navigator questions={questions} onClose={menu.close} /> : null}
      controls={{ questionButton, navigatorOpen: menu.open, onNavigator: menu.toggle, directionsOpen: directions.open, onDirections: directions.toggle }}
      directionsPanel={directions.open ? <DirectionsPanel section={visible.section} title={visible.title}
        exam={questions.exam} blocks={blocks} onClose={directions.close} /> : null}
      overlay={directions.open ? <DirectionsScrim onPress={directions.close} /> : null}>
      {visible.position ? <QuestionScreen questions={questions} lineReader={lineReader} /> : visible.section === 'I' ? <ReviewPage questions={questions}
        onChoose={index => { returningFromReview.current = true; dispatch({ type: 'goToQuestion', index }); }} /> : null}
      {visible.section === 'II' ? <DirectionsLead exam={questions.exam} blocks={blocks}>
        <p class="DirectionsLead__pending">{text.partsPending}</p>
      </DirectionsLead> : null}
    </ExamFrame>
    : <main class="Pending"><p>{text.screenPending}</p></main>;
  return <>
    <div class="SittingScreen__announcer" role="status">{ended ? timeUpMessage(ended) : null}</div>
    {screen}
  </>;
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
    const stop = startTicker(sitting.engine);
    return () => { stop(); sitting.dispose(); };
  }, [sitting]);
  if (!sitting) return <App catalogue={catalogue} />;
  return <EngineContext.Provider value={sitting.engine}>
    <SittingScreen questions={sitting.questions} warningOnRestore={sitting.warningOnRestore} />
  </EngineContext.Provider>;
}
