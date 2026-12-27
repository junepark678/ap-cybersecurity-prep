// Next up (#674): the same sets, with nobody seeing them. The next question is on screen before its set exists, and the
// set begins with the first thing the learner does. When its time is over the next one follows. The controller in
// `set.ts` still writes every record; this stands before it and says which question is on screen.
import { draftFile, type Draft } from './draft';
import { nextPick, findItem } from './picker';
import { createSetController, type Answer, type SetController, type SetDeps, type SetView } from './set';
import type { AnswerEvent, Difficulty, DoneAnswer, LearnerState, OpenSet, Pick, SetPlan, TrainerIndex } from './types';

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
  /** Another question in place of the one on screen, which cannot be shown, or of the piece to read. */
  pass(): Promise<void>;
  /** The short piece that comes before that question, or is on screen: what it is of, and what serves best. */
  piece(): Piece | null;
  /** Whether a question has been on screen that no set was begun for. */
  waiting(): boolean;
  /** The set that the learner chose elsewhere and left open: a focus session, a placement, the practice of one skill. The first answer here ends it. */
  other(): OpenSet | null;
  /** Next up is switched off. `set`: the open question goes on in the set it belongs to. `failed`: an answer could not be saved and stays on screen. */
  close(): Promise<'set' | 'start' | 'failed'>;
}

/**
 * Something short to read about a skill that was just missed: an example, at the second miss in a row. The first miss
 * brings nothing: its explanation has just been read, and the sheet is one tap away.
 */
export interface Piece { skill: string; kind: 'example' }
/** A sitting ends with a pause this long. A skill has one piece in a sitting. */
const SITTING_MS = 12 * 60 * 60 * 1000;

type Checked = Extract<SetView, { phase: 'checked' }>;
/** What is on screen in place of the running set's own view. */
type Cover =
  /** A question whose set has not begun. It stands since `from`. `seen` is how long it has been looked at, up to `since`; `answer` is one that could not be saved. */
  | { kind: 'question'; plan: SetPlan; pick: Pick; from: number; text: string; seen: number; since: number | null; answer: Omit<Answer, 'given'> & { given: string | null } | null; saving: boolean }
  /** The feedback that was on screen when the app closed. Its set is open and has not been continued. */
  | { kind: 'feedback'; view: Checked };
/** `plan` is there when the question begins a set. With a piece it comes first, and `past` is the question for who skips it. */
interface Coming extends Way { of: string; choice: string; piece: Piece | null; past: Way }
interface Way { pick: Pick | null; plan: SetPlan | null }
/** On this device: the piece on screen, after which answer, and the skills that had theirs. */
interface Read { on: Piece & { of: string } | null; had: { [skill: string]: number } }
/** The draft as the set controller writes it, with the time on the question. */
type TimedDraft = Draft & { spent?: number };

const same = (a: SetChoice, b: SetChoice): boolean =>
  a.program === b.program && a.skills.length === b.skills.length && a.skills.every(skill => b.skills.includes(skill));

