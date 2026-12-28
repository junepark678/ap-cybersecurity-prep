// The documents of the phone's sheet page and of a focus session (#708). A sheet is the desktop's own (`SheetBody`,
// `Steps`, `MoreExamples`), so that it can do all that it does there: steps one by one, further examples, traps, the
// trap a wrong answer named, and the record of the reading. `phone.css` gives it the phone's colours and sizes. The
// bars above, the clock of a session and the ways in and out are native (`skill/SheetPage.kt`, `skill/FocusClock.kt`).
// Like a question it scrolls as the page itself.
import type { ComponentChildren, RefObject } from 'preact';
import { useEffect, useLayoutEffect, useRef, useState } from 'preact/hooks';
import { ExampleList, MoreExamples, NoSheet, openSheet, SheetBody, useEarly, useSheet, type OpenSheet, type SheetMemory } from '../../screens/trainer';
import { fill } from '../../text/trainer';
import { setText } from '../../text/trainer-set';
import { sheetText } from '../../text/trainer-sheets';
import { skillsText } from '../../text/trainer-skills';
import { MORE_MINUTES, type ChecksNow } from '../../trainer/focus';
import type { SetController, SetView } from '../../trainer/set';
import type { TrainerIndex, TrainerPack, TrainerSheet } from '../../trainer/types';
import { useFinish } from './finish';
import type { Shown } from './Question';

type ReadPack = (skill: string) => Promise<TrainerPack>;
const still = (): boolean => matchMedia('(prefers-reduced-motion: reduce)').matches;

/** A tap opened this long ago at most is what brought the new lines. What a pack or a formula adds later moves nothing. */
const OPENED_MS = 500;

/**
 * Brings into view what a tap has just opened: the next step, the answer, another example. It scrolls by the least
 * that shows it down to the buttons under it, and never so far that its beginning leaves at the top.
 */
function useOpened(root: RefObject<HTMLElement | null>): void {
  useEffect(() => {
    const box = root.current;
    if (!box) return undefined;
    let tapped = -OPENED_MS;
    const tap = () => { tapped = performance.now(); };
    const watch = new MutationObserver(records => {
      if (performance.now() - tapped > OPENED_MS) return;
      const added = records.flatMap(({ addedNodes }) => [...addedNodes]).filter((node): node is HTMLElement => node instanceof HTMLElement && node.isConnected);
      if (!added.length) return;
      tapped = -OPENED_MS;
      const first = added[0], last = first.closest('.SheetExample, .SheetMore')?.querySelector('.SheetExample__foot') ?? added[added.length - 1];
      // The bar of the system lies over the end of the window.
      const under = parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--phone-inset-bottom')) || 0;
      const shift = Math.min(first.getBoundingClientRect().top - 12, last.getBoundingClientRect().bottom + 16 + under - window.innerHeight);
      if (shift > 0) window.scrollBy({ top: shift, behavior: still() ? 'instant' : 'smooth' });
    });
    box.addEventListener('click', tap, true);
    watch.observe(box, { childList: true, subtree: true });
    return () => { box.removeEventListener('click', tap, true); watch.disconnect(); };
  }, []);
}

/** Comes back to where the sheet was left, or to the trap that a question named, once the sheet is there. */
function usePlace(root: RefObject<HTMLElement | null>, kept: { scroll: number }, trap: string | null, ready: boolean): void {
  useLayoutEffect(() => {
    if (!ready) return undefined;
    const row = trap === null ? null : root.current?.querySelector<HTMLElement>(`[data-trap="${CSS.escape(trap)}"]`);
    if (row) row.scrollIntoView({ block: 'center' });
    else window.scrollTo(0, trap === null ? kept.scroll : 0);
    if (trap !== null) return undefined;
    const keep = () => { kept.scroll = window.scrollY; };
    window.addEventListener('scroll', keep, { passive: true });
    return () => window.removeEventListener('scroll', keep);
  }, [ready]);
}

export interface SheetDocumentProps {
  skill: string;
  /** The trap to open at. */
  trap: string | null;
  /** It was opened over a question, and belongs to that question's set: it records nothing and begins nothing. */
  inSet: boolean;
  index: TrainerIndex;
  pack: ReadPack;
  memory: SheetMemory;
  clock: () => number;
  /** The quick checks that can be asked now. */
  checks: (sheet: TrainerSheet, asOf: number) => ChecksNow;
  onChecks: (sheet: TrainerSheet) => void;
  onRead: (sheet: TrainerSheet, ms: number) => Promise<unknown>;
  /** Whether everything is there, and the page can be shown. */
  onShown: (settled: boolean) => void;
}

