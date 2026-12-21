import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import {
  annotationsFor, parsePlanScope, planAnnotationEdit, planAnnotationStore, planScope, planSurface, type AnnotationCommand,
  type AnnotationStore,
} from '../annotations';
import { CalculatorStores, useCalculatorTool } from '../calculator/ui';
import { Checkbox, Dialog, Icon, IconButton, Menu, Pill, Separator, SPLIT_RATIO, SplitPanes, TextButton, type MenuItem } from '../components';
import { optionLetters, type SubjectPart } from '../content/subject';
import type { Command, OptionId } from '../engine';
import type { CalculatorState as PlanCalculatorState, PlanCommand, PlanItemState, PlanSession, PlanState } from '../engine/plan-session';
import { maxPlanStringLength, maxTypedResponseLength } from '../engine/validation';
import { PlanBlocks, type FigureSource } from '../render';
import { versionedWithSeparateStops } from '../render/VersionedBlocks';
import { paragraphs } from '../render/versioned-plan';
import {
  BreakScreen, DirectionsPanel, DirectionsScrim, EarlyEndDialog, ExamFrame, formatClock, partTitle, PartIntro, useReferenceTool,
} from '../screens/frame';
import { UnscheduledBreakView } from '../screens/more';
import { NavigatorPopover, ReviewCard, type GridCell } from '../screens/navigator';
import { useAnnotateTool, type WholeBlocks } from '../screens/annotate';
import { PlanAction, PlanAlert, PlanPage } from '../screens/plan';
import { Choices, NumericResponse, PaperParts, PaperResponse, TypedResponse, type ChoiceState, type Question } from '../screens/question';
import { t, text } from '../text/catalogue';
import { useShortcuts } from './keys';
import {
  activePart, includedName, nextEnds, ownerOf, partsDone, planBreak, planDirectionLines, planEarlyEnd, planFrameView, planIntroTime,
  planLeaveWords, planNavigatorGrid, planReviewGrid, routed, sectionHeading, sittingSubject, type PlanPolicy, type PlanQuestion,
} from './plan-frame';
import { regionShortcuts } from './sitting-keys';

/** What the shell gives the sitting to draw its results with: the session, its state and the way to judge a criterion. */
export interface PlanResultsView {
  session: PlanSession;
  state: PlanState;
  onJudge: (id: string, criterion: string, value: 0 | 1 | null) => Promise<boolean>;
  /** The package the prompts' figures come from (ADR 0008). */
  figures?: FigureSource;
}

type Send = (command: PlanCommand) => Promise<boolean>;
type ToolPolicy = { calculator?: PlanPolicy['tools']['calculator']; reference?: true };

export interface PlanSittingProps {
  session: PlanSession;
  /** The form's name as Home lists it. */
  title: string;
  /**
   * The package the prompts' figures come from (ADR 0008): the catalogue entry's directory and the manifest's figure
   * inventory. Every view of a prompt draws its figures from it: the open prompt, an included prompt, a prompt reopened
   * from review and the results.
   */
  figures?: FigureSource;
  /** The results of a finished sitting. The shell supplies the results screen's. */
  results?: (view: PlanResultsView) => ComponentChildren;
  /** Back to Home. The attempt has already been left, or this window no longer owns it. */
  onLeave: () => void;
  onExport?: () => Promise<boolean>;
  /** A note about how the attempt opened, such as calculator settings that were reset. */
  notice?: string;
  /** The attempt is kept in this window only, as when storage is unavailable: the pages say so rather than "this device". */
  memoryOnly?: boolean;
  /**
   * A stand-in drawn above the open prompt for the part's tool policy, for a harness that reads the policy itself. The
   * frame's own policy tools, the calculator's panel among them (#350), are drawn either way.
   */
  tools?: (policy: ToolPolicy) => ComponentChildren;
}

const TICK_MS = 250;
// The `data-plan-screen` values the browser tests read: fixed attribute values, not words shown.
const SCREENS = { takeover: 'takeover', left: 'left', error: 'error', finished: 'finished', waiting: 'waiting' } as const;

/** The session's state, redrawn on each change it publishes. */
function useSessionState(session: PlanSession): PlanState {
  const [state, setState] = useState(session.getState);
  useLayoutEffect(() => {
    const sync = () => setState(session.getState());
    const unsubscribe = session.subscribe(sync);
    sync();
    return unsubscribe;
  }, [session]);
  return state;
}

/** The sitting's clock: a tick every 250 ms and on return to the page, and a clock flush as the page hides. */
function useTicker(session: PlanSession) {
  useEffect(() => {
    const tick = () => { void session.dispatch({ type: 'tick' }); };
    const flush = () => { void session.dispatch({ type: 'flush' }); };
    const handle = window.setInterval(tick, TICK_MS);
    window.addEventListener('pageshow', tick);
    window.addEventListener('pagehide', flush);
    document.addEventListener('visibilitychange', flush);
    return () => {
      window.clearInterval(handle);
      window.removeEventListener('pageshow', tick);
      window.removeEventListener('pagehide', flush);
      document.removeEventListener('visibilitychange', flush);
    };
  }, [session]);
}

/**
 * State that belongs to the screen it was set on: once the screen changes it reads as `initial` again, in the same
 * render. An effect would close a panel or dialog only after paint, so a dialog opened on a new screen before then
 * would be shut by the screen it was opened on.
 */
function useScreenState<T>(screen: string, initial: T): [T, (next: T | ((current: T) => T)) => void] {
  const [held, setHeld] = useState<{ screen: string; value: T }>({ screen, value: initial });
  const set = (next: T | ((current: T) => T)) => setHeld(current => {
    const base = current.screen === screen ? current.value : initial;
    return { screen, value: typeof next === 'function' ? (next as (current: T) => T)(base) : next };
  });
  return [held.screen === screen ? held.value : initial, set];
}

