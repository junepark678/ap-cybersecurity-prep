import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { partLetters, type Command, type Engine, type Phase, type QuestionPackage } from '../engine';
import { allowsNativeContextMenu } from '../components/focus';
import { commitResponseInput } from './hooks/response-editor';
import { formTitle, readCatalogue } from '../content/exam-catalogue';
import type { CatalogueEntry } from '../content/types';
import { useAnnotateTool } from '../screens/annotate';
import { questionModel, QuestionScreen } from '../screens/question';
import { Navigator, ReviewPage, useNavigatorState } from '../screens/navigator';
import { createWorkspaceView, Workspace, type WorkspaceView } from '../screens/workspace';
import { DirectionsLead, DirectionsPanel, DirectionsScrim, introModel, SectionIntro, sectionDirections, useDirections } from '../screens/frame';
import { BreakScreen, breakCommand, breakModel, EarlyEndDialog, earlyEndModel } from '../screens/frame';
import { UnscheduledBreak, beneathBreak, useMoreTools } from '../screens/more';
import { ExamFrame, formatClock, frameModel, isTimerShortcut, shortcutCommand, TIME_UP_MS, TimeUp, timeUpMessage, type FrameModel } from '../screens/frame';
import { HomeScreen, homeModel, type HomeFocus, type HomeNotice, type ImportOutcome } from '../screens/home';
import { InterimScreen } from '../screens/interim';
import { ResultsScreen } from '../screens/results';
import { SetupScreen } from '../screens/setup';
import { ReadOnlyNotice } from '../screens/window';
import { t, text } from '../text/catalogue';
import { App } from './app';
import { AnnotationViewContext, EngineContext, useDispatch, useEngine, useEngineState } from './hooks';
import { createWindowSession, type AttemptIdentity, type WindowSession } from './session';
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

