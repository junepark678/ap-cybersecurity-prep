// The next question (ADR 0010 section 3.9). Pure: the same state, plan, answers and time give the same pick in every
// engine. Only `+ - * /`, comparisons and `Math.imul`, and no clock of its own.
import { fnv1a } from './hash';
import { DAY, LADDER_DAYS, dueReason } from './model';
import { placementTurn } from './placement';
import type { Difficulty, DoneAnswer, LearnerState, Pick, Program, SetPlan, Skill, SkillState, TrainerIndex } from './types';

const LEVELS: readonly Difficulty[] = ['e', 'm', 'h'];
const PROGRAMS: readonly Program[] = ['cy', 'bc', 'sat-rw', 'sat-math'];
/** How far ahead of its own clock the log may stamp a record, after one from a faster device (ADR 0010 section 3.6). */
const AHEAD = 5 * 60_000;
type Bucket = 'weak' | 'due' | 'new' | 'stretch';
const RHYTHM: readonly Bucket[] = ['weak', 'due', 'new', 'weak', 'due', 'new', 'weak', 'due', 'new', 'stretch'];
const FALLBACK: readonly Bucket[] = ['weak', 'due', 'new', 'stretch'];

export interface PoolItem { item: string; rev: number; d: Difficulty }

/** The items of a skill that are not voided at their current revision, template variants written out. */
function* poolItems(index: TrainerIndex, skill: string): Generator<PoolItem> {
  const voids = new Map(index.voids.map(entry => [entry.id, entry.revs]));
  for (const entry of index.pools[skill] ?? []) {
    const { rev, d, n } = entry;
    for (let i = 1; i <= (n ?? 1); i++) {
      const item = n === undefined ? entry.id : `${entry.id}-${String(i).padStart(3, '0')}`;
      const revs = voids.get(item);
      if (revs !== 'all' && !revs?.includes(rev)) yield { item, rev, d };
    }
  }
}

/** The programs that this copy of the app has a question for, No other is offered to the learner. */
export const programsWithQuestions = (index: TrainerIndex): Program[] =>
  PROGRAMS.filter(program => index.skills.some(skill => skill.program === program && index.pools[skill.id]?.length));

/** The item as the index offers it now, or nothing when it is gone or voided. */
export function findItem(index: TrainerIndex, skill: string, item: string): PoolItem | undefined {
  for (const found of poolItems(index, skill)) if (found.item === item) return found;
  return undefined;
}

/** The lowest by `rank`, ties broken by the hash of the set id and the candidate's id (rule 7). */
function best<T>(candidates: readonly T[], id: (candidate: T) => string, set: string, rank: (candidate: T) => number[]): T {
  let top = candidates[0], topRank = [...rank(top), fnv1a(set + id(top))];
  for (const candidate of candidates.slice(1)) {
    const next = [...rank(candidate), fnv1a(set + id(candidate))];
    const differs = next.findIndex((value, i) => value !== topRank[i]);
    if (differs >= 0 && next[differs] < topRank[differs]) { top = candidate; topRank = next; }
  }
  return top;
}

/**
 * Where a question of the bank comes from, by its id: a template, such as `t1`, or `written`, which the `s` questions
 * and the drills' `d` ones are. The id of a dropped pack's question tells neither, so it counts for no source.
 */
const sourceOf = (item: string): string | null =>
  item.startsWith('x-') ? null : /-(t\d+)[emh]-\d+$/.exec(item)?.[1] ?? 'written';

/**
 * How many questions of each source `pool`, those of one skill, has had, and where the latest of them came from. A stamp
 * further ahead of `asOf` than the log stamps is a fast clock's and would stay the latest until then, so it is not taken.
 */
function sourcesMet(pool: readonly PoolItem[], seen: LearnerState['seen'], asOf: number) {
  const met = new Map<string | null, number>();
  let latest: string | null = null, t = -Infinity;
  for (const { item } of pool) {
    const answer = seen.get(item);
    if (!answer) continue;
    const source = sourceOf(item);
    met.set(source, (met.get(source) ?? 0) + 1);
    if (answer.t > t && answer.t <= asOf + AHEAD) { t = answer.t; latest = source; }
  }
  return { met, latest };
}

