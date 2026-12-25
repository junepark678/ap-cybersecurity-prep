import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, trainerText } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { sheetText } from '../../../text/trainer-sheets';
import { bySkill, MORE_MINUTES, timeLeft } from '../../../trainer/focus';
import type { SetController, SetView } from '../../../trainer/set';
import type { DoneAnswer, TrainerIndex, TrainerSheet } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { useSetClock, useSetView } from '../set/hooks';
import { SetScreen, type SetScreenProps } from '../set/SetScreen';
import { openSheet, type SheetMemory } from '../sheets/memory';
import { NoSheet, SheetBody } from '../sheets/SheetBody';
import { useSheet } from '../sheets/view';
import '../sheets/Sheets.css';
import './Focus.css';

export interface FocusScreenProps extends Omit<SetScreenProps, 'corner'> {
  memory: SheetMemory;
  clock: () => number;
  onRead: (sheet: TrainerSheet, ms: number) => Promise<unknown>;
}

/**
 * A focus session: one set of the set controller that begins with sheets. The questions are the set screen's own; this
 * adds the sheets, the clock, the pause, the choice when the time is up, and a short end.
 */
export function FocusScreen({ memory, clock, onRead, ...questions }: FocusScreenProps) {
  const { sets, index, pack, onLeave } = questions;
  const view = useSetView(sets);
  const [paused, setPaused] = useState(false);
  useSetClock(sets, !paused);

  const asking = view.phase === 'question' || view.phase === 'checked';
  const stage = paused ? 'paused' : asking ? 'question' : view.phase === 'reading' ? `reading ${view.skill}` : view.phase;
  // Each stage is a new page. The set screen moves focus itself, and the host does for the first one.
  const root = useRef<HTMLSpanElement>(null);
  const first = useRef(true);
  useLayoutEffect(() => {
    if (!first.current && !(asking && !paused)) root.current?.parentElement?.querySelector('h1')?.focus({ preventScroll: true });
    first.current = false;
  }, [stage]);

  // The clock stops with the page, and an answer that is not saved has to stay in sight.
  const unsaved = view.phase === 'checked' && view.saved !== 'saved';
  const corner = <>
    <Clock sets={sets} memory={memory} />
    <button type="button" class="TrainerCorner TrainerCorner--here" aria-label={sheetText.pause} aria-disabled={unsaved || undefined}
      onClick={() => { if (!unsaved) setPaused(true); }}><Icon icon="pause" /></button>
  </>;

  function page(): ComponentChildren {
    if (view.phase === 'ended') return <Ended view={view} index={index} onDone={onLeave} onRetry={() => { void sets.retry(); }} />;
    if (paused) return <Page title={sheetText.paused} class="FocusStop" action={<>
      <Button variant="primary" onClick={() => setPaused(false)}>{sheetText.goOn}</Button>
      <Button onClick={onLeave}>{sheetText.leave}</Button>
    </>}><p>{sheetText.pausedAbout}</p></Page>;
    if (view.phase === 'timeup') return <Page title={sheetText.timeUp} class="FocusStop" action={<>
      <Button variant="primary" onClick={() => { void sets.end(); }}>{sheetText.stop}</Button>
      <Button onClick={() => { void sets.extend(MORE_MINUTES); }}>{fill(sheetText.addMinutes, { minutes: MORE_MINUTES })}</Button>
    </>}><p>{fill(sheetText.soFar, count(view.answers))}</p></Page>;
    if (view.phase === 'reading') return <Reading key={view.skill} skill={view.skill} index={index} pack={pack} memory={memory} clock={clock} corner={corner}
      onRead={onRead} onNext={() => { void sets.next(); }} />;
    return <SetScreen {...questions} corner={corner} />;
  }
  return <><span ref={root} hidden />{page()}</>;
}

const count = (answers: readonly DoneAnswer[]) => ({ right: answers.filter(({ ok }) => ok).length, count: answers.length });

/** The time left. It can be put away; the set goes on counting. */
function Clock({ sets, memory }: { sets: SetController; memory: SheetMemory }) {
  const [shown, setShown] = useState(memory.clock);
  const [time, setTime] = useState(sets.time);
  useEffect(() => {
    // Also read while it is put away: each reading counts the time up to it.
    const tick = setInterval(() => setTime(sets.time()), 1000);
    return () => clearInterval(tick);
  }, [sets]);
  return <div class="FocusClock">
    {shown ? <><span class="FocusClock__time" role="timer" aria-label={sheetText.timeLeft}>{timeLeft(time)}</span><Icon icon="eye-off" /></> : <Icon icon="clock" />}
    <button type="button" aria-label={shown ? sheetText.hideClock : sheetText.showClock}
      onClick={() => { memory.clock = !shown; setTime(sets.time()); setShown(!shown); }} />
  </div>;
}

function Reading({ skill, index, pack, memory, clock, corner, onRead, onNext }: {
  skill: string; index: TrainerIndex; pack: SetScreenProps['pack']; memory: SheetMemory; clock: () => number; corner: ComponentChildren;
  onRead: FocusScreenProps['onRead']; onNext: () => void;
}) {
  const loaded = useSheet(index, pack, skill), { sheet } = loaded;
  return <Page title={index.sheets.find(sheet => sheet.skill === skill)?.title ?? ''} class="SheetPage SheetPage--session" trailing={corner}
    action={<Button variant="primary" onClick={onNext}>{sheet ? fill(sheetText.goToChecks, { count: sheet.checks.length }) : sheetText.goToQuestions}</Button>}>
    {sheet ? <SheetBody sheet={sheet} kept={openSheet(memory, skill)} clock={clock} onRead={ms => onRead(sheet, ms)} /> : <NoSheet {...loaded} />}
  </Page>;
}

function Ended({ view, index, onDone, onRetry }: { view: Extract<SetView, { phase: 'ended' }>; index: TrainerIndex; onDone: () => void; onRetry: () => void }) {
  const { answers, ms, saved } = view;
  const minutes = Math.max(1, Math.round(ms / 60_000));
  return <Page title={sheetText.finished} class="FocusStop"
    notice={saved === 'failed' ? <Notice action={trainerText.tryAgain} onAction={onRetry}>{setText.unsavedEnd}</Notice> : null}
    action={<Button variant="primary" onClick={onDone}>{sheetText.done}</Button>}>
    <p>{answers.length ? fill(minutes === 1 ? sheetText.spentOne : sheetText.spent, { minutes, ...count(answers) }) : sheetText.noAnswers}</p>
    {answers.length ? <section aria-labelledby="focus-by-skill">
      <h2 id="focus-by-skill">{sheetText.bySkill}</h2>
      <ul class="TrainerList">{bySkill(answers).map(row => <li key={row.skill}>
        <span>{index.skills.find(({ id }) => id === row.skill)?.title}</span>
        <span class="TrainerList__state">{fill(sheetText.result, row)}</span>
      </li>)}</ul>
    </section> : null}
  </Page>;
}
