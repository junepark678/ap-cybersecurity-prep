import { fill } from '../../../text/trainer';
import { nextText } from '../../../text/trainer-next';

/** What the button that goes on says: the skill that comes, and in small why, or that it is something to read. */
export const Coming = ({ skill, why }: { skill: string; why: string }) => <span class="Coming">
  <span>{fill(nextText.coming, { skill })}</span>{' '}
  {why ? <span class="Coming__why">{why}</span> : null}
</span>;
