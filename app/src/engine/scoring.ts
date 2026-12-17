// Results: MCQ count from the answers object, per-unit and per-skill tallies, self-scored FRQ
// criteria and the composite percentage. Arithmetic is exact (integer numerator and denominator);
// only `formatPercent` rounds, and only for display.
import type { QuestionRecord } from '../contracts/attempt';
import type { Composite, CriterionResult, Results, Tally } from '../contracts/results';
import type { ExamAnswers } from '../content/types';
import type { ExamShape } from './exam';
import { hasOwn } from './validate';

/** Section weights in percent, from specs/exam-format.md (Section I 70%, Section II 30%). */
export const SECTION_WEIGHTS = Object.freeze({ I: 70, II: 30 });

export function criterionId(part: string, sub: string | null, rule: string): string {
  return `${sub === null ? part : `${part}.${sub}`}/${rule}`;
}

/** Every one-point earn rule, in package order. Each is one self-scored criterion. */
export function criteriaOf(answers: ExamAnswers): Omit<CriterionResult, 'value'>[] {
  return answers.scoring.parts.flatMap((part) => part.earn_rules
    .filter((rule) => rule.points === 1)
    .map((rule) => ({ id: criterionId(part.part, part.sub, rule.id), part: part.part, sub: part.sub, rule: rule.id })));
}

/** Whether an answers object belongs to this exam's question part; null when it does. */
export function answersProblem(shape: ExamShape, answers: unknown): string | null {
  const a = answers as ExamAnswers;
  if (typeof a !== 'object' || a === null || !Array.isArray(a.keys) || !Array.isArray(a.alignment) ||
    typeof a.scoring !== 'object' || a.scoring === null || !Array.isArray(a.scoring.parts)) return 'answers: not an answers object';
  const numbers = shape.questionNumbers.join(',');
  if (a.keys.map((key) => key.number).join(',') !== numbers) return 'answers.keys: do not list the exam questions';
  if (a.alignment.map((row) => row.number).join(',') !== numbers) return 'answers.alignment: does not list the exam questions';
  const parts: string[] = [];
  for (const part of a.scoring.parts) if (!parts.includes(part.part)) parts.push(part.part);
  if (parts.join(',') !== shape.parts.join(',')) return 'answers.scoring.parts: do not match the exam parts';
  const ids = criteriaOf(a).map((criterion) => criterion.id);
  if (new Set(ids).size !== ids.length) return 'answers.scoring.parts: repeated criterion id';
  if (!ids.length) return 'answers.scoring.parts: no criteria';
  return null;
}

/** The composite as an exact fraction of 100, or null while either total is zero. */
export function composite(mcqCorrect: number, mcqTotal: number, frqEarned: number, frqTotal: number): Composite {
  // percent = 70 * mcq / mcqTotal + 30 * frq / frqTotal over the common denominator.
  const numerator = SECTION_WEIGHTS.I * mcqCorrect * frqTotal + SECTION_WEIGHTS.II * frqEarned * mcqTotal;
  const denominator = mcqTotal * frqTotal;
  return { numerator, denominator, percent: numerator / denominator };
}

/** Round half up to `places` decimals using integer arithmetic on the exact fraction. */
export function formatPercent(value: Composite, places = 2): string {
  const scale = 10 ** places;
  const scaled = Math.floor((2 * value.numerator * scale + value.denominator) / (2 * value.denominator));
  const whole = Math.floor(scaled / scale);
  return places ? `${whole}.${String(scaled % scale).padStart(places, '0')}` : String(whole);
}

function tally(rows: { key: string; correct: boolean }[]): Tally[] {
  const byKey = new Map<string, Tally>();
  for (const row of rows) {
    const entry = byKey.get(row.key) ?? { key: row.key, correct: 0, total: 0 };
    entry.total++;
    if (row.correct) entry.correct++;
    byKey.set(row.key, entry);
  }
  return [...byKey.values()].sort((a, b) => a.key.localeCompare(b.key, 'en', { numeric: true }));
}

export function computeResults(
  shape: ExamShape, questions: Readonly<Record<string, QuestionRecord>>, frqScores: Readonly<Record<string, 0 | 1>>, answers: ExamAnswers
): Results {
  const keyOf = new Map(answers.keys.map((entry) => [entry.number, entry.key]));
  const alignmentOf = new Map(answers.alignment.map((row) => [row.number, row]));
  const perQuestion = shape.questionNumbers.map((number) => {
    const selected = questions[String(number)]?.selected ?? null;
    return { number, selected, correct: selected !== null && selected === keyOf.get(number) };
  });
  const aligned = perQuestion.map((row) => ({ row, alignment: alignmentOf.get(row.number)! }));
  const criteria = criteriaOf(answers).map((criterion) => ({ ...criterion, value: hasOwn(frqScores, criterion.id) ? frqScores[criterion.id] : null }));
  const correct = perQuestion.filter((row) => row.correct).length;
  const scored = criteria.filter((criterion) => criterion.value !== null).length;
  const earned = criteria.filter((criterion) => criterion.value === 1).length;
  const complete = scored === criteria.length;
  return {
    mcq: {
      correct,
      answered: perQuestion.filter((row) => row.selected !== null).length,
      total: perQuestion.length,
      byUnit: tally(aligned.map(({ row, alignment }) => ({ key: alignment.unit, correct: row.correct }))),
      bySkillCategory: tally(aligned.map(({ row, alignment }) => ({ key: String(alignment.skill_category), correct: row.correct }))),
      bySkill: tally(aligned.map(({ row, alignment }) => ({ key: alignment.skill, correct: row.correct }))),
      questions: perQuestion
    },
    frq: { criteria, scored, earned, total: criteria.length, complete },
    composite: complete ? composite(correct, perQuestion.length, earned, criteria.length) : null
  };
}
