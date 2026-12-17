import { useEffect, useMemo, useRef, useState } from 'preact/hooks';
import { partLetters, type Command, type Engine, type QuestionPackage } from '../engine';
import { allowsNativeContextMenu } from '../components/focus';
import { readCatalogue } from '../content/exam-catalogue';
import { questionModel, QuestionScreen } from '../screens/question';
import { Navigator, ReviewPage, useNavigatorState } from '../screens/navigator';
import { createWorkspaceView, Workspace, type WorkspaceView } from '../screens/workspace';
import { DirectionsLead, DirectionsPanel, DirectionsScrim, introModel, SectionIntro, sectionDirections, useDirections } from '../screens/frame';
import { BreakScreen, breakCommand, breakModel, EarlyEndDialog, earlyEndModel } from '../screens/frame';
import { ExamFrame, frameModel, isTimerShortcut, shortcutCommand, TIME_UP_MS, TimeUp, timeUpMessage, type FrameModel } from '../screens/frame';
import { text } from '../text/catalogue';
import { App } from './app';
import { EngineContext, useDispatch, useEngine, useEngineState } from './hooks';
import { commitResponseInput, createSaveStatusStore, useSaveStatus, type SaveStatusStore } from './hooks/response-editor';
import { openSitting, type Sitting } from './session';
import { startTicker } from './ticker';

/** The context menu (ADR 0002 section 3): suppressed in a sitting except inside a response box (B3.5, docs/app/editor.md). */
function useContextMenuPolicy() {
  useEffect(() => {
    const onContextMenu = (event: MouseEvent) => { if (!allowsNativeContextMenu(event.target)) event.preventDefault(); };
    document.addEventListener('contextmenu', onContextMenu);
    return () => document.removeEventListener('contextmenu', onContextMenu);
  }, []);
}

/** The letter of the Section II part the engine has open, or null anywhere else. */
function openPart(engine: Engine, questions: QuestionPackage): string | null {
  const { phase, attempt } = engine.getState();
  if (!attempt || phase.kind !== 'question' || phase.section !== 'II') return null;
  return partLetters(questions)[phase.index] ?? null;
}

/** A sitting opened without a storage status (tests drawing the screen alone): the caption keeps its usual text. */
const NO_STATUS = createSaveStatusStore();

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
    const handle = window.setTimeout(() => setEnded(null), TIME_UP_MS[ended.section]);
    return () => window.clearTimeout(handle);
  }, [ended]);
  return ended;
}

/**
 * The early-end confirmation (S5, #91): open only while the review page that offers it is showing. Anything that takes
 * that page away (the clock reaching zero, a confirmed end) closes it, and it starts unchecked at each opening.
 */
function useEarlyEnd(available: boolean) {
  const [open, setOpen] = useState(false);
  useEffect(() => { if (!available) setOpen(false); }, [available]);
  return { open: open && available, show: () => setOpen(true), close: () => setOpen(false) };
}

/**
 * The phase-to-screen switch for an open sitting. Each section's working screens and review page sit in the exam
 * frame (#76) with the section timer (#82). Section I questions use the question pane (#78); the Section II working
 * screen is the workspace of sources and parts (#92). Both review pages open the early-end confirmation where the
 * options allow it, and the scheduled break is drawn without the frame (#91). Any other phase is not drawn by this
 * build yet. A polite live region, always present, says the time-up message.
 *
 * Every command a screen sends goes through `useDispatch`, which first reads unfinished response input into the
 * engine (DEC-58). In Section II, Back and Next, the parts menu and the review letters also put focus in the chosen
 * part's editor (DEC-59, DEC-60) through the workspace's view state, which this screen keeps for the whole sitting so
 * the source tab and scroll positions survive the review page (DEC-54, DEC-55).
 */
