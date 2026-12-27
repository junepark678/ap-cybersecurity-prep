// One set, from start to end: what is on screen, what has been saved and how long the learner has been at it
// (ADR 0010 sections 2.5, 3.6, 3.8 and 3.9). No DOM and no clock of its own. Grading is the caller's.
import type { PrivateStore } from '../native/types';
import { draftFile, type Draft } from './draft';
import { findItem, nextPick } from './picker';
import type {
  AnswerEvent, Difficulty, DoneAnswer, EventLog, FoldLearner, LearnerState, Line, NewEvent, OpenSet, Pick, SetPlan, TrainerIndex
} from './types';

/** How long after the last sign of life an interrupted set is offered again. */
const RESUME_MS = 12 * 60 * 60 * 1000;
/** The most one step of the clock adds, so that a lid closed with no `hidden` event is not time at work. */
const STEP_MS = 5 * 60 * 1000;
/** How long what was decided ahead holds, so that a page left open over night asks for what is due in the morning. */
const AHEAD_MS = 60 * 60 * 1000;
/** Records that have no say in which question comes. */
const SILENT = new Set(['device', 'set_start', 'set_end', 'sheet']);
const telling = (lines: readonly Line[]): Line[] => lines.filter(({ type }) => !SILENT.has(type));
/** How much counted time a killed app may lose, while someone reads the clock. */
const KEEP_MS = 10_000;
/** A set never ends on time before this many questions, so that a slow first one does not make a set of one. */
const LEAST = 2;

export interface SetDeps {
  log: EventLog; store: PrivateStore; fold: FoldLearner;
  /** Read at each use: dropped packs change it while the app runs. */
  index: TrainerIndex;
  /**
   * True once the sync folder has been looked into for dropped packs; false when the wait for that ran out, or the
   * folder cannot be read. None where there is no such folder.
   */
  packsArrive?: () => Promise<boolean>;
  /** Epoch milliseconds, whole. */
  clock: () => number;
  /** That many random bytes as lower-case hex. */
  random: (bytes: number) => string;
}
export interface Answer { kind: AnswerEvent['kind']; given: string; ok: boolean }
export type Saved = 'saving' | 'saved' | 'failed';
export type EndReason = 'done' | 'time' | 'left';
/**
 * What a set begins with, in place of what the picker would find: a focus sheet to read, or a question to ask. `more`
 * names a skill whose further worked examples are offered when no question is left. It comes after all others.
 */
export type Step = { read: string } | { ask: string; skill: string } | { more: string };
/** What a set goes on to, and its own steps that are left then. */
interface Following { next: Pick | { read: string } | { more: string[] } | null; left: Step[] | null }
/** What was decided, from what, and the learner as they were then. */
interface Decision { of: string; index: TrainerIndex; lines: readonly Line[]; at: number; state: LearnerState; found: Following }
export type SetView =
  | { phase: 'idle' }
  /** The focus sheet of `skill` is open. `next` goes on: to that many quick checks, and `more` is whether another sheet follows them. */
  | { phase: 'reading'; plan: SetPlan; skill: string; checks: number; more: boolean }
  | { phase: 'question'; plan: SetPlan; pick: Pick; n: number; text: string }
  /** `last`: `next` will end the set, because the time is up or nothing is left to ask. */
  | { phase: 'checked'; plan: SetPlan; pick: Pick; n: number; given: string | null; ok: boolean; saved: Saved; last: boolean }
  /** No question is left in a focus session, and its time is not up: these skills have worked examples to go on with. `end` ends it. */
  | { phase: 'spare'; plan: SetPlan; skills: string[] }
  /** The time of a focus session is up and there is more to ask: `extend` goes on, `end` ends it. The clock stands. */
  | { phase: 'timeup'; plan: SetPlan; answers: readonly DoneAnswer[] }
  | { phase: 'ended'; plan: SetPlan; reason: EndReason; answers: readonly DoneAnswer[]; ms: number; saved: Saved };

/**
 * What comes in the set of `plan`. `pick` is the question. It is null when the sheet of `skill` is read first.
 */
export interface Coming { plan: SetPlan; skill: string; pick: Pick | null }

/**
 * `own`: it asks only the questions it was begun with, as the quick checks of a sheet do. `coming`: what `resume` will
 * show, null when that is no question and no sheet.
 */