/** Home's countdowns move once a second; the engine's own 250 ms ticker drives the sitting. */
const HOME_TICK_MS = 1000;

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
type SittingSession = Pick<WindowSession, 'takeRestoreWarning' | 'recoveryFiles' | 'continueHere'>;
export function SittingScreen({ questions, session, flush, saveStatus }: {
  questions: QuestionPackage; session: SittingSession; flush?: () => void; saveStatus?: ReturnType<WindowSession['saveStatus']>;
}) {
  const view: WorkspaceView = useMemo(createWorkspaceView, []);
  useContextMenuPolicy();
  const engine = useEngine();
  const phase = useEngineState(state => state.phase);
  const onBreak = phase.kind === 'unscheduledBreak';
  const model = useEngineState(state => frameModel(beneathBreak(state), questions));
  const split = useEngineState(state => questionModel(beneathBreak(state), questions)?.layout === 'split');
  const place = useEngineState(state => screenKey(state.phase), Object.is);
  const readOnly = useEngineState(state => state.readOnly);
  const dispatch = useDispatch();
  const ended = useTimeUp(engine, onBreak ? null : model);
  const intro = useEngineState(state => introModel(state, questions));
  const rest = useEngineState(breakModel);
  const earlyEnd = useEngineState(earlyEndModel);
  const ending = useEarlyEnd(!!earlyEnd && !ended && !readOnly);
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  // DEC-14: Directions (button or chord) discards an open draft. The covered footer cannot host a navigator.
  const annotate = useAnnotateTool({ resetKey: readOnly ? null : place });
  const directions = useDirections(readOnly || onBreak ? null : model?.section ?? null, () => { annotate.close(); more.close(); });
  const menu = useNavigatorState(Boolean(model?.position) && !readOnly && !directions.open && !annotate.open);
  // Focus the requested editor after the parts menu releases the inert workspace.
  const partJump = useRef<string | null>(null);
  useLayoutEffect(() => {
    const letter = partJump.current;
    if (menu.open || !letter) return;
    partJump.current = null;
    if (openPart(engine, questions) === letter) view.requestFocus(letter);
  }, [menu.open, engine, questions, view]);
  const more = useMoreTools({ onOpen: () => { directions.close(); menu.close(); annotate.close(); } });
  // A review cell disappears on activation. Focus the newly mounted position
  // button so keyboard users hear the destination and can reopen the grid.
  const returningFromReview = useRef(false);
  const questionButton = (button: HTMLButtonElement | null) => {
    if (button && returningFromReview.current) {
      returningFromReview.current = false;
      button.focus();
    }
  };
  // Mount the live region empty before inserting a warning the resume itself made due (DEC-24).
  const [deferWarning, setDeferWarning] = useState(() => session.takeRestoreWarning());
  useEffect(() => { if (deferWarning) setDeferWarning(false); }, [deferWarning]);
  const visible = deferWarning && model?.timer?.noticeOpen
    ? { ...model, timer: { ...model.timer, noticeOpen: false } } : model;
  useTimerShortcut(engine, questions, !!model && !ended && !readOnly && !onBreak);
  // DEC-59: Back and Next focus the adjacent part's editor; Back from S9 opens part E (DEC-46) and focuses it too.
  const onCommand = (command: Command) => {
    const result = dispatch(command);
    if (!result.ok || (command.type !== 'next' && command.type !== 'back')) return;
    const part = openPart(engine, questions);
    if (part) view.requestFocus(part);
  };
  const workspace = !!model?.position && model.section === 'II';
  const notice = <ReadOnlyNotice readOnly={readOnly} transitioning={!!ended}
    copies={readOnly ? session.recoveryFiles() : []}
    onContinue={() => session.continueHere().ok} />;
  const blocks = model ? sectionDirections(questions, model.section) : [];
  const overlay = more.overlay ?? (directions.open ? <DirectionsScrim onPress={directions.close} />
    : ending.open && earlyEnd ? <EarlyEndDialog model={earlyEnd} onCancel={ending.close}
      onConfirm={() => { ending.close(); dispatch({ type: 'endSection', confirmed: true }); }} />
    : null);
  const screen = ended ? <TimeUp model={ended} />
    // R17, DEC-26: one activation opens Section II directly; the engine ignores any repeat once it has begun.
    : intro ? <SectionIntro model={intro} onStart={() => { dispatch({ type: 'beginSection' }); }} />
    : rest ? <BreakScreen model={rest} onContinue={() => { dispatch(breakCommand(rest)); }} />
    : visible ? <div class="SittingFrame" inert={onBreak}><ExamFrame model={visible} panes={split || workspace} onCommand={onCommand}
      onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
      moreMenu={more.menu}
      navigatorPopover={menu.open ? <Navigator questions={questions} onClose={menu.close}
        onJump={cell => { partJump.current = cell.letter ?? null; }} /> : null}
      sheetOpen={annotate.open}
      controls={{ questionButton, navigatorOpen: menu.open, onNavigator: () => { more.close(); menu.toggle(); }, directionsOpen: directions.open, onDirections: directions.toggle,
        moreOpen: more.open, onMore: more.toggle, moreRef: more.moreRef,
        onEndSection: ending.show, annotateMuted: annotate.open, onAnnotate: () => { more.close(); if (annotate.activate()) directions.close(); } }}
      directionsPanel={directions.open ? <DirectionsPanel section={visible.section} title={visible.title}
        exam={questions.exam} blocks={blocks} onClose={directions.close} /> : null}
      modalOpen={!!more.view || (ending.open && !directions.open)} overlay={<>{overlay}{annotate.overlay}</>}>
      <AnnotationViewContext.Provider value={annotate.view}>
        {!visible.position ? <ReviewPage questions={questions} onChoose={(index, cell) => {
          returningFromReview.current = !cell.letter;
          dispatch({ type: 'goToQuestion', index });
          if (cell.letter) view.requestFocus(cell.letter);
        }} />
          : visible.section === 'I' ? <QuestionScreen questions={questions} />
          : <Workspace questions={questions} view={view} flush={flush} saveStatus={saveStatus}
            lead={<DirectionsLead exam={questions.exam} blocks={blocks} />} />}
      </AnnotationViewContext.Provider>
    </ExamFrame></div>
    : <InterimScreen phase={phase} onCommand={onCommand} />;
  return <>
    <div class="SittingScreen__announcer" role="status">{ended ? timeUpMessage(ended) : null}</div>
    {screen}
    {onBreak ? <UnscheduledBreak formatClock={formatClock} /> : null}
    {notice}
  </>;
}

/** One value per screen and question, so a change of either can be noticed. */
function screenKey(phase: Phase): string {
  return [phase.kind, 'section' in phase ? phase.section : '', 'index' in phase ? phase.index : ''].join(':');
}

