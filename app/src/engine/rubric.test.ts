import { expect, it } from 'vitest';
import cases from '../../../tests/fixtures/rubric-eligibility.json';
import type { VersionedAnswers } from '../content/types';
import { isWritten, usableRubric } from './rubric';

for (const { name, item, answer, total, rubric } of cases) {
  it(name, () => {
    const criteria = isWritten(item) ? usableRubric(answer as VersionedAnswers['items'][string]) : null;
    expect(Boolean(criteria)).toBe(rubric);
    const points = item.pretest ? 0 : answer.key ? 1 :
      criteria?.reduce((sum, criterion) => sum + criterion.points, 0) ?? 0;
    expect(points).toBe(total);
  });
}
