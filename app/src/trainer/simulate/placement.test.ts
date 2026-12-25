// The simulation of TE1.3 (#530): placement by 500 synthetic learners a program.
import { beforeAll, describe } from 'vitest';
import { expectFloors, placementRuns } from './scenarios';

describe('placement, 500 learners a program', () => {
  let placed: Awaited<ReturnType<typeof placementRuns>>;
  beforeAll(async () => { placed = await placementRuns(); }, 600_000);
  expectFloors(() => placed);
});