/** The text of a typed response: its paragraphs, one per line. */
const typedText = (response: PlanItemState['response']) => response && typeof response === 'object' && 'paragraphs' in response
  ? response.paragraphs.map(paragraph => paragraph.runs.map(run => run.text).join('')).join('\n') : '';

/** Typed text as a response document: a paragraph per line, with no marks. */
const typedDoc = (value: string) => ({
  v: 1 as const, paragraphs: value.split('\n').map(line => ({ indent: 0, runs: line ? [{ text: line, marks: [] }] : [] })),
});

/**
 * A paste that would take a field past its limit is refused whole, before it lands, and the student is told; a paste
 * that fits is left to the field.
 */
function guardPaste(event: ClipboardEvent, field: HTMLInputElement | HTMLTextAreaElement, limit: number, refuse: () => void) {
  const pasted = event.clipboardData?.getData('text/plain') ?? '';
  const inserted = field instanceof HTMLTextAreaElement ? pasted.replace(/\r\n?/g, '\n') : pasted.replace(/[\r\n]/g, '');
  const selected = (field.selectionEnd ?? 0) - (field.selectionStart ?? 0);
  if (field.value.length - selected + inserted.length > limit) {
    event.preventDefault();
    refuse();
  }
}

/**
 * What the open prompt paints of the attempt's highlights (#452, ADR 0007): the annotate tool's view, with an open
 * sheet's draft, and whether the prompt can be annotated. A prompt shown to read paints its saved highlights with no
 * keyboard stops, and no Annotate opens on it.
 */
interface PlanHighlights { store: AnnotationStore; editing?: number; writable: boolean }

/** The layer one surface of an item draws: its records, the record being edited, and on a read-only prompt no stops. */
const surfaceLayer = (highlights: PlanHighlights, item: string, surface: string) => {
  const layer = annotationsFor(highlights.store, planScope(item, surface), highlights.writable ? highlights.editing : undefined);
  return highlights.writable ? layer : { ...layer, reopen: false };
};

/** What a choice item shows: its answer, and its struck choices (DEC-33, DEC-35). */
interface ChoiceWork { selected: OptionId | null; eliminated: OptionId[] }

const choiceWork = (value: PlanItemState | undefined): ChoiceWork => ({
  selected: typeof value?.response === 'string' ? value.response as OptionId : null,
  eliminated: (value?.eliminated ?? []) as OptionId[],
});

/**
 * A plan item's choices through the shared choice group (#341, ADR 0005 section 5): each option is v2 content drawn as
 * MathML, and the group's own gesture rule (#447) means a drag, double click or triple click that selects text in a
 * choice does not change the answer or a strike (R21). The session applies an edit after the edits queued before it,
 * so the choices keep the student's latest answer and strikes until every edit has settled: they show at once, the
 * next activation toggles from them, and the gesture rule reads them (`read`) along with the attempt, the item and
 * whether this window may change it now, so a press held while any of these changes chooses nothing and puts nothing
 * back. Once every edit has settled the session's own state shows.
 */
function PlanChoices({ session, item, question, value, writable, send, eliminatorMode, highlights }: {
  session: PlanSession; item: { id: string }; question: PlanQuestion; value: PlanItemState; writable: boolean; send: Send;
  /** The Option Eliminator's mode (#373): while on, each choice shows its strike control outside the pane. */
  eliminatorMode: boolean;
  highlights: PlanHighlights;
}) {
  const letters = optionLetters(question.options?.length ?? 0) as OptionId[];
  // The latest answer and strikes not yet settled, and how many edits are outstanding.
  const intended = useRef<ChoiceWork & { pending: number } | null>(null);
  const [, redraw] = useState(0);
  const shown = intended.current ?? choiceWork(value);
  const latest = () => intended.current ?? choiceWork(session.getState().items[item.id]);
  const change = (next: ChoiceWork, command: PlanCommand) => {
    intended.current = { ...next, pending: (intended.current?.pending ?? 0) + 1 };
    redraw(count => count + 1);
    void send(command).finally(() => {
      const now = intended.current;
      if (now && --now.pending === 0) intended.current = null;
      redraw(count => count + 1);
    });
  };
  // As the session applies them: choosing restores a struck choice, and striking the answer clears it (DEC-35).
  const choose = (option: OptionId) => {
    const now = latest();
    const next = now.selected === option ? null : option;
    change({ selected: next, eliminated: now.eliminated.filter(struck => struck !== next) }, { type: 'respond', id: item.id, value: next });
  };
  const eliminate = (option: OptionId, eliminated: boolean) => {
    const now = latest();
    change({
      selected: eliminated && now.selected === option ? null : now.selected,
      eliminated: eliminated ? [...now.eliminated.filter(struck => struck !== option), option] : now.eliminated.filter(struck => struck !== option),
    }, { type: 'eliminate', id: item.id, option, eliminated });
  };
  /** The attempt, the item, whether the session takes an edit to it from this window now, and its answer and strikes. */
  const read = (): ChoiceState => {
    const state = session.getState();
    const current = session.policy()?.current;
    const readOnly = !session.owns() || state.left || !!state.error || current?.id !== item.id || !current.writable;
    return { attempt: session.id, item: item.id, readOnly, ...latest() };
  };
  const shape = { number: question.number, options: {} } as unknown as Question;
  return <Choices question={shape} exam={item.id} selected={shown.selected} letters={letters} readOnly={!writable}
    eliminated={shown.eliminated} eliminatorMode={eliminatorMode && writable} onEliminate={eliminate} onChoose={choose} read={read}
    optionContent={(option, scope) => versionedWithSeparateStops({
      blocks: paragraphs([question.options![letters.indexOf(option)]]), scope,
      // Each choice is a surface of its own (`choice:<letter>`). Its highlight stops are drawn after the radio group,
      // so a key on a stop reopens the highlight and never chooses (ADR 0007).
      annotations: surfaceLayer(highlights, item.id, planSurface.choice(option)),
    })} />;
}

