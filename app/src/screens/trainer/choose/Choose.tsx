import { useEffect, useLayoutEffect, useMemo, useRef, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill, programNames, trainerText } from '../../../text/trainer';
import { chooseText } from '../../../text/trainer-choose';
import { bandNames, skillsText } from '../../../text/trainer-skills';
import { startText } from '../../../text/trainer-start';
import { dueReason } from '../../../trainer/model';
import { programsWithQuestions } from '../../../trainer/picker';
import type { EventLog, FoldLearner, Program, SetPlan, Skill, SkillState, TrainerIndex } from '../../../trainer/types';
import { Button, Notice } from '../layout';
import { useNow } from '../now';
import { grouped } from '../sheets/list';
import { BandMark } from '../skills/BandMark';
import { ProgramFilter } from '../skills/ProgramFilter';
import { SubPage } from '../skills/SubPage';
import { choicePlan, choiceOf, choosable, chosenSkills, currentChoice, keepChoice, type Note } from '../start/choice';
import './Choose.css';

const FILTER_GROUP = 'trainer-choose-program';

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
    <input ref={input} type="checkbox" checked={all} aria-label={fill(chooseText.allOf, { name })} onChange={() => onChoose(skills, !all)} />
    <span>{chooseText.whole}</span>
    <Box on={all} some={some} />
  </label>;
}

function Tile({ skill, known, now, on, onChoose }: { skill: Skill; known: SkillState; now: number; on: boolean; onChoose: () => void }) {
  const band = bandNames[known.band], due = dueReason(known, now) ? skillsText.due : null;
  return <label class="SkillTile">
    <input type="checkbox" checked={on} aria-label={[skill.title, band, due].filter(Boolean).join(', ')} onChange={onChoose} />
    <span class="SkillTile__title">{skill.title}</span>
    <span class="SkillTile__state"><span><BandMark band={known.band} />{band}</span>{due ? <strong>{due}</strong> : null}</span>
    <Box on={on} />
  </label>;
}

/** The skills as tiles, to choose what is practised. Each tap counts at once, so the page can be left at any time. */
export function Choose({ index, log, fold, clock, note, program: shownFirst, onBack, onSettings, onPractise }: ChooseProps) {
  const [version, setVersion] = useState(0);
  useLayoutEffect(() => log.subscribe(() => setVersion(value => value + 1)), [log]);
  const state = useMemo(() => fold(log.lines(), index), [log, fold, index, version]);
  const now = useNow(clock);
  const open = useMemo(() => choosable(state, index), [state, index]);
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
      <Button variant="primary" onClick={() => { void practise(); }}>{all ? chooseText.goAll : count === 1 ? chooseText.goOne : fill(chooseText.go, { count })}</Button>
    </>}>
    {programs.length > 1 ? <ProgramFilter name={FILTER_GROUP} programs={programs} chosen={shown} onChoose={setFilter} /> : null}
    <p class="ChoosePage__said" role="status">{all ? chooseText.all : count === 1 ? chooseText.oneChosen : fill(chooseText.chosen, { count })}</p>
    {grouped(open.filter(({ program }) => !shown || program === shown)).map(({ program, groups }) => {
      const many = programs.length > 1, Title = many ? 'h3' : 'h2';
      return <section key={program} class="ChooseProgram" aria-label={programNames[program]}>
        {many ? <header class="ChooseHead ChooseHead--program">
          <h2>{programNames[program]}</h2>
          <Whole name={programNames[program]} skills={groups.flatMap(({ skills }) => skills)} chosen={ticked} onChoose={choose} />
        </header> : null}
        {groups.map(({ id, title, skills }) => <div key={id} class="ChooseGroup" role="group" aria-labelledby={`choose-${id}`}>
          <header class="ChooseHead"><Title id={`choose-${id}`}>{title}</Title><Whole name={title} skills={skills} chosen={ticked} onChoose={choose} /></header>
          <div class="ChooseGrid">{skills.map(skill => <Tile key={skill.id} skill={skill} known={state.skills.get(skill.id)!} now={now} on={ticked.has(skill.id)}
            onChoose={() => choose([skill], !ticked.has(skill.id))} />)}</div>
        </div>)}
      </section>;
    })}
  </SubPage>;
}
