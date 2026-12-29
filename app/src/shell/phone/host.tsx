// The engine's side of the phone app (#706). The native screens own what is seen and where the learner is; this file
// keeps the Trainer running under them, tells them what to show (`contract.ts`), does what they ask, and draws the one
// thing the web view still shows: the document of a question or a sheet. docs/android-ui.md says how a page uses it.
import { render } from 'preact';
import { choiceNote, chooseAgain, chosenAt, createItems, createSheetMemory, emptyWords, keepChoice, nextSet, notes, strikeMode, type Items } from '../../screens/trainer';
import { checksNow } from '../../trainer/focus';
import { hasPrefs, prefsChange } from '../../trainer/prefs';
import type { Resumable, SetController, SetView } from '../../trainer/set';
import type { LearnerState, NewEvent, OpenSet, Program, SetPlan, TrainerIndex } from '../../trainer/types';
import { openPlacement } from '../placement';
import { holdScreen, type TrainerBackend } from '../trainer-host';
import { appVersion } from '../version';
import {
  CONTRACT_VERSION, LENGTHS, PARTS, readIntent,
  type Intent, type Length, type Look, type Parts, type PhonePage, type PhoneShell, type QuestionPart, type Signal, type Snapshot, type SummaryPart,
} from './contract';
import { isFresh, levelPart, onboardingPart, placementOf } from './first-run';
import { practicePart, questionPart, skillPart, skillRef, skillsPart, type Learner } from './parts';
import { createProgress } from './progress';
import { watchRoom } from './room';
import { QuestionDocument, type Actions, type Shown } from './Question';
import { createSettings, SETTINGS_PAGES, type Settings } from './settings';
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

interface At { page: PhonePage; skill: string | null; serial: number; trap?: string | null; over?: boolean }
/**
 * Kept on this phone: the set that the question page shows, where that is not Next up's. The system may close the app
 * under it, and the page then comes back with that set, and with what was entered in it.
 */
const SHOWN = 'apcy:phone-question';
const shownNote = {
  read(): string | null { try { return localStorage.getItem(SHOWN); } catch { return null; } },
  write(set: string | null) { try { if (set === null) localStorage.removeItem(SHOWN); else localStorage.setItem(SHOWN, set); } catch { /* It lasts as long as the app is open. */ } },
};
/** Keep a departing document still until the native move (380 ms) has covered it. */
const LEAVING_MS = 450;
const hasDocument = (page: PhonePage): boolean => page === 'question' || page === 'sheet' || page === 'read';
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
 * as it does for the desktop. What the phone says before the backend is open waits for it.
 * The returned function stops the host before its document is discarded.
 */
