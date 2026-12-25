import { useState } from 'preact/hooks';
import type { PlanCatalogueEntry } from '../content/plan-catalogue';
import { planSubject, type SubjectView } from '../content/subject';
import { createVersionedDataLoader } from '../content/versioned';
import type { OpenVersionedExam } from '../engine/plan';
import { createPlanSession, type PlanOptions, type PlanSession } from '../engine/plan-session';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../engine/plan-snapshot';
import type { FigureSource } from '../render';
import type { HomeFocus, ImportOutcome, PlanFormInput } from '../screens/home';
import { PlanResults } from '../screens/results';
import { PlanSetup, type PlanChoices } from '../screens/setup';
import { downloadAttempt } from '../storage';
import { createPlanAttempts, newPlanId, parsePlanFile, serializePlanAttempt } from '../storage/plan-attempts';
import { text } from '../text/catalogue';
import { PlanSittingScreen } from './plan-sitting';

const snapshotValidation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };
/** How long Export waits for edits still being applied before it offers Retry Export. */
const EXPORT_WAIT_MS = 3000;
const ATTEMPT_FORMAT = 'apcy-attempt';

type PlanView =
  | { kind: 'setup'; entry: PlanCatalogueEntry; exam: OpenVersionedExam; subject: SubjectView }
  | { kind: 'sitting'; entry: PlanCatalogueEntry; session: PlanSession; onExport: () => Promise<boolean>; notice: string };

/**
 * Where a sitting's figures come from (ADR 0008): the catalogue entry's directory, which the catalogue has checked, and
 * the figure inventory of the manifest the loader verified. Never a path made from the form id.
 */
const figureSource = (entry: PlanCatalogueEntry, session: PlanSession): FigureSource =>
  ({ directory: entry.directory, inventory: session.manifest.figures ?? {} });

/** Whether a file's text is a version 2 attempt file (#340), which the plan store imports rather than the legacy one. */
export function isPlanFile(json: string): boolean {
  try {
    const file = JSON.parse(json) as { format?: unknown; version?: unknown } | null;
    return !!file && typeof file === 'object' && file.format === ATTEMPT_FORMAT && file.version === 2;
  } catch { return false; }
}

/** A form's subject view before any question is loaded: its parts, minutes and kinds, for the setup page. */
function setupSubject(exam: OpenVersionedExam): SubjectView {
  const numbers = exam.manifest.plan.modules.flatMap(module => module.items.map(item => ({ id: item.id, number: 0 })));
  return planSubject(exam.manifest, numbers);
}

/**
 * The versioned forms' side of the window (#435): Home's plan cards and their saved attempts, the plan setup a card's
 * Choose opens, the framed sitting Begin or Resume opens, and the import of version 2 attempt files. It owns the plan
 * attempt store (#340) and the data loader; legacy attempts never pass through it.
 */
