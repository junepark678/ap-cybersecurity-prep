import { render } from 'preact';
import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { readDroppedPack } from '../content/dropped-pack';
import { createLicences } from '../content/licences';
import { createTrainerPackLoader, TrainerPackError, type TrainerPackLoader } from '../content/trainer-packs';
import { nativeBridge, type NativeBridge } from '../native';
import type { DeviceHost, PrivateStore } from '../native/types';
import { ADDED_PROGRAM, addedUnasked, arrivedFrom, Button, choiceNote, choiceWords, Choose, createItems, createSheetMemory, currentChoice, emptyWords, FocusScreen, Goals, hasProgress, isEverything, isGoals, isInSet, isNew, isProgress, isSheetPlace, JoinScreen, leaveSheets, LicencesScreen, MOCK_PROGRAMS, nextSet, nextSwitch, NextUpPage, Notice, outlook, PacksScreen, Page, Progress, questionNote, readNote, sectionOf, SetScreen, SettingsScreen, Sheets, StartScreen, startWords, todayWords, SyncNotice, SyncScreen, openSyncSetup, TrainerLayout, usedMocks, useNow, useSetClock, Welcome, wholeList,
  type Asked, type FinishedMocks, type Items, type NextSwitch, type Note, type PackList, type SheetMemory, type SyncSetup } from '../screens/trainer';
import { createSync } from '../sync/engine';
import { createShelf } from '../sync/packs';
import { createReport } from '../sync/report';
import { fill, programNames, trainerText } from '../text/trainer';
import { goalsText } from '../text/trainer-goals';
import { nextText } from '../text/trainer-next';
import { startText } from '../text/trainer-start';
import { openEventLog } from '../trainer/log';
import { foldLearner } from '../trainer/model';
import { createBank, type Bank } from '../trainer/packs';
import { programsWithQuestions } from '../trainer/picker';
import { hasPrefs, latestPrefs, type NewPrefs } from '../trainer/prefs';
import { createNextUp, type NextUp } from '../trainer/next-up';
import type { Resumable, SetController, Step } from '../trainer/set';
import { webPrivateStore } from '../trainer/store-web';
import type { EventLog, FoldLearner, Program, SetPlan, TrainerIndex } from '../trainer/types';
import { appVersion } from './version';
import { mountPhone } from './phone/host';
import { bindPhone } from './trainer-android';
import { bindBack, createTrainerNav, isDestination, type Place, type TrainerNav } from './trainer-nav';

/** What the Trainer runs on. `pack` reads one skill's questions. */
export interface TrainerBackend {
  /** The questions, and the set that runs over them. Both are null when the build carries no questions. */
  index: TrainerIndex | null;
  sets: SetController | null;
  /** One question after another over the same sets, and whether that is how this device asks. None in tests without it. */
  next?: { up: NextUp; device: NextSwitch } | null;
  /** What was chosen here to practise. */
  choice?: Note;
  /** Reads the questions of a skill, the dropped ones among them. */
  pack: TrainerPackLoader['pack'];
  /** The questions as they now are: `index` with the dropped packs of the sync folder. */
  bank?: Bank;
  /** Those packs, for Settings to list. None in a browser. */
  packs?: PackList;
  log: EventLog;
  /** From `openSyncSetup`, whose `log` is then the one above. None in a browser, which has no sync folder. */
  sync?: SyncSetup;
  /** The device the app runs on. None in a browser. */
  device?: DeviceHost;
  fold: FoldLearner;
  /** Set once the line on Start about progress from other devices has had its day: there was progress at launch, some was made here, or the line was closed. */
  arrivalSeen?: boolean;
  clock(): number;
}

const randomHex = (bytes: number): string => [...crypto.getRandomValues(new Uint8Array(bytes))].map(byte => byte.toString(16).padStart(2, '0')).join('');

const timeZone = (): string => Intl.DateTimeFormat().resolvedOptions().timeZone;

