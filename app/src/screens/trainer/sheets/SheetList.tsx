import { useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import { startText } from '../../../text/trainer-start';
import { needOf, sheetSkills } from '../../../trainer/focus';
import type { LearnerState, Program, Skill, TrainerIndex } from '../../../trainer/types';
import { programsWithQuestions } from '../../../trainer/picker';
import { Button, Page } from '../layout';
import { ProgramFilter } from '../skills/ProgramFilter';
import { useWide } from '../skills/view';
import { grouped, matching } from './list';
import type { SheetMemory } from './memory';
import { SearchField } from './SearchField';


const FILTER_GROUP = 'trainer-sheet-program';

export interface SheetListProps {
  state: LearnerState;
  index: TrainerIndex;
  now: number;
  memory: SheetMemory;
  onOpen: (skill: string) => void;
  onSession: () => void;
  onSettings: () => void;
}

/** Every focus sheet of the programs that are on, by program and unit, with a search and a way into a focus session. */
export function SheetList({ state, index, now, memory, onOpen, onSession, onSettings }: SheetListProps) {
  const wide = useWide();
  const root = useRef<HTMLDivElement>(null);
  const [query, setQuery] = useState(memory.query);
  const [program, setProgram] = useState(memory.program);
  const page = () => root.current?.closest('.TrainerPage');
  useLayoutEffect(() => { page()?.scrollTo(0, memory.scroll); }, []);

  const skills = useMemo(() => sheetSkills(state, index), [state, index]);
  const minutes = useMemo(() => new Map(index.sheets.map(sheet => [sheet.skill, sheet.minutes])), [index]);
  const programs = [...new Set(skills.map(skill => skill.program))];
  const chosen = program && programs.length > 1 && programs.includes(program) ? program : null;
  const searching = query.trim() !== '';
  const found = searching ? matching(skills, query) : [];

  const search = (words: string) => { memory.query = words; setQuery(words); };
  const choose = (id: Program | null) => { memory.program = id; setProgram(id); };
  const row = ({ id, title, program: of }: Skill) => {
    const need = needOf(state, id, now);
    // While everything is new, the word would stand on every row.
    const word = need && need !== 'new' ? sheetText.needs[need] : searching && programs.length > 1 ? programNames[of] : null;
    return <li key={id}><button type="button" class="SheetRow" data-arrive={id === memory.opened || undefined} onClick={() => {
      memory.opened = id;
      memory.scroll = page()?.scrollTop ?? 0;
      onOpen(id);
    }}>
      <span class="SheetRow__title">{title}</span>
      <span class="SheetRow__state">{word ? <span>{word}</span> : null}<span>{fill(sheetText.minutes, { minutes: minutes.get(id) ?? 0 })}</span></span>
    </button></li>;
  };

  if (!skills.length) return <Page title={trainerText.sheets} action={<Button variant="primary" onClick={onSettings}>{startText.openSettings}</Button>}>
    <p>{programsWithQuestions(index).some(id => state.prefs.programs[id].on) ? sheetText.none : startText.noProgram}</p>
  </Page>;
  const session = <Button variant="primary" onClick={onSession}>{sheetText.session}</Button>;
  return <Page title={trainerText.sheets} class="SheetsPage" action={wide ? null : session}>
    <div class="SheetsPage__about" ref={root}>
      {wide ? <div class="TrainerPage__action">{session}</div> : null}
      <SearchField id="sheet-search" label={sheetText.search} value={query} onSearch={search} />
      {programs.length > 1 && !searching ? <ProgramFilter name={FILTER_GROUP} programs={programs} chosen={chosen} onChoose={choose} /> : null}
      <p class="SheetsPage__count" role="status">{!searching ? '' : found.length ? fill(sheetText.found, { count: found.length }) : fill(sheetText.noMatch, { query: query.trim() })}</p>
    </div>
    <div class="SheetsPage__groups">
      {searching ? <ul class="TrainerList">{found.map(row)}</ul>
        : grouped(skills.filter(skill => !chosen || skill.program === chosen)).map(({ program: id, groups }) => {
          const many = programs.length > 1;
          const units = groups.map(group => <section key={group.id} aria-labelledby={`sheets-${group.id}`}>
            {many ? <h3 id={`sheets-${group.id}`}>{group.title}</h3> : <h2 id={`sheets-${group.id}`}>{group.title}</h2>}
            <ul class="TrainerList">{group.skills.map(row)}</ul>
          </section>);
          return many ? <section key={id} class="SheetsPage__program" aria-labelledby={`sheets-${id}`}><h2 id={`sheets-${id}`}>{programNames[id]}</h2>{units}</section> : units;
        })}
    </div>
  </Page>;
}
