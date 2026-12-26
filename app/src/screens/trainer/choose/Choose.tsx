import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { chooseText, unitNames } from '../../../text/trainer-choose';
import { bandNames, skillsText } from '../../../text/trainer-skills';
import { startText } from '../../../text/trainer-start';
import { dueReason } from '../../../trainer/model';
import { programsWithQuestions } from '../../../trainer/picker';
import type { EventLog, FoldLearner, Program, SetPlan, Skill, SkillState, TrainerIndex } from '../../../trainer/types';
import { Button, Notice } from '../layout';
import { useNow } from '../now';
import { grouped, matching } from '../sheets/list';
import { SearchField } from '../sheets/SearchField';
import { BandMark } from '../skills/BandMark';
import { ProgramFilter } from '../skills/ProgramFilter';
import { SubPage } from '../skills/SubPage';
import { choicePlan, choiceOf, choosable, chosenSkills, currentChoice, keepChoice, type Note } from '../start/choice';
import './Choose.css';

const FILTER_GROUP = 'trainer-choose-program';
/** Enter on a check box begins, as in any form. The search and the filter do not belong to it. */
const FORM = 'trainer-choose';
/** Fewer skills are seen at a glance and need no search. */
const MANY = 20;
/** "Unit 6: Integration and accumulation", for the headings and the search. */
const named = (skill: Skill): Skill => unitNames[skill.group] ? { ...skill, group_title: `${skill.group_title}: ${unitNames[skill.group]}` } : skill;

export interface ChooseProps {
  index: TrainerIndex;
  log: EventLog;
  fold: FoldLearner;
  clock: () => number;
  /** Where this device keeps a choice that no set has begun with yet. */
  note: Note;
  /** The program that Skills shows, or null for all. */
  program: Program | null;
  onBack(): void;
  onSettings(): void;
  /** Goes on with what is chosen. Rejects when that could not be saved. */
  onPractise(plan: Omit<SetPlan, 'set'>): Promise<void>;
}

/** The box of a tile, a unit or a program: ticked, empty, or with a bar while only some of its skills are chosen. */
const Box = ({ on, some = false }: { on: boolean; some?: boolean }) =>
  <span class={`ChooseBox${on ? ' ChooseBox--on' : some ? ' ChooseBox--some' : ''}`}>{on ? <Icon icon="check" /> : null}</span>;

/** Chooses all of a unit or a program with one tap, or none of it when all are chosen. */
function Whole({ name, skills, chosen, onChoose }: { name: string; skills: readonly Skill[]; chosen: ReadonlySet<string>; onChoose: (skills: readonly Skill[], on: boolean) => void }) {
  const input = useRef<HTMLInputElement>(null);
  const count = skills.filter(({ id }) => chosen.has(id)).length, all = count === skills.length, some = count > 0 && !all;
  useLayoutEffect(() => { input.current!.indeterminate = some; });
  return <label class="ChooseWhole">
    <input ref={input} form={FORM} type="checkbox" checked={all} aria-label={fill(chooseText.allOf, { name })} onChange={() => onChoose(skills, !all)} />
    <span aria-hidden="true">{chooseText.whole}</span>
    <Box on={all} some={some} />
  </label>;
}

function Tile({ skill, known, now, on, onChoose }: { skill: Skill; known: SkillState; now: number; on: boolean; onChoose: () => void }) {
  const band = bandNames[known.band], due = dueReason(known, now) ? skillsText.due : null;
  return <label class="SkillTile">
    <input form={FORM} type="checkbox" checked={on} aria-label={[skill.title, band, due].filter(Boolean).join(', ')} onChange={onChoose} />
    <span class="SkillTile__title" aria-hidden="true">{skill.title}</span>
    <span class="SkillTile__state" aria-hidden="true"><span><BandMark band={known.band} />{band}</span>{due ? <strong>{due}</strong> : null}</span>
    <Box on={on} />
  </label>;
}

