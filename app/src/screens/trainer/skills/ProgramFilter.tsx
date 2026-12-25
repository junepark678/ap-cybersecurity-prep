import { useRadioFocus } from '../../../components/focus';
import { programNames } from '../../../text/trainer';
import { skillsText } from '../../../text/trainer-skills';
import type { Program } from '../../../trainer/types';

/** Shows one program or all of them, over the list of skills and the list of sheets. `name` is the page's own group of radios. */
export function ProgramFilter({ name, programs, chosen, onChoose }: {
  name: string; programs: readonly Program[]; chosen: Program | null; onChoose: (program: Program | null) => void;
}) {
  const radios = useRadioFocus();
  return <fieldset class="ProgramFilter" {...radios}>
    <legend>{skillsText.program}</legend>
    {[null, ...programs].map(id => <label key={id ?? ''} class="ProgramFilter__option">
      <input type="radio" name={name} checked={id === chosen} onChange={() => onChoose(id)} />
      <span>{id ? programNames[id] : skillsText.allPrograms}</span>
    </label>)}
  </fieldset>;
}
