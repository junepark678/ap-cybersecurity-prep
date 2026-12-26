// The mistakes that come back. A wrong option may name its trap, one of the two to four on the focus sheet of its skill.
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

/** The skills with the most wrong answers that the page looks into. Each needs one more pack, which holds the questions of a skill. */
const LOOKED_AT = 8;
const OFTEN = 2;

/** The trap of each wrong way to answer, null for a way without one. A typed answer can always be wrong in a way of its own. */
const wrongWays = ({ answer }: TrainerItem): (string | null)[] => answer.kind === 'choice'
  ? answer.options.filter(({ correct }) => !correct).map(({ trap }) => trap ?? null)
  : [...answer.near.map(({ trap }) => trap ?? null), null];

function trapOf(item: TrainerItem, given: string): string | null {
  try {
    const grade = gradeAnswer(item.answer, given);
    return grade.status === 'wrong' ? grade.trap : null;
  } catch {
    // An option that this question no longer has.
    return null;
  }
}

/**
 * The traps of one skill that the learner falls for more often than the questions themselves explain. Nearly every
 * wrong option has a trap and a skill has few, so any learner meets each of them again and again. What counts is how
 * far a trap is above its part of the wrong options of the questions that were missed.
 */
export function trapsOf(answers: readonly Answered[], { items, sheets }: Pick<TrainerPack, 'items' | 'sheets'>, skill: string): (TrapCount & { above: number })[] {
  const questions = new Map(items.map(item => [`${item.id} ${item.rev}`, item]));
  const counts = new Map<string, { fell: number; chances: number; last: number; expected: number; spread: number }>();
  for (const { t, ok, answer } of answers) {
    const given = (answer as AnswerEvent).given, item = questions.get(`${answer!.item} ${answer!.rev}`);
    if (!item || given === null) continue;
    const ways = wrongWays(item), trap = ok ? null : trapOf(item, given);
    for (const id of new Set(ways)) {
      if (id === null) continue;
      const count = counts.get(id) ?? { fell: 0, chances: 0, last: 0, expected: 0, spread: 0 };
      counts.set(id, count);
      count.chances += 1;
      if (ok) continue;
      const part = ways.filter(way => way === id).length / ways.length;
      count.expected += part;
      count.spread += part * (1 - part);
      if (trap === id) { count.fell += 1; count.last = t; }
    }
  }
  const words = new Map(sheets.find(sheet => sheet.skill === skill)?.traps.map(({ id, wrong }) => [id, wrong]));
  return [...counts].flatMap(([trap, { fell, chances, last, expected, spread }]) => {
    const above = fell - expected, wrong = words.get(trap);
    return wrong !== undefined && fell >= OFTEN && above > Math.sqrt(spread) ? [{ skill, trap, words: wrong, fell, chances, last, above }] : [];
  }).sort((a, b) => b.above - a.above);
}

/** The traps over the skills that were missed most, the one furthest above its part first. Loads one pack after the other. */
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
    .filter(({ wrong }) => wrong >= OFTEN).sort((a, b) => b.wrong - a.wrong).slice(0, LOOKED_AT);
  const found: ReturnType<typeof trapsOf> = [];
  let failed = false;
  for (const { skill, given } of missed) {
    const held = index.packs.find(({ skills }) => skills.includes(skill))?.id;
    if (held === undefined || !going()) continue;
    try {
      found.push(...trapsOf(given, await pack(held), skill));
    } catch {
      failed = true;
    }
  }
  return { failed, traps: found.sort((a, b) => b.above - a.above).map(({ skill, trap, words, fell, chances, last }) => ({ skill, trap, words, fell, chances, last })) };
}
