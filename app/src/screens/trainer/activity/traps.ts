// The mistakes made more than once. A wrong option may name its trap, one of the two to four on the focus sheet of its skill.
import { gradeAnswer } from '../../../trainer/grade';
import type { AnswerEvent, TrainerIndex, TrainerItem, TrainerPack } from '../../../trainer/types';
import type { Answered } from '../skills/history';

export interface TrapCount {
  skill: string;
  trap: string;
  /** The trap in the words of the sheet. */
  words: string;
  /** Wrong answers that fell for it. */
  fell: number;
  /** Answers to questions that hold it. */
  chances: number;
  /** When it last happened. */
  last: number;
}

const OFTEN = 2;
/** How many are listed. */
const MOST = 3;

/** The traps a question holds: those of its wrong options, or of the wrong numbers it knows. */
const trapsIn = ({ answer }: TrainerItem): Set<string> =>
  new Set((answer.kind === 'choice' ? answer.options.filter(({ correct }) => !correct) : answer.near).flatMap(({ trap }) => trap ?? []));

function trapOf(item: TrainerItem, given: string): string | null {
  try {
    const grade = gradeAnswer(item.answer, given);
    return grade.status === 'wrong' ? grade.trap : null;
  } catch {
    // An option that this question no longer has.
    return null;
  }
}

/** Those made most often first, then the latest. */
const byFalls = (a: TrapCount, b: TrapCount) => b.fell - a.fell || b.last - a.last;

/**
 * The traps of one skill that the learner fell for twice or more. That is a count and no finding: nearly every wrong
 * option has a trap and a skill has two to four, so most learners with a few wrong answers have one (C48).
 */
export function trapsOf(answers: readonly Answered[], { items, sheets }: Pick<TrainerPack, 'items' | 'sheets'>, skill: string): TrapCount[] {
  const questions = new Map(items.map(item => [`${item.id} ${item.rev}`, item]));
  const words = new Map(sheets.find(sheet => sheet.skill === skill)?.traps.map(({ id, wrong }) => [id, wrong]));
  const counts = new Map<string, TrapCount>();
  for (const { t, ok, answer } of answers) {
    const given = (answer as AnswerEvent).given, item = questions.get(`${answer!.item} ${answer!.rev}`);
    if (!item || given === null) continue;
    const made = ok ? null : trapOf(item, given);
    for (const trap of trapsIn(item)) {
      const wrong = words.get(trap);
      if (wrong === undefined) continue;
      const count = counts.get(trap) ?? { skill, trap, words: wrong, fell: 0, chances: 0, last: 0 };
      counts.set(trap, count);
      count.chances += 1;
      if (trap === made) { count.fell += 1; count.last = t; }
    }
  }
  return [...counts.values()].filter(({ fell }) => fell >= OFTEN).sort(byFalls);
}

/** The traps made most often over all skills. Loads one pack after the other, and only those that could still change the list. */
export async function findTraps(
  answers: readonly Answered[], index: TrainerIndex, pack: (skill: string) => Promise<TrainerPack>, going: () => boolean = () => true
): Promise<{ traps: TrapCount[]; failed: boolean }> {
  const bySkill = new Map<string, Answered[]>();
  for (const answer of answers) {
    if (!answer.answer || !answer.counts) continue;
    const given = bySkill.get(answer.skill);
    if (given) given.push(answer); else bySkill.set(answer.skill, [answer]);
  }
  const missed = [...bySkill].map(([skill, given]) => ({ skill, given, wrong: given.filter(({ ok, answer }) => !ok && answer!.given !== null).length }))
    .filter(({ wrong }) => wrong >= OFTEN).sort((a, b) => b.wrong - a.wrong);
  let found: TrapCount[] = [];
  let failed = false;
  for (const { skill, given, wrong } of missed) {
    // No trap of this skill or of a later one was fallen for more often than the last one listed.
    if (found.length === MOST && found[MOST - 1].fell > wrong) break;
    const held = index.packs.find(({ skills }) => skills.includes(skill))?.id;
    if (held === undefined || !going()) continue;
    try {
      found = [...found, ...trapsOf(given, await pack(held), skill)].sort(byFalls).slice(0, MOST);
    } catch {
      failed = true;
    }
  }
  return { failed, traps: found };
}
