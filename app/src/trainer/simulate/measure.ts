// What the simulation counts.
import { fakeEventLog, fakePrivateStore } from '../fakes';
import { DAY, foldLearner } from '../model';
import { findItem } from '../picker';
import { createSetController } from '../set';
import type { NewEvent, Program, TrainerIndex } from '../types';
import { START, between, chance, practise, prng, type Asked, type Learner } from './learner';

const itemsBySkill = (index: TrainerIndex) => new Map(Object.entries(index.pools).map(([skill, pool]) => [skill,
  pool.flatMap(({ id, d, n }) => n === undefined ? [{ item: id, d }]
    : Array.from({ length: n }, (_, i) => ({ item: `${id}-${String(i + 1).padStart(3, '0')}`, d })))]));

export function measure(asked: readonly Asked[], index: TrainerIndex) {
  const pools = itemsBySkill(index);
  const seen = new Map<string, { t: number; ok: boolean }>();
  const counts = {
    questions: asked.length, sets: new Set(asked.map(a => a.set)).size,
    twiceInASet: 0,
    /**
     * Repeats within 30 days: of an item answered right, or missed under or over 3 days ago, while its skill had an
     * unseen one, and those with an unseen item only in another skill.
     */
    repeats: 0, rightAgain: 0, missedTooSoon: 0, missedAgain: 0, unseenOtherSkill: 0,
    tripleInSet: 0, tripleAcrossSets: 0,
    retriesDue: 0, retriesGiven: 0,
    stretch: 0
  };
  const unseen = (skill: string) => (pools.get(skill) ?? []).filter(entry => !seen.has(entry.item));
  asked.forEach((now, i) => {
    const last = seen.get(now.pick.item);
    if (last && now.t - last.t < 30 * DAY) {
      counts.repeats++;
      if (unseen(now.pick.skill).length) {
        if (last.ok) counts.rightAgain++;
        else if (now.t - last.t < 3 * DAY) counts.missedTooSoon++;
        else counts.missedAgain++;
      } else if ([...pools.keys()].some(skill => unseen(skill).length)) counts.unseenOtherSkill++;
    }
    seen.set(now.pick.item, { t: now.t, ok: now.ok });
    if (now.pick.why === 'stretch') counts.stretch++;

    const set = asked.slice(Math.max(0, i - now.position), i);
    if (set.some(a => a.pick.item === now.pick.item)) counts.twiceInASet++;
    const [a, b] = [asked[i - 2], asked[i - 1]];
    if (a && a.pick.skill === now.pick.skill && b.pick.skill === now.pick.skill && now.pick.why !== 'retry') {
      if (a.set === now.set) counts.tripleInSet++; else counts.tripleAcrossSets++;
    }
    const missed = set[now.position - 3];
    if (missed && !missed.ok && !set.some(x => x.pick.why === 'retry' && x.pick.skill === missed.pick.skill)) {
      counts.retriesDue++;
      if (now.pick.why === 'retry' && now.pick.skill === missed.pick.skill && now.pick.item !== missed.pick.item) counts.retriesGiven++;
    }
  });
  return counts;
}

/** Skills of `skills` that were not asked before day `days`. */
export function missing(asked: readonly Asked[], skills: readonly string[], days: number): string[] {
  const had = new Set(asked.filter(a => a.day < days).map(a => a.pick.skill));
  return skills.filter(skill => !had.has(skill));
}

/**
 * Over the first 30 questions on each skill, the share of written ones and the longest run of them from one template; the
 * times one template came twice in a row on a skill while another source had an unseen question at the level; and the
 * shares of the first six weeks that came from the weak and the due slot. A source is read off the id here and not by the
 * picker, which is what this counts.
 */
