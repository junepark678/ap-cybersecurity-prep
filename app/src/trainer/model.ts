// The learner model (ADR 0010 section 3.8): strengths, due dates and open sets, computed from the whole log.
// It is a pure function of the lines and the index and reads no clock. What it remembers of the last log only saves time. It uses only + - * /, comparisons and integers,
// and adds in the order the ADR states, so that every engine rounds alike. The lint rule for this file keeps it so.
import type { TrainerEvent } from '../content/generated/trainer-event';
import type {
  Band, Difficulty, LearnerState, Line, OpenSet, Program, SetPlan, SkillState, TrainerIndex
} from './types';
import { applyPrefs, defaultPrefs } from './prefs';

/** A day of the ladder: a fixed length, not a calendar day. */
export const DAY = 86_400_000;
/** The interval of each step, in days. */
export const LADDER_DAYS = [0, 1, 3, 7, 14, 30, 60] as const;

const RIGHT = { e: 0.7, m: 1, h: 1.3 };
const WRONG = { e: 1.3, m: 1, h: 0.7 };
/** The record types the model reads. Every other line, and every newer version, is left alone. */
const READ = new Set(['prefs', 'set_start', 'answer', 'set_end', 'flag', 'evidence', 'reset']);
/** How many of the latest answers `recent` looks at. */
const RECENT = 50;

/** `d` is null for a mock question whose level is not known. */
export interface Miss { t: number; d: Difficulty | null; mock: boolean }
/** What `explain` needs beyond a `SkillState`. */
export interface Facts {
  /** The success rate of the skill's group, where a skill without records starts. */
  groupRate: number;
  lastMiss: Miss | null;
}
export interface FoldedState extends LearnerState { facts: Map<string, Facts> }

/**
 * Why a skill is due at `asOf`, or null when it is not. `schedule`: its date has come. `clock`: its step was taken more
 * than a day after `asOf`, so some clock was fast; it is due now and ranks last among the due ones.
 */
export function dueReason({ step, dueAt }: Pick<SkillState, 'step' | 'dueAt'>, asOf: number): 'schedule' | 'clock' | null {
  if (dueAt === null) return null;
  if (dueAt - LADDER_DAYS[step] * DAY > asOf + DAY) return 'clock';
  return dueAt <= asOf ? 'schedule' : null;
}

interface Tally {
  group: string;
  program: Program;
  W: number;
  G: number;
  n: number;
  misses: number;
  step: SkillState['step'];
  stepAt: number;
  lastT: number | null;
  lastMiss: Miss | null;
}

function count(tally: Tally, t: number, d: Difficulty | null, ok: boolean, mock: boolean): void {
  const weight = (ok ? RIGHT : WRONG)[d ?? 'm'] * (mock ? 0.5 : 1);
  tally.W = 0.8 * tally.W + weight;
  tally.G = 0.8 * tally.G + (ok ? weight : 0);
  tally.n += 1;
  tally.lastT = t;
  // A miss moves down two steps. A right answer moves up only once 90% of the interval has passed, so that cramming
  // cannot push a skill away.
  if (!ok) {
    tally.misses += 1;
    tally.lastMiss = { t, d, mock };
    tally.step = Math.max(0, tally.step - 2) as Tally['step'];
    tally.stepAt = t;
  } else if (tally.step === 0 || (t - tally.stepAt) * 10 >= LADDER_DAYS[tally.step] * DAY * 9) {
    tally.step = Math.min(6, tally.step + 1) as Tally['step'];
    tally.stepAt = t;
  }
}

const compare = (a: string, b: string): number => (a < b ? -1 : a > b ? 1 : 0);
// `(t, id)`, then `dev` and the line, so that of two lines with one id the one the merge keeps, the smallest
// `(t, dev, line)`, comes first.
const order = (a: Line, b: Line): number => a.t - b.t || compare(a.id, b.id) || compare(a.dev, b.dev) || compare(a.raw, b.raw);

const band = (n: number, strength: number): Band =>
  n < 3 ? 'new' : strength < 0.5 ? 'shaky' : strength < 0.75 ? 'building' : 'solid';

