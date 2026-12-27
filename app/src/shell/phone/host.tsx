// The engine's side of the phone app (#706). The native screens own what is seen and where the learner is; this file
// keeps the Trainer running under them, tells them what to show (`contract.ts`), does what they ask, and draws the one
// thing the web view still shows: the document of a question or a sheet. docs/android-ui.md says how a page uses it.
import { render } from 'preact';
import { choiceNote, createItems, emptyWords, keepChoice, nextSet, type Items } from '../../screens/trainer';
import { hasPrefs, prefsChange } from '../../trainer/prefs';
import type { Resumable, SetController } from '../../trainer/set';
import type { LearnerState, NewEvent, Program, TrainerIndex } from '../../trainer/types';
import { openPlacement } from '../placement';
import type { TrainerBackend } from '../trainer-host';
import { appVersion } from '../version';
import {
  CONTRACT_VERSION, LENGTHS, PARTS, readIntent,
  type Intent, type Length, type Look, type Parts, type PhonePage, type PhoneShell, type QuestionPart, type Signal, type Snapshot, type SummaryPart,
} from './contract';
import { isFresh, levelPart, onboardingPart, placementOf } from './first-run';
import { practicePart, questionPart, skillPart, skillRef, skillsPart, type Learner } from './parts';
import { createProgress } from './progress';
import { QuestionDocument, type Shown } from './Question';
import { createSettings, SETTINGS_PAGES, type Settings } from './settings';
import { summaryPart } from './summary';
import './phone.css';

/** Where the backend was given no note of its own. */
const OWN_NOTE = choiceNote();
/** How long Practice waits for the question of Next up before it is shown without. */
const OPEN_MS = 1000;
/** The length that stands where the goals hold one the phone does not offer. */
const USUAL_MINUTES = 5;

interface At { page: PhonePage; skill: string | null; serial: number }
type Sent = { [Name in keyof Parts]?: Parts[Name] | null };

/** Whether the question on screen has its answer, and the answer is kept: Start then goes on to the one after it. */
function answered(sets: SetController): boolean {
  const view = sets.view();
  return view.phase === 'checked' && view.saved === 'saved';
}

/** Whether the question on screen holds something that is not kept yet: what was entered, or an answer that was not saved. */
function entered(sets: SetController): boolean {
  const view = sets.view();
  return view.phase === 'question' ? view.text !== '' : view.phase === 'checked' && view.saved !== 'saved';
}

/** The minutes of a set, as one of the lengths on Practice. */
export const minutesOf = ({ prefs }: LearnerState): Exclude<Length, 0> =>
  prefs.minutes !== 0 && (LENGTHS as readonly number[]).includes(prefs.minutes) ? prefs.minutes as Exclude<Length, 0> : USUAL_MINUTES;

/**
 * Runs the Trainer for the native screens of `shell`, and draws the document into `element`. `open` gives the backend,
 * as it does for the desktop. Nothing here is asked twice: what the phone says before the backend is open waits for it.
 */