/**
 * A handwritten question's written parts through #360's `PaperParts`. Each mark is an edit of the item's response:
 * the letters of the parts marked complete, in the item's own order. The session applies an edit after the edits
 * queued before it, so the marks keep the student's latest until every edit has settled, and the next mark starts
 * from them: two quick marks both stand. An edit the session refuses puts back its saved marks once all have settled.
 */
function PlanPaperParts({ session, item, question, value, writable, owner, send, figures }: {
  session: PlanSession; item: { id: string }; question: PlanQuestion; value: PlanItemState; writable: boolean; owner: SubjectPart; send: Send;
  figures?: FigureSource;
}) {
  const intended = useRef<{ done: readonly string[]; pending: number } | null>(null);
  const [, redraw] = useState(0);
  const parts = question.parts ?? [];
  const onDone = (part: string, done: boolean) => {
    const now = intended.current?.done ?? partsDone(session.getState().items[item.id]?.response);
    const next = parts.map(entry => entry.part).filter(letter => letter === part ? done : now.includes(letter));
    intended.current = { done: next, pending: (intended.current?.pending ?? 0) + 1 };
    redraw(count => count + 1);
    void send({ type: 'respond', id: item.id, value: next }).finally(() => {
      const current = intended.current;
      if (current && --current.pending === 0) intended.current = null;
      redraw(count => count + 1);
    });
  };
  // A part's stem is drawn here, in the response, outside the question's `stem` surface: it has no annotation layer,
  // so it is not annotatable and the Annotate menu never offers its blocks (ADR 0007 section 5).
  return <PaperParts id={`paper-${item.id}`} number={question.number} calculator={owner.calculator} section={partTitle(owner)}
    done={intended.current?.done ?? partsDone(value.response)} readOnly={!writable} onDone={onDone}
    parts={parts.map(entry => ({
      part: entry.part, content: <PlanBlocks blocks={entry.stem} scope={['part', item.id, entry.part].join('-')} figures={figures} />,
    }))} />;
}

/**
 * The response of a plan item through #341's response components: choices, numeric entry (where #372's component
 * drops in), the paper done mark or, for a handwritten question in written parts, each part's mark (#360), and the
 * typed response box. A field shows what was typed until its edit settles; an edit the session refuses puts back the
 * saved response and says so.
 */
function PlanResponse({ session, item, question, value, writable, owner, send, refuse, eliminatorMode, highlights, figures }: {
  session: PlanSession; item: { id: string; kind: string }; question: PlanQuestion; value: PlanItemState; writable: boolean;
  owner: SubjectPart; send: Send; refuse: () => void; eliminatorMode: boolean; highlights: PlanHighlights; figures?: FigureSource;
}) {
  const [draft, setDraft] = useState<{ text: string }>();
  const respond = (response: PlanItemState['response']) => send({ type: 'respond', id: item.id, value: response });
  const edit = (typed: string, response: PlanItemState['response']) => {
    const mine = { text: typed };
    setDraft(mine);
    // Only the latest edit returns the field to the session's response.
    void respond(response).then(() => setDraft(current => current === mine ? undefined : current));
  };
  const { response } = value;
  if (item.kind === 'choice') return <PlanChoices session={session} item={item} question={question} value={value} writable={writable} send={send}
    eliminatorMode={eliminatorMode} highlights={highlights} />;
  if (item.kind === 'numeric') return <div class="PlanResponse" onPasteCapture={(event: ClipboardEvent) => {
    if (event.target instanceof HTMLInputElement) guardPaste(event, event.target, maxPlanStringLength, refuse);
  }}>
    <NumericResponse id={`numeric-${item.id}`} number={question.number} value={draft?.text ?? (typeof response === 'string' ? response : '')}
      readOnly={!writable} onInput={typed => edit(typed, typed)} />
  </div>;
  if (item.kind === 'paper') return question.parts
    ? <PlanPaperParts session={session} item={item} question={question} value={value} writable={writable} owner={owner} send={send}
      figures={figures} />
    : <PaperResponse done={response === true} readOnly={!writable} onDone={done => { void respond(done); }} />;
  return <TypedResponse id={`typed-${item.id}`} number={question.number} limit={maxTypedResponseLength} readOnly={!writable}
    value={draft?.text ?? typedText(response)} onPaste={(event, field) => guardPaste(event, field, maxTypedResponseLength, refuse)}
    onInput={typed => edit(typed, typedDoc(typed))} />;
}

/** The sitting's view of the open prompt that is not part of the attempt (#373): the eliminator's mode and the split's divider. */
interface PaneView {
  eliminatorMode: boolean;
  onEliminator: (on: boolean) => void;
  /** The left share of a prompt with a passage, kept for the part (DEC-39). */
  ratio: number;
  onRatio: (ratio: number) => void;
}

/**
 * The open prompt in the content band: the question bar (its number, Mark for Review and, for a choice prompt, the
 * Option Eliminator on the part's own prompts), the stem drawn by the v2 renderer and the response. A prompt with a
 * passage (#373) is drawn in the split layout (DEC-38 to DEC-41): the passage in the left pane and the question pane
 * on the right, each scrolling on its own, with the divider between them. An included prompt of an earlier part
 * (ADR 0003 section 5) is named with its part and shown to read, with its answer fixed.
 */
