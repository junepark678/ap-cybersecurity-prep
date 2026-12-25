import { useLayoutEffect, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { programNames } from '../../../text/trainer';
import { syncText } from '../../../text/trainer-sync';
import type { Prefs, Program } from '../../../trainer/types';
import { Button } from '../layout';

const YEARS_AHEAD = 5;

/** The day by the clock on the wall, as a date field writes it. */
const dayOf = (now: number, years = 0): string => {
  const date = new Date(now);
  return [date.getFullYear() + years, date.getMonth() + 1, date.getDate()].map(part => String(part).padStart(2, '0')).join('-');
};

/** The programs with their switches and exam dates. `asked` is the first page: it says first what the switches are for, since all are on, and leaves the switch out where there is only one to choose. */
export function Programs({ programs, prefs, now, asked, onChange }: {
  programs: readonly Program[]; prefs: Prefs; now: number; asked?: boolean; onChange: (next: (now: Prefs) => Prefs) => void;
}) {
  const change = (program: Program, setting: Partial<Prefs['programs'][Program]>) =>
    onChange(({ programs: all, ...rest }) => ({ ...rest, programs: { ...all, [program]: { ...all[program], ...setting } } }));
  const one = asked && programs.length === 1;
  return <section aria-labelledby="trainer-programs">
    <h2 id="trainer-programs">{one ? programNames[programs[0]] : syncText.programs}</h2>
    {asked && !one ? <p class="Program__ask">{syncText.programsAsk}</p> : null}
    <ul class="TrainerList">
      {programs.map(program => <li key={program} class="Program">
        {one ? null : <label class="Program__switch">
          <span>{programNames[program]}</span>
          <input type="checkbox" role="switch" class="Switch" checked={prefs.programs[program].on} onChange={event => change(program, { on: event.currentTarget.checked })} />
        </label>}
        {one || prefs.programs[program].on ? <ExamDate saved={prefs.programs[program].exam} program={program} now={now} onSave={exam => change(program, { exam })} /> : null}
      </li>)}
    </ul>
    {asked && !one ? null : <p class="TrainerSync__quiet">{programs.length > 1 ? syncText.programsNote : syncText.datesNote}</p>}
  </section>;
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
    <span class="Program__date"><input id={id} type="date" value={saved ?? ''} min={today} max={dayOf(now, YEARS_AHEAD)}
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
    </button></span>
    {saved && saved < today ? <span class="TrainerList__state">{syncText.examPassed}</span> : null}
  </div>;
}