export function mountPhone(element: HTMLElement, shell: PhoneShell, open: () => Promise<TrainerBackend>): void {
  const root = document.documentElement;
  root.classList.add('Phone');

  let at: At = { page: 'practice', skill: null, serial: 0 };
  let backend: TrainerBackend | null = null;
  let items: { of: TrainerIndex; items: Items } | null = null;
  /** Counts what the parts are made from: the log and the questions. */
  let version = 0;
  let folded: { version: number; index: TrainerIndex; state: LearnerState } | null = null;
  /** What Start begins with is known: the question of Next up is on the page, or the open set was looked for. */
  let ready = false;
  let resumable: Resumable | null = null;
  /** What the document says of itself. */
  let shown: Shown | null = null;
  /** The `serial` whose document has been drawn. */
  let drawnFor = -1;
  /** "Try again" does this. */
  let again: (() => void) | null = null;
  let starting = false;
  /**
   * The question page shows the set that finds the level, whatever the length on Practice. It ends by its questions, and
   * its last one stays there until the learner has gone on from the page of what was found.
   */
  let placing = false;
  /** The first run is being ended: its page stays until the question is there. */
  let beginning = false;
  /** Something else was chosen to practise: Start begins with it, and does not go on with the set left open. */
  let anew = false;
  let toldDrawn = false;
  let queued = false;
  /** Where the question stood when a sheet took its place. */
  let scrolled: { key: string; top: number } | null = null;
  const sent = new Map<string, string>();
  /** What the set that has just ended came to, found once for it. */
  let summed: { set: string; part: SummaryPart } | null = null;
  const progress = createProgress(skill => backend!.pack(skill), publish);
  /** What the document does for the menu of its page. */
  const actions: { pass: (() => void) | null } = { pass: null };
  /** Settings and the pages under it (#710), once the backend is open. */
  let settings: Settings | null = null;

  const signal = (what: Signal) => shell.signal(JSON.stringify(what));
  function fail(kind: Extract<Signal, { type: 'fault' }>['kind'], retry: () => void) {
    again = retry;
    signal({ type: 'fault', kind });
  }

  // ---- The learner ---------------------------------------------------------------------------------------------------

  const indexNow = (): TrainerIndex | null => backend && (backend.bank?.index() ?? backend.index);
  function learner(): Learner | null {
    const index = indexNow();
    if (!backend || !index) return null;
    if (folded?.version !== version || folded.index !== index) folded = { version, index, state: backend.fold(backend.log.lines(), index) };
    return { index, state: folded.state, lines: backend.log.lines(), now: backend.clock() };
  }
  const nextOn = (): boolean => !!backend?.next?.device.on();
  /** The question page asks one question after another, with no set to see. */
  const asksNext = (): boolean => nextOn() && !placing;
  /** The set that the question page drives: Next up's, or a set of so many minutes or questions. */
  const running = (): SetController | null => backend && (asksNext() ? backend.next!.up.sets : backend.sets);
  /** The question of that set, while it goes on. */
  function levelNow() {
    const view = placing ? backend!.sets!.view() : null;
    return view?.phase === 'question' || view?.phase === 'checked' ? view : null;
  }
  /** The learner has not begun: nothing was answered, and no question waits that was only looked at. */
  const isNewcomer = (known: Learner): boolean => isFresh(known, backend!.log.dev) && !(nextOn() && backend!.next!.up.waiting());
  const choiceOf = ({ state, index, lines }: Learner) => nextSet(state, index, lines, backend!.choice ?? OWN_NOTE, { minutes: minutesOf(state) });
  /** The set left open that Start goes on with. A focus session has no page here: a new set takes its place. */
  const openSet = (): Resumable | null => !nextOn() && !anew && resumable && resumable.plan.mode !== 'focus' ? resumable : null;

  /** The skill that Start begins with. */
  function nextSkill(known: Learner): string | null {
    const { sets, next } = backend!;
    if (!sets) return null;
    const view = running()!.view();
    // An answered question is done with: Start goes on to the one after it.
    if (view.phase === 'checked') return (running()!.ahead() ?? (nextOn() ? null : sets.ahead(choiceOf(known))))?.skill ?? view.pick.skill;
    if (view.phase === 'question') return view.pick.skill;
    if (nextOn()) {
      if (view.phase === 'reading') return view.skill;
      // Its question is not there yet, or could not be opened: what a set of this choice would begin with.
      return sets.ahead(choiceOf(known))?.skill ?? null;
    }
    return openSet()?.coming?.skill ?? sets.ahead(choiceOf(known))?.skill ?? null;
  }

  function questionNow(known: Learner): QuestionPart | null {
    const view = running()?.view();
    if (view?.phase === 'question' || view?.phase === 'checked') return questionPart(known, {
      pick: view.pick, canPass: view.phase === 'question' && !!shown?.loaded, canFlag: !!shown?.loaded,
      unsaved: view.phase === 'checked' && view.saved === 'failed',
      count: view.plan.mode === 'placement' ? { n: view.n, of: Math.max(view.n, placementOf(known, view.plan.program)) } : null,
    });
    if (view?.phase !== 'reading') return null;
    return { skill: skillRef(known, view.skill), canPass: false, canFlag: false, flagged: false, sheet: known.index.sheets.some(sheet => sheet.skill === view.skill), unsaved: false, count: null };
  }

  /** A set of so many minutes, or the practice of one skill, has ended with answers: its page says what it came to. */
  function summaryNow(known: Learner): SummaryPart | null {
    const view = backend!.sets?.view();
    if (nextOn() || view?.phase !== 'ended' || view.saved !== 'saved' || !view.answers.length || view.plan.mode === 'focus' || view.plan.mode === 'placement') return null;
    if (summed?.set !== view.plan.set) summed = { set: view.plan.set, part: summaryPart(known, backend!.fold, view) };
    return summed.part;
  }

  // ---- What the phone is told -------------------------------------------------------------------------------------------

  /** The parts as they now are. One that is left out stays with the phone as it was. */
  function partsNow(): Sent {
    const known = learner();
    if (!known) return {};
    const parts: Sent = {
      onboarding: beginning || isNewcomer(known) ? onboardingPart(known, backend!.sync ?? null, beginning) : null,
      question: questionNow(known),
      summary: summaryNow(known),
    };
    if (ready) parts.practice = practicePart(known, {
      next: nextSkill(known), open: !!levelNow() || !!openSet(), length: nextOn() ? 0 : minutesOf(known.state), choice: choiceOf(known),
    });
    if (at.page === 'skills' || at.page === 'skill') parts.skills = skillsPart(known, choiceOf(known));
    if (at.page === 'skill' && at.skill) parts.skill = skillPart(known, at.skill);
    if (at.page === 'progress') parts.progress = progress.part(known);
    if (settings && SETTINGS_PAGES.includes(at.page)) parts.settings = settings.part(known, at.page);
    if (at.page === 'level') parts.level = levelPart(known);
    if (drawnFor === at.serial) parts.document = { serial: at.serial };
    return parts;
  }

  /** Whether the document of the page is all there. A page without one has nothing to wait for. */
  const settled = (): boolean => at.page === 'question' ? !!shown?.settled : at.page === 'read' ? !!settings?.settled() : true;

  function flush() {
    queued = false;
    draw();
    if (drawnFor !== at.serial && settled()) {
      const { serial } = at;
      // After the frame that holds it: the phone shows the web view at once.
      requestAnimationFrame(() => {
        if (serial !== at.serial || drawnFor === serial) return;
        drawnFor = serial;
        publish();
      });
    }
    const parts = partsNow(), changed: Sent = {};
    for (const name of PARTS) {
      if (!(name in parts)) continue;
      const part = parts[name] ?? null, text = JSON.stringify(part);
      if (sent.get(name) === text || (part === null && !sent.has(name))) continue;
      sent.set(name, text);
      (changed as Record<string, unknown>)[name] = part;
    }
    if (Object.keys(changed).length) shell.snapshot(JSON.stringify({ v: CONTRACT_VERSION, parts: changed } satisfies Snapshot));
    // The first page can be used: Practice has what it shows, or the question it opens with is drawn.
    if (!toldDrawn && sent.has('practice') && (at.page !== 'question' || drawnFor === at.serial)) {
      toldDrawn = true;
      requestAnimationFrame(() => requestAnimationFrame(() => signal({ type: 'drawn' })));
    }
  }
  /** Sends what has changed, once for everything that changes in one go. */
  function publish() {
    if (queued) return;
    queued = true;
    queueMicrotask(flush);
  }

  // ---- The document --------------------------------------------------------------------------------------------------

  function draw() {
    const known = learner(), sets = running();
    // What Settings gives to read needs no questions.
    if (at.page === 'read') return render(settings?.document() ?? null, element);
    if (!known || !sets) return render(null, element);
    if (items?.of !== known.index) items = { of: known.index, items: createItems(known.index, backend!.pack) };
    // The sheet of a skill is its page's author's to draw. Until then the page stands empty.
    if (at.page === 'skill') return render(<div class="PhoneDoc PhoneDoc--skill" />, element);
    // One for each way of asking: what a question remembers of itself does not pass to the other.
    const way = asksNext() ? 'next' : placing ? 'level' : 'set', onPage = at.page === 'question';
    render(<QuestionDocument key={way} sets={sets} nextUp={asksNext() ? backend!.next!.up : null} index={known.index} items={items.items} pack={backend!.pack}
      onPage={onPage} ready={ready} empty={emptyWords(known.state, known.index)} restore={scrolled} actions={actions}
      onShown={now => { shown = now; publish(); }} onSignal={signal} onLeave={() => signal({ type: 'leave' })} />, element);
  }

  /** The clock of a question runs while its page is on screen. */
  function clock() {
    void running()?.setHidden(document.hidden || at.page !== 'question');
  }

  // ---- What the phone asks for ------------------------------------------------------------------------------------------

  /** Finds what Start begins with. With Next up that is the question itself, which then waits under Practice. */
  async function prepare() {
    const known = learner();
    if (known && backend?.sets) {
      const { next, sets } = backend;
      try {
        await resumePlacement(known);
        if (placing) { /* It goes on before anything else. */ }
        else if (!nextOn()) resumable = await sets.resumable();
        // Nobody is asked before the first run has said what of. The question may have to wait for a pack that comes with
        // the first look into the sync folder, and Practice does not wait for that.
        else if (!isNewcomer(known)) await Promise.race([next!.up.open(choiceOf(known)), new Promise(done => { setTimeout(done, OPEN_MS); })]);
      } catch { /* Start says what it could not do. */ }
    }
    ready = true;
    clock();
    publish();
  }

  /**
   * Puts what Start begins with on the question page. `other`: what is practised was chosen with this tap, and an open
   * set of something else gives way to it, as it does after `practise` (`anew`). Rejects when nothing could be asked.
   */
  async function ask(known: Learner, other = false) {
    const next = backend!.next!, sets = backend!.sets!, level = levelNow();
    if (!level) placing = false;
    // An answer that could not be saved is tried once more first: nothing starts over it.
    await running()!.retry();
    if (level) {
      // The set that finds the level goes on, and ends with its last answer.
      if (!other || entered(sets)) {
        if (answered(sets)) await sets.next();
        return endPlacement();
      }
      placing = false;
      await sets.end();
    }
    if (nextOn()) {
      await next.up.open(choiceOf(known));
      if (answered(next.up.sets)) await next.up.sets.next();
      // Who begins with it need not be told later that it is on.
      return void next.device.news();
    }
    if (answered(sets)) await sets.next();
    const left = await sets.resumable();
    const old = !!left && left.plan.mode !== 'focus', goes = old && await sets.resume();
    // A set that cannot be put back now is left as it is. One whose time was up has ended, and the next one begins.
    if (old && !goes && sets.view().phase !== 'ended') throw new Error('the set was not resumed');
    // What was entered in the open set is not lost to the new choice: that set goes on, and gives way at the Start after.
    if (goes && (!(other || anew) || entered(sets))) return;
    if (!await sets.start(choiceOf(known))) throw new Error('no set was started');
    anew = false;
  }
  /** Runs `work`, which puts a question on its page. One at a time. */
  async function starts(work: () => Promise<void>, again: () => void) {
    if (starting) return;
    starting = true;
    try {
      await work();
    } catch {
      fail('start', again);
      signal({ type: 'leave' });
    } finally {
      starting = false;
      clock();
      publish();
    }
  }
  async function start(other = false) {
    const known = learner();
    if (known && backend?.sets) await starts(() => ask(known, other), () => { void start(other); });
  }

  // ---- Finding the level (#707) ------------------------------------------------------------------------------------------

  /** Puts the set that finds the level in `program` on the question page, or in the programs that are on. Rejects when it could not. */
  async function askLevel(program: Program | null) {
    placing = true;
    if (await openPlacement(backend!, program).catch(() => false)) return endPlacement();
    placing = false;
    throw new Error('no set was started');
  }
  async function placement(program: Program | null) {
    if (backend?.sets) await starts(() => askLevel(program), () => { void placement(program); });
  }
  /** One that was left open goes on when the app comes back to it. */
  async function resumePlacement({ state }: Learner) {
    const { sets, log } = backend!;
    // Asked first without a look at the set itself: the look can close one of Next up, which wants to see it itself.
    if (placing || state.openSets.get(log.dev)?.plan.mode !== 'placement' || (await sets!.resumable())?.plan.mode !== 'placement') return;
    placing = await sets!.resume() || sets!.view().phase === 'ended';
    endPlacement();
  }
  /** With its last answer the page of what was found takes the place of the question. */
  function endPlacement() {
    const view = backend!.sets!.view();
    if (!placing || view.phase !== 'ended' || view.saved === 'saving') return;
    if (at.page === 'question') signal({ type: view.answers.length ? 'placed' : 'leave' });
    else placing = false;
  }

  // ---- The first run (#707) ----------------------------------------------------------------------------------------------

  /** Saves what was chosen, and puts the first question on its page. The first run stays where it is until both are done. */
  async function begin(intent: Extract<Intent, { type: 'begin' }>) {
    if (beginning) return;
    beginning = true;
    publish();
    const retry = () => { void begin(intent); };
    const failed = (kind: 'save' | 'start') => {
      beginning = false;
      fail(kind, retry);
      publish();
    };
    const { log } = backend!, { programs: before } = learner()!.state.prefs, programs = { ...before };
    for (const id of Object.keys(programs) as Program[])
      programs[id] = { on: intent.programs.includes(id), exam: intent.exams.find(({ program }) => program === id)?.date ?? null };
    // Said in full once, also where it is what already holds: a later version may ask about a program that was never named.
    // Tried again after the question failed to come, it is there already.
    const { prefs } = learner()!.state;
    try {
      if (!hasPrefs(log.lines()) || prefsChange(prefs, { ...prefs, programs })) await log.append({ type: 'prefs', programs });
    } catch { return failed('save'); }
    try {
      if (intent.placement) await askLevel(intent.programs.length === 1 ? intent.programs[0] : null);
      else await ask(learner()!);
    } catch { return failed('start'); }
    beginning = false;
    ready = true;
    signal({ type: 'begun' });
    clock();
    publish();
  }

  async function setLength(length: Length) {
    const known = learner();
    if (!known || !backend?.next) return;
    const { up, device } = backend.next, retry = () => { void setLength(length); };
    if (length === 0) device.set(true);
    else {
      // What is on screen goes on in the set it belongs to. An answer that is not saved keeps Next up on.
      if (device.on() && await up.close() === 'failed') return fail('save', retry);
      device.set(false);
      if (known.state.prefs.minutes !== length) await backend.log.append({ type: 'prefs', minutes: length }).catch(() => fail('save', retry));
    }
    await prepare();
  }

  /** Writes goals, a flag or a reset, and looks again at what comes next: it may be of a program that is now off. */
  function savePrefs(change: NewEvent) {
    backend!.log.append(change).then(prepare, () => fail('save', () => savePrefs(change)));
  }

  function flag({ reason, on }: Extract<Intent, { type: 'flag' }>) {
    const view = running()?.view();
    if (view?.phase !== 'question' && view?.phase !== 'checked') return;
    const { item, rev } = view.pick, write = () => { backend!.log.append({ type: 'flag', item, rev, reason, on }).catch(() => fail('save', write)); };
    write();
  }

  function look({ dark, colors, insets }: Look) {
    root.classList.toggle('Phone--dark', dark);
    for (const [role, colour] of Object.entries(colors)) root.style.setProperty(`--md-${role}`, colour);
    for (const [side, size] of Object.entries(insets)) root.style.setProperty(`--phone-inset-${side}`, `${size}px`);
  }

  function arrive(to: At) {
    const from = at;
    at = to;
    // The question keeps its place while a sheet is read over it.
    if (to.page === 'skill' && from.page !== 'skill') scrolled = shown && { key: shown.key, top: window.scrollY };
    else if (to.page !== 'skill' && from.page === 'skill') window.scrollTo(0, 0);
    if (to.page !== 'question' && to.page !== 'level' && !levelNow()) placing = false;
    // Back on Practice: what was answered has changed what comes next.
    if (to.page === 'practice' && from.page !== 'practice') void prepare();
    if (to.page === 'progress' && from.page !== 'progress') progress.arrive();
    if (to.page !== from.page) settings?.arrive(to.page);
    clock();
    publish();
  }

  function act(intent: Intent) {
    if (intent.type === 'look') return look(intent);
    if (intent.type === 'at') return arrive(intent);
    if (intent.type === 'retry') {
      const way = again;
      again = null;
      return way ? way() : backend ? void running()?.retry() : attempt();
    }
    const known = learner();
    if (!known || settings?.act(intent, known)) return;
    switch (intent.type) {
      case 'start': return void start();
      case 'start-in': {
        const level = levelNow(), other = choiceOf(known).program !== intent.program || (!!level && level.plan.program !== intent.program);
        if (other) keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, { program: intent.program, skills: [] });
        return void start(other);
      }
      case 'length': return void setLength(intent.length);
      case 'pass': return actions.pass?.();
      case 'flag': return flag(intent);
      case 'placement': return void placement(intent.program);
      case 'practise':
        // Something else is chosen, which ends it.
        if (placing) {
          placing = false;
          void backend!.sets!.end();
        }
        keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, { program: intent.program, skills: intent.skills });
        anew = true;
        return void prepare();
      case 'program': return savePrefs({ type: 'prefs', programs: { [intent.program]: { on: intent.on } } });
      case 'exam': return savePrefs({ type: 'prefs', programs: { [intent.program]: { exam: intent.date } } });
      case 'begin': return void begin(intent);
    }
  }

  /** What the phone said before the backend was open: where it is and how it looks act at once, the rest waits. */
  const waiting: Intent[] = [];
  function receive(message: string) {
    const intent = readIntent(message);
    if (!intent) return;
    if (backend || intent.type === 'look' || intent.type === 'at' || intent.type === 'retry') act(intent);
    else waiting.push(intent);
  }

  function attempt() {
    open().then(opened => {
      backend = opened;
      const changed = () => { version += 1; publish(); };
      opened.log.subscribe(changed);
      opened.bank?.subscribe(changed);
      opened.sync?.subscribe(publish);
      settings = createSettings({
        sync: opened.sync ?? null, packs: opened.packs ?? null, dev: () => opened.log.dev, stored: () => opened.log.stored(), version: appVersion, publish, save: savePrefs,
      });
      settings.arrive(at.page);
      opened.next?.up.sets.subscribe(publish);
      opened.sets?.subscribe(() => {
        const view = opened.sets!.view();
        if (placing) {
          if (!starting && !beginning) endPlacement();
          return publish();
        }
        // A set of so many minutes is over: its page gives way to what it came to, or has nothing left to show. What only a
        // focus session shows ends here.
        if (!nextOn() && !starting && at.page === 'question' && view.phase === 'ended' && view.saved === 'saved') {
          const known = learner();
          signal({ type: known && summaryNow(known) ? 'ended' : 'leave' });
        }
        else if (!nextOn() && (view.phase === 'reading' || view.phase === 'spare' || view.phase === 'timeup')) void opened.sets!.end();
        publish();
      });
      void prepare().then(() => { for (const intent of waiting.splice(0)) act(intent); });
    }, () => fail('open', attempt));
  }

  window.phoneEngine = { receive };
  document.addEventListener('visibilitychange', () => { clock(); publish(); });
  for (const message of JSON.parse(shell.hello()) as string[]) receive(message);
  attempt();
  // The fonts of the questions, once the first page is drawn, which they would hold up, and before a question is opened.
  requestAnimationFrame(() => setTimeout(() => {
    for (const family of ['Noto Serif', 'Noto Sans Math', 'Roboto Mono']) document.fonts.load(`16px "${family}"`).catch(() => {});
  }));
}