function PlanItemPane({ session, state, policy, send, refuse, view, highlights: shown, figures }: {
  session: PlanSession; state: PlanState; policy: PlanPolicy; send: Send; refuse: () => void; view: PaneView;
  highlights: Omit<PlanHighlights, 'writable'>; figures?: FigureSource;
}) {
  const entry = policy.current!;
  const question = session.question(entry.id);
  const subject = sittingSubject(session);
  const { owner } = ownerOf(subject, entry);
  if (!question) return null;
  const value = state.items[entry.id];
  const { writable } = entry;
  const name = writable ? t('questionLabel', { number: question.number }) : includedName(owner, question.number);
  const marked = value?.marked === true;
  const eliminating = writable && entry.kind === 'choice';
  const highlights = { ...shown, writable };
  const pane = <section class="QuestionPane" aria-label={name} data-question={question.number} data-item={entry.id} data-kind={entry.kind}
    data-readonly={writable ? undefined : ''}>
    <div class="QuestionBar">
      <span class="QuestionBar__number" aria-hidden="true">{question.number}</span>
      {!writable ? <span class="QuestionBar__readOnly">{t('includedFrom', { section: partTitle(owner) })}</span> : owner.marks ? <span class="QuestionBar__mark">
        <TextButton icon="bookmark" iconFilled={marked} pressed={marked}
          onClick={() => { void send({ type: 'mark', id: entry.id, marked: !marked }); }}>{text.markForReview}</TextButton>
      </span> : null}
      {eliminating ? <span class="QuestionBar__eliminator">
        <IconButton icon="eliminator" variant="toggle" size="eliminator" pressed={view.eliminatorMode} label={text.optionEliminator}
          onClick={() => view.onEliminator(!view.eliminatorMode)} />
      </span> : null}
    </div>
    <Separator placement="bar" />
    {/* The stem is one surface (`stem`), its tables and diagram labels included (ADR 0007). */}
    <div class="QuestionPane__stem"><PlanBlocks blocks={question.stem} scope={['stem', entry.id].join('-')}
      annotations={surfaceLayer(highlights, entry.id, planSurface.stem)} figures={figures} /></div>
    {value ? <PlanResponse key={entry.id} session={session} item={entry} question={question} value={value} writable={writable} owner={owner}
      send={send} refuse={refuse} eliminatorMode={view.eliminatorMode} highlights={highlights} figures={figures} /> : null}
  </section>;
  if (!question.passage) return <div class="QuestionColumn PlanColumn">{pane}</div>;
  // Each prompt has its own passage, so each opens both panes at the top; the divider keeps its place for the part. The
  // passage is the item's `passage` surface (ADR 0007), highlighted in its own pane as the stem is in the question's.
  return <SplitPanes ratio={view.ratio} onRatio={view.onRatio} leftKey={['passage', entry.id].join('-')} rightKey={entry.id} id="plan-split"
    leftLabel={text.passagePane} rightLabel={text.questionArea}
    left={<div class="StimulusColumn PlanPassage" data-passage={entry.id}>
      <PlanBlocks blocks={question.passage} scope={['passage', entry.id].join('-')} class="StimulusColumn__blocks"
        annotations={surfaceLayer(highlights, entry.id, planSurface.passage)} figures={figures} />
    </div>}
    right={<div class="QuestionColumn QuestionColumn--split PlanColumn">{pane}</div>} />;
}

/**
 * The review page's written parts (#360): each handwritten question in the review's scope that has written parts, and
 * which of them are marked complete, so paper work is checked without typing anything. A question's name opens it.
 */
function PartsReview({ subject, policy, state, onChoose }: {
  subject: ReturnType<typeof sittingSubject>; policy: PlanPolicy; state: PlanState; onChoose: (id: string) => void;
}) {
  const questions = (policy.review ?? []).map(entry => ownerOf(subject, entry).item).filter(item => item.parts?.length);
  if (!questions.length) return null;
  return <section class="PartsReview" aria-labelledby="parts-review-title">
    <h3 class="PartsReview__title" id="parts-review-title">{text.reviewPartsTitle}</h3>
    <p class="PartsReview__guidance">{text.reviewPartsGuidance}</p>
    <ul class="PartsReview__list">{questions.map(item => {
      const done = partsDone(state.items[item.id]?.response);
      const letters = item.parts!;
      const marked = letters.filter(letter => done.includes(letter)).length;
      return <li class="PartsReview__row" key={item.id} data-item={item.id} data-done={marked === letters.length ? '' : undefined}>
        <div class="PartsReview__head">
          <TextButton variant="link" onClick={() => onChoose(item.id)}>{t('reviewPartsQuestion', { number: item.number })}</TextButton>
          <span class="PartsReview__count">{marked === letters.length ? t('paperPartsProgressAll', { total: letters.length })
            : t('paperPartsProgress', { done: marked, total: letters.length })}</span>
        </div>
        <ul class="PartsReview__parts">{letters.map(letter => {
          const complete = done.includes(letter);
          return <li class="PartsReview__part" key={letter} data-part={letter} data-done={complete ? '' : undefined}>
            <Icon icon={complete ? 'check' : 'unanswered'} class="PartsReview__icon" />
            <span>{t('reviewPartsStatus', { part: letter, status: complete ? text.reviewPartsDone : text.reviewPartsNotDone })}</span>
          </li>;
        })}</ul>
      </li>;
    })}</ul>
  </section>;
}

/** The part's directions as v2 content, so a formula in them is drawn as MathML (ADR 0005). */
const directionsContent = (lines: readonly string[], scope: string) =>
  <PlanBlocks blocks={paragraphs(lines)} scope={scope} variant="directions" class="Directions__blocks" />;

/** Leaving's confirmation, worded by the attempt's own clock policy (`planLeaveWords`). */
function LeaveConfirm({ minutes, session, onCancel, onConfirm }: {
  minutes: number | null; session: PlanSession; onCancel: () => void; onConfirm: () => void;
}) {
  const words = planLeaveWords(minutes, session.options.clockOnExit);
  return <Confirm title={text.exitTitle} acknowledge={words.acknowledge} confirm={text.planMoreLeave}
    before={<><p>{text.exitResume}</p><p>{words.clock}</p></>} onCancel={onCancel} onConfirm={onConfirm} />;
}