/** Rule 5's fallback and rule 6. `items`, those of `pool` that may be asked, must not be empty. */
function chooseItem(
  items: readonly PoolItem[], pool: readonly PoolItem[], level: number, state: LearnerState, set: string, asOf: number
): PoolItem {
  // Fresh: unseen, at least 30 days old, or 3 days old after a miss.
  const fresh = ({ item }: PoolItem): boolean => {
    const seen = state.seen.get(item);
    return !seen || asOf - seen.t >= (seen.ok ? 30 : 3) * DAY;
  };
  // The level asked, then the lower ones, then the higher: the first with a fresh item, or failing that with any item.
  const order = [0, 1, 2].sort((a, b) => Number(a > level) - Number(b > level) || Math.abs(a - level) - Math.abs(b - level))
    .map(i => LEVELS[i]);
  const first = (list: readonly PoolItem[]) => order.find(wanted => list.some(item => item.d === wanted));
  const d = first(items.filter(fresh)) ?? first(items);
  const { met, latest } = sourcesMet(pool, state.seen, asOf);
  return best(items.filter(item => item.d === d), item => item.item, set, entry => {
    const seen = state.seen.get(entry.item);
    if (seen) return [fresh(entry) ? 1 : 2, seen.t];
    // Among the unseen, those of a dropped pack first: they were written for a weak skill, to be met soon (C36).
    const source = sourceOf(entry.item);
    if (source === null) return [0, 0, 0, 0];
    // Then not the template of the skill's latest question, of the rest the source met least, the written ones on a tie (C38).
    const template = source !== 'written';
    return [0, 1, Number(template && source === latest), met.get(source) ?? 0, Number(template)];
  });
}

function inBucket(bucket: Bucket, skill: SkillState, asOf: number): boolean {
  const due = dueReason(skill, asOf) !== null;
  if (bucket === 'weak') return skill.n >= 3 && skill.band !== 'solid';
  if (bucket === 'due') return due;
  if (bucket === 'new') return skill.n < 3 && !due;
  return skill.band === 'solid' && !due;
}

/** `asked`: how often the set has asked the skill already. */
function bucketRank(bucket: Bucket, skill: Skill, state: LearnerState, asked: number, asOf: number): number[] {
  const known = state.skills.get(skill.id)!;
  // Two questions on a skill cost it nothing, so that a set does not go round the same three weakest.
  if (bucket === 'weak') return [Math.max(0, asked - 1), known.strength];
  if (bucket === 'due') {
    // A step stamped ahead by a fast clock ranks last (section 3.8).
    return dueReason(known, asOf) === 'clock' ? [1, 0] : [0, -(asOf - known.dueAt!) / (Math.max(1, LADDER_DAYS[known.step]) * DAY)];
  }
  if (bucket === 'new') return [state.prefs.stars.includes(skill.id) ? 0 : 1, known.n, skill.order];
  return [known.lastT ?? 0];
}

/**
 * Rule 2: the programs, the one furthest below its share of the recent answers first. With `apart`, one that gave both of
 * the last two answers goes behind the others whatever its share, so that catching up does not fill a whole set (C41).
 */
function rankPrograms(
  state: LearnerState, programs: readonly Program[], set: string, asOf: number, apart: boolean
): Program[] {
  const today = Math.floor(asOf / DAY);
  const weight = (program: Program): number => {
    const { exam } = state.prefs.programs[program];
    if (!exam) return 1;
    const [year, month, day] = exam.split('-').map(Number);
    const days = Date.UTC(year, month - 1, day) / DAY - today;
    return days >= 0 && days <= 21 ? 2 : 1;
  };
  const total = programs.reduce((sum, program) => sum + weight(program), 0);
  const length = state.recent.length;
  // w / total - count / length, multiplied by total * length so that equal shares tie exactly.
  const lack = new Map(programs.map(program => [program,
    length ? weight(program) * length - state.recent.filter(seen => seen === program).length * total : weight(program)]));
  const [older, last] = state.recent.slice(-2);
  const twice = apart && older === last ? last : undefined;
  const left = [...programs], ranked: Program[] = [];
  while (left.length) {
    const next = best(left, program => program, set, program => [Number(program === twice), -lack.get(program)!]);
    ranked.push(next);
    left.splice(left.indexOf(next), 1);
  }
  return ranked;
}

/** Rule 5: the level that fits the strength, as its place in `LEVELS`, one lower after two misses in this set. */
function levelFor(state: LearnerState, skill: string, done: readonly DoneAnswer[]): number {
  const { strength } = state.skills.get(skill)!;
  const misses = done.filter(answer => answer.skill === skill && !answer.ok).length;
  const level = strength < 0.5 ? 0 : strength < 0.75 ? 1 : 2;
  return Math.max(0, misses >= 2 ? level - 1 : level);
}

/**
 * What the first, third, fifth, seventh and ninth slot ask in a set of several chosen skills (C47). It has no place for a
 * new skill: one never asked comes in the slots between, which go to the one that has waited longest.
 */
const AMONG_CHOSEN: readonly Bucket[] = ['weak', 'weak', 'due', 'due', 'weak'];

/**
 * Among several chosen skills (C47): one pool, whatever their programs, and none of the last two asked while another has
 * a question. Every second slot goes by `AMONG_CHOSEN`, and the others to the skill that has waited longest, so that a
 * weak one comes more often and none is forgotten. What was asked before this set counts, by the log.
 */
