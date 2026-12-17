import { createEngine, type AttemptSnapshot, type Engine, type QuestionPackage, type Result } from '../engine';
import { createExamDataLoader, type ExamDataLoader } from '../content/loader';
import { formTitle } from '../content/exam-catalogue';
import type { AttemptFile } from '../components';
import type { CatalogueEntry, ExamAnswers } from '../content/types';
import {
  attachStorage, browserDependencies, createLocalStorage, downloadAttempt, sameRecord,
  type AttemptStore, type RecordIdentity, type SaveStatus
} from '../storage';
import { text } from '../text/catalogue';
import { commitResponseInput } from './hooks/response-editor';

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

type Binding = ReturnType<typeof attachStorage>;

/** One row of the attempt history, as home lists it: the binding's status and, when ready, the validated record. */
export interface AttemptListing {
  id: string;
  identity: RecordIdentity;
  memoryOnly: boolean;
  file?: AttemptFile;
  copies: AttemptFile[];
  status: 'ready' | 'unreadable' | 'unknownExam' | 'examChanged';
  snapshot?: NonNullable<ReturnType<Binding['read']>>;
  examId?: string;
  conflicts?: number;
}

export type ImportResult =
  | { kind: 'done'; id: string; memoryOnly: boolean }
  | { kind: 'error'; message: string }
  | { kind: 'confirm'; message: string; replace: () => Promise<ImportResult> };

/** The control home focuses when it opens: the exam whose setup was left, or the attempt just left (B3.1). */
export type ReturnFocus = { kind: 'choose'; id: string } | { kind: 'attempt'; id: string } | null;

/** The record Home listed: Resume and Results open exactly this attempt of exactly this exam build, or nothing. */
export interface AttemptIdentity { examId: string; examHash: string; record: RecordIdentity }

export interface SessionHost {
  store?: AttemptStore;
  loader?: ExamDataLoader;
  /** The clock and id source; the browser's by default (B0.5). */
  dependencies?: typeof browserDependencies;
  /** Writes an exported attempt; the browser download by default (B0.6). */
  download?: (json: string) => void;
}

/**
 * Everything one window holds for the whole of its life (storage contract, host integration): one engine, one storage
 * binding, the catalogue's exams and the question packages loaded so far. Questions load on demand, for an exam the
 * student chooses or one a stored attempt names, so listing never needs every exam and never asks for answers.
 * Nothing reopens on its own: home lists the history and the student resumes explicitly (DEC-29).
 */
export interface WindowSession {
  engine: Engine;
  saves: Binding;
  exams: readonly CatalogueEntry[];
  storageAvailable: boolean;
  /** Exams whose questions failed to load, with the loader's sentence. */
  examErrors: ReadonlyMap<string, string>;
  entry(examId: string): CatalogueEntry | undefined;
  questions(examId: string): QuestionPackage | undefined;
  /** Outstanding failures take priority over a successful save of another attempt. */
  saveStatus(id?: string): SaveStatus | null;
  /** The control home should focus next, set as a sitting or setup returns home. */
  returnFocus(): ReturnFocus;
  /** Storage, package and save changes that the engine's own state does not show. */
  subscribe(listener: () => void): () => void;
  ensureQuestions(entry: CatalogueEntry): Promise<QuestionPackage>;
  /** Loads the questions of every catalogue exam a stored attempt names, so its row can be checked and previewed. */
  prepare(): Promise<void>;
  attempts(): AttemptListing[];
  /**
   * Opens an unfinished attempt. With `expected`, the record must still name that exam build; a record that another
   * window finished, replaced or moved to another exam in the meantime is refused and left untouched.
   */
  resume(id: string, expected?: AttemptIdentity): Result;
  /**
   * True once after a resume whose reconciliation crossed into the last five minutes (DEC-24), so the sitting can
   * mount its live region empty before the notice is inserted and announced. Reading it clears it.
   */
  takeRestoreWarning(): boolean;
  openResults(id: string, expected?: AttemptIdentity): Promise<{ ok: true } | { ok: false; detail: string }>;
  /** Pin the unsaved completion to this window's locked work, even if storage is replaced during export. */
  completionFile(): AttemptFile | undefined;
  /**
   * The validated answers of the attempt Results shows, for its keys, explanations, alignment and scoring guidelines;
   * null in every other phase. They are released when Results is left (ADR 0001 section 4).
   */
  resultsAnswers(): ExamAnswers | null;
  recoveryFiles(): AttemptFile[];
  deleteAttempt(identity: RecordIdentity): boolean;
  importAttempt(json: string): Promise<ImportResult>;
  continueHere(): Result;
  dispose(): void;
}

const describe = (error: unknown) => error instanceof Error ? error.message : String(error);