export function mountPhone(element: HTMLElement, shell: PhoneShell, open: () => Promise<TrainerBackend>): () => void {
  const root = document.documentElement;
  root.classList.add('Phone');
  const unsubscribe = [watchRoom(root)];
  let closed = false;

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
  let toldDrawn = false;
  let queued = false;
  /** Where the question stood when a sheet took its place. */
  let scrolled: { key: string; top: number } | null = null;
  const sent = new Map<string, string>();
  /** The set whose end was told, and what it came to, found once for it. Null: it has no page of its end. */
  let summed: { set: string; part: SummaryPart | null } | null = null;
  const progress = createProgress(skill => backend!.pack(skill), publish);
  /** What the document does for the menu of its page. */
  const actions: Actions = { pass: null, asked: null, back: null };
  /** Settings and the pages under it (#710), once the backend is open. */
  let settings: Settings | null = null;
  // ---- The sheet and the sets of a skill's page (#708) ----
  /** How the sheets were left, for as long as the app is open. */
  const memory = createSheetMemory();
  /** The `serial` whose sheet is all there. */
  let readFor = -1;
  let leaving: ReturnType<typeof setTimeout> | null = null;
  /** The title belongs to the page that goes too, until the next one covers it. */
  let departing: QuestionPart | null = null;
  let departed: ReturnType<typeof setTimeout> | undefined;
  /**
   * The set that the question page shows: one of a skill's page, the quick checks of a sheet, a focus session, a set of
   * so many minutes. Null: the page is Next up's. Whatever puts a set on that page says so with `show`, and nothing
   * else decides it: Start (`ask`), a skill's page and a sheet (`beginOwn`), and the app that comes back (`putBack`).
   * At first it is what the note has: the set that the page showed when the app was last closed.
   */
  let onPage = shownNote.read();
  let looked = false;
  /** The system had closed the app under the page that it opens with. */
  let restored = false;
  /** Start found nothing to ask, and the question page that it led to is being left: it shows no question. */
  let blank = false;
  /** The question whose answer, given in a set of its own, Next up has looked again after. */
  let looksAfter: string | null = null;

  // Once the phone owns a question, background work may change what Start will open, but the page stays with the
  // controller it was opened with, and shows what that one asks until it asks nothing more.
  let visit: { sets: SetController; set: string; part: QuestionPart; stepping: boolean } | null = null;
  let finished = false;
  function release() {
    visit = null;
    finished = false;
    blank = false;
  }
  function signal(what: Signal) {
    if (closed) return;
    if (at.page === 'question' && (what.type === 'ended' || what.type === 'leave' || what.type === 'placed')) {
      if (finished) return;
      finished = true;
      // Leave on a missing question changes no set, so there may be no further flush.
      element.inert = true;
    }
    shell.signal(JSON.stringify(what));
  }
  async function step(work: () => Promise<void>) {
    const here = visit;
    if (finished || here?.stepping) return;
    if (here) here.stepping = true;
    try { await work(); } finally {
      if (here) here.stepping = false;
    }
  }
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
  /** A set that was begun on its own, as a skill's page, a sheet and a focus session do. Start and Next up begin `quick` ones. */
  const own = ({ mode }: SetPlan): boolean => mode !== 'quick' && mode !== 'placement';
  /**
   * Such a set has the question page, also where Next up is on, until it is over or Start has opened the question of
   * Next up. The set that finds the level has its own way (`placing`).
   */
  const apart = (): boolean => {
    const view = backend?.sets?.view();
    return !!view && view.phase !== 'idle' && own(view.plan) && view.plan.set === onPage;
  };
  /** Says which set the question page shows from now on: the one that `sets` runs, or with null Next up's. */
  function show(sets: SetController | null) {
    const view = sets?.view(), set = view && view.phase !== 'idle' && view.phase !== 'ended' ? view.plan.set : null;
    if (set !== onPage) shownNote.write(onPage = set);
  }
  /** Whether a focus session on that skill was left open on this device. Start with Next up on leaves it be, and its first answer ends it. */
  const sessionOn = ({ state }: Learner, skill: string): boolean => {
    const open = state.openSets.get(backend!.log.dev);
    return !!open && open.plan.mode === 'focus' && open.plan.skills[0] === skill;
  };
  /** The question page asks one question after another, with no set to see. */
  const asksNext = (): boolean => visit ? visit.sets === backend!.next?.up.sets : nextOn() && !placing && !apart();
  /** The set that the question page drives: Next up's, or a set of so many minutes or questions. */
  const running = (): SetController | null => backend && (asksNext() ? backend.next!.up.sets : backend.sets);
  /** The question of the set that finds the level, while it goes on. */
  function levelNow() {
    const view = placing ? backend!.sets!.view() : null;
    return view?.phase === 'question' || view?.phase === 'checked' ? view : null;
  }
  /** The first run has said what is practised, and its question did not come: it stays until "Try again" brings it. */
  let unbegun = false;
  /**
   * The learner has not begun: nothing was answered, nothing is said yet of what is practised, and no question waits
   * that was only looked at. Once the first run is done it does not come again, whatever is chosen before the first
   * answer, a length in minutes too, and also after the app was closed: it has written what is practised.
   */
  const isNewcomer = (known: Learner): boolean => unbegun
    || (isFresh(known, backend!.log.dev) && !known.lines.some(({ type }) => type === 'prefs') && !(nextOn() && backend!.next!.up.waiting()));
  const choiceOf = ({ state, index, lines }: Learner) => nextSet(state, index, lines, backend!.choice ?? OWN_NOTE, { minutes: minutesOf(state) });
  /** When the set that was last asked about began, as its first record says. */
  let began: { set: string; t: number } | null = null;
  function beganAt({ lines }: Learner, set: string): number {
    if (began?.set === set) return began.t;
    for (let at = lines.length - 1; at >= 0; at -= 1) {
      if (lines[at].type !== 'set_start' || !lines[at].raw.includes(set)) continue;
      began = { set, t: lines[at].t };
      return began.t;
    }
    // Its first record is not there yet: nothing was chosen since.
    return Infinity;
  }
  /**
   * Something else was chosen to practise than the set left open asks for: Start begins with that, and does not go on
   * with the set. It is read from what is kept, so that it holds after the app was started again. A set of Start is
   * told by what it practises and for how long. A set of a skill's page or a focus session practises nothing that is
   * chosen, and gives way to what was chosen since it began: skills, a program, or a length (`setLength`). Not since
   * its last record: the answer to what was entered in it, which Start goes on with first, does not undo the choice.
   */
  function passedBy(known: Learner, { plan }: OpenSet): boolean {
    const { program, skills, minutes } = choiceOf(known);
    if (plan.mode === 'quick') return plan.minutes !== minutes || plan.program !== program || plan.skills.length !== skills.length || !plan.skills.every(skill => skills.includes(skill));
    return (chosenAt(backend!.choice ?? OWN_NOTE) ?? 0) > beganAt(known, plan.set);
  }
  /** The set that is open on this device as Start finds it: the one that is running, or else the one that `prepare` found kept. */
  function openNow({ state }: Learner): OpenSet | null {
    const view = backend!.sets!.view(), kept = state.openSets.get(backend!.log.dev);
    if (view.phase === 'idle' || view.phase === 'ended') return resumable && kept?.plan.set === resumable.plan.set ? resumable : null;
    return kept?.plan.set === view.plan.set ? kept : { plan: view.plan, done: [], lastT: Infinity };
  }
  /**
   * What Start opens. It is said here alone, from what is kept: the set that is open on this device, what was entered
   * in it, and what was chosen since. The card of Practice names it (`nextSkill`), Start opens it (`ask`), and the app
   * that starts again puts the open set back so that it can be said (`putBack`).
   *  - `level`: the set that finds the level goes on.
   *  - `open`: the open set goes on, a focus session too (#708). What was entered is never left by Start: its set goes
   *    on whatever was chosen since, with Next up on as well, and gives way at the Start after. Without an entry it
   *    goes on where Next up is off and nothing else was chosen (`passedBy`).
   *  - `next`: the question of Next up. Its first answer ends a set that was left open.
   *  - `new`: a set of what is chosen begins.
   *  - null: nothing can be asked, as with every program off, and nothing was entered. Practice says so, and Start
   *    opens no question, also not the one that was open before.
   * `other`: what is practised was chosen with this tap, and an open set of something else gives way to it.
   */
  function opens(known: Learner, other = false): 'level' | 'open' | 'next' | 'new' | null {
    const { sets, next } = backend!;
    if (!sets) return null;
    const level = !!levelNow(), open = level ? null : openNow(known);
    // Where Next up is on, a set of Start is its own.
    const mine = !!open && (!nextOn() || own(open.plan));
    if ((level || mine) && entered(sets)) return level ? 'level' : 'open';
    if (!sets.ahead(choiceOf(known)) && !(nextOn() && !level && entered(next!.up.sets))) return null;
    if (level && !other) return 'level';
    if (nextOn()) return 'next';
    return open && !other && !passedBy(known, open) ? 'open' : 'new';
  }

  /**
   * The skill that Start begins with. Start does what the page shows: the card of Practice names this skill, and so do
   * the widget, the shortcuts and the reminder. `ask` opens the question that is found here, and the two are kept alike.
   */
  function nextSkill(known: Learner, way = opens(known)): string | null {
    const { sets, next } = backend!;
    if (!sets || !way) return null;
    /** What a set of this choice would begin with. */
    const first = () => sets.ahead(choiceOf(known))?.skill ?? null;
    /** Where `of` goes on: at its question, or after the answer that is kept. `over`: what Start begins when it has no more. */
    const from = (of: SetController, over: () => string | null): string | null | undefined => {
      const view = of.view();
      if (view.phase === 'question' || view.phase === 'checked') return view.phase === 'question' || view.saved !== 'saved' ? view.pick.skill : of.ahead()?.skill ?? over();
      return view.phase === 'reading' ? view.skill : view.phase === 'spare' || view.phase === 'timeup' ? view.plan.skills[0] ?? over() : undefined;
    };
    if (way === 'new') return first();
    if (way === 'next') {
      const up = next!.up.sets, view = up.view(), under = sets.view();
      // No question of Next up waits yet over a set of a skill's page, and what it shows is that set.
      if (view.phase !== 'idle' && view.phase !== 'ended' && under.phase !== 'idle' && under.phase !== 'ended' && view.plan.set === under.plan.set && own(under.plan)) return first();
      const found = from(up, () => null);
      // Its question is not there yet, or could not be opened.
      return found === undefined ? first() : found;
    }
    // The set that finds the level, or the one that is open and is gone on with.
    const open = way === 'open' ? openNow(known) : null;
    // After the last answer of the set that finds the level comes the question of Next up, where that is on.
    const after = way === 'level' && nextOn() ? () => from(next!.up.sets, () => null) ?? first() : first;
    return from(sets, after) ?? (open && open === resumable ? resumable.coming?.skill : null) ?? open?.plan.skills[0] ?? first();
  }

  function questionNow(known: Learner): QuestionPart | null {
    const sets = running(), view = sets?.view();
    if (!sets || !view || blank) return null;
    // A set of so many minutes shows how much of them is left. Next up has no end, and so no clock.
    const clock = clockOf(sets, view, timed(), !asksNext());
    if (view.phase === 'question' || view.phase === 'checked') return questionPart(known, {
      pick: view.pick, canPass: view.phase === 'question' && !!shown?.loaded, canFlag: !!shown?.loaded,
      unsaved: view.phase === 'checked' && view.saved === 'failed', own: !asksNext(),
      count: view.plan.mode === 'placement' ? { n: view.n, of: Math.max(view.n, placementOf(known, view.plan.program)) } : null,
      trap: trapOf(items?.items, view), clock, strikeout: view.phase === 'question' && shown?.choices ? strikeMode.on() : null,
      layers: shown?.layers ?? 0,
    });
    // What is read in a focus session is the sheet itself. The stages after its questions have no skill of their own.
    const skill = view.phase === 'reading' ? view.skill : view.phase === 'spare' || view.phase === 'timeup' ? view.plan.skills[0] : null;
    if (!skill) return null;
    const sheet = !isFocus(view) && known.index.sheets.some(listed => listed.skill === skill);
    return { skill: skillRef(known, skill), canPass: false, canFlag: false, flagged: false, sheet, unsaved: false, own: !asksNext(), count: null, trap: null, clock };
  }

  /**
   * A set of so many minutes, the practice of one skill or a focus session has ended with answers: its page says what it
   * came to. Next up has no end. A set of a skill's page has one also where Next up is on (#708).
   * The set that finds the level has its own page (#707).
   */
  function summaryNow(): SummaryPart | null {
    const view = backend!.sets?.view();
    return view?.phase === 'ended' && summed?.set === view.plan.set ? summed.part : null;
  }
  /**
   * The set on the question page is over, and its end is kept: once for each set, the page gives way to what it came
   * to, or is left with nothing to show. Next up goes on by itself, and what it asked is no set to the learner. A set
   * that ends while another is being begun gives way to that one. So does one that was left open under the question of
   * Next up and ends out of sight, as after half a day with the first answer that Next up gets: the page stays with that
   * question and its answer.
   */
  function ended(known: Learner | null, view: Extract<SetView, { phase: 'ended' }>) {
    const { plan, answers } = view;
    const here = visit ? visit.sets === backend!.sets && visit.set === plan.set : plan.set === onPage || !nextOn();
    summed = { set: plan.set, part: here && known && answers.length && plan.mode !== 'placement' ? summaryPart(known, backend!.fold, view) : null };
    show(null);
    if (here && at.page === 'question' && !starting) signal({ type: summed.part ? 'ended' : 'leave' });
    // Next up is on again, and has its next question ready.
    if (nextOn()) void prepare();
  }

  // ---- What the phone is told -------------------------------------------------------------------------------------------

  /** The parts as they now are. One that is left out stays with the phone as it was. */
  function partsNow(held: boolean): Sent {
    const known = learner();
    if (!known) return {};
    const parts: Sent = {
      onboarding: beginning || isNewcomer(known) ? onboardingPart(known, backend!.sync ?? null, beginning) : null,
      question: departing ?? (held ? visit?.part ?? null : questionNow(known)),
      summary: summaryNow(),
    };
    if (ready) {
      const way = opens(known);
      parts.practice = practicePart(known, { next: nextSkill(known, way), open: way === 'level' || way === 'open', length: nextOn() ? 0 : minutesOf(known.state), choice: choiceOf(known) });
    }
    if (at.page === 'skills' || at.page === 'skill') parts.skills = skillsPart(known, choiceOf(known));
    if (at.page === 'skill' && at.skill) parts.skill = skillPart(known, at.skill, sessionOn(known, at.skill));
    if (at.page === 'progress') parts.progress = progress.part(known);
    if (settings && SETTINGS_PAGES.includes(at.page)) parts.settings = settings.part(known, at.page);
    if (at.page === 'level') parts.level = levelPart(known, backend!.log.dev);
    if (drawnFor === at.serial) parts.document = at.page === 'sheet' && at.skill
      ? { serial: at.serial, skill: at.skill, title: known.index.sheets.find(sheet => sheet.skill === at.skill)?.title ?? skillRef(known, at.skill).title }
      : { serial: at.serial, skill: null, title: null };
    else if (at.page === 'question') parts.document = null;
    return parts;
  }

  /** Whether the document of the page is all there. A page without one has nothing to wait for. A set that is being begun is waited for. */
  const settled = (): boolean => at.page === 'question' ? ready && !!shown?.settled && !starting && !blank && !finished
    : at.page === 'sheet' ? readFor === at.serial : at.page === 'read' ? !!settings?.settled() : true;

  /** The set that still has something to show. */
  const openSet = (view: SetView): string | null => view.phase === 'idle' || view.phase === 'ended' ? null : view.plan.set;

  /** Keep both halves of the last frame, including while the end is being saved. A signal need not
   * lead to a move: the next page request or start releases the visit in either case. */
  function hold(): boolean {
    if (finished) return true;
    if (!visit) return false;
    const set = openSet(visit.sets.view());
    if (!set) {
      if (asksNext()) signal({ type: 'leave' });
      return true;
    }
    // Not only a step of the learner leads to another set: Next up asks in a new one when the app comes back after a night.
    visit.set = set;
    return false;
  }

  function flush() {
    if (closed) return;
    queued = false;
    // Practice can prepare and publish the next question while the document and its serial stay together.
    const held = hold();
    // A document kept for the move cannot take input for the set now running underneath.
    if (at.page === 'question' && element.inert !== held) element.inert = held;
    if (!leaving && (!held || blank)) draw();
    // A start can also arrive after the page request. Withdraw an earlier acknowledgement while it runs.
    if (at.page === 'question' && starting) drawnFor = -1;
    if (!leaving && drawnFor !== at.serial && settled()) {
      const { serial } = at, frame = shown;
      // After the frame that holds it: the phone shows the web view at once.
      requestAnimationFrame(() => {
        if (closed || serial !== at.serial || drawnFor === serial || !settled() || (at.page === 'question' && frame !== shown)) return;
        drawnFor = serial;
        publish();
      });
    }
    const parts = partsNow(held), changed: Sent = {};
    if (!held && at.page === 'question' && drawnFor === at.serial && parts.question) {
      if (visit) visit.part = parts.question;
      else {
        const sets = running()!, set = openSet(sets.view());
        if (set) visit = { sets, set, part: parts.question, stepping: false };
      }
    }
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
      requestAnimationFrame(() => { if (!closed) requestAnimationFrame(() => signal({ type: 'drawn' })); });
    }
  }
  /**
   * The app has started, and the set that is open on this device is looked at once. With Next up on, a set of a skill's
   * page is put back wherever the app starts: what was entered in it is then there, and Start goes on with it (`opens`).
   * It has the question page again where the system had closed the app under it, there or on a sheet that was read
   * over it, and where it holds what was entered. Otherwise the page is Next up's, as after a Start, and the set waits
   * out of sight. With Next up off, the set that the page showed is on it again, and a page whose set is over
   * meanwhile is left: it never stands empty.
   */
  async function putBack({ state }: Learner) {
    const { sets, log } = backend!, open = state.openSets.get(log.dev), noted = onPage;
    const was = !!open && open.plan.set === noted, back = restored && onQuestion();
    const put = !!open && (nextOn() ? own(open.plan) : was && onQuestion()) && await sets!.resume();
    if (put && (!nextOn() || (back && was) || entered(sets!))) return show(sets!);
    show(null);
    if (put) void sets!.setHidden(true);
    else if (back && noted && !nextOn() && at.page === 'question' && sets!.view().phase === 'idle') signal({ type: 'leave' });
  }
  /** Sends what has changed, once for everything that changes in one go. */
  function publish() {
    if (closed || queued) return;
    queued = true;
    queueMicrotask(flush);
  }

  // ---- The document --------------------------------------------------------------------------------------------------

  function draw() {
    const known = learner(), sets = running();
    // What Settings gives to read needs no questions.
    if (at.page === 'read') return render(settings?.document() ?? null, element);
    // Start found nothing to ask: the page it led to goes away without the question that was there before.
    if (!known || !sets || (blank && at.page === 'question')) return render(null, element);
    if (items?.of !== known.index) items = { of: known.index, items: createItems(known.index, backend!.pack) };
    const { pack, log, clock: time } = backend!, page = at;
    const onRead = ({ skill, rev }: { skill: string; rev: number }, ms: number) => page === at && !element.inert
      ? log.append({ type: 'sheet', skill, rev, ms }) : Promise.reject(new Error('Sheet closed'));
    const sheet = at.page === 'sheet' ? at : null;
    if (sheet?.skill) return render(<SheetDocument key={sheet.serial} skill={sheet.skill} trap={sheet.trap ?? null} inSet={!!sheet.over} index={known.index} pack={pack} memory={memory} clock={time}
      checks={(of, asOf) => checksNow(of, known.state, known.index, asOf, resumable)} onChecks={of => beginOwn((now, engine) => quickChecks(now, engine, of, time), true)} onRead={onRead}
      onShown={now => { readFor = now ? sheet.serial : -1; publish(); }} />, element);
    // One for each way of asking: what a question remembers of itself does not pass to the other.
    // While a set is being begun the page may still show the question before it, which then takes nothing.
    const next = asksNext(), way = next ? 'next' : placing ? 'level' : 'set', onPage = at.page === 'question' && !starting;
    const question = <QuestionDocument key={way} sets={sets} nextUp={next ? backend!.next!.up : null} index={known.index} items={items.items} pack={pack}
      onPage={onPage} ready={ready} empty={emptyWords(known.state, known.index)} restore={scrolled} actions={actions}
      onShown={now => { shown = now; publish(); }} onSignal={signal} step={step} onLeave={() => signal({ type: 'leave' })} />;
    render(isFocus(sets.view()) ? <FocusDocument sets={sets} step={step} index={known.index} pack={pack} memory={memory} clock={time} onRead={onRead}
      onShown={now => { shown = now; publish(); }}>{question}</FocusDocument> : question, element);
  }

  /**
   * The learner is at the question: on its page, or on a sheet that is read over it. The phone says which sheet is
   * (`at.over`), from the stack that it keeps when the system closes the app. The sheet then belongs to the question's
   * set: its time counts for the question, and it offers no quick checks.
   */
  const onQuestion = (): boolean => at.page === 'question' || (at.page === 'sheet' && !!at.over);
  /** Whether the time of the set on the question page runs. */
  const timed = (): boolean => !document.hidden && onQuestion();
  /**
   * The clock of a question runs while that question is on screen. Two can be alive: the one of Next up waits while a
   * set of a skill's page, a focus session or the set that finds the level has the question page, and none of that
   * time is its own.
   */
  function clock() {
    if (closed) return;
    const on = running(), up = backend?.next?.up.sets;
    if (up && on !== up && nextOn()) void up.setHidden(true);
    void on?.setHidden(!timed());
  }

  // ---- What the phone asks for ------------------------------------------------------------------------------------------

  /** Has Next up find its question, or keep the one it has. Not waited for longer than Practice can wait. */
  const openNext = (known: Learner) => Promise.race([backend!.next!.up.open(choiceOf(known)), new Promise(done => { setTimeout(done, OPEN_MS); })]);

  /** Finds what Start begins with. With Next up that is the question itself, which then waits under Practice. */
  async function prepare() {
    const known = learner();
    if (known && backend?.sets) {
      const { next, sets } = backend;
      try {
        await resumePlacement(known);
        // Out of sight for half a day, the set that finds the level is over as any set that was left: the look ends it.
        if (placing) await sets.resumable();
        if (placing) { /* It goes on before anything else. */ }
        else if (!nextOn()) {
          if (!looked) await putBack(known);
          resumable = await sets.resumable();
          // Something else was chosen since, or nothing can be asked any more: Start goes on with the set only for what
          // was entered in it, which shows once it is back.
          if (resumable && sets.view().phase === 'idle' && (passedBy(known, resumable) || !sets.ahead(choiceOf(known)))) await sets.resume();
        } else {
          // Nobody is asked before the first run has said what of. The question may have to wait for a pack that comes with
          // the first look into the sync folder, and Practice does not wait for that.
          if (!isNewcomer(known)) await openNext(known);
          // After Next up has its own question back, which waits under the set with what was entered in it.
          if (!looked) await putBack(known);
        }
      } catch { /* Start says what it could not do. */ }
    }
    ready = true;
    looked = true;
    clock();
    publish();
  }

  /**
   * Puts what Start begins with on the question page. `other`: what is practised was chosen with this tap, and an open
   * set of something else gives way to it, as it does after `practise` (`passedBy`). Rejects when nothing could be asked.
   */
  async function ask(known: Learner, other = false) {
    const next = backend!.next!, sets = backend!.sets!;
    if (!levelNow()) placing = false;
    // An answer that could not be saved is tried once more first: nothing starts over it.
    await running()!.retry();
    if (levelNow()) {
      placing = opens(known, other) === 'level';
      if (placing) {
        // The set that finds the level goes on, and ends with its last answer.
        if (answered(sets)) await sets.next();
        if (sets.view().phase !== 'ended') return endPlacement();
        // That answer was its last, and was given before: Start begins what comes after it.
        placing = false;
      } else await sets.end();
    }
    if (nextOn()) {
      // A set of a skill's page goes on while it holds what was entered, or an answer that is not saved: the notice of
      // that answer stays with it. Next up has the question page at the Start after.
      if (opens(known, other) === 'open') return show(sets);
      // Without either, a set that was left open gives way: Next up ends it with its first answer. It waits out of
      // sight from here, whatever page this came from: the time of Next up's question is not its own.
      if (sets.view().phase !== 'idle') void sets.setHidden(true);
      show(null);
      await next.up.open(choiceOf(known));
      if (answered(next.up.sets)) await next.up.sets.next();
      // Who begins with it need not be told later that it is on.
      return void next.device.news();
    }
    if (answered(sets)) await sets.next();
    const left = await sets.resumable();
    // A focus session goes on as any set does (#708): the question page shows it.
    const goes = !!left && await sets.resume();
    // A set that cannot be put back now is left as it is. One whose time was up has ended, and the next one begins.
    if (left && !goes && sets.view().phase !== 'ended') throw new Error('the set was not resumed');
    // What was entered in the open set is not lost to the new choice: that set goes on, and gives way at the Start after.
    if (!(goes && opens(known, other) === 'open') && !await sets.start(choiceOf(known))) throw new Error('no set was started');
    show(sets);
  }
  /** The phone has gone back from the question page after a set did not start: "Try again" leads to the question it begins. */
  function lead() {
    if (at.page !== 'question') signal({ type: 'open', page: 'question' });
  }
  /**
   * What is chosen and what is begun happen one after the other, in the order of the taps: a length, goals, and the
   * Start that follows them. Each reads what holds when its turn has come, so that a Start does not begin with the
   * length before, nor one length overtake another, while a write takes its time.
   */
  let turns: Promise<unknown> = Promise.resolve();
  function inTurn<Done>(work: () => Promise<Done>): Promise<Done> {
    const run = turns.then(work);
    turns = run.catch(() => undefined);
    return run;
  }
  /** Runs `work`, which puts a question on its page. One at a time. `again`: it is tried again, and the phone may be elsewhere. */
  async function starts(work: () => Promise<void>, retry: () => void, again = false) {
    if (starting) return;
    release();
    starting = true;
    publish();
    try {
      await inTurn(work);
      if (again) lead();
    } catch {
      fail('start', retry);
      signal({ type: 'leave' });
    } finally {
      starting = false;
      clock();
      publish();
    }
  }
  async function start(other = false, again = false) {
    if (!learner() || !backend?.sets) return;
    await starts(async () => {
      // An answer that could not be saved is tried once more first, as `ask` does: it is what was entered.
      await running()!.retry();
      const known = learner()!;
      blank = !opens(known, other);
      if (!blank) await ask(known, other);
      // Nothing to ask: the page that Start led to is left, and Practice says so.
      const now = learner();
      if (now && !questionNow(now) && (blank || !placing)) signal({ type: 'leave' });
    }, () => { void start(other, true); }, again);
  }

  // ---- Finding the level (#707) ------------------------------------------------------------------------------------------

  /** Puts the set that finds the level in `program` on the question page, or in the programs that are on. Rejects when it could not. */
  async function askLevel(program: Program | null) {
    placing = true;
    if (await openPlacement(backend!, program).catch(() => false)) return endPlacement();
    placing = false;
    throw new Error('no set was started');
  }
  async function placement(program: Program | null, again = false) {
    if (backend?.sets) await starts(() => askLevel(program), () => { void placement(program, true); }, again);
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
      unbegun = true;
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
    unbegun = false;
    ready = true;
    signal({ type: 'begun' });
    clock();
    publish();
  }

  /**
   * Begins a set of its own for the question page: on one skill, a focus session, the quick checks of a sheet. The
   * phone goes to the question itself, or, with `open`, is sent there once the set is begun. So it is when the set is
   * tried again, unless the phone is still on the question page.
   */
  async function beginOwn(work: (known: Learner, sets: SetController) => Promise<boolean>, open = false) {
    const { sets } = backend ?? {};
    if (!learner() || !sets || starting) return;
    release();
    starting = true;
    publish();
    try {
      if (!await inTurn(() => work(learner()!, sets))) throw new Error('no set was started');
      // It took the place of the set that finds the level, if that was open, and has the question page.
      placing = false;
      show(sets);
      // The question of Next up waits under it from now on: it is what the card names, and what Start opens.
      const now = learner();
      if (nextOn() && now) void openNext(now).then(() => { clock(); publish(); }, () => {});
      if (open) lead();
    } catch {
      fail('start', () => { void beginOwn(work, true); });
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
    void beginOwn((now, sets) => mode === 'focus' ? focus(now, sets, backend!.pack, skill, minutes) : drill(now, sets, skill));
    return true;
  }

  const setLength = (length: Length): Promise<void> => inTurn(async () => {
    const known = learner();
    if (!known || !backend?.next) return;
    const { up, device } = backend.next, sets = backend.sets!, retry = () => { void setLength(length); };
    const was: Length = nextOn() ? 0 : minutesOf(known.state);
    if (length === 0) device.set(true);
    else {
      if (device.on()) {
        // What was entered goes on in the set it belongs to. An answer that is not saved keeps Next up on.
        const closed = await up.close();
        if (closed === 'failed') return fail('save', retry);
        // With nothing entered, what Next up asked ends here: Start begins a set of so many minutes, and the page at
        // its end counts the answers of that set alone.
        const view = sets.view();
        if (closed === 'set' && view.phase !== 'idle' && view.phase !== 'ended' && view.plan.mode === 'quick' && !entered(sets)) {
          // What Next up asked is no set to the learner: it ends without a page of its end.
          summed = { set: view.plan.set, part: null };
          await sets.end();
        } else await sets.retry();
        // An end that could not be kept, now or at the try before, is said with "Try again", which does this once
        // more. Until it is kept Next up stays on: the set of minutes would otherwise go on in the one that has not ended.
        const end = sets.view();
        if (end.phase === 'ended' && end.saved !== 'saved') return fail('save', retry);
      }
      device.set(false);
      if (known.state.prefs.minutes !== length) await backend.log.append({ type: 'prefs', minutes: length }).catch(() => fail('save', retry));
    }
    // The length is what Start begins: a focus session or a set of a skill's page that is open gives way to it, as to
    // anything else that is chosen. Until Start the session can be gone on with from the page of its skill.
    if (length !== was) chooseAgain(backend.choice ?? OWN_NOTE, known.lines, known.now);
    await prepare();
  });

  /** Writes goals, a flag or a reset, and looks again at what comes next: it may be of a program that is now off. Done when the write is, saved or not. */
  function savePrefs(change: NewEvent): Promise<void> {
    return inTurn(() => backend!.log.append(change).then(prepare, () => fail('save', () => { void savePrefs(change); })));
  }

  /** The flag is for the question in the document. It is dropped when the set is no longer at that question. */
  function flag({ reason, on }: Extract<Intent, { type: 'flag' }>) {
    const named = actions.asked?.();
    if (!named) return;
    const write = () => { backend!.log.append({ type: 'flag', ...named, reason, on }).catch(() => fail('save', write)); };
    write();
  }

  function look({ dark, colors, insets }: Look) {
    root.classList.toggle('Phone--dark', dark);
    for (const [role, colour] of Object.entries(colors)) root.style.setProperty(`--md-${role}`, colour);
    for (const [side, size] of Object.entries(insets)) root.style.setProperty(`--phone-inset-${side}`, `${size}px`);
  }

  /** Lets the screen go again, while it is held. */
  let letGo: (() => void) | null = null;
  /**
   * The screen stays on where the learner reads or thinks for longer than a screen waits (#543): at a question and at a
   * sheet, which a focus session is made of, while the app is in view and in use. Nowhere else.
   */
  function awake() {
    const device = backend?.device, on = !!device && (at.page === 'question' || at.page === 'sheet');
    if (on === !!letGo) return;
    if (on) letGo = holdScreen(keep => { void device.keepAwake(keep).catch(() => {}); }, document);
    else {
      letGo!();
      letGo = null;
    }
  }

  // Stop queued events too. Keep the active document free of blocking touch listeners while it scrolls.
  function refuse(event: Event) {
    event.preventDefault();
    event.stopImmediatePropagation();
  }

  const inputEvents = ['click', 'keydown', 'keyup', 'input', 'submit', 'pointerdown', 'pointerup', 'touchstart', 'touchend'];
  function arrive(to: At) {
    const from = at;
    at = to;
    element.inert = !hasDocument(to.page);
    for (const type of inputEvents) {
      if (element.inert) element.addEventListener(type, refuse, true);
      else element.removeEventListener(type, refuse, true);
    }
    awake();
    if (from.page === 'question' || to.page === 'question') {
      clearTimeout(departed);
      departing = to.page === 'question' ? null : visit?.part ?? null;
    }
    release();
    if (!element.inert) {
      if (leaving) clearTimeout(leaving);
      leaving = null;
    } else if (hasDocument(from.page)) {
      leaving = setTimeout(() => {
        leaving = null;
        if (from.page !== 'question') window.scrollTo(0, 0);
        publish();
      }, LEAVING_MS);
    }
    if (departing && from.page === 'question') {
      departed = setTimeout(() => {
        departing = null;
        publish();
      }, LEAVING_MS);
    }
    // The question keeps its place while a sheet is read over it.
    if (to.page === 'sheet' && from.page !== 'sheet') scrolled = shown && { key: shown.key, top: window.scrollY };
    else if (to.page === 'question' && from.page === 'sheet') window.scrollTo(0, 0);
    if (to.page !== 'question' && to.page !== 'level' && !levelNow()) placing = false;
    // Back on Practice: what was answered has changed what comes next.
    if (to.page === 'practice' && from.page !== 'practice') void prepare();
    if (to.page === 'progress' && from.page !== 'progress') progress.arrive();
    if (to.page !== from.page) settings?.arrive(to.page);
    clock();
    publish();
    // The set of the question under the sheet was over meanwhile, as after a night, and nothing took its place. Next up
    // asks on by itself, and may still wait for a pack from the sync folder.
    const known = learner();
    if (to.page === 'question' && from.page === 'sheet' && known && ready && !nextOn() && !starting && !questionNow(known)) signal({ type: 'leave' });
  }

  function act(intent: Intent) {
    if (closed) return;
    if (intent.type === 'look') return look(intent);
    if (intent.type === 'at') return arrive(intent);
    if (intent.type === 'retry') {
      const way = again;
      again = null;
      return way ? way() : backend ? void running()?.retry() : attempt();
    }
    const known = learner();
    if (!known || settings?.act(intent, known)) return;
    if (at.page !== 'question' && (intent.type === 'pass' || intent.type === 'back' || intent.type === 'flag')) return;
    switch (intent.type) {
      case 'start': return onceMore(known) || void start();
      case 'start-in': {
        const level = levelNow(), other = choiceOf(known).program !== intent.program || (!!level && level.plan.program !== intent.program);
        if (other) keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, { program: intent.program, skills: [] });
        return void start(other);
      }
      case 'length': return void setLength(intent.length);
      case 'pass': return actions.pass?.();
      case 'back': return actions.back?.(intent.move, intent.by);
      case 'strikeout': strikeMode.set(intent.on); return publish();
      case 'flag': return flag(intent);
      case 'placement': return void placement(intent.program);
      case 'practise':
        keepChoice(backend!.choice ?? OWN_NOTE, known.lines, known.now, choiceFor(known, intent.program, intent.skills));
        // At once: as Start does after a choice, which ends the set that finds the level too.
        if (intent.now) return void start(true);
        // Something else is chosen, which ends it, unless it holds what was entered: then it goes on at Start.
        if (placing && !entered(backend!.sets!)) {
          placing = false;
          void backend!.sets!.end();
        }
        return void prepare();
      case 'drill': return void beginOwn((now, sets) => drill(now, sets, intent.skill));
      case 'focus': {
        const { skill, minutes } = intent;
        return void beginOwn((now, sets) => minutes === null ? focusOn(sets, skill) : focus(now, sets, backend!.pack, skill, minutes));
      }
      case 'clock': return void backend!.sets?.showClock(intent.shown).then(publish);
      case 'program': return void savePrefs({ type: 'prefs', programs: { [intent.program]: { on: intent.on } } });
      case 'exam': return void savePrefs({ type: 'prefs', programs: { [intent.program]: { exam: intent.date } } });
      case 'begin': return void begin(intent);
    }
  }

  /** What the phone said before the backend was open: where it is and how it looks act at once, the rest waits. */
  const waiting: Intent[] = [];
  function receive(message: string) {
    const intent = readIntent(message);
    if (!intent) return;
    if (intent.type === 'restored') restored = !looked;
    else if (backend || intent.type === 'look' || intent.type === 'at' || intent.type === 'retry') act(intent);
    else waiting.push(intent);
  }

  function attempt() {
    open().then(opened => {
      if (closed) return;
      backend = opened;
      awake();
      const changed = () => { version += 1; publish(); };
      unsubscribe.push(opened.log.subscribe(changed));
      if (opened.bank) unsubscribe.push(opened.bank.subscribe(changed));
      if (opened.sync) unsubscribe.push(opened.sync.subscribe(publish));
      if (opened.packs) unsubscribe.push(opened.packs.subscribe(publish));
      settings = createSettings({
        sync: opened.sync ?? null, packs: opened.packs ?? null, dev: () => opened.log.dev, stored: () => opened.log.stored(), version: appVersion, publish, save: savePrefs,
      });
      settings.arrive(at.page);
      if (opened.next) unsubscribe.push(opened.next.up.sets.subscribe(publish));
      if (opened.sets) unsubscribe.push(opened.sets.subscribe(() => {
        const view = opened.sets!.view();
        if (view.phase === 'ended') {
          if (view.saved === 'saved') notes.drop(view.plan.set);
          if (view.saved === 'failed' && visit?.sets === opened.sets) {
            fail('save', () => { void opened.sets!.retry(); });
            return publish();
          }
        }
        // An answer in a set of its own may be to the question of Next up that waits under it: Next up looks again, so
        // that the card names what Start opens before Practice is seen again.
        if (view.phase === 'checked' && view.saved === 'saved' && nextOn() && (placing || apart()) && looksAfter !== view.pick.item) {
          looksAfter = view.pick.item;
          const known = learner();
          if (known) void openNext(known).then(() => { clock(); publish(); }, () => {});
        }
        if (placing) {
          if (!starting && !beginning) endPlacement();
          return publish();
        }
        // A set of so many minutes is over, or one of a skill's page.
        if (view.phase === 'ended' && view.saved === 'saved' && view.plan.set !== summed?.set && (visit?.sets === opened.sets || !nextOn() || view.plan.mode !== 'quick')) ended(learner(), view);
        publish();
      }));
      void prepare().then(() => { for (const intent of waiting.splice(0)) act(intent); });
    }, () => fail('open', attempt));
  }

  /** The bar with "Try again" goes after some seconds, and a page whose end could not be kept stands still until it is. */
  function keepEnd() {
    const view = visit?.sets.view();
    if (at.page === 'question' && view?.phase === 'ended' && view.saved === 'failed') void visit!.sets.retry();
  }
  // The document is inert then: a tap on it comes here.
  document.addEventListener('click', keepEnd);
  window.phoneEngine = { receive };
  function visibilityChanged() {
    clock();
    publish();
    if (!document.hidden) keepEnd();
    // Seen again on Practice: after half a day the set that was left is over, and Practice names what Start begins now.
    if (!document.hidden && at.page === 'practice' && ready) void prepare();
  }
  document.addEventListener('visibilitychange', visibilityChanged);
  for (const message of JSON.parse(shell.hello()) as string[]) receive(message);
  attempt();
  // The fonts of the questions, once the first page is drawn, which they would hold up, and before a question is opened.
  const fontsFrame = requestAnimationFrame(() => setTimeout(() => {
    if (closed) return;
    for (const family of ['Noto Serif', 'Noto Sans Math', 'Roboto Mono']) document.fonts.load(`16px "${family}"`).catch(() => {});
  }));

  return () => {
    if (closed) return;
    closed = true;
    if (leaving) clearTimeout(leaving);
    clearTimeout(departed);
    cancelAnimationFrame(fontsFrame);
    letGo?.();
    for (const stop of unsubscribe) stop();
    document.removeEventListener('click', keepEnd);
    document.removeEventListener('visibilitychange', visibilityChanged);
    for (const type of inputEvents) element.removeEventListener(type, refuse, true);
    if (window.phoneEngine?.receive === receive) delete window.phoneEngine;
    render(null, element);
  };
}