/** One sheet, as the document of its own page. */
export function SheetDocument({ skill, trap, inSet, index, pack, memory, clock, checks, onChecks, onRead, onShown }: SheetDocumentProps) {
  const loaded = useSheet(index, pack, skill), { sheet, failed } = loaded;
  const root = useRef<HTMLDivElement>(null);
  const kept = openSheet(memory, skill);
  useOpened(root);
  useFinish(root);
  usePlace(root, kept, trap, !!sheet);
  useLayoutEffect(() => { onShown(sheet !== undefined || failed); }, [sheet !== undefined, failed]);
  return <div class="PhoneDoc PhoneDoc--sheet" ref={root}>
    {sheet ? <SheetBody sheet={sheet} kept={kept} clock={clock} trap={trap ?? undefined} onRead={inSet ? undefined : ms => onRead(sheet, ms)} after={<>
      <MoreExamples sheet={sheet} kept={kept} />
      {inSet ? null : <Checks now={asOf => checks(sheet, asOf)} clock={clock} onChecks={() => onChecks(sheet)} />}
    </>} /> : <NoSheet {...loaded} />}
  </div>;
}

/** The quick checks that can be asked now, as a button at the end of the sheet. Those just answered come back by themselves. */
function Checks({ now, clock, onChecks }: { now: (asOf: number) => ChecksNow; clock: () => number; onChecks: () => void }) {
  const [asOf, setAsOf] = useState(clock);
  const { steps: { length: count }, backAt } = now(asOf);
  useEffect(() => {
    if (backAt === null) return undefined;
    const timer = setTimeout(() => setAsOf(clock()), Math.max(0, backAt - clock()));
    return () => clearTimeout(timer);
  }, [backAt, asOf]);
  return count ? <div class="PhoneDoc__end">
    <button type="button" class="PhoneButton" onClick={onChecks}>{count > 1 ? fill(sheetText.answerChecks, { count }) : sheetText.answerCheck}</button>
  </div> : null;
}

// ---- A focus session ------------------------------------------------------------------------------------------------

type Stage = Extract<SetView, { phase: 'reading' | 'spare' | 'timeup' }>;

/** Whether the set on the question page is a focus session, at any point of it. */
export const isFocus = (view: SetView): boolean => view.phase !== 'idle' && view.plan.mode === 'focus';

export interface FocusDocumentProps {
  sets: SetController;
  step: (work: () => Promise<void>) => Promise<void>;
  index: TrainerIndex;
  pack: ReadPack;
  memory: SheetMemory;
  clock: () => number;
  onRead: (sheet: TrainerSheet, ms: number) => Promise<unknown>;
  onShown: (shown: Shown) => void;
  /** The question of the session, which this shows while there is one. */
  children: ComponentChildren;
}

/**
 * The document of the question page during a focus session: its sheets to read, then `children`, which is the question,
 * then the further examples where no question is left, or the choice when the time is up. The session is the set
 * controller's and ends as every set does.
 */
export function FocusDocument({ sets, children, ...rest }: FocusDocumentProps) {
  // The host draws each stage together with its native title. A separate subscription would
  // remove the last stage while Android still shows it behind the result.
  const view = sets.view();
  // The set counts its time when it is read, and keeps it for a restart.
  useEffect(() => {
    const tick = setInterval(() => sets.time(), 1000);
    return () => clearInterval(tick);
  }, [sets]);
  // Each sheet is a page of its own, as each of the stages after the questions.
  const stage = view.phase === 'reading' ? `read ${view.skill}` : view.phase;
  return view.phase === 'reading' || view.phase === 'spare' || view.phase === 'timeup' ? <FocusStage key={stage} view={view} sets={sets} {...rest} /> : <>{children}</>;
}

function FocusStage({ view, sets, step, index, pack, memory, clock, onRead, onShown }: Omit<FocusDocumentProps, 'children'> & { view: Stage }) {
  const early = useEarly(view.phase);
  const act = (work: () => Promise<void>) => () => { if (!early()) void step(work); };
  if (view.phase === 'reading') return <Reading view={view} index={index} pack={pack} memory={memory} clock={clock} onRead={onRead} onShown={onShown} onNext={act(() => sets.next())} />;
  if (view.phase === 'spare') return <Spares view={view} index={index} pack={pack} memory={memory} onShown={onShown} onEnd={act(() => sets.end())} />;
  return <Settled onShown={onShown}>
    <h2 class="PhoneDoc__title">{sheetText.timeUp}</h2>
    <p class="PhoneDoc__count">{fill(skillsText.result, { right: view.answers.filter(({ ok }) => ok).length, count: view.answers.length })}</p>
    <div class="PhoneDoc__end">
      <button type="button" class="PhoneButton PhoneButton--text" onClick={act(() => sets.extend(MORE_MINUTES))}>{fill(sheetText.addMinutes, { minutes: MORE_MINUTES })}</button>
      <button type="button" class="PhoneButton" onClick={act(() => sets.end())}>{sheetText.stop}</button>
    </div>
  </Settled>;
}

