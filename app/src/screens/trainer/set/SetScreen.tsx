import type { ComponentChildren } from 'preact';
import { useContext, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Dialog, Icon, IconButton } from '../../../components';
import { fill, trainerText } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import { comingText, nextText } from '../../../text/trainer-next';
import { packsText } from '../../../text/trainer-packs';
import { reasonText, setText } from '../../../text/trainer-set';
import { calculatorFor } from '../../../trainer/calculator';
import { gradeAnswer } from '../../../trainer/grade';
import type { SetController, SetView } from '../../../trainer/set';
import type { Pick, Program, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { Coming } from '../next/Coming';
import { placementLength } from '../welcome/placement';
import { Choices, Entry, Verdict, verdictWord } from './Answer';
import { Content } from './Content';
import { Flag, type FlagRecord } from './Flag';
import { useEarly, reveal, revealEntry, useKeyboardRoom, useLate, useLeaveGuard, useScrollStop, useSetClock, useSetView } from './hooks';
import { createItems, numberProblem, optionOrder, shortcut, type Items } from './question';
import { afterChoice, afterStrike, strikeKeys, strikeMode, strikes, useStrikeMode, type StrikePress } from './strike';
import { CALCULATOR_KEY, QuestionTool } from './tool';
import './Set.css';

export interface SetScreenProps {
  sets: SetController;
  index: TrainerIndex;
  /** Loads the questions of a skill. */
  pack: (skill: string) => Promise<TrainerPack>;
  /** The questions loaded so far, also by the page before. Without them the screen keeps its own. */
  items?: Items;
  onFlag: (record: FlagRecord) => Promise<unknown>;
  /** The set is over. Its end has a page of its own. */
  onEnd: (set: string) => void;
  /** Goes back to where the set was opened, by the way that `intercept` guards. */
  onLeave: () => void;
  /** While the handler is set, it is asked before each way back and answers true to stay. Returns how to take it away. */
  intercept: (handler: () => boolean) => () => void;
  /** Opens the focus sheet at a trap. Without it there is no link (#533). */
  onTrap?: (skill: string, trap: string) => void;
  /** What a focus session (#533) puts in the place of Leave. The session then keeps the set's clock
   * itself, and does not say again that the learner chose the skill. */
  corner?: ComponentChildren;
  /** Next up is on: the set is not seen, and one question follows another. */
  flow?: Flow;
}

/** What the page of a question has in Next up, in place of the number and the way out of a set. */
export interface Flow {
  /** The app opened with this question on screen, and nobody came to the page: its heading takes no focus. */
  quiet?: boolean;
  bar: ComponentChildren;
  /** What there is to say besides. It stands under the buttons, where it moves nothing of the question. */
  notice?: ComponentChildren;
  /** With the answer on screen saved: the question that `next` brings, or null when there is none. */
  coming: () => Pick | null;
  /** Whether something about its skill comes first, to read. */
  reads: () => boolean;
  /** How many questions today, and how many of them right. */
  today: () => string;
  /** Another question in place of one that this copy of the app does not hold. */
  onPass: () => void;
}

type Running = Extract<SetView, { phase: 'question' | 'checked' }>;

/** A placement also says how far it is: it is the one set whose length is a number of questions. */
const titleOf = (index: TrainerIndex, { plan, n }: Running): string => plan.mode === 'placement' && plan.program
  ? fill(goalsText.questionOf, { n, of: Math.max(n, placementLength(index, plan.program)) }) : fill(setText.question, { n });

/** The running set (#532): one question at a time with its feedback. */
export function SetScreen({ sets, index, pack, onFlag, onEnd, onLeave, intercept, onTrap, corner, flow, items: given }: SetScreenProps) {
  const now = useSetView(sets);
  // The last question stays until the end of the set is written, so that the page of the end reads the log once and not twice.
  const last = useRef(now);
  if (now.phase !== 'ended' || now.saved !== 'saving') last.current = now;
  const view = last.current;
  // A new index means new or changed packs, so what was loaded before them is not asked again.
  const items = useMemo(() => given ?? createItems(index, pack), [given, index]);
  useSetClock(sets, corner === undefined ? true : null);
  // The calculator's place is the screen's and not the question's: it stays as it is from one question to the next.
  const tool = useContext(QuestionTool);
  const [beside, setBeside] = useState(false);
  const guard = useLeaveGuard(view.phase === 'checked' && !flow ? view.saved : 'saved', intercept, onLeave);
  // While the learner reads the feedback.
  useEffect(() => items.ahead(sets.ahead()), [view, items]);
  const ended = view.phase === 'ended' ? view.plan.set : null;
  // Before the next paint, so that no empty page shows between the last question and the end.
  useLayoutEffect(() => { if (ended) onEnd(ended); }, [ended]);
  // A sheet and the choice when the time is up are the session's own.
  if (view.phase !== 'question' && view.phase !== 'checked') return <Page title={trainerText.area} />;
  const nameOf = ({ skill }: Pick) => index.skills.find(({ id }) => id === skill)?.title ?? '';
  const skill = nameOf(view.pick);
  const program = index.skills.find(({ id }) => id === view.pick.skill)?.program ?? null;
  const next = view.phase === 'checked' && view.saved === 'saved' && flow?.coming() || null;
  return <>
    <Question key={`${view.plan.set} ${view.n} ${view.pick.item}`} view={view} title={flow ? skill : titleOf(index, view)} sets={sets} items={items} skill={skill} program={program} keys={!guard.asking}
      ending={now.phase === 'ended'}
      // A dropped question may name a trap for a skill that has no sheet to show it on.
      onFlag={onFlag} onLeave={onLeave} onTrap={index.sheets.some(sheet => sheet.skill === view.pick.skill) ? onTrap : undefined} onCalculator={setBeside} corner={corner}
      flow={flow} next={next && { pick: next, skill: nameOf(next) }} />
    {/* Beside the page, which gives it the room: it never lies over the answers. */}
    {tool?.panel && beside ? <aside class="TrainerCalc">{tool.panel}</aside> : null}
    {guard.asking ? <Dialog class="TrainerAsk" title={setText.leaveUnsaved} closeLabel={setText.stay} onClose={guard.stay}
      actions={<><Button onClick={guard.leave}>{setText.leave}</Button><Button onClick={guard.stay}>{setText.stay}</Button></>}>
      <p>{setText.leaveUnsavedWhy}</p>
    </Dialog> : null}
  </>;
}

/**
 * A question that has been on screen stays as it was for as long as that pick is, also when its pack has been taken
 * from the sync folder or replaced since, and whichever page was visited in between.
 */
const seen = new WeakMap<Pick, TrainerItem>();

/** The question of `pick`, or null while its pack loads or when that failed. `missing`: the pack is here and does not hold it. */
export function useItem(items: Items, pick: Pick): { item: TrainerItem | null; failed: boolean; missing: boolean; retry: () => void } {
  const [attempt, setAttempt] = useState(0);
  const [failed, setFailed] = useState(false);
  const [, setLoaded] = useState(0);
  const item = seen.get(pick) ?? items.ready(pick);
  if (item) seen.set(pick, item);
  useEffect(() => {
    if (item !== undefined) return undefined;
    let here = true;
    setFailed(false);
    items.load(pick).then(() => { if (here) setLoaded(count => count + 1); }, () => { if (here) setFailed(true); });
    return () => { here = false; };
  }, [attempt, items]);
  return { item: item ?? null, failed, missing: item === null, retry: () => setAttempt(count => count + 1) };
}

/** A second tap or key press so soon after the page changed was meant for the page before. */
const SETTLE_MS = 350;

function Question({ view, title, sets, items, skill, program, keys, ending, onFlag, onLeave, onTrap, onCalculator, corner, flow, next }: {
  view: Running; title: string; sets: SetController; items: Items; skill: string; program: Program | null;
  /** The end of the set is being written, and this question stays for that long. */
  ending: boolean;
  /** False while a dialog takes the keys. */
  keys: boolean;
  onFlag: SetScreenProps['onFlag']; onLeave: () => void; onTrap: SetScreenProps['onTrap']; corner: ComponentChildren;
  /** Whether this question has the calculator. */
  onCalculator: (has: boolean) => void;
  flow: Flow | undefined; next: { pick: Pick; skill: string } | null;
}) {
  const { plan, pick, n } = view;
  const { item, failed, missing, retry } = useItem(items, pick);
  const body = useRef<HTMLDivElement>(null);
  const passage = useRef<HTMLElement>(null);
  const field = useRef<HTMLInputElement>(null);
  const primary = useRef<HTMLButtonElement>(null);
  const verdictBox = useRef<HTMLDivElement>(null);
  /** What to correct. A new object each time, so that a second Check shows the same words again. */
  const [problem, setProblem] = useState<{ words: string } | null>(null);
  const [flagging, setFlagging] = useState(false);

  // The calculator, where the exam this question trains for would give one (#719).
  const tool = useContext(QuestionTool);
  const calculator = tool && item && program && calculatorFor(program, item) ? tool : null;
  // Said once the question is known, so that the panel stays where it is while the next one loads.
  useLayoutEffect(() => { if (item) onCalculator(!!calculator); }, [item, !!calculator]);

  const locked = view.phase === 'checked';
  // The answer is stored first. The verdict then stays, also while a failed save is tried again.
  const stored = useRef(false);
  if (view.phase === 'checked' && view.saved !== 'saving') stored.current = true;
  const shown = view.phase === 'checked' && stored.current;
  const unsaved = shown && view.saved !== 'saved';
  // A slow write of the set's end says so too: the button would otherwise look as if the tap had done nothing.
  const saving = useLate((locked && !shown) || ending);
  const loading = useLate(!item && !failed && !missing, 200);

  const entry = view.phase === 'checked' ? view.given ?? '' : view.text;
  const order = item ? optionOrder(plan.set, item) : [];
  const selected = order.find(({ id }) => id === entry)?.id ?? null;
  const answered = item?.answer.kind === 'choice' ? selected !== null : entry.trim() !== '';
  // What the learner has struck out of this question (#714). It is kept beside the page, for when the page comes back.
  const name = `${plan.set} ${n} ${pick.item}`;
  const [struck, setStruck] = useState(() => strikes.of(name));
  const striking = useStrikeMode();
  const keep = (next: readonly string[]) => { strikes.keep(name, next); setStruck(next); };

  // The exam's keys for striking out (UI-KEY-08, UI-KEY-09): the mode, and a choice by its place on the screen.
  const onStrikeKey = useRef<(press: StrikePress) => void>(() => {});
  onStrikeKey.current = press => {
    if (press === 'mode') return strikeMode.set(!striking);
    const option = order[press];
    if (!option) return;
    // DEC-36: an eliminate shortcut turns the mode on before acting.
    if (!striking) strikeMode.set(true);
    strike(option.id, !struck.includes(option.id));
  };
  const takesKeys = keys && order.length > 0 && !locked;
  useEffect(() => (takesKeys ? strikeKeys.take(name, press => onStrikeKey.current(press)) : undefined), [takesKeys, name]);

  useKeyboardRoom(body);
  useScrollStop(passage, item);
  useLayoutEffect(() => { if (!flow?.quiet) body.current?.closest('main')?.querySelector('h1')?.focus({ preventScroll: true }); }, []);
  useLayoutEffect(() => {
    if (!shown || !item) return;
    const verdict = verdictBox.current;
    if (verdict) reveal([verdict.closest('.TrainerChoiceRow') ?? body.current?.querySelector('.TrainerChoiceRow--right, .TrainerEntry') ?? verdict], verdict);
  }, [shown, item]);
  useLayoutEffect(() => {
    if (!shown) return;
    // Leaving the field also closes the on-screen keyboard, which would cover the verdict. "I don't know" and "Try again"
    // go away once used, and focus with them.
    const active = document.activeElement;
    if (!active?.isConnected || active === document.body || active === field.current) primary.current?.focus({ preventScroll: true });
  }, [shown, unsaved]);
  useLayoutEffect(() => { if (problem && field.current) revealEntry(field.current); }, [problem]);

  const early = useEarly(shown && !!item);
  function choose(option: string) {
    if (locked) return;
    setProblem(null);
    // A struck choice that is chosen is brought back.
    if (struck.includes(option)) keep(afterChoice({ selected, struck }, option).struck);
    void sets.type(option);
  }
  /** Strikes a choice out, or brings it back. Struck, the chosen one is no longer chosen. */
  function strike(option: string, on: boolean) {
    if (locked) return;
    const next = afterStrike({ selected, struck }, option, on);
    keep(next.struck);
    setProblem(null);
    if (next.selected !== selected) void sets.type('');
  }
  function check() {
    if (!item || locked) return;
    const { kind } = item.answer;
    if (!answered) return setProblem({ words: kind === 'choice' ? setText.chooseFirst : setText.typeFirst });
    // A phone keyboard adds a space after a word.
    const given = entry.trim();
    const grade = gradeAnswer(item.answer, given);
    if (grade.status === 'not-a-number') {
      setProblem({ words: item.answer.kind === 'numeric' ? numberProblem(item.answer.entry, given) : setText.typeFirst });
      // The browser's own scroll to the field would stop the one to the correction.
      field.current?.focus({ preventScroll: true });
      return;
    }
    setProblem(null);
    void sets.check({ kind, given, ok: grade.status === 'right' });
  }
  function goOn() {
    if (early()) return;
    if (missing) (flow?.onPass ?? onLeave)();
    else if (failed) retry();
    else if (!locked) check();
    else if (shown && !unsaved) void sets.next();
  }
  const dontKnow = () => {
    if (!item || locked || early()) return;
    setProblem(null);
    void sets.dontKnow(item.answer.kind);
  };

  const onKey = useRef<(event: KeyboardEvent) => void>(() => {});
  onKey.current = event => {
    // The listener outlives the page by a frame.
    if (!body.current || !keys || event.defaultPrevented || event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
    const target = event.target instanceof Element ? event.target : null;
    // What is typed into the calculator is the calculator's.
    if (target?.closest('input, textarea, select, .TrainerCalc')) return;
    const key = shortcut(event);
    // A to D, or 1 to 4, by the place on the screen.
    const option = order[/^[a-z]$/.test(key) ? key.charCodeAt(0) - 97 : Number(key) - 1];
    if (key === 'enter') {
      if (target?.closest('button, summary, a')) return;
      goOn();
    } else if (option && !locked) {
      choose(option.id);
      body.current?.querySelector<HTMLElement>(`[data-option="${option.id}"]`)?.focus();
    } else if (key === 'n') dontKnow();
    else if (key === 'f' && item) setFlagging(open => !open);
    else if (key === CALCULATOR_KEY && calculator) calculator.toggle();
    else return;
    event.preventDefault();
  };
  useEffect(() => {
    const listen = (event: KeyboardEvent) => onKey.current(event);
    document.addEventListener('keydown', listen);
    return () => document.removeEventListener('keydown', listen);
  }, []);

  const verdict = shown && view.phase === 'checked' ? { given: view.given, ok: view.ok, id: `${pick.item}-verdict`, boxRef: verdictBox } : null;
  const grade = verdict && item ? gradeAnswer(item.answer, verdict.given) : null;
  const trap = grade && grade.status !== 'not-a-number' ? grade.trap : null;
  const finish = view.phase === 'checked' && view.last;
  const why = !next ? '' : flow!.reads() ? comingText.read : comingText[next.pick.why];

  // Last in the bar: where the question has to move for the panel, nothing else comes under the pointer.
  const calculatorButton = calculator ? <button type="button" class="TrainerSet__tool" ref={calculator.buttonRef} aria-label={setText.calculator}
    aria-pressed={calculator.open} aria-keyshortcuts={CALCULATOR_KEY.toUpperCase()} onClick={calculator.toggle}><Icon icon="calculator" /></button> : null;
  return <Page title={title} bar={flow?.bar} class={`TrainerSet${flow ? ' TrainerSet--next' : ''}${item?.passage ? ' TrainerSet--split' : ''}`}
    trailing={<>{flow || (corner && pick.why === 'chosen') ? null : <span class="TrainerSet__reason">{reasonText[pick.why]}</span>}{corner ?? (flow ? null : <Button onClick={onLeave}>{setText.leave}</Button>)}{calculatorButton}</>}>
    {item?.passage ? <section class="TrainerPassage" ref={passage} aria-label={setText.passage}><Content item={item} id="passage" blocks={item.passage} /></section> : null}
    <div class="TrainerQuestion" ref={body}>
      <p class="TrainerSet__announcer" role="status">{verdict ? verdictWord(verdict.given, verdict.ok) : loading ? setText.loading : ''}</p>
      {missing ? <p>{flow ? nextText.missing : setText.missing}</p> : failed ? <p>{setText.loadFailed}</p> : loading ? <p aria-hidden="true">{setText.loading}</p> : null}
      {item ? <>
        {pick.item.startsWith('x-') ? <p class="TrainerSet__extra">{packsText.extra}</p> : null}
        <Content item={item} id="stem" blocks={item.stem} />
        {item.answer.kind === 'choice'
          ? <Choices item={item} order={order} selected={selected} locked={locked} verdict={verdict} onChoose={choose} struck={struck} strikeMode={striking} onStrike={strike} />
          : <Entry item={item} answer={item.answer} value={entry} locked={locked} problem={problem?.words ?? null} fieldRef={field} onEnter={goOn}
              onType={text => { setProblem(null); void sets.type(text); }} />}
        {verdict && (item.answer.kind !== 'choice' || verdict.given === null) ? <Verdict item={item} {...verdict} /> : null}
        {verdict ? <section class="TrainerExplanation">
          <h2>{setText.explanation}</h2>
          <Content item={item} id="explanation" blocks={item.explanation} />
          <p class="TrainerExplanation__skill">{flow ? flow.today() : fill(setText.skill, { skill })}</p>
          {trap && onTrap ? <Button onClick={() => onTrap(pick.skill, trap)}>{setText.trap}</Button> : null}
        </section> : null}
      </> : null}
      {/* One button in one place, so that the focus stays on it from Check to Next. */}
      <div class="TrainerSet__buttons">
        <button ref={primary} type="button" class="TrainerButton TrainerButton--primary" aria-label={next && shown ? [fill(nextText.coming, { skill: next.skill }), why].filter(Boolean).join(', ') : undefined}
          aria-keyshortcuts="Enter" aria-disabled={unsaved || saving || (!item && !failed && !missing) || undefined} data-idle={item && !locked && !answered ? '' : undefined}
          onKeyDown={event => { if (event.repeat) event.preventDefault(); }} onClick={goOn}>
          {missing ? flow ? setText.next : setText.leave : failed ? trainerText.tryAgain : saving ? setText.saving : !shown ? setText.check : finish && !flow ? setText.finish : setText.next}
        </button>
        {flow && failed ? <Button onClick={flow.onPass}>{nextText.another}</Button> : shown || failed || missing ? null : <button type="button" class="TrainerButton TrainerButton--quiet" aria-keyshortcuts="N" aria-disabled={!item || saving || undefined} onClick={dontKnow}>{setText.dontKnow}</button>}
        {/* The exam's switch for its row buttons, at the end of the row, under them. It is there while there is something to strike. */}
        {order.length && !locked && !failed && !missing ? <IconButton icon="eliminator" variant="toggle" size="eliminator" pressed={striking} label={setText.strikeout} onClick={() => strikeMode.set(!striking)} /> : null}
        {item?.answer.kind === 'choice' ? <p class="TrainerSet__problem" role="status">{problem?.words}</p> : null}
        {next && shown && !saving ? <Coming skill={next.skill} why={why} /> : null}
      </div>
      <div class="TrainerSet__notices" role="alert">{unsaved ? <Notice action={trainerText.tryAgain} onAction={() => { void sets.retry(); }}>{setText.unsaved}</Notice> : null}</div>
      {flow ? <div class="TrainerSet__notices" role="status">{flow.notice}</div> : null}
      {item ? <Flag pick={pick} open={flagging} onOpen={setFlagging} onFlag={onFlag} /> : null}
    </div>
    </Page>;
}
