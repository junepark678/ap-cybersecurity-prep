import type { AnswersData, Attempt, Decision, QuestionPackage, Results, Tally } from './types';
import { option, ruleId } from './validation';

type Part = AnswersData['scoring']['parts'][number];

// Rule ids are unique only within a (part, subpart) pair.
export function criterionId(part: Pick<Part, 'part' | 'sub'>, rule: string): string {
  return [part.part, part.sub, rule].filter(Boolean).join('.');
}

export function withScores(results: Results, criteria: Record<string, Decision>): Results {
  const values = Object.values(criteria);
  const frqPoints = values.filter(value => value === 1).length;
  const { correct, total } = results.mcq;
  // Keep the 70/30 weights over a common denominator until the final division.
  const fraction = values.length === 14 && !values.includes(null) ? {
    numerator: 70 * correct * 14 + 30 * frqPoints * total,
    denominator: total * 14
  } : null;
  const composite = fraction ? fraction.numerator / fraction.denominator : null;
  return { ...results, criteria, frqPoints, fraction, composite };
}

export function displayComposite({ fraction }: Results): string | null {
  if (!fraction) return null;
  const { numerator, denominator } = fraction;
  const hundredths = Math.floor((200 * numerator + denominator) / (2 * denominator));
  return Math.floor(hundredths / 100) + '.' + String(hundredths % 100).padStart(2, '0');
}

/** Takes the loader's validated answers only at results. No key is retained. */
export function score(attempt: Attempt, answers: AnswersData, pack: QuestionPackage): Results | null {
  const total = Object.keys(attempt.questions).length;
  const parts = pack.section2.parts;
  if (!Array.isArray(answers?.keys) || answers.keys.length !== total ||
      !Array.isArray(answers.alignment) || answers.alignment.length !== total ||
      !Array.isArray(answers.scoring?.parts) || answers.scoring.parts.length !== parts.length) return null;

  const results: Results = {
    mcq: { correct: 0, total }, byUnit: {}, bySkill: {}, bySkillCategory: {},
    criteria: {}, frqPoints: 0, fraction: null, composite: null
  };
  function count(group: Record<string, Tally>, key: string, correct: boolean) {
    const tally = group[key] ??= { correct: 0, total: 0 };
    tally.total++;
    if (correct) tally.correct++;
  }
  for (const [i, row] of answers.alignment.entries()) {
    const key = answers.keys[i];
    if (key?.number !== i + 1 || row?.number !== i + 1 || !option(key.key) ||
        typeof row.unit !== 'string' || !/^[1-5]$/.test(row.unit) ||
        typeof row.skill !== 'string' || !/^[1-4]\.[A-Z]$/.test(row.skill) ||
        Number(row.skill[0]) !== row.skill_category) return null;
    const correct = attempt.questions[row.number].selected === key.key;
    if (correct) results.mcq.correct++;
    count(results.byUnit, row.unit, correct);
    count(results.bySkill, row.skill, correct);
    count(results.bySkillCategory, String(row.skill_category), correct);
  }
  for (const [i, part] of answers.scoring.parts.entries()) {
    if (part?.part !== parts[i].part || part.sub !== parts[i].sub || part.points !== parts[i].points ||
        !Array.isArray(part.earn_rules)) return null;
    const ids = new Set<string>();
    let points = 0;
    for (const rule of part.earn_rules) {
      if (!ruleId(rule?.id) || ids.has(rule.id)) return null;
      ids.add(rule.id);
      if (rule.points === 0) continue;
      if (rule.points !== 1) return null;
      const id = criterionId(part, rule.id);
      if (id in results.criteria) return null;
      results.criteria[id] = attempt.decisions[id] ?? null;
      points++;
    }
    if (points !== part.points) return null;
  }
  if (Object.keys(attempt.decisions).some(id => !(id in results.criteria))) return null;
  return withScores(results, results.criteria);
}
