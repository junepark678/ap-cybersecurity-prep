// The numbers of Progress and of a skill's page: what is counted, and what may be said about it (ADR 0010, C48).
// Everything here comes from the two periods of `periodsOf`, so every number on the page is about the same weeks.
import type { Band, Difficulty, Program, SkillState, TrainerIndex } from '../../../trainer/types';
import { daysBetween, midnight, shiftDay } from '../skills/days';
import type { Answered, History } from '../skills/history';

/** The longest period, in days, and the days that the page looks at. */
const PERIOD = 28;
export const WINDOW = 2 * PERIOD;
/** Under this many answers there is a count and no share, and no middle time. */
export const FEW = 5;
/** Two shares differ when chance alone would give such a difference less than one time in twenty. */
const CHANCE = 1.96;
/** When chance alone may move the difference by more than this, two shares that do not differ are not yet "about the same". */
const VAGUE = 0.12;
/** A question that took this long was left lying: `ms` stops there. */
const LAID_ASIDE = 300_000;
const BREAK_DAYS = 7;
/** How many weak skills are named, and how many that take longer than the test gives. */
const WEAK = 4;
export const SLOW = 3;
export const LEVELS: readonly Difficulty[] = ['e', 'm', 'h'];
/** The seconds a test gives for one question: the length of a part of it by its number of questions. For Calculus, the part without a calculator. */
export const TEST_SECONDS: Record<Program, number> = { cy: 80, bc: 128, 'sat-rw': 71, 'sat-math': 95 };

export interface Count { right: number; total: number }
/** Midnights at which the two periods begin. Before the first one the page looks at nothing; `before` is null on the first day. */
export interface Periods { before: number | null; now: number; days: number }
/** `more` and `fewer` are beyond chance. `few`: too few answers to tell. The shares are of questions of the same skills and levels. */
export interface Change { verdict: 'more' | 'fewer' | 'same' | 'few'; now: number; before: number }
export interface Middle { ms: number | null; total: number }
export interface Pair<T> { now: T; before: T }
export interface SkillNumbers { skill: string; count: Count; time: Middle; level: Difficulty | null }
export interface Numbers {
  periods: Periods;
  /** Questions seen for the first time, by level. */
  levels: ({ d: Difficulty } & Pair<Count>)[];
  total: Pair<Count>;
  /** Answers of the later period to questions that were seen before. */
  again: number;
  change: Change;
  /** The middle time of each program. With too few answers in the later period `now` is of both periods, and `before` is empty. */
  times: ({ program: Program } & Pair<Middle>)[];
  /** Skills that take longer than the test gives, the furthest over it first. */
  slow: { skill: string; ms: number; total: number; seconds: number }[];
  /** Answers after a break of a week or more. */
  kept: Pair<Count>;
  /** Every skill with an answer in the two periods, in the order of the curriculum. */
  skills: SkillNumbers[];
}

/** The day from which Progress reads the log. */
export const windowStart = (now: number): number => shiftDay(now, 1 - WINDOW);

/** The time since the first answer in two halves, or the last four weeks and the four before them. */
export function periodsOf(first: number, now: number, longer: boolean): Periods {
  const span = longer ? WINDOW : Math.min(WINDOW, Math.max(1, daysBetween(first, now) + 1));
  const days = Math.max(1, Math.floor(span / 2));
  return { now: shiftDay(now, 1 - days), before: span === 1 ? null : shiftDay(now, 1 - span), days };
}

export const shareOf = ({ right, total }: Count): number | null => total < FEW ? null : right / total;
export const inSeconds = (ms: number): number => Math.round(ms / 1000);
export const percent = (share: number): number => Math.round(share * 100);
const countOf = (answers: readonly Answered[]): Count => ({ right: answers.filter(({ ok }) => ok).length, total: answers.length });

/**
 * Whether more is right than before, with like set against like: a skill and level with itself where both periods have
 * five answers to it, and all else with the same program and level. The picker asks harder questions as a learner gets
 * better and brings back what was missed, so the plain share of right answers hardly moves (the trial in C48).
 */