/** What a fold of a whole log leaves for the next one, which goes on from here when the log has only grown at its end. */
interface Base {
  index: TrainerIndex;
  /** In order. */
  lines: readonly Line[];
  tallies: Map<string, Tally>;
  resets: Map<string, Map<string, number>>;
  flagged: Set<string>;
  prefs: LearnerState['prefs'];
  /** The sets without an end, in the order of their starts, and the answers to each. */
  starts: { line: Line; plan: SetPlan }[];
  runs: Map<string, Pick<OpenSet, 'done' | 'lastT'>>;
  /** Every set the log names. */
  sets: Set<string>;
  seen: LearnerState['seen'];
  recent: Program[];
}
const nothing = (index: TrainerIndex): Base => ({
  index, lines: [], resets: new Map(), flagged: new Set(), prefs: defaultPrefs(), starts: [], runs: new Map(), sets: new Set(),
  seen: new Map(), recent: [],
  tallies: new Map(index.skills.map(({ id, group, program }) =>
    [id, { group, program, W: 0, G: 0, n: 0, misses: 0, step: 0, stepAt: 0, lastT: null, lastMiss: null }]))
});
/** Only spares work: the state is the same with and without it. */
let base: Base | null = null;
/** What is kept, apart from the state that the same fold handed out: whoever holds that may write to it. */
const kept = (from: Base): Base => ({
  ...from, flagged: new Set(from.flagged), seen: new Map(from.seen), recent: [...from.recent],
  runs: new Map([...from.runs].map(([set, { done, lastT }]) => [set, { done: [...done], lastT }]))
});
/** With more new lines than this the whole log is read again, and the next fold goes on from its end. */
const MANY = 2000;

/** The lines after those of `base`, in order, or null when they do not all come after it. */
function added(lines: readonly Line[], { lines: before }: Base): Line[] | null {
  if (lines.length < before.length || lines.length - before.length > MANY) return null;
  for (let i = 0; i < before.length; i += 1) if (lines[i] !== before[i]) return null;
  const rest = lines.slice(before.length).sort(order);
  if (!rest.length) return rest;
  const ids = new Set(rest.map(line => line.id));
  return before.length && order(before[before.length - 1], rest[0]) >= 0 || before.some(line => ids.has(line.id)) ? null : rest;
}

export function foldLearner(lines: readonly Line[], index: TrainerIndex): FoldedState {
  const rest = base?.index === index ? added(lines, base) : null;
  const grown = rest && goOn(base!, rest);
  if (grown) return grown.state;
  const whole = goOn(nothing(index), [...lines].sort(order))!;
  // A part of the log, such as a set's summary folds, does not take the place of the whole.
  if (base?.index !== index || lines.length >= base.lines.length) base = kept(whole.base);
  return whole.state;
}