/** A confirmation with an acknowledgment that enables its action: the unscheduled break and leaving (#86's pattern). */
function Confirm({ title, before, acknowledge, confirm, onCancel, onConfirm }: {
  title: string; before?: ComponentChildren; acknowledge: string; confirm: string; onCancel: () => void; onConfirm: () => void;
}) {
  const [checked, setChecked] = useState(false);
  return <Dialog title={title} closeLabel={text.close} onClose={onCancel} actions={<>
    <Pill variant="secondary" size="nav" onClick={onCancel}>{text.cancel}</Pill>
    <Pill variant="primary" size="nav" disabled={!checked} onClick={onConfirm}>{confirm}</Pill>
  </>}>
    {before}
    <Checkbox checked={checked} onChange={setChecked}>{acknowledge}</Checkbox>
  </Dialog>;
}

/**
 * F6 and Shift+F6 in a plan sitting (#481): the legacy sitting's region keys (`regionShortcuts`) through the shell's
 * one key dispatcher, so the frame's regions are cycled by the same rule, in the same order (`regions.ts`). It is
 * drawn only with the working frame, and only until a timed part's clock reaches 0, so the dispatcher is installed only
 * while a part runs: an intro, a break, the unscheduled break, results, a part whose time is up while a failed save
 * waits for Retry, and every other page of the sitting have no shortcut and no Control + comma prefix.
 * Behind a modal dialog the dispatcher runs nothing (the dialog keeps focus), and in a typing field only the region
 * keys act, by a chord that cannot type, so no other key a field takes is intercepted. `screen` is the open prompt or
 * the review page; moving between them cancels an armed prefix (DEC-64).
 */
function PlanRegionKeys({ screen }: { screen: string }) {
  const shortcuts = useMemo(() => regionShortcuts(() => true), []);
  useShortcuts(shortcuts, screen);
  return null;
}

type Panel = 'directions' | 'navigator' | 'more' | null;
type Dialogs = 'pause' | 'leave' | 'end' | null;

/**
 * A plan sitting through the subject-aware exam frame (#435). Each part opens on its intro; its prompts and review card
 * sit in the frame, with the part's tools, its directions, the navigator and the timer; breaks, the unscheduled break,
 * loading and routing, a part that could not load, leaving, a takeover and the finished results each have their own
 * screen. Every move is a command to #339's plan session, which decides it: the frame only draws the session's state.
 */
