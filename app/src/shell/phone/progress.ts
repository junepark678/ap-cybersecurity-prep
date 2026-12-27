// What Progress shows on the phone (#709): the numbers of the desktop's page, worked out by the same functions, and the
// weeks and days as charts take them. When a number may be shown is decided here and there (ADR 0010, C48), and never
// by the phone: it draws what it is given, and a count where there is no number yet.
import {
  activityWeeks, FEW, findTraps, hasQuestions, inSeconds, isoDay, midnight, numbersOf, percent, readHistory, shareOf, shiftDay, SLOW, TEST_SECONDS, weakestOf, windowStart,
  type History, type TrapCount,
} from '../../screens/trainer';
import type { Program, TrainerPack } from '../../trainer/types';
import type { ProgressPart, ProgressView } from './contract';
import { monday, programRef, programsInUse, skillRef, WEEK_DAYS, type Learner } from './parts';
import { plainWords } from './plain';

const WEEKS = 8;

/** The mistakes that were found, by view. */
export interface Found { traps: TrapCount[]; failed: boolean }

/** The last eight weeks, as the desktop's Progress reads them. */
export const recentHistory = ({ lines, index, now }: Learner): History => readHistory(lines, index, '', windowStart(midnight(now)));

/** Whether a view takes a skill: one program, or all that are in use. */
function taker(learner: Learner, program: Program | null): (skill: string) => boolean {
  const subject = program ? [program] : programsInUse(learner), programs = new Map(learner.index.skills.map(skill => [skill.id, skill.program]));
  return skill => subject.includes(programs.get(skill)!);
}

function weeksOf(history: History, inside: (skill: string) => boolean, now: number): ProgressView['weeks'] {
  const first = shiftDay(monday(now), -WEEK_DAYS * (WEEKS - 1));
  // A question seen before is easier, so a share is of the first time alone.
  const fresh = history.answers.filter(({ skill, answer, counts, first: isFirst }) => answer && counts && isFirst && inside(skill));
  return Array.from({ length: WEEKS }, (_, week) => {
    const start = shiftDay(first, WEEK_DAYS * week), end = shiftDay(start, WEEK_DAYS), asked = fresh.filter(({ t }) => t >= start && t < end);
    const count = { right: asked.filter(({ ok }) => ok).length, total: asked.length }, share = shareOf(count);
    return { from: isoDay(start), right: count.right, answers: count.total, percent: share === null ? null : percent(share) };
  });
}

function viewOf(learner: Learner, history: History, program: Program | null, found: Found | null): ProgressView {
  const { index, state, now } = learner, inside = taker(learner, program), title = (skill: string) => skillRef(learner, skill).title;
  const numbers = numbersOf(history, index, inside, midnight(now)), change = numbers?.change;
  const mine = [...state.skills.values()].filter(({ skill }) => inside(skill));
  return {
    program,
    weeks: weeksOf(history, inside, now),
    change: numbers && change && change.verdict !== 'few'
      ? { verdict: change.verdict, now: percent(change.now), before: percent(change.before), days: numbers.periods.days } : null,
    weakest: mine.some(({ band }) => band !== 'new')
      ? weakestOf(mine).map(({ skill, n, misses }) => ({ ...skillRef(learner, skill), right: n - misses, answers: n, askable: hasQuestions(index, state, skill) })) : null,
    pace: (program ? [program] : programsInUse(learner)).map(id => {
      const time = numbers?.times.find(({ program: of }) => of === id);
      return {
        ...programRef(id), answers: time?.now.total ?? 0, exam: TEST_SECONDS[id],
        seconds: time && time.now.ms !== null ? inSeconds(time.now.ms) : null,
        before: time && time.before.ms !== null ? inSeconds(time.before.ms) : null,
        slow: numbers ? numbers.slow.filter(({ skill }) => taker(learner, id)(skill)).slice(0, SLOW).map(({ skill, ms }) => ({ id: skill, title: title(skill), seconds: inSeconds(ms) })) : [],
      };
    }),
    mistakes: found && found.traps.map(({ skill, trap, words, fell, chances }) => ({ id: skill, title: title(skill), trap, words: plainWords(words), times: fell, chances })),
    incomplete: !!found?.failed,
  };
}

/** `found` gives the mistakes of a view, or null while they are looked for. */
export function progressPart(learner: Learner, history: History, found: (program: Program | null) => Found | null): ProgressPart {
  const used = programsInUse(learner);
  return {
    programs: used.map(programRef), enough: FEW,
    views: [null, ...used].map(program => viewOf(learner, history, program, found(program))),
    days: activityWeeks(history, learner.now, WEEKS).reverse().flatMap(({ days }) => [...days].reverse().map(({ day, questions, minutes }) => ({ day: isoDay(day), questions, minutes }))),
  };
}

/**
 * Progress while it is open. The mistakes are in the questions, which are loaded for them one pack after the other, so
 * they come after the rest: `changed` says so. What was found stays until there is something new.
 */
export function createProgress(pack: (skill: string) => Promise<TrainerPack>, changed: () => void) {
  let read: { of: Learner['state']; day: number; history: History } | null = null;
  let found = new Map<Program | null, Found>();
  /** The history whose mistakes were looked for. */
  let looked: History | null = null;

  async function look(learner: Learner, history: History) {
    looked = history;
    const going = () => looked === history, next = new Map<Program | null, Found>();
    for (const program of [null, ...programsInUse(learner)]) {
      const inside = taker(learner, program);
      const { traps, failed } = await findTraps(history.answers.filter(({ skill }) => inside(skill)), learner.index, pack, going);
      if (!going()) return;
      next.set(program, { traps, failed });
      // The view that opens first need not wait for the others.
      if (program === null) { found = new Map([...found, [null, next.get(null)!]]); changed(); }
    }
    found = next;
    changed();
  }

  return {
    part(learner: Learner): ProgressPart {
      const day = midnight(learner.now);
      if (read?.of !== learner.state || read.day !== day) read = { of: learner.state, day, history: recentHistory(learner) };
      const { history } = read;
      if (looked !== history) void look(learner, history);
      return progressPart(learner, history, program => found.get(program) ?? null);
    },
    /** The page is opened: questions that did not open are tried once more. */
    arrive() {
      if ([...found.values()].some(({ failed }) => failed)) looked = null;
    },
  };
}