/** The questions of this build, or null where it has none: `missing` in a browser, and `broken` in the desktop host, which answers with a page. */
async function readIndex(loader: TrainerPackLoader): Promise<TrainerIndex | null> {
  try {
    const read = await loader.index();
    return read.packs.length ? read : null;
  } catch (error) {
    if (!(error instanceof TrainerPackError && (error.code === 'missing' || error.code === 'broken'))) throw error;
    return null;
  }
}

/**
 * Opens the bank, the log and the set over them. Inside the app the log is in the app's own files and sync runs over
 * it; a browser keeps the log in its storage and has no sync folder. The app never falls back to the browser's storage:
 * a store that does not open rejects, as does a fault in the index other than there being none.
 */
export async function openBackend(loader: TrainerPackLoader, native: NativeBridge | null, storage: Storage): Promise<TrainerBackend> {
  // Read while the log is: neither needs the other to begin.
  const reading = readIndex(loader);
  reading.catch(() => {});
  const clock = Date.now;
  const over = (index: TrainerIndex | null, store: PrivateStore, log: EventLog, bank?: Bank, packsArrive?: () => Promise<boolean>, phone = false): TrainerBackend => {
    const made = index && createNextUp({ log, store, get index() { return bank?.index() ?? index!; }, packsArrive, fold: foldLearner, clock, random: randomHex }, questionNote(storage), readNote(storage));
    const backend: TrainerBackend = {
      index, bank, pack: bank?.pack ?? loader.pack, log, fold: foldLearner, clock, arrivalSeen: hasProgress(log.lines()),
      sets: made && made.engine, next: made && { up: made.nextUp, device: nextSwitch(storage, phone) }, choice: choiceNote(() => storage),
    };
    // Kept from the first answer here on: a copied installation is given a new id, under which that answer is another device's.
    log.subscribe(() => { backend.arrivalSeen ||= hasProgress(log.lines(), log.dev); });
    return backend;
  };
  if (!native) {
    const store = webPrivateStore(storage);
    const log = await openEventLog(store, clock, randomHex, async () => ({ name: 'Browser', platform: 'web', app: appVersion, tz: timeZone() }));
    return over(await reading, store, log);
  }
  const { store, folder, device } = native;
  const { name, platform } = await device.info();
  const log = await openEventLog(store, clock, randomHex, async () => ({ name, platform, app: appVersion, tz: timeZone() }));
  const index = await reading;
  // Without questions of its own the app takes no packs: there is no skill they could belong to.
  const bank = index ? createBank(index, loader.pack) : undefined;
  const skills = new Set(index?.skills.map(skill => skill.id));
  const packs = bank && createShelf({ check: (file, text) => readDroppedPack(file, text, skills), clock });
  packs?.subscribe(() => bank!.drop(packs.list.flatMap(found => found.pack ?? [])));
  const report = bank && createReport({ log, index: bank.index, pack: bank.pack });
  const sync = openSyncSetup({ log, store, folder, platform, clock, createSync: options => createSync({ ...options, packs, report }) });
  const packsArrive = packs && (() => packsArrival(packs.looked, sync));
  // No copy: `over` goes on writing to the object it made.
  return Object.assign(over(index, store, sync.log, bank, packsArrive, platform === 'android'), { packs, sync, device });
}

/** The longest that Continue waits for the pack of the question it is to put back. */
const PACK_WAIT_MS = 5000;

/**
 * True once `looked` resolves. False, without waiting further, when a pass has ended without it or the folder waits to
 * be agreed to, neither of which brings a pack; and for a folder that does not answer, after a while.
 */
export function packsArrival(looked: Promise<true>, sync: Pick<SyncSetup, 'view' | 'subscribe'>): Promise<boolean> {
  // `looked` goes first: it wins when both are already so.
  return Promise.race([looked, new Promise<false>(done => {
    let stop: (() => void) | undefined;
    const finish = () => { clearTimeout(limit); stop?.(); done(false); };
    const limit = setTimeout(finish, PACK_WAIT_MS);
    const read = () => { const { pass, review } = sync.view(); if (pass || review) finish(); };
    stop = sync.subscribe(read);
    read();
  })]);
}