/** The skills as tiles, to choose what is practised. Each tap counts at once, so the page can be left at any time. */
export function Choose({ index, log, fold, clock, note, program: shownFirst, onBack, onSettings, onPractise }: ChooseProps) {
  const [version, setVersion] = useState(0);
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);
  const now = useNow(clock);
  const open = useMemo(() => choosable(state, index).map(named), [state, index]);
  // Taken on arrival: what another device chooses meanwhile does not move a tick under the finger.
  const [ticked, setTicked] = useState<ReadonlySet<string>>(() => chosenSkills(currentChoice(log.lines(), note, state, index), open));
  const picked = open.filter(({ id }) => ticked.has(id));
  const choice = choiceOf(ticked, open), all = !choice.program && !choice.skills.length;

  const programs = [...new Set(open.map(({ program }) => program))];
  const [filter, setFilter] = useState<Program | null>(() => {
    const of = new Set(picked.map(({ program }) => program));
    return of.size === 1 ? [...of][0] : of.size ? null : shownFirst;
  });
  const shown = filter && programs.length > 1 && programs.includes(filter) ? filter : null;

  const counts = new Map(programs.map(id => [id, picked.filter(({ program }) => program === id).length]));
  // As on Sheets, a search goes over every program.
  const [query, setQuery] = useState('');
  const searchable = open.length > MANY, searching = searchable && query.trim() !== '';
  const listed = searching ? matching(open, query) : open.filter(({ program }) => !shown || program === shown);

  /** A search may show a part of a unit, and "All" would choose what is not in view. */
  const complete = (skills: readonly Skill[], of: 'program' | 'group') => skills.length === open.filter(skill => skill[of] === skills[0][of]).length;

  const choose = (skills: readonly Skill[], on: boolean) => {
    const next = new Set(ticked);
    for (const { id } of skills) if (on) next.add(id); else next.delete(id);
    setTicked(next);
    keepChoice(note, log.lines(), clock(), choiceOf(next, open));
  };

  const [failed, setFailed] = useState(false);
  const starting = useRef(false), here = useRef(true);
  useEffect(() => () => { here.current = false; }, []);
  /** One at a time, so that a second tap begins nothing twice. */
  async function practise() {
    if (starting.current) return;
    starting.current = true;
    setFailed(false);
    const begun = await onPractise(choicePlan(choice, state.prefs.minutes)).then(() => true, () => false);
    starting.current = false;
    if (!begun && here.current) setFailed(true);
  }

  if (!open.length) return <SubPage title={chooseText.title} onBack={onBack} action={<Button variant="primary" onClick={onSettings}>{startText.openSettings}</Button>}>
    <p>{programsWithQuestions(index).some(id => state.prefs.programs[id].on) ? startText.nothingToAsk : startText.noProgram}</p>
  </SubPage>;
  const count = picked.length;
  return <SubPage title={chooseText.title} class="ChoosePage" onBack={onBack}
    notice={failed ? <Notice action={trainerText.tryAgain} onAction={() => { void practise(); }}>{skillsText.startFailed}</Notice> : null}
    action={<>
      <button type="button" class="TrainerButton ChooseAll" aria-pressed={all} onClick={() => choose(open, false)}>{chooseText.all}</button>
      <button type="submit" form={FORM} class="TrainerButton TrainerButton--primary">{all ? chooseText.goAll : count === 1 ? chooseText.goOne : fill(chooseText.go, { count })}</button>
    </>}>
    <form id={FORM} onSubmit={event => { event.preventDefault(); void practise(); }} />
    {searchable ? <SearchField id="choose-search" label={chooseText.search} value={query} onSearch={setQuery} /> : null}
    {programs.length > 1 && !searching ? <ProgramFilter name={FILTER_GROUP} programs={programs} chosen={shown} counts={counts} onChoose={setFilter} /> : null}
    {searchable ? <p class="ChoosePage__found" role="status">{!searching ? '' : fill(listed.length ? chooseText.found : chooseText.noMatch, { count: listed.length, query: query.trim() })}</p> : null}
    <p class="ChoosePage__said" role="status">{all ? chooseText.all : count === 1 ? chooseText.oneChosen : fill(chooseText.chosen, { count })}</p>
    {grouped(listed).map(({ program, groups }) => {
      const many = programs.length > 1, Title = many ? 'h3' : 'h2', whole = groups.flatMap(({ skills }) => skills);
      return <section key={program} class="ChooseProgram" aria-label={programNames[program]}>
        {many ? <header class="ChooseHead ChooseHead--program">
          <h2>{programNames[program]}</h2>
          {complete(whole, 'program') ? <Whole name={programNames[program]} skills={whole} chosen={ticked} onChoose={choose} /> : null}
        </header> : null}
        {groups.map(({ id, title, skills }) => <div key={id} class="ChooseGroup" role="group" aria-labelledby={`choose-${id}`}>
          <header class="ChooseHead"><Title id={`choose-${id}`}>{title}</Title>{complete(skills, 'group') ? <Whole name={title} skills={skills} chosen={ticked} onChoose={choose} /> : null}</header>
          <div class="ChooseGrid">{skills.map(skill => <Tile key={skill.id} skill={skill} known={state.skills.get(skill.id)!} now={now} on={ticked.has(skill.id)}
            onChoose={() => choose([skill], !ticked.has(skill.id))} />)}</div>
        </div>)}
      </section>;
    })}
  </SubPage>;
}
