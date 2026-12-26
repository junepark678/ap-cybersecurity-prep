import type { ComponentChildren } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill } from '../../../text/trainer';
import { setText } from '../../../text/trainer-set';
import { sheetText } from '../../../text/trainer-sheets';
import { MORE_MINUTES, timeLeft } from '../../../trainer/focus';
import type { SetController, SetView } from '../../../trainer/set';
import type { TrainerIndex, TrainerSheet } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { useEarly, useSetClock, useSetView } from '../set/hooks';
import { SetScreen, type SetScreenProps } from '../set/SetScreen';
import { openSheet, type SheetMemory } from '../sheets/memory';
import { ExampleList } from '../sheets/MoreExamples';
import { NoSheet, SheetBody, useSheetScroll } from '../sheets/SheetBody';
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
 * adds the sheets, the clock, the pause, the examples when no question is left and the choice when the time is up. It ends as every set does.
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

  const early = useEarly(stage);

  // The clock stops with the page, and an answer that is not saved has to stay in sight.
  const unsaved = view.phase === 'checked' && view.saved !== 'saved';
  const corner = <>
    <Clock sets={sets} />
    <button type="button" class="TrainerCorner TrainerCorner--here" aria-label={sheetText.pause} aria-disabled={unsaved || undefined}
      onClick={() => { if (!unsaved) setPaused(true); }}><Icon icon="pause" /></button>
  </>;

  function page(): ComponentChildren {
    if (paused && view.phase !== 'ended') return <Page title={sheetText.paused} class="FocusStop" action={<>
      <Button variant="primary" onClick={() => setPaused(false)}>{sheetText.goOn}</Button>
      <Button onClick={onLeave}>{sheetText.leave}</Button>
    </>}><p>{sheetText.pausedAbout}</p></Page>;
    if (view.phase === 'timeup') return <Page title={sheetText.timeUp} class="FocusStop" action={<>
      <Button variant="primary" onClick={() => { if (!early()) void sets.end(); }}>{sheetText.stop}</Button>
      <Button onClick={() => { if (!early()) void sets.extend(MORE_MINUTES); }}>{fill(sheetText.addMinutes, { minutes: MORE_MINUTES })}</Button>
    </>}><p>{fill(sheetText.soFar, { right: view.answers.filter(({ ok }) => ok).length, count: view.answers.length })}</p></Page>;
    if (view.phase === 'spare') return <Page title={sheetText.spare} class="SheetPage SheetPage--middle SheetPage--session FocusSpare" trailing={corner}
      action={<Button variant="primary" onClick={() => { if (!early()) void sets.end(); }}>{setText.finish}</Button>}>
      <p class="FocusSpare__about">{sheetText.spareAbout}</p>
      <Spares view={view} index={index} pack={pack} memory={memory} />
    </Page>;
    if (view.phase === 'reading') return <Reading key={view.skill} view={view} index={index} pack={pack} memory={memory} clock={clock} corner={corner}
      onRead={onRead} onNext={() => { if (!early()) void sets.next(); }} />;
    return <SetScreen {...questions} corner={corner} />;
  }
  return <><span ref={root} hidden />{page()}</>;
}

/** The time left. It can be put away; the set goes on counting. */
function Clock({ sets }: { sets: SetController }) {
  const [shown, setShown] = useState(sets.clockShown);
  const [time, setTime] = useState(sets.time);
  useEffect(() => {
    // Also read while it is put away: each reading counts the time up to it.
    const tick = setInterval(() => setTime(sets.time()), 1000);
    return () => clearInterval(tick);
  }, [sets]);
  return <div class="FocusClock">
    {shown ? <><span class="FocusClock__time" role="timer" aria-label={sheetText.timeLeft}>{timeLeft(time)}</span><Icon icon="eye-off" /></> : <Icon icon="clock" />}
    <button type="button" aria-label={shown ? sheetText.hideClock : sheetText.showClock}
      onClick={() => { void sets.showClock(!shown); setTime(sets.time()); setShown(!shown); }} />
  </div>;
}

interface SparesProps { index: TrainerIndex; pack: SetScreenProps['pack']; memory: SheetMemory }

/** The further examples of the session's sheets. A pause comes back to where they were left. */
function Spares({ view: { plan, skills }, memory, ...packs }: SparesProps & { view: Extract<SetView, { phase: 'spare' }> }) {
  const root = useRef<HTMLDivElement>(null);
  const [kept] = useState(() => memory.spare.session === plan.set ? memory.spare : memory.spare = { session: plan.set, scroll: 0 });
  const [loaded, setLoaded] = useState(0);
  useSheetScroll(root, kept, undefined, loaded === skills.length);
  return <div class="Sheet" ref={root}>
    {skills.map(skill => <Spare key={skill} skill={skill} memory={memory} {...packs} onLoad={() => setLoaded(count => count + 1)} />)}
  </div>;
}

/** The further examples of one sheet, under its title. */
function Spare({ skill, index, pack, memory, onLoad }: SparesProps & { skill: string; onLoad: () => void }) {
  const loaded = useSheet(index, pack, skill), { sheet } = loaded;
  useLayoutEffect(() => { if (sheet !== undefined) onLoad(); }, [sheet !== undefined]);
  return <section aria-labelledby={`spare-${skill}`}>
    <h2 id={`spare-${skill}`}>{index.sheets.find(sheet => sheet.skill === skill)?.title}</h2>
    {sheet ? <ExampleList sheet={sheet} kept={openSheet(memory, skill)} /> : <NoSheet {...loaded} />}
  </section>;
}

function Reading({ view: { plan, skill, checks, more }, index, pack, memory, clock, corner, onRead, onNext }: {
  view: Extract<SetView, { phase: 'reading' }>; index: TrainerIndex; pack: SetScreenProps['pack']; memory: SheetMemory; clock: () => number; corner: ComponentChildren;
  onRead: FocusScreenProps['onRead']; onNext: () => void;
}) {
  const loaded = useSheet(index, pack, skill), { sheet } = loaded;
  const [kept] = useState(() => {
    const sheet = openSheet(memory, skill);
    return sheet.session === plan.set ? sheet : Object.assign(sheet, { session: plan.set, scroll: 0 });
  });
  const next = checks > 1 ? fill(sheetText.goToChecks, { count: checks }) : checks ? sheetText.goToCheck : more ? sheetText.goToSheet : sheetText.goToQuestions;
  return <Page title={index.sheets.find(sheet => sheet.skill === skill)?.title ?? ''} class="SheetPage SheetPage--middle SheetPage--session" trailing={corner}
    action={<Button variant="primary" onClick={onNext}>{next}</Button>}>
    {sheet ? <SheetBody sheet={sheet} kept={kept} clock={clock} onRead={ms => onRead(sheet, ms)} /> : <NoSheet {...loaded} />}
  </Page>;
}