/** Runs `work`, and says whether the learner stayed on the page they were on while it ran. */
async function staying(nav: TrainerNav, work: () => Promise<boolean>): Promise<{ done: boolean; here: boolean }> {
  let here = true;
  const stop = nav.subscribe(() => { here = false; });
  try {
    const done = await work();
    return { done, here };
  } finally {
    stop();
  }
}

let opened: Promise<TrainerBackend> | undefined;
/**
 * One log, one sync and one running set for the window, however often the Trainer is opened: an answer that could not be
 * saved yet outlives a visit to Home, and sync goes on there. What failed to open is opened anew when asked again.
 */
function openForWindow(): Promise<TrainerBackend> {
  opened ??= openBackend(createTrainerPackLoader(), nativeBridge(), localStorage);
  opened.catch(() => { opened = undefined; });
  return opened;
}

/**
 * The Trainer: its history, its learner's state and the screen for the place it is at. `onHome` is given where the
 * exam app surrounds it; the phone app has none, and there it does not take focus as it opens. `saveFile` saves a text
 * as a file: the exam app's way to do so, which the Trainer alone does not have. `mocks` reads its finished attempts.
 * `byItself`: the exam app opened with the Trainer on screen, and nobody pressed a button to come here.
 */
export function TrainerHost({ onHome, byItself = false, saveFile, mocks, open = openForWindow, nav: given }: {
  onHome?: () => void; byItself?: boolean; saveFile?: (text: string, name: string) => void; mocks?: FinishedMocks; open?: () => Promise<TrainerBackend>; nav?: TrainerNav;
}) {
  const [nav] = useState(() => given ?? createTrainerNav(onHome));
  const [place, setPlace] = useState(nav.place);
  const [backend, setBackend] = useState<TrainerBackend | 'opening' | 'failed'>('opening');
  const root = useRef<HTMLDivElement>(null);
  const arrived = useRef(!!onHome && !byItself);
  const list = useRef(wholeList());
  const asked = useRef<Asked>({ prefs: null, tried: null, held: false });
  const [memory] = useState(createSheetMemory);
  const [licences] = useState(() => createLicences());

  // Before the first paint: a Back or an Escape that follows at once must find the Trainer listening.
  useLayoutEffect(() => bindBack(nav), [nav]);
  useLayoutEffect(() => nav.subscribe(() => {
    arrived.current = true;
    const at = nav.place();
    // The lists of skills and of sheets are as they were left for whoever comes back to them, also after a set. Another destination ends that.
    if (isDestination(at) && at !== 'skills') list.current.left = wholeList().left;
    if (isDestination(at) && at !== 'progress') list.current.numbers = wholeList().numbers;
    if (isDestination(at) && at !== 'sheets') leaveSheets(memory);
    setPlace(at);
  }), [nav]);
  useEffect(() => {
    const title = document.title;
    document.title = trainerText.area;
    return () => { document.title = title; };
  }, []);

  const attempt = () => { setBackend('opening'); open().then(setBackend, () => setBackend('failed')); };
  useEffect(attempt, []);
  const index = useBank(typeof backend === 'object' ? backend : null);
  // One for every page, so that what Start loads is there at the tap. A new index means new or changed packs, so what was loaded before them is not asked again.
  const items = useMemo(() => index && typeof backend === 'object' ? createItems(index, backend.pack) : null, [index, backend]);

  // Each arrival puts focus on the page's heading, or on the control the page names for a return to it, also when the page it arrived at has just finished opening.
  useLayoutEffect(() => {
    if (arrived.current) (root.current?.querySelector<HTMLElement>('[data-arrive]') ?? root.current?.querySelector('h1'))?.focus({ preventScroll: true });
  }, [place, typeof backend]);

  const nextOn = typeof backend === 'object' && !!backend.next?.device.on();
  /** What follows a set, or what Start offers. */
  const following = (after?: SetPlan) => {
    const { log, fold, choice } = backend as TrainerBackend, lines = log.lines();
    return nextSet(fold(lines, index!), index!, lines, choice ?? OWN_NOTE, { after });
  };
  const message = (words: string, action?: preact.ComponentChildren) => <Page title={trainerText.area} action={action}><p>{words}</p></Page>;
  const at = place === 'set' || isInSet(place) ? null : place === 'join' || place === 'placement' ? 'start' : place === 'sync' || place === 'packs' || place === 'licences' || isGoals(place) ? 'settings' : place === 'choose' ? 'skills' : isSheetPlace(place) ? 'sheets' : isProgress(place) ? sectionOf(place) : place;
  return <TrainerLayout rootRef={root} at={at} onGo={nav.go} onHome={onHome}>
    {backend === 'opening' ? message(trainerText.opening)
      : backend === 'failed' ? message(trainerText.openFailed, <Button variant="primary" onClick={attempt}>{trainerText.tryAgain}</Button>)
      : place === 'start' || place === 'set' || isSheetPlace(place) ? !index || !backend.sets ? message(trainerText.noQuestions)
        : place === 'start' ? <>
          <Start key={place} backend={backend} index={index} items={items!} sets={backend.sets} nav={nav} mocks={mocks} asked={asked.current} quiet={!arrived.current} />
        </>
        : <>
          {backend.device && staysOn(place) ? <Awake device={backend.device} /> : null}
          {place === 'set' ? <Running key={place} backend={backend} index={index} items={items!} sets={backend.sets} nav={nav} memory={memory} /> : <>
            {isInSet(place) ? <SetClock sets={backend.sets} /> : null}
            <Sheets index={index} log={backend.log} sets={backend.sets} fold={backend.fold} clock={backend.clock} pack={backend.pack} memory={memory} place={place} go={nav.go} back={nav.back}
              startSet={(choice, steps) => startSet(backend.sets!, nav, choice, steps)} />
          </>}
        </>
      : place === 'settings' ? <SettingsScreen programs={index ? programsWithQuestions(index) : []} log={backend.log} sync={backend.sync ?? null} packs={backend.packs ?? null} clock={backend.clock} mocks={!!mocks && !!index && programsWithQuestions(index).some(program => MOCK_PROGRAMS.includes(program))} version={appVersion} onOpen={nav.go} />
      : place === 'licences' ? <LicencesScreen licences={licences} appImage={backend.sync?.platform === 'linux'} onBack={nav.back} />
      : place === 'packs' ? <PacksScreen packs={backend.packs ?? null} sync={backend.sync ?? null} clock={backend.clock} onBack={nav.back} onSync={() => nav.go('sync')} />
      : place === 'sync' ? <SyncScreen sync={backend.sync ?? null} clock={backend.clock} onBack={nav.back} />
      : place === 'join' ? <JoinScreen sync={backend.sync ?? null} clock={backend.clock} onBack={nav.back} />
      : isGoals(place) ? !index || !backend.sets ? message(trainerText.noQuestions)
        : <Goals key={place} place={place} index={index} log={backend.log} clock={backend.clock} mocks={mocks} go={nav.go} back={nav.back} resumable={backend.sets.resumable}
          startPlacement={async program => {
            const { done, here } = await staying(nav, () => openPlacement(backend, program));
            if (done && here) nav.go('set');
            else if (done) void backend.sets!.setHidden(true);
            else if (!backend.sets!.lacksPack()) throw new Error('no set was started');
            // Start says why the open placement was not gone on with.
            else if (here) nav.go('start');
          }} />
      : place === 'choose' ? !index || !backend.sets ? message(trainerText.noQuestions)
        : <Choose index={index} log={backend.log} fold={backend.fold} clock={backend.clock} note={backend.choice ?? OWN_NOTE} program={list.current.program} onBack={nav.back} onSettings={() => nav.go('settings')}
          onPractise={async plan => { if (nextOn) nav.go('start'); else await startSet(backend.sets!, nav, plan); }} />
      : isProgress(place) ? !index || !backend.sets ? message(trainerText.noQuestions)
        : <Progress place={place} index={index} log={backend.log} sets={backend.sets} list={list.current} clock={backend.clock} go={nav.go} back={nav.back}
          pack={backend.pack} startSet={choice => startSet(backend.sets!, nav, choice)} next={following} onNextUp={nextOn ? () => nav.go('start') : undefined} saveFile={saveFile} openSheet={skill => nav.go(`sheet/${skill}`)} />
      : null}
  </TrainerLayout>;
}