/** Redraws on storage, package and save changes, which the engine's state does not carry. */
function useSessionVersion(session: WindowSession): number {
  const [version, setVersion] = useState(0);
  useEffect(() => session.subscribe(() => setVersion(value => value + 1)), [session]);
  return version;
}

const resumeReasons: Partial<Record<string, keyof typeof text>> = { readOnly: 'openReadOnly', sectionLocked: 'openLocked', wrongPhase: 'openChanged' };

/** Home and Setup share the same deadline reconciliation, including while Setup stays open. */
function useHistory(session: WindowSession) {
  const version = useSessionVersion(session);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const handle = setInterval(() => setNow(Date.now()), HOME_TICK_MS);
    return () => clearInterval(handle);
  }, []);
  const entries = useMemo(() => session.attempts(), [session, version]);
  const model = useMemo(() => homeModel({
    exams: session.exams, entries, packages: id => session.questions(id), failedExams: new Set(session.examErrors.keys()), now: Math.max(now, Date.now())
  }), [session, entries, now]);
  return { version, entries, model };
}

/** Home (S0): the history from the storage binding, the exam cards, and every action home offers. */
function Home({ session }: { session: WindowSession }) {
  const { version, entries, model } = useHistory(session);
  const byId = useMemo(() => new Map(entries.map(row => [row.id, row])), [entries]);
  const [notice, setNotice] = useState<HomeNotice | null>(null);
  const [loadingExam, setLoadingExam] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [focus, setFocus] = useState<HomeFocus>(() => session.returnFocus());
  const usage = useMemo(() => session.saves.usage(), [session, version]);
  const examErrors = Object.fromEntries([...session.examErrors].map(([id, detail]) => [id, t('examLoadFailed', { detail })]));
  /** The exam build Home showed for a row, so Resume and Results open that record and no other. */
  const identity = (id: string): AttemptIdentity | undefined => {
    const row = byId.get(id);
    const attempt = row?.snapshot?.attempt;
    return row && attempt && { examId: attempt.examId, examHash: attempt.examHash, record: row.identity };
  };

  function choose(examId: string) {
    const exam = session.entry(examId);
    if (!exam) return;
    setNotice(null);
    setLoadingExam(examId);
    session.ensureQuestions(exam).then(
      () => { setLoadingExam(null); session.engine.dispatch({ type: 'openSetup', examId }); },
      () => setLoadingExam(null));
  }
  function resume(id: string) {
    setNotice(null);
    const expected = identity(id);
    const result = expected ? session.resume(id, expected) : { ok: false as const, reason: 'invalidPayload' as const };
    if (result.ok) return;
    const reason = text[resumeReasons[result.reason] ?? 'openInvalid'];
    setNotice({ tone: 'error', text: t('openFailed', { reason }), retry: () => resume(id) });
    setFocus({ kind: 'attempt', id });
  }
  function results(id: string) {
    setNotice(null);
    setBusy(true);
    void session.openResults(id, identity(id)).then(outcome => {
      setBusy(false);
      if (outcome.ok) return;
      setNotice({ tone: 'error', text: t('resultsFailed', { detail: outcome.detail }), retry: () => results(id) });
      setFocus({ kind: 'attempt', id });
    });
  }
  async function importFile(file: File): Promise<ImportOutcome> {
    let json: string;
    try { json = await file.text(); } catch { return { kind: 'error', message: text.importUnreadableFile }; }
    return session.importAttempt(json);
  }

  return <HomeScreen model={model} storageAvailable={session.storageAvailable}
    saveFailed={session.saveStatus() === 'failed'}
    budgetWarning={!!usage && (usage.overBudget || usage.largeAttempts.length > 0)}
    notice={notice} loadingExam={loadingExam} examErrors={examErrors} busy={busy} focus={focus}
    onChoose={choose} onResume={resume} onResults={results}
    records={byId} onDelete={id => session.deleteAttempt(byId.get(id)!.identity)}
    onImport={importFile} onRetrySave={() => session.saves.flush()} />;
}