export function SittingScreen({ questions, warningOnRestore = false, saveStatus = NO_STATUS, flush }: {
  questions: QuestionPackage; warningOnRestore?: boolean;
  /** The storage binding's status and flush, for the response boxes (DEC-58). */
  saveStatus?: SaveStatusStore; flush?: () => void;
}) {
  const engine = useEngine();
  const model = useEngineState(state => frameModel(state, questions));
  const split = useEngineState(state => questionModel(state, questions)?.layout === 'split');
  const dispatch = useDispatch();
  const view: WorkspaceView = useMemo(createWorkspaceView, []);
  const saveState = useSaveStatus(saveStatus);
  useContextMenuPolicy();
  const ended = useTimeUp(engine, model);
  const intro = useEngineState(state => introModel(state, questions));
  const rest = useEngineState(breakModel);
  const earlyEnd = useEngineState(earlyEndModel);
  const ending = useEarlyEnd(!!earlyEnd && !ended);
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
  // Mount the live region empty before inserting a newly due warning.
  const [deferWarning, setDeferWarning] = useState(warningOnRestore);
  useEffect(() => { if (deferWarning) setDeferWarning(false); }, [deferWarning]);
  const visible = deferWarning && model?.timer?.noticeOpen
    ? { ...model, timer: { ...model.timer, noticeOpen: false } } : model;
  useTimerShortcut(engine, questions, !!model && !ended);
  // DEC-59: Back and Next focus the adjacent part's editor; Back from S9 opens part E (DEC-46) and focuses it too.
  const onCommand = (command: Command) => {
    const result = dispatch(command);
    if (!result.ok || (command.type !== 'next' && command.type !== 'back')) return;
    const part = openPart(engine, questions);
    if (part) view.requestFocus(part);
  };
  const workspace = !!model?.position && model.section === 'II';
  if (intro) return <SectionIntro model={intro} onStart={() => { dispatch({ type: 'beginSection' }); }} />;
  const blocks = model ? sectionDirections(questions, model.section) : [];
  const overlay = directions.open ? <DirectionsScrim onPress={directions.close} />
    : ending.open && earlyEnd ? <EarlyEndDialog model={earlyEnd} onCancel={ending.close}
      onConfirm={() => { ending.close(); dispatch({ type: 'endSection', confirmed: true }); }} />
    : null;
  const screen = ended ? <TimeUp model={ended} />
    // R17, DEC-26: one activation opens Section II directly; the engine ignores any repeat once it has begun.
    : rest ? <BreakScreen model={rest} onContinue={() => { dispatch(breakCommand(rest)); }} />
    : visible ? <ExamFrame model={visible} panes={split || workspace} onCommand={onCommand}
      onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
      navigatorPopover={menu.open ? <Navigator questions={questions} onClose={menu.close}
        onJump={cell => { if (cell.letter) view.requestFocus(cell.letter); }} /> : null}
      controls={{ questionButton, navigatorOpen: menu.open, onNavigator: menu.toggle, directionsOpen: directions.open, onDirections: directions.toggle,
        onEndSection: ending.show }}
      directionsPanel={directions.open ? <DirectionsPanel section={visible.section} title={visible.title}
        exam={questions.exam} blocks={blocks} onClose={directions.close} /> : null}
      modalOpen={ending.open && !directions.open} overlay={overlay}>
      {!visible.position ? <ReviewPage questions={questions} onChoose={(index, cell) => {
        // Section I returns focus to the question pill; a Section II letter returns to its part's editor (DEC-60).
        returningFromReview.current = !cell.letter;
        dispatch({ type: 'goToQuestion', index });
        if (cell.letter) view.requestFocus(cell.letter);
      }} />
        : visible.section === 'I' ? <QuestionScreen questions={questions} />
        : <Workspace questions={questions} view={view} flush={flush} saveStatus={saveState}
          lead={<DirectionsLead exam={questions.exam} blocks={blocks} />} />}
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
    // Unfinished response input reaches the engine before each tick observes the clock (docs/app/editor.md).
    const stop = startTicker(sitting.engine, window, commitResponseInput);
    return () => { stop(); sitting.dispose(); };
  }, [sitting]);
  if (!sitting) return <App catalogue={catalogue} />;
  return <EngineContext.Provider value={sitting.engine}>
    <SittingScreen questions={sitting.questions} warningOnRestore={sitting.warningOnRestore}
      saveStatus={sitting.saveStatus} flush={sitting.storage.flush} />
  </EngineContext.Provider>;
}
