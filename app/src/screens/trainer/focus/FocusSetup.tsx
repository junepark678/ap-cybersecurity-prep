import type { ComponentChildren } from 'preact';
import { useMemo, useState } from 'preact/hooks';
import { Icon } from '../../../components';
import { fill } from '../../../text/trainer';
import { sheetText } from '../../../text/trainer-sheets';
import { programNames } from '../../../text/trainer-sync';
import { FOCUS_MINUTES, MOST_SKILLS, proposals } from '../../../trainer/focus';
import type { LearnerState, TrainerIndex } from '../../../trainer/types';
import { matching } from '../sheets/list';
import { SearchField } from '../sheets/SearchField';
import { SubPage } from '../sheets/SubPage';
import { useWide } from '../sheets/view';
import { SetButton, SetLengths } from '../start/StartScreen';
import './Focus.css';

const PROPOSED = 5, FOUND = 8;

export interface FocusSetupProps {
  state: LearnerState;
  index: TrainerIndex;
  now: number;
  busy: boolean;
  notice?: ComponentChildren;
  onBack: () => void;
  onStart: (minutes: number, skills: string[]) => void;
}

/** Begins a focus session: the skill that needs it most is chosen already, so one tap is enough. */
export function FocusSetup({ state, index, now, busy, notice, onBack, onStart }: FocusSetupProps) {
  // Taken on arrival, so that no row moves while the learner chooses.
  const offered = useMemo(() => proposals(state, index, now), []);
  const [chosen, setChosen] = useState(() => offered.slice(0, 1).map(({ skill }) => skill.id));
  const [minutes, setMinutes] = useState<number>(FOCUS_MINUTES[0]);
  const [query, setQuery] = useState('');
  const wide = useWide();
  const programs = new Set(offered.map(({ skill }) => skill.program)).size;

  const searching = query.trim() !== '';
  const rows = new Map(offered.map(row => [row.skill.id, row]));
  const found = searching ? matching(offered.map(({ skill }) => skill), query).map(({ id }) => rows.get(id)!)
    // A skill that was found by searching stays in the list while it is chosen.
    : [...offered.slice(0, PROPOSED), ...offered.slice(PROPOSED).filter(({ skill }) => chosen.includes(skill.id))];
  const listed = searching ? found.slice(0, FOUND) : found;
  const toggle = (id: string) => setChosen(now => now.includes(id) ? now.filter(one => one !== id) : [...now, id]);

  const holds = chosen.length ? chosen.map(id => rows.get(id)!.skill.title).join(', ') : sheetText.chooseSkill;
  const action = fill(sheetText.start, { minutes });
  const ready = chosen.length > 0 && !busy;
  const block = offered.length ? <div class={`SetBlock ${chosen.length ? 'SetBlock--main' : 'SetBlock--idle'}`} aria-busy={busy}>
    <SetButton words={{ action: busy ? sheetText.starting : action, holds, name: `${action}: ${holds}` }} onClick={() => { if (ready) onStart(minutes, chosen); }} />
    <SetLengths values={FOCUS_MINUTES} minutes={minutes} onMinutes={setMinutes} label={sheetText.length} />
  </div> : null;

  return <SubPage title={sheetText.session} class="FocusSetup" onBack={onBack} notice={notice} action={wide ? null : block}>
    <p class="FocusSetup__about">{sheetText.sessionAbout}</p>
    {wide && block ? <div class="TrainerPage__action">{block}</div> : null}
    <fieldset class="FocusSkills">
      <legend>{sheetText.skills}</legend>
      <SearchField id="focus-search" label={sheetText.findSkill} value={query} onSearch={setQuery} />
      <ul class="TrainerList">{listed.map(({ skill, need }) => {
        const on = chosen.includes(skill.id);
        return <li key={skill.id}><label class="FocusSkill">
          <input type="checkbox" checked={on} disabled={!on && chosen.length >= MOST_SKILLS} onChange={() => toggle(skill.id)} />
          <span class="FocusSkill__box">{on ? <Icon icon="check" /> : null}</span>
          <span class="FocusSkill__title">{skill.title}{programs > 1 ? <small>{programNames[skill.program]}</small> : null}</span>
          {need ? <span class="FocusSkill__need">{sheetText.needs[need]}</span> : null}
        </label></li>;
      })}</ul>
      <p class="FocusSkills__more" role="status">{searching && !found.length ? fill(sheetText.noSkill, { query: query.trim() })
        : found.length > listed.length ? fill(sheetText.more, { count: found.length - listed.length }) : ''}</p>
    </fieldset>
  </SubPage>;
}