export type Resumable = OpenSet & { own: boolean; coming: Coming | null };

export interface SetController {
  view(): SetView;
  subscribe(listener: () => void): () => void;
  /**
   * What comes next, decided now: with a choice, the first question of the set that `start(choice)` would begin; without
   * one, what `next` goes on to once the answer on screen is saved. Null when nothing does. `start` and `next` ask just
   * this, unless an answer, a flag, the goals or the questions have changed in between. It writes nothing.
   */
  ahead(choice?: Omit<SetPlan, 'set'>): Coming | null;
  /** The set this device can continue. One left alone for over 12 hours is closed as `left` instead. */
  resumable(): Promise<Resumable | null>;
  /**
   * False, changing nothing, when there is nothing to ask or an answer is still unsaved. A set with `steps` begins with
   * them. After the last one a focus session goes on with what the picker finds, and any other set is done.
   */
  start(choice: Omit<SetPlan, 'set'>, steps?: readonly Step[]): Promise<boolean>;
  /**
   * Puts the interrupted question back with what was typed. False when there is nothing to continue, and, with nothing
   * changed, when the question is from a dropped pack that is not here: `lacksPack` then says so.
   */
  resume(): Promise<boolean>;
  /** Whether `resume` left the set as it was for want of a pack, which still has not come. */
  lacksPack(): boolean;
  type(text: string): Promise<void>;
  check(answer: Answer): Promise<void>;
  dontKnow(kind: AnswerEvent['kind']): Promise<void>;
  next(): Promise<void>;
  end(): Promise<void>;
  /** Goes on with a focus session whose time was up, for that many minutes from now. */
  extend(minutes: number): Promise<void>;
  /** Active time so far, and the time the set is to take, in milliseconds. Whoever shows a clock calls it every second. */
  time(): { ms: number; limit: number };
  /** Whether the learner wants to see the clock. It is kept with the set, and holds for the next one of the same visit. */
  clockShown(): boolean;
  showClock(shown: boolean): Promise<void>;
  /** "Try again" for whatever could not be saved. */
  retry(): Promise<void>;
  setHidden(hidden: boolean): Promise<void>;
}

/** The draft of section 3.6 with the time counted so far, which a restart has no other way to know. */
type SetDraft = Draft & {
  elapsed: number; spent: number; at: number;
  /** Not in the drafts of an older version. */
  limit?: number; steps?: Step[] | null; clock?: boolean;
  /** With no question on screen: the skill whose sheet is, or null when the set asks whether to go on. */
  reading?: string | null;
};

