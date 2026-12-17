import type { AnswersData, Attempt, Decision, QuestionPackage, Results, Tally } from './types';

type Part = AnswersData['scoring']['parts'][number];

// Rule ids are unique only within a (part, subpart) pair.
export function criterionId(part: Pick<Part, 'part' | 'sub'>, rule: string): string {
  return [part.part, part.sub, rule].filter(Boolean).join('.');
}

export function withScores(results: Results, criteria: Record<string, Decision>): Results {
  const values = Object.values(criteria);
  const frqPoints = values.filter(value => value === 1).length;
  const { correct, total } = results.mcq;
  const composite = values.length === 14 && !values.includes(null)
    ? 70 * correct / total + 30 * frqPoints / 14
    : null;
  return { ...results, criteria, frqPoints, composite };
}

export function displayComposite(results: Results): string | null {
  return results.composite?.toFixed(2) ?? null;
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
    criteria: {}, frqPoints: 0, composite: null
  };
  function count(group: Record<string, Tally>, key: string, correct: boolean) {
    const tally = group[key] ??= { correct: 0, total: 0 };
    tally.total++;
    if (correct) tally.correct++;
  }
  for (const [i, row] of answers.alignment.entries()) {
    const key = answers.keys[i];
    if (key?.number !== i + 1 || row?.number !== i + 1 || !/^[A-D]$/.test(key.key) ||
        !/^[1-5]$/.test(row.unit) || !/^[1-4]\.[A-Z]$/.test(row.skill) ||
        row.skill[0] !== String(row.skill_category)) return null;
    const correct = attempt.questions[row.number].selected === key.key;
    if (correct) results.mcq.correct++;
    count(results.byUnit, row.unit, correct);
    count(results.bySkill, row.skill, correct);
    count(results.bySkillCategory, String(row.skill_category), correct);
  }
  for (const [i, part] of answers.scoring.parts.entries()) {
    if (part?.part !== parts[i].part || part.sub !== parts[i].sub || part.points !== parts[i].points ||
        !Array.isArray(part.earn_rules)) return null;
    let points = 0;
    for (const rule of part.earn_rules) {
      if (rule?.points === 0) continue;
      if (rule?.points !== 1 || !rule.id) return null;
      const id = criterionId(part, rule.id);
      if (id in results.criteria) return null;
      results.criteria[id] = attempt.results?.criteria[id] ?? null;
      points++;
    }
    if (points !== part.points) return null;
  }
  return withScores(results, results.criteria);
}
