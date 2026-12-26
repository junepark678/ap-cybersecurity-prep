import { useRadioFocus } from '../../../components/focus';
import { fill, programNames } from '../../../text/trainer';
import { chooseText } from '../../../text/trainer-choose';
import { skillsText } from '../../../text/trainer-skills';
import type { Program } from '../../../trainer/types';

/**
 * Shows one program or all of them, over the list of skills, the list of sheets and the grid. `name` is the page's own
 * group of radios. `counts` says how many skills are chosen in a program, so that none is forgotten behind the filter.
 */
export function ProgramFilter({ name, programs, chosen, counts, onChoose }: {
  name: string; programs: readonly Program[]; chosen: Program | null; counts?: ReadonlyMap<Program, number>; onChoose: (program: Program | null) => void;
}) {
  const radios = useRadioFocus();
  return <fieldset class="ProgramFilter" {...radios}>
    <legend>{skillsText.program}</legend>
    {[null, ...programs].map(id => {
      const word = id ? programNames[id] : skillsText.allPrograms, count = id ? counts?.get(id) : undefined;
      return <label key={id ?? ''} class="ProgramFilter__option">
        <input type="radio" name={name} checked={id === chosen} aria-label={count ? fill(chooseText.chosenIn, { program: word, count }) : undefined} onChange={() => onChoose(id)} />
        <span aria-hidden={count ? 'true' : undefined}>{word}</span>
        {count ? <span class="ProgramFilter__count" aria-hidden="true">{count}</span> : null}
      </label>;
    })}
  </fieldset>;
}