export function mix(asked: readonly Asked[], index: TrainerIndex) {
  const source = (item: string) => /-(t\d+)[emh]-\d+$/.exec(item)?.[1] ?? 'written';
  const pools = itemsBySkill(index), seen = new Set<string>(), skills = new Map<string, string[]>();
  let twice = 0;
  for (const { pick, d } of asked) {
    const sources = skills.get(pick.skill) ?? [], from = source(pick.item);
    skills.set(pick.skill, sources);
    if (from !== 'written' && from === sources[sources.length - 1]
      && pools.get(pick.skill)!.some(entry => entry.d === d && !seen.has(entry.item) && source(entry.item) !== from)) twice++;
    sources.push(from);
    seen.add(pick.item);
  }
  let written = 0, total = 0, longest = 0;
  for (const sources of skills.values()) {
    let run = 0;
    sources.slice(0, 30).forEach((from, i) => {
      run = from === 'written' ? 0 : from === sources[i - 1] ? run + 1 : 1;
      longest = Math.max(longest, run);
      total++;
      if (from === 'written') written++;
    });
  }
  const weeks = asked.filter(a => a.day < 42);
  const slot = (why: string) => weeks.filter(a => a.pick.why === why).length / weeks.length;
  return { written: written / total, longest, twice, weak: slot('weak'), due: slot('due') };
}

/**
 * The share of sets in which one skill came three times or more, and in which three skills made up 80% or more of the
 * questions.
 */
export function crowding(asked: readonly Asked[]) {
  const sets = new Map<number, Map<string, number>>();
  for (const { set, pick } of asked) {
    const counts = sets.get(set) ?? new Map<string, number>();
    sets.set(set, counts.set(pick.skill, (counts.get(pick.skill) ?? 0) + 1));
  }
  let thrice = 0, narrow = 0;
  for (const counts of sets.values()) {
    const sorted = [...counts.values()].sort((a, b) => b - a);
    const sum = (list: number[]) => list.reduce((total, n) => total + n, 0);
    if (sorted[0] >= 3) thrice++;
    if (sum(sorted.slice(0, 3)) >= 0.8 * sum(sorted)) narrow++;
  }
  return { sets: sets.size, thrice: thrice / sets.size, narrow: narrow / sets.size };
}

/** The two SAT programs have 30 skills between them. */
const isSat = (program: Program) => program === 'sat-math' || program === 'sat-rw';

/** What the log holds about a learner before the first set. */
export type Start = 'empty' | 'placement' | 'one' | 'three';

/** A learner strong in all but four of the 30 SAT skills. `one` and `three` are earlier answers in every skill. */
export function weakInFour(seed: number, index: TrainerIndex, start: Start, minutes = 10): { learner: Learner; weak: string[]; skills: string[] } {
  const skills = index.skills.filter(skill => isSat(skill.program)).map(skill => skill.id);
  const random = prng(seed * 7919);
  const left = [...skills];
  const weak = Array.from({ length: 4 }, () => left.splice(Math.floor(random() * left.length), 1)[0]);
  const ability = (skill: string) => weak.includes(skill) ? 0.25 : 0.9;
  const rounds = start === 'one' ? 1 : start === 'three' ? 3 : 0;
  const history = Array.from({ length: rounds }, (_, round) => skills.map((skill, i): NewEvent => ({
    type: 'evidence', id: (round * 100 + i + 1).toString(16).padStart(32, '0'), attempt: 'sim', form: 'sim', question: `q${round}-${i}`,
    skill, d: 'm', ok: random() < ability(skill), taken: null
  }))).flat();
  const off = { on: false, exam: null };
  return {
    weak, skills,
    learner: {
      seed, ability, learns: 0.005, sets: () => [minutes], programs: { cy: off, bc: off }, history,
      placement: start === 'placement' ? ['sat-rw', 'sat-math'] : []
    }
  };
}

/** The first week's share of questions on the weak skills, and the skills not met in six weeks. */
export async function weakRuns(index: TrainerIndex, start: Start, seeds: number, minutes = 10) {
  const shares: number[] = [], unasked: number[] = [], programs = new Set<Program>();
  for (let seed = 1; seed <= seeds; seed++) {
    const { learner, weak, skills } = weakInFour(seed, index, start, minutes);
    const asked = await practise(learner, index, 42);
    const week = asked.filter(a => a.day < 7);
    shares.push(week.filter(a => weak.includes(a.pick.skill)).length / week.length);
    const left = missing(asked, skills, 42);
    unasked.push(left.length);
    for (const id of left) programs.add(index.skills.find(skill => skill.id === id)!.program);
  }
  return {
    mean: shares.reduce((sum, share) => sum + share, 0) / seeds, lowest: Math.min(...shares),
    reached: shares.filter(share => share >= 0.35).length, seeds,
    /** Seeds in which some skill was not asked in six weeks, and the most skills so left out. */
    left: unasked.filter(Boolean).length, unasked: Math.max(...unasked), programs: [...programs].sort()
  };
}