export function usePlanHost(entries: readonly PlanCatalogueEntry[]) {
  const [loader] = useState(createVersionedDataLoader);
  const [store] = useState(() => createPlanAttempts(snapshotValidation));
  const [saved, setSaved] = useState(() => store.list());
  const [view, setView] = useState<PlanView | null>(null);
  const [loading, setLoading] = useState<string | null>(null);
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [focus, setFocus] = useState<HomeFocus>(null);
  const entry = (id: string) => entries.find(item => item.id === id);
  const refresh = () => setSaved(store.list());
  /** Back to Home, with focus on the control that opened what is closing. */
  const home = (target: HomeFocus) => { refresh(); setView(null); setFocus(target); };
  /** Home has moved focus where it was asked to: the request is spent, so it cannot move focus again on a later visit. */
  const focusTaken = () => setFocus(null);

  /**
   * The forms Home lists, each with its saved attempts numbered as the store orders every attempt, and whether the store
   * keeps them in this window only.
   */
  const forms: PlanFormInput[] = entries.map(form => ({
    id: form.id, title: form.title, program: form.program, edition: form.edition, program_title: form.program_title,
    edition_title: form.edition_title, number: form.number, sections: form.sections, memoryOnly: store.memoryOnly,
    attempts: saved.flatMap((attempt, index) => attempt.examId === form.id && attempt.examHash === form.hash ? [{ id: attempt.id, number: index + 1 }] : []),
  }));

  async function opening<T>(formId: string, work: (form: PlanCatalogueEntry) => Promise<T>): Promise<T | undefined> {
    const form = entry(formId);
    if (!form) return undefined;
    setLoading(formId);
    setErrors(({ [formId]: _, ...rest }) => rest);
    try { return await work(form); }
    catch {
      setErrors(current => ({ ...current, [formId]: text.planOpenError }));
      return undefined;
    } finally { setLoading(null); }
  }

  /** Choose: open the form's plan and show its setup. */
  function choose(formId: string) {
    void opening(formId, async form => {
      const exam = await loader.open(form);
      setView({ kind: 'setup', entry: form, exam, subject: setupSubject(exam) });
    });
  }

  /** Begin from setup, or Resume a saved attempt: create the session over the attempt's record and open the sitting. */
  async function sit(form: PlanCatalogueEntry, exam: OpenVersionedExam, choices: PlanChoices | null, savedId?: string) {
    const id = savedId ?? newPlanId();
    const options: PlanOptions = choices
      ? { timing: choices.timing, allowEarlyEnd: choices.timing === 'untimed' || choices.allowEarlyEnd, clockOnExit: 'runs' }
      : { timing: 'standard', allowEarlyEnd: true, clockOnExit: 'runs' };
    const restored = savedId ? await store.open(exam, id) : null;
    const persistence = restored ?? store.start(exam, { id, examId: form.id, examHash: form.hash, options });
    const session = createPlanSession({ exam, id, options: restored?.options ?? options, clock: Date, persistence });
    // Pending routes can wait on assets: their progress shows in the sitting.
    if (restored && restored.initial.phase.kind !== 'routePending' && restored.initial.phase.kind !== 'loading') {
      // A failed prompt load leaves its recovery controls in the sitting; the clock is reconciled even so.
      await session.ready;
      await session.dispatch({ type: restored.initial.left ? 'reopen' : 'tick' });
    } else if (restored?.initial.left) {
      void session.ready.then(() => session.dispatch({ type: 'reopen' }));
    }
    const onExport = async () => {
      let timer: ReturnType<typeof setTimeout> | undefined;
      try {
        const state = await Promise.race([
          session.stateAfterEdits(),
          new Promise<null>(resolve => { timer = setTimeout(() => resolve(null), EXPORT_WAIT_MS); }),
        ]);
        if (!state) return false;
        downloadAttempt(serializePlanAttempt(persistence.snapshot(state)));
        return true;
      } finally { clearTimeout(timer); }
    };
    refresh();
    // What opening reset (ADR 0007 for highlights and notes): said once, in the sitting's warnings.
    const notice = [restored?.calculatorReset ? text.planCalculatorReset : '', restored?.annotationsReset ? text.planAnnotationsReset : '']
      .filter(Boolean).join(' ');
    setView({ kind: 'sitting', entry: form, session, onExport, notice });
  }

  function begin(choices: PlanChoices) {
    if (view?.kind !== 'setup') return;
    const { entry: form, exam } = view;
    void opening(form.id, () => sit(form, exam, choices));
  }

  function resume(formId: string, attemptId: string) {
    void opening(formId, async form => sit(form, await loader.open(form), null, attemptId));
  }

  /**
   * A version 2 attempt file's text, which Home read once after checking the file's size against the 2 MiB limit:
   * imported for the exact installed form it names, or refused.
   */
  async function importJson(json: string): Promise<ImportOutcome> {
    try {
      const snapshot = parsePlanFile(json);
      const form = entries.find(item => item.id === snapshot.examId && item.hash === snapshot.examHash);
      if (!form) throw new Error('This exact form is unavailable');
      await store.import(await loader.open(form), snapshot);
      refresh();
      return { kind: 'done', id: snapshot.id, memoryOnly: store.memoryOnly, plan: form.id };
    } catch {
      return { kind: 'error', message: text.attemptInvalid };
    }
  }

  const screen = view?.kind === 'setup'
    ? <PlanSetup title={view.entry.title} subject={view.subject} storageAvailable={!store.memoryOnly}
      onBack={() => home({ kind: 'choose', id: view.entry.id })} onBegin={begin} />
    : view?.kind === 'sitting'
      ? <PlanSittingScreen key={view.session.id} session={view.session} title={view.entry.title} notice={view.notice} onExport={view.onExport}
        figures={figureSource(view.entry, view.session)}
        memoryOnly={store.memoryOnly}
        results={results => <PlanResults {...results} />} onLeave={() => home({ kind: 'plan', id: view.session.id })} />
      : null;
  return { loader, forms, screen, loading, errors, focus, focusTaken, choose, resume, importJson, memoryOnly: store.memoryOnly };
}

export type PlanHost = ReturnType<typeof usePlanHost>;
