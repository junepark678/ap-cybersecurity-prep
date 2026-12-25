import type { TrainerNav } from '../../src/shell/trainer-nav';
import type { SetView, Step } from '../../src/trainer/set';

export interface DroppedControl {
  nav: TrainerNav;
  /** The sync folder's files by path. */
  files: Map<string, string>;
  /** The app comes to the foreground, which starts a pass. */
  pass(): void;
  /** Puts a file into the folder that was last written an hour ago. */
  old(path: string, text: string): Promise<void>;
  /** Closes the app and opens it again, over what it has stored. */
  restart(): Promise<void>;
  /** Stops the folder from answering a listing, until `release`. */
  hold(): void;
  release(): void;
  /** Gives the folder another state, as when it is moved away. */
  state(next: 'ready' | 'missing'): void;
  /** Starts a set that asks these questions, and opens it. */
  ask(steps: Step[]): Promise<boolean>;
  view(): SetView;
  lines(type: string): Record<string, unknown>[];
}

// Declared in an included .ts file: the tsconfig leaves .tsx helpers out of the specs' program.
declare global {
  interface Window { dropped?: DroppedControl; FOLDER?: Record<string, string> }
}
