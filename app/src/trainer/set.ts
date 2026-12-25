// One set, from start to end: what is on screen, what has been saved and how long the learner has been at it
// (ADR 0010 sections 2.5, 3.6, 3.8 and 3.9). No DOM and no clock of its own. Grading is the caller's.
import type { PrivateStore } from '../native/types';
import { draftFile, type Draft } from './draft';
import { findItem, nextPick } from './picker';
import type {
  AnswerEvent, DoneAnswer, EventLog, FoldLearner, LearnerState, NewEvent, OpenSet, Pick, SetPlan, TrainerIndex
} from './types';

/** How long after the last sign of life an interrupted set is offered again. */
const RESUME_MS = 12 * 60 * 60 * 1000;
/** The most one step of the clock adds, so that a lid closed with no `hidden` event is not time at work. */
const STEP_MS = 5 * 60 * 1000;
/** A set never ends on time before this many questions, so that a slow first one does not make a set of one. */
const LEAST = 2;

export interface SetDeps {
  log: EventLog; store: PrivateStore; index: TrainerIndex; fold: FoldLearner;
  /** Epoch milliseconds, whole. */
  clock: () => number;
  /** That many random bytes as lower-case hex. */
  random: (bytes: number) => string;
}
export interface Answer { kind: AnswerEvent['kind']; given: string; ok: boolean }
export type Saved = 'saving' | 'saved' | 'failed';
export type EndReason = 'done' | 'time' | 'left';
export type SetView =
  | { phase: 'idle' }
  | { phase: 'question'; plan: SetPlan; pick: Pick; n: number; text: string }
  /** `last`: `next` will end the set, because the time is up or nothing is left to ask. */
  | { phase: 'checked'; plan: SetPlan; pick: Pick; n: number; given: string | null; ok: boolean; saved: Saved; last: boolean }
  | { phase: 'ended'; plan: SetPlan; reason: EndReason; answers: readonly DoneAnswer[]; ms: number; saved: Saved };

export interface SetController {
  view(): SetView;
  subscribe(listener: () => void): () => void;
  /** The set this device can continue. One left alone for over 12 hours is closed as `left` instead. */
  resumable(): Promise<OpenSet | null>;
  /** False, changing nothing, when there is nothing to ask or an answer is still unsaved. */
  start(choice: Omit<SetPlan, 'set'>): Promise<boolean>;
  /** Puts the interrupted question back with what was typed. False when there is nothing to continue. */
  resume(): Promise<boolean>;
  type(text: string): Promise<void>;
  check(answer: Answer): Promise<void>;
  dontKnow(kind: AnswerEvent['kind']): Promise<void>;
  next(): Promise<void>;
  end(): Promise<void>;
  /** "Try again" for whatever could not be saved. */
  retry(): Promise<void>;
  setHidden(hidden: boolean): Promise<void>;
}

/** The draft of section 3.6 with the time counted so far, which a restart has no other way to know. */
interface SetDraft extends Draft { elapsed: number; spent: number; at: number }