/** A stage that waits for nothing. */
function Settled({ onShown, children }: { onShown: (shown: Shown) => void; children: ComponentChildren }) {
  useLayoutEffect(() => {
    onShown({ key: 'timeup', loaded: false, settled: true });
    window.scrollTo(0, 0);
  }, []);
  return <div class="PhoneDoc PhoneDoc--sheet PhoneDoc--in">{children}</div>;
}

/** The sheet of a session, with the way on at its end. */
function Reading({ view: { plan, skill, checks, more }, index, pack, memory, clock, onRead, onShown, onNext }: {
  view: Extract<Stage, { phase: 'reading' }>; index: TrainerIndex; pack: ReadPack; memory: SheetMemory; clock: () => number;
  onRead: FocusDocumentProps['onRead']; onShown: (shown: Shown) => void; onNext: () => void;
}) {
  const loaded = useSheet(index, pack, skill), { sheet, failed } = loaded;
  const root = useRef<HTMLDivElement>(null);
  // A new session begins the sheet at its top. One that is gone on with finds it where it was.
  const [kept] = useState<OpenSheet>(() => {
    const open = openSheet(memory, skill);
    return open.session === plan.set ? open : Object.assign(open, { session: plan.set, scroll: 0 });
  });
  useOpened(root);
  useFinish(root);
  usePlace(root, kept, null, !!sheet);
  useLayoutEffect(() => { onShown({ key: `read ${skill}`, loaded: false, settled: sheet !== undefined || failed }); }, [sheet !== undefined, failed]);
  const next = checks > 1 ? fill(sheetText.goToChecks, { count: checks }) : checks ? sheetText.goToCheck : more ? sheetText.goToSheet : sheetText.goToQuestions;
  return <div class="PhoneDoc PhoneDoc--sheet PhoneDoc--in" ref={root}>
    {sheet ? <SheetBody sheet={sheet} kept={kept} clock={clock} onRead={ms => onRead(sheet, ms)} /> : <NoSheet {...loaded} />}
    <div class="PhoneDoc__end"><button type="button" class="PhoneButton" onClick={onNext}>{next}</button></div>
  </div>;
}

/** No question is left and the time is not up: the further examples of the session's sheets, and the way out. */
function Spares({ view: { skills }, index, pack, memory, onShown, onEnd }: {
  view: Extract<Stage, { phase: 'spare' }>; index: TrainerIndex; pack: ReadPack; memory: SheetMemory; onShown: (shown: Shown) => void; onEnd: () => void;
}) {
  const root = useRef<HTMLDivElement>(null);
  const [loaded, setLoaded] = useState(0);
  useOpened(root);
  useFinish(root);
  useLayoutEffect(() => { onShown({ key: 'spare', loaded: false, settled: loaded >= skills.length }); }, [loaded >= skills.length]);
  useLayoutEffect(() => { window.scrollTo(0, 0); }, []);
  return <div class="PhoneDoc PhoneDoc--sheet PhoneDoc--in" ref={root}>
    <h2 class="PhoneDoc__title">{sheetText.spare}</h2>
    <div class="Sheet">{skills.map(skill => <Spare key={skill} skill={skill} index={index} pack={pack} memory={memory} titled={skills.length > 1} onLoad={() => setLoaded(count => count + 1)} />)}</div>
    <div class="PhoneDoc__end"><button type="button" class="PhoneButton" onClick={onEnd}>{setText.finish}</button></div>
  </div>;
}

/** The further examples of one sheet, under its title where there are several. */
function Spare({ skill, index, pack, memory, titled, onLoad }: { skill: string; index: TrainerIndex; pack: ReadPack; memory: SheetMemory; titled: boolean; onLoad: () => void }) {
  const loaded = useSheet(index, pack, skill), { sheet, failed } = loaded;
  useLayoutEffect(() => { if (sheet !== undefined || failed) onLoad(); }, [sheet !== undefined || failed]);
  return <section>
    {titled ? <h2>{index.sheets.find(listed => listed.skill === skill)?.title}</h2> : null}
    {sheet ? <ExampleList sheet={sheet} kept={openSheet(memory, skill)} /> : <NoSheet {...loaded} />}
  </section>;
}