/** The questions as they now are, drawn again when a dropped pack comes or goes. */
function useBank(backend: TrainerBackend | null): TrainerIndex | null {
  const [, redraw] = useState(0);
  useLayoutEffect(() => backend?.bank?.subscribe(() => redraw(value => value + 1)), [backend]);
  return backend?.bank?.index() ?? backend?.index ?? null;
}

/** Where the learner reads or thinks for longer than a screen waits: a question, a focus session and a sheet. */
const staysOn = (place: Place): boolean => place === 'set' || isInSet(place) || place.startsWith('sheet/');

/** A device put down on a question does not stay lit for good: after this long without a touch or a key, the screen may go off. */
export const IDLE_MS = 10 * 60_000;

/**
 * Holds the screen on while the page is in view and somebody uses it, and says so only when that changes. The returned
 * function lets the screen go.
 */
export function holdScreen(keep: (on: boolean) => void, page: Document): () => void {
  let held = false;
  let idle: ReturnType<typeof setTimeout> | undefined;
  const hold = (on: boolean) => { if (on !== held) keep(held = on); };
  const read = () => {
    clearTimeout(idle);
    hold(!page.hidden);
    if (held) idle = setTimeout(hold, IDLE_MS, false);
  };
  const signs = ['visibilitychange', 'pointerdown', 'keydown', 'wheel', 'scroll'];
  for (const sign of signs) page.addEventListener(sign, read, { capture: true, passive: true });
  read();
  return () => {
    clearTimeout(idle);
    for (const sign of signs) page.removeEventListener(sign, read, { capture: true });
    hold(false);
  };
}

