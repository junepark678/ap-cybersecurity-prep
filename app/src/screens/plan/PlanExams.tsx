import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { createVersionedDataLoader, type VersionedCatalogueEntry } from '../../content/versioned';
import { createPlanSession, type PlanOptions } from '../../engine/plan-session';
import { createLocalStorage } from '../../storage';
import { text, t } from '../../text/catalogue';
import { PlanSitting, type PlanSession } from './PlanSitting';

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

const timings = [
  ['standard', text.planStandard], ['extended', text.planExtended], ['untimed', text.planUntimed]
] as const;

export function PlanExams({ entries, onHome }: { entries: Entry[]; onHome?: () => void }) {
  const [loader] = useState(createVersionedDataLoader);
  const [store] = useState(createLocalStorage);
  const [sessions, setSessions] = useState<PlanSession[]>([]);
  const [active, setActive] = useState<PlanSession>();
  const [timing, setTiming] = useState<PlanOptions['timing']>('standard');
  const [allowEarlyEnd, setAllowEarlyEnd] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(false);
  const heading = useRef<HTMLHeadingElement>(null);
  useLayoutEffect(() => {
    if (!active && sessions.length) heading.current?.focus();
  }, [active, sessions.length]);

  async function start(entry: Entry) {
    setLoading(true);
    setError(false);
    try {
      const exam = await loader.open(entry);
      const session = createPlanSession({
        exam, id: crypto.randomUUID(), options: { timing, allowEarlyEnd: timing === 'untimed' || allowEarlyEnd, clockOnExit: 'runs' }, clock: Date,
        checkpoint: store.routes
      });
      setSessions(previous => [...previous, session]);
      setActive(session);
    } catch {
      setError(true);
    } finally {
      setLoading(false);
    }
  }

  return <>
    {active ? <PlanSitting key={active.id} session={active} onLeave={() => setActive(undefined)} /> : <main class="PlanSitting">
      <h1 ref={heading} tabIndex={-1}>{text.planHeading}</h1>
      <label>{text.planTiming}
        <select value={timing} onChange={event => setTiming(event.currentTarget.value as PlanOptions['timing'])}>
          {timings.map(([value, label]) => <option key={value} value={value}>{label}</option>)}
        </select>
      </label>
      <label><input type="checkbox" checked={timing === 'untimed' || allowEarlyEnd} disabled={timing === 'untimed'}
        onChange={event => setAllowEarlyEnd(event.currentTarget.checked)} />
        {text.planEarly}</label>
      {entries.map(entry => <button key={entry.id} type="button" disabled={loading} onClick={() => { void start(entry); }}>
        {t('planStart', { title: entry.title })}
      </button>)}
      {error && <p role="alert">{text.planOpenError}</p>}
    </main>}
    {!active && <nav class="PlanSitting" aria-label={text.home}>
      {sessions.map((session, index) => <button key={session.id} type="button" disabled={loading} onClick={() => {
        void session.dispatch({ type: 'reopen' });
        setActive(session);
      }}>{t('planResume', { title: session.title })} ({index + 1})</button>)}
      {onHome && <button type="button" disabled={loading} onClick={onHome}>{text.home}</button>}
    </nav>}
  </>;
}
