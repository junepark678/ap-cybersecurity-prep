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
  /** No earlier answer to the same question is in the log, counted or not. Only sure when the whole log or a whole skill was read. */
  first: boolean;
}
export interface History {
  /** Oldest first. */
  answers: Answered[];
  sheets: { t: number; ms: number }[];
  sets: Map<string, SetPlan>;
  /** Of a history read from a day on: when the skills asked since were last asked before it, resets and withdrawn questions apart. */
  before: Map<string, number>;
  /** All skills that were asked before that day, by the same rule. */
  older: Set<string>;
}

export function isVoid({ voids }: TrainerIndex, item: string, rev: number): boolean {
  return voids.some(({ id, revs }) => id === item && (revs === 'all' || revs.includes(rev)));
}

/** The set in which an answer was given, by the id of its record. */
export function setOf(lines: readonly Line[], id: string): string {
  const line = lines.find(found => found.id === id);
  return line?.type === 'answer' ? (JSON.parse(line.raw) as AnswerEvent).set : id;
}

const READ = new Set(['answer', 'evidence', 'reset', 'set_start', 'sheet']);
const MARKS = { item: '"item":"', skill: '"skill":"', set: '"set":"' } as const;
/** A field of a line of an answer, without reading the rest of it: a long log has very many. No text can hold the mark, since its quotes are escaped. */
function field(raw: string, name: keyof typeof MARKS): string {
  const mark = MARKS[name], at = raw.indexOf(mark), from = at + mark.length;
  return at < 0 ? (JSON.parse(raw) as AnswerEvent)[name] : raw.slice(from, raw.indexOf('"', from));
}

/**
 * Reads `lines` in their merged order. Which records count is the rule of ADR 0010 section 3.8, as `foldLearner` applies
 * it: the model gives only how many, and `history.test.ts` holds the two together. With `about`, the id of a skill or
 * a set, only the records that name it are sure to be there: most of a long log need not be parsed for them. A single
 * answer is read with its set (`setOf`), since an earlier answer in that set decides whether it counts.
 *
 * With `since`, only what was recorded from then on is given, each record exactly as in the whole history. That takes a
 * small part of the time, since the lines before it are looked at for the few things that reach past it.
 */
export function readHistory(lines: readonly Line[], index: TrainerIndex, about = '', since = 0): History {
  const known = new Set(index.skills.map(({ id }) => id));
  const history: History = { answers: [], sheets: [], sets: new Map(), before: new Map(), older: new Set() };
  const resets = new Map<string, number>();
  const records: [Line, TrainerEvent][] = [];
  const old: Line[] = [];
  for (const line of lines) {
    if (line.v !== 1 || !READ.has(line.type)) continue;
    if (line.type !== 'reset' && !line.raw.includes(about)) continue;
    if (line.t < since && line.type !== 'reset') { if (line.type === 'answer') old.push(line); continue; }
    const record = JSON.parse(line.raw) as TrainerEvent;
    records.push([line, record]);
    if (record.type === 'reset') for (const [dev, seq] of Object.entries(record.upto)) {
      const bound = `${record.scope} ${dev}`;
      resets.set(bound, Math.max(seq, resets.get(bound) ?? 0));
    }
  }
  const covers = (scope: string, { dev, seq }: Line) => resets.size > 0 && seq <= (resets.get(`${scope} ${dev}`) ?? 0);

  /** The sets in which each question was answered. Of the days before `since`, only those that go on after it. */
  const shown = new Map<string, string>();
  if (old.length) {
    const wanted = new Set<string>(), going = new Set<string>(), skills = new Set<string>(), withdrawn = new Set(index.voids.map(({ id }) => id));
    const begun = new Set<string>(), settled = new Set<string>();
    for (const [, record] of records) {
      if (record.type !== 'answer') continue;
      wanted.add(record.item);
      if (known.has(record.skill)) skills.add(record.skill);
      // A set whose first answer since is its first of all has none before.
      if (!begun.has(record.set) && record.n > 1) going.add(record.set);
      begun.add(record.set);
    }
    for (let k = old.length - 1; k >= 0; k -= 1) {
      const line = old[k], { raw } = line, item = field(raw, 'item');
      if (wanted.has(item)) {
        const set = going.size ? field(raw, 'set') : '';
        if (going.has(set)) shown.set(item, `${shown.get(item) ?? ''} ${set}`);
        else if (!shown.has(item)) shown.set(item, '');
      }
      // The latest answer to a skill says all there is to know. Its other questions are met again and again.
      if (settled.has(item)) continue;
      const skill = field(raw, 'skill');
      if (history.older.has(skill) || !known.has(skill)) settled.add(item);
      else if (!covers('all', line) && !covers(skill, line)
        && !(withdrawn.has(item) && isVoid(index, item, (JSON.parse(raw) as AnswerEvent).rev))) {
        history.older.add(skill);
        if (skills.has(skill)) history.before.set(skill, line.t);
      }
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
