import { render } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { createTrainerPackLoader, TrainerPackError, type TrainerPackLoader } from '../content/trainer-packs';
import { Button, createSheetMemory, FocusScreen, isInSet, isSheetPlace, Notice, Page, SetScreen, SettingsScreen, Sheets, StartScreen, SyncNotice, SyncScreen, TrainerLayout, type SyncSetup, useSetClock } from '../screens/trainer';
import { trainerText } from '../text/trainer';
import { startText } from '../text/trainer-start';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import { createSetController, type SetController, type Step } from '../trainer/set';
import { webPrivateStore } from '../trainer/store-web';
import type { EventLog, FoldLearner, OpenSet, Prefs, SetPlan, TrainerIndex } from '../trainer/types';
import { bindBack, createTrainerNav, type TrainerNav } from './trainer-nav';

/** What the Trainer runs on. `pack` reads one group's questions. */
export interface TrainerBackend {
  /** The questions, and the set that runs over them. Both are null when the build carries no questions. */
  index: TrainerIndex | null;
  sets: SetController | null;
  pack: TrainerPackLoader['pack'];
  log: EventLog;
  /** From `openSyncSetup`, whose `log` is then the one above. None in a browser, which has no sync folder. */
  sync?: SyncSetup;
  fold: FoldLearner;
  clock(): number;
}

const NOW_TICK_MS = 60_000;

const randomHex = (bytes: number): string => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

/**
 * Opens the bank, the log and the set over them. The browser keeps the log in its own storage; the app's store comes
 * with #537. A fault in the index other than there being none rejects.
 */
export async function openBackend(loader: TrainerPackLoader, storage: Storage): Promise<TrainerBackend> {
  let index: TrainerIndex | null = null;
  try {
    const read = await loader.index();
    if (read.packs.length) index = read;
  } catch (error) {
    // A build without a bank: `missing` in a browser, and `broken` in the desktop host, which answers with a page.
    if (!(error instanceof TrainerPackError && (error.code === 'missing' || error.code === 'broken'))) throw error;
  }
  const store = webPrivateStore(storage);
  const log = await openEventLog(store, Date.now, randomHex, async () =>
    ({ name: 'Browser', platform: 'web', app: '0.1.0', tz: Intl.DateTimeFormat().resolvedOptions().timeZone }));
  const sets = index && createSetController({ log, store, index, fold: foldLearner, clock: Date.now, random: randomHex });
  return { index, sets, pack: loader.pack, log, fold: foldLearner, clock: Date.now };
}

let opened: Promise<TrainerBackend> | undefined;
/**
 * One log and one running set for the window, however often the Trainer is opened, so that an answer that could not be
 * saved yet outlives a visit to Home. What failed to open is opened anew when asked again.
 */
function openForWindow(): Promise<TrainerBackend> {
  opened ??= openBackend(createTrainerPackLoader(), localStorage);
  opened.catch(() => { opened = undefined; });
  return opened;
}

/**
 * The Trainer: its history, its learner's state and the screen for the place it is at. `onHome` is given where the
 * exam app surrounds it; the phone app has none, and there it does not take focus as it opens.
 */
export function TrainerHost({ onHome, open = openForWindow, nav: given }: { onHome?: () => void; open?: () => Promise<TrainerBackend>; nav?: TrainerNav }) {
  const [nav] = useState(() => given ?? createTrainerNav(onHome));
  const [place, setPlace] = useState(nav.place);
  const [backend, setBackend] = useState<TrainerBackend | 'opening' | 'failed'>('opening');
  const root = useRef<HTMLDivElement>(null);
  const arrived = useRef(!!onHome);
  const [memory] = useState(createSheetMemory);

  // Before the first paint: a Back or an Escape that follows at once must find the Trainer listening.
  useLayoutEffect(() => bindBack(nav), [nav]);
  useLayoutEffect(() => nav.subscribe(() => { arrived.current = true; setPlace(nav.place()); }), [nav]);
  useEffect(() => {
    const title = document.title;
    document.title = trainerText.area;
    return () => { document.title = title; };
  }, []);

  const attempt = () => { setBackend('opening'); open().then(setBackend, () => setBackend('failed')); };
  useEffect(attempt, []);

  // Each arrival puts focus on the page's heading, or on the control the page names for a return to it, also when the page it arrived at has just finished opening.
  useLayoutEffect(() => {
    if (arrived.current) (root.current?.querySelector<HTMLElement>('[data-arrive]') ?? root.current?.querySelector('h1'))?.focus({ preventScroll: true });
  }, [place, typeof backend]);

  const message = (words: string, action?: preact.ComponentChildren) => <Page title={trainerText.area} action={action}><p>{words}</p></Page>;
  const at = place === 'set' || isInSet(place) ? null : isSheetPlace(place) ? 'sheets' : place === 'sync' ? 'settings' : place;
  return <TrainerLayout rootRef={root} at={at} onGo={nav.go} onHome={onHome}>
    {backend === 'opening' ? message(trainerText.opening)
      : backend === 'failed' ? message(trainerText.openFailed, <Button variant="primary" onClick={attempt}>{trainerText.tryAgain}</Button>)
      : place === 'start' || place === 'set' || isSheetPlace(place) ? !backend.index || !backend.sets ? message(trainerText.noQuestions)
        : place === 'start' ? <Start key={place} backend={backend} index={backend.index} sets={backend.sets} nav={nav} />
        : place === 'set' ? <Running key={place} backend={backend} index={backend.index} sets={backend.sets} nav={nav} memory={memory} />
        : <>{isInSet(place) ? <SetClock sets={backend.sets} /> : null}<Sheets index={backend.index} log={backend.log} fold={backend.fold} clock={backend.clock} pack={backend.pack} memory={memory} place={place} go={nav.go} back={nav.back}
            begin={(choice, steps) => begin(backend.sets!, nav, choice, steps)} /></>
      : place === 'settings' ? <SettingsScreen log={backend.log} sync={backend.sync ?? null} clock={backend.clock} onSync={() => nav.go('sync')} />
      : place === 'sync' ? <SyncScreen sync={backend.sync ?? null} clock={backend.clock} onBack={nav.back} />
      : <Page key={place} title={trainerText[place]}><p>{trainerText[`${place}Empty`]}</p></Page>}
  </TrainerLayout>;
}