/** Keeps the screen on while such a page is open and in use. Where that cannot be had, the screen goes off as it always does. */
function Awake({ device }: { device: DeviceHost }) {
  useEffect(() => holdScreen(on => { void device.keepAwake(on).catch(() => {}); }, document), [device]);
  return null;
}

/** Reading about the trap of a question is time at its set. */
function SetClock({ sets }: { sets: SetController }) {
  useSetClock(sets);
  return null;
}

/** The set on screen: a focus session, or any other. */
function Running({ backend, index, items, sets, nav, memory }: { backend: TrainerBackend; index: TrainerIndex; items: Items; sets: SetController; nav: TrainerNav; memory: SheetMemory }) {
  const { log, pack, clock } = backend;
  const view = sets.view();
  const props = {
    sets, index, pack, items, onFlag: log.append.bind(log), onEnd: (set: string) => nav.go(`summary/${set}`), onLeave: () => { nav.back(); }, intercept: nav.intercept,
    onTrap: (skill: string, trap: string) => nav.go(`trap/${skill}/${trap}`),
  };
  return view.phase !== 'idle' && view.plan.mode === 'focus'
    ? <FocusScreen {...props} memory={memory} clock={clock} onRead={({ skill, rev }, ms) => log.append({ type: 'sheet', skill, rev, ms })} />
    : <SetScreen {...props} />;
}

/** Begins a set in place of any open one, from a skill, a sheet or the end of another set. */
async function startSet(sets: SetController, nav: TrainerNav, choice: Omit<SetPlan, 'set'>, steps?: readonly Step[]): Promise<void> {
  await sets.retry();
  if (!await sets.start(choice, steps)) throw new Error('no set was started');
  nav.go('set');
}

/** Goes on with the open placement of that program, or begins one. A set with nothing left to ask ends as it is continued. */
export async function openPlacement({ sets, log }: TrainerBackend, program: Program): Promise<boolean> {
  if (!sets) return false;
  await sets.retry();
  const plan = (await sets.resumable())?.plan;
  if (plan?.mode === 'placement' && plan.program === program) return await sets.resume() || sets.view().phase === 'ended';
  return sets.start({ mode: 'placement', minutes: latestPrefs(log.lines()).minutes, program, skills: [] });
}

