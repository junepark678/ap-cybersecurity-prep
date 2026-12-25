import type { TrainerNav } from '../../src/shell/trainer-nav';
import type { FakeEventLog } from '../../src/trainer/fakes';

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
declare global {
  interface Window { trainer?: { nav: TrainerNav; log: FakeEventLog; control: { refuseToOpen: boolean } } }
}

export {};