export function createSetController({ log, store, index, fold, clock, random }: SetDeps): SetController {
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
  /** Whether the time was up when the answer on screen was checked. */
  let over = false;
  /** Counts up with every change that makes a draft write still waiting its turn pointless. */
  let latest = 0;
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
  const running = () => view.phase === 'question' || view.phase === 'checked' ? view : null;
  const unsaved = (): boolean => view.phase === 'checked' && view.saved !== 'saved';
  const tick = (): void => {
    const now = clock();
    if (!hidden && running()) {
      const passed = Math.min(STEP_MS, Math.max(0, now - at));
      elapsed += passed;
      if (view.phase === 'question') spent += passed;
    }
    at = now;
  };
  const timeUp = (plan: SetPlan, answered: number): boolean =>
    plan.mode !== 'placement' && answered >= LEAST && elapsed >= plan.minutes * 60_000;

  /** The draft is a convenience: without it a restart loses the typed text, and no answer. So a failure is let pass. */
  async function saveDraft(given?: string): Promise<void> {
    const now = running();
    if (!now) return;
    tick();
    const text = given ?? (now.phase === 'question' ? now.text : now.given ?? '');
    const draft: SetDraft = { set: now.plan.set, ...now.pick, given: text || null, elapsed, spent, at: clock() };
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
      if (line.type !== 'answer') continue;
      const record = JSON.parse(line.raw) as AnswerEvent;
      if (record.set === set) answers += record.ms;
    }
    return Math.max(draft?.elapsed ?? 0, answers);
  }

  const ownOpen = (): OpenSet | undefined => fold(log.lines(), index).openSets.get(log.dev);
  async function leave(set: string, ms: number): Promise<void> {
    await log.append({ type: 'set_end', set, reason: 'left', ms });
  }
  async function openSet(): Promise<{ open: OpenSet; draft: SetDraft | null } | null> {
    const open = ownOpen();
    if (!open) return null;
    const draft = await draftOf(open.plan.set);
    if (clock() - Math.max(open.lastT, draft?.at ?? 0) <= RESUME_MS) return { open, draft };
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
    show({ phase: 'question', plan, pick: next, n: done.length + 1, text });
    await saveDraft();
  }

  /** The question to follow `answered`, with the learner read afresh. */
  function choose(plan: SetPlan, answered: readonly DoneAnswer[]): Pick | null {
    known = fold(log.lines(), index);
    return nextPick(known, index, plan, answered, clock());
  }

  /** Asks what comes next. The caller has judged the time. */
  async function advance(plan: SetPlan): Promise<void> {
    const next = choose(plan, done);
    return next ? ask(plan, next) : finish(plan, 'done');
  }

  async function answer(kind: AnswerEvent['kind'], given: string | null, ok: boolean): Promise<void> {
    if (view.phase !== 'question') return;
    const { plan, pick: asked, n } = view;
    const item = findItem(index, asked.skill, asked.item);
    if (!item) return;
    // Not awaited: a slow disk must not hold back the verdict. The draft file writes in the order asked.
    void saveDraft(given ?? undefined);
    tick();
    pending = {
      type: 'answer', set: plan.set, n, item: asked.item, rev: asked.rev, skill: asked.skill, d: item.d, kind, given, ok,
      ms: spent, why: asked.why
    };
    // Both judged now and not again, so that `next` does what the screen said it would.
    over = timeUp(plan, n);
    const answered = { item: asked.item, skill: asked.skill, d: item.d, ok, why: asked.why };
    const last = over || !nextPick(known, index, plan, [...done, answered], clock());
    show({ phase: 'checked', plan, pick: asked, n, given, ok, saved: 'saving', last });
    await save();
  }

  return {
    view: () => view,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },

    // A set on screen is not one to close, however long it has been open.
    resumable: () => queued(async () => (running() ? ownOpen() : (await openSet())?.open) ?? null),

    start: choice => queued(async () => {
      if (unsaved()) return false;
      const plan: SetPlan = { set: random(16), ...choice };
      const first = choose(plan, []);
      if (!first) return false;
      const state = known;
      // This device's open set, whether it is on screen or was left behind, ends here.
      tick();
      const current = running(), left = state.openSets.get(log.dev);
      if (current) await leave(current.plan.set, elapsed);
      else if (left) await leave(left.plan.set, storedMs(left.plan.set, await draftOf(left.plan.set)));
      // Closed now, so nothing of it stays on screen even if the new set cannot be written.
      pending = null;
      done = [];
      elapsed = 0;
      // The screen of an earlier set may have left `hidden` behind: time away from this set counts from here.
      hiddenAt = clock();
      show({ phase: 'idle' });
      await log.append({ type: 'set_start', ...plan });
      await ask(plan, first);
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
      pending = null;
      done = [...answered];
      // `openSet` has judged the time before now. It does not count a second time when the screen comes.
      hiddenAt = clock();
      elapsed = storedMs(plan.set, draft);
      // A draft whose question already has an answer is dropped (section 3.6); only its time was wanted.
      if (draft && !done.some(a => a.item === draft.item)) {
        known = fold(log.lines(), index);
        const item = known.flagged.has(draft.item) ? undefined : findItem(index, draft.skill, draft.item);
        if (item) {
          const pick = { item: item.item, rev: item.rev, skill: draft.skill, why: draft.why };
          await ask(plan, pick, draft.given ?? '', draft.spent);
          return true;
        }
      }
      if (timeUp(plan, done.length)) await finish(plan, 'time');
      else await advance(plan);
      return running() !== null;
    }),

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
      return queued(() => answer(kind, given, ok));
    },
    dontKnow(kind) {
      latest++;
      return queued(() => answer(kind, null, false));
    },

    next: () => queued(async () => {
      if (view.phase !== 'checked' || unsaved()) return;
      tick();
      if (view.last) await finish(view.plan, over ? 'time' : 'done');
      else await advance(view.plan);
    }),

    end: () => queued(async () => {
      const now = running();
      if (!now || unsaved()) return;
      tick();
      await finish(now.plan, now.phase !== 'checked' || !now.last ? 'left' : over ? 'time' : 'done');
    }),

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
