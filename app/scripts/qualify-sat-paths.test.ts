import { describe, expect, it } from 'vitest';
import { qualifies } from './qualify-sat-paths.ts';

describe('SAT qualification gate', () => {
  it.each([
    [0, 0, 1, true, true, ['paths', 'regressions', 'negative']],
    [1, 0, 1, true, false, ['paths']],
    [0, 1, 1, true, false, ['paths', 'regressions']],
    [0, 0, 0, false, false, ['paths', 'regressions', 'negative']],
    [0, 0, 1, false, false, ['paths', 'regressions', 'negative']],
    [0, 0, 2, true, false, ['paths', 'regressions', 'negative']],
    [0, 0, null, true, false, ['paths', 'regressions', 'negative']],
  ] as const)('handles stage exits %s/%s/%s with the seeded assertion %s', (paths, regressions, negative, seededAssertionFailed, passed, order) => {
    const exits = { paths, regressions, negative };
    const stages: string[] = [];
    expect(qualifies(stage => {
      stages.push(stage);
      return { exit: exits[stage], seededAssertionFailed };
    })).toBe(passed);
    expect(stages).toEqual(order);
  });
});