export function PlanSittingScreen({ session, title, figures, results, onLeave, onExport, notice, tools, memoryOnly = false }: PlanSittingProps) {
  const state = useSessionState(session);
  useTicker(session);
  const owns = session.owns();
  const policy = session.policy();
  const { phase, left } = state;
  const subject = sittingSubject(session);
  const part = activePart(subject, state);
  const [editRejected, setEditRejected] = useState(false);
  const [exportStatus, setExportStatus] = useState<'idle' | 'waiting' | 'retry'>('idle');
  const moreRef = useRef<HTMLButtonElement>(null);
  const pill = useRef<HTMLButtonElement | null>(null);
  const returning = useRef(false);
  const working = !left && owns && !state.error && (phase.kind === 'item' || phase.kind === 'review') && !!policy && !!part;
  const screen = left ? 'left' : phase.kind === 'item' ? `item:${phase.id}` : phase.kind;
  // A new screen starts with every panel and dialog closed.
  const [panel, setPanel] = useScreenState<Panel>(screen, null);
  const [dialog, setDialog] = useScreenState<Dialogs>(screen, null);
  // This window's view of the prompts (#373), not part of the attempt: the split's divider is kept for the part and a
  // new part opens at equal halves; the Option Eliminator's mode is kept for the sitting, as the legacy preference is.
  const [ratio, setRatio] = useScreenState<number>(part?.id ?? '', SPLIT_RATIO.initial);
  const [eliminatorMode, setEliminatorMode] = useState(false);
  // Each prompt and the review page open at the top of the content band, as a legacy question does; a redraw of the
  // same screen, such as each tick of the timer, leaves the place the student scrolled to.
  const content = useRef<HTMLElement | null>(null);
  /** With nothing selected, Annotate offers the blocks of the prompt in view, named by their surface (ADR 0007). */
  const wholeBlocks: WholeBlocks = {
    region: () => content.current,
    label: ({ anchor }, quote) => {
      const surface = parsePlanScope(anchor.scope)?.surface ?? '';
      if (surface.startsWith('choice:')) return t('annotateBlockChoice', { letter: surface.slice('choice:'.length), quote });
      return t(surface === planSurface.passage ? 'annotateBlockPassage' : 'annotateBlockStem', { n: Number(anchor.startBlock) + 1, quote });
    },
  };
  useLayoutEffect(() => {
    const band = content.current;
    if (band) { band.scrollTop = 0; band.scrollLeft = 0; }
  }, [screen]);
  // Highlights and notes (#452, ADR 0007): the annotate tool over the session's items. Only the open prompt of this
  // window's own part can be annotated; an included prompt shown to read paints its highlights and opens none.
  const store = useMemo(() => planAnnotationStore(state.items), [state.items]);
  const current = policy?.current;
  const included = working && phase.kind === 'item' && current?.id === phase.id && !current.writable;
  const tool = useAnnotateTool({
    resetKey: working ? screen : null, store, readOnly: !working || included, readOnlyHint: included ? text.annotateReadOnly : undefined,
    // The session applies an edit after the edits queued before it. Save waits for it, and a refusal (the attempt's
    // budget, or this window losing the attempt) keeps the sheet open with Retry.
    write: async (command: AnnotationCommand) => {
      const edit = planAnnotationEdit(session.getState().items, command);
      if (!edit) return false;
      let accepted = false;
      await session.dispatch({ type: 'annotate', id: edit.id, payload: edit.payload }, () => { accepted = true; });
      return accepted;
    },
    wholeBlocks,
  });
  // #350: the calculator the part's policy allows (ADR 0003 section 5, ADR 0004). Its state is the attempt's own
  // (`tools.calculator`): every change goes to the session as an edit, so it is saved, exported and resumed with the
  // responses, and a refused change says so as a refused response does. Each part reads it afresh when it first opens
  // the calculator, after the session has applied the profile's rule for entering the part (`onEnter`: a `clear` part
  // starts empty, a `keep` part goes on from the one before, and an `off` part, whatever its rule, leaves it as it
  // was), so the stores are keyed by part, never shared. Whether the panel is open, and where it sits, is this
  // window's view: it stays open from prompt to prompt, closes with the part, and closes at once when access ends
  // (expiry, a confirmed finish, a pause, leaving), which stops its work.
  const calculatorStores = useMemo(() => new CalculatorStores({
    read: () => session.getState().tools.calculator,
    write: (_part, value) => {
      let accepted = false;
      // The same ADR 0004 shape; the session copies it, so the store's read-only arrays are never written through.
      void session.dispatch({ type: 'calculator', value: value as PlanCalculatorState }, () => { accepted = true; }).then(() => {
        if (accepted) setEditRejected(false);
        else if (session.owns() && session.policy()?.tools.calculator.mode !== 'off') setEditRejected(true);
      });
    },
  }), [session]);
  // #377: the reference sheet the part's policy allows. Like the calculator's panel it stays open from prompt to prompt
  // and closes with the part, and the same ends of access close it: it is this window's view, never the attempt's. In
  // a window too narrow for both to dock beside the question, the open sheet floats the calculator.
  const reference = useReferenceTool({
    allowed: !!policy?.tools.reference, scope: working && state.active ? `${session.id}/${state.active}` : null,
  });
  const calculator = useCalculatorTool({
    policy: policy?.tools.calculator.mode ?? 'off', stores: calculatorStores,
    attempt: working && state.active ? `${session.id}/${state.active}` : null, crowded: reference.crowds,
  });
  useEffect(() => {
    if (panel !== 'more') return undefined;
    const outside = (event: Event) => {
      const target = event.target as Node | null;
      if (target && (target instanceof Element && target.closest('.MoreMenu, .ExamFrame__tool--more'))) return;
      setPanel(current => current === 'more' ? null : current);
    };
    document.addEventListener('pointerdown', outside, true);
    document.addEventListener('focusin', outside, true);
    return () => {
      document.removeEventListener('pointerdown', outside, true);
      document.removeEventListener('focusin', outside, true);
    };
  }, [panel]);

  const send: Send = async command => {
    let accepted = false;
    const ok = await session.dispatch(command, () => { accepted = true; });
    if (command.type === 'respond' || command.type === 'mark' || command.type === 'eliminate' || command.type === 'judge') {
      setEditRejected(!accepted && session.owns());
      return accepted;
    }
    return ok;
  };
  async function exportAttempt() {
    setExportStatus('waiting');
    setExportStatus(await onExport?.() ? 'idle' : 'retry');
  }
  const leave = () => { void session.dispatch({ type: 'leave' }); };
  // While a save is failing, leaving would close the only copy of the accepted work: the session refuses it, and every
  // way out waits for Retry. Export stays offered throughout.
  const holding = owns && state.saveFailed === true;
  /** A page action; on the dark break pages, an outlined pill on the dark. */
  const action = (dark: boolean, label: string, disabled: boolean, onClick: () => void) => dark
    ? <Pill variant="on-dark" size="nav" disabled={disabled} onClick={onClick}>{label}</Pill>
    : <PlanAction disabled={disabled} onClick={onClick}>{label}</PlanAction>;
  const exportLabel = exportStatus === 'retry' ? text.planExportRetry : text.exportAttempt;
  const exportOn = (dark: boolean) => onExport ? action(dark, exportLabel, exportStatus === 'waiting', () => { void exportAttempt(); }) : null;
  const exportAction = exportOn(false);
  /** Export and Leave Attempt after a page's own way on (Start, Skip Break, Resume Testing), which stays first. */
  const pageActions = (dark: boolean, onLeaveAttempt: () => void) => <>
    {exportOn(dark)}
    {action(dark, text.planMoreLeave, holding, onLeaveAttempt)}
  </>;
  const shown = {
    notice: !!notice, rejected: editRejected && owns && !left, save: holding && !left && !state.error, export: exportStatus === 'retry',
  };
  // One stack of warnings, each in full view with its action, however many show at once.
  const alerts = shown.notice || shown.rejected || shown.save || shown.export ? <div class="PlanAlerts">
    {shown.notice ? <PlanAlert message={notice!} /> : null}
    {shown.rejected ? <PlanAlert message={text.planEditRejected} /> : null}
    {shown.save ? <PlanAlert message={text.planSaveError} onRetry={() => { void send({ type: 'retry' }); }} /> : null}
    {shown.export ? <PlanAlert message={text.planExportWaiting} /> : null}
  </div> : null;

  if (!owns) return <PlanPage form={title} heading={title} screen={SCREENS.takeover} actions={<>
    {exportAction}
    <PlanAction primary onClick={onLeave}>{text.planHome}</PlanAction>
  </>}>
    <p class="PlanPage__text" role="alert">{text.planTakenOver}</p>
    {alerts}
  </PlanPage>;

  // A finished attempt has nothing to resume: leaving it goes straight Home (below).
  if (left && phase.kind !== 'finished') return <PlanPage form={title} heading={text.planLeftHeading} screen={SCREENS.left} actions={<>
    <PlanAction primary onClick={() => { void session.dispatch({ type: 'reopen' }); }}>{t('planResume', { title })}</PlanAction>
    {exportAction}
    <PlanAction onClick={onLeave}>{text.planHome}</PlanAction>
  </>}>
    <p class="PlanPage__text">{memoryOnly ? text.planLeftLeadMemory : text.planLeftLead}</p>
    {alerts}
  </PlanPage>;

  if (state.error) return <PlanPage form={title} heading={sectionHeading(subject, state) ?? title} screen={SCREENS.error} actions={<>
    <PlanAction primary onClick={() => { void send({ type: 'retry' }); }}>{text.planRetry}</PlanAction>
    {exportAction}
    <PlanAction disabled={holding} onClick={leave}>{text.planMoreLeave}</PlanAction>
  </>}>
    <p class="PlanPage__text" role="alert">{state.saveFailed ? text.planSaveError : text.planLoadError}</p>
    {alerts}
  </PlanPage>;

  // While a section loads or is routed, Export stays offered; leaving waits until the section is ready or has failed.
  if (phase.kind === 'loading' || phase.kind === 'routePending') {
    const routing = phase.kind === 'routePending';
    return <PlanPage form={title} heading={sectionHeading(subject, state) ?? title} screen={phase.kind} busy
      actions={state.saveFailed || exportAction ? <>
        {state.saveFailed ? <PlanAction primary onClick={() => { void send({ type: 'retry' }); }}>{text.planRetry}</PlanAction> : null}
        {exportAction}
      </> : undefined}>
      <p class="PlanPage__text" role="status">{routing ? text.planRouting : text.planLoadingPart}</p>
      {state.saveFailed ? <p class="PlanPage__text" role="alert">{text.planSaveError}</p> : null}
    </PlanPage>;
  }

  if (phase.kind === 'finished') return <main class="Results PlanFinished" data-plan-screen={SCREENS.finished}>
    <header class="Results__header">
      <div class="Results__headerInner">
        <div class="Results__titles">
          <p class="Results__form">{title}</p>
          <FocusedHeading text={text.planFinished} />
          <p class="PlanFinished__lead">{text.planFinishedLead}</p>
        </div>
        <div class="Results__actions">
          {exportAction}
          {/* Home only once the session has left the attempt: a judgment whose save failed is not lost by going. */}
          <PlanAction primary disabled={holding} onClick={() => {
            void session.dispatch({ type: 'leave' }).then(ok => { if (ok) onLeave(); });
          }}>{text.planHome}</PlanAction>
        </div>
      </div>
    </header>
    <div class="Results__body">
      {results?.({ session, state, figures, onJudge: (id, criterion, value) => send({ type: 'judge', id, criterion, value }) })}
    </div>
    {alerts}
  </main>;

  if (phase.kind === 'break') {
    const remaining = session.remaining();
    const model = planBreak(subject, state, remaining);
    return <>
      <BreakScreen model={model} onContinue={() => { void send({ type: model.ended ? 'continue' : 'skipBreak' }); }}
        actions={pageActions(true, leave)} />
      {alerts}
    </>;
  }

  if (!policy || !part) return <PlanPage form={title} heading={sectionHeading(subject, state) ?? title} screen={SCREENS.waiting} busy actions={exportAction ?? undefined}>
    <p class="PlanPage__text" role="status">{text.planLoadingPart}</p>
  </PlanPage>;

  if (phase.kind === 'intro') return <>
    <PartIntro title={partTitle(part)} time={planIntroTime(policy.minutes)} timed={policy.minutes !== null}
      lead={routed(state) ? text.planLocalRouting : null} startDisabled={state.saveFailed}
      directions={directionsContent(planDirectionLines(subject, part, policy.minutes !== null), `intro-${part.id}`)}
      onStart={() => { void send({ type: 'begin' }); }} actions={pageActions(false, leave)} />
    {alerts}
  </>;

  // The section's clock is still the working one here, so leaving asks first, as it does from the frame. The dialog and
  // the warnings are drawn inside the break's own layer, which covers the window.
  if (phase.kind === 'unscheduledBreak') return <UnscheduledBreakView section={partTitle(part)} seconds={session.remaining()}
    formatClock={formatClock} onResume={() => { void send({ type: 'continue' }); }} actions={pageActions(true, () => setDialog('leave'))}>
    {dialog === 'leave' ? <LeaveConfirm minutes={policy.minutes} session={session} onCancel={() => setDialog(null)}
      onConfirm={() => { setDialog(null); leave(); }} /> : null}
    {alerts}
  </UnscheduledBreakView>;

  if (!working) return null;
  const onReview = phase.kind === 'review';
  const model = planFrameView(session, state, subject, part, policy);
  const reviewGrid = planReviewGrid(subject, part, policy, state);
  const earlyEnd = planEarlyEnd(session, state, part, policy);
  const go = (id: string) => { setPanel(null); void send({ type: 'go', id }); };
  const onCommand = (command: Command) => {
    switch (command.type) {
      case 'back': setPanel(null); void send({ type: 'back' }); break;
      case 'next':
        setPanel(null);
        if (nextEnds(policy, onReview)) setDialog('end');
        else void send({ type: 'next' });
        break;
      case 'setTimerHidden': session.setTimerHidden(command.hidden); break;
      case 'dismissFiveMinuteNotice': session.dismissFiveMinuteNotice(); break;
    }
  };
  // Another panel opening discards an open draft or offer, and Annotate opening closes the panels (DEC-14).
  const toggle = (next: Exclude<Panel, null>) => {
    tool.close();
    setPanel(current => current === next ? null : next);
  };
  const onAnnotate = () => {
    setPanel(current => current === 'more' ? null : current);
    if (tool.activate()) setPanel(null);
  };
  const focusMore = () => moreRef.current?.focus({ preventScroll: true });
  const choose = (next: Dialogs) => () => { focusMore(); setPanel(null); setDialog(next); };
  const untimed = policy.minutes === null;
  const rows: MenuItem[] = [
    { id: 'unscheduled-break', icon: 'break', label: text.moreUnscheduledBreak, onSelect: choose('pause') },
    ...(onExport ? [{
      id: 'export', icon: 'copy' as const, label: exportStatus === 'retry' ? text.planExportRetry : text.planMoreExport,
      disabled: exportStatus === 'waiting', onSelect: () => { focusMore(); setPanel(null); void exportAttempt(); },
    }] : []),
    { id: 'leave', icon: 'exit', label: text.planMoreLeave, disabled: holding, onSelect: choose('leave') },
  ];
  const overlay = panel === 'directions' ? <DirectionsScrim onPress={() => setPanel(null)} />
    : dialog === 'end' && earlyEnd ? <EarlyEndDialog model={earlyEnd} onCancel={() => setDialog(null)}
      onConfirm={() => { setDialog(null); void send({ type: 'finish', confirmed: true }); }} />
    : dialog === 'pause' ? <Confirm title={untimed ? text.ubkTitleUntimed : text.ubkTitle} acknowledge={untimed ? text.ubkAcknowledgeUntimed : text.ubkAcknowledge}
      confirm={text.ubkConfirm} before={<p>{text.ubkDevice}</p>} onCancel={() => { setDialog(null); focusMore(); }}
      onConfirm={() => { setDialog(null); void send({ type: 'pause' }); }} />
    : dialog === 'leave' ? <LeaveConfirm minutes={policy.minutes} session={session}
      onCancel={() => { setDialog(null); focusMore(); }} onConfirm={() => { setDialog(null); leave(); }} />
    : null;
  const toolPolicy: ToolPolicy = {
    calculator: policy.tools.calculator.mode === 'off' ? undefined : policy.tools.calculator,
    reference: policy.tools.reference ? true : undefined,
  };
  // A prompt with a passage scrolls in its own panes (DEC-40), so the content band neither scrolls nor takes a Tab stop.
  const split = !onReview && !!policy.current && !!session.question(policy.current.id)?.passage;
  return <>
    <ExamFrame model={model} onCommand={onCommand} contentRef={content} panes={split} sheetOpen={tool.open} annotateMenu={tool.menu}
      controls={{
        annotateMuted: tool.open, onAnnotate,
        directionsOpen: panel === 'directions', onDirections: () => toggle('directions'),
        // Each policy tool's panel lies beside the work; opening one closes the header's popups, and leaves the other open.
        onTool: id => {
          setPanel(null);
          if (id === 'calculator') calculator.toggle();
          else reference.toggle();
        },
        calculatorOpen: calculator.open, calculatorRef: calculator.buttonRef,
        referenceOpen: reference.open, referenceRef: reference.buttonRef,
        navigatorOpen: panel === 'navigator', onNavigator: () => toggle('navigator'),
        moreOpen: panel === 'more', onMore: () => toggle('more'), moreRef,
        questionButton: button => {
          pill.current = button;
          if (button && returning.current) { returning.current = false; button.focus(); }
        },
        onEndSection: () => { if (earlyEnd) setDialog('end'); },
      }}
      directionsPanel={panel === 'directions' ? <DirectionsPanel section={part.id} title={model.title} exam={session.manifest.plan.form} blocks={[]}
        content={directionsContent(planDirectionLines(subject, part, model.timer !== null), `panel-${part.id}`)} onClose={() => setPanel(null)} /> : null}
      calculatorPanel={calculator.panel} calculatorDocked={calculator.docked} referencePanel={reference.panel}
      navigatorPopover={panel === 'navigator' ? <NavigatorPopover model={planNavigatorGrid(subject, part, policy, state)} onClose={() => setPanel(null)}
        onChoose={(cell: GridCell) => go(cell.id!)} onReview={reviewGrid ? () => { setPanel(null); void send({ type: 'review' }); } : undefined} /> : null}
      moreMenu={panel === 'more' ? <div class="MoreMenu">
        <Menu items={rows} label={text.moreMenu} onDismiss={() => { setPanel(null); focusMore(); }} autoFocus />
      </div> : null}
      modalOpen={dialog !== null} overlay={<>{overlay}{tool.overlay}</>}>
      {tools && (toolPolicy.calculator || toolPolicy.reference) ? <div class="PlanTools">{tools(toolPolicy)}</div> : null}
      {onReview && reviewGrid
        ? <ReviewCard model={reviewGrid} onChoose={(_, cell) => { returning.current = true; go(cell.id!); }}>
          <PartsReview subject={subject} policy={policy} state={state} onChoose={id => { returning.current = true; go(id); }} />
        </ReviewCard>
        : <PlanItemPane key={policy.current?.id} session={session} state={state} policy={policy} send={send} refuse={() => setEditRejected(true)}
          view={{ eliminatorMode, onEliminator: setEliminatorMode, ratio, onRatio: setRatio }} highlights={tool.view} figures={figures} />}
    </ExamFrame>
    {alerts}
    {/* Once a timed section's clock reaches 0 the section is over, even while a failed save keeps the frame on screen
        for Retry, so the region keys go with the rest of the part. An untimed section has no clock (null). */}
    {session.remaining() !== 0 ? <PlanRegionKeys screen={screen} /> : null}
  </>;
}

/** The finished page's heading, focused when it opens so the end of the sitting is announced. */
function FocusedHeading({ text: words }: { text: string }) {
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => { heading.current?.focus(); }, []);
  return <h1 class="Results__title" ref={heading} tabIndex={-1}>{words}</h1>;
}
