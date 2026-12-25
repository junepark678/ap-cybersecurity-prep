import { useLayoutEffect, useMemo, useRef } from 'preact/hooks';
import { Icon } from '../../../components';
import { useRadioFocus } from '../../../components/focus';
import { classes } from '../../../components/state';
import { trainerText } from '../../../text/trainer';
import { startText } from '../../../text/trainer-start';
import { bandNames, programNames, skillsText } from '../../../text/trainer-skills';
import type { Band, LearnerState, Program, Skill, TrainerIndex } from '../../../trainer/types';
import { Button, Page } from '../layout';
import { BandMark } from './BandMark';
import { arrange, dueWords } from './model';

const BANDS: readonly Band[] = ['shaky', 'building', 'solid', 'new'];
const PROGRAMS = Object.keys(programNames) as Program[];
const FILTER_GROUP = 'trainer-skill-program';

export interface SkillListProps {
  state: LearnerState;
  index: TrainerIndex;
  now: number;
  /** The program to show, or null for all that are on. */
  program: Program | null;
  /** Where the list stood when it was last left. */
  scroll: number;
  onProgram(program: Program | null): void;
  onOpen(skill: string, scroll: number): void;
  onActivity(): void;
  onSettings(): void;
}

/**
 * The skills of the programs that are on, weakest first. The order is taken on arrival and stays while the list is
 * open: when answers arrive, a row changes its words and never its place, so nothing moves under the finger.
 */
export function SkillList({ state, index, now, program, scroll, onProgram, onOpen, onActivity, onSettings }: SkillListProps) {
  const radios = useRadioFocus();
  const list = useRef<HTMLDivElement>(null);
  const page = () => list.current?.closest('.TrainerPage');
  const groups = useMemo(() => arrange(index, state), []);
  useLayoutEffect(() => { page()?.scrollTo(0, scroll); }, []);

  const on = PROGRAMS.filter(id => state.prefs.programs[id].on);
  const chosen = program && on.includes(program) && on.length > 1 ? program : null;
  const shown = groups.filter(group => chosen ? group.program === chosen : on.includes(group.program));
  const counts: Record<Band, number> = { shaky: 0, building: 0, solid: 0, new: 0 };
  for (const { skills } of shown) for (const { id } of skills) counts[state.skills.get(id)!.band] += 1;
  const practised = shown.some(({ skills }) => skills.some(({ id }) => state.skills.get(id)!.n));
  const stars = new Set(state.prefs.stars);

  const row = ({ id, title }: Skill) => {
    const known = state.skills.get(id)!;
    const due = dueWords(known, now);
    return <li key={id}><button type="button" class="SkillRow" onClick={() => onOpen(id, page()?.scrollTop ?? 0)}>
      <BandMark band={known.band} />
      <span class="SkillRow__title">{title}{stars.has(id) ? <span class="SkillRow__star" role="img" aria-label={skillsText.starred}><Icon icon="star" filled /></span> : null}</span>
      <span class="SkillRow__band">{bandNames[known.band]}</span>
      {due ? <span class={classes('SkillRow__due', due === skillsText.due && 'SkillRow__due--now')}>{due}</span> : null}
    </button></li>;
  };

  if (!on.length) return <Page title={trainerText.skills} trailing={<Button onClick={onActivity}>{skillsText.activity}</Button>}
    action={<Button variant="primary" onClick={onSettings}>{startText.openSettings}</Button>}><p>{startText.noProgram}</p></Page>;
  return <Page title={trainerText.skills} class="SkillsPage" trailing={<Button onClick={onActivity}>{skillsText.activity}</Button>}>
    <div class="SkillsPage__about">
      {on.length > 1 ? <fieldset class="ProgramFilter" {...radios}>
        <legend>{skillsText.program}</legend>
        {[null, ...on].map(id => <label key={id ?? ''} class="ProgramFilter__option">
          <input type="radio" name={FILTER_GROUP} checked={id === chosen} onChange={() => onProgram(id)} />
          <span>{id ? programNames[id] : skillsText.allPrograms}</span>
        </label>)}
      </fieldset> : null}
      {practised ? <ul class="BandCounts" aria-label={skillsText.overview}>
        {BANDS.map(band => <li key={band}><BandMark band={band} /><strong>{counts[band]}</strong> {bandNames[band]}</li>)}
      </ul> : <p>{skillsText.allNew}</p>}
    </div>
    <div class="SkillsPage__groups" ref={list}>
      {shown.map(({ id, title, program: of, skills }) => <section key={id} aria-labelledby={`skills-${id}`}>
        <header class="SkillGroup"><h2 id={`skills-${id}`}>{title}</h2>{on.length > 1 && !chosen ? <span>{programNames[of]}</span> : null}</header>
        <ul class="TrainerList">{skills.map(row)}</ul>
      </section>)}
    </div>
  </Page>;
}
