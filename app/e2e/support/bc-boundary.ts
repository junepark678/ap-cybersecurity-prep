import type { CalculatorSession, SessionUpdate } from '../../src/calculator/session';
import type { createPlanSession } from '../../src/engine/plan-session';

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
export interface BoundaryHarness {
  session: ReturnType<typeof createPlanSession>;
  calculator: CalculatorSession;
  updates: SessionUpdate[];
  setTime(value: number): void;
}

declare global {
  interface Window { bcBoundary?: BoundaryHarness }
}
