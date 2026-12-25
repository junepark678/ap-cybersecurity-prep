import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { programNames, trainerText } from '../../../text/trainer';
import { syncText } from '../../../text/trainer-sync';
import type { EventLog, Line, Prefs, Program } from '../../../trainer/types';
import { Button, Notice, Page } from '../layout';
import { messages } from './messages';
import type { SyncSetup } from './setup';
import { useSync } from './SyncNotice';
import './Sync.css';

const YEARS_AHEAD = 5;

/** The preferences the log holds, which are there even in a build without questions. */
export function latestPrefs(lines: readonly Line[]): Prefs {
  const last = lines.filter(({ type, v }) => type === 'prefs' && v === 1).pop();
  if (last) {
    const { programs, minutes, stars } = JSON.parse(last.raw) as Prefs;
    return { programs, minutes, stars };
  }
  const on = () => ({ on: true, exam: null });
  return { programs: { cy: on(), bc: on(), 'sat-rw': on(), 'sat-math': on() }, minutes: 5, stars: [] };
}

/** The day by the clock on the wall, as a date field writes it. */
const dayOf = (now: number, years = 0): string => {
  const date = new Date(now);
  return [date.getFullYear() + years, date.getMonth() + 1, date.getDate()].map(part => String(part).padStart(2, '0')).join('-');
};

/** Settings: the programs, their exam dates and the way to Sync. Each change is saved as it is made. */
export function SettingsScreen({ log, sync, clock, programs, onSync }: {
  log: EventLog; sync: SyncSetup | null; clock: () => number;
  /** The programs this copy of the app has questions for. */
  programs: readonly Program[];
  onSync: () => void;
}) {
  const [, redraw] = useState(0);
  useLayoutEffect(() => log.subscribe(() => redraw(value => value + 1)), [log]);
  const view = useSync(sync);
  /** What was chosen and is not in the log yet. Trying again appends the same object, so that it is written once. */
  const [chosen, setChosen] = useState<Prefs & { type: 'prefs' } | null>(null);
  const newest = useRef(chosen);
  const [failed, setFailed] = useState(false);
  const prefs = chosen ?? latestPrefs(log.lines());

  function save(event: Prefs & { type: 'prefs' }) {
    newest.current = event;
    setChosen(event);
    setFailed(false);
    log.append(event).then(() => true, () => false).then(saved => {
      if (newest.current !== event) return;
      if (saved) { newest.current = null; setChosen(null); } else setFailed(true);
    });
  }
  const change = (program: Program, setting: Partial<Prefs['programs'][Program]>) => {
    const { programs, minutes, stars } = newest.current ?? latestPrefs(log.lines());
    save({ type: 'prefs', programs: { ...programs, [program]: { ...programs[program], ...setting } }, minutes, stars });
  };

  const now = clock();
  const state = sync && view ? messages(view, sync.platform, now)[0].short : null;
  return <Page title={trainerText.settings} class="TrainerSettings"
    notice={failed && chosen ? <Notice action={trainerText.tryAgain} onAction={() => save(chosen)}>{syncText.unsavedChange}</Notice> : null}>
    {programs.length ? <section aria-labelledby="trainer-programs">
      <h2 id="trainer-programs">{syncText.programs}</h2>
      <ul class="TrainerList">
        {programs.map(program => <li key={program} class="Program">
          <label class="Program__switch">
            <span>{programNames[program]}</span>
            <input type="checkbox" role="switch" class="Switch" checked={prefs.programs[program].on} onChange={event => change(program, { on: event.currentTarget.checked })} />
          </label>
          {prefs.programs[program].on ? <ExamDate saved={prefs.programs[program].exam} program={program} now={now} onSave={exam => change(program, { exam })} /> : null}
        </li>)}
      </ul>
      <p class="TrainerSync__quiet">{programs.length > 1 ? syncText.programsNote : syncText.datesNote}</p>
    </section> : null}
    <ul class="TrainerList">
      <li class="SettingsRow"><button type="button" onClick={onSync}>
        <span>{syncText.title}</span>
        <span class="TrainerList__state">{state}</span>
        <Icon icon="chevron-right" />
      </button></li>
    </ul>
  </Page>;
}

/** The field is drawn only once a date is wanted: WebKit fills an empty one with today in grey, which reads as a date that is set. */
function ExamDate({ saved, program, now, onSave }: { saved: string | null; program: Program; now: number; onSave: (exam: string | null) => void }) {
  const id = `trainer-exam-${program}`;
  const today = dayOf(now);
  const [adding, setAdding] = useState(false);
  const row = useRef<HTMLDivElement>(null);
  const shown = adding || saved !== null, was = useRef(shown);
  useLayoutEffect(() => {
    if (shown !== was.current && (adding || document.activeElement === document.body)) row.current?.querySelector<HTMLElement>('input, button')?.focus();
    was.current = shown;
  }, [shown]);
  const ofProgram = <span class="Hidden">{` ${programNames[program]}`}</span>;
  if (!shown) return <div ref={row} class="Program__exam">
    <span>{syncText.examDate}</span>
    <Button onClick={() => setAdding(true)}>{syncText.addDate}{ofProgram}</Button>
  </div>;
  return <div ref={row} class="Program__exam">
    <label for={id}>{syncText.examDate}{ofProgram}</label>
    <input id={id} type="date" value={saved ?? ''} min={today} max={dayOf(now, YEARS_AHEAD)}
      // A date typed by hand passes through years such as 0002 and through half a date. Neither is saved.
      onChange={({ currentTarget: { value, validity } }) => { if (validity.valid && value !== (saved ?? '')) onSave(value || null); }}
      onBlur={({ currentTarget: field }) => {
        // The system's own date dialog takes the window's focus and leaves the field's.
        if (document.activeElement === field) return;
        if (!field.validity.valid) field.value = saved ?? '';
        setAdding(false);
      }} />
    <button type="button" class="Program__remove" onClick={() => { setAdding(false); if (saved !== null) onSave(null); }}>
      <Icon icon="close" /><span class="Hidden">{syncText.removeDate}{` ${programNames[program]}`}</span>
    </button>
    {saved && saved < today ? <span class="TrainerList__state">{syncText.examPassed}</span> : null}
  </div>;
}