/** The fold of `from` and then `lines`, or null when one of these changes what an earlier line counts for. */
function goOn(from: Base, lines: readonly Line[]): { state: FoldedState; base: Base } | null {
  const { index } = from;
  // Only a fold from nothing meets a reset, and it gathers them in a map of its own: `from` may be kept, and is never written to.
  const resets = from.lines.length ? from.resets : new Map<string, Map<string, number>>();
  const tallies = new Map([...from.tallies].map(([id, tally]) => [id, { ...tally }]));
  const voided = new Set(index.voids.flatMap(({ id, revs }) => revs === 'all' ? [id] : revs.map(rev => `${id}@${rev}`)));

  // A first pass: a reset and a `set_end` apply wherever they stand in the order, so both are gathered before counting.
  const records: { line: Line; record: TrainerEvent }[] = [];
  const ended = new Set<string>();
  const flagged = new Set(from.flagged);
  let { prefs } = from;
  const started = [...from.starts];
  const ids = new Set<string>();
  for (const line of lines) {
    // A record counts once by its id, whatever its type: every line of an id after the first is skipped.
    if (ids.has(line.id)) continue;
    ids.add(line.id);
    if (line.v !== 1 || !READ.has(line.type)) continue;
    const record = JSON.parse(line.raw) as TrainerEvent;
    records.push({ line, record });
    if (record.type === 'reset') {
      if (from.lines.length) return null;
      // Per scope, the highest `seq` of each device that a reset covers.
      const bounds = resets.get(record.scope) ?? new Map<string, number>();
      resets.set(record.scope, bounds);
      for (const [dev, seq] of Object.entries(record.upto)) bounds.set(dev, Math.max(seq, bounds.get(dev) ?? 0));
    } else if (record.type === 'set_start') {
      const { set, mode, minutes, program, skills } = record;
      if (from.sets.has(set)) return null;
      started.push({ line, plan: { set, mode, minutes, program, skills } });
    } else if (record.type === 'set_end') {
      ended.add(record.set);
    } else if (record.type === 'flag') {
      if (record.on) flagged.add(record.item); else flagged.delete(record.item);
    } else if (record.type === 'prefs') {
      prefs = applyPrefs(prefs, record);
    }
  }

  const starts = started.filter(({ plan }) => !ended.has(plan.set));
  const runs: Base['runs'] = new Map(starts.map(({ plan: { set } }) => {
    const { done, lastT } = from.runs.get(set) ?? { done: [], lastT: 0 };
    return [set, { done: [...done], lastT }];
  }));

  const covered = (skill: string, { dev, seq }: Line): boolean =>
    seq <= (resets.get('all')?.get(dev) ?? 0) || seq <= (resets.get(skill)?.get(dev) ?? 0);
  const seen: LearnerState['seen'] = new Map(from.seen);
  const recent = [...from.recent];
  /** The items each set has an answer to: one answer per showing. */
  const shown = new Map<string, Set<string>>();
  for (const { line, record } of records) {
    if (record.type === 'answer') {
      const { set, item, rev, skill, d, ok, why } = record;
      let items = shown.get(set);
      if (!items) {
        const before = from.runs.get(set);
        // Which items a set that has ended had shown is not kept.
        if (!before && from.sets.has(set)) return null;
        shown.set(set, items = new Set(before?.done.map(answer => answer.item)));
      }
      const tally = tallies.get(skill);
      seen.set(item, { t: line.t, ok });
      if (tally) recent.push(tally.program);
      const again = items.has(item);
      items.add(item);
      const running = runs.get(set);
      if (running) {
        running.lastT = Math.max(running.lastT, line.t);
        if (!again) running.done.push({ item, skill, d, ok, why });
      }
      if (!tally || again || covered(skill, line) || voided.has(item) || voided.has(`${item}@${rev}`)) continue;
      count(tally, line.t, d, ok, false);
    } else if (record.type === 'evidence') {
      const tally = tallies.get(record.skill);
      if (tally && !covered(record.skill, line)) count(tally, line.t, record.d, record.ok, true);
    }
  }
  recent.splice(0, recent.length - RECENT);

  const openSets = new Map<string, OpenSet>();
  for (const { line, plan } of starts) openSets.set(line.dev, { plan, done: [], lastT: line.t });
  // Of two devices with the same open set, the later one has its answers.
  for (const open of new Map([...openSets.values()].map(value => [value.plan.set, value])).values()) {
    const { done, lastT } = runs.get(open.plan.set)!;
    open.done = done;
    open.lastT = Math.max(open.lastT, lastT);
  }

  // The group sums run over its skills in the order of the index.
  const groups = new Map<string, { W: number; G: number }>();
  for (const { group, W, G } of tallies.values()) {
    const sum = groups.get(group) ?? { W: 0, G: 0 };
    groups.set(group, sum);
    sum.W += W;
    sum.G += G;
  }
  const skills = new Map<string, SkillState>();
  const facts = new Map<string, Facts>();
  const rates = new Map<string, number>();
  for (const [skill, { group, W, G, n, misses, step, stepAt, lastT, lastMiss }] of tallies) {
    const sum = groups.get(group)!;
    const groupRate = (1 + sum.G) / (2 + sum.W);
    const strength = (2 * groupRate + G) / (2 + W);
    const dueAt = n ? stepAt + LADDER_DAYS[step] * DAY : null;
    skills.set(skill, { skill, n, strength, band: band(n, strength), step, dueAt, lastT, misses });
    facts.set(skill, { groupRate, lastMiss });
    rates.set(group, groupRate);
  }

  return {
    state: { skills, facts, groupRate: rates, seen, flagged, openSets, recent, prefs },
    // To be kept only after a whole fold: after going on, `lines` and `sets` are those of the new lines alone.
    base: {
      index, lines, tallies, resets, flagged, prefs, starts, runs, seen, recent,
      sets: new Set([...shown.keys(), ...ended, ...starts.map(({ plan }) => plan.set)])
    }
  };
}
