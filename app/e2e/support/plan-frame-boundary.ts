import type { PlanSession } from '../../src/engine/plan-session';

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
declare global {
  interface Window { planFrame?: { session: PlanSession; control: { refuse: boolean } } }
}

export {};
