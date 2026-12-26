// The learner's answers as the log holds them, for the screens that show single answers, sets, days and numbers.
// Strengths and due dates come from `foldLearner` alone.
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
  /** No earlier answer to the same question is in the log, counted or not. */
  first: boolean;
}
export interface History {
  /** Oldest first. */
  answers: Answered[];
  sheets: { t: number; ms: number }[];
  sets: Map<string, SetPlan>;
  /** Of a history read from a day on: when each skill was last asked before that day, resets and withdrawn questions apart. */
  before: Map<string, number>;
}

export function isVoid({ voids }: TrainerIndex, item: string, rev: number): boolean {
  return voids.some(({ id, revs }) => id === item && (revs === 'all' || revs.includes(rev)));
}

const READ = new Set(['answer', 'evidence', 'reset', 'set_start', 'sheet']);
/** A field of a line of an answer, without reading the rest of it: a long log has very many. No text can hold the mark, since its quotes are escaped. */
function field(raw: string, name: 'item' | 'skill' | 'set'): string {
  const mark = `"${name}":"`, from = raw.indexOf(mark) + mark.length;
  return from < mark.length ? (JSON.parse(raw) as AnswerEvent)[name] : raw.slice(from, raw.indexOf('"', from));
}

/**
 * Reads `lines` in their merged order. Which records count is the rule of ADR 0010 section 3.8, as `foldLearner` applies
 * it: the model gives only how many, and `history.test.ts` holds the two together.
 *
 * With `since`, only what was recorded from then on is given, each record exactly as in the whole history. That takes a
 * small part of the time, since the lines before it are looked at for the few things that reach past it.
 */
export function readHistory(lines: readonly Line[], index: TrainerIndex, since = 0): History {
  const known = new Set(index.skills.map(({ id }) => id));
  const history: History = { answers: [], sheets: [], sets: new Map(), before: new Map() };
  const resets = new Map<string, number>();
  const records: [Line, TrainerEvent][] = [];
  const old: Line[] = [];
  for (const line of lines) {
    if (line.v !== 1 || !READ.has(line.type)) continue;
    if (line.t < since && line.type !== 'reset') { if (line.type === 'answer') old.push(line); continue; }
    const record = JSON.parse(line.raw) as TrainerEvent;
    records.push([line, record]);
    if (record.type === 'reset') for (const [dev, seq] of Object.entries(record.upto)) {
      const bound = `${record.scope} ${dev}`;
      resets.set(bound, Math.max(seq, resets.get(bound) ?? 0));
    }
  }
  const covers = (scope: string, { dev, seq }: Line) => seq <= (resets.get(`${scope} ${dev}`) ?? 0);

  /** The sets in which each question was answered. */
  const shown = new Map<string, string>();
  if (old.length) {
    const wanted = new Set(records.map(([, record]) => record.type === 'answer' ? record.item : ''));
    const withdrawn = new Set(index.voids.map(({ id }) => id));
    for (let k = old.length - 1; k >= 0; k -= 1) {
      const line = old[k], item = field(line.raw, 'item'), skill = field(line.raw, 'skill');
      if (wanted.has(item)) shown.set(item, `${shown.get(item) ?? ''} ${field(line.raw, 'set')}`);
      if (known.has(skill) && !history.before.has(skill) && !covers('all', line) && !covers(skill, line)
        && !(withdrawn.has(item) && isVoid(index, item, (JSON.parse(line.raw) as AnswerEvent).rev))) history.before.set(skill, line.t);
    }
  }

  for (const [line, record] of records) {
    const { id, t } = line;
    if (t < since) continue;
    if (record.type === 'sheet') history.sheets.push({ t, ms: record.ms });
    if (record.type === 'set_start') {
      const { set, mode, minutes, program, skills } = record;
      history.sets.set(set, { set, mode, minutes, program, skills });
    }
    if (record.type !== 'answer' && record.type !== 'evidence') continue;
    const { skill, d, ok } = record;
    const reset = covers('all', line) || covers(skill, line);
    const answer = record.type === 'answer' ? record : null;
    const sets = answer ? shown.get(answer.item) : undefined;
    const voided = !!answer && isVoid(index, answer.item, answer.rev);
    const repeated = !!sets && sets.includes(answer!.set);
    if (answer) shown.set(answer.item, sets === undefined ? answer.set : `${sets} ${answer.set}`);
    history.answers.push({ id, t, skill, d, ok, answer, voided, repeated, reset, first: !!answer && sets === undefined, counts: known.has(skill) && !reset && !voided && !repeated });
  }
  return history;
}
