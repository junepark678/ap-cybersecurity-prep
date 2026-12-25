// The simulation of TE1.3 (#530): 200 days of each learner, through the real set controller and fold.
import { beforeAll, describe, expect, it } from 'vitest';
import { longRuns } from './scenarios';

describe('200 days', () => {
  let runs: Awaited<ReturnType<typeof longRuns>>;
  beforeAll(async () => { runs = await longRuns(); }, 600_000);
  it('shows no item twice in a set', () => {
    for (const run of runs) expect(run.twiceInASet, run.name).toBe(0);
  });
  it('repeats no item within 30 days while its skill has unseen ones, save one missed 3 days or more before', () => {
    for (const run of runs) expect([run.rightAgain, run.missedTooSoon], run.name).toEqual([0, 0]);
  });
  it('asks no skill three times running', () => {
    for (const run of runs) expect(run.tripleInSet, run.name).toBe(0);
  });
  it('brings every retry three questions after its miss, as another item', () => {
    for (const run of runs) {
      expect(run.retriesDue, run.name).toBeGreaterThan(50);
      expect(run.retriesGiven, run.name).toBe(run.retriesDue);
    }
  });
});
