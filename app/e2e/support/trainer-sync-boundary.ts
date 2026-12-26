import type { TrainerNav } from '../../src/shell/trainer-nav';
import type { fakePrivateStore, fakeSyncFolder } from '../../src/trainer/fakes';
import type { DeviceLog, NewEvent } from '../../src/trainer/types';

export interface SyncControl {
  store: ReturnType<typeof fakePrivateStore>;
  folder: ReturnType<typeof fakeSyncFolder>;
  /** What the system calls the folder that is or will be chosen, and what lies one level down in it. */
  label: string;
  nested: string | null;
  /** Whether the folder holds Syncthing's marker. */
  marker: boolean;
  /** What the folder chooser gives. With `wait` it stays open until `settle` is called. */
  chooser: 'picked' | 'cancelled' | 'refuse' | 'wait';
  chooserOpen: number;
  settle: ((result: 'picked' | 'cancelled') => void) | null;
  nav?: TrainerNav;
  log(): DeviceLog;
  answer(n?: number): Promise<void>;
  answerOf(n: number): NewEvent;
  other(name: string, seed: number, count: number, last: number): Promise<string>;
  tick(ms: number): void;
  /** The app comes to the foreground, which starts a pass. */
  pass(): void;
  /** The app is closed and opened again, over the same files. */
  relaunch(): Promise<void>;
}

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
declare global {
  interface Window { sync?: SyncControl }
}