function amongChosen(
  skills: readonly Skill[], state: LearnerState, set: string, slot: number, done: readonly DoneAnswer[], asOf: number
): string | null {
  const inSet = done.map(answer => answer.skill);
  // One asked in this set comes after all others; one never asked is zero.
  const askedAt = ({ id }: Skill): number[] => [inSet.lastIndexOf(id), state.skills.get(id)!.lastT ?? 0];
  const lately = skills.filter(({ id }) => inSet.includes(id) || state.skills.get(id)!.lastT)
    .sort((a, b) => { const [x, y] = [askedAt(a), askedAt(b)]; return y[0] - x[0] || y[1] - x[1]; });
  const free = [2, 1, 0].map(count => skills.filter(skill => !lately.slice(0, count).includes(skill))).find(left => left.length);
  if (!free) return null;
  if (slot % 2) return best(free, skill => skill.id, set, skill => [...askedAt(skill), skill.order]).id;
  const members = (bucket: Bucket) => free.filter(skill => inBucket(bucket, state.skills.get(skill.id)!, asOf));
  // Every skill is in one of the four.
  const bucket = [AMONG_CHOSEN[slot / 2], ...FALLBACK].find(wanted => members(wanted).length)!;
  return best(members(bucket), skill => skill.id, set,
    skill => bucketRank(bucket, skill, state, inSet.filter(id => id === skill.id).length, asOf)).id;
}

export function nextPick(
  state: LearnerState, index: TrainerIndex, plan: SetPlan, done: readonly DoneAnswer[], asOf: number
): Pick | null {
  const used = new Set(done.map(answer => answer.item));
  const open = (item: PoolItem) => !used.has(item.item) && !state.flagged.has(item.item);
  // Stops at the first hit, so asking about every skill does not write out every pool.
  const available = (skill: string): boolean => {
    for (const item of poolItems(index, skill)) if (open(item)) return true;
    return false;
  };
  const pick = (skill: string, level: number, why: Pick['why']): Pick => {
    const pool = [...poolItems(index, skill)];
    const { item, rev } = chooseItem(pool.filter(open), pool, level, state, plan.set, asOf);
    return { item, rev, skill, why };
  };

  if (plan.mode === 'placement') {
    const programs = plan.program ? [plan.program] : programsWithQuestions(index).filter(program => state.prefs.programs[program].on);
    const turn = programs.length ? placementTurn(state, index, programs, done, available) : null;
    return turn ? pick(turn.skill, turn.level, 'placement') : null;
  }

  const listed = plan.skills.length > 0;
  const skills = index.skills.filter(skill => listed ? plan.skills.includes(skill.id)
    : plan.program ? skill.program === plan.program : state.prefs.programs[skill.program].on);
  // Whole programs chosen together are no list: between them the shares and the exam dates decide, as rule 2 says (C47).
  const touched = new Set(skills.map(skill => skill.program));
  const whole = touched.size > 1
    && index.skills.every(skill => !touched.has(skill.program) || plan.skills.includes(skill.id) || !available(skill.id));
  const chosen = listed && !whole;

  // Rule 1. One retry a skill in a set, so a missed retry does not come round again.
  const missed = done[done.length - 3];
  if (missed && !missed.ok && !done.some(answer => answer.why === 'retry' && answer.skill === missed.skill)
    && skills.some(skill => skill.id === missed.skill) && available(missed.skill)) {
    return pick(missed.skill, Math.max(0, LEVELS.indexOf(missed.d) - 1), 'retry');
  }

  const candidates = skills.filter(skill => available(skill.id));
  if (chosen && plan.skills.length > 1) {
    const skill = amongChosen(candidates, state, plan.set, (fnv1a(plan.set) + done.length) % RHYTHM.length, done, asOf);
    return skill === null ? null : pick(skill, levelFor(state, skill, done), 'chosen');
  }
  const programs = PROGRAMS.filter(program => skills.some(skill => skill.program === program));
  // The set id says where in the rhythm a set starts, so that short sets reach every slot over time.
  const slot = RHYTHM[(fnv1a(plan.set) + done.length) % RHYTHM.length];
  const buckets = [slot, ...FALLBACK.filter(bucket => bucket !== slot)];
  // Rule 4: without the last two skills, then allowing the older one, then both.
  const last = done[done.length - 1]?.skill, older = done[done.length - 2]?.skill;
  const excluded = chosen ? [[]] : [[last, older], [last], []];

  for (const program of rankPrograms(state, programs, plan.set, asOf, !chosen)) {
    for (const without of excluded) {
      for (const bucket of buckets) {
        const members = candidates.filter(skill => skill.program === program && !without.includes(skill.id)
          && inBucket(bucket, state.skills.get(skill.id)!, asOf));
        if (!members.length) continue;
        const asked = (id: string) => done.filter(answer => answer.skill === id).length;
        const skill = best(members, member => member.id, plan.set,
          member => bucketRank(bucket, member, state, asked(member.id), asOf));
        return pick(skill.id, levelFor(state, skill.id, done), chosen ? 'chosen' : bucket);
      }
    }
  }
  return null;
}
