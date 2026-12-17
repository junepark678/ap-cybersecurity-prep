import { createEngine, type Engine, type QuestionPackage, type Snapshot } from '../engine';
import { createExamDataLoader, type ExamDataLoader } from '../content/loader';
import type { CatalogueEntry } from '../content/types';
import { attachStorage, browserDependencies, createLocalStorage, type AttemptStore } from '../storage';
import { commitResponseInput, createSaveStatusStore, type SaveStatusStore } from './hooks/response-editor';

/** A sitting the shell has opened: its engine, its question package and the storage binding that saves it. */
export interface Sitting {
  warningOnRestore: boolean;
  engine: Engine;
  entry: CatalogueEntry;
  questions: QuestionPackage;
  storage: ReturnType<typeof attachStorage>;
  /** The storage binding's last reported status, for the response boxes' autosave caption (DEC-58). */
  saveStatus: SaveStatusStore;
  dispose(): void;
}

/**
 * Page lifecycle events on which the storage binding saves. A listener that reads unfinished response input into the
 * engine is registered on each before the binding attaches its own, so it runs first (docs/app/editor.md, Time-up).
 */
const LIFECYCLE: [target: 'document' | 'window', type: string][] = [
  ['document', 'visibilitychange'], ['window', 'pagehide'], ['window', 'pageshow'], ['window', 'blur'],
];
function commitOnLifecycle(): () => void {
  // A host without a page (the unit tests in Node) has no lifecycle to follow.
  if (typeof document === 'undefined' || typeof window === 'undefined') return () => undefined;
  const targets = { document, window };
  for (const [target, type] of LIFECYCLE) targets[target].addEventListener(type, commitResponseInput);
  return () => { for (const [target, type] of LIFECYCLE) targets[target].removeEventListener(type, commitResponseInput); };
}

type Candidate = { record: Snapshot; entry: CatalogueEntry; seen: number };

const isObject = (value: unknown): value is Record<string, unknown> => !!value && typeof value === 'object' && !Array.isArray(value);

/**
 * The phases this build draws: Section I's working screens and its review page (#76), the Section I intro and the
 * Section II working screen with its directions (#81), and the scheduled break between them (#91).
 */
function framed(phase: unknown): boolean {
  return isObject(phase) && (phase.kind === 'sectionIntro' || phase.kind === 'break' ||
    ((phase.kind === 'question' || phase.kind === 'review') && (phase.section === 'I' || phase.section === 'II')));
}

/**
 * The stored sitting to reopen when the page loads: among records of exams in the catalogue (same id and hash) whose
 * saved phase is a framed screen, the one that observed the clock last. The engine validates the record in full when
 * it is restored; this only chooses. Until B3.2 builds home and its Resume button (DEC-29), this is how a reload, and
 * a test that seeds storage before load (ADR 0001 section 1), comes back to the question it left.
 */
export function chooseRecord(store: { list(): string[]; read(id: string): unknown }, exams: readonly CatalogueEntry[]): { record: Snapshot; entry: CatalogueEntry } | null {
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
 * Loads only questions and binds storage before restore so a deadline crossed while closed is saved immediately.
 * Resolves to null when there is nothing to reopen or the
 * engine refuses the record; the catalogue screen then stays.
 */
export async function openSitting(exams: readonly CatalogueEntry[], host: SessionHost = {}): Promise<Sitting | null> {
  const store = host.store ?? createLocalStorage();
  const chosen = chooseRecord(store, exams);
  if (!chosen) return null;
  const loader = host.loader ?? createExamDataLoader();
  const questions = await loader.questions(chosen.entry);
  const engine = createEngine((host.dependencies ?? browserDependencies)(id => (id === chosen.entry.id ? questions : undefined)));
  const saveStatus = createSaveStatusStore();
  const stopCommitting = commitOnLifecycle();
  const storage = attachStorage(engine, store, saveStatus.report);
  // Only a new crossing emits an event. A previously open notice stays silent.
  let warningOnRestore = false;
  const off = engine.on('fiveMinuteReached', () => { warningOnRestore = true; });
  // A different section may now be active in the owner's window.
  const initial = chosen.record.phase;
  const restored = storage.resume(chosen.record.attempt!.id, ({ phase, attempt }) =>
    framed(phase) && (initial.kind === 'break' ? phase.kind === 'break' :
      'section' in phase && 'section' in initial && phase.section === initial.section) &&
    attempt.examId === chosen.entry.id && attempt.examHash === chosen.entry.hash);
  off();
  if (!restored.ok) {
    storage.dispose();
    stopCommitting();
    return null;
  }
  return {
    engine, entry: chosen.entry, questions, storage, saveStatus, warningOnRestore,
    dispose: () => { commitResponseInput(); storage.dispose(); stopCommitting(); },
  };
}