export function changeOf({ now, before }: Pair<readonly Answered[]>, programs: ReadonlyMap<string, Program>): Change {
  const group = (key: (answer: Answered) => string) => {
    const groups = new Map<string, [Count, Count]>();
    [before, now].forEach((answers, k) => {
      for (const answer of answers) {
        const name = key(answer), both = groups.get(name) ?? [{ right: 0, total: 0 }, { right: 0, total: 0 }];
        groups.set(name, both);
        both[k].total += 1;
        if (answer.ok) both[k].right += 1;
      }
    });
    return groups;
  };
  const own = ({ skill, d }: Answered) => `${skill} ${d}`;
  const alone = group(own);
  const groups = group(answer =>
    alone.get(own(answer))!.every(({ total }) => total >= FEW) ? own(answer) : `${programs.get(answer.skill)} ${answer.d}`);

  let weights = 0, was = 0, is = 0, spread = 0;
  const used = [0, 0];
  for (const [a, b] of groups.values()) {
    if (!a.total || !b.total) continue;
    const both = a.total + b.total, weight = a.total * b.total / both, share = (a.right + b.right) / both;
    weights += weight;
    was += weight * a.right / a.total;
    is += weight * b.right / b.total;
    spread += weight * share * (1 - share) * both / (both - 1);
    used[0] += a.total;
    used[1] += b.total;
  }
  if (Math.min(...used) < FEW) return { verdict: 'few', now: 0, before: 0 };
  const change = { now: is / weights, before: was / weights }, chance = CHANCE * Math.sqrt(spread) / weights, by = change.now - change.before;
  const beyond = by !== 0 && Math.abs(by) >= chance;
  return { ...change, verdict: beyond ? by > 0 ? 'more' : 'fewer' : chance > VAGUE ? 'few' : 'same' };
}

/** The middle time of the answers. "I don't know" is no answer, and a question left lying tells no time. */
export function middleOf(answers: readonly Answered[]): Middle {
  const times = answers.flatMap(({ answer }) => answer && answer.given !== null && answer.ms < LAID_ASIDE ? [answer.ms] : []).sort((a, b) => a - b);
  const half = times.length >> 1;
  return { total: times.length, ms: times.length < FEW ? null : times.length % 2 ? times[half] : (times[half - 1] + times[half]) / 2 };
}

/** Answers that count and came a week or more after the skill was last asked. */
function afterBreak(answers: readonly Answered[], before: History['before']): Answered[] {
  const last = new Map(before);
  return answers.filter(({ skill, t, answer, reset, voided, counts }) => {
    if (!answer || reset || voided) return false;
    const previous = last.get(skill);
    last.set(skill, t);
    return counts && previous !== undefined && t - previous >= BREAK_DAYS * 86_400_000;
  });
}

/** The skills to work on, the weakest first: those with a strength that is not solid, and a wrong answer. A New one is not weak. */
export const weakestOf = <T extends Pick<SkillState, 'band' | 'misses' | 'strength'>>(skills: readonly T[]): T[] =>
  skills.filter(({ band, misses }) => misses && (band === 'shaky' || band === 'building')).sort((a, b) => a.strength - b.strength).slice(0, WEAK);

