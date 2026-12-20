import type { VersionedAnswers } from '../content/types';

/**
 * What can be self-marked (#361), in one place so the session's commands, the snapshot's restore check and the results
 * model agree. A written question is typed or paper and not pretest. Its rubric is usable when the criteria have
 * distinct kebab-case names and whole-number points that add up to the question's declared points.
 */

/** The shape a criterion's id must have: the snapshot stores it as an object key. */
export const criterionName = /^[a-z0-9]+(?:-[a-z0-9]+)*$/;

type Answer = VersionedAnswers['items'][string];
export type RubricCriterion = NonNullable<NonNullable<Answer['scoring']>['criteria']>[number];

/** Whether an item of the plan is written and so can carry a rubric. Keyed and pretest items never do. */
export const isWritten = (item: { kind: string; pretest?: boolean }) => (item.kind === 'typed' || item.kind === 'paper') && item.pretest !== true;

/** The criteria of a usable rubric, or null: no criteria, repeated or unsuitable ids, or points that do not add up. */
export function usableRubric(answer: Answer | undefined): readonly RubricCriterion[] | null {
  const scoring = answer?.scoring;
  const criteria = scoring?.criteria;
  if (!scoring || !criteria?.length || new Set(criteria.map(criterion => criterion.id)).size !== criteria.length ||
      !criteria.every(criterion => criterionName.test(criterion.id) && Number.isSafeInteger(criterion.points) && criterion.points >= 0)) return null;
  const total = criteria.reduce((sum, criterion) => sum + criterion.points, 0);
  return Number.isSafeInteger(total) && total === scoring.points ? criteria : null;
}