export function createSetController(deps: SetDeps): SetController {
  const { log, store, fold, clock, random } = deps;
  const drafts = draftFile(store);
  const listeners = new Set<() => void>();
  let view: SetView = { phase: 'idle' };
  let done: DoneAnswer[] = [];
  /** Active time of the set and of the open question, counted up to `at`. */
  let elapsed = 0, spent = 0, at = clock(), hidden = false, hiddenAt = 0;
  /** The record on screen that is not saved yet. Trying again appends the same object (section 3.6). */
  let pending: NewEvent | null = null;
  /** The learner as folded when the question on screen was chosen. */
  let known: LearnerState;
  /** The level of the question on screen, kept so that it can be answered after its pack is gone. */
  let level: Difficulty | undefined;
  /** The dropped question that `resume` could not find. */
  let lacking: { skill: string; item: string } | null = null;
  const lacksPack = (): boolean => !!lacking && !findItem(deps.index, lacking.skill, lacking.item);
  /** Whether the time was up when the answer on screen was checked. */
  let over = false;
  /** The time the set is to take, which `extend` moves. */
  let limit = 0;
  let clockOn = true;
  /** What is left of the steps the set began with, without the one on screen. Null for a set that has none. */
  let steps: Step[] | null = null;
  /** `elapsed` as the draft last had it. */
  let kept = 0;
  /** Counts up with every change that makes a draft write still waiting its turn pointless. */
  let latest = 0;
  /** What was decided last. */
  let decided: Decision | null = null;
  /** The id the next set will have. The picker goes by it. */
  let setId: string | null = null;
  const nextSet = (): string => setId ??= random(16);
  let tail: Promise<unknown> = Promise.resolve();

  /** One call at a time, so that a second tap finds the state the first one left. */
  const queued = <T>(work: () => Promise<T>): Promise<T> => {
    const run = tail.then(work);
    tail = run.catch(() => undefined);
    return run;
  };
  const show = (next: SetView): void => {
    view = next;
    for (const listener of listeners) listener();
  };
  const running = () => view.phase === 'idle' || view.phase === 'ended' ? null : view;
  /** Names the question on screen, which an answer given now is meant for. */
  const facing = (): string | null => view.phase === 'question' ? `${view.plan.set} ${view.n} ${view.pick.item}` : null;
  const unsaved = (): boolean => view.phase === 'checked' && view.saved !== 'saved';
  const tick = (): void => {
    const now = clock();
    if (!hidden && running() && view.phase !== 'timeup') {
      const passed = Math.min(STEP_MS, Math.max(0, now - at));
      elapsed += passed;
      if (view.phase === 'question') spent += passed;
    }
    at = now;
  };
  const stepsOnly = (plan: SetPlan, own: Step[] | null): boolean => own !== null && plan.mode !== 'focus';
  const timeUp = (plan: SetPlan, answered: number): boolean =>
    plan.mode !== 'placement' && !stepsOnly(plan, steps) && answered >= LEAST && elapsed >= limit;

  /** The draft is a convenience: without it a restart loses the typed text, and no answer. So a failure is let pass. */
  async function saveDraft(given?: string): Promise<void> {
    const now = running();
    if (!now) return;
    tick();
    kept = elapsed;
    const rest = { set: now.plan.set, elapsed, spent, at: clock(), limit, steps, clock: clockOn };
    const text = given ?? (now.phase === 'question' ? now.text : now.phase === 'checked' ? now.given : null);
    const draft: SetDraft = now.phase === 'question' || now.phase === 'checked' ? { ...rest, ...now.pick, given: text || null }
      : { ...rest, item: null, given: null, reading: now.phase === 'reading' ? now.skill : null };
    try { await drafts.save(draft); } catch { /* see above */ }
  }
  async function draftOf(set: string): Promise<SetDraft | null> {
    try {
      const draft = await drafts.peek() as SetDraft | null;
      return draft?.set === set && [draft.elapsed, draft.spent, draft.at].every(Number.isFinite) ? draft : null;
    } catch {
      return null;
    }
  }

  /** Active time of a set that is not in memory: what the draft counted, or at least what its answers took. */
  function storedMs(set: string, draft: SetDraft | null): number {
    let answers = 0;
    for (const line of log.lines()) {
      if (line.type !== 'answer' || !line.raw.includes(set)) continue;
      const record = JSON.parse(line.raw) as AnswerEvent;
      if (record.set === set) answers += record.ms;
    }
    return Math.max(draft?.elapsed ?? 0, answers);
  }

  const ownOpen = (): OpenSet | undefined => fold(log.lines(), deps.index).openSets.get(log.dev);
  async function leave(set: string, ms: number): Promise<void> {
    await log.append({ type: 'set_end', set, reason: 'left', ms });
  }
  /**
   * The question that was on screen, to be put back. Null when it is flagged or gone from the bank, and when it already has
   * an answer: such a draft is dropped (section 3.6) and only its time counts.
   */
  const leftOpen = (draft: SetDraft | null, answered: readonly DoneAnswer[]): Pick | null => {
    if (!draft || draft.item === null || answered.some(answer => answer.item === draft.item)) return null;
    const { item: id, skill, why } = draft;
    const item = fold(log.lines(), deps.index).flagged.has(id) ? undefined : findItem(deps.index, skill, id);
    return item ? { item: item.item, rev: item.rev, skill, why } : null;
  };
  async function openSet(): Promise<{ open: OpenSet; draft: SetDraft | null } | null> {
    const open = ownOpen();
    // With no set left to continue, nothing is left waiting for a pack.
    if (!open) { lacking = null; return null; }
    const draft = await draftOf(open.plan.set);
    if (clock() - Math.max(open.lastT, draft?.at ?? 0) <= RESUME_MS) return { open, draft };
    lacking = null;
    // Where the record cannot be written, the set stays open and the next call tries again.
    await leave(open.plan.set, storedMs(open.plan.set, draft)).catch(() => undefined);
    return null;
  }

  async function save(): Promise<void> {
    const event = pending, now = view;
    if (!event || (now.phase !== 'checked' && now.phase !== 'ended')) return;
    show({ ...now, saved: 'saving' });
    try {
      await log.append(event);
    } catch {
      show({ ...now, saved: 'failed' });
      return;
    }
    pending = null;
    if (event.type === 'answer') done.push({ item: event.item, skill: event.skill, d: event.d, ok: event.ok, why: event.why });
    tick();
    show({ ...now, saved: 'saved' });
  }

  async function finish(plan: SetPlan, reason: EndReason): Promise<void> {
    tick();
    pending = { type: 'set_end', set: plan.set, reason, ms: elapsed };
    show({ phase: 'ended', plan, reason, answers: done, ms: elapsed, saved: 'saving' });
    await save();
  }

  async function ask(plan: SetPlan, next: Pick, text = '', before = 0): Promise<void> {
    tick();
    spent = before;
    level = findItem(deps.index, next.skill, next.item)?.d;
    show({ phase: 'question', plan, pick: next, n: done.length + 1, text });
    await saveDraft();
  }

  /** The question a step asks, or undefined when it was answered, is flagged or is gone from the bank. */
  const stepItem = (state: LearnerState, { ask: id, skill }: { ask: string; skill: string }, answered: readonly DoneAnswer[]) =>
    state.flagged.has(id) || answered.some(answer => answer.item === id) ? undefined : findItem(deps.index, skill, id);

  /** What follows `answered`, and the steps left after it: first the set's own steps, then the picker, then the worked examples. */
  function following(state: LearnerState, plan: SetPlan, answered: readonly DoneAnswer[], own: Step[] | null): Following {
    const left = [...own ?? []];
    for (let step = left[0]; step && !('more' in step); step = left[0]) {
      left.shift();
      if ('read' in step) return { next: step, left };
      const item = stepItem(state, step, answered);
      if (item) return { next: { item: item.item, rev: item.rev, skill: step.skill, why: 'chosen' }, left };
    }
    const more = left.flatMap(step => 'more' in step ? [step.more] : []);
    const pick = stepsOnly(plan, own) ? null : nextPick(state, deps.index, plan, answered, clock());
    return { next: pick ?? (more.length ? { more } : null), left: own && left };
  }

  /**
   * Decides what the set of `plan` goes on to after `answered`, for the page before it and for the set itself. A decision
   * stands until something it was made from has changed; time alone does not count, except where one is made ahead anew.
   */
  function decide(plan: SetPlan, answered: readonly DoneAnswer[], own: Step[] | null, anew = false): Decision {
    const of = JSON.stringify([plan.set, plan.mode, plan.program, plan.skills, answered.length, own]);
    const lines = log.lines(), { index } = deps;
    if (decided && decided.of === of && decided.index === index && !(anew && Math.abs(clock() - decided.at) >= AHEAD_MS)) {
      if (decided.lines === lines) return decided;
      const before = telling(decided.lines), now = telling(lines);
      if (before.length === now.length && before.every((line, i) => line === now[i])) return decided;
    }
    const state = fold(lines, index);
    return decided = { of, index, lines, at: clock(), state, found: following(state, plan, answered, own) };
  }
  function coming(plan: SetPlan, answered: readonly DoneAnswer[], own: Step[] | null): Coming | null {
    const { next } = decide(plan, answered, own, true).found;
    return !next || 'more' in next ? null : 'read' in next ? { plan, skill: next.read, pick: null } : { plan, skill: next.skill, pick: next };
  }

  async function read(plan: SetPlan, skill: string): Promise<void> {
    tick();
    const own = steps ?? [], sheet = own.findIndex(step => 'read' in step);
    const checks = (sheet < 0 ? own : own.slice(0, sheet)).filter(step => 'ask' in step && stepItem(known, step, done)).length;
    show({ phase: 'reading', plan, skill, checks, more: sheet >= 0 });
    await saveDraft();
  }

  /** Shows what comes next, with the learner read afresh. The caller has judged the time. */
  async function advance(plan: SetPlan): Promise<void> {
    const { state, found: { next, left } } = decide(plan, done, steps);
    known = state;
    steps = left;
    if (!next) return finish(plan, 'done');
    if ('more' in next) {
      tick();
      show({ phase: 'spare', plan, skills: next.more });
      return saveDraft();
    }
    return 'read' in next ? read(plan, next.read) : ask(plan, next);
  }

  /** The time is up. Only a focus session leaves it to the learner whether to stop. */
  async function halt(plan: SetPlan): Promise<void> {
    // Also when it is reached from a draft: whatever ends the set now, its time was up.
    over = true;
    if (plan.mode !== 'focus') return finish(plan, 'time');
    tick();
    show({ phase: 'timeup', plan, answers: done });
    await saveDraft();
  }

  /** `of`: the question that was on screen when the answer was given, as `facing` names it. */
  async function answer(of: string | null, kind: AnswerEvent['kind'], given: string | null, ok: boolean): Promise<void> {
    // Another set may have begun while the answer waited its turn. Its question gets none that was graded against the one before.
    if (view.phase !== 'question' || facing() !== of) return;
    const { plan, pick: asked, n } = view;
    const d = level;
    if (!d) return;
    // Not awaited: a slow disk must not hold back the verdict. The draft file writes in the order asked.
    void saveDraft(given ?? undefined);
    tick();
    pending = {
      type: 'answer', set: plan.set, n, item: asked.item, rev: asked.rev, skill: asked.skill, d, kind, given, ok,
      ms: spent, why: asked.why
    };
    // Both judged now and not again, so that `next` does what the screen said it would.
    over = timeUp(plan, n);
    const answered = { item: asked.item, skill: asked.skill, d, ok, why: asked.why };
    const { next } = following(known, plan, [...done, answered], steps);
    const last = !next || (over && (plan.mode !== 'focus' || 'more' in next));
    show({ phase: 'checked', plan, pick: asked, n, given, ok, saved: 'saving', last });
    await save();
  }

  return {
    view: () => view,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },

    ahead(choice) {
      if (choice) return coming({ set: nextSet(), ...choice }, [], null);
      return view.phase === 'checked' && !unsaved() && !view.last && !over ? coming(view.plan, done, steps) : null;
    },

    // A set on screen is not one to close, however long it has been open. One out of sight is, also in an app that kept running.
    resumable: () => queued(async () => {
      const seen = running();
      if (seen && hidden && clock() - hiddenAt > RESUME_MS && !unsaved()) await finish(seen.plan, 'left');
      const now = running();
      const kept = now ? null : await openSet();
      const open = now ? ownOpen() : kept?.open;
      if (!open) return null;
      const { plan, done: answered } = open, left = now ? steps : kept?.draft?.steps ?? null;
      const pick = !now ? leftOpen(kept?.draft ?? null, answered) : now.phase === 'question' ? now.pick : null;
      const sheet = !now ? kept?.draft?.reading : now.phase === 'reading' ? now.skill : null;
      return {
        ...open, own: stepsOnly(plan, left),
        coming: pick ? { plan, skill: pick.skill, pick } : sheet ? { plan, skill: sheet, pick: null } : coming(plan, answered, left)
      };
    }),

    start: (choice, own) => queued(async () => {
      if (unsaved()) return false;
      const plan: SetPlan = { set: nextSet(), ...choice };
      const { state, found: { next: first, left: rest } } = decide(plan, [], own ? [...own] : null);
      if (!first || 'more' in first) return false;
      setId = null;
      lacking = null;
      known = state;
      // This device's open set, whether it is on screen or was left behind, ends here.
      tick();
      const current = running(), left = ownOpen();
      if (current) await leave(current.plan.set, elapsed);
      else if (left) await leave(left.plan.set, storedMs(left.plan.set, await draftOf(left.plan.set)));
      // Closed now, so nothing of it stays on screen even if the new set cannot be written.
      pending = null;
      done = [];
      elapsed = 0;
      limit = plan.minutes * 60_000;
      steps = rest;
      // The screen of an earlier set may have left `hidden` behind: time away from this set counts from here.
      hiddenAt = clock();
      show({ phase: 'idle' });
      await log.append({ type: 'set_start', ...plan });
      await ('read' in first ? read(plan, first.read) : ask(plan, first));
      return true;
    }),

    resume: () => queued(async () => {
      // "Try again" elsewhere may have saved what is still shown as not saved. Appending it again finds that out (C4),
      // and what is still not saved is tried once more, as before a new set.
      if (view.phase === 'checked' && view.saved === 'failed') await save();
      if (running()) return true;
      const found = await openSet();
      if (!found) return false;
      const { open: { plan, done: answered }, draft } = found;
      // A dropped pack arrives with the first look into the sync folder, which may not have been taken yet. Going on
      // without it would replace the question and the typed text, or end a set that only packs have questions for.
      if (draft?.item?.startsWith('x-')) {
        const { skill, item } = draft;
        const here = () => !!findItem(deps.index, skill, item);
        const looked = here() || !!await deps.packsArrive?.();
        // Gone from the folder with its answer already in the log, there is nothing of it to put back: the set goes on.
        lacking = here() || (looked && answered.some(answer => answer.item === item)) ? null : { skill, item };
        if (lacking) return false;
      }
      pending = null;
      done = [...answered];
      // `openSet` has judged the time before now. It does not count a second time when the screen comes.
      hiddenAt = clock();
      elapsed = storedMs(plan.set, draft);
      limit = draft?.limit ?? plan.minutes * 60_000;
      steps = draft?.steps ?? null;
      clockOn = draft?.clock ?? clockOn;
      known = fold(log.lines(), deps.index);
      if (draft?.item === null && draft.reading) {
        await read(plan, draft.reading);
        return true;
      }
      const left = leftOpen(draft, done);
      if (draft && left) {
        // What was entered was meant for the options as they stood. A newer version of the question may mean another thing by them.
        const same = draft.item !== null && draft.rev === left.rev;
        await ask(plan, left, same ? draft.given ?? '' : '', draft.spent);
        return true;
      }
      if (timeUp(plan, done.length)) await halt(plan);
      else await advance(plan);
      return running() !== null;
    }),

    lacksPack,

    // The text is on screen at once. Its draft is written in turn, unless a newer one has replaced it by then.
    type(text) {
      if (view.phase !== 'question') return Promise.resolve();
      tick();
      show({ ...view, text });
      const mine = ++latest;
      return queued(async () => {
        if (mine === latest && view.phase === 'question') await saveDraft();
      });
    },

    check({ kind, given, ok }) {
      // The log takes 1 to 64 characters; anything else could never be saved.
      if (given.length < 1 || given.length > 64) return Promise.resolve();
      latest++;
      const of = facing();
      return queued(() => answer(of, kind, given, ok));
    },
    dontKnow(kind) {
      latest++;
      const of = facing();
      return queued(() => answer(of, kind, null, false));
    },

    next: () => queued(async () => {
      if ((view.phase !== 'checked' && view.phase !== 'reading') || unsaved()) return;
      tick();
      const { plan } = view;
      // With the answers it already has, a sheet read past the time asks first too.
      if (view.phase === 'reading') over = timeUp(plan, done.length);
      else if (view.last) return finish(plan, over ? 'time' : 'done');
      await (over ? halt(plan) : advance(plan));
    }),

    end: () => queued(async () => {
      const now = running();
      if (!now || unsaved()) return;
      tick();
      const ends = now.phase === 'timeup' || now.phase === 'spare' || (now.phase === 'checked' && now.last);
      await finish(now.plan, !ends ? 'left' : over ? 'time' : 'done');
    }),

    extend: minutes => queued(async () => {
      if (view.phase !== 'timeup') return;
      over = false;
      limit = elapsed + minutes * 60_000;
      await advance(view.plan);
    }),
    time() {
      tick();
      if (running() && elapsed - kept >= KEEP_MS) {
        kept = elapsed;
        void queued(() => saveDraft());
      }
      return { ms: elapsed, limit };
    },

    clockShown: () => clockOn,
    showClock(shown) {
      clockOn = shown;
      return queued(() => saveDraft());
    },

    retry: () => queued(async () => {
      if ((view.phase === 'checked' || view.phase === 'ended') && view.saved === 'failed') await save();
    }),

    setHidden(value) {
      tick();
      const away = hidden && !value ? clock() - hiddenAt : 0;
      if (value && !hidden) hiddenAt = clock();
      hidden = value;
      if (value) latest++;
      return queued(async () => {
        const now = running();
        if (now && away > RESUME_MS && !unsaved()) await finish(now.plan, 'left');
        else if (value) await saveDraft();
      });
    }
  };
}
