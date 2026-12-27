// The engine's side of the phone app (#706). The native screens own what is seen and where the learner is; this file
// keeps the Trainer running under them, tells them what to show (`contract.ts`), does what they ask, and draws the one
// thing the web view still shows: the document of a question or a sheet. docs/android-ui.md says how a page uses it.
import { render } from 'preact';
import { choiceNote, createItems, createSheetMemory, emptyWords, isNew, keepChoice, nextSet, type Items } from '../../screens/trainer';
import type { NewPrefs } from '../../trainer/prefs';
import { checksNow } from '../../trainer/focus';
import type { Resumable, SetController } from '../../trainer/set';
import type { LearnerState, TrainerIndex } from '../../trainer/types';
import type { TrainerBackend } from '../trainer-host';
import { appVersion } from '../version';
import {
  CONTRACT_VERSION, LENGTHS, PARTS, readIntent,
  type Intent, type Length, type Look, type Parts, type PhonePage, type PhoneShell, type QuestionPart, type Signal, type Snapshot, type SummaryPart,
} from './contract';
import { onboardingPart, practicePart, progressPart, questionPart, settingsPart, skillPart, skillRef, skillsPart, type Learner } from './parts';
import { QuestionDocument, type Shown } from './Question';
import { FocusDocument, isFocus, SheetDocument } from './Sheet';
import { choiceFor, clockOf, drill, focus, focusOn, quickChecks, trapOf } from './skills';
import { summaryPart } from './summary';
import './phone.css';

/** Where the backend was given no note of its own. */
const OWN_NOTE = choiceNote();
/** How long Practice waits for the question of Next up before it is shown without. */
const OPEN_MS = 1000;
/** The length that stands where the goals hold one the phone does not offer. */
const USUAL_MINUTES = 5;

