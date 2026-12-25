import { render } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { createTrainerPackLoader, TrainerPackError, type TrainerPackLoader } from '../content/trainer-packs';
import { Button, Notice, Page, SetPlaceholder, SettingsScreen, StartScreen, SyncNotice, SyncScreen, TrainerLayout, type SyncSetup } from '../screens/trainer';
import { trainerText } from '../text/trainer';
import { startText } from '../text/trainer-start';
import { fakeEventLog, fakeLearner } from '../trainer/fakes';
import type { EventLog, FoldLearner, OpenSet, Prefs, TrainerEvent, TrainerIndex } from '../trainer/types';
import { bindBack, createTrainerNav, type TrainerNav } from './trainer-nav';

/** What the Trainer runs on. `index` is null when the build carries no questions; `pack` reads one group's questions. */
export interface TrainerBackend {
  index: TrainerIndex | null;
  pack: TrainerPackLoader['pack'];
  log: EventLog;
  /** From `openSyncSetup`, whose `log` is then the one above. None in a browser, which has no sync folder. */
  sync?: SyncSetup;
  fold: FoldLearner;
  clock(): number;
}

const NOW_TICK_MS = 60_000;

const randomHex = (bytes: number): string => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

/** Reads the choices and the open sets only, until `foldLearner` (#529) takes its place: every skill counts as new. */
export const foldChoices: FoldLearner = (lines, index) => {
  const state = fakeLearner(index);
  for (const { raw, dev, t } of lines) {
    const event = JSON.parse(raw) as TrainerEvent;
    if (event.type === 'prefs') state.prefs = { programs: event.programs, minutes: event.minutes, stars: event.stars };
    if (event.type === 'set_start') {
      const { set, mode, minutes, program, skills } = event;
      state.openSets.set(dev, { plan: { set, mode, minutes, program, skills }, done: [], lastT: t });
    }
    if (event.type === 'set_end' && state.openSets.get(dev)?.plan.set === event.set) state.openSets.delete(dev);
  }
  return state;
};

let windowLoader: TrainerPackLoader | undefined;
let windowLog: EventLog | undefined;
/**
 * One loader and one log for the window. The log is in memory until the log (#528) and the private store (#537) exist.
 * A fault in the index other than there being none rejects, and the loader reads the file again when asked again.
 */
export async function openBackend(loader: TrainerPackLoader = (windowLoader ??= createTrainerPackLoader())): Promise<TrainerBackend> {
  windowLog ??= fakeEventLog(Date.now, randomHex(8), { name: 'Browser', platform: 'web', app: '0.1.0', tz: Intl.DateTimeFormat().resolvedOptions().timeZone });
  let index: TrainerIndex | null = null;
  try {
    const read = await loader.index();
    if (read.packs.length) index = read;
  } catch (error) {
    // A build without a bank: `missing` in a browser, and `broken` in the desktop host, which answers with a page.
    if (!(error instanceof TrainerPackError && (error.code === 'missing' || error.code === 'broken'))) throw error;
  }
  return { index, pack: loader.pack, log: windowLog, fold: foldChoices, clock: Date.now };
}

/**
 * The Trainer: its history, its learner's state and the screen for the place it is at. `onHome` is given where the
 * exam app surrounds it; the phone app has none, and there it does not take focus as it opens.
 */
export function TrainerHost({ onHome, open = openBackend, nav: given }: { onHome?: () => void; open?: () => Promise<TrainerBackend>; nav?: TrainerNav }) {
  const [nav] = useState(() => given ?? createTrainerNav(onHome));
  const [place, setPlace] = useState(nav.place);
  const [backend, setBackend] = useState<TrainerBackend | 'opening' | 'failed'>('opening');
  const root = useRef<HTMLDivElement>(null);
  const arrived = useRef(!!onHome);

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

  // Each arrival puts focus on the page's heading, also when the page it arrived at has just finished opening.
  useLayoutEffect(() => { if (arrived.current) root.current?.querySelector('h1')?.focus({ preventScroll: true }); }, [place, typeof backend]);

  const message = (words: string, action?: preact.ComponentChildren) => <Page title={trainerText.area} action={action}><p>{words}</p></Page>;
  const at = place === 'set' ? null : place === 'sync' ? 'settings' : place;
  return <TrainerLayout rootRef={root} at={at} onGo={nav.go} onHome={onHome}>
    {backend === 'opening' ? message(trainerText.opening)
      : backend === 'failed' ? message(trainerText.openFailed, <Button variant="primary" onClick={attempt}>{trainerText.tryAgain}</Button>)
      : place === 'start' || place === 'set' ? backend.index ? <Sets key={place} backend={backend} index={backend.index} nav={nav} place={place} /> : message(trainerText.noQuestions)
      : place === 'settings' ? <SettingsScreen log={backend.log} sync={backend.sync ?? null} clock={backend.clock} onSync={() => nav.go('sync')} />
      : place === 'sync' ? <SyncScreen sync={backend.sync ?? null} clock={backend.clock} onBack={nav.back} />
      : <Page key={place} title={trainerText[place]}><p>{trainerText[`${place}Empty`]}</p></Page>}
  </TrainerLayout>;
}

/** Start and the running set, over the learner's state as the log gives it. */
function Sets({ backend, index, nav, place }: { backend: TrainerBackend; index: TrainerIndex; nav: TrainerNav; place: 'start' | 'set' }) {
  const { log, fold, clock } = backend;
  const [version, setVersion] = useState(0);
  const [now, setNow] = useState(clock);
  useEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  useEffect(() => { const tick = setInterval(() => setNow(clock()), NOW_TICK_MS); return () => clearInterval(tick); }, [clock]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);
  const own: OpenSet | undefined = state.openSets.get(log.dev);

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
  /** Writes the start of a quick set, after the end of the one it replaces. The set controller (#530) takes this over. */
  async function start() {
    if (starting.current) return;
    starting.current = true;
    setFailed(null);
    try {
      if (own) await log.append({ type: 'set_end', set: own.plan.set, reason: 'left', ms: 0 });
      await log.append({ type: 'set_start', set: randomHex(16), mode: 'quick', minutes, program: null, skills: [] });
      nav.go('set');
    } catch {
      setFailed('startFailed');
    } finally {
      starting.current = false;
    }
  }

  if (place === 'set' && own) return <SetPlaceholder plan={own.plan} onLeave={() => { nav.back(); }} />;
  return <StartScreen state={state} index={index} device={log.dev} now={now} minutes={minutes}
    notice={failed ? <Notice action={failed === 'startFailed' ? trainerText.tryAgain : undefined} onAction={start}>{startText[failed]}</Notice> : <SyncNotice sync={backend.sync ?? null} clock={clock} onOpen={() => nav.go('sync')} />}
    onMinutes={choose} onStart={() => { void start(); }} onContinue={() => nav.go('set')} onSettings={() => nav.go('settings')} />;
}

/** Draws the Trainer alone, as the phone app does. The result's `back` is what Android's Back calls (#543). */
export function mountTrainer(element: HTMLElement): TrainerNav {
  const nav = createTrainerNav();
  render(<TrainerHost nav={nav} />, element);
  return nav;
}
