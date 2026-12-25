import type { ComponentChildren } from 'preact';
import { Icon } from '../../../components';
import { programNames } from '../../../text/trainer';
import { goalsText } from '../../../text/trainer-goals';
import type { Program, Skill, TrainerIndex } from '../../../trainer/types';
import { SubPage } from '../skills/SubPage';

/** The skills of the programs in use, by unit, each with its star. */
export function StarsPage({ index, programs, stars, notice, onStar, onBack }: {
  index: TrainerIndex; programs: readonly Program[]; stars: readonly string[]; notice?: ComponentChildren;
  onStar(skill: string, on: boolean): void; onBack(): void;
}) {
  const units = new Map<string, Skill[]>();
  for (const program of programs) for (const skill of index.skills.filter(each => each.program === program).sort((a, b) => a.order - b.order))
    units.set(skill.group, [...units.get(skill.group) ?? [], skill]);
  return <SubPage title={goalsText.stars} class="GoalsPage" onBack={onBack} notice={notice}>
    <p>{programs.length ? goalsText.starsLead : goalsText.placementNone}</p>
    {[...units].map(([group, skills]) => <section key={group} aria-labelledby={`stars-${group}`}>
      <h2 id={`stars-${group}`}>{skills[0].group_title}{programs.length > 1 ? <span class="GoalsPage__program">{programNames[skills[0].program]}</span> : null}</h2>
      <ul class="TrainerList">{skills.map(({ id, title }) => {
        const on = stars.includes(id);
        return <li key={id} class="SettingsRow"><button type="button" class="StarRow" aria-pressed={on} onClick={() => onStar(id, !on)}>
          <span>{title}</span><Icon icon="star" filled={on} />
        </button></li>;
      })}</ul>
    </section>)}
  </SubPage>;
}