/** The numbers of the skills that `inside` takes, or null when none of them has an answer in the last eight weeks. */
export function numbersOf(history: History, index: TrainerIndex, inside: (skill: string) => boolean, now: number): Numbers | null {
  const programs = new Map(index.skills.map(({ id, program }) => [id, program]));
  const all = history.answers.filter(({ skill }) => inside(skill)), counted = all.filter(({ answer, counts }) => answer && counts);
  if (!counted.length) return null;
  const longer = [...history.older].some(inside);
  const periods = periodsOf(counted[0].t, now, longer), start = periods.before ?? periods.now;
  const split = (answers: readonly Answered[]): Pair<Answered[]> => ({
    now: answers.filter(({ t }) => t >= periods.now), before: answers.filter(({ t }) => t >= start && t < periods.now),
  });
  const both = <A, B>({ now: is, before: was }: Pair<A>, work: (part: A) => B): Pair<B> => ({ now: work(is), before: work(was) });
  if (counted[counted.length - 1].t < start) return null;

  // A question seen before is easier, so shares and times are of the first time alone.
  const fresh = counted.filter(({ first, t }) => first && t >= start), halves = split(fresh);
  const of = <K>(key: (answer: Answered) => K) => {
    const groups = new Map<K, Answered[]>();
    for (const answer of fresh) { const name = key(answer), held = groups.get(name); if (held) held.push(answer); else groups.set(name, [answer]); }
    return groups;
  };
  // While the later period has too few answers to tell a time, as on a new day, it is told from both: the days before
  // are shown, and not set against themselves.
  const timesOf = (answers: readonly Answered[]): Pair<Middle> => {
    const halves = both(split(answers), middleOf);
    return halves.now.ms === null ? { now: middleOf(answers), before: { ms: null, total: 0 } } : halves;
  };
  const byLevel = of(({ d }) => d), byProgram = of(({ skill }) => programs.get(skill)!), bySkill = of(({ skill }) => skill);
  const asked = new Set(counted.filter(({ t }) => t >= start).map(({ skill }) => skill));
  const skills = index.skills.filter(({ id }) => asked.has(id)).map(({ id: skill }): SkillNumbers => {
    const answers = bySkill.get(skill) ?? [];
    const most = LEVELS.map(d => ({ d, total: answers.filter(answer => answer.d === d).length })).reduce((a, b) => b.total >= a.total && b.total ? b : a);
    return { skill, count: countOf(answers), time: middleOf(answers), level: most.total ? most.d : null };
  });
  return {
    periods, skills,
    levels: LEVELS.map(d => ({ d, ...both(split(byLevel.get(d) ?? []), countOf) })),
    total: both(halves, countOf),
    again: counted.filter(({ first, t }) => !first && t >= periods.now).length,
    change: changeOf(halves, programs),
    times: [...new Set(index.skills.map(({ program }) => program))].filter(program => byProgram.has(program)).map(program => ({ program, ...timesOf(byProgram.get(program)!) })),
    slow: skills.flatMap(({ skill, time: { ms, total } }) => {
      const seconds = TEST_SECONDS[programs.get(skill)!];
      // By the whole seconds that the page shows: 71.4 against 71 would read "71 seconds, not 71".
      return ms !== null && inSeconds(ms) > seconds ? [{ skill, ms, total, seconds }] : [];
    }).sort((a, b) => b.ms / b.seconds - a.ms / a.seconds),
    kept: both(split(afterBreak(all, history.before)), countOf),
  };
}

// ---- The table ----------------------------------------------------------------------------------------------------

export type Column = 'share' | 'strength' | 'answers' | 'time' | 'level';
export interface Row extends SkillNumbers { answers: number; band: Band; strength: number }

/** What a column sorts by. Null where there is too little to give a number. */
export const VALUES: Record<Column, (row: Row) => number | null> = {
  share: ({ count }) => shareOf(count), strength: ({ band, strength }) => band === 'new' ? null : strength,
  answers: ({ answers }) => answers, time: ({ time }) => time.ms, level: ({ level }) => level && LEVELS.indexOf(level),
};
/** The order a column has at first: what may need work is on top. */
export const FIRST_UP: Record<Column, boolean> = { share: true, strength: true, answers: false, time: false, level: true };

/** Sorts by a column. A skill without a number there comes last either way, and equal ones keep the order they had. */
export function sortRows(rows: readonly Row[], column: Column, up: boolean): Row[] {
  const value = VALUES[column];
  return [...rows].sort((a, b) => {
    const x = value(a), y = value(b);
    return x === null || y === null ? Number(x === null) - Number(y === null) : up ? x - y : y - x;
  });
}
