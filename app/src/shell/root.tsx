import type { VNode } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { partLetters, type Command, type Engine, type Phase, type QuestionPackage } from '../engine';
import { LineReaderMask, useLineReader } from '../components';
import { allowsNativeContextMenu } from '../components/focus';
import { commitResponseInput } from './hooks/response-editor';
import { qualifiedFormTitle, readCatalogue } from '../content/exam-catalogue';
import { createExamDataLoader, type ExamDataLoader } from '../content/loader';
import type { CatalogueEntry } from '../content/types';
import type { AnnotationStore } from '../annotations';
import { useAnnotateTool } from '../screens/annotate';
import { questionModel, QuestionScreen } from '../screens/question';
import { Navigator, ReviewPage, useNavigatorState } from '../screens/navigator';
import { createWorkspaceView, Workspace, type WorkspaceView } from '../screens/workspace';
import { DirectionsLead, DirectionsPanel, DirectionsScrim, introModel, SectionIntro, sectionDirections, useDirections } from '../screens/frame';
import { BreakScreen, breakCommand, breakModel, EarlyEndDialog, earlyEndModel } from '../screens/frame';
import { HelpDialog, UnscheduledBreak, beneathBreak, useMoreTools } from '../screens/more';
import { Completion, type CompletionProps } from '../screens/completion';
import { ExamFrame, formatClock, frameModel, TIME_UP_MS, TimeUp, timeUpMessage, type FrameModel } from '../screens/frame';
import { CalculatorStores, useCalculatorTool } from '../calculator/ui';
import { HomeScreen, homeModel, resolveSelection, type HomeFocus, type HomeNotice, type HomeSelection, type HomeTrainer, type ImportOutcome } from '../screens/home';
import { InterimScreen } from '../screens/interim';
import { ResultsScreen } from '../screens/results';
import { SetupScreen } from '../screens/setup';
import { ReadOnlyNotice } from '../screens/window';
import { t, text } from '../text/catalogue';
import { sameRecord } from '../storage';
import { App } from './app';
import { AnnotationViewContext, EngineContext, useDispatch, useEngine, useEngineState } from './hooks';
import { useShortcuts } from './keys';
import { lineReaderShown } from './reader';
import { sittingShortcuts } from './sitting-keys';
import { createWindowSession, type AttemptIdentity, type WindowSession } from './session';
import { startTicker } from './ticker';
import { openablePlans, readPlanCatalogue } from '../content/plan-catalogue';
import { EXAM_PROFILES } from '../content/generated/profiles';
import { isPlanFile, usePlanHost, type PlanHost } from './plan-host';
import { maxPlanFileBytes } from '../storage/plan-attempts';
import { downloadTrainerLog } from '../storage/files';
import { noteTrainer, opensInTrainer } from './opening';
import { TrainerHost } from './trainer-host';
import { TrainerStrikeKeys } from './trainer-keys';
import { createTrainerMocks, type MockSources } from './trainer-mocks';

