// The learner's answers as the log holds them, for the screens that show single answers, sets and days. Strengths and
// due dates come from `foldLearner` alone.
import type { AnswerEvent, Difficulty, Line, SetPlan, TrainerEvent, TrainerIndex } from '../../../trainer/types';

export interface Answered {
  /** The id of the record. */
  id: string;
  t: number;
  skill: string;
  /** Null for a mock question whose level is not known. */
  d: Difficulty | null;
  ok: boolean;
  /** Null for a question of a mock exam, which the Trainer never shows. */
  answer: AnswerEvent | null;
  /** The question was withdrawn as wrong. */
  voided: boolean;
  /** An earlier answer to the same question stands in the same set. */
  repeated: boolean;
  /** A reset covers it. */
  reset: boolean;
  /** It is one of the `n` of its skill. */
  counts: boolean;
}
export interface History {
  /** Oldest first. */
  answers: Answered[];
  sheets: { t: number; ms: number }[];
  sets: Map<string, SetPlan>;
}

export function isVoid({ voids }: TrainerIndex, item: string, rev: number): boolean {
  return voids.some(({ id, revs }) => id === item && (revs === 'all' || revs.includes(rev)));
}

/**
 * Reads `lines` in their merged order. Which records count is the rule of ADR 0010 section 3.8, as `foldLearner` applies
 * it: the model gives only how many, and `history.test.ts` holds the two together. With `about`, the id of a skill, a
 * set or a record, only the records that name it are sure to be there: most of a long log need not be parsed for them.
 */
export function readHistory(lines: readonly Line[], index: TrainerIndex, about = ''): History {
  const known = new Set(index.skills.map(({ id }) => id));
  const history: History = { answers: [], sheets: [], sets: new Map() };
  const resets = new Map<string, number>();
  const records: [Line, TrainerEvent][] = [];
  for (const line of lines) {
    if (line.v !== 1 || !['answer', 'evidence', 'reset', 'set_start', 'sheet'].includes(line.type)) continue;
    if (line.type !== 'reset' && !line.raw.includes(about)) continue;
    const record = JSON.parse(line.raw) as TrainerEvent;
    records.push([line, record]);
    if (record.type === 'reset') for (const [dev, seq] of Object.entries(record.upto)) {
      const bound = `${record.scope} ${dev}`;
      resets.set(bound, Math.max(seq, resets.get(bound) ?? 0));
    }
  }
  const shown = new Set<string>();
  for (const [{ id, dev, seq, t }, record] of records) {
    if (record.type === 'sheet') history.sheets.push({ t, ms: record.ms });
    if (record.type === 'set_start') {
      const { set, mode, minutes, program, skills } = record;
      history.sets.set(set, { set, mode, minutes, program, skills });
    }
    if (record.type !== 'answer' && record.type !== 'evidence') continue;
    const { skill, d, ok } = record;
    const reset = seq <= Math.max(resets.get(`all ${dev}`) ?? 0, resets.get(`${skill} ${dev}`) ?? 0);
    const answer = record.type === 'answer' ? record : null;
    const showing = answer && `${answer.set} ${answer.item}`;
    const voided = !!answer && isVoid(index, answer.item, answer.rev);
    const repeated = !!showing && shown.has(showing);
    if (showing) shown.add(showing);
    history.answers.push({ id, t, skill, d, ok, answer, voided, repeated, reset, counts: known.has(skill) && !reset && !voided && !repeated });
  }
  return history;
}
