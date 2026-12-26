// Next up (#674): the same sets, with nobody seeing them. The next question is on screen before its set exists, and the
// set begins with the first thing the learner does. When its time is over the next one follows. The controller in
// `set.ts` still writes every record; this stands before it and says which question is on screen.
import { draftFile, type Draft } from './draft';
import { nextPick, findItem } from './picker';
import { createSetController, type Answer, type SetController, type SetDeps, type SetView } from './set';
import type { AnswerEvent, DoneAnswer, LearnerState, OpenSet, Pick, SetPlan, TrainerIndex } from './types';

/** A set before it has an id: what `SetController.start` takes. */
export type SetChoice = Omit<SetPlan, 'set'>;
/** Keeps one short text on this device, over a restart. */
export interface Note { read(): string | null; write(text: string | null): void }

export interface NextUp {
  /** What the question screen drives while Next up is on. It never shows the end of a set. */
  readonly sets: SetController;
  /** Puts something on screen: what was there, or the first question of `choice`. Whatever is half answered stays. */
  open(choice: SetChoice): Promise<void>;
  /** With an answer on screen and saved: the question that `next` will bring. Null when nothing is left to ask. */
  coming(): Pick | null;
  /** Another question in place of the one on screen, which cannot be shown. */
  pass(): Promise<void>;
  /** Whether a question has been on screen that no set was begun for. */
  waiting(): boolean;
  /** The set that the learner chose elsewhere and left open: a focus session, a placement, the practice of one skill. The first answer here ends it. */
  other(): OpenSet | null;
  /** Next up is switched off. `set`: the open question goes on in the set it belongs to. `failed`: an answer could not be saved and stays on screen. */
  close(): Promise<'set' | 'start' | 'failed'>;
}

type Checked = Extract<SetView, { phase: 'checked' }>;
/** What is on screen in place of the running set's own view. */
type Cover =
  /** A question whose set has not begun. `seen` is how long it has been looked at, up to `since`; `answer` is one that could not be saved. */
  | { kind: 'question'; plan: SetPlan; pick: Pick; text: string; seen: number; since: number | null; answer: Omit<Answer, 'given'> & { given: string | null } | null; saving: boolean }
  /** The feedback that was on screen when the app closed. Its set is open and has not been continued. */
  | { kind: 'feedback'; view: Checked };
interface Coming { of: string; choice: string; pick: Pick | null; plan: SetPlan | null }
/** The draft as the set controller writes it, with the time on the question. */
type TimedDraft = Draft & { spent?: number };

const same = (a: SetChoice, b: SetChoice): boolean =>
  a.program === b.program && a.skills.length === b.skills.length && a.skills.every(skill => b.skills.includes(skill));

