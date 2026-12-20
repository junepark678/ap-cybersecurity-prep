import type { ComponentChildren } from 'preact';
import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../content/versioned';
import { fitsPlanSnapshot, inspectPlanSnapshot } from '../../engine/plan-snapshot';
import { createPlanSession, type PlanOptions } from '../../engine/plan-session';
import { downloadAttempt } from '../../storage';
import { createPlanAttempts, newPlanId, readPlanFile, serializePlanAttempt } from '../../storage/plan-attempts';
import { text, t } from '../../text/catalogue';
import { PlanSitting, type PlanResultsView, type PlanSession } from './PlanSitting';

const snapshotValidation = { inspect: inspectPlanSnapshot, fits: fitsPlanSnapshot };

interface Entry extends VersionedCatalogueEntry { title: string }

export function readPlanCatalogue(value: unknown): Entry[] {
  if (!Array.isArray(value)) return [];
  const id = /^[a-z0-9]+(?:-[a-z0-9]+)*\/[a-z0-9]+(?:-[a-z0-9]+)*\/[a-z0-9]+(?:-[a-z0-9]+)*$/;
  const path = /^exams(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)+$/;
  const hash = /^[a-f0-9]{64}$/;
  const seen = new Set<string>();
  return value.flatMap(raw => {
    if (!raw || typeof raw !== 'object') return [];
    const entry = (field: keyof Entry) => typeof raw[field] === 'string' ? raw[field] as string : '';
    const exam = { id: entry('id'), directory: entry('directory'), hash: entry('hash'),
      manifestHash: entry('manifestHash'), title: entry('title') };
    if (!id.test(exam.id) || seen.has(exam.id) || !path.test(exam.directory) ||
        !hash.test(exam.hash) || !hash.test(exam.manifestHash) || !exam.title.trim()) return [];
    seen.add(exam.id);
    return [exam];
  });
}

const ATTEMPT_FILES = '.json,application/json';

const timings = [
  ['standard', text.planStandard], ['extended', text.planExtended], ['untimed', text.planUntimed]
] as const;

export function PlanExams({ entries, results, onHome }: {
  entries: Entry[];
  /** Draws the results of a finished sitting; the shell passes the results screen's. */
  results?: (view: PlanResultsView) => ComponentChildren;
  onHome?: () => void;
}) {
  const [loader] = useState(createVersionedDataLoader);
  const [store] = useState(() => createPlanAttempts(snapshotValidation));
  const [sessions, setSessions] = useState(() => store.list());
  const [exportActive, setExportActive] = useState<() => Promise<boolean>>();
  const [notice, setNotice] = useState('');
  const [active, setActive] = useState<PlanSession>();
  const [timing, setTiming] = useState<PlanOptions['timing']>('standard');
  const [allowEarlyEnd, setAllowEarlyEnd] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => {
    if (!active && sessions.length) heading.current?.focus();
  }, [active, sessions.length]);

  function refresh() {
    setSessions(store.list());
  }

  async function open(entry: Entry, savedId?: string) {
    setLoading(true);
    setError('');
    setNotice('');
    try {
      const exam = await loader.open(entry);
      const id = savedId ?? newPlanId();
      const options: PlanOptions = { timing, allowEarlyEnd: timing === 'untimed' || allowEarlyEnd, clockOnExit: 'runs' };
      const restored = savedId ? await store.open(exam, id) : null;
      const persistence = restored ?? store.start(exam, { id, examId: entry.id, examHash: entry.hash, options });
      const session = createPlanSession({
        exam, id, options: restored?.options ?? options, clock: Date, persistence
      });
      // Pending routes can wait on assets. Show their progress with the sitting.
      if (restored && restored.initial.phase.kind !== 'routePending' && restored.initial.phase.kind !== 'loading') {
        // A failed prompt load leaves recovery controls in the sitting.
        // Reconcile the clock even when those prompts are unavailable.
        await session.ready;
        await session.dispatch({ type: restored.initial.left ? 'reopen' : 'tick' });
      } else if (restored?.initial.left) {
        void session.ready.then(() => session.dispatch({ type: 'reopen' }));
      }
      if (restored?.calculatorReset) setNotice(text.planCalculatorReset);
      setExportActive(() => async () => {
        let timer: ReturnType<typeof setTimeout> | undefined;
        try {
          const state = await Promise.race([
            session.stateAfterEdits(),
            new Promise<null>(resolve => { timer = setTimeout(() => resolve(null), 3000); })
          ]);
          if (!state) return false;
          downloadAttempt(serializePlanAttempt(persistence.snapshot(state)));
          return true;
        } finally {
          clearTimeout(timer);
        }
      });
      refresh();
      setActive(session);
    } catch {
      setError(text.planOpenError);
    } finally {
      setLoading(false);
    }
  }

  async function importFile(file: File) {
    setLoading(true);
    setError('');
    setNotice('');
    try {
      const snapshot = await readPlanFile(file);
      const entry = entries.find(entry => entry.id === snapshot.examId && entry.hash === snapshot.examHash);
      if (!entry) throw new Error('This exact form is unavailable');
      await store.import(await loader.open(entry), snapshot);
      refresh();
      setNotice(store.memoryOnly ? text.importDoneMemory : text.importDone);
    } catch {
      setError(text.attemptInvalid);
    } finally {
      setLoading(false);
    }
  }

  return <>
    {active ? <PlanSitting key={active.id} session={active} results={results} notice={notice} onExport={exportActive}
      onLeave={() => { refresh(); setActive(undefined); }} /> : <main class="PlanSitting">
      <h1 ref={heading} tabIndex={-1}>{text.planHeading}</h1>
      <label>{text.planTiming}
        <select value={timing} onChange={event => setTiming(event.currentTarget.value as PlanOptions['timing'])}>
          {timings.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
      <label><input type="checkbox" checked={timing === 'untimed' || allowEarlyEnd} disabled={timing === 'untimed'}
        onChange={event => setAllowEarlyEnd(event.currentTarget.checked)} />
        {text.planEarly}</label>
      {entries.map(entry => <button key={entry.id} type="button" disabled={loading} onClick={() => { void open(entry); }}>
        {t('planStart', { title: entry.title })}
      </button>)}
      <label>{text.importAttempt}
        <input type="file" accept={ATTEMPT_FILES} disabled={loading} onChange={event => {
          const file = event.currentTarget.files?.[0];
          event.currentTarget.value = '';
          if (file) void importFile(file);
        }} />
      </label>
      {store.memoryOnly && <p role="status">{text.storageUnavailable}</p>}
      {notice && <p role="status">{notice}</p>}
      {error && <p role="alert">{error}</p>}
    </main>}
    {!active && <nav class="PlanSitting" aria-label={text.home}>
      {sessions.map((session, index) => {
        const entry = entries.find(entry => entry.id === session.examId);
        if (!entry) return null;
        return <button key={session.id} type="button" disabled={loading} onClick={() => { void open(entry, session.id); }}>
          {t('planResumeNumbered', { title: entry.title, number: index + 1 })}
        </button>;
      })}
      {onHome && <button type="button" disabled={loading} onClick={onHome}>{text.home}</button>}
    </nav>}
  </>;
}