/** Setup (S1) for the exam the engine opened it for. */
function Setup({ session, examId }: { session: WindowSession; examId: string }) {
  const { model } = useHistory(session);
  const exam = session.entry(examId);
  const pack = session.questions(examId);
  const dispatch = useDispatch();
  if (!exam || !pack) return <main class="Pending"><p>{text.screenPending}</p></main>;
  const running = model.unfinished.some(row => row.examId === examId && row.clockRunning);
  return <SetupScreen title={formTitle(exam)} pack={pack} storageAvailable={session.storageAvailable} earlierRunning={running}
    onBack={() => dispatch({ type: 'cancelSetup' })}
    onBegin={(studentName, options) => dispatch({ type: 'startAttempt', studentName, options })} />;
}

/**
 * Results (B3.7) for the finished attempt Home opened, over the answers the session checked for this visit. Return to
 * Home leaves through `exitToHome`, which requests a save and makes Home focus this attempt's Results (DEC-31, B3.1);
 * the session releases the answers as the phase changes. A superseded window keeps the screen, read-only, under the
 * notice whose Continue here reopens Results over the newest judgments.
 */
function Results({ session, questions }: { session: WindowSession; questions: QuestionPackage }) {
  const attemptId = useEngineState(state => state.attempt?.id ?? null);
  const examId = useEngineState(state => state.attempt?.examId ?? null);
  const readOnly = useEngineState(state => state.readOnly);
  const dispatch = useDispatch();
  const answers = session.resultsAnswers();
  const exam = examId === null ? undefined : session.entry(examId);
  if (!answers || attemptId === null) return null;
  const file = session.attempts().find(row => row.id === attemptId)?.file;
  const saveStatus = readOnly ? 'superseded' : session.saveStatus(attemptId);
  return <ResultsScreen questions={questions} answers={answers} form={exam ? formTitle(exam) : questions.title}
    saveStatus={saveStatus} file={file}
    onRetrySave={() => session.saves.flush()} onHome={() => { dispatch({ type: 'exitToHome' }); }}
    notice={<ReadOnlyNotice readOnly={readOnly} copies={readOnly ? session.recoveryFiles() : []}
      onContinue={() => session.continueHere().ok} />} />;
}

/**
 * The phase-to-screen switch (ADR 0001 section 2). Home and Setup are #90's; Results is #95's; every other phase of an
 * open attempt is the sitting's, which draws the frame or a stand-in for it.
 */
function Screens({ session }: { session: WindowSession }) {
  useSessionVersion(session);
  const phase = useEngineState(state => state.phase);
  const examId = useEngineState(state => state.attempt?.examId ?? null);
  const attemptId = useEngineState(state => state.attempt?.id ?? null);
  const readOnly = useEngineState(state => state.readOnly);
  const dispatch = useDispatch();
  const questions = examId === null ? undefined : session.questions(examId);
  if (phase.kind === 'home') return <Home session={session} />;
  if (phase.kind === 'setup') return <Setup session={session} examId={phase.examId} />;
  if (phase.kind === 'results' && questions && session.resultsAnswers()) return <Results session={session} questions={questions} />;
  if (questions) {
    const saveStatus = readOnly ? 'superseded' : session.saveStatus(attemptId ?? undefined);
    return <SittingScreen key={attemptId} questions={questions} session={session}
      flush={session.saves.flush} saveStatus={saveStatus} />;
  }
  return <InterimScreen phase={phase} onCommand={(command: Command) => { dispatch(command); }}
    notice={<ReadOnlyNotice readOnly={readOnly} copies={readOnly ? session.recoveryFiles() : []}
      onContinue={() => session.continueHere().ok} />} />;
}

/** One window's session for the page's whole life: the engine, the storage binding and the 250 ms ticker. */
function Window({ exams }: { exams: CatalogueEntry[] }) {
  const [session] = useState(() => createWindowSession(exams));
  useEffect(() => {
    const stop = startTicker(session.engine, window, commitResponseInput);
    void session.prepare();
    return () => { stop(); session.dispose(); };
  }, [session]);
  return <EngineContext.Provider value={session.engine}><Screens session={session} /></EngineContext.Provider>;
}

/**
 * The page root. A catalogue that cannot be used ends in a sentence on screen; otherwise the window opens on home,
 * and nothing reopens until the student chooses Resume (DEC-29).
 */
export function Root({ catalogue }: { catalogue: unknown }) {
  const reading = useMemo(() => catalogue === undefined ? null : readCatalogue(catalogue), [catalogue]);
  if (!reading?.ok) return <App catalogue={catalogue} />;
  return <Window exams={reading.exams} />;
}