/** `engine` is the controller over the same log, for everything that is not Next up. `reading` keeps which pieces were read. Without it there are none. */
export function createNextUp(deps: SetDeps, note: Note, reading?: Note): { engine: SetController; nextUp: NextUp } {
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
  /** How long the first question of the set that begins has been looked at. */
  let behind = 0;
  /** The levels of the questions that were shown or announced: they are asked as they were then, whatever becomes of their pack. */
  const levels = new Map<string, Difficulty>();
  function levelOf({ item, rev, skill }: Pick): Difficulty | undefined {
    const key = `${item} ${rev}`, d = levels.get(key) ?? findItem(deps.index, skill, item)?.d;
    if (d) levels.set(key, d);
    return d;
  }
  const bankOf = (...picks: readonly (Pick | undefined)[]): TrainerIndex => {
    const pools: TrainerIndex['pools'] = {};
    for (const pick of picks) {
      const d = pick && levelOf(pick);
      if (d) (pools[pick.skill] ??= []).push({ id: pick.item, rev: pick.rev, d, s: 0 });
    }
    return { ...deps.index, voids: [], pools };
  };
  /** Flagged while it was on screen, or its program switched off on another device, a question still takes its answer. */
  function asking(state: LearnerState, { item, skill }: Pick): LearnerState {
    const program = deps.index.skills.find(({ id }) => id === skill)?.program, { programs } = state.prefs;
    return { ...state, flagged: new Set([...state.flagged].filter(id => id !== item)),
      prefs: program ? { ...state.prefs, programs: { ...programs, [program]: { ...programs[program], on: true } } } : state.prefs };
  }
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
  });
  /**
   * The id of the set that the next question begins, which is Next up's own. The controller settles on another for the
   * sets that begin elsewhere, and such a set can come before this one.
   */
  let settled: string | null = null;
  const begunAs = (id: string): boolean => log.lines().some(({ type, raw }) => type === 'set_start' && raw.includes(id));
  function nextId(): string {
    if (settled === null || begunAs(settled)) settled = random(16);
    return settled;
  }
  async function asks<T>(pick: Pick, work: () => Promise<T>, answered?: Pick): Promise<T> {
    only = [pick, answered];
    try { return await work(); } finally { only = null; }
  }

  // ---- The screen ---------------------------------------------------------------------------------------------------

  const running = (view = engine.view()) => view.phase === 'idle' || view.phase === 'ended' ? null : view;
  /** The answer that is on screen, or was before the piece that is. */
  const checked = (): Checked | null => {
    const now = cover?.kind === 'feedback' ? cover.view : cover ? null : engine.view();
    return now?.phase === 'checked' ? now : null;
  };
  const answerOf = ({ plan, n }: Checked): string => `${plan.set} ${n}`;
  let pieces: Read | null = null;
  function read(): Read {
    if (pieces) return pieces;
    try {
      const { on, had } = JSON.parse(reading?.read() ?? 'null') as Read;
      // A piece of a kind that is no longer shown, as the key idea of a first miss was, is passed over.
      pieces = { on: on && typeof on.skill === 'string' && typeof on.of === 'string' && on.kind === 'example' ? on : null, had: typeof had === 'object' && had ? had : {} };
    } catch { pieces = { on: null, had: {} }; }
    return pieces;
  }
  /** The piece on screen. It stands over the answer it follows, and over nothing else. */
  function onScreen(): Read['on'] {
    const now = checked(), { on } = read();
    return on && now?.saved === 'saved' && answerOf(now) === on.of ? on : null;
  }
  function keepRead(on: Read['on']) {
    if (on === read().on) return;
    const had = Object.entries(read().had).filter(([, t]) => Math.abs(clock() - t) < SITTING_MS);
    pieces = { on, had: { ...Object.fromEntries(had), ...on && { [on.skill]: clock() } } };
    reading?.write(JSON.stringify(pieces));
  }
  /** The question a set began with stays the same object, so that the screen keeps what it has drawn. */
  let first: { set: string; pick: Pick } | null = null;
  let last: { from: unknown; view: SetView } | null = null;
  function shown(): SetView {
    if (held) return held;
    const on = onScreen(), from = on ?? cover ?? engine.view();
    if (last?.from === from) return last.view;
    if (on) {
      const { plan } = checked()!;
      last = { from, view: { phase: 'reading', plan, skill: on.skill, checks: 0, more: false } };
      return last.view;
    }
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

  /**
   * How long each question that was proposed for the set `set` was looked at before it gave way to another, by item and
   * revision. One that comes back for that set, as after a choice that was changed and changed back or that asks the
   * same question, has that time again: the time of its answer is all the time it was on screen.
   */
  let looked: { set: string; ms: Record<string, number> } | null = null;
  const lookedAs = ({ item, rev }: Pick): string => `${item} ${rev}`;
  const seenNow = ({ seen, since }: Extract<Cover, { kind: 'question' }>): number => seen + (since === null ? 0 : clock() - since);

  /** The question on screen is written down, so that a killed app comes back to it. */
  function keep(now: Extract<Cover, { kind: 'question' }>) {
    const { plan, pick, text } = now;
    note.write(JSON.stringify({ plan, pick, text, seen: seenNow(now), at: clock(), ...looked?.set === plan.set && { looked: looked.ms } }));
  }
  function kept(): { plan: SetPlan; pick: Pick; text: string; seen: number; at: number; looked?: Record<string, number> } | null {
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
  /** Whether a set begun elsewhere here has asked it meanwhile. */
  const askedSince = ({ pick: { item }, from }: Extract<Cover, { kind: 'question' }>): boolean =>
    log.lines().some(({ type, dev, t, raw }) => type === 'answer' && dev === log.dev && t >= from && raw.includes(`"${item}"`));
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
    if (cover?.kind === 'question') {
      if (looked?.set !== cover.plan.set) looked = { set: cover.plan.set, ms: {} };
      looked.ms[lookedAs(cover.pick)] = seenNow(cover);
    }
    if (next) {
      levelOf(next.pick);
      void engine.setHidden(true);
      if (looked?.set === next.plan.set) seen = Math.max(seen, looked.ms[lookedAs(next.pick)] ?? 0);
    }
    set(next && { kind: 'question', ...next, from: clock(), text, seen, since: away ? null : clock(), answer: null, saving: false });
    if (!next) note.write(null);
  }
  const doneIn = (plan: SetPlan): readonly DoneAnswer[] => {
    const open = learner().openSets.get(log.dev);
    return open?.plan.set === plan.set ? open.done : [];
  };
  /** The piece that this answer calls for: it is the second miss in a row on its skill in this sitting. */
  function pieceAfter(now: Checked): Piece | null {
    const { skill } = now.pick, had = read().had[skill];
    if (!reading || now.ok || !deps.index.sheets.some(sheet => sheet.skill === skill) || (had !== undefined && Math.abs(clock() - had) < SITTING_MS)) return null;
    const lines = log.lines(), before: AnswerEvent[] = [];
    for (let at = lines.length - 1; at >= 0 && before.length < 2; at -= 1) {
      if (lines[at].type !== 'answer' || !lines[at].raw.includes(`"${skill}"`)) continue;
      const answer = JSON.parse(lines[at].raw) as AnswerEvent;
      if (answer.skill === skill) before.push(answer);
    }
    const [, one] = before;
    return one && !one.ok && clock() - one.t < SITTING_MS ? { skill, kind: 'example' } : null;
  }
  /** What follows the answer on screen, found once for it: neither sync nor the clock changes it under the eye. */
  function upcoming(): Coming | null {
    const now = checked();
    if (now?.saved !== 'saved') return null;
    const of = answerOf(now), wanted = JSON.stringify(choice);
    if (told?.of !== of || told.choice !== wanted) {
      const done = doneIn(now.plan), going = same(now.plan, choice) && !now.last;
      const pick = going ? nextPick(learner(), deps.index, now.plan, done, clock()) : null;
      const past: Way = pick ? { pick, plan: null } : begins(done) ?? { pick: null, plan: null };
      const piece = onScreen() ?? pieceAfter(now);
      // The question after a piece is on its skill.
      const own = piece && nextPick(learner(), { ...deps.index, pools: { [piece.skill]: deps.index.pools[piece.skill] ?? [] } }, { ...now.plan, ...choice }, done, clock());
      const way = own && askable(own) ? going ? { pick: own, plan: null } : begins(done, own) : null;
      for (const each of [past.pick, way?.pick]) if (each) levelOf(each);
      told = { of, choice: wanted, past, piece: way && piece, ...way ?? past };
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
    behind = now.seen + (now.since === null ? 0 : clock() - now.since);
    // The id goes along, in place of the controller's own. One that a set has already, as another window can bring it about, is not used again.
    const plan: SetPlan = begunAs(now.plan.set) ? { ...now.plan, set: nextId() } : now.plan;
    let begun: boolean;
    try {
      begun = await asks(now.pick, () => engine.start(plan));
    } catch {
      begun = false;
    } finally {
      behind = 0;
    }
    if (!begun) return false;
    first = { set: plan.set, pick: now.pick };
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
  /** The question on screen, which an answer is meant for. */
  const asked = (): string | null => {
    const now = shown();
    return now.phase === 'question' ? `${now.pick.item} ${now.pick.rev}` : null;
  };
  const answer = (what: NonNullable<Extract<Cover, { kind: 'question' }>['answer']>): Promise<void> => {
    const of = asked();
    return queued(async () => {
      if (cover?.kind === 'feedback' || (cover && cover.answer)) return;
      // Back after a night, another question may have taken its place while Check was pressed. It gets no answer of the old one.
      if (asked() !== of) return;
      if (await begin()) await give(what);
      else change(cover as Extract<Cover, { kind: 'question' }>, { answer: what });
    });
  };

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
      // Its question may have given way to another choice before the app closed: the one that had come is put back.
      if (await engine.resume()) return gaveWay() && noted(note) ? undefined : turned();
    }
    // Too long ago for its set to go on. The question does.
    if (!open && before && ours(before.plan) && draft?.set === before.plan.set && draft.item !== null && !before.done.some(({ item }) => item === draft.item)) {
      const { item, rev, skill, why, given, spent = 0 } = draft;
      if (askable({ item, rev, skill, why })) return propose(begins([], { item, rev, skill, why }), given ?? '', spent);
    }
    if (!noted(note)) propose(begins([]));
  }
  /** Puts back the question that was kept when the app closed, where it is still one to ask. False where it is not. */
  function noted(note: ReturnType<typeof kept>): boolean {
    if (!note || !(note.text || same(note.plan, choice)) || !askable(note.pick) || (learner().seen.get(note.pick.item)?.t ?? 0) > note.at
      || begunAs(note.plan.set)) return false;
    settled = note.plan.set;
    const before = Object.entries(typeof note.looked === 'object' && note.looked ? note.looked : {}).filter(([, ms]) => Number.isFinite(ms));
    looked = { set: settled, ms: Object.fromEntries(before) };
    propose({ plan: note.plan, pick: note.pick }, note.text, note.seen);
    return true;
  }
  /** Whether the question of the running set gives way: the choice has changed since the set began, and nothing was entered for it. */
  const gaveWay = (): boolean => {
    const now = running();
    return now?.phase === 'question' && !now.text && !same(now.plan, choice);
  };
  /** The choice may have changed since the running set began. A question that nothing was entered for gives way at once. */
  function turned() {
    const now = running();
    if (now && gaveWay()) propose(begins(doneIn(now.plan)));
  }

  /** The set that was running as `now` comes back into view. */
  async function back(now: ReturnType<typeof running>): Promise<void> {
    await engine.setHidden(false);
    // It was away for so long that its set is over. The question it left stays.
    if (!now || running()) return;
    // What was entered goes with its question, and never to another one.
    if (now.phase === 'question' && askable(now.pick)) propose(begins([], now.pick), now.text);
    else propose(begins([]));
  }

  /** From the answer on screen to that question. */
  const goOn = async (next: Way): Promise<void> => {
    const { pick, plan } = next;
    passed.clear();
    keepRead(null);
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
  };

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
      if (next.piece && !onScreen()) {
        keepRead({ ...next.piece, of: next.of });
        return show();
      }
      await goOn(next);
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
      await queued(() => holding(() => back(now)));
    },
    ahead(wanted) {
      if (wanted) return engine.ahead(wanted);
      const next = upcoming(), now = checked();
      return next?.pick && now ? { plan: next.plan ?? now.plan, skill: next.pick.skill, pick: next.pick } : null;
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
      piece: () => upcoming()?.piece ?? null,
      open: wanted => queued(async () => {
        choice = wanted;
        told = null;
        if (onScreen() && !upcoming()?.piece) keepRead(null);
        const now = running();
        if (cover?.kind === 'question') {
          if (cover.text || cover.answer || (same(cover.plan, choice) && askable(cover.pick) && !askedSince(cover))) return;
          // Back to the choice of the set that is still open under it.
          if (now && ours(now.plan) && same(now.plan, choice)) {
            note.write(null);
            if (away) {
              void engine.setHidden(true);
              return set(null);
            }
            // The set may have been left for so long that coming back to it ends it: then its question stays, as when the app comes back.
            return holding(async () => {
              cover = null;
              await back(now);
            });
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
        const now = shown(), next = now.phase === 'reading' && upcoming();
        if (next) return goOn(next.past);
        if (now.phase !== 'question') return;
        const { item, skill } = now.pick;
        passed.add(packOf(skill));
        propose(begins([{ item, skill, d: 'e', ok: true, why: 'new' }]));
      }),
      waiting: () => cover?.kind === 'question' || kept() !== null,
      close: () => queued(async () => {
        const now = cover;
        keepRead(null);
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
