import type { TrainerNav } from '../../src/shell/trainer-nav';
import type { NativeError } from '../../src/native/types';
import type { FakeEventLog } from '../../src/trainer/fakes';
import type { EventLog } from '../../src/trainer/types';

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
declare global {
  interface Window {
    trainer?: { nav: TrainerNav; log: FakeEventLog; control: { refuseToOpen: boolean } };
    /** What the set harness (#532) lets a test break: private writes, and loading a pack. */
    trainerSet?: { failure: NativeError | null; delay: number; appends: number; packDelay: number; packFails: boolean; packLacks: string | null };
    /** The same harness' history and log, and how well its learner stands in a skill (#533). */
    trainerRun?: { nav: TrainerNav; log: EventLog; strength: (skill: string) => number };
  }
}

export {};