/** Where the backend was given none. */
const OWN_NOTE = choiceNote();

/** One object, so that trying again writes it once. */
const ADDED_OFF: NewPrefs = { type: 'prefs', programs: { [ADDED_PROGRAM]: { on: false } } };

/** "A, B and C". */
const inWords = (names: readonly string[]): string =>
  names.length > 1 ? fill(goalsText.and, { one: names.slice(0, -1).join(', '), other: names[names.length - 1] }) : names[0];

/** Start, over the learner's state as the log gives it. For one who has not begun it is the first run. */
function Start({ backend, index, items, sets, nav, mocks, asked, quiet }: {
  backend: TrainerBackend; index: TrainerIndex; items: Items; sets: SetController; nav: TrainerNav; mocks?: FinishedMocks; asked: Asked; quiet: boolean;
}) {
  const { log, fold, clock } = backend;
  const [version, setVersion] = useState(0);
  const now = useNow(clock);
  // Before the first paint: a change just after it must not be missed.
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);

  const { next } = backend, choices = backend.choice ?? OWN_NOTE;
  const choice = currentChoice(log.lines(), choices, state, index);
  const [on, setOn] = useState(() => !!next?.device.on());
  const [news, setNews] = useState(() => on && hasProgress(log.lines()) && next!.device.news());
  const [stays, setStays] = useState(false);
  /** Moved just now: the switch comes up again on the other page, and keeps the focus. */
  const switched = useRef(false);
  useEffect(() => { switched.current = false; });
  /** The learner pressed Start on the first page, so the question that comes takes the focus as after any other press. */
  const began = useRef(false);

  // The controller also counts the draft's time, which the log does not hold.
  const [open, setOpen] = useState<Resumable | null | undefined>(undefined);
  useLayoutEffect(() => {
    // Next up looks for it itself.
    if (on) return undefined;
    let here = true;
    void sets.resumable().catch(() => null).then(found => { if (here) setOpen(found); });
    return () => { here = false; };
  }, [sets, version, now, on]);

  // The choice holds for this visit even if it could not be saved.
  const [chosen, setChosen] = useState<number | null>(null);
  const minutes = chosen ?? state.prefs.minutes;
  const [failed, setFailed] = useState<'startFailed' | 'lengthFailed' | 'changeFailed' | null>(null);
  const starting = useRef(false);

  function choose(value: number) {
    setChosen(value);
    setFailed(null);
    log.append({ type: 'prefs', minutes: value }).catch(() => setFailed('lengthFailed'));
  }
  /** Opens the set that `opening` puts on screen. One at a time, so a second tap opens nothing twice. */
  async function begin(opening: () => Promise<boolean>, place: 'set' | 'placement' = 'set') {
    if (starting.current) return;
    starting.current = true;
    setFailed(null);
    const { done: begun, here } = await staying(nav, () => opening().catch(() => false));
    starting.current = false;
    // Who has gone elsewhere while a pack was waited for is not pulled into the set. Its clock stands until they are.
    if (begun && here) nav.go(place);
    else if (begun) void sets.setHidden(true);
    // The set was left for want of its pack, which the line below says. Nothing else changed, so draw it again.
    else if (sets.lacksPack()) setVersion(value => value + 1);
    else setFailed('startFailed');
  }
  // The button goes with its line, so focus moves to the heading.
  const toTitle = () => document.querySelector<HTMLElement>('.TrainerPage__title')?.focus({ preventScroll: true });
  function turnOffAdded() {
    setFailed(null);
    log.append(ADDED_OFF).then(async () => {
      // The question on screen may be of that program.
      if (on) await next!.up.open(nextSet(fold(log.lines(), index), index, log.lines(), choices));
      toTitle();
    }, () => setFailed('changeFailed'));
  }
  // An answer that could not be saved is tried once more first: no set starts over it.
  const quick = nextSet(state, index, log.lines(), choices, { minutes });
  const start = () => begin(async () => { await sets.retry(); return sets.start(quick); });
  // A set with nothing left to ask ends as it is continued, and the set screen leads to its end.
  const [resuming, setResuming] = useState(false);
  const resume = () => begin(async () => {
    setResuming(true);
    try { return await sets.resume() || sets.view().phase === 'ended'; } finally { setResuming(false); }
  });

  /** The switch: what is on screen goes on in the other way. */
  async function turn(to: boolean) {
    setStays(false);
    const left = to ? 'start' : await next!.up.close();
    if (left === 'failed') return setStays(true);
    next!.device.set(to);
    if (left === 'set') return nav.go('set');
    switched.current = true;
    setNews(false);
    setFailed(null);
    if (!to) setOpen(undefined);
    setOn(to);
  }

  const fresh = isNew(log.lines(), state) && !(on && next!.up.waiting()) && startWords(outlook(state, index, now), minutes) !== null;
  // The questions behind the button, while the learner looks at the page. Decided anew with each tick, so that it does not
  // stay with what was due yesterday. Next up loads its own.
  const ahead = JSON.stringify(quick);
  useEffect(() => { if (on ? fresh : open !== undefined) items.ahead(open ? open.coming : sets.ahead(quick)); }, [items, open, on, fresh, ahead, state, now]);
  const programs = programsWithQuestions(index);
  const finished = useMemo(() => fresh && mocks ? mocks.finished(programs) : [], [fresh, mocks]);
  /** What the notice tries again: the way that was last taken. */
  const again = useRef<() => unknown>(start);
  const go = (way: () => unknown) => { again.current = way; void way(); };
  // Whose progress came to a device that had none. The first set here ends it, as the button does.
  const arrived = useMemo(() => backend.arrivalSeen ? [] : arrivedFrom(log.lines(), log.dev), [backend, log, version]);
  const arrival = arrived.length ? <Notice icon="check" action={startText.arrivedSeen} onAction={() => {
    backend.arrivalSeen = true;
    setVersion(value => value + 1);
    toTitle();
  }}>{fill(startText.arrived, { names: inWords(arrived) })}</Notice> : null;
  // Beside whatever else is said: the next set already draws on the added program. The first page asks about it itself, and
  // nothing was added for who has just come from there to a first question.
  const added = !isNew(log.lines(), state) && isEverything(choice) && addedUnasked(state, index, log.lines())
    ? <Notice icon="check" action={startText.addedOff} onAction={() => go(turnOffAdded)}>{fill(startText.added, { program: programNames[ADDED_PROGRAM] })}</Notice> : null;
  const notice = failed ? <Notice action={failed === 'lengthFailed' ? undefined : trainerText.tryAgain} onAction={() => again.current()}>{startText[failed]}</Notice>
    : <>
      <SyncNotice sync={backend.sync ?? null} clock={clock} line={sets.lacksPack() ? on ? nextText.packMissing : startText.packMissing : null} news={arrival}
        onOpen={() => fresh && (backend.sync?.view().pass?.folder ?? 'off') === 'off' ? join() : nav.go('sync')} />
      {on ? null : added}
    </>;
  const join = () => { asked.held = true; nav.go('join'); };
  if (fresh) {
    const used = usedMocks(log.lines());
    return <Welcome state={state} index={index} lines={log.lines()} choice={then => currentChoice(log.lines(), choices, then, index)} now={now} programs={programs} asked={asked} sync={backend.sync ?? null}
      mocks={finished.filter(attempt => !used.has(attempt)).length} notice={notice}
      // What the page asks about has its answer once goals have arrived, also when it is their arrival that closes the page.
      onSave={async change => { if (!hasPrefs(log.lines())) await log.append(change); }}
      nextUp={on} onSwitch={next ? to => { void turn(to); } : undefined}
      onStart={save => go(on ? async () => {
        try {
          await save();
          await next!.up.open(nextSet(fold(log.lines(), index), index, log.lines(), choices));
          // Who begins with it need not be told later that it is on.
          next!.device.news();
          began.current = true;
          setVersion(value => value + 1);
        } catch { setFailed('changeFailed'); }
      } : () => begin(async () => { await save(); await sets.retry(); return sets.start(nextSet(fold(log.lines(), index), index, log.lines(), choices, chosen === null ? {} : { minutes: chosen })); }))}
      onPlacement={(program, save) => go(() => begin(async () => { await save(); return program ? openPlacement(backend, program) : true; }, program ? 'set' : 'placement'))}
      onOpen={place => place === 'join' ? join() : nav.go(place)} />;
  }
  if (on) return <>{backend.device ? <Awake device={backend.device} /> : null}<NextUpPage nextUp={next!.up} index={index} pack={backend.pack} items={items} choice={nextSet(state, index, log.lines(), choices)} words={choiceWords(choice, index)}
    notice={<>{stays ? <Notice>{nextText.unsavedSwitch}</Notice> : null}{notice}</>}
    news={news ? <Notice icon="check" action={nextText.newsOff} onAction={() => { void turn(false); }}>{nextText.news}</Notice> : added} today={() => todayWords(log.lines(), clock())} empty={emptyWords(state, index)} switched={switched.current} quiet={quiet && !began.current} onChoose={() => nav.go('choose')} onFlag={log.append.bind(log)} onTrap={(skill, trap) => nav.go(`trap/${skill}/${trap}`)}
    onSwitchOff={() => { void turn(false); }} onOther={() => go(resume)} onSettings={() => nav.go('settings')} /></>;
  return <StartScreen state={state} index={index} open={open} now={now} minutes={minutes} notice={notice} resuming={resuming}
    choice={choice} choiceWords={choiceWords(choice, index)} onChoose={() => nav.go('choose')} switched={switched.current} onSwitch={next ? () => { void turn(true); } : undefined}
    onMinutes={choose} onStart={() => go(start)} onContinue={() => go(resume)} onSettings={() => nav.go('settings')} />;
}

