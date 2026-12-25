import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Dialog } from '../../../components';
import { fill, trainerText } from '../../../text/trainer';
import { reasonText, setText } from '../../../text/trainer-set';
import { gradeAnswer } from '../../../trainer/grade';
import type { SetController, SetView } from '../../../trainer/set';
import type { Pick, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { Choices, Entry, Verdict, verdictWord } from './Answer';
import { Content } from './Content';
import { Flag, type FlagRecord } from './Flag';
import { reveal, revealEntry, useKeyboardRoom, useLate, useLeaveGuard, useScrollStop, useSetClock, useSetView } from './hooks';
import { createItems, numberProblem, optionOrder, shortcut, type Items } from './question';
import './Set.css';

export interface SetScreenProps {
  sets: SetController;
  index: TrainerIndex;
  /** Loads the questions of a group. */
  pack: (group: string) => Promise<TrainerPack>;
  onFlag: (record: FlagRecord) => Promise<unknown>;
  /** Goes back to where the set was opened, by the way that `intercept` guards. */
  onLeave: () => void;
  /** While the handler is set, it is asked before each way back and answers true to stay. Returns how to take it away. */
  intercept: (handler: () => boolean) => () => void;
  /** Opens the focus sheet at a trap. Without it there is no link (#533). */
  onTrap?: (skill: string, trap: string) => void;
  /** What a focus session (#533) puts in the place of Leave. The session then keeps the set's clock
   * itself, and does not say again that the learner chose the skill. */
  corner?: ComponentChildren;
}

type Running = Extract<SetView, { phase: 'question' | 'checked' }>;

/** The running set (#532): one question at a time with its feedback, then how it went. */
export function SetScreen({ sets, index, pack, onFlag, onLeave, intercept, onTrap, corner }: SetScreenProps) {
  const view = useSetView(sets);
  const [items] = useState(() => createItems(index, pack));
  useSetClock(sets, corner === undefined ? true : null);
  const guard = useLeaveGuard(view.phase === 'checked' ? view.saved : 'saved', intercept, onLeave);
  // A sheet and the choice at the end are the session's own.
  if (view.phase === 'idle' || view.phase === 'reading' || view.phase === 'timeup') return <Page title={trainerText.area} />;
  if (view.phase === 'ended') return <Ended view={view} onDone={onLeave} onRetry={() => { void sets.retry(); }} />;
  const skill = index.skills.find(({ id }) => id === view.pick.skill)?.title ?? '';
  return <>
    <Question key={`${view.plan.set} ${view.n}`} view={view} sets={sets} items={items} skill={skill} keys={!guard.asking}
      onFlag={onFlag} onLeave={onLeave} onTrap={onTrap} corner={corner} />
    {guard.asking ? <Dialog class="TrainerAsk" title={setText.leaveUnsaved} closeLabel={setText.stay} onClose={guard.stay}
      actions={<><Button onClick={guard.leave}>{setText.leave}</Button><Button onClick={guard.stay}>{setText.stay}</Button></>}>
      <p>{setText.leaveUnsavedWhy}</p>
    </Dialog> : null}
  </>;
}

/** The question of `pick`, or null while its pack loads or when that failed. `missing`: the pack is here and does not hold it. */
function useItem(items: Items, pick: Pick): { item: TrainerItem | null; failed: boolean; missing: boolean; retry: () => void } {
  const [attempt, setAttempt] = useState(0);
  const [failed, setFailed] = useState(false);
  const [, setLoaded] = useState(0);
  const item = items.ready(pick);
  useEffect(() => {
    if (item !== undefined) return undefined;
    let here = true;
    setFailed(false);
    items.load(pick).then(() => { if (here) setLoaded(count => count + 1); }, () => { if (here) setFailed(true); });
    return () => { here = false; };
  }, [attempt]);
  return { item: item ?? null, failed, missing: item === null, retry: () => setAttempt(count => count + 1) };
}

/** A second tap or key press so soon after the page changed was meant for the page before. */
const SETTLE_MS = 350;

function Question({ view, sets, items, skill, keys, onFlag, onLeave, onTrap, corner }: {
  view: Running; sets: SetController; items: Items; skill: string;
  /** False while a dialog takes the keys. */
  keys: boolean;
  onFlag: SetScreenProps['onFlag']; onLeave: () => void; onTrap: SetScreenProps['onTrap']; corner: ComponentChildren;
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
  const changed = useRef(performance.now());

  const locked = view.phase === 'checked';
  // The answer is stored first. The verdict then stays, also while a failed save is tried again.
  const stored = useRef(false);
  if (view.phase === 'checked' && view.saved !== 'saving') stored.current = true;
  const shown = view.phase === 'checked' && stored.current;
  const unsaved = shown && view.saved !== 'saved';
  const saving = useLate(locked && !shown);
  const loading = useLate(!item && !failed && !missing, 200);

  const entry = view.phase === 'checked' ? view.given ?? '' : view.text;
  const order = item ? optionOrder(plan.set, item) : [];
  const selected = order.find(({ id }) => id === entry)?.id ?? null;
  const answered = item?.answer.kind === 'choice' ? selected !== null : entry.trim() !== '';

  useKeyboardRoom(body);
  useScrollStop(passage, item);
  useLayoutEffect(() => { body.current?.closest('main')?.querySelector('h1')?.focus({ preventScroll: true }); }, []);
  useLayoutEffect(() => {
    if (!shown || !item) return;
    changed.current = performance.now();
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

  const early = () => performance.now() - changed.current < SETTLE_MS;
  function choose(option: string) {
    if (locked) return;
    setProblem(null);
    void sets.type(option);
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
    if (missing) onLeave();
    else if (failed) retry();
    else if (!locked) check();
    else if (shown && !unsaved) void sets.next();
  }
  const dontKnow = () => { if (item && !locked && !early()) void sets.dontKnow(item.answer.kind); };

  const onKey = useRef<(event: KeyboardEvent) => void>(() => {});
  onKey.current = event => {
    if (!keys || event.defaultPrevented || event.repeat || event.altKey || event.ctrlKey || event.metaKey) return;
    const target = event.target instanceof Element ? event.target : null;
    if (target?.closest('input, textarea, select')) return;
    const key = shortcut(event);
    const option = order[Number(key) - 1];
    if (key === 'enter') {
      if (target?.closest('button, summary, a')) return;
      goOn();
    } else if (option && !locked) {
      choose(option.id);
      body.current?.querySelector<HTMLElement>(`[data-option="${option.id}"]`)?.focus();
    } else if (key === 'd') dontKnow();
    else if (key === 'f' && item) setFlagging(open => !open);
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

  return <Page title={fill(setText.question, { n })} class={`TrainerSet${item?.passage ? ' TrainerSet--split' : ''}`}
    trailing={<>{corner && pick.why === 'chosen' ? null : <span class="TrainerSet__reason">{reasonText[pick.why]}</span>}{corner ?? <Button onClick={onLeave}>{setText.leave}</Button>}</>}
    action={<>
      <div role="alert">{unsaved ? <Notice action={trainerText.tryAgain} onAction={() => { void sets.retry(); }}>{setText.unsaved}</Notice> : null}</div>
      {item?.answer.kind === 'choice' ? <p class="TrainerSet__problem" role="status">{problem?.words}</p> : null}
      <div class="TrainerSet__buttons">
        {shown || failed || missing ? null : <button type="button" class="TrainerButton TrainerButton--quiet" aria-keyshortcuts="D" aria-disabled={!item || saving || undefined} onClick={dontKnow}>{setText.dontKnow}</button>}
        <button ref={primary} type="button" class="TrainerButton TrainerButton--primary" aria-disabled={unsaved || saving || (!item && !failed && !missing) || undefined}
          data-idle={item && !locked && !answered ? '' : undefined}
          onKeyDown={event => { if (event.repeat) event.preventDefault(); }} onClick={goOn}>
          {missing ? setText.leave : failed ? trainerText.tryAgain : saving ? setText.saving : !shown ? setText.check : finish ? setText.finish : setText.next}
        </button>
      </div>
      {item ? <p class="TrainerSet__keys">{item.answer.kind === 'choice' ? setText.keys : setText.keysTyped}</p> : null}
    </>}>
    {item?.passage ? <section class="TrainerPassage" ref={passage} aria-label={setText.passage}><Content item={item} id="passage" blocks={item.passage} /></section> : null}
    <div class="TrainerQuestion" ref={body}>
      <p class="TrainerSet__announcer" role="status">{verdict ? verdictWord(verdict.given, verdict.ok) : loading ? setText.loading : ''}</p>
      {missing ? <p>{setText.missing}</p> : failed ? <p>{setText.loadFailed}</p> : loading ? <p aria-hidden="true">{setText.loading}</p> : null}
      {item ? <>
        <Content item={item} id="stem" blocks={item.stem} />
        {item.answer.kind === 'choice'
          ? <Choices item={item} order={order} selected={selected} locked={locked} verdict={verdict} onChoose={choose} />
          : <Entry item={item} answer={item.answer} value={entry} locked={locked} problem={problem?.words ?? null} fieldRef={field} onEnter={goOn}
              onType={text => { setProblem(null); void sets.type(text); }} />}
        {verdict && (item.answer.kind !== 'choice' || verdict.given === null) ? <Verdict item={item} {...verdict} /> : null}
        {verdict ? <section class="TrainerExplanation">
          <h2>{setText.explanation}</h2>
          <Content item={item} id="explanation" blocks={item.explanation} />
          <p class="TrainerExplanation__skill">{fill(setText.skill, { skill })}</p>
          {trap && onTrap ? <Button onClick={() => onTrap(pick.skill, trap)}>{setText.trap}</Button> : null}
        </section> : null}
        <Flag pick={pick} open={flagging} onOpen={setFlagging} onFlag={onFlag} />
      </> : null}
    </div>
  </Page>;
}

/** Stands in for the end of a set until #535 draws it. */
function Ended({ view, onDone, onRetry }: { view: Extract<SetView, { phase: 'ended' }>; onDone: () => void; onRetry: () => void }) {
  const text = useRef<HTMLParagraphElement>(null);
  useLayoutEffect(() => { text.current?.closest('main')?.querySelector('h1')?.focus({ preventScroll: true }); }, []);
  const { answers } = view;
  return <Page title={setText.finished} class="TrainerSet"
    notice={view.saved === 'failed' ? <Notice action={trainerText.tryAgain} onAction={onRetry}>{setText.unsavedEnd}</Notice> : null}
    action={<Button variant="primary" onClick={onDone}>{setText.done}</Button>}>
    <p ref={text}>{answers.length ? fill(setText.score, { right: answers.filter(({ ok }) => ok).length, count: answers.length }) : setText.noneAnswered}</p>
  </Page>;
}
