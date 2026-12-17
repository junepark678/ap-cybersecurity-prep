import type { AnswersData } from './types';

type Part = AnswersData['scoring']['parts'][number];

// Rule ids are unique only within a (part, subpart) pair. Both scoring
// and the build's import membership check use this exact qualification.
export function criterionId(part: Pick<Part, 'part' | 'sub'>, rule: string): string {
  return [part.part, part.sub, rule].filter(Boolean).join('.');
}