/** `engine` is the controller over the same log, for everything that is not Next up. */
export function createNextUp(deps: SetDeps, note: Note): { engine: SetController; nextUp: NextUp } {
  const { log, store, clock, random } = deps;
  const listeners = new Set<() => void>();
  let choice: SetChoice = { mode: 'quick', minutes: 5, program: null, skills: [] };
  let cover: Cover | null = null;
  /** What stays on screen while one question gives way to the next. */
  let held: SetView | null = null;
  let told: Coming | null = null;

  // ---- The controller, made to ask what is on screen already --------------------------------------------------------

  /** While set, the controller finds these alone in the bank. The second is the one just answered, so it picks the first. */
  let only: readonly [Pick, Pick?] | null = null;
  /** The id that the next set gets, and how long its first question has been looked at. */
  let reserved: string | null = null, own = '', behind = 0;
  const bankOf = (...picks: readonly (Pick | undefined)[]): TrainerIndex => {
    const pools: TrainerIndex['pools'] = {};
    for (const pick of picks) {
      const d = pick && findItem(deps.index, pick.skill, pick.item)?.d;
      if (d) (pools[pick.skill] ??= []).push({ id: pick.item, rev: pick.rev, d, s: 0 });
    }
    return { ...deps.index, voids: [], pools };
  };
  /** Flagged while it was on screen, a question still takes its answer. */
  const asking = (state: LearnerState, { item }: Pick): LearnerState => ({ ...state, flagged: new Set([...state.flagged].filter(id => id !== item)) });
  let folded: { lines: unknown; index: TrainerIndex; state: LearnerState } | null = null;
  const learner = (): LearnerState => {
    const lines = log.lines(), { index } = deps;
    if (folded?.lines !== lines || folded.index !== index) folded = { lines, index, state: deps.fold(lines, index) };
    return folded.state;
  };
  const engine = createSetController({
    ...deps,
    get index() { return only ? bankOf(...only) : deps.index; },
    fold: () => only ? asking(learner(), only[0]) : learner(),
    clock: () => clock() - behind,
    random: bytes => {
      own = reserved ?? random(bytes);
      reserved = null;
      return own;
    },
  });
  /** The id that the controller will give the next set. It is `wanted` unless the controller has settled on one already. */
  function nextId(wanted: string | null = null): string {
    reserved = wanted;
    // Asked for what comes, it settles on the id.
    engine.ahead(choice);
    reserved = null;
    return own;
  }
  async function asks<T>(pick: Pick, work: () => Promise<T>, answered?: Pick): Promise<T> {
    only = [pick, answered];
    try { return await work(); } finally { only = null; }
  }

  // ---- The screen ---------------------------------------------------------------------------------------------------

  const running = (view = engine.view()) => view.phase === 'idle' || view.phase === 'ended' ? null : view;
  /** The question a set began with stays the same object, so that the screen keeps what it has drawn. */
  let first: { set: string; pick: Pick } | null = null;
  let last: { from: unknown; view: SetView } | null = null;
  function shown(): SetView {
    if (held) return held;
    const from = cover ?? engine.view();
    if (last?.from === from) return last.view;
    let view: SetView;
    if (cover?.kind === 'feedback') view = cover.view;
    else if (cover) {
      const { plan, pick, text, answer, saving } = cover;
      view = answer ? { phase: 'checked', plan, pick, n: 1, given: answer.given, ok: answer.ok, saved: saving ? 'saving' : 'failed', last: false }
        : { phase: 'question', plan, pick, n: 1, text };
    } else {
      view = engine.view();
      if ((view.phase === 'question' || view.phase === 'checked') && view.n === 1 && view.plan.set === first?.set) view = { ...view, pick: first.pick };
    }
    last = { from, view };
    return view;
  }
  const show = () => { if (!held) for (const listener of [...listeners]) listener(); };
  engine.subscribe(() => { if (!cover) show(); });
  function set(next: Cover | null) {
    cover = next;
    if (next?.kind === 'question') keep(next);
    show();
  }
  const change = (now: Extract<Cover, { kind: 'question' }>, what: Partial<Extract<Cover, { kind: 'question' }>>) => { set({ ...now, ...what }); };
  /** Runs `work` with the screen as it is, and then shows what came of it. */
  async function holding(work: () => Promise<void>): Promise<void> {
    held = shown();
    try { await work(); } finally { held = null; last = null; show(); }
  }

  /** The question on screen is written down, so that a killed app comes back to it. */
  function keep({ plan, pick, text, seen, since }: Extract<Cover, { kind: 'question' }>) {
    note.write(JSON.stringify({ plan, pick, text, seen: seen + (since === null ? 0 : clock() - since), at: clock() }));
  }
  function kept(): { plan: SetPlan; pick: Pick; text: string; seen: number; at: number } | null {
    try {
      const value = JSON.parse(note.read() ?? 'null') as ReturnType<typeof kept>;
      return value && typeof value.plan.set === 'string' && Array.isArray(value.plan.skills) && typeof value.pick.item === 'string'
        && typeof value.text === 'string' && Number.isFinite(value.seen) && Number.isFinite(value.at) ? value : null;
    } catch { return null; }
  }

  // ---- What comes next ----------------------------------------------------------------------------------------------

  let away = false;
  /** Whether the question can still be asked, and `choice` takes it. */
  function askable({ item, rev, skill }: Pick): boolean {
    const { flagged, prefs } = learner(), of = deps.index.skills.find(({ id }) => id === skill);
    return !!of && findItem(deps.index, skill, item)?.rev === rev && !flagged.has(item)
      && (choice.skills.length ? choice.skills.includes(skill) : choice.program ? of.program === choice.program : prefs.programs[of.program].on);
  }
  /** The packs that did not load. Until the next answer the others come first. */
  const passed = new Set<string>();
  const packOf = (skill: string) => deps.index.packs.find(({ skills }) => skills.includes(skill))?.id ?? skill;
  const withoutPassed = (): TrainerIndex => ({ ...deps.index, pools: Object.fromEntries(Object.entries(deps.index.pools).filter(([skill]) => !passed.has(packOf(skill)))) });
  /** The question that a set of `choice` would begin with. `before`: the last answers, whose skills it leaves for a while. */
  function begins(before: readonly DoneAnswer[], wanted?: Pick): { plan: SetPlan; pick: Pick } | null {
    const plan: SetPlan = { set: nextId(), ...choice }, now = clock();
    const from = (index: TrainerIndex) => nextPick(learner(), index, plan, before.slice(-2), now);
    const pick = wanted ?? ((passed.size && from(withoutPassed())) || from(deps.index));
    // As the controller will choose it, with the reason that it will write.
    return pick && { plan, pick: nextPick(asking(learner(), pick), bankOf(pick), plan, [], now) ?? pick };
  }
  function propose(next: { plan: SetPlan; pick: Pick } | null, text = '', seen = 0) {
    if (next) void engine.setHidden(true);
    set(next && { kind: 'question', ...next, text, seen, since: away ? null : clock(), answer: null, saving: false });
    if (!next) note.write(null);
  }
  const doneIn = (plan: SetPlan): readonly DoneAnswer[] => {
    const open = learner().openSets.get(log.dev);
    return open?.plan.set === plan.set ? open.done : [];
  };
  /** What follows the answer on screen, found once for it: neither sync nor the clock changes it under the eye. */
  function upcoming(): Coming | null {
    const now = shown();
    if (now.phase !== 'checked' || now.saved !== 'saved') return null;
    const of = `${now.plan.set} ${now.n}`, wanted = JSON.stringify(choice);
    if (told?.of !== of || told.choice !== wanted) {
      const done = doneIn(now.plan);
      const pick = same(now.plan, choice) && !now.last ? nextPick(learner(), deps.index, now.plan, done, clock()) : null;
      const other = pick ? null : begins(done);
      told = { of, choice: wanted, pick: pick ?? other?.pick ?? null, plan: other?.plan ?? null };
    }
    return told;
  }

  // ---- One change at a time -----------------------------------------------------------------------------------------

  let tail: Promise<unknown> = Promise.resolve();
  const queued = <T>(work: () => Promise<T>): Promise<T> => {
    const run = tail.then(work);
    tail = run.catch(() => undefined);
    return run;
  };

  /** Begins the set of the question on screen, with what was entered. False, and nothing on screen changed, when that cannot be saved. */
  async function begin(): Promise<boolean> {
    const now = cover;
    if (now?.kind !== 'question') return true;
    await engine.retry();
    // The time on this question so far is the new set's, and none of the one that it ends.
    await engine.setHidden(false);
    reserved = now.plan.set;
    behind = now.seen + (now.since === null ? 0 : clock() - now.since);
    const { set: id, ...rest } = now.plan;
    let begun: boolean;
    try {
      begun = await asks(now.pick, () => engine.start(rest));
    } catch {
      begun = false;
    } finally {
      reserved = null;
      behind = 0;
    }
    if (!begun) return false;
    first = { set: id, pick: now.pick };
    // Typing goes on meanwhile.
    for (let text = ''; ;) {
      const wanted = (cover as typeof now).text;
      if (wanted === text) break;
      await engine.type(text = wanted);
    }
    note.write(null);
    set(null);
    return true;
  }
  const give = ({ kind, given, ok }: NonNullable<Extract<Cover, { kind: 'question' }>['answer']>) =>
    given === null ? engine.dontKnow(kind) : engine.check({ kind, given, ok });
  const answer = (what: NonNullable<Extract<Cover, { kind: 'question' }>['answer']>): Promise<void> => queued(async () => {
    if (cover?.kind === 'feedback' || (cover && cover.answer)) return;
    if (await begin()) await give(what);
    else change(cover as Extract<Cover, { kind: 'question' }>, { answer: what });
  });

  /** Whether that set is one that Next up goes on with. Start and Next up begin those of this mode, and nothing else does (`choice.ts`). */
  const ours = (plan: SetPlan): boolean => plan.mode === 'quick';

  /** The feedback on the latest answer of the open set, if that is what was on screen. */
  function feedback({ plan, done }: OpenSet, draft: TimedDraft | null): Checked | null {
    const answered = done[done.length - 1];
    if (!answered || draft?.set !== plan.set || draft.item !== answered.item) return null;
    const lines = log.lines();
    for (let at = lines.length - 1; at >= 0; at -= 1) {
      if (lines[at].type !== 'answer' || !lines[at].raw.includes(plan.set)) continue;
      const { item, rev, skill, why, n, given, ok } = JSON.parse(lines[at].raw) as AnswerEvent;
      return item === answered.item ? { phase: 'checked', plan, pick: { item, rev, skill, why }, n, given, ok, saved: 'saved', last: false } : null;
    }
    return null;
  }

  /** What was on screen when the app closed, or the first question of `choice`. */
  async function restore(): Promise<void> {
    const before = learner().openSets.get(log.dev), note = kept();
    let draft: TimedDraft | null = null;
    try { draft = await draftFile(store).peek(); } catch { /* Nothing was kept. */ }
    const open = await engine.resumable().catch(() => null);
    if (open && ours(open.plan)) {
      const seen = feedback(open, draft);
      if (seen) return set({ kind: 'feedback', view: seen });
      if (await engine.resume()) return turned();
    }
    // Too long ago for its set to go on. The question does.
    if (!open && before && ours(before.plan) && draft?.set === before.plan.set && draft.item !== null && !before.done.some(({ item }) => item === draft.item)) {
      const { item, rev, skill, why, given, spent = 0 } = draft;
      if (askable({ item, rev, skill, why })) return propose(begins([], { item, rev, skill, why }), given ?? '', spent);
    }
    if (note && (note.text || same(note.plan, choice)) && askable(note.pick) && !((learner().seen.get(note.pick.item)?.t ?? 0) > note.at)
      && !log.lines().some(({ type, raw }) => type === 'set_start' && raw.includes(note.plan.set))) return propose({ ...note, plan: { ...note.plan, set: nextId(note.plan.set) } }, note.text, note.seen);
    propose(begins([]));
  }
  /** The choice may have changed since the running set began. A question that nothing was entered for gives way at once. */
  function turned() {
    const now = running();
    if (now?.phase === 'question' && !now.text && !same(now.plan, choice)) propose(begins(doneIn(now.plan)));
  }

  const sets: SetController = {
    ...engine,
    view: shown,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    type(text) {
      if (cover?.kind !== 'question') return cover ? Promise.resolve() : engine.type(text);
      if (cover.answer) return Promise.resolve();
      change(cover, { text });
      // Where the set cannot be written yet, the next key or Check tries again.
      return queued(async () => { if (cover?.kind === 'question' && !cover.answer) await begin(); });
    },
    check({ kind, given, ok }) {
      return given.length < 1 || given.length > 64 ? Promise.resolve() : answer({ kind, given, ok });
    },
    dontKnow: kind => answer({ kind, given: null, ok: false }),
    next: () => queued(async () => {
      const next = upcoming();
      if (!next) return;
      const { pick, plan } = next;
      passed.clear();
      await holding(async () => {
        const resumed = cover?.kind === 'feedback' ? cover.view.pick : null;
        cover = null;
        if (pick && !plan) await asks(pick, async () => { await (resumed ? engine.resume() : engine.next()); }, resumed ?? undefined);
        else {
          if (resumed) await engine.resume();
          await engine.end();
        }
        // The time of a set that was continued may be up only now.
        if (plan || !running()) propose(pick && (plan ? { plan, pick } : begins([], pick)));
      });
    }),
    retry: () => queued(async () => {
      const now = cover;
      if (now?.kind !== 'question' || !now.answer) return engine.retry();
      change(now, { saving: true });
      let begun = false;
      await holding(async () => {
        begun = await begin();
        if (begun) await give(now.answer!);
      });
      if (!begun) change(now, { saving: false });
    }),
    async setHidden(hidden) {
      away = hidden;
      if (cover?.kind === 'question') {
        const { seen, since } = cover;
        if (hidden === (since === null)) return;
        // Not `change`: nothing on screen is different.
        Object.assign(cover, hidden ? { seen: seen + clock() - since!, since: null } : { since: clock() });
        keep(cover);
        return;
      }
      if (cover || hidden) return engine.setHidden(hidden);
      const now = running();
      await queued(() => holding(async () => {
        await engine.setHidden(false);
        // It was away for so long that its set is over. The question it left stays.
        if (now && !running()) propose(now.phase === 'question' && askable(now.pick) ? begins([], now.pick) : begins([]), now.phase === 'question' ? now.text : '');
      }));
    },
    ahead(wanted) {
      if (wanted) return engine.ahead(wanted);
      const next = upcoming(), now = shown();
      return next?.pick && now.phase === 'checked' ? { plan: next.plan ?? now.plan, skill: next.pick.skill, pick: next.pick } : null;
    },
    time: () => cover ? { ms: 0, limit: choice.minutes * 60_000 } : engine.time(),
  };

  return {
    engine,
    nextUp: {
      sets,
      other: () => {
        const open = learner().openSets.get(log.dev);
        return open && !ours(open.plan) ? open : null;
      },
      coming: () => upcoming()?.pick ?? null,
      open: wanted => queued(async () => {
        choice = wanted;
        told = null;
        const now = running();
        if (cover?.kind === 'question') {
          if (cover.text || cover.answer || (same(cover.plan, choice) && askable(cover.pick))) return;
          // Back to the choice of the set that is still open under it.
          if (now && ours(now.plan) && same(now.plan, choice)) {
            note.write(null);
            void engine.setHidden(away);
            return set(null);
          }
          return propose(begins(now ? doneIn(now.plan) : []));
        }
        if (cover && learner().openSets.get(log.dev)?.plan.set === cover.view.plan.set && !now) return;
        cover = null;
        await holding(async () => {
          if (!now) await restore();
          else if (ours(now.plan)) turned();
          else propose(begins([]));
        });
      }),
      pass: () => queued(async () => {
        const now = shown();
        if (now.phase !== 'question') return;
        const { item, skill } = now.pick;
        passed.add(packOf(skill));
        propose(begins([{ item, skill, d: 'e', ok: true, why: 'new' }]));
      }),
      waiting: () => cover?.kind === 'question' || kept() !== null,
      close: () => queued(async () => {
        const now = cover;
        if (now?.kind === 'question' && !now.text && !now.answer) {
          note.write(null);
          set(null);
          return 'start';
        }
        if (now?.kind === 'question') {
          if (!await begin()) return 'failed';
          if (now.answer) await give(now.answer);
        } else if (now) {
          cover = null;
          await engine.resume();
          show();
          // With its time up it has ended, and its end is shown.
          if (engine.view().phase === 'ended') return 'set';
        }
        return running() ? 'set' : 'start';
      }),
    },
  };
}
