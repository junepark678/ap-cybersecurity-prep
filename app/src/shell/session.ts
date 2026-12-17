import { createEngine, type Engine, type QuestionPackage, type Snapshot } from '../engine';
import { createExamDataLoader, type ExamDataLoader } from '../content/loader';
import type { CatalogueEntry } from '../content/types';
import { attachStorage, browserDependencies, createLocalStorage, type AttemptStore, type SaveStatus } from '../storage';

/**
 * What storage last reported for the open sitting (DEC-30): null until the first write is tried, `saved` only once
 * storage accepted it. Screens read it to word the save line and never infer a save from anything else.
 */
export interface SaveState {
  readonly status: SaveStatus | null;
  subscribe(listener: () => void): () => void;
}

/** A sitting the shell has opened: its engine, its question package and the storage binding that saves it. */
export interface Sitting {
  engine: Engine;
  entry: CatalogueEntry;
  questions: QuestionPackage;
  storage: ReturnType<typeof attachStorage>;
  save: SaveState;
  dispose(): void;
}

/** A save state and the reporter attachStorage calls. */
export function saveState(): SaveState & { report(status: SaveStatus): void } {
  let status: SaveStatus | null = null;
  const listeners = new Set<() => void>();
  return {
    get status() { return status; },
    report(next) { status = next; for (const listener of [...listeners]) listener(); },
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
  };
}

type Candidate = { record: Snapshot; entry: CatalogueEntry; seen: number };

const isObject = (value: unknown): value is Record<string, unknown> => !!value && typeof value === 'object' && !Array.isArray(value);

/**
 * The stored phases this build reopens on load: the working screens and review pages of either section. Section I's
 * are framed (#76); a Section II record is reopened so that its deadline is reconciled and, once passed, the
 * completion screen opens (DEC-29, practice-and-results "II expires, including while closed"). Section II's own
 * screens belong to B3.4 and show the pending screen until then.
 */
function framed(phase: unknown): boolean {
  return isObject(phase) && (phase.kind === 'question' || phase.kind === 'review') && (phase.section === 'I' || phase.section === 'II');
}

/** A finished attempt as the home screen lists it (#94). */
export interface FinishedAttempt { id: string; examId: string; studentName: string; seen: number }

/**
 * The finished attempts of exams in the catalogue (same id and hash), latest observation first. Home shows them as
 * completed with a Results control; it shows no scores (practice-and-results, "Attempts and privacy").
 */
export function finishedAttempts(store: Pick<AttemptStore, 'list' | 'read'>, exams: readonly CatalogueEntry[]): FinishedAttempt[] {
  const found: FinishedAttempt[] = [];
  for (const id of store.list()) {
    const record = store.read(id);
    if (!isObject(record) || record.version !== 1 || !isObject(record.phase) || record.phase.kind !== 'finished' || !isObject(record.attempt)) continue;
    const { examId, examHash, studentName, lastObservedNow } = record.attempt;
    if (record.attempt.id !== id || typeof studentName !== 'string' || typeof lastObservedNow !== 'number' || !Number.isFinite(lastObservedNow)) continue;
    if (!exams.some(exam => exam.id === examId && exam.hash === examHash)) continue;
    found.push({ id, examId: examId as string, studentName, seen: lastObservedNow });
  }
  return found.sort((a, b) => b.seen - a.seen || a.id.localeCompare(b.id));
}

/**
 * The stored sitting to reopen when the page loads: among records of exams in the catalogue (same id and hash) whose
 * saved phase is a framed screen, the one that observed the clock last. The engine validates the record in full when
 * it is restored; this only chooses. Until B3.2 builds home and its Resume button (DEC-29), this is how a reload, and
 * a test that seeds storage before load (ADR 0001 section 1), comes back to the question it left.
 */
export function chooseRecord(store: Pick<AttemptStore, 'list' | 'read'>, exams: readonly CatalogueEntry[]): { record: Snapshot; entry: CatalogueEntry } | null {
  let best: Candidate | null = null;
  for (const id of store.list()) {
    const record = store.read(id);
    if (!isObject(record) || record.version !== 1 || !framed(record.phase) || !isObject(record.attempt)) continue;
    const { examId, examHash, lastObservedNow } = record.attempt;
    const entry = exams.find(exam => exam.id === examId && exam.hash === examHash);
    if (!entry || typeof lastObservedNow !== 'number' || !Number.isFinite(lastObservedNow)) continue;
    if (!best || lastObservedNow >= best.seen) best = { record: record as unknown as Snapshot, entry, seen: lastObservedNow };
  }
  return best && { record: best.record, entry: best.entry };
}

export interface SessionHost {
  store?: AttemptStore;
  loader?: ExamDataLoader;
  /** The clock and id source; the browser's by default (B0.5). */
  dependencies?: typeof browserDependencies;
}

/**
 * Reopens the chosen stored sitting: loads its exam's questions (never its answers), restores the engine from the
 * record and binds storage so every later change is saved. Resolves to null when there is nothing to reopen or the
 * engine refuses the record; the catalogue screen then stays.
 */
export async function openSitting(exams: readonly CatalogueEntry[], host: SessionHost = {}): Promise<Sitting | null> {
  const store = host.store ?? createLocalStorage();
  const chosen = chooseRecord(store, exams);
  if (!chosen) return null;
  const loader = host.loader ?? createExamDataLoader();
  const questions = await loader.questions(chosen.entry);
  const engine = createEngine((host.dependencies ?? browserDependencies)(id => (id === chosen.entry.id ? questions : undefined)));
  if (!engine.restore(chosen.record).ok) return null;
  const save = saveState();
  const storage = attachStorage(engine, store, save.report);
  return { engine, entry: chosen.entry, questions, storage, save, dispose: () => storage.dispose() };
}