function ranks(values: readonly number[]): number[] {
  return values.map(value => values.filter(other => other < value).length + (values.filter(other => other === value).length + 1) / 2);
}
/** Spearman's rank correlation; 0 when either side does not rank anything. */
export function rankCorrelation(a: readonly number[], b: readonly number[]): number {
  const centre = (list: number[]) => list.map(value => value - (a.length + 1) / 2);
  const [x, y] = [centre(ranks(a)), centre(ranks(b))];
  const dot = (p: number[], q: number[]) => p.reduce((sum, value, i) => sum + value * q[i], 0);
  const size = Math.sqrt(dot(x, x) * dot(y, y));
  return size ? dot(x, y) / size : 0;
}

/**
 * Placement as the set controller runs it, by a new learner whose groups differ: each group's ability is uniform on
 * `spread`, each skill within 0.05 of its group, and nothing is learned while it lasts.
 */
export async function placement(index: TrainerIndex, program: Program, runs: number, spread: [number, number]) {
  const skills = index.skills.filter(skill => skill.program === program);
  const groups = [...new Set(skills.map(skill => skill.group))];
  let total = 0, most = 0, fewest = Infinity;
  for (let run = 1; run <= runs; run++) {
    const random = prng(run * 104_729 + groups.length);
    const truth = new Map(groups.map(group => [group, between(random, ...spread)]));
    const abilities = new Map(skills.map(skill => [skill.id, truth.get(skill.group)! + between(random, -0.05, 0.05)]));
    let now = START, ids = 0;
    const clock = () => now;
    const log = fakeEventLog(clock);
    const controller = createSetController({
      log, store: fakePrivateStore(clock), index, fold: foldLearner, clock,
      random: bytes => (run * 1000 + ++ids).toString(16).padStart(bytes * 2, '0')
    });
    await controller.start({ mode: 'placement', minutes: 5, program, skills: [] });
    let count = 0;
    for (let view = controller.view(); view.phase === 'question'; view = controller.view()) {
      const ok = random() < chance(abilities.get(view.pick.skill)!, findItem(index, view.pick.skill, view.pick.item)!.d);
      now += 60_000;
      await controller.check({ kind: 'choice', given: ok ? 'a' : 'b', ok });
      count++;
      await controller.next();
    }
    most = Math.max(most, count);
    fewest = Math.min(fewest, count);
    const { groupRate } = foldLearner(log.lines(), index);
    total += rankCorrelation(groups.map(group => truth.get(group)!), groups.map(group => groupRate.get(group)!));
  }
  return { program, groups: groups.length, fewest, most, correlation: total / runs };
}

/**
 * For comparison, not the picker: the same abilities ranked by the share of medium questions answered right, with the
 * twelve spread evenly over the groups and at most `cap` each. Shows what so few right-or-wrong answers can carry.
 */
export function plainCorrelation(groups: number, questions: number, cap: number, runs: number, spread: [number, number]): number {
  const random = prng(groups * 31 + questions);
  let total = 0;
  for (let run = 0; run < runs; run++) {
    const truth = Array.from({ length: groups }, () => between(random, ...spread));
    const asked = truth.map((_, i) => Math.min(cap, Math.floor(questions / groups) + (i < questions % groups ? 1 : 0)));
    total += rankCorrelation(truth, truth.map((ability, i) => {
      let right = 0;
      for (let q = 0; q < asked[i]; q++) if (random() < ability) right++;
      return asked[i] ? right / asked[i] : 0.5;
    }));
  }
  return total / runs;
}