/** Draws the Trainer alone, as the phone app does (#543). */
export function mountTrainer(element: HTMLElement): void {
  // Before anything is drawn: the effect that asks for it runs only after the first paint.
  void openForWindow();
  // The phone app has native screens (#706): the page then only keeps the Trainer running and shows a document.
  if (window.PhoneShell) return mountPhone(element, window.PhoneShell, openForWindow);
  const nav = createTrainerNav();
  const phone = bindPhone(nav);
  let again = !!phone?.inSet();
  async function open(): Promise<TrainerBackend> {
    const backend = await openForWindow();
    // The system closed the app during a set, which the learner never left. It is on screen again, question and entry,
    // unless they have gone to another page while it was waited for. One with nothing left to ask has ended with that,
    // and the set screen leads to its end, as from Continue.
    const { sets } = backend;
    if (again && sets) {
      const { done, here } = await staying(nav, async () => await sets.resume() || sets.view().phase === 'ended');
      if (done && here) nav.go('set');
      else if (done) void sets.setHidden(true);
    }
    again = false;
    // Start asks for the set to continue, too, and is drawn after that. So does Next up for its question, which may have
    // to wait for a pack that comes with the first look into the sync folder: the page then says so.
    const { next, index, log, choice } = backend, lines = log.lines(), state = index && backend.fold(lines, index);
    const asks = !next?.device.on() || !state ? backend.sets?.resumable() : isNew(lines, state) && !next.up.waiting() ? null
      : Promise.race([next.up.open(nextSet(state, index!, lines, choice ?? OWN_NOTE)), new Promise(done => { setTimeout(done, 1000); })]);
    if (phone) void Promise.resolve(asks).then(() => requestAnimationFrame(() => requestAnimationFrame(() => phone.ready())));
    return backend;
  }
  render(<TrainerHost nav={nav} open={open} />, element);
  // The fonts of the questions, once the first page is drawn, which they would hold up, and before a question is opened.
  // Fetched with a question, they come a moment after it and move it.
  requestAnimationFrame(() => setTimeout(() => {
    for (const family of ['Noto Serif', 'Noto Sans Math', 'Roboto Mono']) document.fonts.load(`16px "${family}"`).catch(() => {});
  }));
}
