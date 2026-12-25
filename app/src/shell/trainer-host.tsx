import { render } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { createTrainerPackLoader, TrainerPackError } from '../content/trainer-packs';
import { Button, Notice, Page, SetScreen, StartScreen, TrainerLayout } from '../screens/trainer';
import { trainerText } from '../text/trainer';
import { startText } from '../text/trainer-start';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import { createSetController, type SetController } from '../trainer/set';
import { webPrivateStore } from '../trainer/store-web';
import type { EventLog, FoldLearner, Prefs, TrainerIndex, TrainerPack } from '../trainer/types';
import { bindBack, createTrainerNav, type TrainerNav } from './trainer-nav';

/** The questions, and the set that runs over them. */
export interface TrainerBank { index: TrainerIndex; pack: (group: string) => Promise<TrainerPack>; sets: SetController }
/** What the Trainer runs on. `bank` is null when the build carries no questions. */
export interface TrainerBackend { bank: TrainerBank | null; log: EventLog; fold: FoldLearner; clock(): number }

const NOW_TICK_MS = 60_000;

const randomHex = (bytes: number): string => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

let opened: Promise<TrainerBackend> | undefined;
/**
 * One log and one running set for the window, however often the Trainer is opened, so that an answer that could not be
 * saved yet outlives a visit to Home. The browser keeps the log in its own storage; the app's store comes with #537.
 */
function openBackend(): Promise<TrainerBackend> {
  opened ??= (async () => {
    const store = webPrivateStore(localStorage);
    const log = await openEventLog(store, Date.now, randomHex, async () =>
      ({ name: 'Browser', platform: 'web', app: '0.1.0', tz: Intl.DateTimeFormat().resolvedOptions().timeZone }));
    const loader = createTrainerPackLoader();
    const index = await loader.index().catch((error: unknown) => {
      if (error instanceof TrainerPackError && (error.code === 'missing' || error.code === 'broken')) return null;
      throw error;
    });
    const sets = index && createSetController({ log, store, index, fold: foldLearner, clock: Date.now, random: randomHex });
    return { bank: index && sets && { index, pack: loader.pack, sets }, log, fold: foldLearner, clock: Date.now };
  })();
  opened.catch(() => { opened = undefined; });
  return opened;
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
  return <TrainerLayout rootRef={root} at={place === 'set' ? null : place} onGo={nav.go} onHome={onHome}>
    {backend === 'opening' ? message(trainerText.opening)
      : backend === 'failed' ? message(trainerText.openFailed, <Button variant="primary" onClick={attempt}>{trainerText.tryAgain}</Button>)
      : (place === 'start' || place === 'set') && !backend.bank ? message(trainerText.noQuestions)
      : place === 'start' ? <Start key={place} backend={backend} bank={backend.bank!} nav={nav} />
      : place === 'set' ? <SetScreen key={place} {...backend.bank!} onFlag={record => backend.log.append(record)} onLeave={() => { nav.back(); }} intercept={nav.intercept} />
      : <Page key={place} title={trainerText[place]}><p>{trainerText[`${place}Empty`]}</p></Page>}
  </TrainerLayout>;
}

/** Start, over the learner's state as the log gives it. */
function Start({ backend, bank: { index, sets }, nav }: { backend: TrainerBackend; bank: TrainerBank; nav: TrainerNav }) {
  const { log, fold, clock } = backend;
  const [version, setVersion] = useState(0);
  const [now, setNow] = useState(clock);
  useEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  useEffect(() => { const tick = setInterval(() => setNow(clock()), NOW_TICK_MS); return () => clearInterval(tick); }, [clock]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);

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
  /** Opens the set that `begin` puts on screen. One at a time, so a second tap opens nothing twice. */
  async function open(begin: () => Promise<boolean>) {
    if (starting.current) return;
    starting.current = true;
    setFailed(null);
    const begun = await begin().catch(() => false);
    starting.current = false;
    if (begun) nav.go('set'); else setFailed('startFailed');
  }
  // An answer that could not be saved is tried once more first: no set starts over it.
  const start = () => open(async () => { await sets.retry(); return sets.start({ mode: 'quick', minutes, program: null, skills: [] }); });
  // A set with nothing left to ask ends as it is continued, and the set screen says so.
  const resume = () => open(async () => await sets.resume() || sets.view().phase === 'ended');

  return <StartScreen state={state} index={index} device={log.dev} now={now} minutes={minutes}
    notice={failed ? <Notice action={failed === 'startFailed' ? trainerText.tryAgain : undefined} onAction={start}>{startText[failed]}</Notice> : null}
    onMinutes={choose} onStart={() => { void start(); }} onContinue={() => { void resume(); }} onSettings={() => nav.go('settings')} />;
}

/** Draws the Trainer alone, as the phone app does. The result's `back` is what Android's Back calls (#543). */
export function mountTrainer(element: HTMLElement): TrainerNav {
  const nav = createTrainerNav();
  render(<TrainerHost nav={nav} />, element);
  return nav;
}