/** Begins a set in place of any open one. An answer that could not be saved is tried once more first: no set starts over it. */
async function begin(sets: SetController, nav: TrainerNav, choice: Omit<SetPlan, 'set'>, steps?: readonly Step[]): Promise<boolean> {
  await sets.retry();
  const begun = await sets.start(choice, steps);
  if (begun) nav.go('set');
  return begun;
}

/** Reading about the trap of a question is time at its set. */
function SetClock({ sets }: { sets: SetController }) {
  useSetClock(sets);
  return null;
}

/** The set on screen: a focus session, or any other. */
function Running({ backend, index, sets, nav, memory }: { backend: TrainerBackend; index: TrainerIndex; sets: SetController; nav: TrainerNav; memory: ReturnType<typeof createSheetMemory> }) {
  const { log, pack, clock } = backend;
  const view = sets.view();
  const props = { sets, index, pack, onFlag: log.append.bind(log), onLeave: () => { nav.back(); }, intercept: nav.intercept, onTrap: (skill: string, trap: string) => nav.go(`trap/${skill}/${trap}`) };
  return view.phase !== 'idle' && view.plan.mode === 'focus'
    ? <FocusScreen {...props} memory={memory} clock={clock} onRead={({ skill, rev }, ms) => log.append({ type: 'sheet', skill, rev, ms })} />
    : <SetScreen {...props} />;
}

/** Start, over the learner's state as the log gives it. */
function Start({ backend, index, sets, nav }: { backend: TrainerBackend; index: TrainerIndex; sets: SetController; nav: TrainerNav }) {
  const { log, fold, clock } = backend;
  const [version, setVersion] = useState(0);
  const [now, setNow] = useState(clock);
  // Before the first paint: a change just after it must not be missed.
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  useEffect(() => { const tick = setInterval(() => setNow(clock()), NOW_TICK_MS); return () => clearInterval(tick); }, [clock]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);

  // The controller also counts the draft's time, which the log does not hold.
  const [open, setOpen] = useState<OpenSet | null | undefined>(undefined);
  useLayoutEffect(() => {
    let here = true;
    void sets.resumable().catch(() => null).then(found => { if (here) setOpen(found); });
    return () => { here = false; };
  }, [sets, version, now]);

  // The choice holds for this visit even if it could not be saved.
  const [chosen, setChosen] = useState<number | null>(null);
  const minutes = chosen ?? state.prefs.minutes;
  const [failed, setFailed] = useState<'startFailed' | 'lengthFailed' | null>(null);
  const starting = useRef(false);

  function choose(value: number) {
    setChosen(value);
    setFailed(null);
    const prefs: Prefs = { ...state.prefs, minutes: value };
    log.append({ type: 'prefs', ...prefs }).catch(() => setFailed('lengthFailed'));
  }
  /** Opens the set that `opening` puts on screen. One at a time, so a second tap opens nothing twice. */
  async function begin(opening: () => Promise<boolean>) {
    if (starting.current) return;
    starting.current = true;
    setFailed(null);
    const begun = await opening().catch(() => false);
    starting.current = false;
    if (begun) nav.go('set'); else setFailed('startFailed');
  }
  // An answer that could not be saved is tried once more first: no set starts over it.
  const start = () => begin(async () => { await sets.retry(); return sets.start({ mode: 'quick', minutes, program: null, skills: [] }); });
  // A set with nothing left to ask ends as it is continued, and the set screen says so.
  const resume = () => begin(async () => await sets.resume() || sets.view().phase === 'ended');

  return <StartScreen state={state} index={index} open={open} now={now} minutes={minutes}
    notice={failed ? <Notice action={failed === 'startFailed' ? trainerText.tryAgain : undefined} onAction={start}>{startText[failed]}</Notice> : <SyncNotice sync={backend.sync ?? null} clock={clock} onOpen={() => nav.go('sync')} />}
    onMinutes={choose} onStart={() => { void start(); }} onContinue={() => { void resume(); }} onSettings={() => nav.go('settings')} />;
}

/** Draws the Trainer alone, as the phone app does. The result's `back` is what Android's Back calls (#543). */
export function mountTrainer(element: HTMLElement): TrainerNav {
  const nav = createTrainerNav();
  render(<TrainerHost nav={nav} />, element);
  return nav;
}
