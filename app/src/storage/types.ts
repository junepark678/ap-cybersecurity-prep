// The storage adapter interface (B0.5). Fallbacks, revisions and writer ids, the multi-window
// rule, budgets and attempt files are B0.6 (#75) and build on this.
import type { Snapshot } from '../engine';

export interface AttemptSummary {
  id: string;
  examId: string;
  studentName: string;
  /** `finished` once the snapshot's phase is `finished`. */
  status: 'inProgress' | 'finished';
  phase: Snapshot['phase']['kind'];
  savedAt: number;
  revision: number;
}

export interface StoredRecord {
  v: 1;
  revision: number;
  savedAt: number;
  /** Unchecked: the engine validates it on restore. */
  snapshot: unknown;
}

export type WriteOutcome =
  | { ok: true; revision: number }
  | { ok: false; error: 'unavailable' | 'quota' | 'failed' };

export interface AttemptStore {
  readonly kind: 'memory' | 'local';
  /** False when the backing store cannot be used at all; every write then reports `unavailable`. */
  readonly available: boolean;
  /** Attempts newest first. */
  list(): AttemptSummary[];
  read(id: string): StoredRecord | null;
  write(snapshot: Snapshot): WriteOutcome;
  remove(id: string): boolean;
}

export type SaveStatus = 'saved' | 'pending' | 'failed' | 'unavailable';