/** How much of an attempt file over the version 2 limit Home reads to tell a legacy file from any other. */
const FILE_HEAD_BYTES = 64;
/** The start of a legacy attempt file as the legacy export writes it, whitespace allowed: its format, then version 1. */
const LEGACY_FILE_HEAD = /^\uFEFF?\s*\{\s*"format"\s*:\s*"apcy-attempt"\s*,\s*"version"\s*:\s*1\s*[,}]/;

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
const NO_ANNOTATIONS: AnnotationStore = Object.freeze({});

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
 * options allow it. The scheduled break (#91) and completion (#94) follow the time-up hand-off without the frame.
 * A polite live region, always present, says the time-up message.
 *
 * The line reader (#88) covers the content band for single questions. Split questions and Section II draw their
 * own mask in the active reading pane. All three share the switch and the shell's shortcut.
 *
 * Every command a screen sends goes through `useDispatch`, which first reads unfinished response input into the
 * engine (DEC-58). In Section II, Back and Next, the parts menu and the review letters also put focus in the chosen
 * part's editor (DEC-59, DEC-60) through the workspace's view state, which this screen keeps for the whole sitting so
 * the source tab and scroll positions survive the review page (DEC-54, DEC-55).
 */
type SittingSession = Pick<WindowSession, 'takeRestoreWarning' | 'recoveryFiles' | 'continueHere'>;
export function SittingScreen({ questions, session, flush, saveStatus, recovery, checkOwnership, calculatorStores: windowStores }: {
  questions: QuestionPackage; session: SittingSession; flush?: () => void; saveStatus?: ReturnType<WindowSession['saveStatus']>;
  recovery?: CompletionProps['recovery']; checkOwnership?: () => void;
  /** The window's calculator stores, one per attempt, so leaving a sitting and resuming it keeps its calculator. */
  calculatorStores?: CalculatorStores;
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
  // The annotate tool reads and writes the engine's annotations (#85); a plan sitting passes its session's (#452).
  const annotationStore = useEngineState(state => state.attempt?.annotations ?? NO_ANNOTATIONS, Object.is);
  const ended = useTimeUp(engine, onBreak ? null : model);
  const intro = useEngineState(state => introModel(state, questions));
  const rest = useEngineState(breakModel);
  const earlyEnd = useEngineState(earlyEndModel);
  const ending = useEarlyEnd(!!earlyEnd && !ended && !readOnly);
  const [noticeDismissed, setNoticeDismissed] = useState(false);
  const [completionHelp, setCompletionHelp] = useState(false);
  useLayoutEffect(() => { if (readOnly) setCompletionHelp(false); }, [readOnly]);
  // DEC-14: Directions (button or chord) discards an open draft. The covered footer cannot host a navigator.
  const annotate = useAnnotateTool({ resetKey: readOnly ? null : place, store: annotationStore, readOnly, write: dispatch });
  const directions = useDirections(readOnly || onBreak ? null : model?.section ?? null, () => { annotate.close(); more.close(); });
  const menuAvailable = Boolean(model?.position) && !readOnly && !directions.open && !annotate.open;
  const menu = useNavigatorState(menuAvailable);
  // Focus the requested editor after the parts menu releases the inert workspace.
  const partJump = useRef<string | null>(null);
  useLayoutEffect(() => {
    const letter = partJump.current;
    if (menu.open || !letter) return;
    partJump.current = null;
    if (openPart(engine, questions) === letter) view.requestFocus(letter);
  }, [menu.open, engine, questions, view]);
  const more = useMoreTools({ onOpen: () => { directions.close(); menu.close(); annotate.close(); } });
  // #347, #350: the Calculator tool, where the open part's tools allow one: the frame's own rule (`model.tools`), and
  // never in a legacy two-section sitting (DEC-15), so a Cybersecurity sitting draws no Calculator control or panel.
  // Each attempt has its own calculator state; losing access (time up, a break, a read-only window) unmounts the panel
  // and cancels its work. A legacy attempt has no calculator in its stored shape, so the stores are the window's (one
  // per attempt): leaving through Exit and resuming from Home in the same window keeps them (#349, G5). A plan sitting
  // keeps its calculator with the attempt itself (plan-sitting.tsx).
  const attemptId = useEngineState(state => state.attempt?.id ?? null);
  const calculatorStores = useMemo(() => windowStores ?? new CalculatorStores(), [windowStores]);
  const calculator = useCalculatorTool({
    policy: model?.tools.find(tool => tool.id === 'calculator')?.mode ?? 'off', attempt: attemptId, stores: calculatorStores,
    blocked: readOnly || !!ended || onBreak || !model
  });
  // A review cell disappears on activation. Focus the newly mounted position
  // button so keyboard users hear the destination and can reopen the grid.
  const returningFromReview = useRef(false);
  const pill = useRef<HTMLButtonElement | null>(null);
  const questionButton = (button: HTMLButtonElement | null) => {
    pill.current = button;
    if (button && returningFromReview.current) {
      returningFromReview.current = false;
      button.focus();
    }
  };
  const content = useRef<HTMLElement>(null);
  const lineReader = useEngineState(state => lineReaderShown(beneathBreak(state)));
  const panes = split || (!!model?.position && model.section === 'II');
  const reader = useLineReader(content, lineReader && !panes);
  const onAnnotate = () => { more.close(); if (annotate.activate()) directions.close(); };
  const live = useRef({ framed: false, directions, menuAvailable, menu, annotate, ending, more, onAnnotate });
  live.current = { framed: !!model && !ended && !onBreak, directions, menuAvailable, menu, annotate, ending, more, onAnnotate };
  const shortcuts = useMemo(() => sittingShortcuts({
    engine, questions, dispatch: onCommand,
    framed: () => live.current.framed,
    directionsOpen: () => live.current.directions.open,
    sheetOpen: () => live.current.annotate.open,
    toggleDirections: () => live.current.directions.toggle(),
    menuAvailable: () => live.current.menuAvailable,
    toggleMenu: () => {
      const { menu: current, more: tools } = live.current;
      if (!current.open) tools.close();
      current.toggle();
      if (current.open) pill.current?.focus({ preventScroll: true });
    },
    annotate: () => live.current.onAnnotate(),
    endSection: () => live.current.ending.show(),
    showMore: view => {
      if (document.activeElement?.closest('.Navigator__popover')) pill.current?.focus({ preventScroll: true });
      live.current.more.show(view);
    },
  }), [engine, questions, view]);
  useShortcuts(shortcuts, place);
  // Mount the live region empty before inserting a warning the resume itself made due (DEC-24).
  const [deferWarning, setDeferWarning] = useState(() => session.takeRestoreWarning());
  useEffect(() => { if (deferWarning) setDeferWarning(false); }, [deferWarning]);
  const visible = deferWarning && model?.timer?.noticeOpen
    ? { ...model, timer: { ...model.timer, noticeOpen: false } } : model;
  // DEC-59: Back and Next focus the adjacent part's editor; Back from S9 opens part E (DEC-46) and focuses it too.
  function onCommand(command: Command) {
    const result = dispatch(command);
    if (!result.ok || (command.type !== 'next' && command.type !== 'back')) return;
    const part = openPart(engine, questions);
    if (part) view.requestFocus(part);
  }
  const notice = <ReadOnlyNotice readOnly={readOnly} transitioning={!!ended}
    copies={readOnly ? session.recoveryFiles() : []}
    onContinue={() => session.continueHere().ok} />;
  const blocks = model ? sectionDirections(questions, model.section) : [];
  const overlay = more.overlay ?? (directions.open ? <DirectionsScrim onPress={directions.close} />
    : ending.open && earlyEnd ? <EarlyEndDialog model={earlyEnd} onCancel={ending.close}
      onConfirm={() => { ending.close(); dispatch({ type: 'endSection', confirmed: true }); }} />
    : null);
  const screen = ended ? <TimeUp model={ended} />
    : phase.kind === 'finished' ? <>
      <Completion save={saveStatus ?? null} recovery={recovery}
        onHelp={() => setCompletionHelp(true)} onRetry={() => flush?.()}
        onReturnHome={() => {
          // Both routes recheck before exit. The phase change forces the finished snapshot to storage (DEC-31).
          checkOwnership?.();
          dispatch({ type: 'exitToHome' });
        }} />
      {completionHelp && !readOnly ? <HelpDialog finished onClose={() => setCompletionHelp(false)} /> : null}
    </>
    // R17, DEC-26: one activation opens Section II directly; the engine ignores any repeat once it has begun.
    : intro ? <SectionIntro model={intro} onStart={() => { dispatch({ type: 'beginSection' }); }} />
    : rest ? <BreakScreen model={rest} onContinue={() => { dispatch(breakCommand(rest)); }} />
    : visible ? <div class="SittingFrame" inert={onBreak}><ExamFrame model={visible} panes={panes} onCommand={onCommand}
      contentRef={content} contentOverlay={reader === null ? null : <LineReaderMask top={reader} />}
      onDismissWindowNotice={noticeDismissed ? undefined : () => setNoticeDismissed(true)}
      moreMenu={more.menu}
      navigatorPopover={menu.open ? <Navigator questions={questions} onClose={menu.close}
        onJump={cell => { partJump.current = cell.letter ?? null; }} /> : null}
      sheetOpen={annotate.open}
      calculatorPanel={calculator.panel} calculatorDocked={calculator.docked}
      controls={{ questionButton, navigatorOpen: menu.open, onNavigator: () => { more.close(); menu.toggle(); }, directionsOpen: directions.open, onDirections: directions.toggle,
        moreOpen: more.open, onMore: more.toggle, moreRef: more.moreRef,
        onEndSection: ending.show, annotateMuted: annotate.open, onAnnotate,
        calculatorOpen: calculator.open, calculatorRef: calculator.buttonRef,
        onTool: tool => { if (tool !== 'calculator') return; more.close(); calculator.toggle(); } }}
      directionsPanel={directions.open ? <DirectionsPanel section={visible.section} title={visible.title}
        exam={questions.exam} blocks={blocks} onClose={directions.close} /> : null}
      modalOpen={!!more.view || (ending.open && !directions.open)} overlay={<>{overlay}{annotate.overlay}</>}>
      <AnnotationViewContext.Provider value={annotate.view}>
        {!visible.position ? <ReviewPage questions={questions} onChoose={(index, cell) => {
          returningFromReview.current = !cell.letter;
          dispatch({ type: 'goToQuestion', index });
          if (cell.letter) view.requestFocus(cell.letter);
        }} />
          : visible.section === 'I' ? <QuestionScreen questions={questions} lineReader={lineReader} />
          : <Workspace questions={questions} view={view} lineReader={lineReader} flush={flush} saveStatus={saveStatus}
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
function useHistory(session: WindowSession, plans?: PlanHost) {
  const version = useSessionVersion(session);
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const handle = setInterval(() => setNow(Date.now()), HOME_TICK_MS);
    return () => clearInterval(handle);
  }, []);
  const entries = useMemo(() => session.attempts(), [session, version]);
  const forms = plans?.forms;
  const model = useMemo(() => homeModel({
    exams: session.exams, entries, packages: id => session.questions(id), failedExams: new Set(session.examErrors.keys()), now: Math.max(now, Date.now()),
    plans: forms,
  }), [session, entries, now, JSON.stringify(forms ?? [])]);
  return { version, entries, model };
}

/**
 * Home (S0): the history from the storage binding, the exam cards, and every action home offers. Versioned forms (#435)
 * are listed beside the legacy ones from the plan host, which opens their setup and sittings.
 */
function Home({ session, plans, trainer }: { session: WindowSession; plans?: PlanHost; trainer: HomeTrainer }) {
  const { version, entries, model } = useHistory(session, plans);
  const byId = useMemo(() => new Map(entries.map(row => [row.id, row])), [entries]);
  const [loadingExam, setLoadingExam] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [focus, setFocus] = useState<HomeFocus>(() => {
    const target = session.returnFocus();
    if (target?.kind !== 'attempt') return target;
    // The exit flush can discover a replacement before its storage event arrives.
    const row = byId.get(target.id);
    return row?.status === 'ready' && (row.memoryOnly || session.saves.ownsSavedRecord(target.id))
      ? { ...target, record: row.identity, examId: row.snapshot?.attempt.examId, examHash: row.snapshot?.attempt.examHash } : { kind: 'heading' };
  });
  const [returnRecord] = useState(() => focus?.kind === 'attempt' ? byId.get(focus.id) : undefined);
  // The program and edition listed (#341): the exam Home returns to, else the window's last choice, else the first.
  const [selection, setSelection] = useState<HomeSelection | null>(() => {
    const examId = focus?.kind === 'choose' ? focus.id : focus?.kind === 'attempt' ? byId.get(focus.id)?.snapshot?.attempt.examId : undefined;
    return resolveSelection(model.programs, session.homeSelection(), examId);
  });
  const select = (next: HomeSelection) => { session.selectHome(next); setSelection(next); };
  // Back from a plan setup or sitting: list the form's program and edition and focus its Choose or Resume. The request
  // is taken once, so a later return to Home from anything else (a legacy setup, say) is not sent to the plan again.
  const planFocus = plans?.focus;
  useEffect(() => {
    if (!planFocus) return;
    plans!.focusTaken();
    if (planFocus.kind === 'heading') return;
    const card = model.exams.find(exam => planFocus.kind === 'plan' ? exam.plan?.attempts.some(row => row.id === planFocus.id) : exam.id === planFocus.id);
    if (card) select({ program: card.program, edition: card.edition });
    setFocus(planFocus);
  }, [planFocus]);
  const [notice, setNotice] = useState<HomeNotice | null>(() => focus?.kind === 'heading' && session.saves.hasConflictCopies()
    ? { tone: 'error', text: text.homeSaveConflicts } : null);
  const usage = useMemo(() => session.saves.usage(), [session, version]);
  const examErrors = { ...Object.fromEntries([...session.examErrors].map(([id, detail]) => [id, t('examLoadFailed', { detail })])), ...plans?.errors };
  /** The exam build Home showed for a row, so Resume and Results open that record and no other. */
  const identity = (id: string): AttemptIdentity | undefined => {
    const row = byId.get(id);
    const attempt = row?.snapshot?.attempt;
    return row && attempt && { examId: attempt.examId, examHash: attempt.examHash, record: row.identity };
  };

  // One form opens at a time: while a legacy form's questions load, every other launch on Home waits (see `busy`
  // below), and a plan launch supersedes a load still outstanding, whose setup then never opens.
  const launch = useRef(0);
  function choose(examId: string) {
    const exam = session.entry(examId);
    if (!exam) return;
    setNotice(null);
    setLoadingExam(examId);
    const ticket = ++launch.current;
    session.ensureQuestions(exam).then(
      () => {
        if (ticket !== launch.current) return;
        setLoadingExam(null);
        session.engine.dispatch({ type: 'openSetup', examId });
      },
      () => { if (ticket === launch.current) setLoadingExam(null); });
  }
  /** A plan launch: any legacy load still outstanding is superseded first. */
  const superseding = <A extends unknown[]>(open: ((...args: A) => void) | undefined) => open && ((...args: A) => {
    launch.current++;
    setLoadingExam(null);
    open(...args);
  });
  function resume(id: string) {
    setNotice(null);
    const expected = identity(id);
    const result = expected ? session.resume(id, expected) : { ok: false as const, reason: 'invalidPayload' as const };
    if (result.ok) return;
    const reason = text[resumeReasons[result.reason] ?? 'openInvalid'];
    setNotice({ tone: 'error', text: t('openFailed', { reason }), retry: () => resume(id) });
    setFocus(expected ? { kind: 'attempt', id, ...expected } : { kind: 'heading' });
  }
  function results(id: string) {
    setNotice(null);
    setBusy(true);
    const expected = identity(id);
    void session.openResults(id, expected).then(outcome => {
      setBusy(false);
      if (outcome.ok) return;
      setNotice({ tone: 'error', text: t('resultsFailed', { detail: outcome.detail }), retry: () => results(id) });
      setFocus(expected ? { kind: 'attempt', id, ...expected } : { kind: 'heading' });
    });
  }
  function retrySave() {
    // A retry can save a different sitting after this one became an export-only copy.
    const pending = returnRecord?.memoryOnly && returnRecord.status === 'ready' &&
      session.saves.hasFailures(returnRecord.id) &&
      sameRecord(returnRecord.identity, session.saves.record(returnRecord.id).identity);
    session.saves.flush();
    const status = session.saveStatus();
    if (status === 'failed') return;
    if (session.saves.hasConflictCopies()) setNotice({ tone: 'error', text: text.homeSaveConflicts });
    else if (status === 'saved') setNotice({ tone: 'info', text: text.homeSaveRetried });
    setFocus(status === 'saved' && pending && session.saves.ownsSavedRecord(returnRecord.id)
      ? { kind: 'attempt', id: returnRecord.id } : { kind: 'heading' });
  }
  /**
   * A chosen attempt file, read once. A version 2 file is a versioned form's attempt (#340), imported by the plan store
   * and bounded at 2 MiB, so a file over that size is refused before it is read: only its first bytes are, to tell a
   * legacy (version 1) file, which has no bound and is imported as before, from any other.
   */
  async function importFile(file: File): Promise<ImportOutcome> {
    const unreadable = { kind: 'error' as const, message: text.importUnreadableFile };
    if (plans && file.size > maxPlanFileBytes) {
      let head: string;
      try { head = await file.slice(0, FILE_HEAD_BYTES).text(); } catch { return unreadable; }
      if (!LEGACY_FILE_HEAD.test(head)) return { kind: 'error', message: text.importTooLarge };
    }
    let json: string;
    try { json = await file.text(); } catch { return unreadable; }
    if (plans && file.size <= maxPlanFileBytes && isPlanFile(json)) return plans.importJson(json);
    return session.importAttempt(json);
  }

  return <HomeScreen model={model} storageAvailable={session.storageAvailable}
    saveFailed={session.saveStatus() === 'failed'}
    budgetWarning={!!usage && (usage.overBudget || usage.largeAttempts.length > 0)}
    notice={notice} loadingExam={loadingExam ?? plans?.loading ?? null} examErrors={examErrors}
    busy={busy || !!plans?.loading || loadingExam !== null} focus={focus}
    selection={selection} onSelect={select} trainer={trainer}
    onChoose={choose} onResume={resume} onResults={results} onChoosePlan={superseding(plans?.choose)} onResumePlan={superseding(plans?.resume)}
    records={byId} onDelete={id => session.deleteAttempt(byId.get(id)!.identity)}
    onImport={importFile} onRetrySave={retrySave} />;
}

/** Setup (S1) for the exam the engine opened it for. */
function Setup({ session, examId }: { session: WindowSession; examId: string }) {
  const { model } = useHistory(session);
  const exam = session.entry(examId);
  const pack = session.questions(examId);
  const dispatch = useDispatch();
  if (!exam || !pack) return <main class="Pending"><p>{text.screenPending}</p></main>;
  const running = model.unfinished.some(row => row.examId === examId && row.clockRunning);
  return <SetupScreen title={qualifiedFormTitle(exam, session.exams)} pack={pack} storageAvailable={session.storageAvailable} earlierRunning={running}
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
  const saveStatus = readOnly ? 'superseded' : session.saveStatus(attemptId);
  return <ResultsScreen questions={questions} answers={answers} form={exam ? qualifiedFormTitle(exam, session.exams) : questions.title}
    saveStatus={saveStatus} file={{ id: attemptId, prepare: session.completionFile }}
    onRetrySave={() => session.saves.flush()} onHome={() => { dispatch({ type: 'exitToHome' }); }}
    notice={<ReadOnlyNotice readOnly={readOnly} copies={readOnly ? session.recoveryFiles() : []}
      onContinue={() => session.continueHere().ok} />} />;
}

/**
 * The phase-to-screen switch (ADR 0001 section 2). Home and Setup are #90's; Results is #95's; every other phase of an
 * open attempt is the sitting's, which draws the frame or a stand-in for it.
 */
function Screens({ session, plans, trainer, calculatorStores }: { session: WindowSession; plans?: PlanHost; trainer: HomeTrainer; calculatorStores: CalculatorStores }) {
  useSessionVersion(session);
  const phase = useEngineState(state => state.phase);
  const examId = useEngineState(state => state.attempt?.examId ?? null);
  const attemptId = useEngineState(state => state.attempt?.id ?? null);
  const readOnly = useEngineState(state => state.readOnly);
  const dispatch = useDispatch();
  const questions = examId === null ? undefined : session.questions(examId);
  if (phase.kind === 'home') return <Home session={session} plans={plans} trainer={trainer} />;
  if (phase.kind === 'setup') return <Setup session={session} examId={phase.examId} />;
  if (phase.kind === 'results' && questions && session.resultsAnswers()) return <Results session={session} questions={questions} />;
  if (questions) {
    const saveStatus = readOnly ? 'superseded' : session.saveStatus(attemptId ?? undefined);
    return <SittingScreen key={attemptId} questions={questions} session={session} calculatorStores={calculatorStores}
      recovery={phase.kind === 'finished' ? session.completionFile() : undefined} checkOwnership={session.saves.checkOwnership}
      flush={session.saves.flush} saveStatus={saveStatus} />;
  }
  return <InterimScreen phase={phase} onCommand={(command: Command) => { dispatch(command); }}
    notice={<ReadOnlyNotice readOnly={readOnly} copies={readOnly ? session.recoveryFiles() : []}
      onContinue={() => session.continueHere().ok} />} />;
}

/** One window's session for the page's whole life: the engine, the storage binding and the 250 ms ticker. */
function Window({ exams, loader, plans, trainer }: { exams: CatalogueEntry[]; loader: ExamDataLoader; plans?: PlanHost; trainer: HomeTrainer }) {
  const [session] = useState(() => createWindowSession(exams, { loader }));
  const [calculatorStores] = useState(() => new CalculatorStores());
  useEffect(() => {
    const stop = startTicker(session.engine, window, commitResponseInput);
    void session.prepare();
    return () => { stop(); session.dispose(); };
  }, [session]);
  return <EngineContext.Provider value={session.engine}><Screens session={session} plans={plans} trainer={trainer} calculatorStores={calculatorStores} /></EngineContext.Provider>;
}

/**
 * The Trainer over the window (#531). The window stays mounted and hidden beneath, as under a plan sitting, so its
 * clocks and records go on; coming back puts focus on Home's Trainer button. The app opens in the Trainer when that was
 * used last, and then `homeMade` is false, since the window beneath has nothing to do, until Home is first asked for.
 */
function useTrainer(sources: Omit<MockSources, 'storage'>): { home: HomeTrainer; homeMade: boolean; screen: VNode | null } {
  const [byItself, setByItself] = useState(() => opensInTrainer(Date.now()));
  const [open, setOpen] = useState(byItself);
  const homeMade = useRef(!open);
  if (!open) homeMade.current = true;
  const [mocks] = useState(() => createTrainerMocks({ ...sources, storage: () => localStorage }));
  const buttonRef = useRef<HTMLButtonElement>(null);
  const returning = useRef(false);
  useLayoutEffect(() => {
    noteTrainer(open);
    if (!open && returning.current) buttonRef.current?.focus();
    returning.current = open;
  }, [open]);
  return {
    home: { buttonRef, onOpen: () => setOpen(true) }, homeMade: homeMade.current,
    screen: open ? <><TrainerStrikeKeys /><TrainerHost onHome={() => { setByItself(false); setOpen(false); }} byItself={byItself} saveFile={downloadTrainerLog} mocks={mocks} /></> : null,
  };
}

/**
 * The page root. A catalogue that cannot be used ends in a sentence on screen; otherwise the window opens on home, or in
 * the Trainer when that was used last (#674), and no sitting reopens until the student chooses Resume (DEC-29). Versioned forms from the build's plan catalogue
 * (#435) are listed on the same Home; their setup and sitting take the window while open, over the legacy window,
 * which keeps its own state beneath. A window with plans but no legacy catalogue lists the plans alone.
 */
export function Root({ catalogue, planCatalogue }: { catalogue: unknown; planCatalogue?: unknown }) {
  const entries = useMemo(() => openablePlans(readPlanCatalogue(planCatalogue), EXAM_PROFILES), [planCatalogue]);
  const reading = useMemo(() => catalogue === undefined ? null : readCatalogue(catalogue), [catalogue]);
  const exams = reading?.ok ? reading.exams : catalogue === undefined && entries.length ? [] : null;
  if (!exams) return <App catalogue={catalogue} />;
  if (!entries.length) return <LegacyWindow exams={exams} />;
  return <PlanWindow exams={exams} entries={entries} />;
}

function LegacyWindow({ exams }: { exams: CatalogueEntry[] }) {
  const [loader] = useState(() => createExamDataLoader());
  const trainer = useTrainer({ exams, examLoader: loader, plans: [], planLoader: null });
  return <>
    {trainer.homeMade ? <div hidden={!!trainer.screen}><Window exams={exams} loader={loader} trainer={trainer.home} /></div> : null}
    {trainer.screen}
  </>;
}

function PlanWindow({ exams, entries }: { exams: CatalogueEntry[]; entries: Parameters<typeof usePlanHost>[0] }) {
  const [loader] = useState(() => createExamDataLoader());
  const plans = usePlanHost(entries);
  const trainer = useTrainer({ exams, examLoader: loader, plans: entries, planLoader: plans.loader });
  return <>
    {trainer.homeMade ? <div hidden={!!plans.screen || !!trainer.screen}><Window exams={exams} loader={loader} plans={plans} trainer={trainer.home} /></div> : null}
    {plans.screen}
    {trainer.screen}
  </>;
}