interface At { page: PhonePage; skill: string | null; serial: number; trap?: string | null }
/** How long a sheet stays in the web view after its page was left for one without a document: while that page moves away. */
const LEAVING_MS = 450;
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
  let toldDrawn = false;
  let queued = false;
  /** Where the question stood when a sheet took its place. */
  let scrolled: { key: string; top: number } | null = null;
  const sent = new Map<string, string>();
  /** What the set that has just ended came to, found once for it. */
  let summed: { set: string; part: SummaryPart } | null = null;
  /** What the document does for the menu of its page. */
  const actions: { pass: (() => void) | null } = { pass: null };
  // ---- The sheet and the sets of a skill's page (#708) ----
  /** How the sheets were left, for as long as the app is open. */
  const memory = createSheetMemory();
  /** The `serial` whose sheet is all there. */
  let readFor = -1;
  /** The sheet on screen was opened over a question, whose set it belongs to. */
  let inSet = false;
  /** The sheet whose page was just left, which stays in the web view while that page moves away. */
  let leaving: { sheet: At; timer: ReturnType<typeof setTimeout> } | null = null;
  /** The set of a skill's page that gave way to Next up, or is over: the question page is Next up's again. */
  let past: string | null = null;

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
  /** A set that was begun on its own, as a skill's page, a sheet and a focus session do. Until it is over the question page shows it, also where Next up is on. */
  const apart = (): boolean => {
    const view = backend?.sets?.view();
    return !!view && view.phase !== 'idle' && view.plan.mode !== 'quick' && view.plan.set !== past;
  };
  /** Whether a focus session on that skill was left open on this device. Start with Next up on leaves it be, and its first answer ends it. */
  const sessionOn = ({ state }: Learner, skill: string): boolean => {
    const open = state.openSets.get(backend!.log.dev);
    return !!open && open.plan.mode === 'focus' && open.plan.skills[0] === skill;
  };
  /** The set that the question page drives: Next up's, or a set of so many minutes. */
  const running = (): SetController | null => backend && (nextOn() && !apart() ? backend.next!.up.sets : backend.sets);
  const choiceOf = ({ state, index, lines }: Learner) => nextSet(state, index, lines, backend!.choice ?? OWN_NOTE, { minutes: minutesOf(state) });
  /** The set left open that Start goes on with. */
  const openSet = (): Resumable | null => nextOn() ? null : resumable;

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
    const sets = running(), view = sets?.view();
    if (!sets || !view) return null;
    const clock = clockOf(sets, view, timed());
    if (view.phase === 'question' || view.phase === 'checked') return questionPart(known, {
      pick: view.pick, canPass: view.phase === 'question' && !!shown?.loaded, canFlag: !!shown?.loaded,
      unsaved: view.phase === 'checked' && view.saved === 'failed', trap: trapOf(items?.items, view), clock,
    });
    // What is read in a focus session is the sheet itself. The stages after its questions have no skill of their own.
    const skill = view.phase === 'reading' ? view.skill : view.phase === 'spare' || view.phase === 'timeup' ? view.plan.skills[0] : null;
    if (!skill) return null;
    const sheet = !isFocus(view) && known.index.sheets.some(listed => listed.skill === skill);
    return { skill: skillRef(known, skill), canPass: false, canFlag: false, flagged: false, sheet, unsaved: false, trap: null, clock };
  }

  /**
   * A set of so many minutes, the practice of one skill or a focus session has ended with answers: its page says what it
   * came to. Next up has no end. A set of a skill's page has one also where Next up is on (#708).
   */
  function summaryNow(known: Learner): SummaryPart | null {
    const view = backend!.sets?.view();
    if (view?.phase !== 'ended' || view.saved !== 'saved' || !view.answers.length || view.plan.mode === 'placement' || (nextOn() && view.plan.mode === 'quick')) return null;
    if (summed?.set !== view.plan.set) summed = { set: view.plan.set, part: summaryPart(known, backend!.fold, view) };
    return summed.part;
  }

  // ---- What the phone is told -------------------------------------------------------------------------------------------

  /** The parts as they now are. One that is left out stays with the phone as it was. */
  function partsNow(): Sent {
    const known = learner();
    if (!known) return {};
    const parts: Sent = {
      onboarding: isNew(known.lines, known.state) ? onboardingPart(known) : null,
      question: questionNow(known),
      summary: summaryNow(known),
    };
    if (ready) parts.practice = practicePart(known, { next: nextSkill(known), open: !!openSet(), length: nextOn() ? 0 : minutesOf(known.state), choice: choiceOf(known) });
    if (at.page === 'skills' || at.page === 'skill') parts.skills = skillsPart(known, choiceOf(known));
    if (at.page === 'skill' && at.skill) parts.skill = skillPart(known, at.skill, sessionOn(known, at.skill));
    if (at.page === 'progress') parts.progress = progressPart(known);
    if (at.page === 'settings') parts.settings = settingsPart(known, backend!.sync?.view() ?? null, appVersion);
    if (drawnFor === at.serial) parts.document = at.page === 'sheet' && at.skill
      ? { serial: at.serial, skill: at.skill, title: known.index.sheets.find(sheet => sheet.skill === at.skill)?.title ?? skillRef(known, at.skill).title }
      : { serial: at.serial, skill: null, title: null };
    return parts;
  }

  /** Whether the document of the page is all there. A page without one has nothing to wait for. A set that is being begun is waited for. */
  const settled = (): boolean => at.page === 'question' ? !!shown?.settled && !starting : at.page === 'sheet' ? readFor === at.serial : true;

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
    if (!known || !sets) return render(null, element);
    if (items?.of !== known.index) items = { of: known.index, items: createItems(known.index, backend!.pack) };
    const { pack, log, clock: time } = backend!, onRead = ({ skill, rev }: { skill: string; rev: number }, ms: number) => log.append({ type: 'sheet', skill, rev, ms });
    const sheet = at.page === 'sheet' ? at : leaving?.sheet;
    if (sheet?.skill) return render(<SheetDocument key={sheet.serial} skill={sheet.skill} trap={sheet.trap ?? null} inSet={inSet} index={known.index} pack={pack} memory={memory} clock={time}
      checks={(of, asOf) => checksNow(of, known.state, known.index, asOf, resumable)} onChecks={of => begin((now, engine) => quickChecks(now, engine, of, time), true)} onRead={onRead}
      onShown={now => { readFor = now ? sheet.serial : -1; publish(); }} />, element);
    // One for each way of asking: what a question remembers of itself does not pass to the other.
    const lone = !nextOn() || apart(), way = lone ? 'set' : 'next', onPage = at.page === 'question';
    const question = <QuestionDocument key={way} sets={sets} nextUp={lone ? null : backend!.next!.up} index={known.index} items={items.items} pack={pack}
      onPage={onPage} ready={ready} empty={emptyWords(known.state, known.index)} restore={scrolled} actions={actions}
      onShown={now => { shown = now; publish(); }} onSignal={signal} onLeave={() => signal({ type: 'leave' })} />;
    render(isFocus(sets.view()) ? <FocusDocument sets={sets} index={known.index} pack={pack} memory={memory} clock={time} onRead={onRead}
      onShown={now => { shown = now; publish(); }}>{question}</FocusDocument> : question, element);
  }

  /** Whether the time of the set on the question page runs: on that page, and on a sheet that is read over it. */
  const timed = (): boolean => !document.hidden && (at.page === 'question' || (at.page === 'sheet' && inSet));
  /** The clock of a question runs while its page is on screen. */
  function clock() {
    void running()?.setHidden(!timed());
  }

  // ---- What the phone asks for ------------------------------------------------------------------------------------------

  /** Finds what Start begins with. With Next up that is the question itself, which then waits under Practice. */
  async function prepare() {
    const known = learner();
    if (known && backend?.sets) {
      const { next, sets } = backend;
      try {
        // Opened again at a session, or at a set of a skill's page: its page shows that, also where Next up is on.
        if (!ready && nextOn() && at.page === 'question' && (known.state.openSets.get(backend.log.dev)?.plan.mode ?? 'quick') !== 'quick') await sets.resume();
        if (!nextOn()) resumable = await sets.resumable();
        // Also for who has not begun: Practice names what Start opens, and a question that waits writes nothing. It may
        // have to wait for a pack that comes with the first look into the sync folder, and Practice does not wait for that.
        else await Promise.race([next!.up.open(choiceOf(known)), new Promise(done => { setTimeout(done, OPEN_MS); })]);
      } catch { /* Start says what it could not do. */ }
    }
    ready = true;
    clock();
    publish();
  }

  /** `anew`: what is practised has just been chosen, and an open set of something else gives way to it. */
  async function start(anew = false) {
    const known = learner();
    if (!known || !backend?.sets || starting) return;
    starting = true;
    try {
      const { next, sets } = backend;
      // An answer that could not be saved is tried once more first: nothing starts over it.
      await running()!.retry();
      if (nextOn()) {
        // A set of a skill's page that was left open gives way: Next up ends it with its first answer.
        const left = sets.view();
        if (left.phase !== 'idle') past = left.plan.set;
        await next!.up.open(choiceOf(known));
        if (answered(next!.up.sets)) await next!.up.sets.next();
        // Who begins with it need not be told later that it is on.
        next!.device.news();
      } else {
        if (answered(sets)) await sets.next();
        const left = await sets.resumable();
        // A focus session goes on as any set does (#708): the question page shows it.
        const goes = !!left && await sets.resume();
        // A set that cannot be put back now is left as it is. One whose time was up has ended, and the next one begins.
        if (left && !goes && sets.view().phase !== 'ended') throw new Error('the set was not resumed');
        if (!(goes && (!anew || entered(sets))) && !await sets.start(choiceOf(known))) throw new Error('no set was started');
      }
    } catch {
      fail('start', () => { void start(anew); });
      signal({ type: 'leave' });
    } finally {
      starting = false;
      clock();
      publish();
    }
  }

  /**
   * Begins a set of its own for the question page: on one skill, a focus session, the quick checks of a sheet. The
   * phone goes to the question itself, or, with `open`, is sent there once the set is begun.
   */
  async function begin(work: (known: Learner, sets: SetController) => Promise<boolean>, open = false) {
    const known = learner();
    if (!known || !backend?.sets || starting) return;
    starting = true;
    try {
      if (!await work(known, backend.sets)) throw new Error('no set was started');
      if (open) signal({ type: 'open', page: 'question' });
    } catch {
      fail('start', () => { void begin(work, open); });
      if (!open) signal({ type: 'leave' });
    } finally {
      starting = false;
      clock();
      publish();
    }
  }

  /**
   * "Again" on the page that ends a set of a skill's page: one more on that skill, or a session as long as the last.
   * False where the set that ended is one that Start begins anyway.
   */
  function onceMore(known: Learner): boolean {
    const view = backend!.sets?.view();
    if (at.page !== 'summary' || view?.phase !== 'ended' || (view.plan.mode !== 'skill' && view.plan.mode !== 'focus')) return false;
    const { mode, minutes, skills: [skill] } = view.plan;
    if (!skill) return false;
    void begin((now, sets) => mode === 'focus' ? focus(now, sets, backend!.pack, skill, minutes) : drill(now, sets, skill));
    return true;
  }

  /** Begins with what the grid has just chosen, in place of a set that was left open. */
  function practiseNow() {
    if (nextOn()) return void start();
    void begin((known, sets) => sets.retry().then(() => sets.start(choiceOf(known))));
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

  /** Writes goals, and looks again at what comes next: it may be of a program that is now off. */
  function savePrefs(change: NewPrefs) {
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
    if (leaving) clearTimeout(leaving.timer);
    leaving = null;
    if (to.page === 'sheet' && from.page !== 'sheet') {
      inSet = from.page === 'question';
      // The question keeps its place while a sheet is read over it.
      scrolled = shown && { key: shown.key, top: window.scrollY };
    } else if (to.page === 'question' && from.page === 'sheet') window.scrollTo(0, 0);
    // Under a page without a document the sheet stays until that page has covered it.
    else if (from.page === 'sheet' && to.page !== 'sheet') leaving = { sheet: from, timer: setTimeout(() => { leaving = null; window.scrollTo(0, 0); publish(); }, LEAVING_MS) };
    // Back on Practice: what was answered has changed what comes next.
    if (to.page === 'practice' && from.page !== 'practice') void prepare();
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
    if (!known) return;
    switch (intent.type) {
      case 'start': return onceMore(known) || void start();
      case 'start-in': {
        const other = choiceOf(known).program !== intent.program;
        if (other) keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, { program: intent.program, skills: [] });
        return void start(other);
      }
      case 'length': return void setLength(intent.length);
      case 'pass': return actions.pass?.();
      case 'flag': return flag(intent);
      case 'practise':
        keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, choiceFor(known, intent.program, intent.skills));
        return intent.now ? practiseNow() : void prepare();
      case 'star': return savePrefs({ type: 'prefs', stars: { [intent.skill]: intent.on } });
      case 'drill': return void begin((now, sets) => drill(now, sets, intent.skill));
      case 'focus': {
        const { skill, minutes } = intent;
        // The one that is gone on with is the question page's again, also after Start had left it for Next up.
        if (minutes === null && past === known.state.openSets.get(backend!.log.dev)?.plan.set) past = null;
        return void begin((now, sets) => minutes === null ? focusOn(sets, skill) : focus(now, sets, backend!.pack, skill, minutes));
      }
      case 'clock': return void backend!.sets?.showClock(intent.shown).then(publish);
      case 'program': return savePrefs({ type: 'prefs', programs: { [intent.program]: { on: intent.on } } });
      case 'exam': return savePrefs({ type: 'prefs', programs: { [intent.program]: { exam: intent.date } } });
      // Finding the level is the first run's to begin: this keeps what was chosen.
      case 'begin': return savePrefs({
        type: 'prefs',
        programs: Object.fromEntries(Object.keys(known.state.prefs.programs).map(id =>
          [id, { on: intent.programs.some(program => program === id), exam: intent.exams.find(({ program }) => program === id)?.date ?? null }])),
      });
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
      opened.next?.up.sets.subscribe(publish);
      opened.sets?.subscribe(() => {
        const view = opened.sets!.view();
        // A set of so many minutes is over, or one of a skill's page: its page gives way to what it came to, or has nothing
        // left to show. Next up goes on by itself. A set that ends while another is being begun gives way to that one.
        if (view.phase === 'ended' && view.saved === 'saved' && view.plan.set !== past && (!nextOn() || view.plan.mode !== 'quick')) {
          past = view.plan.set;
          const known = learner();
          if (at.page === 'question' && !starting) signal({ type: known && summaryNow(known) ? 'ended' : 'leave' });
          // Next up is on again, and has its next question ready.
          if (nextOn()) void prepare();
        }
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