export function createWindowSession(catalogue: readonly CatalogueEntry[], host: SessionHost = {}): WindowSession {
  const exams = [...catalogue].sort((a, b) => a.order - b.order);
  const store = host.store ?? createLocalStorage();
  const loader = host.loader ?? createExamDataLoader();
  const download = host.download ?? downloadAttempt;
  const packages = new Map<string, QuestionPackage>();
  const examErrors = new Map<string, string>();
  const listeners = new Set<() => void>();
  const notify = () => { for (const listener of [...listeners]) listener(); };
  let status: SaveStatus | null = store.available ? null : 'unavailable';
  let focus: ReturnFocus = null;
  /** The exam whose answers Results holds, and the answers, released when Results is left (ADR 0001 section 4). */
  let answersFor: CatalogueEntry | null = null;
  let held: ExamAnswers | null = null;
  /** Set while a takeover reopens Results, so the brief pass through `finished` keeps the answers. */
  let reopening = false;
  let restoreWarning = false;

  const engine = createEngine((host.dependencies ?? browserDependencies)(id => packages.get(id)));
  const stopCommitting = commitOnLifecycle();
  const saves = attachStorage(engine, store, reported => { status = reported; notify(); });
  const entry = (examId: string) => exams.find(exam => exam.id === examId);

  const offPhase = engine.on('phaseChanged', ({ from, to }) => {
    if (from.kind === 'results' && to.kind !== 'results' && !reopening) release();
    if (to.kind !== 'home') return;
    const attempt = engine.getState().attempt;
    focus = from.kind === 'setup' ? { kind: 'choose', id: from.examId } : attempt ? { kind: 'attempt', id: attempt.id } : null;
  });
  // The binding watches ownership. Home also needs the questions for a
  // previously unseen exam when another window creates its first record.
  const unwatch = store.watch?.(id => {
    notify();
    void prepare(id === null ? saves.list() : [id]);
  });

  function release() {
    if (answersFor) loader.releaseAnswers(answersFor);
    answersFor = null;
    held = null;
  }

  /**
   * Continue here (T19). The claimed record of a finished sitting restores as `finished`, because Results is never
   * stored; a window that was showing Results opens it again over the newest judgments with the answers it already
   * checked, so the student stays where they were. A refused claim changes nothing.
   */
  function continueHere(): Result {
    const answers = engine.getState().phase.kind === 'results' ? held : null;
    reopening = answers !== null;
    let result: Result;
    try { result = saves.continueHere(); } finally { reopening = false; }
    if (!answers) return result;
    const phase = engine.getState().phase.kind;
    if (phase === 'finished' && !engine.dispatch({ type: 'openResults', answers }).ok) engine.dispatch({ type: 'exitToHome' });
    if (engine.getState().phase.kind !== 'results') release();
    notify();
    return result;
  }

  const loading = new Map<string, Promise<QuestionPackage>>();
  function ensureQuestions(exam: CatalogueEntry): Promise<QuestionPackage> {
    const known = packages.get(exam.id);
    if (known) return Promise.resolve(known);
    const pending = loading.get(exam.id);
    if (pending) return pending;
    const request = loader.questions(exam).then(pack => {
      packages.set(exam.id, pack);
      examErrors.delete(exam.id);
      return pack;
    }, error => {
      examErrors.set(exam.id, describe(error));
      throw error;
    }).finally(() => { loading.delete(exam.id); notify(); });
    loading.set(exam.id, request);
    return request;
  }

  function attemptFile({ id, examId, studentName }: AttemptSnapshot['attempt'], json: () => string, copy?: number): AttemptFile {
    const exam = entry(examId);
    return { id, examId, form: exam ? formTitle(exam) : text.recordUnknownForm, name: studentName, copy, download: () => download(json()) };
  }

  function recoveryFile(json: string, copy: number) {
    const { snapshot } = JSON.parse(json) as { snapshot: AttemptSnapshot };
    return attemptFile(snapshot.attempt, () => json, copy);
  }

  async function prepare(ids = saves.list()) {
    const wanted = new Set<string>();
    for (const id of ids) {
      const { checked } = saves.record(id);
      if (checked.status !== 'unreadable') wanted.add(checked.snapshot.attempt.examId);
    }
    await Promise.all([...wanted].map(id => entry(id)).filter((exam): exam is CatalogueEntry => !!exam && !packages.has(exam.id))
      .map(exam => ensureQuestions(exam).catch(() => undefined)));
  }

  /** The resume guard: the same attempt id, a catalogue build whose questions are loaded, and the identity Home showed. */
  function sameAttempt(id: string, expected: AttemptIdentity | undefined, finished: boolean) {
    return ({ attempt, phase }: AttemptSnapshot, identity: RecordIdentity) => {
      const exam = entry(attempt.examId);
      return attempt.id === id && (phase.kind === 'finished') === finished && !!exam && exam.hash === attempt.examHash &&
        packages.has(exam.id) && (!expected || (expected.examId === attempt.examId && expected.examHash === attempt.examHash &&
          sameRecord(expected.record, identity)));
    };
  }

  function resume(id: string, expected?: AttemptIdentity): Result {
    restoreWarning = false;
    // Only a new crossing emits an event. A notice already open when the record was saved stays silent.
    const off = engine.on('fiveMinuteReached', () => { restoreWarning = true; });
    let result: Result;
    try { result = saves.resume(id, sameAttempt(id, expected, false)); } finally { off(); }
    if (!result.ok) restoreWarning = false;
    notify();
    return result;
  }

  function settleImport(result: ReturnType<Binding['importAttempt']>): ImportResult {
    if (result.ok) return { kind: 'done', id: result.id, memoryOnly: result.status !== 'saved' };
    if (result.message === 'attemptConfirm' && 'replace' in result) {
      const replace = result.replace;
      return { kind: 'confirm', message: text.attemptConfirm, replace: async () => { const next = settleImport(replace()); notify(); return next; } };
    }
    return { kind: 'error', message: text[result.message] };
  }

  return {
    engine, saves, exams, examErrors, storageAvailable: store.available,
    entry,
    questions: examId => packages.get(examId),
    saveStatus(id) {
      if (!store.available) return 'unavailable';
      if (saves.hasFailures(id)) return 'failed';
      if (status === 'superseded' && (!id || engine.getState().readOnly)) return status;
      if (status !== 'failed' && status !== 'unavailable' && status !== 'superseded') return status;
      // Another attempt can fail or lose ownership in the same window. Check this finished record independently.
      return id && saves.read(id)?.phase.kind === 'finished' ? 'saved' : null;
    },
    returnFocus: () => focus,
    subscribe(listener) { listeners.add(listener); return () => { listeners.delete(listener); }; },
    ensureQuestions,
    prepare,
    attempts: () => saves.list().map(id => {
      const { identity, checked, file, memory } = saves.record(id);
      const copies = saves.exportConflicts(id).map((json, index) => recoveryFile(json, index + 1));
      const attempt = checked.status === 'unreadable' ? undefined : checked.snapshot.attempt;
      return {
        id, identity, status: checked.status, snapshot: checked.status === 'ready' ? checked.snapshot : undefined,
        examId: attempt?.examId ?? copies[copies.length - 1]?.examId, file: attempt && file ? attemptFile(attempt, file) : undefined,
        copies, conflicts: copies.length, memoryOnly: memory
      };
    }),
    resume,
    takeRestoreWarning() { const value = restoreWarning; restoreWarning = false; return value; },
    async openResults(id, expected) {
      const { checked, identity } = saves.record(id);
      const invalid = () => {
        notify();
        return { ok: false, detail: text.openInvalid } as const;
      };
      if (checked.status !== 'ready') return invalid();
      const { examId, examHash } = checked.snapshot.attempt;
      const exam = entry(examId);
      const eligible = sameAttempt(id, expected ?? { examId, examHash, record: identity }, true);
      // No answers request until the displayed finished record has been checked.
      if (!exam || engine.getState().phase.kind !== 'home' || !eligible(checked.snapshot, identity)) return invalid();
      let answers;
      try {
        answers = await loader.answers(exam);
      } catch (error) {
        loader.releaseAnswers(exam);
        return { ok: false, detail: describe(error) };
      }
      // Restore the finished record, then rebuild every score from the validated answers (B3.1 results ruling).
      if (engine.getState().phase.kind !== 'home' || !saves.resume(id, eligible).ok) {
        loader.releaseAnswers(exam);
        return invalid();
      }
      answersFor = exam;
      held = answers;
      const opened = engine.dispatch({ type: 'openResults', answers });
      if (!opened.ok) {
        // Keep the locked work and go back home, where the student can try again.
        if (engine.getState().phase.kind === 'finished') engine.dispatch({ type: 'exitToHome' });
        release();
        return { ok: false, detail: text.openInvalid };
      }
      return { ok: true };
    },
    completionFile() {
      const { phase, attempt, readOnly } = engine.getState();
      if (readOnly || phase.kind !== 'finished' || !attempt || !saves.hasFailures(attempt.id)) return;
      const json = saves.exportAttempt(attempt.id);
      return json ? attemptFile(attempt, () => json) : undefined;
    },
    resultsAnswers: () => engine.getState().phase.kind === 'results' ? held : null,
    recoveryFiles: () => saves.exportUnsaved().map(({ json, copy }) => recoveryFile(json, copy)),
    deleteAttempt(identity) {
      const result = saves.reset(identity.id, identity);
      notify();
      return result.ok;
    },
    async importAttempt(json) {
      // The file names its exam; its questions must be loaded before the engine can check it.
      let examId: unknown;
      try { examId = (JSON.parse(json) as { examId?: unknown } | null)?.examId; } catch { /* the binding reports it */ }
      const exam = typeof examId === 'string' ? entry(examId) : undefined;
      if (exam) await ensureQuestions(exam).catch(() => undefined);
      const result = settleImport(saves.importAttempt(json));
      notify();
      return result;
    },
    continueHere,
    dispose() {
      commitResponseInput();
      stopCommitting();
      offPhase();
      unwatch?.();
      release();
      saves.dispose();
      listeners.clear();
    }
  };
}
